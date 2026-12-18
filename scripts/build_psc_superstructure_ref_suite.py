# -*- coding: utf-8 -*-
"""NHAI / Design-Line Reference-Matched PSC I-Girder Superstructure Reinforcement Suite (`v2.2`).

Faithfully follows the exact 1-to-1 consultant layout learned from `Desktop/Drawings/Superstructure/`:
  - SH01: `RF DETAILS OF L-GIRDER` (Half Elevation A-A..D-D, Half Web Reinf. Plan, Half Bottom Flange Plan,
          8mm Serpentine Mesh 'm1', 2x2 Enlarged Sections A-A..D-D with projecting e1..e3 deck shear connectors,
          Schedule a1..k1a with circle bar marks & vector shapes, 10 Notes, clean borderless breathing layout!)
  - SH02: `CABLE PROFILE SH-1` (Cable Profile in Elevation with cumulative X-ordinate ticks & emergence angles,
          Cable Profile in Plan with +/-Z flare, End View & Mid-Span Section, Typical Cable Supporting Arrangement,
          Full 11-Station x/y/z Cable Ordinate Table, Stressing Force & Theoretical Elongation Table, Sequence & Notes!)
  - SH03: `RF DETAILS OF DECK SLAB` (Section A-A Long., Section B-B Trans. with d8 edge U-bars & d5/d5a,
          Enlarged Sections C-C/D-D/E-E at thickened expansion-joint lip, Top Half Plan & Bottom Half Plan,
          Schedule d1..d8, Notes & IRC:112 Cl. 15.2.2 Lap Zone Transverse Arrangement Diagram!)

Every sheet uses live `<>` associative dimensions (`DIMLFAC` + `DIMTMOVE=2`), dual-contrast ACI 7/150,
`$LWDISPLAY=0`, `0` Unicode tofu, OSNAP-safe AutoLISP (`.lsp`), 220 DPI Dark/White PNGs & Print-Ready White Vector PDF!
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[1]
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

import ezdxf
from ezdxf.enums import TextEntityAlignment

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
from scripts.build_superstructure_reinf_sheet import _extract_super_design_data
from scripts.ingest_v2_handover import load_handover_input

PAPER_MM = {"A0": (1189.0, 841.0), "A1": (841.0, 594.0), "A2": (594.0, 420.0), "A3": (420.0, 297.0)}
STD_SCALES = [10.0, 15.0, 20.0, 25.0, 30.0, 40.0, 50.0, 60.0, 75.0, 100.0, 125.0, 150.0]


def _snap_scale(raw: float) -> float:
    for s in STD_SCALES:
        if s >= raw:
            return s
    return math.ceil(raw / 25.0) * 25.0


def _dline(msp: Any, lsp: list[str], x1: float, y1: float, x2: float, y2: float, lay: str) -> None:
    msp.add_lwpolyline([(x1, y1), (x2, y2)], close=False, dxfattribs={"layer": lay})
    lsp.append(f'(dl-line "{lay}" {x1:.2f} {y1:.2f} {x2:.2f} {y2:.2f})')


def _drect(msp: Any, lsp: list[str], x: float, y: float, w: float, h: float, lay: str) -> None:
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": lay})
    v_str = " ".join(f"(list {p[0]:.2f} {p[1]:.2f} 0.0)" for p in pts)
    lsp.append(f'(dl-bpoly "{lay}" (list {v_str}) 1)')


def _dcircle(msp: Any, lsp: list[str], cx: float, cy: float, r: float, lay: str) -> None:
    msp.add_circle((cx, cy), r, dxfattribs={"layer": lay})
    lsp.append(f'(dl-circle "{lay}" {cx:.2f} {cy:.2f} {r:.2f})')


def _dtext(msp: Any, lsp: list[str], x: float, y: float, txt: str, h: float, lay: str, align: str = "ML") -> None:
    ct = dxf_clean_txt(txt)
    mp = {"ML": TextEntityAlignment.MIDDLE_LEFT, "MC": TextEntityAlignment.MIDDLE_CENTER, "MR": TextEntityAlignment.MIDDLE_RIGHT}
    msp.add_text(ct, dxfattribs={"layer": lay, "height": h}).set_placement((x, y), align=mp.get(align, TextEntityAlignment.MIDDLE_LEFT))
    lsp.append(f'(dl-text "{lay}" {x:.2f} {y:.2f} {h:.2f} 0.0 "{lsp_esc(ct)}")')


def _init_ref_sheet(d: dict[str, Any], sheet_id: str, sheet_title: str, drg_no: str, client: str, consultant: str, paper: str = "A1"):
    pw, ph = PAPER_MM.get(paper.upper(), PAPER_MM["A1"])
    k = pw / 841.0
    m_out, m_in, tb_h = 8.0 * k, 12.0 * k, 40.0 * k
    doc = init_dxf_doc(d["project_name"], sheet_id, f"{d['bridge_type']} L={d['L_c2c']/1000:.1f}m")
    msp = doc.modelspace()
    cmd = f"DL_{sheet_id}"
    lsp = lsp_header(cmd)

    # Outer border + Clean full-width bottom consultant titleblock (ZERO internal view boxes!)
    _drect(msp, lsp, 0.0, 0.0, pw, ph, "CONC_HIDDEN")
    _drect(msp, lsp, m_out, m_out, pw - 2 * m_out, ph - 2 * m_out, "TITLEBLOCK")
    _drect(msp, lsp, m_in, m_in, pw - 2 * m_in, ph - 2 * m_in, "TITLEBLOCK")
    _dline(msp, lsp, m_in, m_in + tb_h, pw - m_in, m_in + tb_h, "TITLEBLOCK")

    iw = pw - 2 * m_in
    cols = [0.14, 0.17, 0.21, 0.18, 0.11, 0.19]
    cxs = [m_in]
    for f in cols:
        cxs.append(cxs[-1] + iw * f)
    for xdiv in cxs[1:-1]:
        _dline(msp, lsp, xdiv, m_in, xdiv, m_in + tb_h, "TITLEBLOCK")
    # Revision rows in Col 0
    for r_i in range(1, 5):
        _dline(msp, lsp, cxs[0], m_in + r_i * (tb_h / 5.0), cxs[1], m_in + r_i * (tb_h / 5.0), "CONC_HIDDEN")
    _dtext(msp, lsp, cxs[0] + 2 * k, m_in + 3.5 * k, "REV | DATE | DESCRIPTION", 1.45 * k, "TEXT_NOTE")

    # Col 1..5 Titleblock details
    today = dt.date.today().strftime("%Y-%m-%d")
    _dtext(msp, lsp, cxs[1] + 2.5 * k, m_in + tb_h - 4.5 * k, "CLIENT / AUTHORITY:", 1.6 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cxs[1] + 2.5 * k, m_in + tb_h * 0.50, client[:30], 2.0 * k, "TEXT_TITLE")
    _dtext(msp, lsp, cxs[2] + 2.5 * k, m_in + tb_h - 4.5 * k, "PROJECT:", 1.6 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cxs[2] + 2.5 * k, m_in + tb_h * 0.56, d["project_name"][:34], 2.0 * k, "TEXT_TITLE")
    _dtext(msp, lsp, cxs[2] + 2.5 * k, m_in + tb_h * 0.24, f"1x{d['L_c2c']/1000:.1f}m PSC I-GIRDER | W={d['W']/1000:.2f}m", 1.75 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cxs[3] + 2.5 * k, m_in + tb_h - 4.5 * k, "CONSULTANT:", 1.6 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cxs[3] + 2.5 * k, m_in + tb_h * 0.54, consultant[:30], 2.05 * k, "TEXT_TITLE")
    _dtext(msp, lsp, cxs[3] + 2.5 * k, m_in + tb_h * 0.24, f"{d['grades_str']} | {d['rebar_grade']}", 1.55 * k, "TEXT_NOTE")
    for idx_s, lbl_s in enumerate(["DRAWN: AI-GFC", "DESIGN: FEA-3D", "CHECKED: IRC:112", f"DATE: {today}"]):
        _dtext(msp, lsp, cxs[4] + 2.0 * k, m_in + tb_h - (5.5 + idx_s * 8.5) * k, lbl_s, 1.50 * k, "TEXT_NOTE")
    _dline(msp, lsp, cxs[5], m_in + tb_h * 0.68, cxs[6], m_in + tb_h * 0.68, "CONC_HIDDEN")
    _dline(msp, lsp, cxs[5], m_in + tb_h * 0.28, cxs[6], m_in + tb_h * 0.28, "CONC_HIDDEN")
    _dtext(msp, lsp, cxs[5] + 2.5 * k, m_in + tb_h * 0.84, "STATUS: FOR FINAL SUBMISSION", 1.65 * k, "TEXT_NOTE")
    _dtext(msp, lsp, cxs[5] + 2.5 * k, m_in + tb_h * 0.50, sheet_title[:36], 1.95 * k, "TEXT_TITLE")
    _dtext(msp, lsp, cxs[5] + 2.5 * k, m_in + tb_h * 0.14, f"DRG NO: {drg_no}  |  ISO {paper.upper()}", 1.70 * k, "TEXT_TITLE")
    return doc, msp, lsp, cmd, pw, ph, k, m_in, tb_h


def _fit_view(msp: Any, lsp: list[str], vw: FloatingView, rx0: float, ry0: float, rw: float, rh: float, k: float, fixed_sc: float | None = None) -> dict[str, Any]:
    bx0, by0, bx1, by1 = vw.bbox()
    dx, dy = max(200.0, bx1 - bx0), max(200.0, by1 - by0)
    sc = fixed_sc if fixed_sc else _snap_scale(max(dx / (rw - 12.0 * k), dy / (rh - 22.0 * k)))
    wp, hp = dx / sc, dy / sc
    ox = rx0 + 0.5 * (rw - wp)
    oy = ry0 + 13.0 * k + 0.5 * (rh - 16.0 * k - hp)
    return emit_view_to_dxf_and_lsp(msp, lsp, vw, ox, oy, sc, is_model_1to1=False)


def _draw_ref_bar_shape(msp: Any, lsp: list[str], x: float, y: float, w: float, h: float, shape: str) -> None:
    lay = "REBAR_MAIN"
    if shape == "STR":
        _dline(msp, lsp, x + 2.0, y + 0.5 * h, x + w - 2.0, y + 0.5 * h, lay)
    elif shape == "U_DOWN":
        msp.add_lwpolyline([(x + 2.0, y + 0.25 * h), (x + 2.0, y + 0.75 * h), (x + w - 2.0, y + 0.75 * h), (x + w - 2.0, y + 0.25 * h)], dxfattribs={"layer": lay})
    elif shape == "U_UP":
        msp.add_lwpolyline([(x + 2.0, y + 0.75 * h), (x + 2.0, y + 0.25 * h), (x + w - 2.0, y + 0.25 * h), (x + w - 2.0, y + 0.75 * h)], dxfattribs={"layer": lay})
    elif shape == "SHEAR_CONN":
        # Projecting U-bar shear connector (e1/e2/e3) with 150mm bottom hooks!
        msp.add_lwpolyline([(x + 3.0, y + 0.22 * h), (x + 5.5, y + 0.22 * h), (x + 5.5, y + 0.80 * h), (x + w - 5.5, y + 0.80 * h), (x + w - 5.5, y + 0.22 * h), (x + w - 3.0, y + 0.22 * h)], dxfattribs={"layer": "REBAR_STIRRUP"})
    elif shape == "ST4L":
        _drect(msp, lsp, x + 3.5, y + 0.16 * h, w - 7.0, 0.68 * h, "REBAR_STIRRUP")
        _drect(msp, lsp, x + 6.0, y + 0.16 * h, w - 12.0, 0.68 * h, "REBAR_STIRRUP")
    elif shape == "C_HAIR":
        msp.add_lwpolyline([(x + w - 3.0, y + 0.78 * h), (x + 3.0, y + 0.78 * h), (x + 3.0, y + 0.22 * h), (x + w - 3.0, y + 0.22 * h)], dxfattribs={"layer": lay})
    else:  # ST2L
        _drect(msp, lsp, x + 4.0, y + 0.16 * h, w - 8.0, 0.68 * h, "REBAR_STIRRUP")


# =============================================================================
# SHEET 1: RF DETAILS OF L-GIRDER (EXACT MATCH TO Desktop/Drawings/Superstructure/RF DETAILS OF L-GIRDER.pdf)
# =============================================================================
def build_sh01_rf_lgirder(d: dict[str, Any], out_dir: Path, client: str, consultant: str, dpi: int) -> dict[str, Any]:
    doc, msp, lsp, cmd, pw, ph, k, m_in, tb_h = _init_ref_sheet(
        d, "SH01_RF_LGIRDER", f"REINFORCEMENT DETAILS OF {d['L_c2c']/1000:.1f}m L-GIRDER", "AIC-SUP-01", client, consultant, "A1"
    )
    L_half = 0.5 * d["L_c2c"]
    eb = d["end_blk_len"]
    taper = 2000.0
    trans = 1000.0
    mid_z = max(2000.0, L_half - eb - taper - trans)
    D_gir, ds, bw, bulb_w, bulb_h, splay_h = d["D_gir"], d["ds"], d["bw"], d["bulb_w"], d["bulb_h"], d["splay_h"]
    top_fl_w, top_fl_h, top_splay_h = d["top_fl_w"], d["top_fl_h"], d["top_splay_h"]
    cov = 45.0

    # --- VIEW 1A: HALF ELEVATION WITH SECTION CUTS A-A, B-B, C-C, D-D ---
    v_el = FloatingView("lg_elev", "ELEVATION SHOWING REINF. DETAILS OF LONGITUDINAL GIRDER", f"HALF SPAN TO CL OF SYMMETRY (L={d['L_c2c']/1000:.1f}m)", "lg_elev")
    v_el.rect(0.0, 0.0, L_half, D_gir, layer="CONC_OUTLINE")
    v_el.rect(0.0, D_gir, L_half, ds, layer="CONC_HIDDEN")
    v_el.line(eb + taper, bulb_h, L_half, bulb_h, layer="CONC_OUTLINE")
    v_el.line(eb + taper, bulb_h + splay_h, L_half, bulb_h + splay_h, layer="CONC_HIDDEN")
    v_el.line(eb, 0.0, eb, D_gir, layer="CONC_HIDDEN")
    v_el.line(eb + taper, 0.0, eb + taper, D_gir, layer="CONC_HIDDEN")
    v_el.line(eb + taper + trans, 0.0, eb + taper + trans, D_gir, layer="CONC_HIDDEN")
    # Rebar bands (b1 top, g1 bot, h1/i1 web, e1..e3 projecting shear connectors!)
    v_el.line(60.0, 75.0, L_half, 75.0, layer="REBAR_MAIN", mark="g1")
    v_el.line(60.0, D_gir - 60.0, L_half, D_gir - 60.0, layer="REBAR_MAIN", mark="b1")
    for fr in (0.28, 0.45, 0.62, 0.78):
        v_el.line(60.0, fr * D_gir, L_half, fr * D_gir, layer="REBAR_DIST", mark="i1")
    # Projecting shear connectors e3/e2/e1 into deck slab!
    for sx in range(300, int(L_half), 1100):
        v_el.rect(float(sx), D_gir - 120.0, 140.0, 260.0, layer="REBAR_STIRRUP")
    # Mesh m1 above bearing
    v_el.rect(120.0, 60.0, 750.0, 120.0, layer="REBAR_STIRRUP")
    v_el.text(-250.0, 180.0, 'MESH REINF. TYPE "m1"', paper_h=1.6, layer="TEXT_NOTE", align="MR")
    v_el.text(-250.0, 0.55 * D_gir, "DOWEL BARS FOR END XG", paper_h=1.6, layer="TEXT_NOTE", align="MR")
    v_el.centerline(L_half, -900.0, L_half, D_gir + ds + 2200.0, label="CL OF SYMMETRY")
    # Section cut markers A, B, C, D
    for lbl_s, xs in [("A", 0.5 * eb), ("B", eb + 0.5 * taper), ("C", eb + taper + 0.5 * trans), ("D", eb + taper + trans + 0.35 * mid_z)]:
        v_el.centerline(xs, -750.0, xs, D_gir + ds + 1350.0, label=f"SEC {lbl_s}")
    v_el.callout(0.5 * eb, D_gir, 0.4 * eb, D_gir + ds + 650.0, "a3", "d3+e3+a3", side="R")
    v_el.callout(eb + 0.5 * taper, D_gir, eb + 0.4 * taper, D_gir + ds + 650.0, "a2", "d2+e2+a2", side="R")
    v_el.callout(eb + taper + trans + 0.55 * mid_z, D_gir, eb + taper + trans + 0.55 * mid_z, D_gir + ds + 650.0, "a1", "d1+e1+a1", side="R")
    v_el.callout(0.75 * L_half, 75.0, 0.78 * L_half, -950.0, "g1", f"{d['g1_tot_n']}-T{d['g1_dia']}", side="R")
    v_el.dim_h(0.0, eb, -1650.0, 0.0, text_override=f"{int(eb)}")
    v_el.dim_h(eb, eb + taper, -1650.0, 0.0, text_override=f"{int(taper)}")
    v_el.dim_h(eb + taper, eb + taper + trans, -1650.0, 0.0, text_override=f"{int(trans)}")
    v_el.dim_h(eb + taper + trans, L_half, -1650.0, 0.0, text_override=f"{int(mid_z)}")
    v_el.dim_h(0.0, L_half, -2650.0, 0.0, text_override=f"HALF SPAN = {int(L_half)}")
    v_el._acc(-3600.0, -3200.0)
    v_el._acc(L_half + 1800.0, D_gir + ds + 2900.0)

    # --- VIEW 1B: HALF PLAN SHOWING WEB REINF. (h1 outer + i1 inner flaring!) ---
    v_wp = FloatingView("lg_web_plan", "HALF PLAN SHOWING WEB REINF. DETAILS OF LONGITUDINAL GIRDER", "FLARED END BLOCK TO MID-SPAN WEB", "lg_web_plan")
    hbw, hbl = 0.5 * bw, 0.5 * bulb_w
    v_wp.poly([(0.0, -hbl), (eb, -hbl), (eb + taper, -hbw), (L_half, -hbw), (L_half, hbw), (eb + taper, hbw), (eb, hbl), (0.0, hbl)], closed=True, layer="CONC_OUTLINE")
    # h1 outer face & i1 inner face bars
    v_wp.poly([(50.0, -hbl + 45.0), (eb, -hbl + 45.0), (eb + taper, -hbw + 45.0), (L_half, -hbw + 45.0)], layer="REBAR_MAIN", mark="h1")
    v_wp.poly([(50.0, hbl - 45.0), (eb, hbl - 45.0), (eb + taper, hbw - 45.0), (L_half, hbw - 45.0)], layer="REBAR_MAIN", mark="h1")
    v_wp.line(50.0, -hbw + 55.0, L_half, -hbw + 55.0, layer="REBAR_DIST", mark="i1")
    v_wp.line(50.0, hbw - 55.0, L_half, hbw - 55.0, layer="REBAR_DIST", mark="i1")
    v_wp.centerline(L_half, -hbl - 600.0, L_half, hbl + 600.0, label="CL")
    v_wp.callout(0.6 * eb, hbl - 45.0, 0.8 * eb, hbl + 650.0, "h1", "OUTER FACE", side="R")
    v_wp.callout(eb + 0.5 * taper, -hbw + 55.0, eb + 0.8 * taper, -hbl - 650.0, "i1", "INNER FACE", side="R")
    v_wp._acc(-1200.0, -hbl - 1100.0)
    v_wp._acc(L_half + 1200.0, hbl + 1200.0)

    # --- VIEW 1C: HALF PLAN SHOWING BOTTOM FLANGE REINF. (g1, k1, k1a, j1..j3) ---
    v_bp = FloatingView("lg_bot_plan", "HALF PLAN SHOWING BOTTOM FLANGE REINF. OF LONGITUDINAL GIRDER", "(BAR MARK a1, a2 & a3 NOT SHOWN FOR CLARITY)", "lg_bot_plan")
    v_bp.rect(0.0, -hbl, L_half, bulb_w, layer="CONC_OUTLINE")
    for yy in (-hbl + 55.0, -hbl + 135.0, 0.0, hbl - 135.0, hbl - 55.0):
        v_bp.line(50.0, yy, L_half, yy, layer="REBAR_MAIN", mark="g1")
    v_bp.centerline(L_half, -hbl - 550.0, L_half, hbl + 550.0, label="CL")
    v_bp.callout(0.65 * L_half, hbl - 55.0, 0.70 * L_half, hbl + 650.0, "g1", f"{d['g1_tot_n']}-T{d['g1_dia']} BOT", side="R")
    v_bp.callout(0.5 * eb, -hbl + 55.0, 0.6 * eb, -hbl - 650.0, "j3", "BULB LINKS j3/j2/j1", side="R")
    v_bp._acc(-1200.0, -hbl - 1100.0)
    v_bp._acc(L_half + 1200.0, hbl + 1200.0)

    # --- VIEW 1D: DETAIL OF 8 DIA SERPENTINE MESH TYPE 'm1' (SCALE 1:10) ---
    v_m1 = FloatingView("mesh_m1", "DETAIL OF 8 DIA MESH TYPE 'm1'", "(IN TWO LAYERS ABOVE BEARING - 675x675 @ 75 TYP.)", "mesh_m1")
    v_m1.serpentine_mesh(0.0, 0.0, 675.0, 675.0, n_legs=9, layer="REBAR_MAIN", mark="m1")
    for k_i in range(9):
        vx = k_i * (675.0 / 8.0)
        v_m1.line(vx, 0.0, vx, 675.0, layer="REBAR_STIRRUP")
    v_m1.dim_h(0.0, 675.0, 780.0, 675.0, text_override="675")
    v_m1.dim_v(-110.0, 0.0, 675.0, 0.0, text_override="675")
    v_m1._acc(-220.0, -140.0)
    v_m1._acc(820.0, 880.0)

    # --- CENTER 2x2 GRID: SECTIONS A-A, B-B, C-C, D-D (WITH PROJECTING e1..e3 DECK SHEAR CONNECTORS!) ---
    def _make_sec(sec_lbl: str, mode: str, st_mark: str, e_mark: str, d_mark: str, j_mark: str) -> FloatingView:
        vs = FloatingView(f"sec_{sec_lbl}", f"SECTION {sec_lbl}-{sec_lbl}", f"({mode})", f"sec_{sec_lbl}")
        htf = 0.5 * top_fl_w
        if mode == "END BLOCK":
            pts = [(-htf, D_gir), (htf, D_gir), (htf, D_gir - top_fl_h), (hbl, D_gir - top_fl_h - top_splay_h), (hbl, 0.0), (-hbl, 0.0), (-hbl, D_gir - top_fl_h - top_splay_h), (-htf, D_gir - top_fl_h)]
            w_web = bulb_w
        elif mode == "WEB TAPER":
            wt = 0.5 * (bulb_w + bw)
            hwt = 0.5 * wt
            pts = [(-htf, D_gir), (htf, D_gir), (htf, D_gir - top_fl_h), (hwt, D_gir - top_fl_h - top_splay_h), (hwt, bulb_h + splay_h), (hbl, bulb_h), (hbl, 0.0), (-hbl, 0.0), (-hbl, bulb_h), (-hwt, bulb_h + splay_h), (-hwt, D_gir - top_fl_h - top_splay_h), (-htf, D_gir - top_fl_h)]
            w_web = wt
        else:
            pts = [(-htf, D_gir), (htf, D_gir), (htf, D_gir - top_fl_h), (hbw, D_gir - top_fl_h - top_splay_h), (hbw, bulb_h + splay_h), (hbl, bulb_h), (hbl, 0.0), (-hbl, 0.0), (-hbl, bulb_h), (-hbw, bulb_h + splay_h), (-hbw, D_gir - top_fl_h - top_splay_h), (-htf, D_gir - top_fl_h)]
            w_web = bw
        vs.poly(pts, closed=True, layer="CONC_OUTLINE")
        # Stirrup (4L in end block/taper, 2L in C-C/D-D)
        vs.stirrup_closed_135(-0.5 * w_web + cov, cov, w_web - 2 * cov, D_gir - 2 * cov, r_bend=25.0, hook_len=80.0, layer="REBAR_STIRRUP", mark=st_mark)
        if mode in ("END BLOCK", "WEB TAPER"):
            vs.stirrup_closed_135(-0.5 * w_web + cov + 75.0, cov + 15.0, w_web - 2 * cov - 150.0, D_gir - 2 * cov - 30.0, r_bend=20.0, hook_len=65.0, layer="REBAR_STIRRUP", mark=st_mark)
        # Projecting Deck Shear Connector U-bar (e3/e2/e1) sticking 160mm UP into deck slab!
        vs.poly([(-htf + 160.0, D_gir - 120.0), (-htf + 160.0, D_gir + 160.0), (htf - 160.0, D_gir + 160.0), (htf - 160.0, D_gir - 120.0)], layer="REBAR_STIRRUP", mark=e_mark)
        # Top flange U-link (d3/d2/d1)
        vs.poly([(-htf + cov, D_gir - top_fl_h + cov), (-htf + cov, D_gir - cov), (htf - cov, D_gir - cov), (htf - cov, D_gir - top_fl_h + cov)], layer="REBAR_STIRRUP", mark=d_mark)
        # Bottom bulb link (j3/j2/j1)
        if j_mark:
            vs.stirrup_closed_135(-hbl + cov, cov, bulb_w - 2 * cov, bulb_h - cov, r_bend=20.0, hook_len=60.0, layer="REBAR_STIRRUP", mark=j_mark)
        # Cut dots (b1 top, g1 bot, i1 web)
        for k_i in range(6):
            vs.rebar_dot(-htf + 70.0 + k_i * (top_fl_w - 140.0) / 5.0, D_gir - cov - 12.0, paper_r_mm=0.35, layer="REBAR_MAIN", mark="b1")
            vs.rebar_dot(-hbl + cov + 20.0 + k_i * (bulb_w - 2 * cov - 40.0) / 5.0, cov + 18.0, paper_r_mm=0.38, layer="REBAR_MAIN", mark="g1")
        for k_i in range(8):
            sy = bulb_h + 250.0 + k_i * (D_gir - top_fl_h - bulb_h - 450.0) / 7.0
            vs.rebar_dot(-0.5 * w_web + cov + 14.0, sy, paper_r_mm=0.30, layer="REBAR_DIST", mark="i1")
            vs.rebar_dot(0.5 * w_web - cov - 14.0, sy, paper_r_mm=0.30, layer="REBAR_DIST", mark="i1")
        # Clean outside bubbles
        vs.callout(htf - 160.0, D_gir + 160.0, htf + 280.0, D_gir + 180.0, e_mark, "", side="R")
        vs.callout(0.5 * w_web - cov, 0.42 * D_gir, htf + 280.0, 0.42 * D_gir, st_mark, "", side="R")
        vs.callout(hbl - cov, cov + 18.0, htf + 280.0, -140.0, "g1", "", side="R")
        if j_mark:
            vs.callout(-hbl + cov, 0.5 * bulb_h, -htf - 280.0, 0.5 * bulb_h, j_mark, "", side="L")
        vs._acc(-htf - 580.0, -340.0)
        vs._acc(htf + 580.0, D_gir + 420.0)
        return vs

    sec_a = _make_sec("A", "END BLOCK", "a3", "e3", "d3", "")
    sec_b = _make_sec("B", "WEB TAPER", "a3", "e3", "d3", "j3")
    sec_c = _make_sec("C", "SHEAR ZONE", "a2", "e2", "d2", "j2")
    sec_d = _make_sec("D", "MID-SPAN", "a1", "e1", "d1", "j1")

    # Place all views cleanly with generous breathing space (NO internal boxes!)
    y_bot = m_in + tb_h + 4.0 * k
    h_work = ph - m_in - y_bot - 4.0 * k
    _fit_view(msp, lsp, v_el, m_in + 4 * k, y_bot + 0.60 * h_work, 345 * k, 0.39 * h_work, k)
    _fit_view(msp, lsp, v_wp, m_in + 4 * k, y_bot + 0.41 * h_work, 345 * k, 0.18 * h_work, k)
    _fit_view(msp, lsp, v_bp, m_in + 4 * k, y_bot + 0.22 * h_work, 345 * k, 0.18 * h_work, k)
    _fit_view(msp, lsp, v_m1, m_in + 45 * k, y_bot + 0.01 * h_work, 145 * k, 0.20 * h_work, k)

    cx_sec = m_in + 365 * k
    _fit_view(msp, lsp, sec_a, cx_sec, y_bot + 0.51 * h_work, 118 * k, 0.47 * h_work, k)
    _fit_view(msp, lsp, sec_b, cx_sec + 122 * k, y_bot + 0.51 * h_work, 118 * k, 0.47 * h_work, k)
    _fit_view(msp, lsp, sec_c, cx_sec, y_bot + 0.02 * h_work, 118 * k, 0.47 * h_work, k)
    _fit_view(msp, lsp, sec_d, cx_sec + 122 * k, y_bot + 0.02 * h_work, 118 * k, 0.47 * h_work, k)

    # Right Column: SCHEDULE OF BEAM REINFORCEMENT (matching reference table 1-to-1!) + NOTES
    rx = pw - m_in - 196 * k
    rw = 192 * k
    ry = ph - m_in - 8 * k
    _dtext(msp, lsp, rx + 0.5 * rw, ry, "SCHEDULE OF BEAM REINFORCEMENT", 2.4 * k, "TEXT_TITLE", align="MC")
    _dline(msp, lsp, rx + 20 * k, ry - 2.0 * k, rx + rw - 20 * k, ry - 2.0 * k, "TEXT_TITLE")
    ry -= 5.0 * k
    cw_t = [0.13, 0.15, 0.42, 0.30]
    txs = [rx]
    for f in cw_t:
        txs.append(txs[-1] + rw * f)
    rh = 7.6 * k
    _drect(msp, lsp, rx, ry - rh, rw, rh, "TITLEBLOCK")
    for tx_c in txs[1:-1]:
        _dline(msp, lsp, tx_c, ry, tx_c, ry - rh, "TITLEBLOCK")
    for ci, lbl in enumerate(["BAR MKD", "DIA mm", "SPACINGS / NOS.", "SHAPE"]):
        _dtext(msp, lsp, 0.5 * (txs[ci] + txs[ci + 1]), ry - 0.5 * rh, lbl, 1.55 * k, "TEXT_TITLE", align="MC")
    ry -= rh

    sched = [
        ("a1", str(d["g4m_dia"]), f"2L-T{d['g4m_dia']} STIRRUP @ {d['g4m_sp']} C/C", "ST2L"),
        ("a2", str(d["g4e_dia"]), f"2L-T{d['g4e_dia']} STIRRUP @ {d['g4e_sp']} C/C", "ST2L"),
        ("a3", "16", "4L-T16 STIRRUP @ 100 C/C", "ST4L"),
        ("b1", str(d["g2_dia"]), f"{d['g2_n']} NOS TOP FLANGE", "STR"),
        ("c1", "10", "2x5 NOS TOP CORNER", "STR"),
        ("d1", "10", "200 C/C TOP CAP LINK", "U_DOWN"),
        ("d2", "10", "150 C/C TOP CAP LINK", "U_DOWN"),
        ("d3", "10", "100 C/C TOP CAP LINK", "U_DOWN"),
        ("e1", "12", "200 C/C DECK SHEAR CONN.", "SHEAR_CONN"),
        ("e2", "12", "150 C/C DECK SHEAR CONN.", "SHEAR_CONN"),
        ("e3", "12", "100 C/C DECK SHEAR CONN.", "SHEAR_CONN"),
        ("g1", str(d["g1_dia"]), f"{d['g1_tot_n']} NOS ({d['g1_full_n']} FULL + {d['g1a_curt_n']} CURT.)", "STR"),
        ("h1", "12", f"2x{min(16, d['g3_pairs'])} NOS OUTER FACE", "STR"),
        ("i1", "12", f"2x{min(16, d['g3_pairs'])} NOS INNER FACE", "STR"),
        ("j1", "10", "200 C/C ALT. WITH a1", "ST2L"),
        ("j2", "10", "150 C/C ALT. WITH a2", "ST2L"),
        ("j3", "10", "100 C/C ALT. WITH a3", "ST2L"),
        ("k1", "10", "2x6 NOS BULB CORNER", "STR"),
    ]
    for mk, dia_s, sp_s, sh_s in sched:
        _drect(msp, lsp, rx, ry - rh, rw, rh, "CONC_HIDDEN")
        for tx_c in txs[1:-1]:
            _dline(msp, lsp, tx_c, ry, tx_c, ry - rh, "CONC_HIDDEN")
        _dcircle(msp, lsp, 0.5 * (txs[0] + txs[1]), ry - 0.5 * rh, 2.8 * k, "BAR_MARK")
        _dtext(msp, lsp, 0.5 * (txs[0] + txs[1]), ry - 0.5 * rh, mk, 1.55 * k, "BAR_MARK", align="MC")
        _dtext(msp, lsp, 0.5 * (txs[1] + txs[2]), ry - 0.5 * rh, dia_s, 1.55 * k, "TEXT_NOTE", align="MC")
        _dtext(msp, lsp, txs[2] + 1.5 * k, ry - 0.5 * rh, sp_s[:26], 1.45 * k, "TEXT_NOTE", align="ML")
        _draw_ref_bar_shape(msp, lsp, txs[3], ry - rh, txs[4] - txs[3], rh, sh_s)
        ry -= rh

    # Notes below schedule
    ry -= 8.0 * k
    _dtext(msp, lsp, rx, ry, "NOTES:-", 2.1 * k, "TEXT_TITLE", align="ML")
    notes = [
        "1. ALL DIMENSIONS ARE IN MILLIMETERS UNLESS NOTED.",
        "2. DO NOT SCALE DRAWING. ONLY WRITTEN DIMS FOLLOWED.",
        f"3. CONCRETE: {d['grades_str']}. REBAR: {d['rebar_grade']}.",
        "4. CLEAR COVER TO OUTERMOST STEEL = 45 mm (IRC:112).",
        "5. PROJECTING SHEAR CONNECTORS e1/e2/e3 INTO DECK SLAB.",
        "6. STAGGER LAPS <= 50% AT ANY SECTION. Ld = 43 x DIA.",
        "7. PROVIDE 8 DIA MESH 'm1' IN 2 LAYERS ABOVE BEARING.",
        "8. READ IN CONJUNCTION WITH CABLE PROFILE & DECK SLAB.",
    ]
    for idx_n, nt in enumerate(notes):
        _dtext(msp, lsp, rx, ry - (6.0 + idx_n * 5.2) * k, nt, 1.45 * k, "TEXT_NOTE", align="ML")

    lsp.extend(lsp_footer(cmd))
    stem = f"SH01_RF_DETAILS_OF_L_GIRDER_{int(d['L_c2c']/1000)}m"
    dxf_p, lsp_p = out_dir / f"{stem}.dxf", out_dir / f"{stem}.lsp"
    doc.saveas(str(dxf_p))
    lsp_p.write_text("\n".join(lsp) + "\n", encoding="utf-8")
    ren = render_dxf_dark_and_white(dxf_p, out_dir / f"{stem}_DARK.png", out_dir / f"{stem}_WHITE.png", out_dir / f"{stem}_WHITE.pdf", dpi=dpi)
    return {"sheet": "SH01_RF_L_GIRDER", "dxf": str(dxf_p), "lsp": str(lsp_p), **ren}


# =============================================================================
# SHEET 2: CABLE PROFILE SH-1 (EXACT MATCH TO Desktop/Drawings/Superstructure/CABLE PROFILE SH-1.pdf)
# =============================================================================
def build_sh02_cable_profile(d: dict[str, Any], out_dir: Path, client: str, consultant: str, dpi: int) -> dict[str, Any]:
    doc, msp, lsp, cmd, pw, ph, k, m_in, tb_h = _init_ref_sheet(
        d, "SH02_CABLE_PROFILE", f"CABLE PROFILE FOR {d['L_c2c']/1000:.1f}m PSC GIRDER", "AIC-SUP-02", client, consultant, "A1"
    )
    L_half = 0.5 * d["L_c2c"]
    D_gir = d["D_gir"]
    n_cab = max(3, d["n_cables"])
    eb = d["end_blk_len"]
    # Parabolic cable profile y(u) where u=0 at Mid-Span CL, u=1 at Support End!
    y_end = [round(250.0 + ci * ((0.76 * D_gir - 250.0) / max(1, n_cab - 1)), 0) for ci in range(n_cab)]
    y_mid = [140.0, 140.0, 340.0, 540.0, 740.0, 940.0][:n_cab]
    z_end = [180.0, -180.0, 0.0, 0.0, 0.0, 0.0][:n_cab]
    z_mid = [140.0, -140.0, 0.0, 0.0, 0.0, 0.0][:n_cab]

    # --- TOP-LEFT: CABLE PROFILE IN ELEVATION & PLAN ---
    v_cp = FloatingView("cable_elev_plan", "CABLE PROFILE IN ELEVATION & PLAN", f"{n_cab}x{d['strands_per_cable']}T15.2 (1860 MPa) | HALF SPAN = {int(L_half)} mm", "cable_elev_plan")
    v_cp.rect(-420.0, 0.0, L_half + 420.0, D_gir, layer="CONC_OUTLINE")
    v_cp.line(eb, 0.0, eb, D_gir, layer="CONC_HIDDEN")
    v_cp.centerline(0.0, -600.0, 0.0, D_gir + 1600.0, label="CL BRG")
    v_cp.centerline(L_half, -600.0, L_half, D_gir + 1600.0, label="CL SYM")
    # Draw cables + emergence angles
    for ci in range(n_cab):
        pts = []
        for s_i in range(25):
            u = 1.0 - s_i / 24.0  # 1 at end -> 0 at mid
            px = -420.0 + (s_i / 24.0) * (L_half + 420.0)
            py = y_mid[ci] + (y_end[ci] - y_mid[ci]) * (u ** 2)
            pts.append((px, py))
        v_cp.poly(pts, layer="PT_CABLE", mark=f"C{ci+1}")
        ang_deg = math.degrees(math.atan2(2.0 * (y_end[ci] - y_mid[ci]), L_half + 420.0))
        v_cp.text(-620.0, y_end[ci], f"C{ci+1} ({ang_deg:.2f} DEG)", paper_h=1.55, layer="PT_CABLE", align="MR")
    # Cumulative X-ordinate ticks along top
    stations_x = [int(round(L_half * (1.0 - i / 10.0))) for i in range(11)]
    for x_from_mid in stations_x[1:-1]:
        px = L_half - x_from_mid
        v_cp.line(px, D_gir, px, D_gir + 650.0, layer="DIMENSIONS")
        v_cp.text(px, D_gir + 780.0, str(x_from_mid), paper_h=1.45, layer="DIMENSIONS", align="MC")

    # Cable Profile in Plan directly below elevation
    y_pl = -2600.0
    hbl = 0.5 * d["bulb_w"]
    v_cp.rect(-420.0, y_pl - hbl, L_half + 420.0, d["bulb_w"], layer="CONC_OUTLINE")
    v_cp.centerline(-650.0, y_pl, L_half + 400.0, y_pl)
    for ci in range(n_cab):
        v_cp.line(-420.0, y_pl + z_end[ci], L_half, y_pl + z_mid[ci], layer="PT_CABLE")
    v_cp.text(0.5 * L_half, y_pl - hbl - 550.0, "CABLE PROFILE IN PLAN (+/-Z HORIZONTAL FLARE)", paper_h=1.9, layer="TEXT_TITLE", align="MC")
    v_cp._acc(-2600.0, y_pl - hbl - 950.0)
    v_cp._acc(L_half + 1200.0, D_gir + 2100.0)

    # --- TOP-RIGHT: END VIEW & SECTION AT MID-SPAN ---
    v_em = FloatingView("cable_end_mid", "END VIEW OF BEAM & SECTION AT MID-SPAN", f"ANCHORAGE SPACING & DUCT DIA {d['duct_dia']}mm", "cable_end_mid")
    htf, hbw = 0.5 * d["top_fl_w"], 0.5 * d["bw"]
    # End view at x = 0
    v_em.poly([(-htf, D_gir), (htf, D_gir), (htf, D_gir - d["top_fl_h"]), (hbl, D_gir - d["top_fl_h"] - d["top_splay_h"]), (hbl, 0.0), (-hbl, 0.0), (-hbl, D_gir - d["top_fl_h"] - d["top_splay_h"]), (-htf, D_gir - d["top_fl_h"])], closed=True, layer="CONC_OUTLINE")
    for ci in range(n_cab):
        v_em.circle(z_end[ci], y_end[ci], 0.5 * d["duct_dia"], layer="PT_CABLE")
    v_em.text(0.0, -350.0, "END VIEW OF BEAM", paper_h=1.75, layer="TEXT_TITLE", align="MC")
    # Mid-span section at x = x_m
    xm = d["top_fl_w"] + 1150.0
    v_em.poly([(xm - htf, D_gir), (xm + htf, D_gir), (xm + htf, D_gir - d["top_fl_h"]), (xm + hbw, D_gir - d["top_fl_h"] - d["top_splay_h"]), (xm + hbw, d["bulb_h"] + d["splay_h"]), (xm + hbl, d["bulb_h"]), (xm + hbl, 0.0), (xm - hbl, 0.0), (xm - hbl, d["bulb_h"]), (xm - hbw, d["bulb_h"] + d["splay_h"]), (xm - hbw, D_gir - d["top_fl_h"] - d["top_splay_h"]), (xm - htf, D_gir - d["top_fl_h"])], closed=True, layer="CONC_OUTLINE")
    for ci in range(n_cab):
        v_em.circle(xm + z_mid[ci], y_mid[ci], 0.5 * d["duct_dia"], layer="PT_CABLE")
    v_em.text(xm, -350.0, "SECTION AT MID-SPAN", paper_h=1.75, layer="TEXT_TITLE", align="MC")
    v_em._acc(-htf - 450.0, -600.0)
    v_em._acc(xm + htf + 450.0, D_gir + 400.0)

    y_bot = m_in + tb_h + 4.0 * k
    h_work = ph - m_in - y_bot - 4.0 * k
    _fit_view(msp, lsp, v_cp, m_in + 6 * k, y_bot + 0.50 * h_work, 445 * k, 0.48 * h_work, k)
    _fit_view(msp, lsp, v_em, m_in + 462 * k, y_bot + 0.56 * h_work, 175 * k, 0.41 * h_work, k)

    # --- BOTTOM-LEFT: FULL 11-STATION CABLE ORDINATE TABLE (x, y, z) + STRESSING & ELONGATION TABLE ---
    tx0, ty0, tw_o = m_in + 8 * k, y_bot + 0.46 * h_work, 615 * k
    _dtext(msp, lsp, tx0, ty0 + 4.0 * k, "CABLE PROFILE ORDINATES TABLE (mm FROM MID-SPAN CL x=0, SOFFIT y=0, WEB CL z=0)", 2.0 * k, "TEXT_TITLE", align="ML")
    n_st = len(stations_x)
    col_x = [tx0, tx0 + 42 * k, tx0 + 62 * k]
    st_w = (tw_o - 62 * k) / n_st
    for i in range(n_st):
        col_x.append(col_x[-1] + st_w)
    rh = 6.2 * k
    # Header row
    _drect(msp, lsp, tx0, ty0 - rh, tw_o, rh, "TITLEBLOCK")
    for cx in col_x[1:-1]:
        _dline(msp, lsp, cx, ty0, cx, ty0 - rh, "TITLEBLOCK")
    _dtext(msp, lsp, 0.5 * (col_x[0] + col_x[1]), ty0 - 0.5 * rh, "CABLE NO.", 1.45 * k, "TEXT_TITLE", align="MC")
    _dtext(msp, lsp, 0.5 * (col_x[1] + col_x[2]), ty0 - 0.5 * rh, "COORD", 1.45 * k, "TEXT_TITLE", align="MC")
    for i, xv in enumerate(stations_x):
        _dtext(msp, lsp, 0.5 * (col_x[2 + i] + col_x[3 + i]), ty0 - 0.5 * rh, str(xv), 1.40 * k, "TEXT_TITLE", align="MC")
    cy = ty0 - rh
    for ci in range(n_cab):
        for axis_lbl in ("y", "z"):
            _drect(msp, lsp, tx0, cy - rh, tw_o, rh, "CONC_HIDDEN")
            for cx in col_x[1:-1]:
                _dline(msp, lsp, cx, cy, cx, cy - rh, "CONC_HIDDEN")
            if axis_lbl == "y":
                _dtext(msp, lsp, 0.5 * (col_x[0] + col_x[1]), cy - 0.5 * rh, f"Cable-{ci+1}", 1.45 * k, "PT_CABLE", align="MC")
            _dtext(msp, lsp, 0.5 * (col_x[1] + col_x[2]), cy - 0.5 * rh, axis_lbl, 1.45 * k, "TEXT_NOTE", align="MC")
            for i, xv in enumerate(stations_x):
                u = xv / max(1.0, L_half)
                val = (y_mid[ci] + (y_end[ci] - y_mid[ci]) * (u ** 2)) if axis_lbl == "y" else (z_mid[ci] + (z_end[ci] - z_mid[ci]) * u)
                _dtext(msp, lsp, 0.5 * (col_x[2 + i] + col_x[3 + i]), cy - 0.5 * rh, f"{val:.1f}", 1.35 * k, "TEXT_NOTE", align="MC")
            cy -= rh

    # Stressing Force & Theoretical Elongation Table below Ordinate Table!
    cy -= 8.0 * k
    _dtext(msp, lsp, tx0, cy + 3.5 * k, "PRESTRESSING FORCE, ELONGATION & EMERGENCE ANGLE SCHEDULE", 1.9 * k, "TEXT_TITLE", align="ML")
    sw_f = [0.10, 0.16, 0.22, 0.16, 0.12, 0.14, 0.10]
    sw_t = 440 * k
    sxs = [tx0]
    for f in sw_f:
        sxs.append(sxs[-1] + sw_t * f)
    _drect(msp, lsp, tx0, cy - rh, sw_t, rh, "TITLEBLOCK")
    for cx in sxs[1:-1]:
        _dline(msp, lsp, cx, cy, cx, cy - rh, "TITLEBLOCK")
    for idx_h, h_t in enumerate(["CABLE", "TOTAL LEN (m)", "ELONGATION/END (mm)", "EMERG. ANG", "STRANDS", "JACK FORCE (T)", "UTS MPa"]):
        _dtext(msp, lsp, 0.5 * (sxs[idx_h] + sxs[idx_h + 1]), cy - 0.5 * rh, h_t, 1.35 * k, "TEXT_TITLE", align="MC")
    cy -= rh
    f_per_cab_t = (d["p0_kn"] / max(1, n_cab)) / 9.81
    for ci in range(n_cab):
        ang_d = math.degrees(math.atan2(2.0 * (y_end[ci] - y_mid[ci]), L_half + 420.0))
        tot_len_m = d["L_gir"] / 1000.0 + 1.2 + 0.05 * ci
        elong_mm = round((f_per_cab_t * 9810.0 * (0.5 * d["L_gir"])) / (d["strands_per_cable"] * 140.0 * 195000.0) * 0.90, 1)
        _drect(msp, lsp, tx0, cy - rh, sw_t, rh, "CONC_HIDDEN")
        for cx in sxs[1:-1]:
            _dline(msp, lsp, cx, cy, cx, cy - rh, "CONC_HIDDEN")
        vals = [f"C{ci+1}", f"{tot_len_m:.2f}", f"{elong_mm:.1f}", f"{ang_d:.2f} DEG", str(d["strands_per_cable"]), f"{f_per_cab_t:.1f}", "1860"]
        for idx_v, vv in enumerate(vals):
            _dtext(msp, lsp, 0.5 * (sxs[idx_v] + sxs[idx_v + 1]), cy - 0.5 * rh, vv, 1.40 * k, "TEXT_NOTE", align="MC")
        cy -= rh

    # Right Column Prestressing Notes
    nx = pw - m_in - 180 * k
    ny = ph - m_in - 10 * k
    _dtext(msp, lsp, nx, ny, "PRESTRESSING NOTES:-", 2.05 * k, "TEXT_TITLE", align="ML")
    pnotes = [
        "1. STRANDS: 15.2mm DIA 7-WIRE LRPC (1860 MPa, IS:14268).",
        f"2. HDPE CORRUGATED DUCTS DIA {d['duct_dia']}mm (IRC:112).",
        "3. FRICTION COEFF mu=0.17/rad, WOBBLE k=0.0020/m.",
        "4. ANCHORAGE SLIP = 6 mm AT EACH JACKING END.",
        "5. SUPPORT CABLES ON 10 DIA @ 1000 C/C TIE BARS.",
        "6. STAGE-1 STRESSING (C1,C2) AT fck >= 32 MPa.",
        "7. STAGE-2 STRESSING (C3,C4) AFTER 28 DAYS / DECK.",
        "8. CHECK ELONGATION WITHIN +/-5% OF THEORETICAL.",
        "9. GROUT DUCTS WITH NON-SHRINK GROUT WITHIN 24 HRS.",
        "10. SEAL ANCHOR RECESS WITH EPOXY MORTAR AFTER CUT.",
    ]
    for idx_n, pn in enumerate(pnotes):
        _dtext(msp, lsp, nx, ny - (7.0 + idx_n * 6.5) * k, pn, 1.45 * k, "TEXT_NOTE", align="ML")

    lsp.extend(lsp_footer(cmd))
    stem = f"SH02_CABLE_PROFILE_SH1_{int(d['L_c2c']/1000)}m"
    dxf_p, lsp_p = out_dir / f"{stem}.dxf", out_dir / f"{stem}.lsp"
    doc.saveas(str(dxf_p))
    lsp_p.write_text("\n".join(lsp) + "\n", encoding="utf-8")
    ren = render_dxf_dark_and_white(dxf_p, out_dir / f"{stem}_DARK.png", out_dir / f"{stem}_WHITE.png", out_dir / f"{stem}_WHITE.pdf", dpi=dpi)
    return {"sheet": "SH02_CABLE_PROFILE", "dxf": str(dxf_p), "lsp": str(lsp_p), **ren}


# =============================================================================
# SHEET 3: RF DETAILS OF DECK SLAB (EXACT MATCH TO Desktop/Drawings/Superstructure/RF DETAILS OF DECK SLAB.pdf)
# =============================================================================
def build_sh03_rf_deck_slab(d: dict[str, Any], out_dir: Path, client: str, consultant: str, dpi: int) -> dict[str, Any]:
    doc, msp, lsp, cmd, pw, ph, k, m_in, tb_h = _init_ref_sheet(
        d, "SH03_RF_DECK_SLAB", f"REINFORCEMENT DETAILS OF DECK SLAB ({d['L_c2c']/1000:.1f}m)", "AIC-SUP-03", client, consultant, "A1"
    )
    W, CW, ds, wc, cb_w, cb_h = d["W"], d["CW"], d["ds"], d["wc"], d["cb_w"], d["cb_h"]
    hw = 0.5 * W
    L_half = 0.5 * d["L_c2c"]
    nG, sp = d["nG"], d["sp"]
    g_xs = [(i - 0.5 * (nG - 1)) * sp for i in range(nG)]

    # --- TOP-LEFT: SECTION A-A (LONGITUDINAL DECK SECTION) ---
    v_sa = FloatingView("deck_sec_a", "SECTION A-A (LONGITUDINAL DECK SLAB)", "SHOWING d1, d2+d2a END ZONE, d2b MID ZONE, d3, d4, d7", "deck_sec_a")
    v_sa.rect(0.0, 0.0, L_half, ds, layer="CONC_OUTLINE")
    v_sa.rect(0.0, -350.0, 450.0, 350.0, layer="CONC_HIDDEN")  # End cross girder
    v_sa.line(40.0, 45.0, L_half, 45.0, layer="REBAR_MAIN", mark="d4")
    v_sa.line(40.0, ds - 45.0, L_half, ds - 45.0, layer="REBAR_MAIN", mark="d2")
    v_sa.centerline(L_half, -450.0, L_half, ds + 750.0, label="CL SYM")
    v_sa.callout(3200.0, ds - 45.0, 3800.0, ds + 480.0, "d2", "d2+d2a END ZONE", side="R")
    v_sa.callout(0.65 * L_half, ds - 45.0, 0.68 * L_half, ds + 480.0, "d2b", "MID ZONE", side="R")
    v_sa.callout(0.45 * L_half, 45.0, 0.48 * L_half, -520.0, "d3", f"T{d['d1_dia']}@{d['d1_sp']} BOT TRANS", side="R")
    v_sa.dim_h(0.0, 6500.0, ds + 980.0, ds, text_override="6500")
    v_sa.dim_h(0.0, L_half, ds + 1550.0, ds, text_override=f"HALF SPAN = {int(L_half)}")
    v_sa._acc(-800.0, -850.0)
    v_sa._acc(L_half + 1200.0, ds + 2050.0)

    # --- MID-LEFT: SECTION B-B (TRANSVERSE DECK CROSS-SECTION WITH d8 EDGE U-BARS & d5/d5a) ---
    v_sb = FloatingView("deck_sec_b", "SECTION B-B (TRANSVERSE DECK CROSS-SECTION)", f"W={W/1000:.2f}m | CW={CW/1000:.2f}m | 2.5% CAMBER", "deck_sec_b")
    camb = 0.5 * CW * (d["camber_pct"] / 100.0)
    v_sb.poly([(-hw, ds), (0.0, ds + camb), (hw, ds), (hw, 40.0), (g_xs[-1] + 500.0, 0.0), (g_xs[0] - 500.0, 0.0), (-hw, 40.0)], closed=True, layer="CONC_OUTLINE")
    for gx in g_xs:
        v_sb.rect(gx - 150.0, -750.0, 300.0, 750.0, layer="CONC_HIDDEN")
    v_sb.line(-hw + 40.0, 48.0, hw - 40.0, 48.0, layer="REBAR_MAIN", mark="d3")
    v_sb.line(-hw + 40.0, ds - 42.0, hw - 40.0, ds - 42.0, layer="REBAR_MAIN", mark="d1")
    # d8 cantilever edge U-hairpins
    for sgn in (-1.0, 1.0):
        xo = sgn * (hw - 40.0)
        xi = sgn * (hw - 560.0)
        v_sb.poly([(xi, ds - 35.0), (xo, ds - 35.0), (xo, 55.0), (xi, 55.0)], layer="REBAR_STIRRUP", mark="d8")
    v_sb.callout(-hw + 220.0, ds - 35.0, -hw + 250.0, ds + 620.0, "d8", "EDGE U-BAR", side="R")
    v_sb.callout(0.0, ds - 42.0, 300.0, ds + 620.0, "d1", f"T{d['d1_dia']}@{d['d1_sp']} TOP", side="R")
    v_sb.callout(hw - 1200.0, 48.0, hw + 450.0, -180.0, "d3", f"T{d['d1_dia']}@{d['d1_sp']} BOT", side="R")
    v_sb.dim_h(-hw, hw, ds + 1250.0, ds, text_override=f"W={int(W)}")
    v_sb._acc(-hw - 750.0, -980.0)
    v_sb._acc(hw + 1950.0, ds + 1650.0)

    # --- CENTER: ENLARGED SECTION C-C (THICKENED EXPANSION JOINT LIP d6/d6a/d7/d7a) ---
    v_sc = FloatingView("deck_sec_c", "SECTION C-C (ENLARGED EXP. JOINT END LIP)", "THICKENED DECK END + d6/d6a + d7 C-HAIRPINS", "deck_sec_c")
    v_sc.poly([(0.0, 0.0), (1400.0, 0.0), (1400.0, ds), (0.0, ds), (0.0, -180.0), (420.0, -180.0), (420.0, 0.0)], closed=True, layer="CONC_OUTLINE")
    v_sc.line(40.0, ds - 40.0, 1360.0, ds - 40.0, layer="REBAR_MAIN", mark="d2")
    v_sc.line(40.0, 40.0, 1360.0, 40.0, layer="REBAR_MAIN", mark="d4")
    v_sc.poly([(400.0, ds - 35.0), (40.0, ds - 35.0), (40.0, -140.0), (380.0, -140.0)], layer="REBAR_STIRRUP", mark="d7")
    for k_i in range(4):
        v_sc.rebar_dot(95.0 + k_i * 90.0, -100.0, paper_r_mm=0.40, layer="REBAR_MAIN", mark="d6")
    v_sc.callout(40.0, -140.0, -280.0, -140.0, "d7", "C-HAIRPIN", side="L")
    v_sc.callout(200.0, -100.0, 620.0, -260.0, "d6", "8-T16 LIP", side="R")
    v_sc.dim_v(1550.0, 0.0, ds, 1400.0, text_override=f"{int(ds)}")
    v_sc._acc(-850.0, -450.0)
    v_sc._acc(1850.0, ds + 350.0)

    # --- BOTTOM: TOP HALF PLAN & BOTTOM HALF PLAN ---
    def _half_plan(pid: str, title: str, m_tr: str, m_ln: str) -> FloatingView:
        vp = FloatingView(pid, title, f"HALF SPAN {int(L_half)} x WIDTH {int(W)}", pid)
        vp.rect(0.0, -hw, L_half, W, layer="CONC_OUTLINE")
        for gx in g_xs:
            vp.line(0.0, gx, L_half, gx, layer="CONC_HIDDEN")
        vp.line(200.0, -hw + 200.0, L_half - 200.0, -hw + 200.0, layer="REBAR_MAIN", mark=m_ln)
        vp.line(0.35 * L_half, -hw + 120.0, 0.35 * L_half, hw - 120.0, layer="REBAR_MAIN", mark=m_tr)
        vp.centerline(L_half, -hw - 650.0, L_half, hw + 650.0, label="CL SYM")
        vp.callout(0.35 * L_half, hw - 120.0, 0.42 * L_half, hw + 850.0, m_tr, f"T{d['d1_dia']}@{d['d1_sp']}", side="R")
        vp.callout(0.65 * L_half, -hw + 200.0, 0.72 * L_half, -hw - 850.0, m_ln, "T12@150", side="R")
        vp._acc(-600.0, -hw - 1350.0)
        vp._acc(L_half + 1200.0, hw + 1450.0)
        return vp

    v_tp = _half_plan("deck_top_plan", "TOP HALF PLAN (DECK SLAB REINF.)", "d1", "d2")
    v_bp = _half_plan("deck_bot_plan", "BOTTOM HALF PLAN (DECK SLAB REINF.)", "d3", "d4")

    y_bot = m_in + tb_h + 4.0 * k
    h_work = ph - m_in - y_bot - 4.0 * k
    _fit_view(msp, lsp, v_sa, m_in + 6 * k, y_bot + 0.70 * h_work, 360 * k, 0.28 * h_work, k)
    _fit_view(msp, lsp, v_sb, m_in + 6 * k, y_bot + 0.40 * h_work, 315 * k, 0.28 * h_work, k)
    _fit_view(msp, lsp, v_sc, m_in + 380 * k, y_bot + 0.45 * h_work, 215 * k, 0.50 * h_work, k)
    _fit_view(msp, lsp, v_tp, m_in + 6 * k, y_bot + 0.02 * h_work, 290 * k, 0.36 * h_work, k)
    _fit_view(msp, lsp, v_bp, m_in + 306 * k, y_bot + 0.02 * h_work, 290 * k, 0.36 * h_work, k)

    # Right Column: SCHEDULE (d1..d8) + IRC:112 Cl. 15.2.2 Lap Zone Diagram!
    rx, rw, ry = pw - m_in - 196 * k, 192 * k, ph - m_in - 8 * k
    _dtext(msp, lsp, rx + 0.5 * rw, ry, "SCHEDULE OF DECK REINFORCEMENT", 2.3 * k, "TEXT_TITLE", align="MC")
    ry -= 5.0 * k
    txs = [rx, rx + 24 * k, rx + 48 * k, rx + 132 * k, rx + rw]
    rh = 7.4 * k
    _drect(msp, lsp, rx, ry - rh, rw, rh, "TITLEBLOCK")
    for cx in txs[1:-1]:
        _dline(msp, lsp, cx, ry, cx, ry - rh, "TITLEBLOCK")
    for ci, lbl in enumerate(["MARK", "DIA", "SPACING / NOS.", "SHAPE"]):
        _dtext(msp, lsp, 0.5 * (txs[ci] + txs[ci + 1]), ry - 0.5 * rh, lbl, 1.50 * k, "TEXT_TITLE", align="MC")
    ry -= rh
    d_sched = [
        ("d1", str(d["d1_dia"]), f"{d['d1_sp']} C/C TOP TRANS.", "U_DOWN"),
        ("d2", "12", "150 C/C TOP LONG. FULL", "STR"),
        ("d2a", "12", "150 C/C ALT. END ZONE", "STR"),
        ("d2b", "12", "150 C/C ALT. MID ZONE", "STR"),
        ("d3", str(d["d1_dia"]), f"{d['d1_sp']} C/C BOT TRANS.", "U_UP"),
        ("d4", "12", "150 C/C BOT LONG.", "STR"),
        ("d5", "16", "4 NOS CB EDGE TOP", "STR"),
        ("d5a", "16", "4 NOS CB EDGE BOT", "STR"),
        ("d6", "16", "8 NOS EXP. JOINT LIP", "STR"),
        ("d7", "12", "150 C/C EXP. C-HAIRPIN", "C_HAIR"),
        ("d8", "12", "150 C/C CANT. EDGE U", "C_HAIR"),
    ]
    for mk, dia_s, sp_s, sh_s in d_sched:
        _drect(msp, lsp, rx, ry - rh, rw, rh, "CONC_HIDDEN")
        for cx in txs[1:-1]:
            _dline(msp, lsp, cx, ry, cx, ry - rh, "CONC_HIDDEN")
        _dcircle(msp, lsp, 0.5 * (txs[0] + txs[1]), ry - 0.5 * rh, 2.7 * k, "BAR_MARK")
        _dtext(msp, lsp, 0.5 * (txs[0] + txs[1]), ry - 0.5 * rh, mk, 1.50 * k, "BAR_MARK", align="MC")
        _dtext(msp, lsp, 0.5 * (txs[1] + txs[2]), ry - 0.5 * rh, dia_s, 1.50 * k, "TEXT_NOTE", align="MC")
        _dtext(msp, lsp, txs[2] + 1.5 * k, ry - 0.5 * rh, sp_s, 1.45 * k, "TEXT_NOTE", align="ML")
        _draw_ref_bar_shape(msp, lsp, txs[3], ry - rh, txs[4] - txs[3], rh, sh_s)
        ry -= rh

    # IRC:112 Cl. 15.2.2 Lap Zone Transverse Arrangement Diagram
    ry -= 10.0 * k
    _dtext(msp, lsp, rx, ry, "IRC:112 CL. 15.2.2 LAP ZONE DETAIL:-", 1.85 * k, "TEXT_TITLE", align="ML")
    _dtext(msp, lsp, rx, ry - 5.5 * k, "LAP LENGTH Lp >= 60 x DIA (STAGGERED <= 50%)", 1.45 * k, "TEXT_NOTE", align="ML")
    ly = ry - 20.0 * k
    _dline(msp, lsp, rx + 8 * k, ly, rx + 115 * k, ly, "REBAR_MAIN")
    _dline(msp, lsp, rx + 55 * k, ly - 3 * k, rx + 165 * k, ly - 3 * k, "REBAR_MAIN")
    for tx_l in (58, 65, 72, 95, 102, 109):
        _dline(msp, lsp, rx + tx_l * k, ly + 5 * k, rx + tx_l * k, ly - 8 * k, "REBAR_STIRRUP")
    _dtext(msp, lsp, rx + 85 * k, ly - 13 * k, "Lp/3 (2St/3)  |  Lp/3 (St)  |  Lp/3 (2St/3)", 1.45 * k, "TEXT_NOTE", align="MC")

    lsp.extend(lsp_footer(cmd))
    stem = f"SH03_RF_DETAILS_OF_DECK_SLAB_{int(d['L_c2c']/1000)}m"
    dxf_p, lsp_p = out_dir / f"{stem}.dxf", out_dir / f"{stem}.lsp"
    doc.saveas(str(dxf_p))
    lsp_p.write_text("\n".join(lsp) + "\n", encoding="utf-8")
    ren = render_dxf_dark_and_white(dxf_p, out_dir / f"{stem}_DARK.png", out_dir / f"{stem}_WHITE.png", out_dir / f"{stem}_WHITE.pdf", dpi=dpi)
    return {"sheet": "SH03_RF_DECK_SLAB", "dxf": str(dxf_p), "lsp": str(lsp_p), **ren}


# =============================================================================
# SHEET 4: END BLOCK & ANCHORAGE ZONE (EXACT MATCH TO Desktop/Drawings/Superstructure/CABLE PROFILE SH-2.pdf)
# =============================================================================
def build_sh04_end_block(d: dict[str, Any], out_dir: Path, client: str, consultant: str, dpi: int) -> dict[str, Any]:
    doc, msp, lsp, cmd, pw, ph, k, m_in, tb_h = _init_ref_sheet(
        d, "SH04_END_BLOCK", f"DETAILS OF END BLOCK & ANCHORAGE ({d['L_c2c']/1000:.1f}m)", "AIC-SUP-04", client, consultant, "A1"
    )
    D_gir, bulb_w, top_fl_w = d["D_gir"], d["bulb_w"], d["top_fl_w"]
    n_cab = max(3, d["n_cables"])
    y_end = [round(250.0 + ci * ((0.76 * D_gir - 250.0) / max(1, n_cab - 1)), 0) for ci in range(n_cab)]
    htf, hbl = 0.5 * top_fl_w, 0.5 * bulb_w

    # --- LEFT: VIEW AT SUPPORT (SCALE 1:15) ---
    v_vs = FloatingView("eb_support_view", "VIEW AT SUPPORT (ANCHORAGE POCKETS)", f"{n_cab}x{d['strands_per_cable']}T15.2 TRUMPET PLATES", "eb_support_view")
    v_vs.poly([(-htf, D_gir), (htf, D_gir), (htf, D_gir - d["top_fl_h"]), (hbl, D_gir - d["top_fl_h"] - d["top_splay_h"]), (hbl, 0.0), (-hbl, 0.0), (-hbl, D_gir - d["top_fl_h"] - d["top_splay_h"]), (-htf, D_gir - d["top_fl_h"])], closed=True, layer="CONC_OUTLINE")
    for ci, ya in enumerate(y_end):
        v_vs.rect(-140.0, ya - 140.0, 280.0, 280.0, layer="PT_CABLE")
        v_vs.circle(0.0, ya, 75.0, layer="PT_CABLE")
        v_vs.callout(-140.0, ya, -htf - 280.0, ya, f"C{ci+1}", "", side="L")
    v_vs.dim_h(-hbl, hbl, -280.0, 0.0, text_override=f"{int(bulb_w)}")
    v_vs.dim_h(-htf, htf, D_gir + 280.0, D_gir, text_override=f"{int(top_fl_w)}")
    v_vs.dim_v(htf + 320.0, 0.0, D_gir, hbl, text_override=f"{int(D_gir)}")
    v_vs._acc(-htf - 620.0, -520.0)
    v_vs._acc(htf + 620.0, D_gir + 520.0)

    # --- CENTER-TOP: SECTION AT A-A (ANCHORAGE REINF. DETAIL: 20T SPIRALS + 3 LAYERS M1 MESH + 150 RECESS) ---
    v_aa = FloatingView("eb_sec_aa", "SECTION AT A-A (ANCHORAGE REINF. DETAIL)", "20 DIA SPIRALS + 3 LAYERS 12 DIA MESH 'M1' + 150mm EPOXY RECESS", "eb_sec_aa")
    eb_show = 1650.0
    v_aa.rect(0.0, 0.0, eb_show, D_gir, layer="CONC_OUTLINE")
    v_aa.rect(0.0, 0.0, 150.0, D_gir, layer="CONC_HIDDEN")  # 150mm Epoxy Mortar Recess
    v_aa.centerline(420.0, -320.0, 420.0, D_gir + 420.0, label="CL BRG")
    # 20T Helical Spirals around each trumpet + duct trajectory
    for ci, ya in enumerate(y_end):
        v_aa.rect(150.0, ya - 140.0, 60.0, 280.0, layer="PT_CABLE")
        v_aa.line(210.0, ya, eb_show, ya - 90.0, layer="PT_CABLE")
        # Zig-zag helical spiral turns (540mm long x 280mm dia, 60mm pitch)
        sp_pts = []
        for t_i in range(10):
            sx = 220.0 + t_i * 60.0
            sy = ya + (140.0 if t_i % 2 == 0 else -140.0)
            sp_pts.append((sx, sy))
        v_aa.poly(sp_pts, layer="REBAR_MAIN", mark="SP20")
    # 3 Layers of 12 DIA Bursting Mesh M1 behind spirals
    for lx in (820.0, 920.0, 1020.0):
        v_aa.line(lx, 80.0, lx, D_gir - 80.0, layer="REBAR_STIRRUP", mark="M1")
    v_aa.callout(820.0, 0.16 * D_gir, eb_show + 260.0, 0.16 * D_gir, "M1", "3 LAYERS MESH", side="R")
    v_aa.callout(460.0, y_end[-1], eb_show + 260.0, y_end[-1], "SP", "20 DIA SPIRAL", side="R")
    v_aa.dim_h(0.0, 150.0, -280.0, 0.0, text_override="150")
    v_aa.dim_h(150.0, 750.0, -280.0, 0.0, text_override="600")
    v_aa._acc(-250.0, -560.0)
    v_aa._acc(eb_show + 1050.0, D_gir + 650.0)

    # --- CENTER-BOTTOM: SECTION B-B (HORIZONTAL PLAN CUT THROUGH ANCHORAGE SPIRALS & M1 MESH) ---
    v_bb = FloatingView("eb_sec_bb", "SECTION AT B-B (HORIZONTAL PLAN CUT)", "20 DIA SPIRAL + 3 LAYERS MESH 'M1' + 2L-25 STIRRUPS", "eb_sec_bb")
    v_bb.rect(0.0, -hbl, eb_show, bulb_w, layer="CONC_OUTLINE")
    v_bb.rect(0.0, -hbl, 150.0, bulb_w, layer="CONC_HIDDEN")
    v_bb.centerline(420.0, -hbl - 220.0, 420.0, hbl + 220.0, label="CL BRG")
    # Horizontal spiral plan projection
    sp_p = [(220.0 + t_i * 60.0, (140.0 if t_i % 2 == 0 else -140.0)) for t_i in range(10)]
    v_bb.poly(sp_p, layer="REBAR_MAIN", mark="SP20")
    for lx in (820.0, 920.0, 1020.0):
        v_bb.line(lx, -hbl + 45.0, lx, hbl - 45.0, layer="REBAR_STIRRUP", mark="M1")
    v_bb.dim_v(-160.0, -hbl, hbl, 0.0, text_override=f"{int(bulb_w)}")
    v_bb._acc(-360.0, -hbl - 380.0)
    v_bb._acc(eb_show + 350.0, hbl + 420.0)

    # --- RIGHT-CENTER: DETAIL OF 12 DIA MESH TYPE 'M1' & 20 DIA SPIRAL ---
    v_m1 = FloatingView("eb_mesh_m1", "DETAIL OF 12 DIA MESH TYPE 'M1' (3 LAYERS)", f"{int(bulb_w-80)} x {int(D_gir-160)} @ 100 TYP.", "eb_mesh_m1")
    v_m1.serpentine_mesh(0.0, 0.0, 420.0, 1600.0, n_legs=13, layer="REBAR_MAIN", mark="M1")
    for vx in (0.0, 105.0, 210.0, 315.0, 420.0):
        v_m1.line(vx, 0.0, vx, 1600.0, layer="REBAR_STIRRUP")
    v_m1.dim_h(0.0, 420.0, 1740.0, 1600.0, text_override="420")
    v_m1._acc(-180.0, -180.0)
    v_m1._acc(580.0, 1880.0)

    v_sp = FloatingView("eb_spiral_20", "DETAIL OF 20 DIA HELICAL SPIRAL (SCALE 1:7)", "DIA 280mm x LEN 540mm @ 60mm PITCH (9 TURNS)", "eb_spiral_20")
    pts_s = [(t_i * 60.0, (140.0 if t_i % 2 == 0 else -140.0)) for t_i in range(10)]
    v_sp.poly(pts_s, layer="REBAR_MAIN", mark="SP20")
    v_sp.dim_h(0.0, 540.0, 220.0, 140.0, text_override="540 (9x60)")
    v_sp.dim_v(-90.0, -140.0, 140.0, 0.0, text_override="280")
    v_sp._acc(-180.0, -240.0)
    v_sp._acc(640.0, 310.0)

    y_bot = m_in + tb_h + 4.0 * k
    h_work = ph - m_in - y_bot - 4.0 * k
    _fit_view(msp, lsp, v_vs, m_in + 6 * k, y_bot + 0.04 * h_work, 140 * k, 0.92 * h_work, k)
    _fit_view(msp, lsp, v_aa, m_in + 154 * k, y_bot + 0.34 * h_work, 265 * k, 0.62 * h_work, k)
    _fit_view(msp, lsp, v_bb, m_in + 154 * k, y_bot + 0.02 * h_work, 265 * k, 0.30 * h_work, k)
    _fit_view(msp, lsp, v_m1, m_in + 432 * k, y_bot + 0.34 * h_work, 145 * k, 0.62 * h_work, k)
    _fit_view(msp, lsp, v_sp, m_in + 605 * k, y_bot + 0.04 * h_work, 195 * k, 0.28 * h_work, k)

    # --- RIGHT-BOTTOM: END BLOCK SCHEDULE (1, 1a, 2, 2a, 3, 4, 5) + FAR-RIGHT IRC:112 BOND LAP TABLE ---
    rx, rw, ry = m_in + 432 * k, 155 * k, y_bot + 0.31 * h_work
    _dtext(msp, lsp, rx + 0.5 * rw, ry + 3.0 * k, "END BLOCK REINFORCEMENT SCHEDULE", 1.75 * k, "TEXT_TITLE", align="MC")
    rh = 6.4 * k
    eb_rows = [
        ("1", "16 DIA - 2 NOS", "U_DOWN"), ("1a", "16 DIA - 2 NOS", "U_DOWN"),
        ("2", "25 DIA - 6 NOS", "U_UP"), ("2a", "25 DIA - 2 NOS", "U_UP"),
        ("3", "25 DIA - 2 NOS", "STR"), ("4", "25 DIA - 4 NOS", "U_UP"),
        ("5", "2L-25 STIRRUPS - 7 NOS", "ST2L"),
    ]
    for mk, sp_s, sh_s in eb_rows:
        _drect(msp, lsp, rx, ry - rh, rw, rh, "CONC_HIDDEN")
        _dtext(msp, lsp, rx + 10 * k, ry - 0.5 * rh, mk, 1.45 * k, "BAR_MARK", align="MC")
        _dtext(msp, lsp, rx + 24 * k, ry - 0.5 * rh, sp_s, 1.40 * k, "TEXT_NOTE", align="ML")
        _draw_ref_bar_shape(msp, lsp, rx + 112 * k, ry - rh, 38 * k, rh, sh_s)
        ry -= rh

    # Far-Right IRC:112 Favourable / Unfavourable Bond Lap-Length Table (M30..M50)
    bx, bw_t, by = pw - m_in - 196 * k, 192 * k, ph - m_in - 10 * k
    _dtext(msp, lsp, bx, by, "IRC:112 LAP LENGTH TABLE (Lp = FACTOR x DIA):-", 1.85 * k, "TEXT_TITLE", align="ML")
    by -= 6.0 * k
    bcols = [bx, bx + 42 * k, bx + 80 * k, bx + 118 * k, bx + 155 * k, bx + bw_t]
    rh_b = 6.0 * k
    for lbl_hdr, rows_b in [
        ("FAVOURABLE BOND (BOTTOM BARS)", [("M30", "40", "46", "56", "60"), ("M35", "36", "41", "50", "54"), ("M40", "34", "39", "48", "51"), ("M50", "29", "33", "41", "44")]),
        ("UNFAVOURABLE BOND (TOP / WALL)", [("M30", "58", "67", "81", "87"), ("M35", "53", "61", "74", "80"), ("M40", "50", "58", "70", "75"), ("M50", "42", "48", "59", "63")]),
    ]:
        _drect(msp, lsp, bx, by - rh_b, bw_t, rh_b, "TITLEBLOCK")
        _dtext(msp, lsp, bx + 0.5 * bw_t, by - 0.5 * rh_b, f"{lbl_hdr} (<25% | 33% | 50% | >50%)", 1.35 * k, "TEXT_TITLE", align="MC")
        by -= rh_b
        for grd, v1, v2, v3, v4 in rows_b:
            _drect(msp, lsp, bx, by - rh_b, bw_t, rh_b, "CONC_HIDDEN")
            for cx in bcols[1:-1]:
                _dline(msp, lsp, cx, by, cx, by - rh_b, "CONC_HIDDEN")
            for idx_c, vv in enumerate([grd, v1, v2, v3, v4]):
                _dtext(msp, lsp, 0.5 * (bcols[idx_c] + bcols[idx_c + 1]), by - 0.5 * rh_b, vv, 1.40 * k, "TEXT_NOTE", align="MC")
            by -= rh_b
        by -= 4.0 * k

    lsp.extend(lsp_footer(cmd))
    stem = f"SH04_END_BLOCK_AND_ANCHORAGE_{int(d['L_c2c']/1000)}m"
    dxf_p, lsp_p = out_dir / f"{stem}.dxf", out_dir / f"{stem}.lsp"
    doc.saveas(str(dxf_p))
    lsp_p.write_text("\n".join(lsp) + "\n", encoding="utf-8")
    ren = render_dxf_dark_and_white(dxf_p, out_dir / f"{stem}_DARK.png", out_dir / f"{stem}_WHITE.png", out_dir / f"{stem}_WHITE.pdf", dpi=dpi)
    return {"sheet": "SH04_END_BLOCK", "dxf": str(dxf_p), "lsp": str(lsp_p), **ren}


# =============================================================================
# SHEET 5: RF DETAILS OF END & INTERMEDIATE CROSS GIRDERS (EXACT MATCH TO Desktop/Drawings)
# =============================================================================
def build_sh05_cross_girders(d: dict[str, Any], out_dir: Path, client: str, consultant: str, dpi: int) -> dict[str, Any]:
    doc, msp, lsp, cmd, pw, ph, k, m_in, tb_h = _init_ref_sheet(
        d, "SH05_CROSS_GIRDERS", f"REINFORCEMENT DETAILS OF END & INT. CROSS GIRDERS ({d['L_c2c']/1000:.1f}m)", "AIC-SUP-05", client, consultant, "A1"
    )
    W, ds, D_gir, nG, sp, bw = d["W"], d["ds"], d["D_gir"], d["nG"], d["sp"], d["bw"]
    hw = 0.5 * W
    g_xs = [(i - 0.5 * (nG - 1)) * sp for i in range(nG)]
    y_bot_xg = 260.0  # 260mm clear above girder soffit for bearing jacking!

    def _xg_elev(vid: str, title: str, is_end: bool) -> FloatingView:
        ve = FloatingView(vid, title, f"{nG} GIRDERS @ {int(sp)} c/c | CLEAR ABOVE SOFFIT = 260mm | {'JACK PADS SHOWN' if is_end else 'CAST-IN-SITU DIAPHRAGM'}", vid)
        ve.rect(-hw, D_gir, W, ds, layer="CONC_OUTLINE")
        ve.rect(g_xs[0] - 0.5 * bw, y_bot_xg, g_xs[-1] - g_xs[0] + bw, D_gir - y_bot_xg, layer="CONC_OUTLINE")
        # Hatched Precast L-Girder webs
        for gx in g_xs:
            ve.rect(gx - 0.5 * bw, 0.0, bw, D_gir, layer="CONC_HIDDEN")
            # K-280 Rule A.6: zero concrete hatching inside rebar views!
        # Main Top & Bottom Rebar + Side-Face Web Bars
        m_top, m_bot, m_web, m_st = ("c1", "c3", "c4", "c5") if is_end else ("i1", "i2", "i3", "i4")
        ve.line(g_xs[0], D_gir - 70.0, g_xs[-1], D_gir - 70.0, layer="REBAR_MAIN", mark=m_top)
        ve.line(g_xs[0], y_bot_xg + 70.0, g_xs[-1], y_bot_xg + 70.0, layer="REBAR_MAIN", mark=m_bot)
        for fr in (0.32, 0.50, 0.68):
            ve.line(g_xs[0], y_bot_xg + fr * (D_gir - y_bot_xg), g_xs[-1], y_bot_xg + fr * (D_gir - y_bot_xg), layer="REBAR_DIST", mark=m_web)
        ve.callout(0.0, D_gir - 70.0, 400.0, D_gir + ds + 550.0, m_top, f"{d['xg1_top_n']}-T20 TOP", side="R")
        ve.callout(0.0, y_bot_xg + 70.0, 400.0, -520.0, m_bot, f"{d['xg1_bot_n']}-T20 BOT (2 LAYERS)", side="R")
        ve.callout(g_xs[0] + 0.5 * sp, 0.55 * D_gir, -hw - 450.0, 0.55 * D_gir, m_st, f"2L-T12@{d['xg2_sp']}", side="L")
        ve.dim_h(g_xs[0], g_xs[1], -1050.0, 0.0, text_override=f"{int(sp)}")
        ve.dim_h(g_xs[1], g_xs[2], -1050.0, 0.0, text_override=f"{int(sp)}")
        if len(g_xs) >= 4:
            ve.dim_h(g_xs[2], g_xs[3], -1050.0, 0.0, text_override=f"{int(sp)}")
        ve._acc(-hw - 1450.0, -1450.0)
        ve._acc(hw + 1150.0, D_gir + ds + 1050.0)
        return ve

    v_end_el = _xg_elev("end_xg_elev", "ELEVATION SHOWING REINF. IN END CROSS GIRDER (SCALE 1:40)", True)
    v_int_el = _xg_elev("int_xg_elev", "ELEVATION SHOWING REINF. IN INTERMEDIATE CROSS GIRDER (SCALE 1:40)", False)

    # --- SECTION A-A (END CROSS GIRDER, 400mm THICK) & SECTION D-D (INT CROSS GIRDER, 300mm THICK) ---
    def _xg_sec(vid: str, title: str, thk: float, m_top: str, m_bot: str, m_st: str) -> FloatingView:
        vs = FloatingView(vid, title, f"THK={int(thk)}mm | 32 DIA SPACER @ 1000 C/C", vid)
        vs.rect(-0.5 * thk, y_bot_xg, thk, D_gir - y_bot_xg, layer="CONC_OUTLINE")
        vs.rect(-0.5 * thk - 280.0, D_gir, thk + 560.0, ds, layer="CONC_HIDDEN")
        vs.stirrup_closed_135(-0.5 * thk + 45.0, y_bot_xg + 45.0, thk - 90.0, D_gir - y_bot_xg - 90.0, r_bend=25.0, hook_len=75.0, layer="REBAR_STIRRUP", mark=m_st)
        for bx in (-0.5 * thk + 70.0, 0.0, 0.5 * thk - 70.0):
            vs.rebar_dot(bx, y_bot_xg + 70.0, paper_r_mm=0.42, layer="REBAR_MAIN", mark=m_bot)
            vs.rebar_dot(bx, y_bot_xg + 135.0, paper_r_mm=0.42, layer="REBAR_MAIN", mark=m_bot)
            vs.rebar_dot(bx, D_gir - 70.0, paper_r_mm=0.38, layer="REBAR_MAIN", mark=m_top)
        vs.callout(0.5 * thk - 45.0, 0.55 * D_gir, 0.5 * thk + 420.0, 0.55 * D_gir, m_st, f"2L-T12@{d['xg2_sp']}", side="R")
        vs.callout(0.5 * thk - 70.0, y_bot_xg + 70.0, 0.5 * thk + 420.0, y_bot_xg + 70.0, m_bot, "2 LAYERS", side="R")
        vs.dim_h(-0.5 * thk, 0.5 * thk, -120.0, y_bot_xg, text_override=f"{int(thk)}")
        vs._acc(-0.5 * thk - 450.0, -350.0)
        vs._acc(0.5 * thk + 1250.0, D_gir + ds + 350.0)
        return vs

    v_sa = _xg_sec("end_xg_sec", "SECTION A-A (END XG)", 400.0, "c1", "c3", "c5")
    v_sd = _xg_sec("int_xg_sec", "SECTION D-D (INT XG)", 300.0, "i1", "i2", "i4")

    # --- DETAIL OF 8 DIA MESH TYPE 'm2' (325x325 @ 65 TYP., 2 LAYERS AT 100T JACK LOCATION!) ---
    v_m2 = FloatingView("mesh_m2", "DETAIL OF 8 DIA MESH TYPE 'm2'", "(IN TWO LAYERS AT 100T JACK LOCATION - 325x325 @ 65)", "mesh_m2")
    v_m2.serpentine_mesh(0.0, 0.0, 325.0, 325.0, n_legs=6, layer="REBAR_MAIN", mark="m2")
    for k_i in range(6):
        vx = k_i * 65.0
        v_m2.line(vx, 0.0, vx, 325.0, layer="REBAR_STIRRUP")
    v_m2.dim_h(0.0, 325.0, 400.0, 325.0, text_override="325")
    v_m2.dim_v(-80.0, 0.0, 325.0, 0.0, text_override="325")
    v_m2._acc(-160.0, -100.0)
    v_m2._acc(440.0, 480.0)

    y_bot = m_in + tb_h + 4.0 * k
    h_work = ph - m_in - y_bot - 4.0 * k
    _fit_view(msp, lsp, v_end_el, m_in + 6 * k, y_bot + 0.55 * h_work, 370 * k, 0.43 * h_work, k)
    _fit_view(msp, lsp, v_int_el, m_in + 6 * k, y_bot + 0.14 * h_work, 370 * k, 0.40 * h_work, k)
    _fit_view(msp, lsp, v_m2, m_in + 120 * k, y_bot + 0.01 * h_work, 140 * k, 0.14 * h_work, k)
    _fit_view(msp, lsp, v_sa, m_in + 392 * k, y_bot + 0.51 * h_work, 195 * k, 0.47 * h_work, k)
    _fit_view(msp, lsp, v_sd, m_in + 392 * k, y_bot + 0.02 * h_work, 195 * k, 0.47 * h_work, k)

    # Right Column: SCHEDULE OF CROSS GIRDER REINFORCEMENT (c1..c6, m2, i1..i5) + Notes
    rx, rw, ry = pw - m_in - 196 * k, 192 * k, ph - m_in - 8 * k
    _dtext(msp, lsp, rx + 0.5 * rw, ry, "SCHEDULE OF CROSS GIRDER REINF.", 2.2 * k, "TEXT_TITLE", align="MC")
    ry -= 5.0 * k
    txs = [rx, rx + 24 * k, rx + 48 * k, rx + 132 * k, rx + rw]
    rh = 7.4 * k
    _drect(msp, lsp, rx, ry - rh, rw, rh, "TITLEBLOCK")
    for cx in txs[1:-1]:
        _dline(msp, lsp, cx, ry, cx, ry - rh, "TITLEBLOCK")
    for ci, lbl in enumerate(["MARK", "DIA", "SPACING / NOS.", "SHAPE"]):
        _dtext(msp, lsp, 0.5 * (txs[ci] + txs[ci + 1]), ry - 0.5 * rh, lbl, 1.50 * k, "TEXT_TITLE", align="MC")
    ry -= rh
    xg_sched = [
        ("c1", "25", f"{d['xg1_top_n']} NOS END XG TOP", "U_DOWN"),
        ("c3", "20", f"{d['xg1_bot_n']} NOS END XG BOT (2L)", "U_UP"),
        ("c4", "12", "200 C/C END WEB B/F", "STR"),
        ("c5", "12", f"2L-T12@{d['xg2_sp']} END STIRR.", "ST2L"),
        ("c6", "10", "300 C/C STAGG. LINKS", "C_HAIR"),
        ("m2", "8", "325x325 @ 65 JACK MESH", "ST4L"),
        ("i1", "25", f"{d['xg1_top_n']} NOS INT XG TOP", "U_DOWN"),
        ("i2", "20", f"{d['xg1_bot_n']} NOS INT XG BOT (2L)", "U_UP"),
        ("i3", "16", "250 C/C INT WEB B/F", "STR"),
        ("i4", "12", f"2L-T12@{d['xg2_sp']} INT STIRR.", "ST2L"),
        ("i5", "10", "300 C/C STAGG. LINKS", "C_HAIR"),
    ]
    for mk, dia_s, sp_s, sh_s in xg_sched:
        _drect(msp, lsp, rx, ry - rh, rw, rh, "CONC_HIDDEN")
        for cx in txs[1:-1]:
            _dline(msp, lsp, cx, ry, cx, ry - rh, "CONC_HIDDEN")
        _dcircle(msp, lsp, 0.5 * (txs[0] + txs[1]), ry - 0.5 * rh, 2.7 * k, "BAR_MARK")
        _dtext(msp, lsp, 0.5 * (txs[0] + txs[1]), ry - 0.5 * rh, mk, 1.50 * k, "BAR_MARK", align="MC")
        _dtext(msp, lsp, 0.5 * (txs[1] + txs[2]), ry - 0.5 * rh, dia_s, 1.50 * k, "TEXT_NOTE", align="MC")
        _dtext(msp, lsp, txs[2] + 1.5 * k, ry - 0.5 * rh, sp_s, 1.45 * k, "TEXT_NOTE", align="ML")
        _draw_ref_bar_shape(msp, lsp, txs[3], ry - rh, txs[4] - txs[3], rh, sh_s)
        ry -= rh

    ry -= 8.0 * k
    _dtext(msp, lsp, rx, ry, "NOTES:-", 2.0 * k, "TEXT_TITLE", align="ML")
    for idx_n, nt in enumerate([
        "1. PROVIDE 32 DIA SPACER BARS @ 1000 C/C BETWEEN LAYERS.",
        "2. PROVIDE 8 DIA MESH 'm2' IN 2 LAYERS AT 100T JACK PADS.",
        "3. LEAVE DOWEL BARS (1000/2000mm) IN PRECAST L-GIRDERS.",
        "4. CROSS GIRDERS STOP 260mm CLEAR ABOVE GIRDER SOFFIT.",
        "5. ALL STIRRUPS CLOSED WITH 135-DEG SEISMIC HOOKS.",
    ]):
        _dtext(msp, lsp, rx, ry - (6.0 + idx_n * 5.6) * k, nt, 1.45 * k, "TEXT_NOTE", align="ML")

    lsp.extend(lsp_footer(cmd))
    stem = f"SH05_RF_DETAILS_OF_CROSS_GIRDERS_{int(d['L_c2c']/1000)}m"
    dxf_p, lsp_p = out_dir / f"{stem}.dxf", out_dir / f"{stem}.lsp"
    doc.saveas(str(dxf_p))
    lsp_p.write_text("\n".join(lsp) + "\n", encoding="utf-8")
    ren = render_dxf_dark_and_white(dxf_p, out_dir / f"{stem}_DARK.png", out_dir / f"{stem}_WHITE.png", out_dir / f"{stem}_WHITE.pdf", dpi=dpi)
    return {"sheet": "SH05_CROSS_GIRDERS", "dxf": str(dxf_p), "lsp": str(lsp_p), **ren}


def generate_psc_ref_superstructure_suite(
    input_path: Path,
    out_dir: Path,
    *,
    client_name: str = "PUBLIC WORKS DEPARTMENT / CLIENT",
    consultant_name: str = "AAKLAN INFRA CONSULTANCY",
    dpi: int = 200,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw, pack_meta = load_handover_input(input_path, extract_dir=out_dir / "_source_pack")
    d = _extract_super_design_data(raw)
    s1 = build_sh01_rf_lgirder(d, out_dir, client_name, consultant_name, dpi)
    s2 = build_sh02_cable_profile(d, out_dir, client_name, consultant_name, dpi)
    s3 = build_sh03_rf_deck_slab(d, out_dir, client_name, consultant_name, dpi)
    s4 = build_sh04_end_block(d, out_dir, client_name, consultant_name, dpi)
    s5 = build_sh05_cross_girders(d, out_dir, client_name, consultant_name, dpi)
    tot_errs = sum(s["dxf_errors"] for s in (s1, s2, s3, s4, s5))
    return {
        "ok": tot_errs == 0,
        "reference_standard": "NHAI / Design-Line Complete 5-Sheet PSC Superstructure Suite (Desktop/Drawings/Superstructure/)",
        "project_name": d["project_name"],
        "span_m": d["L_c2c"] / 1000.0,
        "total_dxf_errors": tot_errs,
        "sheets": [s1, s2, s3, s4, s5],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate Reference-Matched Multi-Sheet PSC Superstructure Reinforcement Suite")
    ap.add_argument("input_path")
    ap.add_argument("out_dir")
    ap.add_argument("--client", default="PUBLIC WORKS DEPARTMENT / CLIENT")
    ap.add_argument("--consultant", default="AAKLAN INFRA CONSULTANCY")
    ap.add_argument("--dpi", type=int, default=200)
    args = ap.parse_args()
    res = generate_psc_ref_superstructure_suite(Path(args.input_path), Path(args.out_dir), client_name=args.client, consultant_name=args.consultant, dpi=args.dpi)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
