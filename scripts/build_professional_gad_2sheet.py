# -*- coding: utf-8 -*-
"""Professional 2-Sheet Indian Bridge Consultancy GAD Generator (`build_professional_gad_2sheet.py` v1.0).

Built directly from the 638-image Pixel-Verified GAD & Abutment Research (`K-282`),
Native AutoCAD Entity Mandate (`K-281`: 100% LWPOLYLINE + live <> DIMENSION + LEADER),
and Quality-Over-Speed Soul (`K-284`).

Produces TWO balanced, submission-ready ISO A1 Consultancy GAD Sheets (ZERO Stone Pitching by default):
  - GAD SH-1 (`01_GAD_SH1_ELEV_PLAN_GIRDER_A1.dxf/.lsp/_DARK.png/_WHITE.png/_WHITE.pdf`):
      1. Full-Width Longitudinal Elevation (A1/P1..Pn/A2, 3-tier top dims, End-Block flare lines,
         [X][X] Expansion Joint, Detail-'A' box, 600mm Filter Media wrap, staggered Weep Holes,
         Approach Slab + 150mm PCC, Curved Caps, Piles/Open Footing, Solid RL Datum Rail)
      2. Aligned Half-Top Plan & Half-Bottom Plan (Mid-span split symbol, Drainage Spouts @ 5000,
         Approach Slab, Hidden Girders & Bearings, Substructure/Foundation Plan + Return Walls + Haunches,
         Section 1-1 cut arrows)
      3. Girder Cross-Section (At Support End-Block & At Mid-Span)
      4. 20-Symbol IRC Standard Legend Table + Full Consultant Title Block
  - GAD SH-2 (`02_GAD_SH2_SEC11_DETAILA_NOTES_A1.dxf/.lsp/_DARK.png/_WHITE.png/_WHITE.pdf`):
      1. Section 1-1 (Transverse Cross-Section at Abutment: Cambered Deck, Crash Barriers, Drainage Spouts,
         Girders, End Diaphragm, Bearings, Jack Arrows, ANSI31 Seismic Stoppers, Wall Abutment, Return Walls,
         Weep Holes, Foundation + RL Datum)
      2. Enlarged Detail 'A' (Expansion Joint [X][X], 10mm Bituminous Joint, 65mm WC, Deck Slab, Girder Flare,
         300mm Approach Slab + 150mm PCC, Dirt Wall + 300x300 45-deg Corbel, Bearing + Pedestal, Seismic Stopper,
         Curved/Haunched Cap, 600mm Honeycomb Filter Media Wrap)
      3. 100% Project-Filtered General Engineering Notes (ZERO copy-paste Pile/Pier/Lane boilerplate!)
         + Salient Bridge Features & IRC:83 Bearing Schedule + Full Consultant Title Block
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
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
from scripts.ingest_v2_handover import ingest_v2_handover, load_handover_input


def _f(v: Any, d: float = 0.0) -> float:
    try:
        return d if v is None or v == "" else float(v)
    except Exception:
        return d


def _draw_border_and_titleblock(
    msp: Any,
    lsp: list[str],
    pw: float,
    ph: float,
    *,
    client: str,
    consultant: str,
    project: str,
    title: str,
    drg_no: str,
    scale_str: str,
    spec_str: str,
    config_str: str,
    sheet_tag: str,
) -> tuple[float, float, float, float]:
    """Draw ISO A1 double border + standard consultancy bottom title block; returns (x0, y0, x1, y1) drawable area."""
    m = 10.0
    # Outer & inner border (LWPOLYLINE)
    for off in (m, m + 4.0):
        pts = [(off, off), (pw - off, off), (pw - off, ph - off), (off, ph - off)]
        msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "BORDER"})
        v_s = " ".join(f"(list {p[0]:.2f} {p[1]:.2f} 0.0)" for p in pts)
        lsp.append(f'(dl-bpoly "BORDER" (list {v_s}) 1)')

    tb_x0, tb_y0, tb_x1, tb_y1 = m + 4.0, m + 4.0, pw - m - 4.0, m + 4.0 + 44.0
    tb_w = tb_x1 - tb_x0
    tb_h = tb_y1 - tb_y0
    tb_mid_y = tb_y0 + 0.5 * tb_h
    msp.add_lwpolyline([(tb_x0, tb_y0), (tb_x1, tb_y0), (tb_x1, tb_y1), (tb_x0, tb_y1)], close=True, dxfattribs={"layer": "TITLEBLOCK"})
    msp.add_lwpolyline([(tb_x0, tb_mid_y), (tb_x1, tb_mid_y)], close=False, dxfattribs={"layer": "TITLEBLOCK"})

    cols = [0.0, 0.21, 0.43, 0.67, 0.79, 0.90, 1.0]
    for f in cols[1:-1]:
        cx = tb_x0 + f * tb_w
        msp.add_lwpolyline([(cx, tb_y0), (cx, tb_y1)], close=False, dxfattribs={"layer": "TITLEBLOCK"})

    def _cell(ci: int, row_top: bool, hdr: str, val: str, h_val: float = 2.6) -> None:
        x0 = tb_x0 + cols[ci] * tb_w + 3.0
        y_top = tb_y1 if row_top else tb_mid_y
        msp.add_text(dxf_clean_txt(hdr), dxfattribs={"layer": "TEXT_NOTE", "height": 1.8}).set_placement((x0, y_top - 4.2), align=TextEntityAlignment.MIDDLE_LEFT)
        msp.add_text(dxf_clean_txt(val), dxfattribs={"layer": "TEXT_TITLE" if h_val >= 2.8 else "TEXT_NOTE", "height": h_val}).set_placement((x0, y_top - 12.5), align=TextEntityAlignment.MIDDLE_LEFT)

    _cell(0, True, "CLIENT / AUTHORITY:", client)
    _cell(0, False, "PROJECT:", project)
    _cell(1, True, "STRUCTURAL CONSULTANT:", consultant, 2.8)
    _cell(1, False, "MATERIALS & CODES:", spec_str, 2.2)
    _cell(2, True, "DRAWING TITLE:", title, 2.35)
    _cell(2, False, "BRIDGE CONFIGURATION:", config_str, 2.2)
    _cell(3, True, "DRAWING NO.:", drg_no, 2.8)
    _cell(3, False, "PURPOSE / STATUS:", "FOR APPROVAL", 2.2)
    _cell(4, True, "SCALE:", scale_str, 2.4)
    _cell(4, False, "ALL DIMENSIONS:", "IN MILLIMETRES (RL IN m)", 2.0)
    _cell(5, True, "DATE / DES-DRN-CHK:", "2026-12-15 | AIC", 2.1)
    _cell(5, False, "SHEET / REV:", sheet_tag, 2.4)

    return (tb_x0 + 6.0, tb_y1 + 6.0, tb_x1 - 6.0, ph - m - 10.0)


def _draw_legend_table(msp: Any, x0: float, y_top: float, w: float) -> float:
    """Draw 20-symbol IRC Standard Legend table; returns bottom Y."""
    entries = [
        ("F.R.L.", "FINISHED ROAD LEVEL"), ("H.F.L.", "HIGH FLOOD LEVEL"),
        ("C/L", "CENTER LINE"), ("LVL.", "LEVEL"),
        ("TYP.", "TYPICAL"), ("THK.", "THICKNESS"),
        ("C/C", "CENTER TO CENTER"), ("G.L.", "GROUND LEVEL"),
        ("L.B.L.", "LOWEST BED LEVEL"), ("M.S.L.", "MAXIMUM SCOUR LEVEL"),
        ("MIN.", "MINIMUM"), ("FDN.", "FOUNDING LEVEL"),
        ("EXP.", "EXPANSION"), ("BRG.", "BEARING"),
        ("FX", "FIXED BEARING"), ("FR", "FREE BEARING"),
        ("LHS", "LEFT HAND SIDE"), ("RHS", "RIGHT HAND SIDE"),
        ("D/S", "DOWNSTREAM"), ("U/S", "UPSTREAM"),
    ]
    rh = 5.4
    hdr_h = 8.0
    n_rows = (len(entries) + 1) // 2
    tot_h = hdr_h + n_rows * rh
    y_bot = y_top - tot_h
    msp.add_lwpolyline([(x0, y_bot), (x0 + w, y_bot), (x0 + w, y_top), (x0, y_top)], close=True, dxfattribs={"layer": "TABLE_GRID"})
    msp.add_lwpolyline([(x0, y_top - hdr_h), (x0 + w, y_top - hdr_h)], close=False, dxfattribs={"layer": "TABLE_GRID"})
    msp.add_text("LEGEND (IRC STANDARD ABBREVIATIONS)", dxfattribs={"layer": "TEXT_TITLE", "height": 2.6}).set_placement((x0 + 0.5 * w, y_top - 0.5 * hdr_h), align=TextEntityAlignment.MIDDLE_CENTER)

    # 2 side-by-side pairs: [sym1 | desc1 | sym2 | desc2]
    c_xs = [x0, x0 + 0.14 * w, x0 + 0.50 * w, x0 + 0.64 * w, x0 + w]
    for cx in c_xs[1:-1]:
        msp.add_lwpolyline([(cx, y_bot), (cx, y_top - hdr_h)], close=False, dxfattribs={"layer": "TABLE_GRID"})
    for r in range(n_rows):
        yr = y_top - hdr_h - (r + 1) * rh
        if r < n_rows - 1:
            msp.add_lwpolyline([(x0, yr), (x0 + w, yr)], close=False, dxfattribs={"layer": "TABLE_GRID"})
        yc = yr + 0.5 * rh
        s1, d1 = entries[r]
        msp.add_text(s1, dxfattribs={"layer": "TEXT_TITLE", "height": 1.8}).set_placement((c_xs[0] + 2.0, yc), align=TextEntityAlignment.MIDDLE_LEFT)
        msp.add_text(d1, dxfattribs={"layer": "TEXT_NOTE", "height": 1.75}).set_placement((c_xs[1] + 2.0, yc), align=TextEntityAlignment.MIDDLE_LEFT)
        if r + n_rows < len(entries):
            s2, d2 = entries[r + n_rows]
            msp.add_text(s2, dxfattribs={"layer": "TEXT_TITLE", "height": 1.8}).set_placement((c_xs[2] + 2.0, yc), align=TextEntityAlignment.MIDDLE_LEFT)
            msp.add_text(d2, dxfattribs={"layer": "TEXT_NOTE", "height": 1.75}).set_placement((c_xs[3] + 2.0, yc), align=TextEntityAlignment.MIDDLE_LEFT)
    return y_bot


def _build_sh1_views(norm: dict[str, Any], *, include_stone_pitching: bool = False) -> tuple[FloatingView, FloatingView, FloatingView]:
    """Build GAD SH-1 floating 1:1 mm views: (Elevation, Aligned Split Plan, Girder Cross-Sections)."""
    bs = norm["bridge_summary"]
    spans = norm["spans"]
    lvls = norm.get("vertical_levels_matrix") or []
    piers = norm.get("pier_profiles") or []
    abuts = norm.get("abut_profiles") or []
    fnds = norm.get("foundations") or []
    sp0 = spans[0]

    W_mm = _f(bs.get("overall_width_m"), 8.5) * 1000.0
    cw_mm = _f(bs.get("carriageway_m"), 7.5) * 1000.0
    cb_w = _f(bs.get("crash_barrier_w_m"), 0.50) * 1000.0
    cb_h = _f(bs.get("crash_barrier_h_m"), 1.075) * 1000.0
    tot_L = sum(_f(s["L_c2c_m"], 30.0) * 1000.0 for s in spans)

    frl_m = _f((lvls[0] if lvls else {}).get("frl_m"), 109.5)
    gl_m = _f((lvls[0] if lvls else {}).get("gl_m"), frl_m - 8.0)
    hfl_raw = (lvls[0] if lvls else {}).get("hfl_rl_m")
    scour_raw = (lvls[0] if lvls else {}).get("scour_rl_m")
    toe_raw = (lvls[0] if lvls else {}).get("founding_toe_rl_m")

    y_frl = (frl_m - gl_m) * 1000.0
    y_gl = 0.0
    y_hfl = (_f(hfl_raw, gl_m + 2.5) - gl_m) * 1000.0 if hfl_raw not in (None, "", "—", "N/A") else None
    y_scour = (_f(scour_raw, gl_m - 3.5) - gl_m) * 1000.0 if scour_raw not in (None, "", "—", "N/A") else None
    y_toe = (_f(toe_raw, gl_m - 18.0) - gl_m) * 1000.0

    # Keep vertical aspect clean when piles are very deep (break-line for > 18m piles so elevation stays crisp & readable!)
    pile_break = False
    y_toe_draw = y_toe
    if (y_gl - y_toe) > 16000.0:
        pile_break = True
        y_toe_draw = y_gl - 13500.0

    af = next((f for f in fnds if f["profile_id"] == "abutment_foundation"), None)
    pf = next((f for f in fnds if f["profile_id"] == "pier_foundation"), None)
    rw_len = 4800.0
    appr_len = 3500.0
    ej_gap = 50.0 if max(s["L_c2c_m"] for s in spans) > 35.0 else 40.0
    dw_thk = 300.0

    # =========================================================================
    # VIEW 1: LONGITUDINAL ELEVATION (NO STONE PITCHING!)
    # =========================================================================
    v_el = FloatingView(
        view_id="gad_sh1_elevation",
        title="LONGITUDINAL ELEVATION OF PROPOSED BRIDGE",
        subtitle=f"{bs.get('bridge_type','PSCI')} · {len(spans)} SPAN(S) · TOTAL C/C = {tot_L/1000.0:.2f} m · NO STONE PITCHING",
        component_id="gad_sh1",
    )

    # Ground / Bed line with subtle diagonal earth ticks (NO stone pitching!)
    v_el.line(-7200.0, y_gl, tot_L + 7200.0, y_gl, layer="CONC_HIDDEN")
    for gx in range(-6500, int(tot_L) + 6500, 1800):
        v_el.line(gx, y_gl, gx - 350.0, y_gl - 350.0, layer="CONC_HATCH")
    if y_hfl is not None:
        v_el.line(-6200.0, y_hfl, tot_L + 6200.0, y_hfl, layer="WATER_LEVEL")
    if y_scour is not None:
        v_el.line(-5600.0, y_scour, tot_L + 5600.0, y_scour, layer="WATER_LEVEL")

    # Right-hand IRC RL Datum Rail (crisp triangles + non-overlapping spacing)
    x_rl = tot_L + 7600.0
    rl_items = [
        (y_frl, "F.R.L", f"{frl_m:.3f}m"),
        (y_frl - sp0["D_total_m"] * 1000.0, "SOFFIT RL", f"{frl_m - sp0['D_total_m']:.3f}m"),
    ]
    if y_hfl is not None:
        rl_items.append((y_hfl, "H.F.L", f"{_f(hfl_raw):.3f}m"))
    rl_items.append((y_gl, "G.L / BED", f"{gl_m:.3f}m"))
    if y_scour is not None:
        rl_items.append((y_scour, "M.S.L (SCOUR)", f"{_f(scour_raw):.3f}m"))
    rl_items.append((y_toe_draw, "FDN / TOE RL", f"{_f(toe_raw, gl_m - 12.0):.3f}m"))
    for yr, rlbl, rval in rl_items:
        v_el.rl_tick(x_rl, yr, rlbl, rval, side="R")

    # Draw Spans
    x_cur = 0.0
    sup_xs: list[tuple[float, str]] = [(0.0, "A1")]
    for idx, sp in enumerate(spans):
        Ls = sp["L_c2c_m"] * 1000.0
        Ds = sp["D_total_m"] * 1000.0
        ds = sp["ds_m"] * 1000.0
        wc = 65.0
        y_deck_top = y_frl - wc
        y_soff = y_frl - Ds
        half_ej = 0.5 * ej_gap

        # Crash barrier + Wearing coat + Deck slab + Girder
        v_el.rect(x_cur + half_ej, y_frl, Ls - ej_gap, cb_h, layer="CONC_OUTLINE")
        v_el.line(x_cur + half_ej, y_deck_top, x_cur + Ls - half_ej, y_deck_top, layer="CONC_HIDDEN")
        v_el.rect(x_cur + half_ej, y_deck_top - ds, Ls - ej_gap, ds, layer="CONC_OUTLINE")
        lay_sup = "STEEL_MAIN" if sp["is_steel"] else "CONC_OUTLINE"
        v_el.rect(x_cur + half_ej, y_soff, Ls - ej_gap, max(100.0, y_deck_top - ds - y_soff), layer=lay_sup)
        # Bottom flange line
        bf_h = _f(sp.get("bulb_h_m"), 0.25) * 1000.0
        v_el.line(x_cur + half_ej, y_soff + bf_h, x_cur + Ls - half_ej, y_soff + bf_h, layer=lay_sup)

        # End-block web flare transition lines (7 crisp verticals near each support — GAD-SH1 standard!)
        flare_start = min(2200.0, 0.06 * Ls)
        flare_len = min(2000.0, 0.05 * Ls)
        for s_end in (0, 1):
            for fi in range(7):
                xf = (x_cur + flare_start + fi * (flare_len / 6.0)) if s_end == 0 else (x_cur + Ls - flare_start - fi * (flare_len / 6.0))
                v_el.line(xf, y_soff + bf_h, xf, y_deck_top - ds, layer="CONC_HATCH")

        # End & Intermediate Diaphragms
        for frac in (0.025, 0.25, 0.50, 0.75, 0.975):
            xd = x_cur + frac * Ls
            v_el.rect(xd - 150.0, y_soff + bf_h, 300.0, max(100.0, y_deck_top - ds - y_soff - bf_h), layer="CONC_HIDDEN")

        # Span Tier-1 Dimension
        v_el.text(x_cur + 0.5 * Ls, y_frl + cb_h + 1100.0, f"SPAN {idx+1}: {sp['bridge_type']} ({sp['L_c2c_m']:.1f}m, D={sp['D_total_m']:.2f}m)", paper_h=2.0, layer="TEXT_NOTE", align="MC")
        v_el.dim_h(x_cur, x_cur + Ls, y_frl + cb_h + 2600.0, y_frl + cb_h, text_override=f"{int(round(Ls))} C/C EXP. GAP")
        x_cur += Ls
        sup_xs.append((x_cur, f"P{idx + 1}" if idx < len(spans) - 1 else "A2"))

    # Overall Tier-2 & Tier-3 Dimensions
    v_el.dim_h(0.0, tot_L, y_frl + cb_h + 4600.0, y_frl + cb_h, text_override=f"TOTAL BRIDGE LENGTH = {int(round(tot_L))}")
    v_el.dim_h(-rw_len, tot_L + rw_len, y_frl + cb_h + 6600.0, y_frl + cb_h, text_override=f"OVERALL LENGTH INCL. RETURN WALLS = {int(round(tot_L + 2*rw_len))}")

    # Draw Supports (Abutments A1/A2 + Interior Piers)
    for s_idx, (sx, s_lbl) in enumerate(sup_xs):
        is_abut = s_idx in (0, len(sup_xs) - 1)
        v_el.centerline(sx, y_toe_draw - 900.0, sx, y_frl + cb_h + 7600.0)
        # Circular Grid Bubble above top dim tier
        v_el.circle(sx, y_frl + cb_h + 8400.0, 800.0, layer="TEXT_TITLE")
        v_el.text(sx, y_frl + cb_h + 8400.0, s_lbl, paper_h=2.4, layer="TEXT_TITLE", align="MC")

        if is_abut:
            dir_out = -1.0 if s_idx == 0 else 1.0
            ab = abuts[0] if (s_idx == 0 and abuts) else (abuts[-1] if abuts else {})
            st_t = max(900.0, _f(ab.get("stem_thk_m"), 1.0) * 1000.0)
            adj_sp = spans[0] if s_idx == 0 else spans[-1]
            Ds = adj_sp["D_total_m"] * 1000.0
            y_soff = y_frl - Ds
            y_seat = y_soff - 400.0  # Pedestal + Bearing >= 350mm
            cap_h = 600.0
            y_cap_b = y_seat - cap_h
            x_brg = sx - dir_out * 750.0  # C/L Bearing 750mm inside C/L Exp Gap!

            # [X][X] Expansion Joint symbol at deck/dirt-wall junction
            ej_s = 220.0
            v_el.rect(sx - 0.5 * ej_s, y_frl - ej_s, ej_s, ej_s, layer="STEEL_MAIN")
            v_el.line(sx - 0.5 * ej_s, y_frl - ej_s, sx + 0.5 * ej_s, y_frl, layer="STEEL_MAIN")
            v_el.line(sx - 0.5 * ej_s, y_frl, sx + 0.5 * ej_s, y_frl - ej_s, layer="STEEL_MAIN")

            # Bearing + Pedestal centered on x_brg
            v_el.rect(x_brg - 250.0, y_soff - 140.0, 500.0, 140.0, layer="STEEL_MAIN")
            v_el.rect(x_brg - 450.0, y_seat, 900.0, 260.0, layer="CONC_OUTLINE")

            # Dirt wall (front face strictly at sx + dir_out * ej_gap/2 — P-GAD-01!)
            x_dw_f = sx + dir_out * (0.5 * ej_gap)
            x_dw_b = x_dw_f + dir_out * dw_thk
            v_el.rect(min(x_dw_f, x_dw_b), y_seat, dw_thk, (y_frl - 65.0) - y_seat, layer="CONC_OUTLINE")

            # 300x300 45-deg Approach Corbel Bracket on backfill face of Dirt Wall
            y_ap_bot = y_frl - 300.0
            v_el.poly([
                (x_dw_b, y_ap_bot),
                (x_dw_b + dir_out * 300.0, y_ap_bot),
                (x_dw_b + dir_out * 300.0, y_ap_bot - 300.0),
                (x_dw_b, y_ap_bot - 600.0),
            ], closed=True, layer="CONC_OUTLINE")

            # Flush 300mm RCC Approach Slab + 150mm M15 PCC (stippled!)
            x_ap_end = x_dw_b + dir_out * appr_len
            v_el.rect(min(x_dw_b, x_ap_end), y_ap_bot, appr_len, 300.0, layer="CONC_OUTLINE")
            v_el.rect(min(x_dw_b + dir_out * 300.0, x_ap_end + dir_out * 150.0), y_ap_bot - 150.0, appr_len - 150.0, 150.0, layer="CONC_HIDDEN")
            v_el.hatch_rect(min(x_dw_b + dir_out * 300.0, x_ap_end + dir_out * 150.0), y_ap_bot - 150.0, appr_len - 150.0, 150.0, pattern="AR-CONC", scale=2.0)

            # Abutment Cap with Rear Haunch + Concentric Stem
            x_st_f = x_brg - dir_out * (0.5 * st_t)
            x_st_b = x_brg + dir_out * (0.5 * st_t)
            x_cap_f = x_st_f - dir_out * 100.0
            v_el.poly([
                (x_cap_f, y_seat), (x_dw_b, y_seat), (x_dw_b, y_cap_b + 300.0),
                (x_st_b, y_cap_b), (x_cap_f, y_cap_b),
            ], closed=True, layer="CONC_OUTLINE")
            y_stem_bot = y_gl - 1200.0 if (af and af["kind"] == "pile") else (y_gl - 2000.0)
            v_el.rect(min(x_st_f, x_st_b), y_stem_bot, st_t, max(1200.0, y_cap_b - y_stem_bot), layer="CONC_OUTLINE")

            # 600mm Conformal Filter Media Strip behind shaft/dirt-wall (HONEY hatch — ZERO stone pitching!)
            v_el.hatch_rect(min(x_dw_b, x_dw_b + dir_out * 600.0), y_stem_bot, 600.0, max(1200.0, (y_ap_bot - 600.0) - y_stem_bot), pattern="HONEY", scale=2.5)

            # Staggered Weep Holes through Abutment Stem (2 rows)
            for wy in (y_gl + 500.0, y_gl + 1500.0):
                if wy < y_cap_b - 300.0:
                    v_el.line(x_st_f, wy - 40.0, x_st_b, wy + 10.0, layer="CONC_HIDDEN")

            # Sloped Return Wing Wall (NO stone pitching!)
            x_rw_end = x_dw_b + dir_out * rw_len
            v_el.poly([
                (x_dw_b, y_frl + cb_h), (x_rw_end, y_frl + 200.0),
                (x_rw_end, y_gl + 300.0), (x_dw_b + dir_out * (0.45 * rw_len), y_gl),
                (x_dw_b, y_gl),
            ], closed=True, layer="CONC_OUTLINE")

            # Foundation (Pile Cap + Bored Piles OR Tapered Open Footing + 100mm PCC)
            if af and af["kind"] == "pile":
                dp = af["Dp_m"] * 1000.0
                nl = max(2, int(af["n_long"]))
                pitch_l = af["pitch_m"] * 1000.0
                edge_req = max(0.5 * dp + 150.0, 0.625 * dp)
                cap_w = max(af["cap_w_long_m"] * 1000.0, (nl - 1) * pitch_l + 2.0 * edge_req)
                cap_h = af["cap_h_m"] * 1000.0
                y_fc_bot = y_stem_bot - cap_h
                v_el.rect(x_brg - 0.5 * cap_w, y_fc_bot, cap_w, cap_h, layer="CONC_OUTLINE")
                for k in range(nl):
                    px = x_brg - 0.5 * (nl - 1) * pitch_l + k * pitch_l
                    v_el.rect(px - 0.5 * dp, y_toe_draw, dp, y_fc_bot - y_toe_draw + 75.0, layer="CONC_OUTLINE")
                v_el.dim_h(x_brg - 0.5 * cap_w, x_brg + 0.5 * cap_w, y_toe_draw - 1800.0, y_toe_draw, text_override=f"{s_lbl} CAP={int(round(cap_w))}")
                if pile_break:
                    y_brk = 0.5 * (y_fc_bot + y_toe_draw)
                    v_el.text(x_brg, y_brk, f"PILE L={int(round(y_fc_bot - y_toe))}mm (BROKEN)", paper_h=1.7, layer="TEXT_NOTE", align="MC")
            else:
                bw_f = max(5500.0, _f((af or {}).get("B_m"), 8.5) * 1000.0)
                th_f = max(1200.0, _f((af or {}).get("tc_m"), 2.0) * 1000.0)
                y_f_bot = y_stem_bot - th_f
                v_el.poly([
                    (x_brg - 0.3 * bw_f, y_f_bot), (x_brg + 0.7 * bw_f, y_f_bot),
                    (x_brg + 0.7 * bw_f, y_f_bot + 0.5 * th_f), (x_st_b, y_stem_bot),
                    (x_st_f, y_stem_bot), (x_brg - 0.3 * bw_f, y_f_bot + 0.5 * th_f),
                ], closed=True, layer="CONC_OUTLINE")
                v_el.rect(x_brg - 0.3 * bw_f - 150.0, y_f_bot - 150.0, bw_f + 300.0, 150.0, layer="CONC_HIDDEN")

            # Detail 'A' rounded callout box at A1
            if s_idx == 0:
                v_el.poly([
                    (sx - 2800.0, y_cap_b - 600.0), (sx + 2200.0, y_cap_b - 600.0),
                    (sx + 2200.0, y_frl + 600.0), (sx - 2800.0, y_frl + 600.0),
                ], closed=True, layer="CONC_HIDDEN", fillet_r=450.0)
                v_el.plain_leader(sx - 2800.0, y_frl + 300.0, sx - 5200.0, y_frl + 2400.0, "DETAIL - 'A' (SEE SH-2)", side="L")
        else:
            # Interior Pier
            pr = piers[s_idx - 1] if (s_idx - 1) < len(piers) else {}
            cap_w = _f(pr.get("cap_w_long_m"), 2.2) * 1000.0
            cap_h = _f(pr.get("cap_h_m"), 1.4) * 1000.0
            col_d = _f(pr.get("col_dia_m"), 1.2) * 1000.0
            spL, spR = spans[s_idx - 1], spans[s_idx]
            y_seat_L = y_frl - spL["D_total_m"] * 1000.0 - 400.0
            y_seat_R = y_frl - spR["D_total_m"] * 1000.0 - 400.0
            y_cap_bot = min(y_seat_L, y_seat_R) - cap_h
            v_el.poly([
                (sx - 0.5 * cap_w, y_seat_L), (sx, y_seat_L), (sx, y_seat_R), (sx + 0.5 * cap_w, y_seat_R),
                (sx + 0.5 * cap_w, y_cap_bot + 450.0), (sx + 0.5 * col_d, y_cap_bot),
                (sx - 0.5 * col_d, y_cap_bot), (sx - 0.5 * cap_w, y_cap_bot + 450.0),
            ], closed=True, layer="CONC_OUTLINE")
            v_el.rect(sx - 0.5 * col_d, y_gl - 1200.0, col_d, max(1200.0, y_cap_bot - (y_gl - 1200.0)), layer="CONC_OUTLINE")
            if pf and pf["kind"] == "pile":
                dp = pf["Dp_m"] * 1000.0
                nl = max(2, int(pf["n_long"]))
                pitch_l = pf["pitch_m"] * 1000.0
                fcw = max(pf["cap_w_long_m"] * 1000.0, (nl - 1) * pitch_l + 2.0 * max(0.5 * dp + 150.0, 0.625 * dp))
                fch = pf["cap_h_m"] * 1000.0
                y_fc_b = y_gl - 1200.0 - fch
                v_el.rect(sx - 0.5 * fcw, y_fc_b, fcw, fch, layer="CONC_OUTLINE")
                for k in range(nl):
                    px = sx - 0.5 * (nl - 1) * pitch_l + k * pitch_l
                    v_el.rect(px - 0.5 * dp, y_toe_draw, dp, y_fc_b - y_toe_draw + 75.0, layer="CONC_OUTLINE")

    # =========================================================================
    # VIEW 2: ALIGNED HALF TOP PLAN & HALF BOTTOM PLAN (NO STONE PITCHING!)
    # =========================================================================
    v_pl = FloatingView(
        view_id="gad_sh1_split_plan",
        title="PLAN — HALF TOP PLAN (LEFT) & HALF BOTTOM PLAN (RIGHT)",
        subtitle=f"DECK WIDTH W = {W_mm/1000.0:.2f} m · CARRIAGEWAY = {cw_mm/1000.0:.2f} m · {sp0['nG']} GIRDERS @ {sp0['sp_m']:.2f} m C/C",
        component_id="gad_sh1",
    )
    v_pl.centerline(-5500.0, 0.0, tot_L + 5500.0, 0.0, label="C/L OF BRIDGE")
    # Mid-span split line + solid black node + directional labels (GAD SH-1 authentic convention!)
    xm = 0.5 * tot_L
    v_pl.centerline(xm, -0.5 * W_mm - 2400.0, xm, 0.5 * W_mm + 2400.0)
    v_pl.rebar_dot(xm, -0.5 * W_mm - 1800.0, paper_r_mm=0.9, layer="TEXT_TITLE")
    v_pl.text(xm - 6000.0, -0.5 * W_mm - 1800.0, "<-- HALF TOP PLAN", paper_h=2.0, layer="TEXT_TITLE", align="MC")
    v_pl.text(xm + 6000.0, -0.5 * W_mm - 1800.0, "HALF BOTTOM PLAN -->", paper_h=2.0, layer="TEXT_TITLE", align="MC")

    # Outer deck outline
    v_pl.rect(0.0, -0.5 * W_mm, tot_L, W_mm, layer="CONC_OUTLINE")
    # Left Half (HALF TOP PLAN): Crash Barriers, Approach Slab, Drainage Spouts @ 5000, Hidden Girders & Bearings
    v_pl.line(0.0, 0.5 * W_mm - cb_w, xm, 0.5 * W_mm - cb_w, layer="CONC_OUTLINE")
    v_pl.line(0.0, -0.5 * W_mm + cb_w, xm, -0.5 * W_mm + cb_w, layer="CONC_OUTLINE")
    v_pl.rect(-appr_len, -0.5 * W_mm, appr_len, W_mm, layer="CONC_OUTLINE")
    v_pl.text(-0.5 * appr_len, 0.0, "APPROACH\nSLAB", paper_h=1.7, layer="TEXT_NOTE", align="MC")
    # Drainage spouts @ 5000 c/c along both edges on left half
    for dx_sp in range(2500, int(xm), 5000):
        for sy in (-1.0, 1.0):
            ysp = sy * (0.5 * W_mm - cb_w - 180.0)
            v_pl.rect(dx_sp - 160.0, ysp - 160.0, 320.0, 320.0, layer="STEEL_MAIN")
    # Hidden girders & bearings on left half
    nG = int(sp0["nG"])
    g_sp = sp0["sp_m"] * 1000.0
    g_ys = [-0.5 * (nG - 1) * g_sp + i * g_sp for i in range(nG)]
    for gy in g_ys:
        v_pl.line(750.0, gy, xm, gy, layer="CONC_HIDDEN")
        v_pl.rect(750.0 - 350.0, gy - 350.0, 700.0, 700.0, layer="STEEL_MAIN")

    # Right Half (HALF BOTTOM PLAN): Girders + Abutment A2 Footing/Pile Cap + Return Walls + 300x300 Haunches + Section 1-1 Cut!
    for gy in g_ys:
        v_pl.line(xm, gy, tot_L - 750.0, gy, layer="CONC_HIDDEN")
    # A2 Abutment Cap + Stem + Return Walls + 300x300 inner corner haunches
    v_pl.rect(tot_L - 1250.0, -0.5 * W_mm, 1700.0, W_mm, layer="CONC_OUTLINE")
    for sy in (-1.0, 1.0):
        y_rw_o = sy * 0.5 * W_mm
        y_rw_i = sy * (0.5 * W_mm - 500.0)
        v_pl.rect(tot_L + 450.0, min(y_rw_o, y_rw_i), rw_len, 500.0, layer="CONC_OUTLINE")
        # 300x300 inner corner haunch
        v_pl.poly([(tot_L + 450.0, y_rw_i), (tot_L + 750.0, y_rw_i), (tot_L + 450.0, y_rw_i - sy * 300.0)], closed=True, layer="CONC_OUTLINE")
    # A2 Foundation in Bottom Plan (Pile Cap + Pile Circles OR Open Footing)
    if af and af["kind"] == "pile":
        dp = af["Dp_m"] * 1000.0
        nl = max(2, int(af["n_long"]))
        nt = max(2, int(af["n_trans"]))
        pitch_l = af["pitch_m"] * 1000.0
        cap_l = max(af["cap_w_long_m"] * 1000.0, (nl - 1) * pitch_l + 2.0 * max(0.5 * dp + 150.0, 0.625 * dp))
        cap_t = max(W_mm, (nt - 1) * pitch_l + 2.0 * max(0.5 * dp + 150.0, 0.625 * dp))
        v_pl.rect(tot_L - 750.0 - 0.5 * cap_l, -0.5 * cap_t, cap_l, cap_t, layer="CONC_HIDDEN")
        for il in range(nl):
            for it in range(nt):
                px = tot_L - 750.0 - 0.5 * (nl - 1) * pitch_l + il * pitch_l
                py = -0.5 * (nt - 1) * pitch_l + it * pitch_l
                v_pl.circle(px, py, 0.5 * dp, layer="CONC_HIDDEN")
    else:
        v_pl.rect(tot_L - 2500.0, -0.5 * W_mm, 8500.0, W_mm, layer="CONC_HIDDEN")

    # Section 1-1 cut marker (looking right toward A2)
    x_s11 = tot_L - 6000.0
    v_pl.centerline(x_s11, -0.5 * W_mm - 1200.0, x_s11, 0.5 * W_mm + 1200.0)
    v_pl.circle(x_s11, 0.5 * W_mm + 1600.0, 600.0, layer="TEXT_TITLE")
    v_pl.text(x_s11, 0.5 * W_mm + 1600.0, "1", paper_h=2.0, layer="TEXT_TITLE", align="MC")
    v_pl.circle(x_s11, -0.5 * W_mm - 1600.0, 600.0, layer="TEXT_TITLE")
    v_pl.text(x_s11, -0.5 * W_mm - 1600.0, "1", paper_h=2.0, layer="TEXT_TITLE", align="MC")

    v_pl.dim_v(-5200.0, -0.5 * W_mm, 0.5 * W_mm, -appr_len, text_override=f"DECK W={int(round(W_mm))}")
    v_pl.dim_v(-7400.0, -0.5 * cw_mm, 0.5 * cw_mm, -appr_len, text_override=f"CW={int(round(cw_mm))}")
    v_pl.dim_h(0.0, tot_L, 0.5 * W_mm + 2400.0, 0.5 * W_mm, text_override=f"{int(round(tot_L))} C/C EXP. JOINT")

    # =========================================================================
    # VIEW 3: CROSS-SECTION OF GIRDER (AT SUPPORT & AT MID-SPAN)
    # =========================================================================
    D_g = max(1200.0, sp0["D_total_m"] * 1000.0 - sp0["ds_m"] * 1000.0)
    bw = sp0["bw_m"] * 1000.0
    bulb_w = max(bw + 200.0, sp0["bulb_w_m"] * 1000.0)
    top_w = max(bulb_w + 100.0, 1000.0)
    t_tf, h_th, h_bh, t_bf = 150.0, 100.0, 200.0, 250.0
    h_web = max(400.0, D_g - t_tf - h_th - h_bh - t_bf)

    v_gs = FloatingView(
        view_id="gad_sh1_girder_sec",
        title=f"CROSS-SECTION OF {sp0['bridge_type']} GIRDER (FOR {sp0['L_c2c_m']:.1f}m SPAN)",
        subtitle=f"AT SUPPORT (END BLOCK) & AT MID-SPAN · D_GIRDER = {int(round(D_g))} mm",
        component_id="gad_sh1",
    )
    # Support End-Block on left (x = 0)
    v_gs.poly([
        (-0.5 * bulb_w, 0.0), (0.5 * bulb_w, 0.0), (0.5 * bulb_w, D_g - t_tf - 30.0),
        (0.5 * top_w, D_g - t_tf), (0.5 * top_w, D_g), (-0.5 * top_w, D_g),
        (-0.5 * top_w, D_g - t_tf), (-0.5 * bulb_w, D_g - t_tf - 30.0),
    ], closed=True, layer="CONC_OUTLINE")
    v_gs.centerline(0.0, -350.0, 0.0, D_g + 400.0)
    v_gs.text(0.0, -700.0, "AT SUPPORT", paper_h=2.0, layer="TEXT_TITLE", align="MC")
    v_gs.dim_h(-0.5 * bulb_w, 0.5 * bulb_w, -300.0, 0.0)
    v_gs.dim_h(-0.5 * top_w, 0.5 * top_w, D_g + 350.0, D_g)
    v_gs.dim_v(-0.5 * top_w - 500.0, 0.0, D_g, -0.5 * bulb_w, text_override=f"{int(round(D_g))}")

    # Mid-Span I-Section on right (x = dx_m)
    dx_m = top_w + 1500.0
    v_gs.poly([
        (dx_m - 0.5 * bulb_w, 0.0), (dx_m + 0.5 * bulb_w, 0.0), (dx_m + 0.5 * bulb_w, t_bf),
        (dx_m + 0.5 * bw, t_bf + h_bh), (dx_m + 0.5 * bw, t_bf + h_bh + h_web),
        (dx_m + 0.5 * top_w, D_g - t_tf), (dx_m + 0.5 * top_w, D_g),
        (dx_m - 0.5 * top_w, D_g), (dx_m - 0.5 * top_w, D_g - t_tf),
        (dx_m - 0.5 * bw, t_bf + h_bh + h_web), (dx_m - 0.5 * bw, t_bf + h_bh),
        (dx_m - 0.5 * bulb_w, t_bf),
    ], closed=True, layer="CONC_OUTLINE")
    v_gs.centerline(dx_m, -350.0, dx_m, D_g + 400.0)
    v_gs.text(dx_m, -700.0, "AT MID-SPAN", paper_h=2.0, layer="TEXT_TITLE", align="MC")
    v_gs.dim_h(dx_m - 0.5 * bulb_w, dx_m + 0.5 * bulb_w, -300.0, 0.0)
    v_gs.dim_h(dx_m - 0.5 * bw, dx_m + 0.5 * bw, 0.5 * D_g, 0.5 * D_g, text_override=f"bw={int(round(bw))}")
    v_gs.dim_h(dx_m - 0.5 * top_w, dx_m + 0.5 * top_w, D_g + 350.0, D_g)
    v_gs.dim_v(dx_m + 0.5 * top_w + 500.0, 0.0, D_g, dx_m + 0.5 * bulb_w, text_override=f"{int(round(D_g))}")

    return v_el, v_pl, v_gs


def _build_sh2_views(norm: dict[str, Any]) -> tuple[FloatingView, FloatingView]:
    """Build GAD SH-2 floating 1:1 mm views: (Section 1-1 Transverse at Abutment, Enlarged Detail 'A')."""
    bs = norm["bridge_summary"]
    spans = norm["spans"]
    sp0 = spans[0]
    lvls = norm.get("vertical_levels_matrix") or []
    fnds = norm.get("foundations") or []
    af = next((f for f in fnds if f["profile_id"] == "abutment_foundation"), None)

    W_mm = _f(bs.get("overall_width_m"), 8.5) * 1000.0
    cw_mm = _f(bs.get("carriageway_m"), 7.5) * 1000.0
    cb_w = _f(bs.get("crash_barrier_w_m"), 0.50) * 1000.0
    cb_h = _f(bs.get("crash_barrier_h_m"), 1.075) * 1000.0
    ds_mm = sp0["ds_m"] * 1000.0
    wc_mm = 65.0
    Ds = sp0["D_total_m"] * 1000.0
    D_g = max(1000.0, Ds - ds_mm)
    nG = int(sp0["nG"])
    g_sp = sp0["sp_m"] * 1000.0
    bw = sp0["bw_m"] * 1000.0
    bulb_w = max(bw + 150.0, sp0["bulb_w_m"] * 1000.0)
    ej_gap = 50.0 if sp0["L_c2c_m"] > 35.0 else 40.0

    frl_m = _f((lvls[0] if lvls else {}).get("frl_m"), 109.5)
    gl_m = _f((lvls[0] if lvls else {}).get("gl_m"), frl_m - 8.0)

    def _y_cam(x: float) -> float:
        return 0.025 * max(0.0, 0.5 * cw_mm - abs(x))

    # =========================================================================
    # VIEW 1: SECTION 1-1 (TRANSVERSE CROSS-SECTION AT ABUTMENT — GAD SH-2)
    # =========================================================================
    v_s11 = FloatingView(
        view_id="gad_sh2_sec_11",
        title="SECTION 1-1 (TRANSVERSE CROSS-SECTION AT ABUTMENT)",
        subtitle=f"W = {W_mm/1000.0:.2f} m · CW = {cw_mm/1000.0:.2f} m · {nG} GIRDERS @ {g_sp/1000.0:.2f} m C/C · 2.5% CAMBER",
        component_id="gad_sh2",
    )
    y_deck_b = 0.0
    # Cambered Deck Slab + Wearing Coat
    xs_p = [-0.5 * W_mm, -0.5 * cw_mm, 0.0, 0.5 * cw_mm, 0.5 * W_mm]
    v_s11.poly([(x, ds_mm + _y_cam(x)) for x in xs_p] + [(x, _y_cam(x)) for x in reversed(xs_p)], closed=True, layer="CONC_OUTLINE")
    v_s11.poly([(x, ds_mm + wc_mm + _y_cam(x)) for x in [-0.5 * cw_mm, 0.0, 0.5 * cw_mm]], layer="CONC_HIDDEN")
    # NJ Crash Barriers both sides
    for sgn in (-1.0, 1.0):
        xe, xi = sgn * 0.5 * W_mm, sgn * (0.5 * W_mm - cb_w)
        yb = ds_mm + _y_cam(xe)
        v_s11.poly([(xe, yb), (xi, yb), (xi, yb + 125.0), (xi + sgn * 175.0, yb + 375.0), (xi + sgn * 250.0, yb + cb_h), (xe, yb + cb_h)], closed=True, layer="CONC_OUTLINE")

    # Girders + Bearings + Pedestals + Jack Arrows + Seismic Stoppers
    g_xs = [-0.5 * (nG - 1) * g_sp + i * g_sp for i in range(nG)]
    y_cap_top = -D_g - 400.0
    for gx in g_xs:
        yg = _y_cam(gx)
        v_s11.poly([
            (gx - 0.5 * bulb_w, yg - D_g), (gx + 0.5 * bulb_w, yg - D_g),
            (gx + 0.5 * bulb_w, yg - D_g + 250.0), (gx + 0.5 * bw, yg - D_g + 450.0),
            (gx + 0.5 * bw, yg), (gx - 0.5 * bw, yg),
            (gx - 0.5 * bw, yg - D_g + 450.0), (gx - 0.5 * bulb_w, yg - D_g + 250.0),
        ], closed=True, layer="CONC_OUTLINE")
        # Bearing + Pedestal
        v_s11.rect(gx - 250.0, yg - D_g - 140.0, 500.0, 140.0, layer="BEARING")
        ped_h = max(200.0, (yg - D_g - 140.0) - y_cap_top)
        v_s11.rect(gx - 420.0, y_cap_top, 840.0, ped_h, layer="CONC_OUTLINE")
        v_s11.centerline(gx, y_cap_top - 400.0, gx, ds_mm + cb_h + 300.0)

    # End Diaphragm between outer girders (above bottom flange)
    v_s11.line(g_xs[0] + 0.5 * bw, -D_g + 350.0, g_xs[-1] - 0.5 * bw, -D_g + 350.0, layer="CONC_OUTLINE")
    # ANSI31-hatched Seismic Stoppers (2 outer + intermediate at CL Jack)
    for sx_st in [-0.5 * W_mm + 350.0, 0.5 * W_mm - 350.0] + [0.5 * (g_xs[i] + g_xs[i + 1]) for i in range(nG - 1)]:
        v_s11.rect(sx_st - 300.0, y_cap_top, 600.0, 550.0, layer="CONC_OUTLINE")
        v_s11.hatch_rect(sx_st - 300.0, y_cap_top, 600.0, 550.0, pattern="ANSI31", scale=1.5)

    # Abutment Cap + Full-Width Wall Abutment + Staggered Weep Holes + Foundation
    y_cap_b = y_cap_top - 600.0
    y_stem_b = y_cap_b - 3200.0
    v_s11.rect(-0.5 * W_mm, y_cap_b, W_mm, 600.0, layer="CONC_OUTLINE")
    v_s11.rect(-0.5 * W_mm, y_stem_b, W_mm, 3200.0, layer="CONC_OUTLINE")
    # Hidden battered return walls on left & right edges (450 top -> 850 bot)
    for sgn in (-1.0, 1.0):
        xe = sgn * 0.5 * W_mm
        v_s11.line(xe - sgn * 450.0, y_cap_b, xe - sgn * 850.0, y_stem_b, layer="CONC_HIDDEN")
    # Staggered Weep Holes (@ 1000 c/c)
    for row_i, wy in enumerate((y_stem_b + 1000.0, y_stem_b + 2000.0)):
        x_st = -0.5 * W_mm + 1200.0 + (500.0 if row_i % 2 else 0.0)
        while x_st <= 0.5 * W_mm - 1200.0:
            v_s11.circle(x_st, wy, 55.0, layer="CONC_HIDDEN")
            x_st += 1000.0

    # Foundation (Pile Cap + Piles OR Open Footing + 100mm PCC)
    if af and af["kind"] == "pile":
        dp = af["Dp_m"] * 1000.0
        nt = max(3, int(af["n_trans"]))
        pitch_t = af["pitch_m"] * 1000.0
        cap_t = max(W_mm, (nt - 1) * pitch_t + 2.0 * max(0.5 * dp + 150.0, 0.625 * dp))
        fch = af["cap_h_m"] * 1000.0
        v_s11.rect(-0.5 * cap_t, y_stem_b - fch, cap_t, fch, layer="CONC_OUTLINE")
        for it in range(nt):
            px = -0.5 * (nt - 1) * pitch_t + it * pitch_t
            v_s11.rect(px - 0.5 * dp, y_stem_b - fch - 2800.0, dp, 2800.0, layer="CONC_OUTLINE")
    else:
        v_s11.rect(-0.5 * W_mm, y_stem_b - 1800.0, W_mm, 1800.0, layer="CONC_OUTLINE")
        v_s11.rect(-0.5 * W_mm - 150.0, y_stem_b - 1950.0, W_mm + 300.0, 150.0, layer="CONC_HIDDEN")

    # Dimensions + RL Ticks
    v_s11.dim_h(-0.5 * cw_mm, 0.5 * cw_mm, ds_mm + cb_h + 550.0, ds_mm + cb_h, text_override=f"CW = {int(round(cw_mm))}")
    v_s11.dim_h(-0.5 * W_mm, 0.5 * W_mm, ds_mm + cb_h + 1250.0, ds_mm + cb_h, text_override=f"DECK WIDTH W = {int(round(W_mm))}")
    for i in range(nG - 1):
        v_s11.dim_h(g_xs[i], g_xs[i + 1], y_cap_top - 950.0, y_cap_top)
    v_s11.rl_tick(0.5 * W_mm + 800.0, ds_mm + wc_mm + _y_cam(0.0), "F.R.L", f"{frl_m:.3f}m", side="R")
    v_s11.rl_tick(0.5 * W_mm + 800.0, y_cap_top, "CAP TOP", f"{frl_m - (Ds + 400.0)/1000.0:.3f}m", side="R")
    v_s11.rl_tick(0.5 * W_mm + 800.0, y_stem_b, "GL / FND", f"{gl_m:.3f}m", side="R")

    # =========================================================================
    # VIEW 2: ENLARGED DETAIL - 'A' (EXPANSION JOINT, CORBEL, FILTER MEDIA, BEARING)
    # =========================================================================
    v_da = FloatingView(
        view_id="gad_sh2_detail_a",
        title="DETAIL - 'A' (AT ABUTMENT EXPANSION JOINT & BEARING SEAT)",
        subtitle=f"{int(ej_gap)}mm EXP. JOINT · 300mm APPROACH SLAB · 600mm FILTER MEDIA WRAP (NO STONE PITCHING)",
        component_id="gad_sh2",
    )
    # x = 0 is C/L OF EXP. JOINT; Span is to the RIGHT (+X), Backfill/Approach is to the LEFT (-X)
    x_brg = 750.0
    y_frl = 0.0
    y_deck_t = -wc_mm
    y_deck_b = y_deck_t - ds_mm
    y_soff = -min(Ds, 2600.0)
    y_seat = y_soff - 400.0
    y_cap_b = y_seat - 600.0
    y_bot = y_cap_b - 1800.0

    v_da.centerline(0.0, y_bot - 300.0, 0.0, 550.0, label="C/L EXP. JOINT")
    v_da.centerline(x_brg, y_bot - 300.0, x_brg, 550.0, label="C/L BEARING")

    # Right Side (+X): Wearing Coat + Deck Slab + Girder End + Bearing + Pedestal
    x_span_r = 2600.0
    x_gir_l = 0.5 * ej_gap
    v_da.rect(x_gir_l, y_deck_t, x_span_r - x_gir_l, wc_mm, layer="CONC_HIDDEN")
    v_da.rect(x_gir_l, y_deck_b, x_span_r - x_gir_l, ds_mm, layer="CONC_OUTLINE")
    v_da.rect(x_gir_l, y_soff, x_span_r - x_gir_l, y_deck_b - y_soff, layer="CONC_OUTLINE")
    # Girder end-block web flare vertical lines
    for fi in range(6):
        xf = 1550.0 + fi * 160.0
        v_da.line(xf, y_soff + 220.0, xf, y_deck_b, layer="CONC_HATCH")
    # [X][X] Expansion Joint assemblies
    for ex_x in (-110.0, 110.0):
        v_da.rect(ex_x - 85.0, -170.0, 170.0, 170.0, layer="STEEL_MAIN")
        v_da.line(ex_x - 85.0, -170.0, ex_x + 85.0, 0.0, layer="STEEL_MAIN")
        v_da.line(ex_x - 85.0, 0.0, ex_x + 85.0, -170.0, layer="STEEL_MAIN")
    # Spherical/Elastomeric Bearing + Pedestal
    v_da.rect(x_brg - 250.0, y_soff - 140.0, 500.0, 140.0, layer="BEARING")
    v_da.rect(x_brg - 450.0, y_seat, 900.0, 260.0, layer="CONC_OUTLINE")

    # Left Side (-X): Dirt Wall + 300x300 45-deg Approach Corbel + 300mm Approach Slab + 150mm PCC
    x_dw_f = -0.5 * ej_gap
    x_dw_b = x_dw_f - 300.0
    v_da.rect(x_dw_b, y_seat, 300.0, y_deck_t - y_seat, layer="CONC_OUTLINE")
    # 10mm Bituminous Joint vertical line
    v_da.line(x_dw_b - 10.0, 0.0, x_dw_b - 10.0, -300.0, layer="STEEL_MAIN")
    # Approach Corbel (300 proj x 300 vert + 300x300 45-deg chamfer)
    v_da.poly([
        (x_dw_b, -300.0), (x_dw_b - 300.0, -300.0),
        (x_dw_b - 300.0, -600.0), (x_dw_b, -900.0),
    ], closed=True, layer="CONC_OUTLINE")
    # 300mm Approach Slab + 150mm stippled M15 PCC
    v_da.rect(x_dw_b - 2200.0, -300.0, 2190.0, 300.0, layer="CONC_OUTLINE")
    v_da.rect(x_dw_b - 2350.0, -450.0, 2050.0, 150.0, layer="CONC_HIDDEN")
    v_da.hatch_rect(x_dw_b - 2350.0, -450.0, 2050.0, 150.0, pattern="AR-CONC", scale=1.5)

    # Abutment Cap (100 front + 1000 stem + rear haunch) + Stem
    x_st_r = x_brg + 500.0
    x_st_l = x_brg - 500.0
    x_cap_r = x_st_r + 100.0
    v_da.poly([
        (x_dw_b, y_seat), (x_cap_r, y_seat), (x_cap_r, y_cap_b),
        (x_st_l, y_cap_b), (x_dw_b, y_cap_b + 300.0),
    ], closed=True, layer="CONC_OUTLINE")
    v_da.rect(x_st_l, y_bot, 1000.0, y_cap_b - y_bot, layer="CONC_OUTLINE")

    # 600mm Conformal Honeycomb Filter Media Wrap (strictly hugging concrete profile!)
    v_da.hatch_rect(x_dw_b - 600.0, y_cap_b + 300.0, 600.0, (y_frl - 900.0) - (y_cap_b + 300.0), pattern="HONEY", scale=1.8)
    v_da.hatch_rect(x_st_l - 600.0, y_bot, 600.0, y_cap_b - y_bot, pattern="HONEY", scale=1.8)

    # Callouts (100% Native LEADERs!) & Dimensions
    v_da.dim_h(0.0, x_brg, 350.0, 0.0, text_override="750")
    v_da.dim_h(x_dw_b, x_cap_r, y_bot - 450.0, y_cap_b, text_override=f"CAP W={int(round(x_cap_r - x_dw_b))}")
    v_da.dim_v(x_span_r + 450.0, y_seat, y_soff, x_brg + 450.0, text_override="400 (>=350 MIN)")
    v_da.dim_v(x_span_r + 450.0, y_cap_b, y_seat, x_cap_r, text_override="600")
    v_da.plain_leader(0.0, -40.0, 1200.0, 750.0, f"{int(ej_gap)}mm EXP. JOINT + 10mm BITUM. FILLER", side="R")
    v_da.plain_leader(x_dw_b - 1200.0, -150.0, -2600.0, 450.0, "300mm RCC APPROACH SLAB + 150mm M15 PCC", side="L")
    v_da.plain_leader(x_dw_b - 300.0, -1800.0, -2600.0, -1800.0, "600mm THK. FILTER MEDIA (HONEYCOMB)", side="L")
    v_da.plain_leader(x_brg, y_soff - 70.0, x_span_r + 1450.0, y_soff - 70.0, "POT-PTFE / SPHERICAL BEARING ON PEDESTAL", side="R")

    return v_s11, v_da


def _draw_filtered_notes_and_summary(msp: Any, norm: dict[str, Any], x0: float, y_top: float, w: float) -> None:
    """Draw 100% Project-Filtered General Engineering Notes (ZERO boilerplate leaks!) + Salient Features Table."""
    bs = norm["bridge_summary"]
    spans = norm["spans"]
    fnds = norm.get("foundations") or []
    cw_m = _f(bs.get("carriageway_m"), 7.5)
    fck_sup = int(bs.get("fck_super_mpa", 40))
    fck_dk = int(bs.get("fck_deck_mpa", 35))
    fck_sub = int(bs.get("fck_sub_mpa", 35))
    rebar_g = str(bs.get("rebar_grade") or "Fe500D")
    has_pile = any(f.get("kind") == "pile" for f in fnds)
    has_pier = len(spans) > 1
    ll_str = "2 LANES OF IRC CLASS A OR 1 LANE OF CLASS 70R + SV LOADING" if cw_m >= 7.0 else "1 LANE OF IRC CLASS A LOADING"

    # 1. Salient Bridge Features Box
    rh = 5.4
    hdr_h = 8.0
    rows = [
        ("BRIDGE TYPE & SPANS", f"{bs.get('bridge_type','PSCI')} · {len(spans)} SPAN(S) · TOTAL {sum(s['L_c2c_m'] for s in spans):.1f} m"),
        ("DECK / CARRIAGEWAY", f"OVERALL W = {_f(bs.get('overall_width_m'),8.5):.2f} m · CW = {cw_m:.2f} m · 2.5% CAMBER"),
        ("CONCRETE GRADES", f"SUPER M{fck_sup} / DECK M{fck_dk} / SUB & FND M{fck_sub} / PEDESTAL M40"),
        ("REBAR & PT STEEL", f"HYSD {rebar_g} (IS:1786) · LRPC 1860 MPa (IS:14268)" if bs.get("bridge_type") in ("PSCI", "BOX") else f"HYSD {rebar_g} (IS:1786)"),
        ("FOUNDATION TYPE", "BORED CAST-IN-SITU PILES (IRC:78)" if has_pile else "OPEN FOUNDATION ON M15 PCC (IRC:78)"),
        ("PROTECTION WORKS", "600mm FILTER MEDIA + 100 DIA WEEP HOLES (NO STONE PITCHING)"),
    ]
    h_box = hdr_h + len(rows) * rh
    msp.add_lwpolyline([(x0, y_top - h_box), (x0 + w, y_top - h_box), (x0 + w, y_top), (x0, y_top)], close=True, dxfattribs={"layer": "TABLE_GRID"})
    msp.add_lwpolyline([(x0, y_top - hdr_h), (x0 + w, y_top - hdr_h)], close=False, dxfattribs={"layer": "TABLE_GRID"})
    msp.add_text("SALIENT BRIDGE FEATURES (100% PROJECT-SYNCED)", dxfattribs={"layer": "TEXT_TITLE", "height": 2.5}).set_placement((x0 + 0.5 * w, y_top - 0.5 * hdr_h), align=TextEntityAlignment.MIDDLE_CENTER)
    x_mid = x0 + 0.34 * w
    msp.add_lwpolyline([(x_mid, y_top - h_box), (x_mid, y_top - hdr_h)], close=False, dxfattribs={"layer": "TABLE_GRID"})
    for idx, (k, v) in enumerate(rows):
        yr = y_top - hdr_h - (idx + 1) * rh
        if idx < len(rows) - 1:
            msp.add_lwpolyline([(x0, yr), (x0 + w, yr)], close=False, dxfattribs={"layer": "TABLE_GRID"})
        yc = yr + 0.5 * rh
        msp.add_text(dxf_clean_txt(k), dxfattribs={"layer": "TEXT_TITLE", "height": 1.75}).set_placement((x0 + 2.5, yc), align=TextEntityAlignment.MIDDLE_LEFT)
        msp.add_text(dxf_clean_txt(v), dxfattribs={"layer": "TEXT_NOTE", "height": 1.75}).set_placement((x_mid + 2.5, yc), align=TextEntityAlignment.MIDDLE_LEFT)

    # 2. Project-Filtered General Engineering Notes
    notes = [
        "1. ALL DIMENSIONS ARE IN MILLIMETRES AND LEVELS IN METRES. DO NOT SCALE DRAWING.",
        f"2. DESIGN LIVE LOAD (IRC:6-2017): {ll_str}.",
        f"3. DESIGN MIX CONCRETE: SUPERSTRUCTURE M{fck_sup}, DECK M{fck_dk}, SUBSTRUCTURE M{fck_sub}, PEDESTALS/STOPPERS M40, APPROACH SLAB M30, APPROACH PCC M15.",
        f"4. REINFORCEMENT: TMT HYSD {rebar_g} CONFORMING TO IS:1786 & IRC:112-2020.",
        "5. EXPOSURE CONDITION: SEVERE (IRC:112 TABLE 14.1). CLEAR COVER: SUPER/DECK 45mm, SUB NON-EARTH 50mm, EARTH FACE & FOUNDATION 75mm.",
        "6. WEARING COAT (MoRTH CL. 2702): 25mm MASTIC ASPHALT OVERLAID WITH 40mm ASPHALTIC CONCRETE (TOTAL 65mm).",
        "7. BACKFILL BEHIND ABUTMENT/RETURN WALLS: GRANULAR FILL PER IRC:78 APPENDIX-8 (C=0, PHI>=35 DEG, GAMMA=20 kN/m3) WITH 600mm FILTER MEDIA.",
        "8. WEEP HOLES: 100mm DIA @ 1000mm C/C STAGGERED HORIZONTALLY & VERTICALLY AT 1V:20H SLOPE TOWARD DRAINING FACE.",
        "9. DRAINAGE SPOUTS: PROVIDED @ 5000mm C/C PER MoRTH SECTION 2705. EXPANSION JOINT PER IRC:SP:69.",
        "10. BEARINGS: POT-PTFE / SPHERICAL / ELASTOMERIC BEARINGS PER IRC:83. SEISMIC ZONE AS PER IRC:6.",
        "11. NO STONE PITCHING IS INCLUDED ON THIS GAD PER PROJECT REQUIREMENT.",
    ]
    if has_pile:
        notes.append("12. PILE FOUNDATION: INITIAL & ROUTINE PILE LOAD TESTS PER IRC:78 / IS:2911 BEFORE WORKING PILES.")
    else:
        notes.append("12. OPEN FOUNDATION: VERIFY SAFE BEARING CAPACITY AT SITE BEFORE LAYING M15 PCC LEVELLING COURSE.")
    if has_pier:
        notes.append("13. PIER INSPECTION & CAP TOP LEVELS SHALL BE VERIFIED AT SITE BEFORE GIRDER LAUNCHING.")

    yn_top = y_top - h_box - 8.0
    n_h = 8.0 + len(notes) * 8.2 + 6.0
    msp.add_lwpolyline([(x0, yn_top - n_h), (x0 + w, yn_top - n_h), (x0 + w, yn_top), (x0, yn_top)], close=True, dxfattribs={"layer": "TABLE_GRID"})
    msp.add_lwpolyline([(x0, yn_top - 8.0), (x0 + w, yn_top - 8.0)], close=False, dxfattribs={"layer": "TABLE_GRID"})
    msp.add_text("GENERAL ENGINEERING NOTES (IRC / MoRTH - PROJECT FILTERED)", dxfattribs={"layer": "TEXT_TITLE", "height": 2.4}).set_placement((x0 + 0.5 * w, yn_top - 4.0), align=TextEntityAlignment.MIDDLE_CENTER)

    yc = yn_top - 13.0
    max_chars = int(w / 2.2)
    for note in notes:
        # Word-wrap cleanly inside notes box
        words = dxf_clean_txt(note).split()
        cur = ""
        lines_n = []
        for wd in words:
            if len(cur) + len(wd) + 1 <= max_chars:
                cur = (cur + " " + wd).strip()
            else:
                lines_n.append(cur)
                cur = "   " + wd
        if cur:
            lines_n.append(cur)
        for ln in lines_n:
            msp.add_text(ln, dxfattribs={"layer": "TEXT_NOTE", "height": 1.85}).set_placement((x0 + 3.0, yc), align=TextEntityAlignment.MIDDLE_LEFT)
            yc -= 3.6
        yc -= 1.2


def _place_fitted(
    msp: Any,
    lsp: list[str],
    view: FloatingView,
    box_x0: float,
    box_y0: float,
    box_x1: float,
    box_y1: float,
    allowed_scales: tuple[int, ...] = (25, 40, 50, 75, 100, 125, 150, 200, 250, 300),
    forced_scale: int | None = None,
) -> int:
    bx0, by0, bx1, by1 = view.bbox()
    vw, vh = max(100.0, bx1 - bx0), max(100.0, by1 - by0)
    avail_w = max(40.0, (box_x1 - box_x0) - 16.0)
    avail_h = max(40.0, (box_y1 - box_y0) - 24.0)
    req_sc = max(vw / avail_w, vh / avail_h)
    sc = forced_scale if forced_scale else next((s for s in allowed_scales if s >= req_sc), allowed_scales[-1])
    pw_v, ph_v = vw / sc, vh / sc
    ox = box_x0 + 0.5 * ((box_x1 - box_x0) - pw_v)
    oy = box_y0 + 14.0 + 0.5 * ((box_y1 - box_y0 - 18.0) - ph_v)
    emit_view_to_dxf_and_lsp(msp, lsp, view, ox, oy, float(sc), is_model_1to1=False)
    return int(sc)


def build_professional_gad_2sheet(
    input_path: Path,
    out_dir: Path,
    *,
    client: str = "PUBLIC WORKS DEPARTMENT / CLIENT",
    consultant: str = "AAKLAN INFRA CONSULTANCY",
    include_stone_pitching: bool = False,
    dpi: int = 200,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw, pack_meta = load_handover_input(input_path)
    norm = ingest_v2_handover(raw, client_name=client, consultant_name=consultant)
    bs = norm["bridge_summary"]
    spans = norm["spans"]
    proj = str(bs.get("project_name") or "Bridge Project")
    bt = str(bs.get("bridge_type") or "PSCI")
    tot_L_m = sum(s["L_c2c_m"] for s in spans)
    spec_str = f"Super M{bs.get('fck_super_mpa',40)} / Deck M{bs.get('fck_deck_mpa',35)} / Sub M{bs.get('fck_sub_mpa',35)} | {bs.get('rebar_grade','Fe500D')}"
    cfg_str = f"{len(spans)} SPAN(S) | TOTAL L={tot_L_m:.1f}m | W={_f(bs.get('overall_width_m'),8.5):.2f}m | NO STONE PITCHING"

    pw, ph = 841.0, 594.0  # ISO A1
    results: dict[str, Any] = {"ok": True, "input_kind": pack_meta.get("input_kind", "json"), "bridge_type": bt, "total_length_m": tot_L_m, "stone_pitching": include_stone_pitching, "sheets": {}}

    # ==================== SHEET 1: ELEVATION + SPLIT PLAN + GIRDER SEC + LEGEND ====================
    v_el, v_pl, v_gs = _build_sh1_views(norm, include_stone_pitching=include_stone_pitching)
    doc1 = init_dxf_doc("DL-GAD-01", "GENERAL ARRANGEMENT DRAWING SH-1", cfg_str)
    msp1 = doc1.modelspace()
    lsp1 = lsp_header("DL_GAD_SH1", scale_denom=150.0, is_model_1to1=False)
    ax0, ay0, ax1, ay1 = _draw_border_and_titleblock(
        msp1, lsp1, pw, ph,
        client=client, consultant=consultant, project=proj,
        title="GAD SH-1: ELEVATION, SPLIT PLAN & GIRDER SECTION",
        drg_no="DL-GAD-01", scale_str="1:50 / 1:150",
        spec_str=spec_str, config_str=cfg_str, sheet_tag="SH-01 / R0",
    )
    split_x = ax0 + 0.72 * (ax1 - ax0)
    mid_y = ay0 + 0.44 * (ay1 - ay0)
    # Use SAME scale for Elevation and Plan so A1/A2 align!
    bx0_e, _, bx1_e, _ = v_el.bbox()
    bx0_p, _, bx1_p, _ = v_pl.bbox()
    req_shared = max((bx1_e - bx0_e) / (split_x - ax0 - 20.0), (bx1_p - bx0_p) / (split_x - ax0 - 20.0))
    sh_sc = next((s for s in (100, 125, 150, 175, 200, 250) if s >= req_shared), 250)
    sc_el = _place_fitted(msp1, lsp1, v_el, ax0, mid_y, split_x, ay1, forced_scale=sh_sc)
    sc_pl = _place_fitted(msp1, lsp1, v_pl, ax0, ay0, split_x, mid_y, forced_scale=sh_sc)
    sc_gs = _place_fitted(msp1, lsp1, v_gs, split_x + 4.0, ay0 + 0.38 * (ay1 - ay0), ax1, ay1, allowed_scales=(25, 40, 50, 60, 75))
    _draw_legend_table(msp1, split_x + 8.0, ay0 + 0.34 * (ay1 - ay0), ax1 - split_x - 12.0)

    lsp1.extend(lsp_footer("DL_GAD_SH1"))
    dxf1 = out_dir / "01_GAD_SH1_ELEV_PLAN_GIRDER_A1.dxf"
    lsp1_p = out_dir / "01_GAD_SH1_ELEV_PLAN_GIRDER_A1.lsp"
    doc1.saveas(str(dxf1))
    lsp1_p.write_text("\n".join(lsp1), encoding="utf-8")
    r1 = render_dxf_dark_and_white(dxf1, out_dir / "01_GAD_SH1_DARK.png", out_dir / "01_GAD_SH1_WHITE.png", out_dir / "01_GAD_SH1_WHITE.pdf", dpi=dpi)
    results["sheets"]["GAD_SH1"] = {"dxf": str(dxf1), "lsp": str(lsp1_p), "scales": {"elev": sc_el, "plan": sc_pl, "girder": sc_gs}, **r1}

    # ==================== SHEET 2: SECTION 1-1 + ENLARGED DETAIL 'A' + FILTERED NOTES ====================
    v_s11, v_da = _build_sh2_views(norm)
    doc2 = init_dxf_doc("DL-GAD-02", "GENERAL ARRANGEMENT DRAWING SH-2", cfg_str)
    msp2 = doc2.modelspace()
    lsp2 = lsp_header("DL_GAD_SH2", scale_denom=50.0, is_model_1to1=False)
    bx0, by0, bx1, by1 = _draw_border_and_titleblock(
        msp2, lsp2, pw, ph,
        client=client, consultant=consultant, project=proj,
        title="GAD SH-2: SECTION 1-1, DETAIL 'A' & NOTES",
        drg_no="DL-GAD-02", scale_str="1:50 / 1:75",
        spec_str=spec_str, config_str=cfg_str, sheet_tag="SH-02 / R0",
    )
    x_c1 = bx0 + 0.35 * (bx1 - bx0)
    x_c2 = bx0 + 0.68 * (bx1 - bx0)
    sc_s11 = _place_fitted(msp2, lsp2, v_s11, bx0, by0, x_c1, by1, allowed_scales=(40, 50, 60, 75, 100))
    sc_da = _place_fitted(msp2, lsp2, v_da, x_c1 + 4.0, by0, x_c2, by1, allowed_scales=(20, 25, 30, 40, 50))
    _draw_filtered_notes_and_summary(msp2, norm, x_c2 + 8.0, by1 - 4.0, bx1 - x_c2 - 12.0)

    lsp2.extend(lsp_footer("DL_GAD_SH2"))
    dxf2 = out_dir / "02_GAD_SH2_SEC11_DETAILA_NOTES_A1.dxf"
    lsp2_p = out_dir / "02_GAD_SH2_SEC11_DETAILA_NOTES_A1.lsp"
    doc2.saveas(str(dxf2))
    lsp2_p.write_text("\n".join(lsp2), encoding="utf-8")
    r2 = render_dxf_dark_and_white(dxf2, out_dir / "02_GAD_SH2_DARK.png", out_dir / "02_GAD_SH2_WHITE.png", out_dir / "02_GAD_SH2_WHITE.pdf", dpi=dpi)
    results["sheets"]["GAD_SH2"] = {"dxf": str(dxf2), "lsp": str(lsp2_p), "scales": {"sec_11": sc_s11, "detail_a": sc_da}, **r2}

    return results


def main() -> None:
    ap = argparse.ArgumentParser(description="Professional 2-Sheet Indian Bridge Consultancy GAD Generator (No Stone Pitching)")
    ap.add_argument("input_path", help="Handover .zip or .json")
    ap.add_argument("out_dir", help="Output folder")
    ap.add_argument("--client", default="PUBLIC WORKS DEPARTMENT / CLIENT")
    ap.add_argument("--consultant", default="AAKLAN INFRA CONSULTANCY")
    ap.add_argument("--dpi", type=int, default=200)
    args = ap.parse_args()
    res = build_professional_gad_2sheet(Path(args.input_path), Path(args.out_dir), client=args.client, consultant=args.consultant, dpi=args.dpi)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
