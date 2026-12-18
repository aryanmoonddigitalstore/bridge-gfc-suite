# -*- coding: utf-8 -*-
"""On-Demand Surgical Ultra-HD Region Cropper from Complete Sheet / Vector PDF (`surgical_hd_crop.py` v2.4 — `K-294`).

Implements Kapil Sir's Soul Rule `K-294`:
  Even when pre-cut `8x` / `16x` grid sub-crops exist, any detail spanning a grid seam or requiring
  microscopic clarity (bearings, expansion joints, corbels, end-block flares, stoppers, drainage spouts,
  titleblock cells) can be freshly cropped at full vector/high-DPI resolution directly from the complete
  sheet (`.pdf`, `.png`, `.jpg`, or `.dxf`) using normalized `[x0, y0, x1, y1]` (`0.0..1.0`, top-left origin)
  coordinates!

Usage:
  python -B scripts/surgical_hd_crop.py "<sheet.pdf|sheet.png|sheet.dxf>" \
    --box "0.10,0.08,0.28,0.38" --name "A1_Abutment_Zoom" --out-dir "<dir>" --dpi 600
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from PIL import Image


def render_source_to_pil(src: Path, *, page_index: int = 0, dpi: int = 600) -> Image.Image:
    Image.MAX_IMAGE_PIXELS = None
    ext = src.suffix.lower()
    if ext == ".pdf":
        import pypdfium2 as pdfium
        pdf = pdfium.PdfDocument(str(src))
        page = pdf[page_index]
        scale = float(dpi) / 72.0
        bmp = page.render(scale=scale)
        pil = bmp.to_pil().convert("RGB")
        page.close()
        pdf.close()
        return pil
    if ext in (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"):
        return Image.open(src).convert("RGB")
    if ext == ".dxf":
        import tempfile
        import sys
        skill_root = Path(__file__).resolve().parents[1]
        if str(skill_root) not in sys.path:
            sys.path.insert(0, str(skill_root))
        from components_lib.cad_primitives import render_dxf_dark_and_white
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            wp = td_p / "w.png"
            render_dxf_dark_and_white(src, td_p / "d.png", wp, td_p / "w.pdf", dpi=min(dpi, 450))
            return Image.open(wp).convert("RGB")
    raise ValueError(f"Unsupported sheet format for surgical_hd_crop: {src}")


def cut_surgical_crops(
    src: Path,
    crops: list[tuple[str, tuple[float, float, float, float]]],
    out_dir: Path,
    *,
    page_index: int = 0,
    dpi: int = 600,
    max_px: int = 2200,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    full_im = render_source_to_pil(src, page_index=page_index, dpi=dpi)
    W, H = full_im.size
    saved: list[dict[str, Any]] = []
    for name, (fx0, fy0, fx1, fy1) in crops:
        x0 = max(0, min(W - 2, int(round(fx0 * W))))
        y0 = max(0, min(H - 2, int(round(fy0 * H))))
        x1 = max(x0 + 2, min(W, int(round(fx1 * W))))
        y1 = max(y0 + 2, min(H, int(round(fy1 * H))))
        sub = full_im.crop((x0, y0, x1, y1)).convert("RGB")
        native_wh = list(sub.size)
        if max(sub.size) > max_px:
            sub.thumbnail((max_px, max_px), Image.Resampling.LANCZOS)
        out_p = out_dir / f"{name}.jpg"
        sub.save(out_p, "JPEG", quality=94)
        saved.append({
            "name": name,
            "norm_box_tl": [fx0, fy0, fx1, fy1],
            "native_crop_px": native_wh,
            "saved_px": list(sub.size),
            "path": str(out_p),
        })
    return {
        "ok": True,
        "source": str(src),
        "full_render_px": [W, H],
        "dpi": dpi,
        "crops": saved,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Cut on-demand surgical Ultra-HD crops from a complete sheet (K-294)")
    ap.add_argument("source", help="Path to complete .pdf, .png, .jpg, or .dxf sheet")
    ap.add_argument("--box", action="append", default=[], help="Normalized top-left crop box 'x0,y0,x1,y1' (repeatable)")
    ap.add_argument("--name", action="append", default=[], help="Crop output stem matching each --box")
    ap.add_argument("--out-dir", required=True, help="Output directory for surgical HD JPEG crops")
    ap.add_argument("--page", type=int, default=0, help="0-based PDF page index")
    ap.add_argument("--dpi", type=int, default=600, help="Vector render DPI for PDF/DXF sources")
    ap.add_argument("--max-px", type=int, default=2200, help="Max output pixel dimension")
    args = ap.parse_args()

    pairs: list[tuple[str, tuple[float, float, float, float]]] = []
    for idx, b_str in enumerate(args.box):
        vals = [float(v.strip()) for v in b_str.split(",")]
        if len(vals) != 4:
            raise ValueError(f"Expected 4 floats in --box, got: {b_str}")
        nm = args.name[idx] if idx < len(args.name) else f"surgical_crop_{idx+1:02d}"
        pairs.append((nm, (vals[0], vals[1], vals[2], vals[3])))

    res = cut_surgical_crops(Path(args.source), pairs, Path(args.out_dir), page_index=args.page, dpi=args.dpi, max_px=args.max_px)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
