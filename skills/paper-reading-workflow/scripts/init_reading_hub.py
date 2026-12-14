#!/usr/bin/env python3
"""Initialize and idempotently update a local reading-hub Markdown registry."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from pathlib import Path
from typing import Any


SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = SKILL_ROOT / "resources" / "reading-index-template.md"


def slugify(text: str) -> str:
    """Create a filesystem-safe topic slug while preserving CJK characters."""
    cleaned = re.sub(r'[\\/:*?"<>|\s]+', "-", text.strip())
    cleaned = re.sub(r"-{2,}", "-", cleaned).strip("-")
    return cleaned or "reading-session"


def escape_cell(value: Any) -> str:
    """Sanitize a value for single-line Markdown table cells."""
    if value is None:
        return "-"
    text = str(value).strip()
    if not text:
        return "-"
    text = text.replace("\r\n", " ").replace("\n", " ").replace("|", "\\|")
    return re.sub(r"\s{2,}", " ", text)


def parse_table_block(content: str, table_name: str) -> tuple[str, list[str], list[list[str]], str]:
    """Extract prefix, header lines, data rows, and suffix around a marked table."""
    start_tag = f"<!-- TABLE:{table_name}:START -->"
    end_tag = f"<!-- TABLE:{table_name}:END -->"
    start_idx = content.find(start_tag)
    end_idx = content.find(end_tag)
    if start_idx == -1 or end_idx == -1 or end_idx < start_idx:
        raise ValueError(f"Missing table markers for {table_name}")

    prefix = content[: start_idx + len(start_tag)]
    block = content[start_idx + len(start_tag) : end_idx].strip("\r\n")
    suffix = content[end_idx:]

    lines = [ln for ln in block.splitlines() if ln.strip().startswith("|")]
    if len(lines) < 2:
        raise ValueError(f"Malformed Markdown table in {table_name}")

    header_lines = lines[:2]
    data_rows: list[list[str]] = []
    for line in lines[2:]:
        cells = split_row(line)
        data_rows.append(cells)
    return prefix, header_lines, data_rows, suffix


def split_row(line: str) -> list[str]:
    """Split a Markdown table row while respecting escaped pipes."""
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    parts = re.split(r"(?<!\\)\|", stripped)
    return [p.strip() for p in parts]


def format_row(cells: list[str]) -> str:
    """Format cells into a Markdown table row."""
    return "| " + " | ".join(cells) + " |"


def rebuild_table(prefix: str, header_lines: list[str], rows: list[list[str]], suffix: str) -> str:
    """Reassemble a marked Markdown table block."""
    body_lines = list(header_lines) + [format_row(r) for r in rows]
    return f"{prefix}\n" + "\n".join(body_lines) + f"\n{suffix}"


def next_paper_id(rows: list[list[str]]) -> str:
    """Compute the next sequential paper ID (P01, P02, ...)."""
    max_num = 0
    for row in rows:
        if row:
            m = re.match(r"^P(\d+)$", row[0].strip(), re.IGNORECASE)
            if m:
                max_num = max(max_num, int(m.group(1)))
    return f"P{max_num + 1:02d}"


def find_row_index(rows: list[list[str]], key: str, col_indices: tuple[int, ...]) -> int:
    """Find an existing row matching key in any of the given column indices."""
    norm_key = key.strip().lower()
    if not norm_key:
        return -1
    for idx, row in enumerate(rows):
        for col in col_indices:
            if col < len(row) and norm_key in row[col].lower():
                return idx
    return -1


def update_frontmatter_timestamp(content: str, timestamp: str) -> str:
    """Update updated_at in YAML frontmatter if present."""
    return re.sub(
        r"(?m)^updated_at:\s*.*$",
        f'updated_at: "{timestamp}"',
        content,
        count=1,
    )


def cmd_init(args: argparse.Namespace) -> None:
    """Initialize reading-hub/<date>-<topic>/ directory and reading-index.md."""
    date_str = args.date or dt.date.today().isoformat()
    topic_slug = slugify(args.topic)
    hub_dir = Path(args.root).resolve() / "reading-hub" / f"{date_str}-{topic_slug}"

    for sub in ("assets", "reports", "slides", "notes"):
        (hub_dir / sub).mkdir(parents=True, exist_ok=True)

    index_path = hub_dir / "reading-index.md"
    if not index_path.exists():
        template = TEMPLATE_PATH.read_text(encoding="utf-8")
        now_iso = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        rendered = (
            template.replace("{{TOPIC}}", args.topic)
            .replace("{{CREATED_AT}}", now_iso)
            .replace("{{UPDATED_AT}}", now_iso)
            .replace("{{ZOTERO_COLLECTION}}", args.collection or "未指定")
        )
        index_path.write_text(rendered, encoding="utf-8")

    result = {
        "hub_dir": str(hub_dir),
        "index_path": str(index_path),
        "subdirs": [str(hub_dir / s) for s in ("assets", "reports", "slides", "notes")],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


def cmd_upsert(args: argparse.Namespace) -> None:
    """Idempotently insert or update a paper record in reading-index.md."""
    index_path = Path(args.index).resolve()
    record = json.loads(Path(args.json).read_text(encoding="utf-8"))
    content = index_path.read_text(encoding="utf-8")

    citekey = str(record.get("citekey", "")).strip()
    if not citekey:
        raise ValueError("JSON record must include non-empty 'citekey'")

    title = record.get("title", "")
    cite_title = f"{citekey} — {title}" if title else citekey
    zotero_key = str(record.get("zotero_key", "")).strip()
    zotero_loc = record.get("zotero_loc") or (
        f"`{zotero_key}` ([Zotero](zotero://select/library/items/{zotero_key}))"
        if zotero_key
        else "Local-Only"
    )

    # 1. Upsert Table 1: REGISTRY
    prefix, hdr, reg_rows, suffix = parse_table_block(content, "REGISTRY")
    row_idx = find_row_index(reg_rows, citekey, (1,))
    if row_idx == -1 and zotero_key:
        row_idx = find_row_index(reg_rows, zotero_key, (8,))

    paper_id = reg_rows[row_idx][0] if row_idx != -1 else record.get("id") or next_paper_id(reg_rows)
    new_reg_row = [
        escape_cell(paper_id),
        escape_cell(cite_title),
        escape_cell(record.get("year_venue")),
        escape_cell(record.get("discipline")),
        escape_cell(record.get("stage")),
        escape_cell(record.get("five_cs_rating")),
        escape_cell(record.get("contribution")),
        escape_cell(record.get("limitations")),
        escape_cell(zotero_loc),
        escape_cell(record.get("local_assets")),
    ]
    if row_idx != -1:
        reg_rows[row_idx] = new_reg_row
    else:
        reg_rows.append(new_reg_row)
    content = rebuild_table(prefix, hdr, reg_rows, suffix)

    # 2. Upsert Table 2: FIVECS (if provided)
    five_cs = record.get("five_cs")
    if isinstance(five_cs, dict):
        prefix, hdr, fc_rows, suffix = parse_table_block(content, "FIVECS")
        fc_idx = find_row_index(fc_rows, citekey, (1,))
        new_fc_row = [
            escape_cell(paper_id),
            escape_cell(citekey),
            escape_cell(five_cs.get("category")),
            escape_cell(five_cs.get("context")),
            escape_cell(five_cs.get("correctness")),
            escape_cell(five_cs.get("contributions")),
            escape_cell(five_cs.get("clarity")),
            escape_cell(five_cs.get("decision") or record.get("stage")),
        ]
        if fc_idx != -1:
            fc_rows[fc_idx] = new_fc_row
        else:
            fc_rows.append(new_fc_row)
        content = rebuild_table(prefix, hdr, fc_rows, suffix)

    # 3. Upsert Table 3: SNOWBALL (optional list of unread references)
    snowball_items = record.get("snowball_refs") or []
    if snowball_items:
        prefix, hdr, sb_rows, suffix = parse_table_block(content, "SNOWBALL")
        for ref in snowball_items:
            ref_title = escape_cell(ref.get("citation"))
            if ref_title == "-":
                continue
            sb_idx = find_row_index(sb_rows, ref_title, (0,))
            new_sb_row = [
                ref_title,
                escape_cell(ref.get("source_paper") or citekey),
                escape_cell(ref.get("reason")),
                escape_cell(ref.get("zotero_status", "未查/待入库")),
                escape_cell(ref.get("priority", "中")),
                escape_cell(ref.get("status", "待读")),
            ]
            if sb_idx != -1:
                sb_rows[sb_idx] = new_sb_row
            else:
                sb_rows.append(new_sb_row)
        content = rebuild_table(prefix, hdr, sb_rows, suffix)

    now_iso = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    content = update_frontmatter_timestamp(content, now_iso)
    index_path.write_text(content, encoding="utf-8")

    print(
        json.dumps(
            {
                "index_path": str(index_path),
                "paper_id": paper_id,
                "citekey": citekey,
                "action": "updated" if row_idx != -1 else "inserted",
            },
            ensure_ascii=False,
            indent=2,
        )
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage reading-hub Markdown registry.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_init = subparsers.add_parser("init", help="Initialize reading-hub/<date>-<topic>/")
    p_init.add_argument("--root", required=True, help="Workspace or parent root directory")
    p_init.add_argument("--topic", required=True, help="Topic name or slug")
    p_init.add_argument("--date", default=None, help="Override YYYY-MM-DD")
    p_init.add_argument("--collection", default="", help="Optional Zotero collection name")
    p_init.set_defaults(func=cmd_init)

    p_upsert = subparsers.add_parser("upsert", help="Upsert a paper record into reading-index.md")
    p_upsert.add_argument("--index", required=True, help="Path to reading-index.md")
    p_upsert.add_argument("--json", required=True, help="Path to JSON record file")
    p_upsert.set_defaults(func=cmd_upsert)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
