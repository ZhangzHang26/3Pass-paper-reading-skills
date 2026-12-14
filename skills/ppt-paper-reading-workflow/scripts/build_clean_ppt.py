#!/usr/bin/env python3
"""Build a clean white-background, black-text academic PPTX from a JSON spec."""

from __future__ import annotations

import argparse
import json
import platform
from pathlib import Path
from typing import Any

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Inches, Pt


SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.500)

COLOR_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
COLOR_BLACK = RGBColor(0x00, 0x00, 0x00)
COLOR_DARK_GRAY = RGBColor(0x33, 0x33, 0x33)
COLOR_MUTED = RGBColor(0x44, 0x44, 0x44)
COLOR_RULE = RGBColor(0xCC, 0xCC, 0xCC)

def default_font_family() -> str:
    """Choose a reliable CJK-capable sans-serif font for the current OS."""
    system = platform.system()
    if system == "Darwin":
        return "PingFang SC"
    if system == "Linux":
        return "Noto Sans CJK SC"
    return "Microsoft YaHei"


FONT_FAMILY = default_font_family()


def set_run_font(run: Any, size_pt: float, bold: bool = False, color: RGBColor = COLOR_BLACK) -> None:
    """Apply consistent font family (including East Asian), size, weight, and color."""
    run.font.name = FONT_FAMILY
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = parse_xml(f'<{tag} {nsdecls("a")} typeface="{FONT_FAMILY}"/>')
            rPr.append(el)
        else:
            el.set("typeface", FONT_FAMILY)


def set_white_background(slide: Any) -> None:
    """Force pure white solid background on the slide."""
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = COLOR_WHITE


def add_thin_hline(slide: Any, x_in: float, y_in: float, w_in: float, pt_width: float = 0.75) -> None:
    """Add a clean light-gray horizontal rule."""
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(x_in), Inches(y_in), Inches(w_in), Pt(pt_width)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = COLOR_RULE
    line.line.fill.background()


def add_thin_vline(slide: Any, x_in: float, y_in: float, h_in: float, pt_width: float = 0.75) -> None:
    """Add a clean light-gray vertical rule."""
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(x_in), Inches(y_in), Pt(pt_width), Inches(h_in)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = COLOR_RULE
    line.line.fill.background()


def add_action_title(slide: Any, title: str, subtitle: str | None = None) -> None:
    """Add standard action title + thin divider line."""
    box = slide.shapes.add_textbox(Inches(0.60), Inches(0.32), Inches(12.13), Inches(0.74))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = title
    set_run_font(run, 20, bold=True, color=COLOR_BLACK)

    if subtitle:
        p2 = tf.add_paragraph()
        p2.space_before = Pt(2)
        r2 = p2.add_run()
        r2.text = subtitle
        set_run_font(r2, 11.5, bold=False, color=COLOR_MUTED)

    add_thin_hline(slide, 0.60, 1.12, 12.13, pt_width=0.75)


def add_footer(slide: Any, source: str, page_num: int, total_pages: int) -> None:
    """Add clean source attribution and slide number footer."""
    if source:
        s_box = slide.shapes.add_textbox(Inches(0.60), Inches(7.04), Inches(10.60), Inches(0.30))
        tf = s_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = source
        set_run_font(r, 10, bold=False, color=COLOR_MUTED)

    n_box = slide.shapes.add_textbox(Inches(11.33), Inches(7.04), Inches(1.40), Inches(0.30))
    ntf = n_box.text_frame
    ntf.margin_left = ntf.margin_right = ntf.margin_top = ntf.margin_bottom = 0
    np = ntf.paragraphs[0]
    np.alignment = PP_ALIGN.RIGHT
    nr = np.add_run()
    nr.text = f"{page_num} / {total_pages}"
    set_run_font(nr, 10, bold=False, color=COLOR_MUTED)


def add_bullets_box(
    slide: Any,
    items: list[Any],
    x_in: float,
    y_in: float,
    w_in: float,
    h_in: float,
    font_pt: float = 15.0,
) -> None:
    """Render structured bullets (supports strings or {lead, text, sub} dicts)."""
    box = slide.shapes.add_textbox(Inches(x_in), Inches(y_in), Inches(w_in), Inches(h_in))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = Inches(0.02)

    first = True
    for item in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(8)
        p.line_spacing = 1.2

        if isinstance(item, dict):
            lead = str(item.get("lead", "")).strip()
            text = str(item.get("text", "")).strip()
            r_bul = p.add_run()
            r_bul.text = "• "
            set_run_font(r_bul, font_pt, bold=True, color=COLOR_BLACK)
            if lead:
                r_lead = p.add_run()
                r_lead.text = f"{lead}："
                set_run_font(r_lead, font_pt, bold=True, color=COLOR_BLACK)
            r_txt = p.add_run()
            r_txt.text = text
            set_run_font(r_txt, font_pt, bold=False, color=COLOR_BLACK)

            for sub in item.get("sub", []) or []:
                sp = tf.add_paragraph()
                sp.space_after = Pt(4)
                sp.line_spacing = 1.15
                sr = sp.add_run()
                sr.text = f"    ◦ {str(sub).strip()}"
                set_run_font(sr, max(11.5, font_pt - 1.5), bold=False, color=COLOR_DARK_GRAY)
        else:
            r = p.add_run()
            r.text = f"• {str(item).strip()}"
            set_run_font(r, font_pt, bold=False, color=COLOR_BLACK)


def add_fitted_image(
    slide: Any,
    img_path: str,
    x_in: float,
    y_in: float,
    w_in: float,
    h_in: float,
    caption: str = "",
) -> None:
    """Insert an image centered inside target box, strictly preserving aspect ratio."""
    path = Path(img_path)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {path}")

    caption_h = 0.34 if caption else 0.0
    avail_h = max(0.5, h_in - caption_h)

    with Image.open(path) as im:
        px_w, px_h = im.size
    if px_w <= 0 or px_h <= 0:
        raise ValueError(f"Invalid image dimensions: {path}")

    img_ratio = px_w / px_h
    box_ratio = w_in / avail_h

    if img_ratio >= box_ratio:
        draw_w = w_in
        draw_h = w_in / img_ratio
    else:
        draw_h = avail_h
        draw_w = avail_h * img_ratio

    draw_x = x_in + (w_in - draw_w) / 2.0
    draw_y = y_in + (avail_h - draw_h) / 2.0

    slide.shapes.add_picture(str(path), Inches(draw_x), Inches(draw_y), Inches(draw_w), Inches(draw_h))

    if caption:
        cap_box = slide.shapes.add_textbox(
            Inches(x_in), Inches(y_in + avail_h + 0.04), Inches(w_in), Inches(0.30)
        )
        ctf = cap_box.text_frame
        ctf.word_wrap = True
        ctf.margin_left = ctf.margin_right = ctf.margin_top = ctf.margin_bottom = 0
        cp = ctf.paragraphs[0]
        cp.alignment = PP_ALIGN.CENTER
        cr = cp.add_run()
        cr.text = caption
        set_run_font(cr, 10.5, bold=False, color=COLOR_MUTED)


def set_cell_borders(cell: Any, border_hex: str = "CCCCCC", width_emu: int = 9525) -> None:
    """Apply clean thin academic borders to a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        existing = tcPr.find(qn(f"a:{edge}"))
        if existing is not None:
            tcPr.remove(existing)
        ln = parse_xml(
            f'<a:{edge} {nsdecls("a")} w="{width_emu}" cap="flat" cmpd="sng" algn="ctr">'
            f'  <a:solidFill><a:srgbClr val="{border_hex}"/></a:solidFill>'
            f'</a:{edge}>'
        )
        tcPr.append(ln)


def render_cover(slide: Any, spec: dict[str, Any]) -> None:
    """Render clean white-and-black cover slide."""
    title = spec.get("title", "文献精读汇报")
    subtitle = spec.get("subtitle", "")
    meta_lines = spec.get("meta", [])

    t_box = slide.shapes.add_textbox(Inches(0.85), Inches(1.70), Inches(11.63), Inches(1.60))
    tf = t_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    set_run_font(r, 28, bold=True, color=COLOR_BLACK)

    if subtitle:
        sp = tf.add_paragraph()
        sp.space_before = Pt(12)
        sr = sp.add_run()
        sr.text = subtitle
        set_run_font(sr, 16, bold=False, color=COLOR_DARK_GRAY)

    add_thin_hline(slide, 0.85, 3.85, 11.63, pt_width=1.0)

    if meta_lines:
        m_box = slide.shapes.add_textbox(Inches(0.85), Inches(4.15), Inches(11.63), Inches(2.20))
        mtf = m_box.text_frame
        mtf.word_wrap = True
        first = True
        for line in meta_lines:
            mp = mtf.paragraphs[0] if first else mtf.add_paragraph()
            first = False
            mp.space_after = Pt(6)
            mr = mp.add_run()
            mr.text = str(line)
            set_run_font(mr, 13.5, bold=False, color=COLOR_DARK_GRAY)


def render_table_slide(slide: Any, spec: dict[str, Any]) -> None:
    """Render clean white-background academic table slide."""
    headers = spec.get("headers", [])
    rows = spec.get("rows", [])
    takeaway = spec.get("takeaway", "")

    n_cols = max(1, len(headers))
    n_rows = 1 + len(rows)
    table_h = min(4.85, 0.48 + 0.56 * len(rows))
    shape = slide.shapes.add_table(
        n_rows, n_cols, Inches(0.60), Inches(1.32), Inches(12.13), Inches(table_h)
    )
    table = shape.table

    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_WHITE
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        set_cell_borders(cell, "000000", 12700)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = str(h_text)
        set_run_font(r, 12, bold=True, color=COLOR_BLACK)

    for r_idx, row in enumerate(rows, start=1):
        for c_idx in range(n_cols):
            val = row[c_idx] if c_idx < len(row) else ""
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_WHITE
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            set_cell_borders(cell, "CCCCCC", 9525)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            set_run_font(r, 11, bold=False, color=COLOR_BLACK)

    if takeaway:
        y_take = min(6.35, 1.32 + table_h + 0.18)
        tb = slide.shapes.add_textbox(Inches(0.60), Inches(y_take), Inches(12.13), Inches(0.55))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = f"要点小结：{takeaway}"
        set_run_font(r, 12.5, bold=True, color=COLOR_BLACK)


def render_summary_slide(slide: Any, spec: dict[str, Any]) -> None:
    """Render two-column structured comparison/critique slide."""
    left = spec.get("left", {})
    right = spec.get("right", {})

    for col_data, x_in in ((left, 0.60), (right, 6.86)):
        h_box = slide.shapes.add_textbox(Inches(x_in), Inches(1.30), Inches(5.86), Inches(0.42))
        htf = h_box.text_frame
        htf.margin_left = htf.margin_right = htf.margin_top = htf.margin_bottom = 0
        hp = htf.paragraphs[0]
        hr = hp.add_run()
        hr.text = str(col_data.get("heading", ""))
        set_run_font(hr, 16, bold=True, color=COLOR_BLACK)

        add_thin_hline(slide, x_in, 1.76, 5.86, pt_width=0.75)
        add_bullets_box(slide, col_data.get("bullets", []), x_in, 1.90, 5.86, 4.90, font_pt=14.0)

    add_thin_vline(slide, 6.66, 1.32, 5.45, pt_width=0.75)


def build_deck(spec: dict[str, Any], out_path: Path, font_override: str | None = None) -> None:
    """Build complete PPTX deck from JSON spec."""
    global FONT_FAMILY
    chosen_font = font_override or spec.get("font")
    if chosen_font:
        FONT_FAMILY = str(chosen_font)

    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank_layout = prs.slide_layouts[6]

    slides_spec = spec.get("slides", [])
    total = len(slides_spec)

    for idx, s_spec in enumerate(slides_spec, start=1):
        slide = prs.slides.add_slide(blank_layout)
        set_white_background(slide)
        layout = s_spec.get("layout", "bullets")

        if layout == "cover":
            render_cover(slide, s_spec)
        else:
            add_action_title(slide, s_spec.get("title", ""), s_spec.get("subtitle"))
            if layout == "bullets":
                add_bullets_box(slide, s_spec.get("bullets", []), 0.60, 1.34, 12.13, 5.45, font_pt=15.0)
            elif layout == "figure_left":
                fig = s_spec.get("figure", {})
                add_fitted_image(slide, fig["path"], 0.60, 1.34, 6.40, 5.45, fig.get("caption", ""))
                add_bullets_box(slide, s_spec.get("bullets", []), 7.25, 1.34, 5.48, 5.45, font_pt=14.0)
            elif layout == "figure_right":
                add_bullets_box(slide, s_spec.get("bullets", []), 0.60, 1.34, 5.48, 5.45, font_pt=14.0)
                fig = s_spec.get("figure", {})
                add_fitted_image(slide, fig["path"], 6.33, 1.34, 6.40, 5.45, fig.get("caption", ""))
            elif layout == "two_figures":
                figs = s_spec.get("figures", [])
                if len(figs) >= 1:
                    add_fitted_image(slide, figs[0]["path"], 0.60, 1.34, 5.88, 4.55, figs[0].get("caption", ""))
                if len(figs) >= 2:
                    add_fitted_image(slide, figs[1]["path"], 6.85, 1.34, 5.88, 4.55, figs[1].get("caption", ""))
                takeaway = s_spec.get("takeaway", "")
                if takeaway:
                    tb = slide.shapes.add_textbox(Inches(0.60), Inches(6.05), Inches(12.13), Inches(0.80))
                    ttf = tb.text_frame
                    ttf.word_wrap = True
                    tp = ttf.paragraphs[0]
                    tr = tp.add_run()
                    tr.text = f"对比结论：{takeaway}"
                    set_run_font(tr, 13.5, bold=False, color=COLOR_BLACK)
            elif layout == "table":
                render_table_slide(slide, s_spec)
            elif layout == "summary":
                render_summary_slide(slide, s_spec)
            else:
                raise ValueError(f"Unsupported layout '{layout}' on slide {idx}")

            add_footer(slide, s_spec.get("source", ""), idx, total)

        notes_text = s_spec.get("notes", "")
        if notes_text:
            slide.notes_slide.notes_text_frame.text = notes_text

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(json.dumps({"out": str(out_path), "slides": total}, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Build clean white-and-black academic PPTX.")
    parser.add_argument("--spec", required=True, help="Path to slide specification JSON")
    parser.add_argument("--out", required=True, help="Output .pptx file path")
    parser.add_argument("--font", default=None, help="Override font family (default auto by OS)")
    args = parser.parse_args()

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    build_deck(spec, Path(args.out).resolve(), font_override=args.font)


if __name__ == "__main__":
    main()
