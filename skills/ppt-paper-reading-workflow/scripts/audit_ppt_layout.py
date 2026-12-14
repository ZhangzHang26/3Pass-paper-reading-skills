#!/usr/bin/env python3
"""Audit a generated academic PPTX for clean style, aspect ratio, overlap, and overflow."""

from __future__ import annotations

import argparse
import io
import json
import math
import sys
from pathlib import Path
from typing import Any

from PIL import Image
from pptx import Presentation
from pptx.enum.dml import MSO_FILL
from pptx.enum.shapes import MSO_SHAPE_TYPE


PLACEHOLDER_TOKENS = ("TODO", "TBD", "Click to add", "{{", "}}")
EMU_PER_PT = 12700


def is_thin_rule(shape: Any) -> bool:
    """Identify thin divider lines (< 4pt in width or height)."""
    return min(shape.width, shape.height) < 4 * EMU_PER_PT


def check_background(slide: Any) -> list[str]:
    """Ensure slide background is white or default."""
    issues: list[str] = []
    fill = slide.background.fill
    if fill.type == MSO_FILL.SOLID:
        rgb = fill.fore_color.rgb
        if str(rgb).upper() != "FFFFFF":
            issues.append(f"FAIL: Non-white slide background #{rgb}")
    elif fill.type not in (None, MSO_FILL.BACKGROUND):
        issues.append(f"FAIL: Decorative slide background fill type {fill.type}")
    return issues


def check_decorative_shapes(slide: Any) -> list[str]:
    """Flag saturated or dark filled decorative boxes."""
    issues: list[str] = []
    for shape in slide.shapes:
        if is_thin_rule(shape) or shape.shape_type == MSO_SHAPE_TYPE.PICTURE or shape.has_table:
            continue
        if hasattr(shape, "fill") and shape.fill.type == MSO_FILL.SOLID:
            rgb = shape.fill.fore_color.rgb
            if str(rgb).upper() != "FFFFFF":
                issues.append(f"FAIL: Non-white filled shape '{shape.name}' (#{rgb})")
    return issues


def check_image_aspect(shape: Any) -> str | None:
    """Verify embedded image is not stretched beyond 2% aspect-ratio deviation."""
    if shape.height <= 0 or shape.width <= 0:
        return f"FAIL: Zero-sized image '{shape.name}'"
    with Image.open(io.BytesIO(shape.image.blob)) as im:
        px_w, px_h = im.size
    if px_h == 0:
        return f"FAIL: Invalid image height for '{shape.name}'"
    nat_ratio = px_w / px_h
    ren_ratio = shape.width / shape.height
    rel_diff = abs(nat_ratio - ren_ratio) / nat_ratio
    if rel_diff > 0.02:
        return (
            f"FAIL: Image '{shape.name}' aspect distortion {rel_diff * 100:.1f}% "
            f"(natural={nat_ratio:.3f}, rendered={ren_ratio:.3f})"
        )
    return None


def check_overlaps(shapes: list[Any]) -> list[str]:
    """Detect pairwise bounding-box overlaps > 5% of the smaller shape's area."""
    issues: list[str] = []
    boxes: list[tuple[str, int, int, int, int]] = []
    for sh in shapes:
        if is_thin_rule(sh):
            continue
        boxes.append((sh.name, sh.left, sh.top, sh.left + sh.width, sh.top + sh.height))

    for i in range(len(boxes)):
        n1, x1a, y1a, x2a, y2a = boxes[i]
        area1 = max(1, (x2a - x1a) * (y2a - y1a))
        for j in range(i + 1, len(boxes)):
            n2, x1b, y1b, x2b, y2b = boxes[j]
            area2 = max(1, (x2b - x1b) * (y2b - y1b))
            ix = max(0, min(x2a, x2b) - max(x1a, x1b))
            iy = max(0, min(y2a, y2b) - max(y1a, y1b))
            inter = ix * iy
            if inter / min(area1, area2) > 0.05:
                issues.append(f"FAIL: Shape overlap between '{n1}' and '{n2}'")
    return issues


def estimate_text_overflow(shape: Any) -> str | None:
    """Heuristic check for text overflow inside a textbox."""
    if not shape.has_text_frame:
        return None
    tf = shape.text_frame
    text = tf.text.strip()
    if not text:
        return None

    for tok in PLACEHOLDER_TOKENS:
        if tok in text:
            return f"FAIL: Stale placeholder '{tok}' in '{shape.name}'"

    box_w_pt = max(20.0, shape.width / EMU_PER_PT)
    box_h_pt = max(10.0, shape.height / EMU_PER_PT)

    total_h_pt = 0.0
    for p in tf.paragraphs:
        p_text = p.text or " "
        font_pt = 14.0
        for r in p.runs:
            if r.font.size is not None:
                font_pt = r.font.size.pt
                break
        # Weighted character width: CJK ~ 1.0*font_pt, ASCII ~ 0.55*font_pt
        est_width_pt = sum(font_pt if ord(ch) > 127 else 0.55 * font_pt for ch in p_text)
        lines = max(1, math.ceil(est_width_pt / (box_w_pt * 0.94)))
        line_h = font_pt * 1.25
        total_h_pt += lines * line_h + 4.0

    if total_h_pt > box_h_pt * 1.12:
        return (
            f"WARN: Potential text overflow in '{shape.name}' "
            f"(est_h={total_h_pt:.0f}pt > box_h={box_h_pt:.0f}pt)"
        )
    return None


def audit_pptx(pptx_path: Path) -> dict[str, Any]:
    """Run all layout and style checks on a PPTX file."""
    prs = Presentation(str(pptx_path))
    slide_w = prs.slide_width
    slide_h = prs.slide_height

    findings: list[dict[str, Any]] = []
    fail_count = 0
    warn_count = 0

    for idx, slide in enumerate(prs.slides, start=1):
        msgs: list[str] = []
        msgs.extend(check_background(slide))
        msgs.extend(check_decorative_shapes(slide))
        msgs.extend(check_overlaps(list(slide.shapes)))

        if len(slide.shapes) == 0:
            msgs.append("FAIL: Empty slide")

        for shape in slide.shapes:
            if (
                shape.left < -EMU_PER_PT * 2
                or shape.top < -EMU_PER_PT * 2
                or shape.left + shape.width > slide_w + EMU_PER_PT * 2
                or shape.top + shape.height > slide_h + EMU_PER_PT * 2
            ):
                msgs.append(f"FAIL: Shape '{shape.name}' extends outside slide bounds")

            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                err = check_image_aspect(shape)
                if err:
                    msgs.append(err)

            ov = estimate_text_overflow(shape)
            if ov:
                msgs.append(ov)

        notes = slide.notes_slide.notes_text_frame.text.strip() if slide.has_notes_slide else ""
        if not notes:
            msgs.append("WARN: Missing speaker notes")

        for m in msgs:
            if m.startswith("FAIL:"):
                fail_count += 1
            elif m.startswith("WARN:"):
                warn_count += 1

        findings.append({"slide": idx, "messages": msgs})

    return {
        "pptx": str(pptx_path),
        "slides": len(prs.slides),
        "fails": fail_count,
        "warns": warn_count,
        "findings": findings,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit clean academic PPTX layout.")
    parser.add_argument("--pptx", required=True, help="Path to .pptx file")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    args = parser.parse_args()

    report = audit_pptx(Path(args.pptx).resolve())
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Audit: {report['pptx']} ({report['slides']} slides) -> FAIL={report['fails']}, WARN={report['warns']}")
        for item in report["findings"]:
            if item["messages"]:
                print(f"  Slide {item['slide']}:")
                for m in item["messages"]:
                    print(f"    - {m}")

    if report["fails"] > 0 or (args.strict and report["warns"] > 0):
        sys.exit(1)


if __name__ == "__main__":
    main()
