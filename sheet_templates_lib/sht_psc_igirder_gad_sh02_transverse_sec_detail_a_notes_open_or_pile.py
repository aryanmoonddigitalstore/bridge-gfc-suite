# -*- coding: utf-8 -*-
"""Standardized Sheet Template: PSC I-Girder Bridge — GAD Sheet 02 (`K-293`).

Filename Purpose (Self-Descriptive):
  `sht_psc_igirder_gad_sh02_transverse_sec_detail_a_notes_open_or_pile.py`
  - Bridge Type : Precast Post-Tensioned PSC I-Girder Bridge (`PSCI`)
  - Sheet Role  : General Arrangement Drawing — Sheet 02 of 02 (`GAD SH-02`)
  - Views Drawn :
      1. `SECTION 1-1` (`SCALE 1:75`) — Transverse Cross-Section at Abutment showing Cambered Deck, NJ Crash Barriers, Drip Course, Drainage Spouts, Precast PSC Girders (Support End-Block + Dashed Mid-Span Profile), Spherical Bearings, `ANSI31`-Hatched Longitudinal & Transverse Seismic Stoppers, Jacking Locations, Weep Holes, Battered Return Walls & Foundation
      2. `DETAIL- 'A'` (`SCALE 1:45` live `DIMLFAC = 0.60`) — Enlarged Abutment Seat, Spherical Bearing, Precast Girder End-Block Flare Lines, `[X][X]` Strip-Seal Expansion Joint, `300x300` `45-deg` Approach Corbel, Sand-Stippled PCC & True Hexagonal Honeycomb `600mm` Filter Media Wrap
      3. `NOTES:-` — Auto-Filtered IRC:6 / IRC:78 / IRC:83 / IRC:112 / MoRTH General Notes (automatically adapts lane loading by `carriageway_mm`, foundation notes by `foundation_type`, and pier notes by `len(spans_exp_mm)`)
      4. Full-Width Bottom Consultant Titleblock (`ISO A1 841x594 mm`)
  - Dynamic Structural Adaptations (100% Variable-Driven):
      * `foundation_type`: `"open_raft"` <-> `"bored_pile"` (adapts both `SECTION 1-1` foundation & `NOTES:-` items!)
  - Outputs     : True `1:1 mm` native AutoCAD `.dxf` + native AutoLISP `.lsp` + `350 DPI` monochrome PDF/PNG + `.ai_guide.json`.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[1]
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from sheet_templates_lib.sheet_cad_engine import ConsultantSheet
from sheet_templates_lib.sht_psc_igirder_gad_sh01_elevation_plan_girder_xsec_open_or_pile import (
    DEFAULT_PARAMS,
    _deep_merge,
)


def _wrap_note_lines(text: str, max_chars: int = 86) -> list[str]:
    out: list[str] = []
    for raw_ln in text.splitlines():
        words = raw_ln.split(" ")
        cur = ""
        for w in words:
            if not cur:
                cur = w
            elif len(cur) + 1 + len(w) <= max_chars:
                cur = f"{cur} {w}"
            else:
                out.append(cur)
                cur = "   " + w
        if cur:
            out.append(cur)
    return out


def build_psc_igirder_gad_sh02(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "02_PSC_IGirder_GAD_SH02_Section11_DetailA_Notes",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized PSC I-Girder GAD Sheet 02 (`.dxf` + `.lsp` + `350 DPI` plots) from `params`."""
    P = _deep_merge(DEFAULT_PARAMS, params)
    spans = [float(s) for s in (P.get("spans_exp_mm") or [45000.0])]
    n_spans = len(spans)
    e_ab = float(P["e_brg_abut_mm"])
    ej_gap = float(P["ej_gap_mm"])
    W = float(P["deck_width_mm"])
    CW = float(P["carriageway_mm"])
    cb_w = float(P["crash_barrier_w_mm"])
    cb_h = float(P["crash_barrier_h_mm"])
    nG = max(2, int(P["n_girders"]))
    sp_g = float(P["girder_spacing_mm"])
    d_gir = float(P["d_girder_mm"])
    ds = float(P["deck_slab_mm"])
    wc = float(P["wearing_coat_mm"])
    camber = float(P["camber_pct"]) / 100.0
    gp = P["girder_profile"]

    frl_m = float(P["frl_m"])
    cap_top_m = float(P["cap_top_m"])
    gl_m = float(P["gl_m"])
    fdn_m = float(P["founding_m"])

    t_shaft = float(P["t_shaft_mm"])
    h_cap = float(P["h_cap_mm"])
    cap_front = float(P["cap_front_proj_mm"])
    cap_rear = float(P["cap_rear_haunch_mm"])
    t_dw = float(P["t_dirt_wall_mm"])
    corb_w = float(P["corbel_proj_mm"])
    corb_h = float(P["corbel_depth_mm"])
    ap_t = float(P["approach_thk_mm"])
    ap_pcc = float(P["approach_pcc_mm"])
    rw_top = float(P["return_wall_top_t_mm"])
    rw_bot = float(P["return_wall_bot_t_mm"])
    ped_w = float(P["ped_plan_w_mm"])
    brg_h = float(P["bearing_h_mm"])

    is_pile = str(P.get("foundation_type", "open_raft")).lower().startswith(("pile", "bored"))
    of = P["open_footing"]
    bp = P["bored_pile"]

    base_sc = 60.0
    sheet = ConsultantSheet(sheet_id="PSC_IGIRDER_GAD_SH02", paper="A1", base_scale=base_sc)

    # =========================================================================
    # VIEW 1: SECTION 1-1 (Transverse Cross-Section at Abutment, SCALE 1:60 on ISO A1)
    # =========================================================================
    v_s1 = sheet.add_viewport(
        "Section_1_1_Transverse_At_Abutment",
        origin_paper_mm=(196.0, 354.0 if is_pile else 334.0),
        view_scale=60.0,
        crop_box_paper_mm=(12.0, 282.0, 422.0, 582.0),
    )

    # Local Y datum in Section 1-1: y = 0 at Founding Level (`fdn_m`)
    y_fdn = 0.0
    y_gl = (gl_m - fdn_m) * 1000.0
    y_cap_top = (cap_top_m - fdn_m) * 1000.0
    y_frl_crown = (frl_m - fdn_m) * 1000.0

    def _y_road(x_mm: float) -> float:
        return y_frl_crown - camber * min(abs(x_mm), 0.5 * CW)

    y_edge_road = _y_road(0.5 * CW)
    y_deck_bot_crown = y_frl_crown - wc - ds
    y_deck_bot_edge = y_edge_road - wc - ds

    # 1A. Cambered Wearing Coat + Cast-in-Situ Deck Slab + Drip Course Notch
    deck_poly = [
        (-0.5 * W, y_deck_bot_edge),
        (0.0, y_deck_bot_crown),
        (0.5 * W, y_deck_bot_edge),
        (0.5 * W, y_edge_road - wc),
        (0.0, y_frl_crown - wc),
        (-0.5 * W, y_edge_road - wc),
    ]
    v_s1.poly(deck_poly, closed=True, layer="CONC_CUT")
    v_s1.poly([(-0.5 * CW, y_edge_road), (0.0, y_frl_crown), (0.5 * CW, y_edge_road)], closed=False, layer="CONC_FINE")

    # NJ RCC Crash Barriers (Sleek IRC:5 1075mm, 175mm curb toe) + 45-deg Drip Lip + Wearing-Coat Bevel & Sump Spout!
    cb_h_eff = max(1075.0, cb_h)
    for sgn in (-1.0, 1.0):
        xo = sgn * 0.5 * W
        xi = sgn * 0.5 * CW
        yb = y_edge_road - wc
        cb_pts = [
            (xo, yb),
            (xi, yb),
            (xi, yb + 175.0),
            (xi + sgn * 175.0, yb + 380.0),
            (xo - sgn * 175.0, yb + cb_h_eff),
            (xo, yb + cb_h_eff),
        ]
        v_s1.poly(cb_pts, closed=True, layer="CONC_CUT")
        # 45-deg downward-chamfered drip lip at outer cantilever soffit
        xd_notch = xo - sgn * 115.0
        v_s1.poly([
            (xd_notch - 28.0, y_deck_bot_edge),
            (xd_notch - 12.0, y_deck_bot_edge - 24.0),
            (xd_notch + 12.0, y_deck_bot_edge - 24.0),
            (xd_notch + 28.0, y_deck_bot_edge),
        ], closed=False, layer="CONC_FINE")
        # Wearing-coat bevel before recessed spout grating + collector sump + inclined pipe w/ clamp & beveled tip!
        x_sp_in = xi - sgn * 110.0
        x_sp_out = xo - sgn * 185.0
        v_s1.seg(x_sp_in - sgn * 190.0, y_edge_road, x_sp_in - sgn * 140.0, y_edge_road - 35.0, layer="CONC_FINE")
        v_s1.rect(min(x_sp_in, x_sp_in - sgn * 140.0), y_edge_road - 65.0, 140.0, 35.0, layer="CONC_EDGE")
        # Collector sump box + inclined pipe w/ collar clamp & beveled bottom tip
        v_s1.rect(min(x_sp_in - sgn * 15.0, x_sp_in - sgn * 125.0), y_deck_bot_edge - 30.0, 110.0, (y_edge_road - 65.0) - (y_deck_bot_edge - 30.0), layer="CONC_FINE")
        v_s1.poly([
            (x_sp_in - sgn * 30.0, y_deck_bot_edge - 30.0),
            (x_sp_in - sgn * 105.0, y_deck_bot_edge - 30.0),
            (x_sp_out - sgn * 72.0, y_deck_bot_edge - 365.0),
            (x_sp_out, y_deck_bot_edge - 315.0),
        ], closed=True, layer="CONC_FINE")
        v_s1.seg(x_sp_out - sgn * 90.0, y_deck_bot_edge - 185.0, x_sp_out + sgn * 25.0, y_deck_bot_edge - 145.0, layer="CONC_EDGE")

    # 1B. Precast PSC I-Girders (`nG`), Variable-Height Pedestals & Spherical Bearings
    g_xs = [-0.5 * (nG - 1) * sp_g + i * sp_g for i in range(nG)]
    tf_w = float(gp["top_fl_w"])
    tf_h = float(gp["top_fl_h"])
    th_h = float(gp["top_haunch_h"])
    web_w = float(gp["web_w"])
    bh_h = float(gp["bot_haunch_h"])
    bf_h = float(gp["bot_fl_h"])
    bf_w = float(gp["bot_fl_w"])
    eb_w = float(gp["end_block_w"])

    for gi, gx in enumerate(g_xs):
        yg_top = _y_road(gx) - wc - ds
        yg_soff = yg_top - d_gir
        ped_h_i = max(200.0, (yg_soff - y_cap_top) - brg_h)

        # Solid End-Block Perimeter
        v_s1.poly([
            (gx - 0.5 * eb_w, yg_soff),
            (gx + 0.5 * eb_w, yg_soff),
            (gx + 0.5 * eb_w, yg_top - tf_h - 29.0),
            (gx + 0.5 * tf_w, yg_top - tf_h),
            (gx + 0.5 * tf_w, yg_top),
            (gx - 0.5 * tf_w, yg_top),
            (gx - 0.5 * tf_w, yg_top - tf_h),
            (gx - 0.5 * eb_w, yg_top - tf_h - 29.0),
        ], closed=True, layer="CONC_CUT")

        # Dashed Mid-Span I-Web Profile inside End-Block
        for sgn in (-1.0, 1.0):
            v_s1.poly([
                (gx + sgn * 0.5 * bf_w, yg_soff + bf_h),
                (gx + sgn * 0.5 * web_w, yg_soff + bf_h + bh_h),
                (gx + sgn * 0.5 * web_w, yg_top - tf_h - th_h),
                (gx + sgn * 0.5 * tf_w, yg_top - tf_h),
            ], closed=False, layer="CONC_HIDDEN")

        # Pedestal + Spherical Bearing
        v_s1.rect(gx - 0.5 * ped_w, y_cap_top, ped_w, ped_h_i, layer="CONC_CUT")
        v_s1.spherical_bearing_icon(gx, y_cap_top + ped_h_i, brg_h, w_brg=min(620.0, 0.72 * ped_w))
        v_s1.centerline(gx, y_cap_top - 450.0, gx, yg_top + 120.0)

    # End Diaphragm soffit line connecting between girders
    for i in range(len(g_xs) - 1):
        y1_d = (_y_road(g_xs[i]) - wc - ds - d_gir) + 250.0
        y2_d = (_y_road(g_xs[i + 1]) - wc - ds - d_gir) + 250.0
        v_s1.seg(g_xs[i] + 0.5 * eb_w, y1_d, g_xs[i + 1] - 0.5 * eb_w, y2_d, layer="CONC_FINE")

    # 1C. `ANSI31` 45-deg Hatched Seismic Stoppers rising ~210mm above diaphragm soffit + Jack Arrows to Diaphragm Soffit!
    y_cap_bot = y_cap_top - h_cap
    y_outer_soff = _y_road(g_xs[0]) - wc - ds - d_gir
    y_dia_soff = y_outer_soff + 250.0
    h_tr_stp = max(550.0, (y_outer_soff - y_cap_top) + 460.0)
    tr_stp_w = 700.0
    for sgn in (-1.0, 1.0):
        xs0 = (0.5 * W - tr_stp_w) if sgn > 0 else (-0.5 * W)
        sp_pts = [(xs0, y_cap_top), (xs0 + tr_stp_w, y_cap_top), (xs0 + tr_stp_w, y_cap_top + h_tr_stp), (xs0, y_cap_top + h_tr_stp)]
        v_s1.poly(sp_pts, closed=True, layer="CONC_CUT")
        v_s1.ansi31_hatch_poly(sp_pts, pitch_paper=1.35)
        # Solid outer vertical return walls continuously from y_cap_top up to y_deck_bot_edge (ZERO open air above stoppers!)
        xo_rw = sgn * 0.5 * W
        v_s1.seg(xo_rw, y_cap_top, xo_rw, y_deck_bot_edge, layer="CONC_CUT")

    # Inner Longitudinal Stoppers aligned with `C/L OF JACK` (`+/- 1500` midpoint between girders)
    lg_stp_w = 750.0
    h_lg_stp = h_tr_stp
    jack_xs = [0.5 * (g_xs[i] + g_xs[i + 1]) for i in range(len(g_xs) - 1)]
    for jx in jack_xs:
        lp_pts = [(jx - 0.5 * lg_stp_w, y_cap_top), (jx + 0.5 * lg_stp_w, y_cap_top), (jx + 0.5 * lg_stp_w, y_cap_top + h_lg_stp), (jx - 0.5 * lg_stp_w, y_cap_top + h_lg_stp)]
        v_s1.poly(lp_pts, closed=True, layer="CONC_CUT")
        v_s1.ansi31_hatch_poly(lp_pts, pitch_paper=1.35)
        v_s1.centerline(jx, y_cap_bot - 120.0, jx, y_cap_top + h_lg_stp + 250.0)
        # Bold upward jacking arrow tip reaching cleanly to diaphragm soffit!
        y_j_tip = y_dia_soff - 15.0
        y_j_sh = y_j_tip - 260.0
        v_s1.filled_poly([
            (jx, y_j_tip),
            (jx - 85.0, y_j_sh),
            (jx - 34.0, y_j_sh),
            (jx - 34.0, y_cap_top + 60.0),
            (jx + 34.0, y_cap_top + 60.0),
            (jx + 34.0, y_j_sh),
            (jx + 85.0, y_j_sh),
        ])

    # 1D. True 600mm (300+300) Abutment Cap, Wall Shaft, Battered Return Walls & Corrected 7-Upper/6-Lower Weep Holes!
    y_cap_bot = y_cap_top - h_cap
    y_fnd_top = (y_fdn + float(bp["cap_h_mm"])) if is_pile else (y_fdn + float(of["h_total_mm"]))
    v_s1.rect(-0.5 * W, y_cap_bot, W, h_cap, layer="CONC_CUT")
    v_s1.seg(-0.5 * W, y_cap_top - 0.5 * h_cap, 0.5 * W, y_cap_top - 0.5 * h_cap, layer="CONC_FINE")
    v_s1.rect(-0.5 * W, y_fnd_top, W, max(400.0, y_cap_bot - y_fnd_top), layer="CONC_CUT")

    # Battered inner earth-face lines of return walls starting cleanly at y_deck_bot_edge (NOT cutting deck slab!) + Wing Weep-Hole CLs!
    for sgn in (-1.0, 1.0):
        xo = sgn * 0.5 * W
        v_s1.poly([
            (xo - sgn * rw_top, y_deck_bot_edge),
            (xo - sgn * rw_bot, y_fnd_top),
        ], closed=False, layer="CONC_HIDDEN")
        v_s1.dim_h(min(xo, xo - sgn * rw_bot), max(xo, xo - sgn * rw_bot), y_fnd_top + 450.0, y_fnd_top)
        for wy_w in (y_fnd_top + 1550.0, y_fnd_top + 2550.0):
            if wy_w < y_cap_bot - 250.0:
                t_u = (wy_w - y_fnd_top) / max(1.0, y_deck_bot_edge - y_fnd_top)
                rw_cur = rw_bot + t_u * (rw_top - rw_bot)
                v_s1.seg(xo - sgn * rw_cur, wy_w + 35.0, xo, wy_w, layer="CONC_FINE")
                v_s1.seg(xo - sgn * rw_cur, wy_w - 65.0, xo, wy_w - 100.0, layer="CONC_FINE")
                # Centerline extending 120mm past both ends of wing weep-hole pipes
                v_s1.centerline(xo - sgn * (rw_cur + 120.0), wy_w - 10.0, xo + sgn * 120.0, wy_w - 55.0)

    # Corrected Staggered Weep Holes: 7 UPPER (-3000..+3000 @ 1000) & 6 LOWER (-2500..+2500 @ 1000)!
    wh_y_lo = y_fnd_top + 420.0
    wh_y_hi = wh_y_lo + 850.0
    for ix in range(-3, 3):
        v_s1.circle((ix + 0.5) * 1000.0, wh_y_lo, 50.0, layer="CONC_FINE")
    for ix in range(-3, 4):
        if wh_y_hi < y_cap_bot - 450.0:
            v_s1.circle(ix * 1000.0, wh_y_hi, 50.0, layer="CONC_FINE")
    v_s1.dim_h(0.0, 1000.0, wh_y_hi + 560.0, wh_y_hi, suffix="\\X(TYP.)")
    v_s1.leader(-1000.0, wh_y_hi, -1450.0, wh_y_hi + 420.0, ["WEEP HOLES", "(TYP.)"], side="L", shoulder_paper=2.8)
    sheet.ms_leader([v_s1.to_ms(-500.0, wh_y_lo), v_s1.to_ms(-1450.0, wh_y_hi + 420.0)], dimstyle=v_s1.dimstyle, layer="DIM_ANNO")

    # Ground line on left & Earth hatch symbol
    v_s1.seg(-0.5 * W - 1800.0, y_gl, -0.5 * W, y_gl, layer="CONC_FINE")
    v_s1.earth_ground_symbol(-0.5 * W - 1100.0, y_gl)

    # Foundation in Section 1-1 ("open_raft" vs "bored_pile")
    if not is_pile:
        h_ed = float(of["h_edge_mm"])
        h_ft = float(of["h_total_mm"])
        pcc_t = float(of["pcc_thk_mm"])
        pcc_p = float(of["pcc_proj_mm"])
        v_s1.rect(-0.5 * W, y_fdn, W, h_ed, layer="CONC_CUT")
        v_s1.rect(-0.5 * W, y_fdn + h_ed, W, h_ft - h_ed, layer="CONC_CUT")
        # Full-height bold vertical footing lines at +/-(0.5*W - rw_bot) = +/-3350 through both 1000mm tiers!
        for sgn_f in (-1.0, 1.0):
            x_fline = sgn_f * (0.5 * W - rw_bot)
            v_s1.seg(x_fline, y_fdn, x_fline, y_fnd_top, layer="CONC_CUT")
        v_s1.sand_stipple_rect(-0.5 * W - pcc_p, y_fdn - pcc_t, W + 2.0 * pcc_p, pcc_t)
        v_s1.dim_h(-0.5 * W, 0.5 * W, y_fdn + 0.45 * h_ed, y_fdn)
        v_s1.dim_h(-0.5 * W, 0.5 * W, y_fdn + h_ed + 0.55 * (h_ft - h_ed), y_fdn + h_ed, suffix="\\XRCC WALL TYPE ABUTMENT")
        v_s1.dim_v(0.5 * W + 420.0, y_fdn, y_fdn + h_ed, 0.5 * W)
        v_s1.dim_v(0.5 * W + 420.0, y_fdn + h_ed, y_fdn + h_ft, 0.5 * W)
        v_s1.dim_v(0.5 * W + 920.0, y_fdn, y_fdn + h_ft, 0.5 * W)
        v_s1.leader(0.5 * W + 40.0, y_fdn - pcc_t, 0.5 * W + 950.0, y_fdn - 650.0, [f"{int(round(pcc_t))}mm THK. LEVELLING", "COURSE (TYP.)"], side="R")
    else:
        dp = float(bp["pile_dia_mm"])
        pt_p = float(bp["pile_pitch_mm"])
        nt_p = max(2, int(bp["n_piles_trans_abut"]))
        cap_h_p = float(bp["cap_h_mm"])
        pcc_p = float(bp["pcc_thk_mm"])
        cl_p = max(W, (nt_p - 1) * pt_p + 2.0 * (150.0 + 0.5 * dp))
        y_p_stub = y_fdn - 2150.0
        v_s1.rect(-0.5 * cl_p, y_fdn, cl_p, cap_h_p, layer="CONC_CUT")
        v_s1.sand_stipple_rect(-0.5 * cl_p - 150.0, y_fdn - pcc_p, cl_p + 300.0, pcc_p)
        for jt in range(nt_p):
            px = -0.5 * (nt_p - 1) * pt_p + jt * pt_p
            v_s1.rect(px - 0.5 * dp, y_p_stub, dp, y_fdn - y_p_stub, layer="CONC_CUT")
            v_s1.seg(px - 0.5 * dp, y_fdn + 75.0, px + 0.5 * dp, y_fdn + 75.0, layer="CONC_HIDDEN")
            v_s1.centerline(px, y_p_stub - 160.0, px, y_fdn + cap_h_p + 200.0)
            v_s1.zig_zag_break(px - 0.6 * dp, y_p_stub, px + 0.6 * dp, y_p_stub)
        if nt_p >= 2:
            px0 = -0.5 * (nt_p - 1) * pt_p
            v_s1.dim_h(px0, px0 + pt_p, y_p_stub - 420.0, y_p_stub, suffix="C/C PILES")
        v_s1.dim_h(-0.5 * cl_p, 0.5 * cl_p, y_fdn + 0.5 * cap_h_p, y_fdn, suffix="PILE CAP")
        v_s1.dim_v(0.5 * cl_p + 480.0, y_fdn, y_fdn + cap_h_p, 0.5 * cl_p)
        v_s1.leader(0.5 * cl_p + 60.0, y_fdn - pcc_p, 0.5 * cl_p + 850.0, y_fdn - 520.0, [f"{int(round(pcc_p))}mm THK. PCC", "LEVELLING COURSE"], side="R")
        v_s1.leader(-0.5 * (nt_p - 1) * pt_p - 0.5 * dp, y_fdn - 1100.0, -0.5 * cl_p - 750.0, y_fdn - 1100.0, [f"{int(round(dp))}mm DIA BORED", "PILES (TYP.)"], side="L")

    # Top & Internal Dimensions + Annotations on Section 1-1 (ZERO CL/text collisions!)
    y_top_cb = y_edge_road - wc + cb_h_eff
    # Stop C/L OF STRUCTURE cleanly at y_cap_top - 150 (NOT slicing shaft/weep holes/8400!)
    v_s1.centerline(0.0, y_cap_top - 150.0, 0.0, y_top_cb + 450.0)
    v_s1.cl_symbol(-580.0, y_top_cb + 580.0, h_paper=2.1)
    v_s1.text(-350.0, y_top_cb + 520.0, "OF STRUCTURE", h_paper=2.2, align="BL")
    for sgn in (-1.0, 1.0):
        x_a0 = sgn * 700.0
        x_a1 = sgn * 2500.0
        ya0 = _y_road(x_a0) + 260.0
        ya1 = _y_road(x_a1) + 260.0
        v_s1.seg(x_a0, ya0, x_a1, ya1, layer="DIM_ANNO")
        v_s1.filled_poly([(x_a1, ya1), (x_a1 - sgn * 240.0, ya1 + 65.0), (x_a1 - sgn * 240.0, ya1 - 45.0)])
        v_s1.text(0.5 * (x_a0 + x_a1), 0.5 * (ya0 + ya1) + 120.0, f"SLOPE {float(P['camber_pct']):.1f}%", h_paper=2.0, align="BC")

    v_s1.dim_h(-0.5 * W, -0.5 * CW, y_top_cb + 1050.0, y_top_cb, vertical_text=True, text_dy_paper=1.8)
    v_s1.dim_h(-0.5 * CW, 0.5 * CW, y_top_cb + 1050.0, y_top_cb, suffix="\\XCARRIAGEWAY")
    v_s1.dim_h(0.5 * CW, 0.5 * W, y_top_cb + 1050.0, y_top_cb, vertical_text=True, text_dy_paper=1.8)
    v_s1.dim_h(-0.5 * W, 0.5 * W, y_top_cb + 1850.0, y_top_cb, suffix="\\XDECK WIDTH")

    if len(g_xs) >= 2:
        v_s1.dim_h(g_xs[0], g_xs[1], y_cap_top + 0.58 * d_gir, y_cap_top + 0.58 * d_gir, suffix="\\X(TYP.)")
    if jack_xs:
        v_s1.dim_h(jack_xs[-1], g_xs[-1], y_cap_top - 480.0, y_cap_top, suffix="\\X(TYP.)")
        v_s1.text(jack_xs[0] + 60.0, y_cap_bot - 140.0, "C/L OF JACK", h_paper=1.95, align="TL")
    v_s1.text(g_xs[0] + 60.0, y_cap_bot - 460.0, "C/L OF BRG.", h_paper=1.95, align="TL")
    v_s1.dim_v(g_xs[-1] - 640.0, (_y_road(g_xs[-1]) - wc - ds - d_gir), (_y_road(g_xs[-1]) - wc - ds), g_xs[-1] - 0.5 * eb_w)
    v_s1.dim_h(0.5 * W - tr_stp_w, 0.5 * W, y_cap_top + h_tr_stp + 350.0, y_cap_top + h_tr_stp, outboard_side="R")

    # Left vertical clearances: true 300+300=600mm cap & consistent bearing clearance!
    v_s1.dim_v(-0.5 * W - 460.0, y_cap_top, y_outer_soff, g_xs[0] - 0.5 * eb_w, suffix="(MIN)", short_outboard=True, text_dy_paper=0.6)
    v_s1.dim_v(-0.5 * W - 460.0, y_cap_top - 0.5 * h_cap, y_cap_top, -0.5 * W, short_outboard=True, text_dy_paper=0.5)
    v_s1.dim_v(-0.5 * W - 460.0, y_cap_bot, y_cap_top - 0.5 * h_cap, -0.5 * W, short_outboard=True, text_dy_paper=-0.8)

    v_s1.leader(-0.5 * W, y_deck_bot_edge, -0.5 * W - 850.0, y_edge_road + 420.0, "DRIP COURSE (TYP.)", side="L")
    v_s1.leader(-0.5 * W + 210.0, y_deck_bot_edge - 260.0, -0.5 * W - 850.0, y_deck_bot_edge - 260.0, "DRAINAGE SPOUT (TYP.)", side="L")
    v_s1.leader(g_xs[0] - 0.5 * eb_w, y_cap_top + 0.65 * d_gir, -0.5 * W - 850.0, y_cap_top + 0.65 * d_gir, ["PRECAST PSC", "GIRDER (TYP.)"], side="L")
    v_s1.leader(-0.5 * W, y_cap_top + 0.55 * h_tr_stp, -0.5 * W - 850.0, y_cap_top + 0.35 * d_gir, ["LONGITUDINAL CUM", "TRANSVERSE", "SEISMIC STOPPER (TYP.)"], side="L")
    v_s1.leader(0.5 * W, y_edge_road + 0.65 * cb_h_eff, 0.5 * W + 950.0, y_top_cb + 500.0, ["RCC CRASH BARRIER", "(TYP.)"], side="R")

    # Right & Left Level Flags (`▼`, standalone short datum ticks so ZERO lines cross 1000/2000 dims!)
    xf_s1 = 0.5 * W + 1750.0
    v_s1.level_flag(None, xf_s1, y_frl_crown, f"F.R.L={frl_m:.3f}M", h_paper=2.15)
    v_s1.level_flag(None, xf_s1, y_cap_top, "ABUT CAP TOP", f"LVL.={cap_top_m:.3f}M", h_paper=2.1)
    v_s1.level_flag(None, xf_s1, y_gl, f"GL={gl_m:.3f}M", h_paper=2.1)
    fdn_r_lbl = f"PILE CAP BOT={fdn_m:.3f}M" if is_pile else f"FDN={fdn_m:.3f}M"
    fdn_l_lbl = "PILE CAP BOT." if is_pile else "FOUNDING LVL."
    v_s1.level_flag(None, xf_s1, y_fdn, fdn_r_lbl, h_paper=2.1)
    v_s1.level_flag(None, -0.5 * W - 1450.0, y_fdn, fdn_l_lbl, h_paper=2.0)

    y_s1_bot_title = (y_fdn - 3050.0) if is_pile else (y_fdn - 1550.0)
    v_s1.view_title(0.0, y_s1_bot_title, "SECTION 1-1", "(SCALE 1:60)")

    # =========================================================================
    # VIEW 2: DETAIL- 'A' (Enlarged Abutment Seat, Corbel & True Conformal 600mm Filter Media, 1:40!)
    # =========================================================================
    v_da = sheet.add_viewport(
        "Detail_A_Abutment_Bearing_Corbel_FilterMedia",
        origin_paper_mm=(164.0, 138.0),
        view_scale=40.0,
        crop_box_paper_mm=(12.0, 44.0, 422.0, 274.0),
    )

    y_da_frl = (frl_m - cap_top_m) * 1000.0
    y_da_wc_bot = y_da_frl - wc
    y_da_soff = y_da_wc_bot - ds - d_gir
    ped_h_da = max(200.0, y_da_soff - brg_h)
    x_brg_da = e_ab
    x_sh_f = x_brg_da + 0.5 * t_shaft
    x_sh_r = x_brg_da - 0.5 * t_shaft
    x_cap_f = x_sh_f + cap_front
    x_dw_f = -0.5 * ej_gap
    x_dw_r = x_dw_f - t_dw
    x_corb_l = x_dw_r - corb_w
    y_corb_t = y_da_frl - ap_t
    y_sh_cut = -h_cap - 1750.0

    # Monolithic Shaft + Cap (rear haunch from y=-300 -> y=-600, aligned with x_dw_r) + Cap-Shaft Joint Line!
    y_haunch_top = -0.5 * h_cap
    abut_clean = [
        (x_sh_f, y_sh_cut),
        (x_sh_f, -h_cap),
        (x_cap_f, -h_cap),
        (x_cap_f, 0.0),
        (x_dw_f, 0.0),
        (x_dw_f, y_da_frl - 95.0),
        (x_dw_f - 95.0, y_da_frl - 95.0),
        (x_dw_f - 95.0, y_da_frl),
        (x_dw_r, y_da_frl),
        (x_dw_r, y_corb_t),
        (x_corb_l, y_corb_t),
        (x_corb_l, y_corb_t - corb_h),
        (x_dw_r, y_corb_t - corb_h - corb_w),
        (x_dw_r, y_haunch_top),
        (x_sh_r, -h_cap),
        (x_sh_r, y_sh_cut),
    ]
    v_da.poly(abut_clean, closed=False, layer="CONC_CUT")
    # Thick horizontal construction joint line across shaft at cap soffit (`y = -h_cap`)
    v_da.seg(x_sh_r, -h_cap, x_sh_f, -h_cap, layer="CONC_CUT")

    # True Conformal 600mm Filter Media EVERYWHERE (behind corbel, parallel to 45-deg corbel splay, behind dirt wall, parallel to 2H:1V rear cap haunch, behind shaft!)
    fm_t = 600.0
    y_pcc_bot = y_corb_t - ap_pcc
    fm_poly = [
        (x_corb_l, y_pcc_bot),
        (x_corb_l, y_corb_t - corb_h),
        (x_dw_r, y_corb_t - corb_h - corb_w),
        (x_dw_r, y_haunch_top),
        (x_sh_r, -h_cap),
        (x_sh_r, y_sh_cut),
        (x_sh_r - fm_t, y_sh_cut),
        (x_sh_r - fm_t, -h_cap),
        (x_dw_r - fm_t, y_haunch_top),
        (x_dw_r - fm_t, y_corb_t - corb_h - corb_w),
        (x_corb_l - fm_t, y_corb_t - corb_h),
        (x_corb_l - fm_t, y_pcc_bot),
    ]
    v_da.poly(fm_poly, closed=True, layer="CONC_EDGE")
    v_da.honeycomb_filter_hatch(fm_poly, hex_r_mm=130.0)
    v_da.zig_zag_break(x_sh_r - fm_t - 150.0, y_sh_cut, x_sh_f + 220.0, y_sh_cut)

    # 300mm RCC Approach Slab + 150mm Sand-Stippled PCC + 10mm Bituminous Joint + [X][X] 40mm Strip-Seal Box
    ap_vis_L = 3300.0
    x_ap_r = x_dw_r - 10.0
    x_ap_l = x_ap_r - ap_vis_L
    v_da.rect(x_ap_l, y_corb_t, ap_vis_L, ap_t, layer="CONC_CUT")
    v_da.sand_stipple_rect(x_ap_l - 150.0, y_pcc_bot, (x_corb_l - (x_ap_l - 150.0)), ap_pcc)
    v_da.strip_seal_joint_boxes(0.0, y_da_frl, ej_gap=ej_gap, box_sz=95.0)

    # Hatched Seismic Stopper starting at x_dw_f + 40 + M40 Pedestal + Spherical Bearing
    x_gir_end = x_brg_da - 450.0
    stp_pts_da = [(x_dw_f + 40.0, 0.0), (x_gir_end - 20.0, 0.0), (x_gir_end - 20.0, y_da_soff + 550.0), (x_dw_f + 40.0, y_da_soff + 550.0)]
    v_da.poly(stp_pts_da, closed=True, layer="CONC_EDGE")
    v_da.ansi31_hatch_poly(stp_pts_da, pitch_paper=1.35)
    v_da.rect(x_brg_da - 0.5 * ped_w, 0.0, ped_w, ped_h_da, layer="CONC_CUT")
    v_da.spherical_bearing_icon(x_brg_da, ped_h_da, brg_h, w_brg=min(620.0, 0.72 * ped_w))

    # ONLY 220mm Deck Slab & Wearing Coat extend to xg_s (+20mm); Precast PSC Girder recessed cleanly to x_gir_end = x_brg_da - 450!
    x_gir_cut = 5050.0
    xg_s = 0.5 * ej_gap
    yg_t_da = y_da_wc_bot - ds
    v_da.rect(xg_s, y_da_wc_bot, x_gir_cut - xg_s, wc, layer="CONC_FINE")
    v_da.rect(xg_s, yg_t_da, x_gir_cut - xg_s, ds, layer="CONC_CUT")
    # 300mm wide Cast-in-Situ End Cross-Diaphragm U-pocket centered on C/L Bearing (x_brg_da +/- 150)
    v_da.poly([
        (x_brg_da - 150.0, yg_t_da),
        (x_brg_da - 150.0, y_da_soff + 380.0),
        (x_brg_da + 150.0, y_da_soff + 380.0),
        (x_brg_da + 150.0, yg_t_da),
    ], closed=False, layer="CONC_CUT")

    # Precast Girder body recessed at x_gir_end + Continuous Flange Lines from x_brg_da + 150 + 8 Progressive Flare Lines!
    v_da.poly([
        (x_gir_end, yg_t_da),
        (x_gir_end, y_da_soff),
        (x_gir_cut, y_da_soff),
        (x_gir_cut, yg_t_da),
    ], closed=False, layer="CONC_CUT")
    x_eb_da = x_brg_da + float(gp["end_block_len"])
    x_fl_da = x_eb_da + float(gp["flare_len"])
    v_da.seg(x_brg_da + 150.0, yg_t_da - tf_h, x_gir_cut, yg_t_da - tf_h, layer="CONC_FINE")
    v_da.seg(x_eb_da, y_da_soff + bf_h, x_eb_da, yg_t_da - tf_h, layer="CONC_FINE")
    v_da.seg(x_eb_da, yg_t_da - tf_h, x_fl_da, yg_t_da - tf_h - th_h, layer="CONC_FINE")
    v_da.seg(x_eb_da, y_da_soff + bf_h, x_fl_da, y_da_soff + bf_h + bh_h, layer="CONC_FINE")
    v_da.seg(x_fl_da, yg_t_da - tf_h - th_h, x_gir_cut, yg_t_da - tf_h - th_h, layer="CONC_FINE")
    v_da.seg(x_fl_da, y_da_soff + bf_h + bh_h, x_gir_cut, y_da_soff + bf_h + bh_h, layer="CONC_FINE")
    v_da.seg(x_eb_da, y_da_soff + bf_h, x_gir_cut, y_da_soff + bf_h, layer="CONC_FINE")
    # 8 progressively tighter vertical flare lines toward web (u_k = 1 - (1 - k/9)^1.35)
    for kf in range(1, 9):
        u = 1.0 - (1.0 - kf / 9.0) ** 1.35
        xf = x_eb_da + u * (x_fl_da - x_eb_da)
        v_da.seg(xf, (y_da_soff + bf_h) + u * bh_h, xf, (yg_t_da - tf_h) - u * th_h, layer="CONC_FINE")
    v_da.zig_zag_break(x_gir_cut, y_da_soff - 180.0, x_gir_cut, y_da_frl + 220.0)
    v_da.text(x_brg_da + 320.0, y_da_soff + 0.62 * d_gir, "PRECAST", h_paper=2.1, align="ML")
    v_da.text(x_brg_da + 320.0, y_da_soff + 0.50 * d_gir, "PSC", h_paper=2.1, align="ML")
    v_da.text(x_brg_da + 320.0, y_da_soff + 0.38 * d_gir, "GIRDER", h_paper=2.1, align="ML")

    # Centerlines (stop C/L EXP. JOINT at yg_t_da - 150!) + Zero Duplicate "40" + Clear Dimensions & Orthogonal Leaders!
    v_da.centerline(0.0, yg_t_da - 150.0, 0.0, y_da_frl + 1500.0)
    v_da.centerline(x_brg_da, y_sh_cut + 250.0, x_brg_da, y_da_frl + 1150.0)
    v_da.text(0.0, y_da_frl + 1560.0, "C/L OF EXP. JOINT", h_paper=2.2, align="BL")
    v_da.text(x_brg_da, y_da_frl + 1210.0, "C/L OF BEARING", h_paper=2.2, align="BL")

    v_da.dim_h(0.0, x_brg_da, y_da_frl + 940.0, y_da_frl)
    # Clean non-colliding 40mm THK. EXP. GAP leader (NO duplicate "40" on centerline!)
    v_da.leader(0.0, y_da_frl + 20.0, -340.0, y_da_frl + 680.0, [f"{int(round(ej_gap))}mm THK.", "EXP. GAP (TYP.)"], side="L", shoulder_paper=3.0)

    v_da.dim_h(x_ap_l - 150.0, x_ap_l, y_da_frl + 220.0, y_pcc_bot, outboard_side="L")
    # Stacked 300 approach slab & 150 PCC + Corbel 300/300 vertical + Corbel 300 horizontal projection (`x_corb_l..x_dw_r`)!
    v_da.dim_v(x_corb_l - fm_t - 260.0, y_corb_t, y_da_frl, x_corb_l, text_dy_paper=0.6)
    v_da.dim_v(x_corb_l - fm_t - 260.0, y_corb_t - corb_h, y_corb_t, x_corb_l, text_dy_paper=-0.2)
    v_da.dim_v(x_corb_l - fm_t - 260.0, y_corb_t - corb_h - corb_w, y_corb_t - corb_h, x_dw_r, x_corb_l, text_dy_paper=-0.8)
    v_da.dim_v(x_ap_l - 320.0, y_pcc_bot, y_corb_t, x_ap_l - 150.0)
    v_da.dim_h(x_corb_l, x_dw_r, y_corb_t - corb_h - corb_w - 280.0, y_corb_t - corb_h - corb_w, outboard_side="L")

    # Rotated 90-deg vertical 600 cap dim (`short_outboard=False`) + consistent bearing clearance + 2800 INSIDE girder web + 220 L-callout!
    v_da.dim_v(x_cap_f + 320.0, -h_cap, 0.0, x_cap_f, short_outboard=False)
    v_da.dim_v(x_cap_f + 320.0, 0.0, y_da_soff, x_cap_f, suffix="(MIN.)", short_outboard=True)
    v_da.dim_v(x_gir_cut - 650.0, y_da_soff, yg_t_da, x_gir_cut - 650.0, short_outboard=False)
    v_da.leader(x_gir_cut - 180.0, yg_t_da + 0.5 * ds, x_gir_cut - 180.0, y_da_frl + 960.0, f"{int(round(ds))}mm DECK", side="R", shoulder_paper=2.5)

    # Shaft & filter media dimensions placed cleanly ABOVE y_sh_cut (ext lines NEVER cross RCC WALL TYPE ABUTMENT leader!)
    y_sh_d1 = y_sh_cut + 760.0
    y_sh_d2 = y_sh_cut + 340.0
    v_da.dim_h(x_sh_r - fm_t, x_sh_r, y_sh_d1, y_sh_d1 + 120.0)
    v_da.dim_h(x_sh_r, x_sh_f, y_sh_d1, y_sh_d1 + 120.0)
    v_da.dim_h(x_sh_f, x_cap_f, y_sh_d1, -h_cap, outboard_side="R")
    v_da.dim_h(x_dw_r, x_cap_f, y_sh_d2, y_haunch_top, -h_cap)

    # Crisp 90-deg orthogonal L-leaders (SPHERICAL BEARING clear of 600 dim, RCC WALL TYPE ABUTMENT below shaft dims!)
    v_da.leader(x_ap_r + 5.0, y_da_frl - 50.0, x_ap_r + 5.0, y_da_frl + 1020.0, ["10mm BITUMINOUS JOINT FILLER", "WITH JOINT SEALING COMPOUND"], side="L", shoulder_paper=5.5)
    v_da.leader(x_ap_l + 650.0, y_corb_t + 0.5 * ap_t, x_ap_l + 650.0, y_pcc_bot - 650.0, [f"{int(round(ap_t))} THK. RCC", "APPROACH SLAB"], side="L", shoulder_paper=4.0)
    v_da.leader(x_ap_l + 1150.0, y_pcc_bot, x_ap_l + 1150.0, y_pcc_bot - 1450.0, [f"{int(round(ap_pcc))} THK. LEVELLING", "COURSE"], side="L", shoulder_paper=4.0)
    v_da.leader(x_sh_r - fm_t, y_sh_cut + 480.0, x_sh_r - fm_t - 420.0, y_sh_cut + 480.0, ["600mm THK.", "FILTER MEDIA"], side="L", shoulder_paper=3.5)
    v_da.leader(x_sh_f, y_sh_cut - 180.0, x_sh_f + 780.0, y_sh_cut - 180.0, ["RCC WALL TYPE", "ABUTMENT"], side="R", shoulder_paper=4.0)
    v_da.leader(x_brg_da + 220.0, ped_h_da + 0.5 * brg_h, x_cap_f + 1080.0, ped_h_da + 0.5 * brg_h, ["SPHERICAL", "BEARING"], side="R", shoulder_paper=3.5)
    v_da.leader(x_brg_da + 1850.0, y_da_frl - 0.5 * wc, x_brg_da + 1850.0, y_da_frl + 1250.0, [f"{int(round(wc))}mm. THK.", "WEARING COURSE"], side="R", shoulder_paper=4.0)
    v_da.leader(x_brg_da + 2350.0, yg_t_da + 0.5 * ds, x_brg_da + 2350.0, y_da_frl + 550.0, ["CAST-IN-SITU", "DECK SLAB"], side="R", shoulder_paper=4.0)

    v_da.view_title(500.0, y_sh_cut - 720.0, "DETAIL- 'A'", "(SCALE 1:40)")

    # =========================================================================
    # VIEW 3: FULL AUTHORITATIVE IRC GENERAL NOTES (Explicit Tab Columns — ZERO Zig-Zag Drift!)
    # =========================================================================
    sheet.add_viewport("General_Notes", origin_paper_mm=(445.0, 260.0), view_scale=base_sc, crop_box_paper_mm=(434.0, 46.0, 830.0, 580.0))
    nx0, ny_top = 440.0, 570.0
    sheet.paper_text(nx0, ny_top, "NOTES:-", h_mm=4.4, layer="TEXT_BOLD", align="BL")
    sheet.paper_poly([(nx0, ny_top - 1.1), (nx0 + 25.0, ny_top - 1.1)], closed=False, layer="CONC_CUT")

    lanes_note = (
        "TWO LANES OF CLASS A OR ONE LANE OF 70R SHALL BE APPLIED OVER THE CARRIAGEWAY AS PER IRC:6-2017 TABLE 6."
        if CW >= 5300.0
        else "ONE LANE OF CLASS A OR ONE LANE OF 70R SHALL BE APPLIED AS PER IRC:6-2017."
    )
    sbc_val = float(P.get("sbc_t_m2", 35.0))

    # Structured notes list: either str OR {"head": str, "tab_rows": [(left, right), ...]} for laser-straight tab columns!
    structured_notes: list[Any] = [
        "ALL DIMENSIONS ARE IN MILLIMETERS & LEVELS IN METERS UNLESS OTHERWISE MENTIONED. ONLY WRITTEN DIMENSIONS ARE TO BE FOLLOWED. NO DIMENSION IS TO BE SCALED.",
        f"PROPOSED STRUCTURE IS DESIGNED IN ACCORDANCE WITH PROVISION OF CLAUSE 204 AND 205 OF IRC:6-2017 FOR MOST SEVERE LOADING OF:\n- {lanes_note}\n- ONE LANE OF SPECIAL VEHICLE (SV) LOADING AS PER CLAUSE 204.5 OF IRC:6-2017.",
        {
            "head": "CONCRETE SHALL BE DESIGN MIX WITH MINIMUM 28-DAYS CHARACTERISTIC STRENGTH ON 150mm CUBES AS FOLLOWS:-",
            "tab_x": nx0 + 132.0,
            "tab_rows": [
                ("PRECAST PSC GIRDER", "- 50 MPa"),
                ("RCC CAST-IN-SITU DECK SLAB", "- 40 MPa"),
                ("ABUTMENT CAP, DIRT WALL & SHAFT", "- 35 MPa"),
                ("BORED PILE & PILE CAP" if is_pile else "OPEN / RAFT FOUNDATION", "- 35 MPa"),
                ("RCC SOLID RETURN WALL", "- 35 MPa"),
                ("RCC RETAINING WALL", "- 35 MPa"),
                ("RCC CRASH BARRIER", "- 40 MPa"),
                ("BEARING PEDESTAL & SEISMIC STOPPER", "- 40 MPa"),
                ("RCC APPROACH SLAB", "- 30 MPa"),
                ("LEVELLING COURSE UNDER APPROACH / FDN.", "- 15 MPa / 10 MPa"),
            ],
        },
        "REINFORCING BARS SHALL BE TMT HYSD BARS (GRADE Fe-550D / Fe-500D) CONFORMING TO IS:1786.",
        "PRESTRESSING STEEL SHALL BE LOW-RELAXATION HIGH-TENSILE STRANDS CONFORMING TO IS:14268.",
        "BACKFILL BEHIND ABUTMENT, RETURN WALLS, MEDIAN & WING WALLS SHALL CONFORM TO APPENDIX-8 OF IRC:78-2024 WITH GRANULAR DRAINAGE MATERIAL (C = 0, phi >= 35 deg, delta = 20 deg, gamma_d = 20 kN/m3).",
        "EXPOSURE CONDITION IS SEVERE AS PER TABLE 14.1 OF IRC:112-2020. MAXIMUM WATER/CEMENT RATIO, MINIMUM CEMENT CONTENT & DURABILITY SHALL CONFORM ACCORDINGLY.",
        {
            "head": "CLEAR COVER TO OUTERMOST REINFORCEMENT SHALL BE AS UNDER:-",
            "tab_x": nx0 + 132.0,
            "tab_rows": [
                ("a) SUPERSTRUCTURE (PSC GIRDER & DECK SLAB)", "- 45 mm"),
                ("b) FOUNDATION (OPEN / PILE CAP / PILES)", "- 75 mm"),
                ("c) SUBSTRUCTURE: i) EARTH FACE", "- 75 mm"),
                ("                 ii) NON EARTH FACE", "- 50 mm"),
            ],
        },
        f"{int(round(wc))}mm THK. WEARING COURSE COMPRISING 25mm THK. MASTIC ASPHALT OVERLAID WITH 40mm THK. BITUMINOUS CONCRETE AS PER SECTION 2702 OF MoRTH SPECIFICATIONS.",
        "SPHERICAL BEARINGS SHALL BE PROVIDED AS PER IRC:83-2018 (PART IV) / POT-PTFE BEARINGS AS PER PART III.",
        "STRIP-SEAL EXPANSION JOINTS SHALL BE PROVIDED AS PER IRC:SP:69 & MoRTH SECTION 2600.",
        "DRAINAGE SPOUTS SHALL BE PROVIDED AT 5000mm C/C ALONG BOTH KERB EDGES AS PER MoRTH SECTION 2705.",
        "100mm DIA STAGGERED WEEP HOLES @ 1000mm C/C (SLOPE 1V:20H) WITH 600mm THK. GRANULAR FILTER MEDIA BEHIND ABUTMENT & RETURN WALLS SHALL CONFORM TO MoRTH SECTION 2706.",
        "WATER USED IN CONCRETING & CURING SHALL CONFORM TO CLAUSE 18.4.5 OF IRC:112-2020.",
        f"THE {int(round(ej_gap))}mm EXPANSION GAP SHOWN IS TENTATIVE AND SHALL BE VERIFIED WITH FINAL BEARING & EXPANSION JOINT DESIGN BEFORE EXECUTION.",
        "THE BRIDGE IS DESIGNED FOR SEISMIC ZONE-IV AS PER IRC:6 / IRC:SP:114.",
        "THIS DRAWING SHALL BE READ IN CONJUNCTION WITH RELEVANT HIGHWAY PLAN, PROFILE, HYDRAULIC & GEOTECHNICAL REPORTS.",
        "ALL LEVELS, F.R.L., CAMBER & SUPERELEVATION SHALL BE VERIFIED AT SITE WITH APPROVED HIGHWAY PLAN & PROFILE DRAWINGS PRIOR TO CONSTRUCTION.",
        "THE FOUNDING LEVELS SHOWN ON THIS GAD ARE TENTATIVE AND SUBJECT TO MODIFICATION AT SITE AS PER ACTUAL GEOTECHNICAL STRATA ENCOUNTERED.",
    ]
    if is_pile:
        structured_notes.append("INITIAL & ROUTINE VERTICAL / LATERAL PILE LOAD TESTS SHALL BE CARRIED OUT ON TEST PILES AS PER IRC:78 & IS:2911 (PART 4) PRIOR TO WORKING PILES.")
    else:
        structured_notes.append(f"SAFE BEARING CAPACITY (SBC >= {sbc_val:.0f} t/m2) AT PROPOSED FOUNDING LEVEL SHALL BE VERIFIED AT SITE BY GEOTECHNICAL ENGINEER PRIOR TO POURING LEVELLING COURSE.")
    if n_spans > 1:
        structured_notes.append("FOR INSPECTION PLATFORM / ACCESS LADDER DETAILS AT INTERIOR PIER LOCATIONS, REFER TO MISCELLANEOUS DETAIL DRAWINGS.")

    cur_y = ny_top - 6.8
    h_note = 2.25
    step_ln = 3.85
    for idx, item in enumerate(structured_notes, start=1):
        sheet.paper_text(nx0, cur_y, f"{idx}.", h_mm=h_note, layer="TEXT_BOLD", align="TL")
        if isinstance(item, dict):
            head_lns = _wrap_note_lines(item["head"], max_chars=84)
            for li, w_ln in enumerate(head_lns):
                sheet.paper_text(nx0 + 7.5, cur_y - li * step_ln, w_ln, h_mm=h_note, align="TL")
            cur_y -= len(head_lns) * step_ln + 0.6
            tx_col = float(item["tab_x"])
            for k_row, v_row in item["tab_rows"]:
                sheet.paper_text(nx0 + 13.5, cur_y, k_row, h_mm=h_note, align="TL")
                sheet.paper_text(tx_col, cur_y, v_row, h_mm=h_note, layer="TEXT_BOLD", align="TL")
                cur_y -= step_ln
            cur_y -= 1.4
        else:
            wrapped = _wrap_note_lines(str(item), max_chars=84)
            for li, w_ln in enumerate(wrapped):
                sheet.paper_text(nx0 + 7.5, cur_y - li * step_ln, w_ln, h_mm=h_note, align="TL")
            cur_y -= len(wrapped) * step_ln + 1.55

    # =========================================================================
    # VIEW 4: FULL-WIDTH CONSULTANT TITLEBLOCK
    # =========================================================================
    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = str(tb.get("drg_no_sh2") or "AIC-PSC-GAD-02")
    sp_tag = f"{n_spans}x{spans[0]/1000.0:.1f}m" if len(set(spans)) == 1 else "+".join(f"{s/1000.0:.1f}" for s in spans) + "m"
    fnd_tag = "PILE FDN." if is_pile else "OPEN FDN."
    tb["sheet_title"] = f"GENERAL ARRANGEMENT DRAWING (SH-2 OF 2)\nSECTION 1-1, DETAIL-'A' & NOTES ({fnd_tag})\n(SPAN {sp_tag})"
    sheet.draw_consultant_frame_and_titleblock(tb)

    res = sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)
    res["foundation_type"] = "bored_pile" if is_pile else "open_raft"
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized PSC I-Girder GAD Sheet 02 Generator (.dxf + .lsp + 350 DPI PDF/PNG)")
    ap.add_argument("--out-dir", required=True, help="Output directory for generated sheet files")
    ap.add_argument("--params-json", default="", help="Optional JSON file overriding DEFAULT_PARAMS")
    ap.add_argument("--foundation", default="", choices=["", "open_raft", "bored_pile"], help="Dynamic foundation override")
    ap.add_argument("--stem", default="02_PSC_IGirder_GAD_SH02_Section11_DetailA_Notes")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()

    ov: dict[str, Any] = {}
    if args.params_json.strip():
        ov = json.loads(Path(args.params_json).read_text(encoding="utf-8"))
    if args.foundation:
        ov["foundation_type"] = args.foundation

    res = build_psc_igirder_gad_sh02(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
