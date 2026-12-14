# Zotero MCP Deep Sync Guide

Reference for reading, annotating, tagging, and updating notes in Zotero safely and idempotently.

## 1. Prerequisites & Smooth Approval Setup

1. **PyMuPDF (`fitz`) for PDF Outline, Layout & Annotations**:
   - `zotero_get_pdf_outline`, `zotero_get_page_layout`, and `zotero_create_annotation` require `PyMuPDF` in the `zotero-mcp-server` Python environment (`pip install "zotero-mcp-server[pdf]"` or `pip install PyMuPDF`).
   - If any of these tools return a missing-PyMuPDF error, prompt the user (or install into the `zotero-mcp` Python environment if permitted) and restart/reconnect the MCP server; as a temporary fallback for visual reading & cropping, use `zotero_read_pdf_pages` + `scripts/crop_pdf_figure.py` (`pdftoppm + Pillow`), and store exact page/quote anchors in the Child Note.
2. **Reducing Repeated MCP Approval Prompts**:
   - Antigravity evaluates MCP permissions via user-configured Allow rules (`Settings → Permission Grants` or `/permissions`).
   - To make reading/annotation workflows seamless without approving every single Zotero tool call, advise the user to add `mcp(zotero/*)` to their Antigravity Allow rules (or granularly allow read tools + note/annotation tools).
3. **Pre-Write Capability & Authorization Check**:
   - Before executing ANY write tool (`zotero_update_item`, `zotero_manage_note`, `zotero_create_annotation`, `zotero_add_item`), call `zotero_write_capabilities()`.
   - If local writes are supported without a key, ask the user to switch to the desktop Zotero window first, then call `zotero_authorize_local_writes(app_name="Zotero MCP", timeout=45)` **once** (never retry in a loop).

## 2. Token-Saving Paged Reading & Visual Inspection

1. **Outline first**: `zotero_get_pdf_outline(item_key=<parent_or_attachment_key>)` (fallback: `pdftotext` heading scan if outline missing).
2. **Targeted text pages**: `zotero_read_pdf_pages(item_key=..., start_page=1, end_page=2, format="text")`.
   - Pass 1 reads only: front pages (Title/Abstract/Intro) + section headings + conclusion/references pages.
   - Pass 2 reads all main sections, Methods/Setup, and visually inspects every key figure/equation.
3. **Layout & zoomed figure inspection** (Pass 2/3):
   - Call `zotero_get_page_layout(attachment_key=<pdf_attachment_key>, page=<P>)` to obtain exact normalized `[x, y, width, height]` boxes for figures, tables, and display equations.
   - Visually inspect dense figures/equations via `zotero_read_pdf_pages(item_key=<attachment_key>, start_page=<P>, format="image", rect=[x, y, w, h])` or `scripts/crop_pdf_figure.py` + `read_file`.

## 3. Reading-Progress Tag Taxonomy

Always use incremental tag edits—NEVER pass `tags=[...]` (which overwrites existing topic/author/project tags):

```python
zotero_update_item(
    item_key=PARENT_ITEM_KEY,
    add_tags=["read/pass-2"],
    remove_tags=["read/pass-1", "read/skip"]
)
```

Standard mutually exclusive progress tags (preserve all non-workflow tags):
- `read/skip` — Filtered out after Pass 1
- `read/pass-1` — Pass 1 (5C) completed
- `read/pass-2` — Pass 2 (deep method & figure evidence) completed
- `read/pass-3` — Pass 3 (virtual re-implementation & critique) completed
- `read/parked` — Temporarily set aside after Pass 2
- `read/need-bg` — Needs background reading / unread references first

## 4. Five-Color PDF Annotation Legend

Always call `zotero_get_annotations(item_key=ATTACHMENT_KEY)` before writing to avoid creating duplicate highlights/boxes on the same text or region.

| Color Hex | Meaning | Stage | Mode & Best Practice |
| :--- | :--- | :--- | :--- |
| `#ffd400` (黄) | Core claims, research problem, key design rationales | Pass 2 | `text="..."` exact text-layer match + concise `comment` |
| `#5fb236` (绿) | Key figures, tables, core equations | Pass 2 | `rect=[x, y, w, h]` **must** come from `zotero_get_page_layout` + `comment="Fig. X: ..."` |
| `#2ea8e5` (蓝) | Unread key references, prerequisite concepts, mechanism definitions | Pass 2 | `text="..."` or `note=[x, y]` + `comment="机理/待补引文: ..."` |
| `#ff6666` (红) | Questionable assumptions, flaws, missing baselines, repro gaps | Pass 3 | `text="..."` or `note=[x, y]` + `comment="[Pass 3 质疑] ..."` |
| `#a28ae5` (紫) | Reusable ideas, future work, link to user's topic | Pass 3 | `text="..."` or `note=[x, y]` + `comment="[启发] ..."` |

Note: `attachment_key` must be the PDF attachment key from `zotero_get_item_children`, NOT the parent item key. For `text=` mode, copy exact ASCII/Unicode text substrings directly from the PDF text layer (avoid line-break hyphens or multi-line spans that fail exact match; keep snippets to 1 clean sentence within a single paragraph).

## 5. Progressive Zotero Child Note Structure

Maintain **one** Child Note per paper titled `[Three-Pass] <Short Title>`.
- Pass 1: `zotero_manage_note(action="create", item_key=PARENT_KEY, note_title="[Three-Pass] <Short Title>", note_text=...)`
- Pass 2 / Pass 3: Find the note key via `zotero_get_notes(item_key=PARENT_KEY)` and update (`action="update"`, passing updated full HTML/Markdown or `append=True`).

Recommended Deep-Detail Note Sections (write in crisp, plain `humanizer-zh` academic prose—direct verbs, no filler praise, no stacked synonyms, preserve exact numbers/conditions/attributions):
- `## 元数据与索引`
- `## Pass 1：粗读与 5C 评估`
- `## Pass 2：精读（简要解析、方法机理、工艺/实现与逐图证据）` — must include: 0) 论文简要解析（基于 Abstract/Introduction/Conclusion 提炼关键问题与解决方法，置于最前）；1) 设计动机与模块逐一拆解；2) 加工/实现/标定与核心公式；3) 逐图逐子图分析；4) 方案对比与权衡；5) 误差核查与待补引文。
- `## Pass 3：虚拟复现与深度批判` — must include: 1) 虚拟复现缺口；2) 假设质疑与局限对照；3) 写作借鉴与本课题启发。

## 6. Local / Uploaded PDF Intake

1. Extract title and DOI from page 1–2 (`pdfinfo` / `pdftotext` or direct read).
2. Search Zotero: `zotero_search_items(query=DOI_or_title, limit=5)`.
3. If matched: reuse existing `item_key` and verify PDF attachment exists (attach via `zotero_attach_file` if missing).
4. If not matched: ask user whether to import via `zotero_add_item(source="<abs_pdf_path>", if_exists="file", tags=["read/pass-1"])`.
   - If approved: import and proceed with full Zotero sync.
   - If declined: record `Local-Only` in `reading-index.md` and save the progressive note to `reading-hub/<topic>/notes/<citekey>.md`.
