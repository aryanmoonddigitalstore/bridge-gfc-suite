# -*- coding: utf-8 -*-
"""Modular Floating-Component Builder & Dynamic ISO A1/A3 GFC Sheet Composer (`bridge-gfc-suite` v2.3).

Architecture (Kapil Sir Requirement — Modular Sheet-Independent Component Templates):
  STAGE 1A — Component-First Independent Build (`01_Components/<comp_id>/`):
      Executes every active component program listed in `normalized_bridge_project.json`
      via `components_lib/PROGRAM_REGISTRY.json`. Each component builds pure `1:1 mm`
      sheet-independent `FloatingView` objects and emits:
        - `<comp_id>_1to1.dxf`  (AutoCAD R2018 1:1 mm pure component drawing)
        - `<comp_id>_1to1.lsp`  (OSNAP-safe AutoLISP script)
        - `<comp_id>_bbs.json`  (Component IS:2502 BBS + Ast_req compliance + fab rows)

  STAGE 1B — Dynamic Multi-Component Sheet Combination (`02_Combined_GFC_Sheets/`):
      Combines floating component views onto ISO A1 (`841x594`), A3 (`420x297`), or
      A0 (`1189x841`) Consultant GFC Sheets using scale-aware bounding boxes (`bbox_at_scale`)
      for guaranteed ZERO inter-view text bleed, complete K-285 Right Schedule Tower
      (IS:2502 Vector BBS, Steel Fab Schedule, Ast_req Compliance, IRC:83 Seat-Qualified
      Bearings, Design Basis, IRC:112 Ld/L0/Hook Table, and Boxed Engineering Notes),
      and two-way bidirectional mark-parity tracking!
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import importlib
import json
import math
import sys
import textwrap
from pathlib import Path
from typing import Any

from ezdxf.enums import TextEntityAlignment

SKILL_DIR = Path(__file__).resolve().parent.parent
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))

from components_lib.cad_primitives import (
    FloatingView,
    dxf_clean_txt,
    emit_view_to_dxf_and_lsp,
    init_dxf_doc,
    lsp_esc,
    lsp_footer,
    lsp_header,
    render_dxf_dark_and_white,
)
from scripts.ingest_v2_handover import ld_mm

PAPER_SIZES_MM: dict[str, tuple[float, float]] = {
    "A0": (1189.0, 841.0),
    "A1": (841.0, 594.0),
    "A2": (594.0, 420.0),
    "A3": (420.0, 297.0),
}

STD_SCALES = (10, 15, 20, 25, 30, 40, 50, 60, 75, 100, 125, 150, 200, 250, 300, 400, 500, 600, 750, 1000)


def _sf(v: Any, d: float = 0.0) -> float:
    try:
        if v is None or v == "":
            return d
        return float(v)
    except Exception:
        return d


def _fmt_rl(v: Any) -> str:
    try:
        if v is None or v == "" or str(v).strip() in ("—", "-", "N/A"):
            return "-"
        return f"{float(v):.2f}"
    except Exception:
        return "-"


def _load_registry() -> dict[str, dict[str, Any]]:
    reg_p = SKILL_DIR / "components_lib" / "PROGRAM_REGISTRY.json"
    data = json.loads(reg_p.read_text(encoding="utf-8"))
    return {p["id"]: p for p in data.get("programs") or []}


def _load_style_profile(style_id: str) -> dict[str, Any]:
    idx_p = SKILL_DIR / "styles" / "STYLE_INDEX.json"
    if not idx_p.exists():
        return {"style_id": style_id, "titleblock_layout": "bottom_strip", "paper_name": "A1"}
    idx = json.loads(idx_p.read_text(encoding="utf-8"))
    styles = idx.get("styles") or {}
    meta = styles.get(style_id) or styles.get(idx.get("active_default_style", "design_line_consultant_a1")) or {}
    return {
        "style_id": meta.get("style_id", style_id),
        "display_name": meta.get("display_name", "Design Line Consultant A1"),
        "paper_name": meta.get("paper_name", "A1"),
        "titleblock_layout": meta.get("titleblock_layout", "bottom_strip"),
        "bubble_shape": meta.get("bubble_shape", "circle"),
    }


def _dline(msp: Any, lsp: list[str], x1: float, y1: float, x2: float, y2: float, layer: str = "TABLE_GRID") -> None:
    msp.add_lwpolyline([(x1, y1), (x2, y2)], close=False, dxfattribs={"layer": layer})
    lsp.append(f'(dl-line "{layer}" {x1:.2f} {y1:.2f} {x2:.2f} {y2:.2f})')


def _drect(msp: Any, lsp: list[str], x: float, y: float, w: float, h: float, layer: str = "TABLE_GRID") -> None:
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": layer})
    v_str = " ".join(f"(list {p[0]:.2f} {p[1]:.2f} 0.0)" for p in pts)
    lsp.append(f'(dl-bpoly "{layer}" (list {v_str}) 1)')


def _clean_trunc(txt: Any, max_len: int) -> str:
    s = dxf_clean_txt(txt).strip()
    if len(s) > max_len:
        cut = s[:max_len]
        if " " in cut and len(cut) - cut.rfind(" ") <= 7:
            cut = cut[:cut.rfind(" ")]
        s = cut.rstrip(" (-|/,")
    if s.count("(") > s.count(")"):
        s = s.rsplit("(", 1)[0].rstrip(" -|/")
    return s


def _dtext(
    msp: Any,
    lsp: list[str],
    x: float,
    y: float,
    txt: str,
    h: float,
    layer: str = "TEXT_NOTE",
    align: TextEntityAlignment = TextEntityAlignment.MIDDLE_LEFT,
) -> None:
    s = dxf_clean_txt(txt).strip()
    if not s:
        return
    msp.add_text(s, dxfattribs={"layer": layer, "height": h}).set_placement((x, y), align=align)
    lsp.append(f'(dl-text "{layer}" {x:.2f} {y:.2f} {h:.2f} 0.0 "{lsp_esc(s)}")')


def _draw_is2502_shape_sketch(
    msp: Any,
    lsp: list[str],
    shape_code: str,
    x: float,
    y: float,
    w: float,
    h: float,
    layer: str = "REBAR_MAIN",
) -> None:
    """Draw crisp vector IS:2502 bar-shape mini-diagram inside a BBS table cell (skips blank TOTAL rows!)."""
    sc = str(shape_code or "").strip()
    if not sc or sc == "-":
        return
    x0, x1 = x + 0.14 * w, x + 0.86 * w
    y0, y1 = y + 0.20 * h, y + 0.80 * h
    ym = 0.5 * (y0 + y1)
    xm = 0.5 * (x0 + x1)
    pts: list[tuple[float, float]] = []
    closed = False

    if sc == "00":
        pts = [(x0, ym), (x1, ym)]
    elif sc in ("11", "12"):
        pts = [(x0 + 0.10 * w, y1), (x0 + 0.10 * w, y0), (x1, y0)]
    elif sc == "25":
        pts = [(x0, y1), (x0 + 0.16 * w, y0), (x1 - 0.16 * w, y0), (x1, y1)]
    elif sc in ("21", "37"):
        pts = [(x0, y1), (x0, y0), (x1, y0), (x1, y1)]
    elif sc in ("38", "39"):
        pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    elif sc == "51":
        pts = [(x0 + 0.14 * w, y0), (x1 - 0.14 * w, y0), (x1 - 0.14 * w, y1), (x0 + 0.14 * w, y1)]
        closed = True
        cx_h, cy_h = x1 - 0.14 * w, y1
        _dline(msp, lsp, cx_h, cy_h, cx_h - 0.16 * w, cy_h - 0.24 * h, layer="REBAR_STIRRUP")
        _dline(msp, lsp, cx_h - 0.05 * w, cy_h, cx_h - 0.21 * w, cy_h - 0.19 * h, layer="REBAR_STIRRUP")
        layer = "REBAR_STIRRUP"
    elif sc == "55":
        # IRC:5 NJ sloped crash-barrier loop with inward bottom 90-deg hooks
        pts = [
            (x0 + 0.26 * w, y0),
            (x0 + 0.10 * w, y0),
            (x0 + 0.10 * w, y0 + 0.22 * h),
            (x0 + 0.34 * w, y0 + 0.52 * h),
            (x0 + 0.44 * w, y1),
            (x1 - 0.10 * w, y1),
            (x1 - 0.10 * w, y0 + 0.08 * h),
            (x1 - 0.28 * w, y0 + 0.08 * h),
        ]
        layer = "REBAR_DIST"
    elif sc == "60":
        # Continuous 3-leg S-bend serpentine bursting mesh
        ya, yb, yc = y0, ym, y1
        pts = [
            (x0 + 0.08 * w, ya), (x1 - 0.08 * w, ya),
            (x1 - 0.08 * w, yb), (x0 + 0.08 * w, yb),
            (x0 + 0.08 * w, yc), (x1 - 0.08 * w, yc),
        ]
        layer = "REBAR_STIRRUP"
    elif sc == "67":
        r = min(0.32 * h, 0.23 * w)
        msp.add_circle((xm, ym), r, dxfattribs={"layer": "REBAR_STIRRUP"})
        lsp.append(f'(dl-circle "REBAR_STIRRUP" {xm:.2f} {ym:.2f} {r:.2f})')
        _dline(msp, lsp, xm + 0.7 * r, ym + 0.7 * r, xm + 0.15 * r, ym + 0.20 * r, layer="REBAR_STIRRUP")
        _dline(msp, lsp, xm + 0.85 * r, ym + 0.5 * r, xm + 0.30 * r, ym + 0.05 * r, layer="REBAR_STIRRUP")
        return
    elif sc == "77":
        pts = [(x1, y1), (x0, y1), (x0, y0), (x1, y0)]
        layer = "REBAR_STIRRUP"
    else:
        pts = [(x0, y1), (x0, y0), (x1, y0), (x1, y1)]

    if len(pts) >= 2:
        msp.add_lwpolyline(pts, close=closed, dxfattribs={"layer": layer})
        v_str = " ".join(f"(list {p[0]:.2f} {p[1]:.2f} 0.0)" for p in pts)
        lsp.append(f'(dl-bpoly "{layer}" (list {v_str}) {1 if closed else 0})')


def _draw_sheet_frame_and_titleblock(
    msp: Any,
    lsp: list[str],
    pw: float,
    ph: float,
    k: float,
    *,
    norm: dict[str, Any],
    sheet_no: str,
    total_sheets: int,
    sheet_title: str,
    scales_str: str,
    drg_prefix: str,
    issue_date: str,
) -> tuple[float, float, float, float, float, float, float, float]:
    """Draw ISO Outer Border, Inner Working Border & Bottom Consultant Titleblock (zero word chopping!)."""
    m_out = 10.0 * k
    m_in = 14.0 * k
    tb_h = 52.0 * k
    tower_w = 238.0 * k

    _drect(msp, lsp, 0.0, 0.0, pw, ph, layer="CONC_HIDDEN")
    _drect(msp, lsp, m_out, m_out, pw - 2 * m_out, ph - 2 * m_out, layer="BORDER")
    _drect(msp, lsp, m_in, m_in, pw - 2 * m_in, ph - 2 * m_in, layer="BORDER")

    ix0, iy0 = m_in, m_in
    iw = pw - 2 * m_in
    ih = ph - 2 * m_in
    _dline(msp, lsp, ix0, iy0 + tb_h, ix0 + iw, iy0 + tb_h, layer="TITLEBLOCK")

    tx0 = ix0 + iw - tower_w
    ty0 = iy0 + tb_h
    th = ih - tb_h
    _dline(msp, lsp, tx0, ty0, tx0, ty0 + th, layer="TITLEBLOCK")

    pm = norm.get("project_meta") or {}
    bs = norm.get("bridge_summary") or {}
    has_steel = any(bool(s.get("is_steel")) for s in (norm.get("spans") or []))
    cols = [0.21, 0.24, 0.22, 0.13, 0.10, 0.10]
    cx = ix0
    cell_xs = [cx]
    for f in cols:
        cx += iw * f
        cell_xs.append(cx)
    for xdiv in cell_xs[1:-1]:
        _dline(msp, lsp, xdiv, iy0, xdiv, iy0 + tb_h, layer="TITLEBLOCK")
    _dline(msp, lsp, cell_xs[0], iy0 + tb_h * 0.50, cell_xs[6], iy0 + tb_h * 0.50, layer="TITLEBLOCK")

    # Col 1: Client & Project
    _dtext(msp, lsp, cell_xs[0] + 3 * k, iy0 + tb_h * 0.85, "CLIENT / AUTHORITY:", 1.9 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cell_xs[0] + 3 * k, iy0 + tb_h * 0.64, _clean_trunc(pm.get("client_name", "CLIENT"), 38), 2.35 * k, "TEXT_TITLE")
    _dtext(msp, lsp, cell_xs[0] + 3 * k, iy0 + tb_h * 0.36, "PROJECT:", 1.9 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cell_xs[0] + 3 * k, iy0 + tb_h * 0.16, _clean_trunc(pm.get("project_name", "HIGHWAY BRIDGE"), 40), 2.35 * k, "TEXT_TITLE")

    # Col 2: Consultant & Material/Code Basis (conditional steel_grade — never leak E350 on pure RCC!)
    _dtext(msp, lsp, cell_xs[1] + 3 * k, iy0 + tb_h * 0.85, "STRUCTURAL CONSULTANT:", 1.9 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cell_xs[1] + 3 * k, iy0 + tb_h * 0.64, _clean_trunc(pm.get("consultant_name", "AAKLAN INFRA CONSULTANCY"), 38), 2.55 * k, "TEXT_TITLE")
    st_part = f" | {bs.get('steel_grade', 'E350')}" if has_steel else ""
    spec_str = (
        f"M{bs.get('fck_super_mpa', 40)}/M{bs.get('fck_deck_mpa', 35)}/M{bs.get('fck_sub_mpa', 35)} | "
        f"{bs.get('rebar_grade', 'Fe500D')}{st_part} | IRC:5/6/78/112"
    )
    _dtext(msp, lsp, cell_xs[1] + 3 * k, iy0 + tb_h * 0.36, "MATERIAL & CODE BASIS:", 1.9 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cell_xs[1] + 3 * k, iy0 + tb_h * 0.16, _clean_trunc(spec_str, 48), 2.0 * k, "TEXT_NOTE")

    # Col 3: 2-Line Word-Wrapped Drawing Title + Bridge Configuration
    _dtext(msp, lsp, cell_xs[2] + 3 * k, iy0 + tb_h * 0.88, "DRAWING TITLE:", 1.85 * k, "TEXT_NOTE")
    t_lines = textwrap.wrap(dxf_clean_txt(sheet_title).strip(), width=34)[:2]
    if len(t_lines) == 1:
        _dtext(msp, lsp, cell_xs[2] + 3 * k, iy0 + tb_h * 0.65, t_lines[0], 2.25 * k, "TEXT_TITLE")
    elif len(t_lines) >= 2:
        _dtext(msp, lsp, cell_xs[2] + 3 * k, iy0 + tb_h * 0.72, t_lines[0], 2.05 * k, "TEXT_TITLE")
        _dtext(msp, lsp, cell_xs[2] + 3 * k, iy0 + tb_h * 0.57, _clean_trunc(t_lines[1], 36), 2.05 * k, "TEXT_TITLE")
    spans_desc = f"{bs.get('num_spans', len(norm['spans']))} SPAN(S) | W={bs.get('overall_width_m', 8.5):.2f}m | SKEW={bs.get('skew_deg', 0):.0f} DEG"
    _dtext(msp, lsp, cell_xs[2] + 3 * k, iy0 + tb_h * 0.36, "BRIDGE CONFIGURATION:", 1.9 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cell_xs[2] + 3 * k, iy0 + tb_h * 0.16, _clean_trunc(spans_desc, 40), 2.05 * k, "TEXT_NOTE")

    # Col 4: Drawing No & Status
    drg_no = f"{drg_prefix}-{sheet_no}"
    _dtext(msp, lsp, cell_xs[3] + 3 * k, iy0 + tb_h * 0.85, "DRAWING NO.:", 1.9 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cell_xs[3] + 3 * k, iy0 + tb_h * 0.64, _clean_trunc(drg_no, 20), 2.35 * k, "TEXT_TITLE")
    _dtext(msp, lsp, cell_xs[3] + 3 * k, iy0 + tb_h * 0.36, "STAGE / STATUS:", 1.9 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cell_xs[3] + 3 * k, iy0 + tb_h * 0.16, "GOOD FOR CONSTRUCTION", 1.95 * k, "TEXT_NOTE")

    # Col 5: Scale & Units
    _dtext(msp, lsp, cell_xs[4] + 3 * k, iy0 + tb_h * 0.85, "SCALE:", 1.9 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cell_xs[4] + 3 * k, iy0 + tb_h * 0.64, _clean_trunc(scales_str, 17), 2.2 * k, "TEXT_TITLE")
    _dtext(msp, lsp, cell_xs[4] + 3 * k, iy0 + tb_h * 0.36, "ALL DIMS:", 1.9 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cell_xs[4] + 3 * k, iy0 + tb_h * 0.16, "IN MILLIMETRES", 1.95 * k, "TEXT_NOTE")

    # Col 6: Date & Sheet Index (S01 OF S08)
    _dtext(msp, lsp, cell_xs[5] + 3 * k, iy0 + tb_h * 0.85, "ISSUE DATE:", 1.9 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cell_xs[5] + 3 * k, iy0 + tb_h * 0.64, issue_date, 2.15 * k, "TEXT_TITLE")
    _dtext(msp, lsp, cell_xs[5] + 3 * k, iy0 + tb_h * 0.36, "REV / SHEET:", 1.9 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cell_xs[5] + 3 * k, iy0 + tb_h * 0.16, f"R0 | {sheet_no}/S{total_sheets:02d}", 2.05 * k, "TEXT_TITLE")

    vx0, vy0 = ix0, ty0
    vw, vh = tx0 - ix0, th
    return (vx0, vy0, vw, vh, tx0, ty0, tower_w, th)


def _format_seat_support(raw_sup: Any) -> str:
    s = str(raw_sup or "").strip()
    low = s.lower()
    base = s.split("(", 1)[0].strip()[:8]
    if "left" in low or "span 1" in low or "-l" in low:
        return f"{base}-L"
    if "right" in low or "span 2" in low or "span 3" in low or "-r" in low:
        return f"{base}-R"
    return base


def _resolve_bearing_type_for_row(br: dict[str, Any], spans: list[dict[str, Any]], idx_b: int) -> str:
    explicit = str(br.get("bearing_type") or "").strip().upper()
    if explicit and explicit not in ("AUTO", "NONE"):
        return explicit[:10]
    sp_idx = br.get("span_index")
    if sp_idx is not None:
        try:
            si = max(0, min(len(spans) - 1, int(sp_idx) - 1))
            return str(spans[si].get("brg_type") or "ELAST")[:10]
        except Exception:
            pass
    # Map bearing row sequence (2 seats per span: Left & Right end of each span)
    est_sp = min(len(spans) - 1, idx_b // 2)
    return str(spans[est_sp].get("brg_type") or "ELAST")[:10]


def _draw_right_tower(
    msp: Any,
    lsp: list[str],
    tx0: float,
    ty0: float,
    tw: float,
    th: float,
    k: float,
    *,
    norm: dict[str, Any],
    bbs_rows: list[dict[str, Any]],
    comp_rows: list[dict[str, Any]],
    fab_rows: list[dict[str, Any]],
    cids: list[str],
    is_gad: bool = False,
    include_bearings: bool = False,
) -> None:
    """Render complete K-285 Right Schedule Tower with zero overflow and zero dead whitespace."""
    pad = 4.0 * k
    x0 = tx0 + pad
    w = tw - 2 * pad
    y_cur = ty0 + th - pad
    y_min = ty0 + pad
    bs = norm["bridge_summary"]
    spans = norm["spans"]
    has_steel = any(bool(s.get("is_steel")) for s in spans)

    def _section_banner(title: str) -> bool:
        nonlocal y_cur
        bh = 7.0 * k
        if y_cur - bh < y_min:
            return False
        _drect(msp, lsp, x0, y_cur - bh, w, bh, layer="TITLEBLOCK")
        _dtext(msp, lsp, x0 + 2.8 * k, y_cur - 0.5 * bh, title, 2.2 * k, "TEXT_TITLE")
        y_cur -= (bh + 1.2 * k)
        return True

    def _draw_grid_table(headers: list[str], widths: list[float], rows: list[list[str]], row_h: float, shape_col: int = -1, min_reserve: float = 18.0) -> None:
        nonlocal y_cur
        hh = 6.2 * k
        if y_cur - hh - row_h < y_min:
            return
        cx = x0
        _drect(msp, lsp, x0, y_cur - hh, w, hh, layer="TABLE_GRID")
        for idx, (hdr, cw) in enumerate(zip(headers, widths)):
            if idx > 0:
                _dline(msp, lsp, cx, y_cur, cx, y_cur - hh, layer="TABLE_GRID")
            _dtext(msp, lsp, cx + 1.3 * k, y_cur - 0.5 * hh, hdr, 1.80 * k, "TEXT_TITLE")
            cx += cw
        y_cur -= hh
        for r in rows:
            if y_cur - row_h < y_min + min_reserve * k:
                break
            _drect(msp, lsp, x0, y_cur - row_h, w, row_h, layer="TABLE_GRID")
            cx = x0
            for idx, (val, cw) in enumerate(zip(r, widths)):
                if idx > 0:
                    _dline(msp, lsp, cx, y_cur, cx, y_cur - row_h, layer="TABLE_GRID")
                if idx == shape_col:
                    _draw_is2502_shape_sketch(msp, lsp, val, cx, y_cur - row_h, cw, row_h)
                else:
                    max_chars = max(5, int(cw / (1.32 * k)))
                    _dtext(msp, lsp, cx + 1.2 * k, y_cur - 0.5 * row_h, _clean_trunc(val, max_chars), 1.72 * k, "TEXT_NOTE")
                cx += cw
            y_cur -= row_h
        y_cur -= 3.5 * k

    # 1. GAD Schedules (Salient Features + RL Matrix + Hydraulics/Foundation Summary + Bearings)
    if is_gad:
        if _section_banner("SALIENT BRIDGE FEATURES"):
            span_txt = ", ".join(f"{s['L_c2c_m']:.1f}m({s['bridge_type']})" for s in spans)
            reinf_str = f"{bs.get('rebar_grade', 'Fe500D')} (IS:1786)" + (f" | {bs.get('steel_grade', 'E350')}" if has_steel else "")
            sf_rows = [
                ["Bridge Type", str(bs.get("bridge_type", "BRIDGE"))],
                ["Span Arrangement", f"{bs.get('num_spans', len(spans))} Spans: {span_txt}"],
                ["Total Length", f"{sum(float(s['L_c2c_m']) for s in spans):.2f} m C/C Expansion"],
                ["Deck / C-Way", f"{bs.get('overall_width_m', 8.5):.2f} m O/O | {bs.get('carriageway_m', 7.5):.2f} m C/W"],
                ["Concrete Grades", f"Super M{bs.get('fck_super_mpa', 40)} | Deck M{bs.get('fck_deck_mpa', 35)} | Sub M{bs.get('fck_sub_mpa', 35)}"],
                ["Steel / Rebar", reinf_str],
                ["Skew / Camber", f"Skew {bs.get('skew_deg', 0):.0f} Deg | Camber 2.5% ({bs.get('camber_type', 'two_way')})"],
                ["Live Load & Code", "IRC:6 Class 70R / Class A | IRC:112-2020"],
            ]
            _draw_grid_table(["PARAMETER", "SPECIFICATION"], [0.34 * w, 0.66 * w], sf_rows, 6.4 * k)

        lvls = norm.get("vertical_levels_matrix") or []
        if lvls and _section_banner("VERTICAL RL DATUM MATRIX (m)"):
            rl_rows = []
            for lv in lvls[:6]:
                sup_short = str(lv.get("support", "")).split("(", 1)[0].strip()[:10]
                rl_rows.append([
                    sup_short,
                    _fmt_rl(lv.get("frl_m")),
                    _fmt_rl(lv.get("soffit_rl_m")),
                    _fmt_rl(lv.get("gl_m")),
                    _fmt_rl(lv.get("founding_toe_rl_m")),
                ])
            _draw_grid_table(
                ["SUPPORT", "FRL", "SOFFIT", "GL/BED", "TOE RL"],
                [0.24 * w, 0.19 * w, 0.19 * w, 0.19 * w, 0.19 * w],
                rl_rows,
                6.0 * k,
            )

        fnds = norm.get("foundations") or []
        if fnds and _section_banner("FOUNDATION & HYDRAULIC SCHEDULE"):
            fh_rows: list[list[str]] = []
            hfl_v = next((lv.get("hfl_rl_m") for lv in lvls if _fmt_rl(lv.get("hfl_rl_m")) != "-"), None)
            scr_v = next((lv.get("scour_rl_m") for lv in lvls if _fmt_rl(lv.get("scour_rl_m")) != "-"), None)
            if hfl_v is not None:
                fh_rows.append(["Design HFL / Scour", f"HFL {_fmt_rl(hfl_v)} m | Scour {_fmt_rl(scr_v)} m"])
            for f in fnds:
                lbl_f = "Pier Fnd" if "pier" in f["profile_id"] else "Abut Fnd"
                if f["kind"] == "pile":
                    fh_rows.append([
                        lbl_f,
                        f"{f['n_long']}x{f['n_trans']} DIA {int(f['Dp_m']*1000)} Piles (L={f['pile_len_m']:.1f}m), Cap {f['cap_w_long_m']:.2f}x{f['cap_l_trans_m']:.2f}x{f['cap_h_m']:.2f}m",
                    ])
                else:
                    fh_rows.append([lbl_f, f"{f['kind'].upper()} {f.get('B_m', 5.5):.2f}x{f.get('L_m', 8.5):.2f}x{f.get('tc_m', 1.1):.2f}m + 150 PCC"])
            _draw_grid_table(["ELEMENT", "DESIGN SPECIFICATION"], [0.30 * w, 0.70 * w], fh_rows, 6.2 * k)

    # 2. IS:2502 Bar Bending Schedule Table WITH Vector Bar-Shape Sketches (blank shape on TOTAL row!)
    if bbs_rows and _section_banner("IS:2502 BAR BENDING SCHEDULE (SHEET SYNCED)"):
        tot_wt = sum(float(r.get("total_weight_kg") or 0.0) for r in bbs_rows)
        t_rows = []
        for r in bbs_rows[:18]:
            t_rows.append([
                str(r["bar_mark"]),
                str(r["shape_code"]),
                f"T{r['dia_mm']}",
                str(r["spacing_or_nos"]),
                str(r["bars_total"]),
                str(r["cut_length_mm"]),
                f"{float(r['total_weight_kg']):.0f}",
            ])
        t_rows.append(["TOTAL", "", str(bs.get("rebar_grade", "Fe500D")), f"{len(bbs_rows)} MARKS", "-", f"{tot_wt/1000.0:.2f} MT", f"{tot_wt:.0f}"])
        _draw_grid_table(
            ["MK", "SHAPE", "DIA", "SPC/NOS", "QTY", "CUT mm", "WT kg"],
            [0.10 * w, 0.16 * w, 0.10 * w, 0.24 * w, 0.12 * w, 0.14 * w, 0.14 * w],
            t_rows,
            7.4 * k,
            shape_col=1,
        )

    # 3. Structural Steel Fabrication Table (for Steel Composite Spans)
    if fab_rows and _section_banner("STRUCTURAL STEEL FABRICATION SCHEDULE"):
        tot_st = sum(float(r.get("weight_kg") or 0.0) for r in fab_rows)
        f_rows = [[str(r["mark"]), str(r["item"]), str(r["qty"]), f"{float(r['weight_kg']):.0f}"] for r in fab_rows[:10]]
        f_rows.append(["TOTAL", f"STRUCTURAL STEEL ({bs.get('steel_grade', 'E350')})", "-", f"{tot_st/1000.0:.2f} MT"])
        _draw_grid_table(
            ["MARK", "PLATE / ELEMENT DESCRIPTION", "QTY", "WT (kg)"],
            [0.14 * w, 0.54 * w, 0.12 * w, 0.20 * w],
            f_rows,
            6.4 * k,
        )

    # 4. Ast_prov >= Ast_req Structural Compliance Table
    if comp_rows and _section_banner("STEEL COMPLIANCE (Ast_req vs PROVIDED)"):
        c_rows = [
            [str(r.get("zone", "")), str(r.get("required", "")), str(r.get("provided", "")), f"{_sf(r.get('dc')):.2f} {r.get('status', 'PASS')}"]
            for r in comp_rows[:8]
        ]
        _draw_grid_table(
            ["ZONE", "REQUIRED", "PROVIDED", "D/C"],
            [0.24 * w, 0.22 * w, 0.38 * w, 0.16 * w],
            c_rows,
            6.2 * k,
        )

    # 5. Live Bearing Reactions Table (Seat-Qualified P1-L / P1-R & True Per-Span Bearing Type!)
    brg_rows = norm.get("bearing_reactions") or []
    if (include_bearings or is_gad) and brg_rows and _section_banner("BEARING REACTION SCHEDULE (IRC:83)"):
        b_tbl = []
        for bi, br in enumerate(brg_rows[:8]):
            sup_qual = _format_seat_support(br.get("support", ""))
            btype = _resolve_bearing_type_for_row(br, spans, bi)
            v_uls = _sf(br.get("Fz_ULS_max_kN") or br.get("V_uls_kN") or br.get("V_max_uls_kN"))
            h_uls = _sf(br.get("Fx_long_kN") or br.get("H_long_uls_kN"))
            nos_b = br.get("num_bearings") or br.get("count_per_line") or br.get("nos") or spans[0]["nG"]
            b_tbl.append([sup_qual, btype, f"{v_uls:.0f}", f"{h_uls:.0f}", str(nos_b)])
        _draw_grid_table(
            ["SEAT", "TYPE", "V_ULS kN", "H_ULS kN", "NOS"],
            [0.22 * w, 0.26 * w, 0.20 * w, 0.20 * w, 0.12 * w],
            b_tbl,
            5.9 * k,
        )

    # 6. K-285 Pillar 2: Design Basis Summary & IRC:112 Ld / Lap L0 / Hook Reference Table on Rebar/Fab Sheets!
    if (not is_gad) and (y_cur - 75.0 * k > y_min):
        is_fnd_sh = any("foundation" in c for c in cids)
        is_sub_sh = any(c in ("pier_cap_shaft", "abutment_wings") for c in cids)
        is_dk_sh = any("deck" in c for c in cids)
        fck_act = int(bs.get("fck_sub_mpa", 35) if (is_fnd_sh or is_sub_sh) else (bs.get("fck_deck_mpa", 35) if is_dk_sh else bs.get("fck_super_mpa", 40)))
        cov_map = bs.get("covers_mm") or {}
        cov_act = int(cov_map.get("fnd", 75) if is_fnd_sh else (cov_map.get("sub", 55) if is_sub_sh else (cov_map.get("deck", 45) if is_dk_sh else cov_map.get("super", 45))))

        if _section_banner("DESIGN BASIS & MATERIAL SPECIFICATION"):
            db_rows = [
                ["Concrete Grade", f"M{fck_act} (IRC:112-2020, Severe Exposure)"],
                ["Reinforcement", f"{bs.get('rebar_grade', 'Fe500D')} HYSD/TMT (IS:1786)"],
                ["Nominal Cover", f"{cov_act} mm Clear to Outer Stirrup/Link"],
                ["Seismic Detailing", "135 Deg Hooks (10d >= 75mm, IRC:SP:114)"],
            ]
            _draw_grid_table(["ITEM", "DESIGN REQUIREMENT"], [0.34 * w, 0.66 * w], db_rows, 5.8 * k, min_reserve=45.0)

        if bbs_rows and (y_cur - 68.0 * k > y_min) and _section_banner(f"IRC:112 ANCHORAGE & LAP TABLE (M{fck_act} / {bs.get('rebar_grade','Fe500D')})"):
            ld_rows = []
            for d_std in (10, 12, 16, 20, 25, 32):
                ld_v = int(round(ld_mm(d_std, fck_act)))
                l0_v = int(round(1.3 * ld_v))
                hk_v = max(10 * d_std, 75)
                ld_rows.append([f"T{d_std}", f"{d_std * d_std * 0.006165:.2f}", f"{ld_v}", f"{l0_v}", f"{hk_v}"])
            _draw_grid_table(
                ["DIA", "kg/m", "Ld (mm)", "LAP L0", "135 HK"],
                [0.16 * w, 0.18 * w, 0.22 * w, 0.22 * w, 0.22 * w],
                ld_rows,
                5.5 * k,
                min_reserve=32.0,
            )

    # 7. Boxed IRC / MoRTH General & Component Construction Notes (closes Right Tower cleanly down to y_min!)
    if y_cur - 18.0 * k > y_min and _section_banner("GENERAL & CONSTRUCTION NOTES (IRC / IS:2502)"):
        cov = bs.get("covers_mm") or {}
        notes = [
            "1. ALL DIMENSIONS ARE IN MILLIMETRES AND LEVELS IN METRES UNLESS NOTED OTHERWISE.",
            "2. DO NOT SCALE THE DRAWING; FOLLOW WRITTEN DIMENSIONS AND SETTING-OUT COORDINATES ONLY.",
            f"3. CONCRETE: SUPER M{bs.get('fck_super_mpa', 40)}, DECK M{bs.get('fck_deck_mpa', 35)}, SUB/FND M{bs.get('fck_sub_mpa', 35)} PER IRC:112-2020.",
            f"4. REINFORCEMENT: {bs.get('rebar_grade', 'Fe500D')} PER IS:1786. SITE WELDING OF REBAR IS STRICTLY PROHIBITED.",
            f"5. CLEAR COVERS: SUPER {cov.get('super', 45)}mm, DECK {cov.get('deck', 45)}mm, SUB {cov.get('sub', 55)}mm, PILES/FND {cov.get('fnd', 75)}mm.",
            "6. STAGGER LAPS BY >= 1.3 Ld; NOT MORE THAN 50% BARS SHALL BE LAPPED AT ANY SINGLE SECTION.",
            "7. ALL STIRRUPS, LINKS & CONFINING HOOPS SHALL HAVE 135 DEG SEISMIC HOOKS (IRC:SP:114).",
            "8. PROVIDE M15 LEVELING PCC (150mm THK) BELOW FOOTINGS, PILE CAPS AND APPROACH SLABS.",
            "9. VERIFY SCOUR/FOUNDING STRATA SBC, BEARING PEDESTAL LEVELS & CAMBER PRIOR TO CONCRETING.",
        ]
        box_top = y_cur
        box_h = max(10.0 * k, box_top - y_min)
        _drect(msp, lsp, x0, y_min, w, box_h, layer="TABLE_GRID")
        y_txt = box_top - 2.2 * k
        line_h = 4.05 * k
        max_chars = max(32, int((w - 4.0 * k) / (1.33 * k)))
        for nt in notes:
            for wline in textwrap.wrap(nt, width=max_chars):
                if y_txt - line_h < y_min + 1.0 * k:
                    return
                _dtext(msp, lsp, x0 + 2.0 * k, y_txt - 0.45 * line_h, wline, 1.70 * k, "TEXT_NOTE")
                y_txt -= line_h


def _pick_scale_for_cell(v: FloatingView, cw: float, ch: float) -> tuple[float, float, float]:
    """Choose smallest standard IRC scale denominator such that `bbox_at_scale(s)` fits strictly inside cell `(cw, ch)`!"""
    eff_w = max(20.0, cw * 0.93)
    eff_h = max(20.0, ch * 0.89)
    for s in STD_SCALES:
        bx0, by0, bx1, by1 = v.bbox_at_scale(float(s))
        pw_v = max(1.0, bx1 - bx0) / float(s)
        ph_v = max(1.0, by1 - by0) / float(s)
        if pw_v <= eff_w and ph_v <= eff_h:
            return float(s), pw_v, ph_v
    # Fallback for ultra-long multi-span bridges (> 1 km)
    bx0, by0, bx1, by1 = v.bbox_at_scale(1000.0)
    raw = max((bx1 - bx0) / eff_w, (by1 - by0) / eff_h)
    s_big = float(math.ceil(raw / 250.0) * 250.0)
    bx0, by0, bx1, by1 = v.bbox_at_scale(s_big)
    return s_big, (bx1 - bx0) / s_big, (by1 - by0) / s_big


def _pack_views_in_viewport(
    views: list[FloatingView],
    vx0: float,
    vy0: float,
    vw: float,
    vh: float,
    k: float,
) -> list[tuple[FloatingView, float, float, float]]:
    """Compute guaranteed non-overlapping `(view, ox_paper, oy_paper, scale_denom)` slots using scale-aware bboxes!"""
    n = len(views)
    if n == 0:
        return []
    pad_x = 12.0 * k
    pad_top = 10.0 * k
    pad_bot = 21.0 * k  # Room for View Title + Underline + Scale Subtitle
    gap_x = 15.0 * k
    gap_y = 23.0 * k

    dims = []
    for v in views:
        x0, y0, x1, y1 = v.bbox_at_scale(75.0)
        dims.append((max(100.0, x1 - x0), max(100.0, y1 - y0)))

    cells: list[tuple[float, float, float, float]] = []
    ux0, uy0 = vx0 + pad_x, vy0 + pad_bot
    uw, uh = max(50.0, vw - 2 * pad_x), max(50.0, vh - pad_top - pad_bot)

    if n == 1:
        cells = [(ux0, uy0, uw, uh)]
    elif n == 2:
        ar0 = dims[0][0] / dims[0][1]
        ar1 = dims[1][0] / dims[1][1]
        if ar0 > 1.70 and ar1 > 1.35:
            h_top = (uh - gap_y) * 0.52
            h_bot = uh - gap_y - h_top
            cells = [
                (ux0, uy0 + h_bot + gap_y, uw, h_top),
                (ux0, uy0, uw, h_bot),
            ]
        else:
            w_l = (uw - gap_x) * (0.60 if ar0 > ar1 * 1.35 else 0.50)
            w_r = uw - gap_x - w_l
            cells = [
                (ux0, uy0, w_l, uh),
                (ux0 + w_l + gap_x, uy0, w_r, uh),
            ]
    elif n == 3:
        ar0 = dims[0][0] / dims[0][1]
        ar1 = dims[1][0] / dims[1][1]
        if ar0 > 1.42:
            # Classic Bridge GFC: 1 wide view across top + 2 side-by-side detail/section views below!
            h_top = (uh - gap_y) * 0.49
            h_bot = uh - gap_y - h_top
            w_bl = (uw - gap_x) * (0.44 if dims[1][0] < dims[2][0] * 0.8 else 0.54)
            w_br = uw - gap_x - w_bl
            cells = [
                (ux0, uy0 + h_bot + gap_y, uw, h_top),
                (ux0, uy0, w_bl, h_bot),
                (ux0 + w_bl + gap_x, uy0, w_br, h_bot),
            ]
        elif ar1 > 1.25:
            # Tall Side Section on Left + Stacked Front Elevation & Plan on Right (e.g. Abutment sheet!)
            w_l = (uw - gap_x) * 0.48
            w_r = uw - gap_x - w_l
            h_rt = (uh - gap_y) * 0.50
            h_rb = uh - gap_y - h_rt
            cells = [
                (ux0, uy0, w_l, uh),
                (ux0 + w_l + gap_x, uy0 + h_rb + gap_y, w_r, h_rt),
                (ux0 + w_l + gap_x, uy0, w_r, h_rb),
            ]
        else:
            w_c = (uw - 2 * gap_x) / 3.0
            cells = [(ux0 + i * (w_c + gap_x), uy0, w_c, uh) for i in range(3)]
    elif n == 4:
        w_l = (uw - gap_x) * 0.55
        w_r = uw - gap_x - w_l
        h_t = (uh - gap_y) * 0.52
        h_b = uh - gap_y - h_t
        cells = [
            (ux0, uy0 + h_b + gap_y, w_l, h_t),
            (ux0 + w_l + gap_x, uy0 + h_b + gap_y, w_r, h_t),
            (ux0, uy0, w_l, h_b),
            (ux0 + w_l + gap_x, uy0, w_r, h_b),
        ]
    else:
        n_cols = 3
        n_rows = int(math.ceil(n / n_cols))
        cw = (uw - (n_cols - 1) * gap_x) / n_cols
        ch = (uh - (n_rows - 1) * gap_y) / n_rows
        for idx in range(n):
            r = idx // n_cols
            c = idx % n_cols
            cx = ux0 + c * (cw + gap_x)
            cy = uy0 + (n_rows - 1 - r) * (ch + gap_y)
            cells.append((cx, cy, cw, ch))

    placements: list[tuple[FloatingView, float, float, float]] = []
    for v, (cx0, cy0, cw, ch) in zip(views, cells):
        sc_den, pw_v, ph_v = _pick_scale_for_cell(v, cw, ch)
        ox = cx0 + 0.5 * (cw - pw_v)
        oy = cy0 + 0.5 * (ch - ph_v)
        placements.append((v, ox, oy, sc_den))
    return placements


def compose_all_components_and_sheets(
    norm: dict[str, Any],
    out_dir: Path,
    *,
    paper: str = "A1",
    style_id: str = "design_line_consultant_a1",
    drg_prefix: str = "DL-BRG",
    combine_spec: str = "",
    render_dpi: int = 180,
) -> dict[str, Any]:
    """Run Stage 1A (Floating 1:1 Components) + Stage 1B (Combined ISO GFC Sheets) + Master BBS!"""
    out_dir.mkdir(parents=True, exist_ok=True)
    comp_root = out_dir / "01_Components"
    sheet_root = out_dir / "02_Combined_GFC_Sheets"
    comp_root.mkdir(parents=True, exist_ok=True)
    sheet_root.mkdir(parents=True, exist_ok=True)

    registry = _load_registry()
    style_prof = _load_style_profile(style_id)
    pw, ph = PAPER_SIZES_MM.get(paper.upper(), PAPER_SIZES_MM["A1"])
    k = pw / 841.0
    issue_date = dt.date.today().strftime("%Y-%m-%d")
    proj_name = str(norm["project_meta"].get("project_name") or "Highway Bridge")
    brg_sum_str = f"{norm['bridge_summary'].get('bridge_type', 'BRIDGE')} | {len(norm['spans'])} Spans | W={norm['bridge_summary'].get('overall_width_m', 8.5):.2f}m"

    # =========================================================================
    # STAGE 1A: BUILD EVERY ACTIVE COMPONENT INDEPENDENTLY (1:1 mm FLOATING!)
    # =========================================================================
    built_components: dict[str, dict[str, Any]] = {}
    comp_artifacts: list[dict[str, Any]] = []

    for entry in norm.get("component_manifest") or []:
        cid = entry["component_id"]
        prog_id = entry["program"]
        prog_meta = registry.get(prog_id)
        if not prog_meta:
            raise KeyError(f"Component program '{prog_id}' not found in PROGRAM_REGISTRY.json")
        mod = importlib.import_module(prog_meta["module"])
        fn = getattr(mod, prog_meta.get("entry_function", "build_component"))
        res = fn(norm, entry)
        res["sheet_group"] = entry.get("sheet_group") or cid.upper()
        built_components[cid] = res

        cdir = comp_root / cid
        cdir.mkdir(parents=True, exist_ok=True)
        doc_c = init_dxf_doc(proj_name, f"COMP_{cid}", brg_sum_str)
        msp_c = doc_c.modelspace()
        cmd_c = f"DL_COMP_{cid.upper()[:18]}"
        lsp_c = lsp_header(cmd_c, scale_denom=50.0, is_model_1to1=True)

        x_off = 0.0
        v_meta_c: list[dict[str, Any]] = []
        for v in res["views"]:
            bx0, by0, bx1, by1 = v.bbox_at_scale(50.0)
            vw_m = max(1000.0, bx1 - bx0)
            vm = emit_view_to_dxf_and_lsp(msp_c, lsp_c, v, x_off, 0.0, 50.0, is_model_1to1=True)
            v_meta_c.append(vm)
            x_off += vw_m + max(4500.0, 0.25 * vw_m)

        lsp_c.extend(lsp_footer(cmd_c))
        dxf_c = cdir / f"{cid}_1to1.dxf"
        lsp_cp = cdir / f"{cid}_1to1.lsp"
        bbs_cp = cdir / f"{cid}_bbs.json"
        doc_c.saveas(str(dxf_c))
        lsp_cp.write_text("\n".join(lsp_c) + "\n", encoding="utf-8")
        bbs_cp.write_text(
            json.dumps(
                {
                    "component_id": cid,
                    "title": res["title"],
                    "views": v_meta_c,
                    "bbs_rows": res.get("bbs_rows") or [],
                    "compliance_rows": res.get("compliance_rows") or [],
                    "steel_fab_rows": res.get("steel_fab_rows") or [],
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        comp_artifacts.append({
            "component_id": cid,
            "program": prog_id,
            "views_count": len(res["views"]),
            "bbs_marks": len(res.get("bbs_rows") or []),
            "dxf_1to1": str(dxf_c),
            "lsp_1to1": str(lsp_cp),
            "bbs_json": str(bbs_cp),
        })

    # =========================================================================
    # STAGE 1B: COMBINE FLOATING COMPONENTS ONTO ISO GFC SHEETS
    # =========================================================================
    sheet_groups: list[tuple[str, str, list[str]]] = []
    if combine_spec.strip():
        for idx, grp_str in enumerate(combine_spec.split(";"), start=1):
            cids = [c.strip() for c in grp_str.split("+") if c.strip() in built_components]
            if cids:
                sh_id = f"SH{idx:02d}_CUSTOM"
                sh_title = " + ".join(built_components[c]["title"] for c in cids)
                sheet_groups.append((sh_id, sh_title, cids))
    else:
        for idx, entry in enumerate(norm.get("component_manifest") or [], start=1):
            cid = entry["component_id"]
            if cid in built_components:
                sh_id = entry.get("sheet_group") or f"SH{idx:02d}_{cid.upper()}"
                sheet_groups.append((sh_id, built_components[cid]["title"], [cid]))

    total_sh_cnt = len(sheet_groups)
    sheet_results: list[dict[str, Any]] = []
    master_bbs_rows: list[dict[str, Any]] = []
    master_comp_rows: list[dict[str, Any]] = []
    master_fab_rows: list[dict[str, Any]] = []

    for sh_idx, (sh_id, sh_title, cids) in enumerate(sheet_groups, start=1):
        views: list[FloatingView] = []
        sh_bbs: list[dict[str, Any]] = []
        sh_comp: list[dict[str, Any]] = []
        sh_fab: list[dict[str, Any]] = []
        is_gad = any(c == "gad_main" for c in cids)
        inc_brg = any(c == "deck_and_diaphragm" for c in cids)

        for c in cids:
            bc = built_components[c]
            views.extend(bc["views"])
            for r in bc.get("bbs_rows") or []:
                rr = dict(r)
                rr["component_id"] = c
                rr["sheet_id"] = sh_id
                sh_bbs.append(rr)
                master_bbs_rows.append(rr)
            for cr in bc.get("compliance_rows") or []:
                ccr = dict(cr)
                ccr["component_id"] = c
                ccr["sheet_id"] = sh_id
                sh_comp.append(ccr)
                master_comp_rows.append(ccr)
            for fr in bc.get("steel_fab_rows") or []:
                ffr = dict(fr)
                ffr["component_id"] = c
                ffr["sheet_id"] = sh_id
                sh_fab.append(ffr)
                master_fab_rows.append(ffr)

        doc = init_dxf_doc(proj_name, sh_id, brg_sum_str)
        msp = doc.modelspace()
        cmd_s = f"DL_{sh_id[:20]}"
        lsp = lsp_header(cmd_s)

        m_in = 14.0 * k
        tb_h = 52.0 * k
        tower_w = 238.0 * k
        vx0_pre, vy0_pre = m_in, m_in + tb_h
        vw_pre, vh_pre = (pw - 2 * m_in - tower_w), (ph - 2 * m_in - tb_h)
        placements = _pack_views_in_viewport(views, vx0_pre, vy0_pre, vw_pre, vh_pre, k)
        uniq_scales = sorted({int(round(p[3])) for p in placements})
        scales_str = "/".join(f"1:{s}" for s in uniq_scales[:3]) if uniq_scales else "NTS"

        sh_no_code = f"S{sh_idx:02d}"
        vx0, vy0, vw, vh, tx0, ty0, tw, th = _draw_sheet_frame_and_titleblock(
            msp, lsp, pw, ph, k,
            norm=norm, sheet_no=sh_no_code, total_sheets=total_sh_cnt, sheet_title=sh_title.upper(),
            scales_str=scales_str, drg_prefix=drg_prefix, issue_date=issue_date,
        )

        view_maps: list[dict[str, Any]] = []
        called_marks_sheet: set[str] = set()
        for v, ox, oy, sc_den in placements:
            vm = emit_view_to_dxf_and_lsp(msp, lsp, v, ox, oy, sc_den, is_model_1to1=False)
            view_maps.append(vm)
            called_marks_sheet.update(vm["called_marks"])

        _draw_right_tower(
            msp, lsp, tx0, ty0, tw, th, k,
            norm=norm, bbs_rows=sh_bbs, comp_rows=sh_comp, fab_rows=sh_fab,
            cids=cids, is_gad=is_gad, include_bearings=inc_brg,
        )

        lsp.extend(lsp_footer(cmd_s))
        stem = f"{sh_idx:02d}_{sh_id}"
        dxf_p = sheet_root / f"{stem}.dxf"
        lsp_p = sheet_root / f"{stem}.lsp"
        dark_png = sheet_root / f"{stem}_DARK.png"
        white_png = sheet_root / f"{stem}_WHITE.png"
        white_pdf = sheet_root / f"{stem}_WHITE.pdf"
        guide_p = sheet_root / f"{stem}.ai_guide.json"

        doc.saveas(str(dxf_p))
        lsp_p.write_text("\n".join(lsp) + "\n", encoding="utf-8")
        ren = render_dxf_dark_and_white(dxf_p, dark_png, white_png, white_pdf=white_pdf, dpi=render_dpi)

        # K-285 Two-Way Bidirectional View <-> Schedule (BBS + Steel Fab) Parity Check!
        bbs_marks = {str(r["bar_mark"]) for r in sh_bbs}
        fab_marks = {str(r["mark"]) for r in sh_fab}
        scheduled_marks = bbs_marks | fab_marks
        uncalled_bbs_marks = sorted(scheduled_marks - called_marks_sheet)
        unscheduled_called_marks = sorted(called_marks_sheet - scheduled_marks)

        guide = {
            "schema": "dl_ai_guide_v2.3",
            "sheet_id": sh_id,
            "sheet_no": sh_no_code,
            "title": sh_title,
            "paper": paper.upper(),
            "paper_mm": [pw, ph],
            "style_id": style_prof["style_id"],
            "components_combined": cids,
            "scales": uniq_scales,
            "dxf_errors": ren["dxf_errors"],
            "called_marks": sorted(called_marks_sheet),
            "bbs_marks": sorted(bbs_marks),
            "fab_marks": sorted(fab_marks),
            "uncalled_bbs_marks": uncalled_bbs_marks,
            "unscheduled_called_marks": unscheduled_called_marks,
            "sheet_rebar_weight_kg": round(sum(float(r["total_weight_kg"]) for r in sh_bbs), 1),
            "sheet_steel_fab_kg": round(sum(float(r["weight_kg"]) for r in sh_fab), 1),
            "views": view_maps,
            "files": {
                "dxf": str(dxf_p),
                "lsp": str(lsp_p),
                "dark_png": str(dark_png),
                "white_png": str(white_png),
                "white_pdf": str(white_pdf),
            },
        }
        guide_p.write_text(json.dumps(guide, indent=2, ensure_ascii=False), encoding="utf-8")
        sheet_results.append(guide)

    # =========================================================================
    # AGGREGATE MASTER DRAWING BBS (JSON + CSV) — 100% SYNCED FOR REPORT & BOQ!
    # =========================================================================
    rebar_by_dia_kg: dict[str, float] = {}
    rebar_by_comp_kg: dict[str, float] = {}
    for r in master_bbs_rows:
        dk = f"T{r['dia_mm']}"
        rebar_by_dia_kg[dk] = round(rebar_by_dia_kg.get(dk, 0.0) + float(r["total_weight_kg"]), 1)
        ck = str(r["component_id"])
        rebar_by_comp_kg[ck] = round(rebar_by_comp_kg.get(ck, 0.0) + float(r["total_weight_kg"]), 1)

    total_rebar_kg = round(sum(float(r["total_weight_kg"]) for r in master_bbs_rows), 1)
    total_fab_kg = round(sum(float(r["weight_kg"]) for r in master_fab_rows), 1)

    pt_total_kg = 0.0
    for sp in norm["spans"]:
        pt = (sp.get("solved_bars") or {}).get("pt_cables")
        if pt:
            pt_total_kg += float(pt["total_strands"]) * 1.102 * int(sp["nG"]) * float(sp["L_girder_m"]) * 1.05
    pt_total_kg = round(pt_total_kg, 1)

    master_bbs = {
        "schema_version": "bridge_master_bbs_v2.3",
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "project_name": proj_name,
        "paper": paper.upper(),
        "style_id": style_prof["style_id"],
        "totals": {
            "hysd_rebar_kg": total_rebar_kg,
            "hysd_rebar_mt": round(total_rebar_kg / 1000.0, 3),
            "pt_strands_kg": pt_total_kg,
            "pt_strands_mt": round(pt_total_kg / 1000.0, 3),
            "structural_steel_kg": total_fab_kg,
            "structural_steel_mt": round(total_fab_kg / 1000.0, 3),
            "total_bbs_rows": len(master_bbs_rows),
            "total_sheets": len(sheet_results),
            "total_components": len(comp_artifacts),
        },
        "rebar_by_diameter_kg": rebar_by_dia_kg,
        "rebar_by_component_kg": rebar_by_comp_kg,
        "bbs_rows": master_bbs_rows,
        "compliance_rows": master_comp_rows,
        "steel_fab_rows": master_fab_rows,
        "components": comp_artifacts,
        "sheets": sheet_results,
    }
    mbbs_json = sheet_root / "00_MASTER_DRAWING_BBS.json"
    mbbs_csv = sheet_root / "00_MASTER_DRAWING_BBS.csv"
    mbbs_json.write_text(json.dumps(master_bbs, indent=2, ensure_ascii=False), encoding="utf-8")

    with mbbs_csv.open("w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["Sheet", "Component", "Mark", "Description", "Shape", "Dia_mm", "Spacing_or_Nos", "Qty", "Cut_Length_mm", "Unit_Wt_kg_m", "Total_Length_m", "Total_Weight_kg", "Zone"])
        for r in master_bbs_rows:
            wr.writerow([
                r["sheet_id"], r["component_id"], r["bar_mark"], r["description"], r["shape_code"],
                r["dia_mm"], r["spacing_or_nos"], r["bars_total"], r["cut_length_mm"],
                r["unit_wt_kg_m"], r["total_length_m"], r["total_weight_kg"], r["zone"],
            ])

    return master_bbs


def main() -> None:
    ap = argparse.ArgumentParser(description="Build Modular Floating Components + Combined ISO A1/A3 GFC Sheets (v2.3)")
    ap.add_argument("normalized_json", help="Path to normalized_bridge_project.json")
    ap.add_argument("out_dir", help="Output root directory")
    ap.add_argument("--paper", default="A1", choices=["A0", "A1", "A2", "A3"])
    ap.add_argument("--style", default="design_line_consultant_a1")
    ap.add_argument("--prefix", default="DL-BRG")
    ap.add_argument("--combine", default="", help="Optional custom sheet grouping e.g. 'gad_main;pier_cap_shaft+pier_foundation'")
    ap.add_argument("--dpi", type=int, default=180)
    args = ap.parse_args()

    norm = json.loads(Path(args.normalized_json).read_text(encoding="utf-8"))
    res = compose_all_components_and_sheets(
        norm,
        Path(args.out_dir),
        paper=args.paper,
        style_id=args.style,
        drg_prefix=args.prefix,
        combine_spec=args.combine,
        render_dpi=args.dpi,
    )
    print(json.dumps({
        "ok": True,
        "totals": res["totals"],
        "sheets": [
            {
                "sheet_id": s["sheet_id"],
                "dxf_errors": s["dxf_errors"],
                "scales": s["scales"],
                "uncalled": s["uncalled_bbs_marks"],
                "unscheduled": s["unscheduled_called_marks"],
            }
            for s in res["sheets"]
        ],
    }, indent=2))


if __name__ == "__main__":
    main()
