# -*- coding: utf-8 -*-
"""Reference PDF & DXF Teaching/Learning Analyzer for `bridge-gfc-suite` v2.1 (`learn_from_reference_drawing.py`).

When the user supplies ANY reference PDF or DXF bridge drawing (GAD, Girder Rebar, Pier Rebar,
Abutment Rebar, Pile Cap Rebar, Box Culvert, Steel Composite, etc.) to teach the skill:
  1. For `.dxf` files: deeply inspects layers, ACI/TrueColor palette, DimStyles (`DIMSCALE`, `DIMLFAC`,
     `DIMTXT`, `DIMASZ`, `DIMTMOVE`), real vs scaled geometry extents, text samples, bar-mark patterns,
     RL datum labels, and entity breakdown using `ezdxf`.
  2. For `.pdf` files: extracts text + page dimensions and renders high-res temporary PNG pages into a
     scratch temp directory (for AI Vision inspection — NEVER stored permanently inside the skill!).
  3. Writes a permanent structured learning note into `learned_references/<ref_id>.md`, updates
     `learned_references/catalog.json` and `learned_references/INDEX.md`, and guides registering any
     newly extracted reusable Python component code into `verified_codes/` (CODES ONLY — zero PNG/DXF/PDF!).

Usage:
  python scripts/learn_from_reference_drawing.py "path/to/ref.dxf" --bridge-type PSCI --drawing-kind GAD --title "NHAI 30m PSCI GAD"
  python scripts/learn_from_reference_drawing.py "path/to/ref.pdf" --bridge-type TBEAM --drawing-kind REBAR --title "Haryana PWD T-Beam Girder Rebar" --notes "Bar curtailment at 0.15L, 4-leg stirrups near support"
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[1]
LEARNED_DIR = SKILL_ROOT / "learned_references"
CATALOG_PATH = LEARNED_DIR / "catalog.json"
INDEX_PATH = LEARNED_DIR / "INDEX.md"


def _slug(s: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "_", s.strip()).strip("_").lower()[:48] or "ref_drawing"


def _redact_pii(text: str) -> str:
    """Redact phone numbers, email addresses, and local Windows user paths before persisting reference notes."""
    s = re.sub(r"[A-Za-z]:\\Users\\[^\\\s\"']+", "<LOCAL_PATH>", str(text or ""))
    s = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "<REDACTED_EMAIL>", s)
    s = re.sub(r"(?:\+91[-\s]?)?[6-9]\d{9}\b", "<REDACTED_PHONE>", s)
    return s


def analyze_dxf_reference(dxf_path: Path) -> dict[str, Any]:
    import ezdxf

    doc = ezdxf.readfile(str(dxf_path))
    msp = doc.modelspace()
    entity_counts = Counter(e.dxftype() for e in msp)
    layers_info = []
    for ly in doc.layers:
        layers_info.append({
            "name": ly.dxf.name,
            "aci": int(getattr(ly.dxf, "color", 7)),
            "linetype": str(getattr(ly.dxf, "linetype", "Continuous")),
            "lineweight": int(getattr(ly.dxf, "lineweight", -3)),
        })
    dimstyles_info = []
    for ds in doc.dimstyles:
        dimstyles_info.append({
            "name": ds.dxf.name,
            "dimscale": float(getattr(ds.dxf, "dimscale", 1.0)),
            "dimlfac": float(getattr(ds.dxf, "dimlfac", 1.0)),
            "dimtxt": float(getattr(ds.dxf, "dimtxt", 2.5)),
            "dimasz": float(getattr(ds.dxf, "dimasz", 2.5)),
            "dimtsz": float(getattr(ds.dxf, "dimtsz", 0.0)),
            "dimtmove": int(getattr(ds.dxf, "dimtmove", 0)),
        })
    # Collect representative text & bar-mark patterns
    texts: list[str] = []
    for e in msp:
        if e.dxftype() == "TEXT":
            t = str(getattr(e.dxf, "text", "")).strip()
            if t:
                texts.append(_redact_pii(t))
        elif e.dxftype() == "MTEXT":
            try:
                t = e.plain_text().strip()
                if t:
                    texts.append(_redact_pii(t.replace("\n", " | ")))
            except Exception:
                pass
    bar_callouts = [t for t in texts if re.search(r"(\b\d+\s*[-xX]?\s*(T|Y|DIA|Ø|MM)?\s*\d{2}\b|@\s*\d{2,3}|BAR\s*MARK|STIRRUP|LINK)", t, re.I)][:25]
    rl_labels = [t for t in texts if re.search(r"\b(RL|FRL|HFL|LWL|MSL|SOFFIT|GL|BED|TOE)\b", t, re.I)][:25]
    dims_sample = []
    for e in msp.query("DIMENSION")[:25]:
        dims_sample.append({
            "dimstyle": str(getattr(e.dxf, "dimstyle", "")),
            "text": str(getattr(e.dxf, "text", "")),
            "actual_measurement": round(float(getattr(e.dxf, "actual_measurement", 0.0)), 2),
        })
    layouts = [l.name for l in doc.layouts]
    header_info = {
        "dxfversion": doc.dxfversion,
        "INSUNITS": doc.header.get("$INSUNITS", None),
        "DIMSCALE": doc.header.get("$DIMSCALE", None),
        "DIMLFAC": doc.header.get("$DIMLFAC", None),
        "LTSCALE": doc.header.get("$LTSCALE", None),
        "LWDISPLAY": doc.header.get("$LWDISPLAY", None),
    }
    return {
        "kind": "DXF",
        "source_name": dxf_path.name,
        "header": header_info,
        "layouts": layouts,
        "entity_counts": dict(entity_counts),
        "layers_count": len(layers_info),
        "layers_sample": layers_info[:30],
        "dimstyles": dimstyles_info[:15],
        "dimensions_sample": dims_sample,
        "bar_callouts_sample": bar_callouts,
        "rl_labels_sample": rl_labels,
        "text_count": len(texts),
    }


def analyze_pdf_reference(pdf_path: Path, *, render_preview: bool = True, max_pages: int = 4) -> dict[str, Any]:
    """Analyze a reference PDF drawing; renders temporary PNGs to scratch folder for AI Vision inspection ONLY."""
    page_count = 0
    page_sizes_mm: list[dict[str, float]] = []
    temp_preview_pngs: list[str] = []
    text_snippets: list[str] = []

    try:
        import pypdfium2 as pdfium

        pdf = pdfium.PdfDocument(str(pdf_path))
        page_count = len(pdf)
        tmp_dir = Path(tempfile.mkdtemp(prefix="bridge_ref_pdf_vision_")) if render_preview else None
        for idx in range(min(page_count, max_pages)):
            pg = pdf[idx]
            w_pt, h_pt = pg.get_size()
            page_sizes_mm.append({"page": idx + 1, "w_mm": round(w_pt * 25.4 / 72.0, 1), "h_mm": round(h_pt * 25.4 / 72.0, 1)})
            try:
                tp = pg.get_textpage()
                txt = (tp.get_text_range() or "").strip()
                if txt:
                    text_snippets.append(f"Page {idx+1}: " + _redact_pii(" ".join(txt.split())[:600]))
            except Exception:
                pass
            if tmp_dir is not None:
                bmp = pg.render(scale=2.2)
                pil = bmp.to_pil()
                out_p = tmp_dir / f"{pdf_path.stem}_page_{idx+1}.png"
                pil.save(str(out_p))
                temp_preview_pngs.append(str(out_p))
        pdf.close()
    except Exception as exc:
        text_snippets.append(f"pypdfium2 note: {exc}")

    return {
        "kind": "PDF",
        "source_name": pdf_path.name,
        "page_count": page_count,
        "page_sizes_mm": page_sizes_mm,
        "text_snippets": text_snippets,
        "temp_vision_pngs": temp_preview_pngs,
        "note": "Inspect temp_vision_pngs via Vision, distill findings into structured learning markdown + verified Python code, and NEVER store PNG/PDF copies inside the skill folder!",
    }


def _rebuild_index(catalog: dict[str, Any]) -> None:
    refs = list(catalog.get("references") or [])
    lines = [
        "# Bridge GFC Suite — Learned Reference Drawings Index (`learned_references/INDEX.md`)",
        "",
        "> **USER-TAUGHT REFERENCE LEARNING SYSTEM (Kapil Sir, 2026-12-15):**",
        "> Structured learnings distilled from user-provided PDF & DXF reference drawings. Raw PDF/DXF/PNG files are NEVER stored here — ONLY crisp engineering rules, drafting conventions, and links to reusable verified Python component codes in `verified_codes/`.",
        "",
        "---",
        "",
        "## Learned Reference Catalog",
        "",
        "| Ref ID | Date | Source Type | Bridge Type | Drawing Kind | Learning File | Linked Verified Code(s) |",
        "|---|---|---|---|---|---|---|",
    ]
    if not refs:
        lines.append("| *(None yet)* | — | — | — | — | — | — |")
    else:
        for r in refs:
            codes = ", ".join(f"`{c}`" for c in (r.get("linked_codes") or [])) or "—"
            lines.append(
                f"| `{r['ref_id']}` | {r['date']} | {r['source_kind']} | `{r['bridge_type']}` | `{r['drawing_kind']}` | [{r['md_file']}]({r['md_file']}) | {codes} |"
            )
    INDEX_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def record_reference_learning(
    ref_path: Path,
    *,
    bridge_type: str,
    drawing_kind: str,
    title: str,
    notes: str = "",
    linked_codes: list[str] | None = None,
    render_pdf_preview: bool = True,
) -> dict[str, Any]:
    LEARNED_DIR.mkdir(parents=True, exist_ok=True)
    ext = ref_path.suffix.lower()
    if ext == ".dxf":
        analysis = analyze_dxf_reference(ref_path)
    elif ext == ".pdf":
        analysis = analyze_pdf_reference(ref_path, render_preview=render_pdf_preview)
    else:
        raise ValueError(f"Unsupported reference file type '{ext}'. Expected .dxf or .pdf.")

    today = dt.date.today().strftime("%Y-%m-%d")
    ref_id = f"{today.replace('-', '')}_{_slug(bridge_type)}_{_slug(drawing_kind)}_{_slug(title)}"
    md_name = f"{ref_id}.md"
    md_path = LEARNED_DIR / md_name

    md_lines = [
        f"# Reference Learning: {title}",
        "",
        f"- **Ref ID:** `{ref_id}`",
        f"- **Date Learned:** `{today}`",
        f"- **Source File Analyzed:** `{ref_path.name}` (`{analysis['kind']}` — raw file NOT copied into skill)",
        f"- **Bridge Type:** `{bridge_type.upper()}`",
        f"- **Drawing Kind:** `{drawing_kind.upper()}`",
        f"- **Linked Verified Code(s):** `{', '.join(linked_codes or []) or 'Pending code extraction'}`",
        "",
        "---",
        "",
        "## 1. Key Engineering & Drafting Learnings",
        notes.strip() if notes.strip() else "_Add Vision/Engineering takeaways from this reference drawing here._",
        "",
        "## 2. Extracted Technical Profile",
        "```json",
        json.dumps({k: v for k, v in analysis.items() if k != "temp_vision_pngs"}, indent=2, ensure_ascii=False),
        "```",
        "",
        "## 3. Next Reuse Action",
        "- Reuse conventions above whenever generating matching bridge/view drawings.",
        "- If a new reusable component drawing pattern was learned, save its parameterized `.py` generator in `components_lib/` or `scripts/` and register it via `python scripts/skill_evolver.py register-verified-code ...`.",
    ]
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8")) if CATALOG_PATH.exists() else {"schema_version": "2.1", "references": []}
    refs = [r for r in catalog.get("references", []) if r.get("ref_id") != ref_id]
    refs.append({
        "ref_id": ref_id,
        "date": today,
        "title": title,
        "source_name": ref_path.name,
        "source_kind": analysis["kind"],
        "bridge_type": bridge_type.upper(),
        "drawing_kind": drawing_kind.upper(),
        "md_file": md_name,
        "linked_codes": list(linked_codes or []),
    })
    catalog["references"] = refs
    catalog["updated_at"] = today
    CATALOG_PATH.write_text(json.dumps(catalog, indent=2, ensure_ascii=False), encoding="utf-8")
    _rebuild_index(catalog)

    return {
        "ok": True,
        "ref_id": ref_id,
        "md_path": str(md_path),
        "index_path": str(INDEX_PATH),
        "source_kind": analysis["kind"],
        "temp_vision_pngs": analysis.get("temp_vision_pngs", []),
        "summary_stats": {
            "layers_count": analysis.get("layers_count"),
            "page_count": analysis.get("page_count"),
            "text_count": analysis.get("text_count"),
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Analyze & permanently learn from user-provided PDF or DXF bridge reference drawings")
    ap.add_argument("ref_path", help="Path to user-provided reference .dxf or .pdf file")
    ap.add_argument("--bridge-type", required=True, help="e.g. PSCI, TBEAM, SLAB, SPLATE, BOX, BOXB, MIXED")
    ap.add_argument("--drawing-kind", required=True, help="e.g. GAD, GIRDER_REBAR, PIER_REBAR, ABUTMENT_REBAR, PILE_CAP_REBAR")
    ap.add_argument("--title", required=True, help="Short descriptive title of this reference")
    ap.add_argument("--notes", default="", help="Key engineering/drafting rules distilled from inspecting this reference")
    ap.add_argument("--linked-codes", default="", help="Comma-separated verified_codes IDs updated or created from this reference")
    ap.add_argument("--no-pdf-preview", action="store_true")
    args = ap.parse_args()

    codes = [c.strip() for c in args.linked_codes.split(",") if c.strip()]
    res = record_reference_learning(
        Path(args.ref_path),
        bridge_type=args.bridge_type,
        drawing_kind=args.drawing_kind,
        title=args.title,
        notes=args.notes,
        linked_codes=codes,
        render_pdf_preview=not args.no_pdf_preview,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
