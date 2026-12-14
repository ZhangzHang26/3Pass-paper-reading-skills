#!/usr/bin/env python3
"""Crop high-resolution figure/table/equation regions from a PDF page."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image


def parse_rect(rect_str: str) -> tuple[float, float, float, float]:
    """Parse normalized 'x,y,w,h' string into clamped floats."""
    parts = [float(p.strip()) for p in rect_str.split(",")]
    if len(parts) != 4:
        raise ValueError("Expected --rect format: x,y,w,h (4 comma-separated floats)")
    x, y, w, h = parts
    if w <= 0 or h <= 0:
        raise ValueError("Rect width and height must be positive")
    return x, y, w, h


def render_page_with_pdftoppm(pdf_path: Path, page: int, dpi: int, tmp_dir: Path) -> Path:
    """Render a single 1-indexed PDF page to PNG using pdftoppm."""
    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        raise RuntimeError("pdftoppm not found on PATH")
    out_prefix = tmp_dir / "page_render"
    cmd = [
        pdftoppm,
        "-png",
        "-r",
        str(dpi),
        "-f",
        str(page),
        "-l",
        str(page),
        "-singlefile",
        str(pdf_path),
        str(out_prefix),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"pdftoppm failed ({proc.returncode}): {proc.stderr.strip()}")
    rendered = Path(f"{out_prefix}.png")
    if not rendered.exists():
        raise FileNotFoundError(f"Expected rendered PNG not found: {rendered}")
    return rendered


def render_page_with_fitz(pdf_path: Path, page: int, dpi: int, tmp_dir: Path) -> Path:
    """Fallback renderer if PyMuPDF (fitz) is available."""
    import fitz  # type: ignore

    doc = fitz.open(str(pdf_path))
    if page < 1 or page > len(doc):
        raise ValueError(f"Page {page} out of range (1..{len(doc)})")
    pix = doc[page - 1].get_pixmap(dpi=dpi)
    rendered = tmp_dir / "page_render.png"
    pix.save(str(rendered))
    return rendered


def update_manifest(out_path: Path, entry: dict) -> None:
    """Record cropped asset metadata in sibling manifest.json."""
    manifest_path = out_path.parent / "manifest.json"
    data: list[dict] = []
    if manifest_path.exists():
        try:
            loaded = json.loads(manifest_path.read_text(encoding="utf-8"))
            if isinstance(loaded, list):
                data = loaded
        except json.JSONDecodeError:
            data = []
    data = [item for item in data if item.get("file") != out_path.name]
    data.append(entry)
    manifest_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Crop a normalized region from a PDF page.")
    parser.add_argument("--pdf", required=True, help="Path to source PDF")
    parser.add_argument("--page", required=True, type=int, help="1-indexed page number")
    parser.add_argument("--rect", default=None, help="Normalized x,y,w,h in [0,1]")
    parser.add_argument("--pad", type=float, default=0.015, help="Normalized padding (default 0.015)")
    parser.add_argument("--dpi", type=int, default=300, help="Render DPI (default 300)")
    parser.add_argument("--out", required=True, help="Output PNG path")
    parser.add_argument("--caption", default="", help="Optional figure caption for manifest.json")
    args = parser.parse_args()

    pdf_path = Path(args.pdf).resolve()
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        if shutil.which("pdftoppm"):
            rendered = render_page_with_pdftoppm(pdf_path, args.page, args.dpi, tmp_dir)
        else:
            rendered = render_page_with_fitz(pdf_path, args.page, args.dpi, tmp_dir)

        with Image.open(rendered) as img:
            width, height = img.size
            if args.rect:
                x, y, w, h = parse_rect(args.rect)
                x0_n = max(0.0, x - args.pad)
                y0_n = max(0.0, y - args.pad)
                x1_n = min(1.0, x + w + args.pad)
                y1_n = min(1.0, y + h + args.pad)
                box = (
                    int(round(x0_n * width)),
                    int(round(y0_n * height)),
                    int(round(x1_n * width)),
                    int(round(y1_n * height)),
                )
                cropped = img.crop(box)
            else:
                cropped = img.copy()

            cropped.save(out_path, format="PNG")
            out_w, out_h = cropped.size

    metadata = {
        "file": out_path.name,
        "out": str(out_path),
        "pdf": str(pdf_path),
        "page": args.page,
        "rect": args.rect or "full_page",
        "dpi": args.dpi,
        "width_px": out_w,
        "height_px": out_h,
        "aspect_ratio": round(out_w / out_h, 4) if out_h else 0.0,
        "caption": args.caption,
    }
    update_manifest(out_path, metadata)
    print(json.dumps(metadata, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
