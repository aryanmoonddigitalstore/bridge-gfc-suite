# -*- coding: utf-8 -*-
"""Standardized Sheet Template: PSC I-Girder Bridge — Superstructure Sheet 05 (`K-293` / `K-295` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_psc_igirder_sup_sh05_superstructure_dimensions_sh01_transverse_secs_and_plan.py`
  - Bridge Type : Precast Post-Tensioned PSC I-Girder Bridge (`PSCI`)
  - Sheet Role  : Superstructure Sheet 05 of 10 — Composite Superstructure Dimensional Details SH-1 (Dedicated Internal Long. Section 1-1 w/o Crash Barrier & w/ 400mm End-XG + Unified `1800+2000` Flare, Framing Plan w/ ALL 8 Hatched Seismic Stoppers + Double-Outlined Pedestals + Flared Girder Webs + Detailed Catchment Spouts + Full Cut Flags, Collision-Free Solid-WC Section A-A & Boxed Notes w/ Inline Vector Jack Icon)
  - Reference   : `05_DIMENSION_DETAIL_OF_SUPERSTRUCTURE_SH-1` (`28/28` HD sub-crops audited, `K-299` 1-to-1 upgraded!)
"""
from __future__ import annotations

import argparse
import json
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


def build_psc_igirder_sup_sh05(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "05_PSC_IGirder_SUP_SH05_Superstructure_Dimensions_SH01_Elev_Plan_SecAA",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized PSC I-Girder Superstructure Sheet 05 (Composite Superstructure Dimensions SH-1)."""
    P = _deep_merge(DEFAULT_PARAMS, params)
    spans = [float(s) for s in (P.get("spans_exp_mm") or [45000.0])]
    L_exp = spans[0]
    e_brg = float(P["e_brg_abut_mm"])
    ej_gap = float(P["ej_gap_mm"])
    W = float(P["deck_width_mm"])
    CW = float(P["carriageway_mm"])
    nG = max(2, int(P["n_girders"]))
    sp_g = float(P["girder_spacing_mm"])
    d_gir = float(P["d_girder_mm"])
    ds = float(P["deck_slab_mm"])
    wc = float(P["wearing_coat_mm"])
    spout_sp = float(P["spout_spacing_mm"])
    gp = P["girder_profile"]
    tf_w, tf_h, th_h = float(gp["top_fl_w"]), float(gp["top_fl_h"]), float(gp["top_haunch_h"])
    web_w, bh_h, bf_h, eb_w = float(gp["web_w"]), float(gp["bot_haunch_h"]), float(gp["bot_fl_h"]), float(gp["end_block_w"])

    # Unified end-block + flare lengths across SH-05 & SH-06 (`1800mm` from CL Brg + `2000mm` flare = `3800mm`!)
    x_g_l = e_brg - 500.0          # 250 mm (girder end set back 500mm from CL Brg!)
    x_g_r = L_exp - e_brg + 500.0  # L_exp - 250 mm
    xl_eb = e_brg + 1800.0
    xl_fl = xl_eb + 2000.0
    xr_eb = L_exp - e_brg - 1800.0
    xr_fl = xr_eb - 2000.0
    xm = 0.5 * L_exp

    sheet = ConsultantSheet(sheet_id="PSC_IGIRDER_SUP_SH05", paper="A1", base_scale=75.0)

    # =========================================================================
    # VIEW 1: SECTION 1-1 (DEDICATED INTERNAL LONGITUDINAL SECTION — NO EXTERIOR CRASH BARRIER!, 1:75)
    # =========================================================================
    v_el = sheet.add_viewport(
        "Section_1_1_Superstructure_Elevation",
        origin_paper_mm=(105.0, 472.0),
        view_scale=75.0,
        crop_box_paper_mm=(14.0, 412.0, 825.0, 582.0),
    )
    y_dk_t = d_gir + ds
    y_frl = y_dk_t + wc
    half_ej = 0.5 * ej_gap

    # 1) Deck slab (`half_ej .. L_exp - half_ej`) + wearing coat + ONE 200x200 `[X]` recess strictly on span side at A1 & A2!
    v_el.poly([
        (half_ej, d_gir), (L_exp - half_ej, d_gir), (L_exp - half_ej, y_frl - 200.0),
        (L_exp - half_ej - 200.0, y_frl - 200.0), (L_exp - half_ej - 200.0, y_dk_t),
        (half_ej + 200.0, y_dk_t), (half_ej + 200.0, y_frl - 200.0), (half_ej, y_frl - 200.0),
    ], closed=True, layer="CONC_CUT")
    v_el.rect(half_ej + 200.0, y_dk_t, L_exp - ej_gap - 400.0, wc, layer="CONC_FINE")
    for x_bx in (half_ej, L_exp - half_ej - 200.0):
        v_el.rect(x_bx, y_frl - 200.0, 200.0, 200.0, layer="CONC_EDGE")
        v_el.seg(x_bx, y_frl - 200.0, x_bx + 200.0, y_frl, layer="CONC_FINE")
        v_el.seg(x_bx, y_frl, x_bx + 200.0, y_frl - 200.0, layer="CONC_FINE")
    # 40mm exp. joint gap ticks (`±20mm`) at both ends
    v_el.dim_h(-half_ej, half_ej, y_frl + 550.0, y_frl, outboard_side="L", suffix="EXP. JOINT")
    v_el.dim_h(L_exp - half_ej, L_exp + half_ej, y_frl + 550.0, y_frl, outboard_side="R", suffix="EXP. JOINT")

    # 2) Precast PSC Girder (`x_g_l .. x_g_r`) + Top-Flange double line + Straight `bf_h` bottom flange + 9 progressive flare shading lines!
    v_el.rect(x_g_l, 0.0, x_g_r - x_g_l, d_gir, layer="CONC_CUT")
    v_el.seg(x_g_l, d_gir - tf_h, x_g_r, d_gir - tf_h, layer="CONC_FINE")
    v_el.seg(x_g_l, bf_h, x_g_r, bf_h, layer="CONC_FINE")
    # Trim midspan flange lines cleanly at `300mm` Intermediate Cross Girder (`y=bf_h`)
    v_el.seg(xl_fl, d_gir - tf_h - th_h, xm - 150.0, d_gir - tf_h - th_h, layer="CONC_FINE")
    v_el.seg(xm + 150.0, d_gir - tf_h - th_h, xr_fl, d_gir - tf_h - th_h, layer="CONC_FINE")
    v_el.seg(xl_fl, bf_h + bh_h, xm - 150.0, bf_h + bh_h, layer="CONC_FINE")
    v_el.seg(xm + 150.0, bf_h + bh_h, xr_fl, bf_h + bh_h, layer="CONC_FINE")
    for s_eb, s_fl in ((xl_eb, xl_fl), (xr_eb, xr_fl)):
        v_el.seg(s_eb, 0.0, s_eb, d_gir - tf_h, layer="CONC_FINE")
        v_el.seg(s_eb, d_gir - tf_h, s_fl, d_gir - tf_h - th_h, layer="CONC_FINE")
        v_el.seg(s_eb, bf_h, s_fl, bf_h + bh_h, layer="CONC_FINE")
        for kf in range(1, 10):
            u = (kf / 10.0) ** 1.35
            xf = s_eb + u * (s_fl - s_eb)
            v_el.seg(xf, bf_h + u * bh_h, xf, (d_gir - tf_h) - u * th_h, layer="CONC_FINE")

    # 3) Monolithic 400mm End Cross Girders + 300mm Intermediate Cross Girder (down to y=bf_h) + explicit `400`/`300` dims!
    for xb in (e_brg, L_exp - e_brg):
        v_el.rect(xb - 200.0, bf_h, 400.0, d_gir - bf_h, layer="CONC_EDGE")
        v_el.dim_h(xb - 200.0, xb + 200.0, 0.55 * d_gir, 0.55 * d_gir)
        v_el.spherical_bearing_icon(xb, -145.0, 145.0, w_brg=560.0)
    v_el.rect(xm - 150.0, bf_h, 300.0, d_gir - bf_h, layer="CONC_EDGE")
    v_el.dim_h(xm - 150.0, xm + 150.0, 0.58 * d_gir, 0.58 * d_gir)

    # 4) Centerlines, A1/A2 Bubbles, Axis Pointers & Callouts
    v_el.oval_grid_bubble(0.0, y_frl + 3600.0, "A1")
    v_el.oval_grid_bubble(L_exp, y_frl + 3600.0, "A2")
    v_el.centerline(0.0, -400.0, 0.0, y_frl + 3180.0)
    v_el.centerline(L_exp, -400.0, L_exp, y_frl + 3180.0)
    v_el.centerline(e_brg, -400.0, e_brg, y_frl + 2250.0)
    v_el.centerline(L_exp - e_brg, -400.0, L_exp - e_brg, y_frl + 2250.0)
    v_el.axis_pointer(0.0, y_frl + 2650.0, "OF EXP. JOINT", side="R", len_paper=6.0, cl_symbol=True)
    v_el.axis_pointer(L_exp, y_frl + 2650.0, "OF EXP. JOINT", side="L", len_paper=6.0, cl_symbol=True)
    v_el.axis_pointer(e_brg, y_frl + 1500.0, "OF BRG.", side="R", len_paper=5.5, cl_symbol=True)
    v_el.axis_pointer(L_exp - e_brg, y_frl + 1500.0, "OF BRG.", side="L", len_paper=5.5, cl_symbol=True)

    v_el.dim_h(0.0, L_exp, y_frl + 2200.0, y_frl, suffix="C/C OF EXP. GAP")
    v_el.dim_h(0.0, e_brg, y_frl + 1250.0, y_frl, outboard_side="L")
    v_el.dim_h(e_brg, L_exp - e_brg, y_frl + 1250.0, y_frl, suffix="C/C OF BRG.")
    v_el.dim_h(L_exp - e_brg, L_exp, y_frl + 1250.0, y_frl, outboard_side="R")
    v_el.text(0.28 * L_exp, 0.50 * d_gir, "PRE CAST PSC", h_paper=1.95, align="BC")
    v_el.text(0.28 * L_exp, 0.36 * d_gir, "LONGITUDINAL GIRDER", h_paper=1.95, align="TC")
    v_el.leader(xm + 150.0, 0.35 * d_gir, xm + 1800.0, -560.0, ["INTERMEDIATE CROSS", "GIRDER (300 THK.)"], side="R")
    v_el.view_title(0.5 * L_exp, -1250.0, "SECTION 1-1", "(SCALE 1:75)", title_h_paper=2.8)

    # =========================================================================
    # VIEW 2: COMPOSITE SUPERSTRUCTURE FRAMING PLAN (ALL 8 Seismic Stoppers, Flared Webs, Catchment Spouts, 1:75)
    # =========================================================================
    v_pl = sheet.add_viewport(
        "Plan_of_Composite_Superstructure",
        origin_paper_mm=(105.0, 290.0),
        view_scale=75.0,
        crop_box_paper_mm=(14.0, 195.0, 825.0, 408.0),
    )
    v_pl.oval_grid_bubble(0.0, 0.5 * W + 3800.0, "A1")
    v_pl.oval_grid_bubble(L_exp, 0.5 * W + 3800.0, "A2")
    v_pl.centerline(0.0, -0.5 * W - 650.0, 0.0, 0.5 * W + 3380.0)
    v_pl.centerline(L_exp, -0.5 * W - 650.0, L_exp, 0.5 * W + 3380.0)
    v_pl.centerline(e_brg, -0.5 * W - 500.0, e_brg, 0.5 * W + 2150.0)
    v_pl.centerline(L_exp - e_brg, -0.5 * W - 500.0, L_exp - e_brg, 0.5 * W + 2150.0)
    v_pl.axis_pointer(0.0, 0.5 * W + 2900.0, "OF EXP. JOINT", side="R", len_paper=6.0, cl_symbol=True)
    v_pl.axis_pointer(L_exp, 0.5 * W + 2900.0, "OF EXP. JOINT", side="L", len_paper=6.0, cl_symbol=True)
    v_pl.axis_pointer(e_brg, 0.5 * W + 1500.0, "OF BRG.", side="R", len_paper=5.5, cl_symbol=True)
    v_pl.axis_pointer(L_exp - e_brg, 0.5 * W + 1500.0, "OF BRG.", side="L", len_paper=5.5, cl_symbol=True)

    # Deck outline + crash barrier lines + solid abutment-cap face step lines (`~1500mm` from ends)
    v_pl.rect(half_ej, -0.5 * W, L_exp - ej_gap, W, layer="CONC_CUT")
    for sgn in (-1.0, 1.0):
        v_pl.seg(half_ej, sgn * 0.5 * CW, L_exp - half_ej, sgn * 0.5 * CW, layer="CONC_EDGE")
    v_pl.seg(1500.0, -0.5 * W, 1500.0, 0.5 * W, layer="CONC_FINE")
    v_pl.seg(L_exp - 1500.0, -0.5 * W, L_exp - 1500.0, 0.5 * W, layer="CONC_FINE")

    g_ys = [-0.5 * (nG - 1) * sp_g + i * sp_g for i in range(nG)]
    for gy in g_ys:
        v_pl.centerline(half_ej, gy, L_exp + 2400.0, gy)
        v_pl.text(L_exp + 2550.0, gy, "C/L OF GIRDER / BEARING", h_paper=1.65, align="ML")
        # Connected girder web + diagonal flare taper (`e_brg+3800` out to `e_brg+1800` at `±0.5*eb_w`) to closed girder ends (`±500` from CL Brg) + double-line hidden top flanges!
        for sgn in (-1.0, 1.0):
            v_pl.seg(x_g_l, gy + sgn * 0.5 * tf_w, x_g_r, gy + sgn * 0.5 * tf_w, layer="CONC_HIDDEN")
            v_pl.poly([
                (x_g_l, gy + sgn * 0.5 * eb_w), (xl_eb, gy + sgn * 0.5 * eb_w),
                (xl_fl, gy + sgn * 0.5 * web_w), (xr_fl, gy + sgn * 0.5 * web_w),
                (xr_eb, gy + sgn * 0.5 * eb_w), (x_g_r, gy + sgn * 0.5 * eb_w),
            ], closed=False, layer="CONC_HIDDEN")
        v_pl.seg(x_g_l, gy - 0.5 * tf_w, x_g_l, gy + 0.5 * tf_w, layer="CONC_HIDDEN")
        v_pl.seg(x_g_r, gy - 0.5 * tf_w, x_g_r, gy + 0.5 * tf_w, layer="CONC_HIDDEN")
        # Double-outlined `900x900` concrete bearing pedestals + inner hatched `600x600` spherical bearing pads!
        for xb in (e_brg, L_exp - e_brg):
            v_pl.rect(xb - 450.0, gy - 450.0, 900.0, 900.0, layer="CONC_EDGE")
            b_pad = [(xb - 300.0, gy - 300.0), (xb + 300.0, gy - 300.0), (xb + 300.0, gy + 300.0), (xb - 300.0, gy + 300.0)]
            v_pl.poly(b_pad, closed=True, layer="CONC_FINE")
            v_pl.ansi31_hatch_poly(b_pad, pitch_paper=1.1)

    # ALL 8 DENSELY CROSS-HATCHED SEISMIC STOPPER BLOCKS (2 outer transverse on CL Brg + 2 inner longitudinal on CL Jack at BOTH A1 & A2!)
    for end_i, xb in enumerate((e_brg, L_exp - e_brg)):
        dir_in = 1.0 if end_i == 0 else -1.0
        # 2 Outer Transverse Stoppers outside outer girders on x = xb
        for sgn_y in (-1.0, 1.0):
            ys_tr = g_ys[-1 if sgn_y > 0 else 0] + sgn_y * 780.0
            st_poly = [(xb - 280.0, ys_tr - 220.0), (xb + 280.0, ys_tr - 220.0), (xb + 280.0, ys_tr + 220.0), (xb - 280.0, ys_tr + 220.0)]
            v_pl.poly(st_poly, closed=True, layer="CONC_CUT")
            v_pl.ansi31_hatch_poly(st_poly, pitch_paper=0.85, angle_deg=45.0)
            v_pl.ansi31_hatch_poly(st_poly, pitch_paper=0.85, angle_deg=-45.0)
        # 2 Inner Longitudinal Stoppers on CL of Jack between deck end & end cross girder
        for i in range(len(g_ys) - 1):
            jy = 0.5 * (g_ys[i] + g_ys[i + 1])
            xs_lg = xb - dir_in * 420.0
            lg_poly = [(xs_lg - 160.0, jy - 260.0), (xs_lg + 160.0, jy - 260.0), (xs_lg + 160.0, jy + 260.0), (xs_lg - 160.0, jy + 260.0)]
            v_pl.poly(lg_poly, closed=True, layer="CONC_CUT")
            v_pl.ansi31_hatch_poly(lg_poly, pitch_paper=0.85, angle_deg=45.0)
            v_pl.ansi31_hatch_poly(lg_poly, pitch_paper=0.85, angle_deg=-45.0)

    # End Cross Girders (`400 mm` trimmed between girder web faces) + Int. Cross Girder (`300 mm`) + Jack icons at BOTH A1 & A2!
    for xb in (e_brg, L_exp - e_brg):
        for i in range(len(g_ys) - 1):
            v_pl.rect(xb - 200.0, g_ys[i] + 0.5 * eb_w, 400.0, (g_ys[i + 1] - g_ys[i]) - eb_w, layer="CONC_HIDDEN")
            jy = 0.5 * (g_ys[i] + g_ys[i + 1])
            v_pl.circle(xb, jy, 190.0, layer="CONC_EDGE")
            v_pl.seg(xb - 135.0, jy - 135.0, xb + 135.0, jy + 135.0, layer="CONC_EDGE")
            v_pl.seg(xb - 135.0, jy + 135.0, xb + 135.0, jy - 135.0, layer="CONC_EDGE")
            if xb == e_brg:
                v_pl.leader(xb, jy, xb + 1500.0, jy, "C/L OF JACK", side="R", shoulder_paper=2.5)
            else:
                v_pl.leader(xb, jy, xb - 1500.0, jy, "C/L OF JACK", side="L", shoulder_paper=2.5)
    for i in range(len(g_ys) - 1):
        v_pl.rect(xm - 150.0, g_ys[i] + 0.5 * web_w, 300.0, (g_ys[i + 1] - g_ys[i]) - web_w, layer="CONC_HIDDEN")

    # Detailed Drainage Spouts (`@5000 TYP.`: catchment hopper + kerbside grating + inner circular pipe bore!)
    spxs: list[float] = []
    xc_s = 5000.0
    while xc_s <= L_exp - 4500.0:
        spxs.append(xc_s)
        for sgn in (-1.0, 1.0):
            ys_c = sgn * (0.5 * CW - 200.0)
            v_pl.rect(xc_s - 200.0, ys_c - 200.0, 400.0, 400.0, layer="CONC_EDGE")
            v_pl.rect(xc_s - 135.0, ys_c - 135.0, 270.0, 270.0, layer="CONC_FINE")
            v_pl.circle(xc_s, ys_c, 65.0, layer="CONC_FINE")
            v_pl.seg(xc_s - 200.0, ys_c - 200.0, xc_s - 135.0, ys_c - 135.0, layer="HATCH_FINE")
            v_pl.seg(xc_s + 200.0, ys_c + 200.0, xc_s + 135.0, ys_c + 135.0, layer="HATCH_FINE")
        xc_s += spout_sp
    if len(spxs) >= 2:
        v_pl.dim_h(spxs[0], spxs[1], -0.5 * W - 650.0, -0.5 * CW + 200.0, suffix="(TYP.)")

    # Left `450 | 7500 CARRIAGEWAY | 450` chained inside `8400 DECK WIDTH` + Callouts + Bold Section Cut Flags (`1`, `A`, `3`, `2`)!
    v_pl.dim_h(0.0, L_exp, 0.5 * W + 2450.0, 0.5 * W, suffix="EXP. JOINT TO EXP. JOINT")
    v_pl.dim_v(-1950.0, -0.5 * W, 0.5 * W, half_ej, suffix="DECK WIDTH", short_outboard=False)
    v_pl.dim_v(-1050.0, -0.5 * W, -0.5 * CW, half_ej, short_outboard=True)
    v_pl.dim_v(-1050.0, -0.5 * CW, 0.5 * CW, half_ej, suffix="CARRIAGEWAY", short_outboard=False)
    v_pl.dim_v(-1050.0, 0.5 * CW, 0.5 * W, half_ej, short_outboard=True)
    for i in range(len(g_ys) - 1):
        v_pl.dim_v(L_exp + 950.0, g_ys[i], g_ys[i + 1], L_exp - half_ej)
    # Section `1-1` cut arrows on y=0 + Section `A-A` straddling A2 exp. joint + Enlarged `3` & `2` cut flags!
    v_pl.section_cut_arrow(-350.0, 0.0, "1", dir_dx=0.0, dir_dy=1.0, scale_mult=1.25)
    v_pl.section_cut_arrow(L_exp + 350.0, 0.0, "1", dir_dx=0.0, dir_dy=1.0, scale_mult=1.25)
    v_pl.section_cut_arrow(L_exp - 1500.0, 0.5 * W + 950.0, "A", dir_dx=0.0, dir_dy=-1.0, scale_mult=1.15)
    v_pl.section_cut_arrow(L_exp + 350.0, 0.5 * W + 950.0, "A", dir_dx=0.0, dir_dy=-1.0, scale_mult=1.15)
    for xc_cut, lbl_cut in ((xm - 1600.0, "3"), (0.72 * L_exp, "2")):
        v_pl.section_cut_arrow(xc_cut, 0.5 * W + 1150.0, lbl_cut, dir_dx=1.0, dir_dy=0.0, scale_mult=1.25)
        v_pl.section_cut_arrow(xc_cut, -0.5 * W - 1150.0, lbl_cut, dir_dx=1.0, dir_dy=0.0, scale_mult=1.25)

    # Multi-dot girder callout, crash barrier top & bottom, cast-in-situ int. cross girder!
    v_pl.leader(0.35 * L_exp, 0.5 * W - 225.0, 0.35 * L_exp + 1800.0, 0.5 * W + 1150.0, "CRASH BARRIER", side="R")
    v_pl.leader(0.35 * L_exp, -0.5 * W + 225.0, 0.35 * L_exp + 1800.0, -0.5 * W - 1050.0, "CRASH BARRIER", side="R")
    v_pl.leader(xm, 1500.0, xm + 2200.0, 0.5 * W + 1200.0, ["CAST IN SITU RCC", "INTERMEDIATE CROSS GIRDER"], side="R")
    for gy_d in g_ys:
        v_pl.rebar_dot(0.62 * L_exp, gy_d, 95.0)
    v_pl.seg(0.62 * L_exp, g_ys[0], 0.62 * L_exp, 0.5 * W + 1050.0, layer="LEADERS")
    v_pl.leader(0.62 * L_exp, 0.5 * W + 1050.0, 0.62 * L_exp + 1400.0, 0.5 * W + 1050.0, ["PRE CAST PSC", "LONGITUDINAL GIRDER"], side="R")
    v_pl.view_title(0.5 * L_exp, -0.5 * W - 2200.0, "PLAN", "(SCALE 1:75)", title_h_paper=2.9)

    # =========================================================================
    # VIEW 3: ENLARGED SECTION A-A (Solid-Black Wearing Coat, Closed 200x200 [X] Flush w/ WC, Collision-Free `370`!) & BOXED NOTES
    # =========================================================================
    v_aa = sheet.add_viewport(
        "Section_A_A_Thickened_Deck_End_Lip",
        origin_paper_mm=(168.0, 128.0),
        view_scale=25.0,
        crop_box_paper_mm=(14.0, 46.0, 425.0, 192.0),
    )
    x_lip = -half_ej
    v_aa.centerline(0.0, -700.0, 0.0, 560.0)
    v_aa.text(0.0, 600.0, "C/L OF EXP. JOINT", h_paper=2.0, align="BC")
    # Solid-filled black 65mm Wearing Coat (`y = 0 .. +wc`) + Closed 200x200 `[X]` recess flush w/ top of wearing coat!
    v_aa.filled_poly([(-2400.0, 0.0), (x_lip - 200.0, 0.0), (x_lip - 200.0, wc), (-2400.0, wc)], layer="ANNO_FILL")
    v_aa.rect(x_lip - 200.0, wc - 200.0, 200.0, 200.0, layer="CONC_EDGE")
    v_aa.seg(x_lip - 200.0, wc - 200.0, x_lip, wc, layer="CONC_FINE")
    v_aa.seg(x_lip - 200.0, wc, x_lip, wc - 200.0, layer="CONC_FINE")
    v_aa.poly([
        (-2400.0, 0.0), (x_lip - 200.0, 0.0), (x_lip - 200.0, wc - 200.0), (x_lip, wc - 200.0),
        (x_lip, -ds - 150.0), (-550.0, -ds - 150.0), (-950.0, -ds), (-2400.0, -ds),
    ], closed=False, layer="CONC_CUT")
    v_aa.zig_zag_break(-2400.0, -ds - 120.0, -2400.0, wc + 120.0)

    # Collision-free `370` dim on right (x=280) + `200x200 RECESS` routed UP-RIGHT cleanly above `370` + `40mm EXP. JOINT`!
    v_aa.dim_h(-half_ej, half_ej, 340.0, wc, outboard_side="R", suffix="EXP. JOINT")
    v_aa.dim_h(-950.0, -550.0, -ds - 360.0, -ds - 150.0)
    v_aa.dim_h(-550.0, x_lip, -ds - 360.0, -ds - 150.0)
    v_aa.dim_v(280.0, -ds - 150.0, 0.0, x_lip)
    v_aa.leader(-1650.0, 0.5 * wc, -1900.0, 340.0, f"{int(wc)}mm THICK WEARING COAT", side="L")
    v_aa.leader(-1450.0, -0.5 * ds, -1900.0, -ds - 320.0, f"{int(ds)}mm RCC CAST-IN-SITU DECK SLAB", side="L")
    v_aa.leader(x_lip - 100.0, wc - 100.0, 520.0, 140.0, ["200x200 RECESS FOR", "STRIP-SEAL EXP. JOINT"], side="R")
    v_aa.view_title(-1100.0, -ds - 740.0, "SECTION A-A", "(SCALE 1:25)", title_h_paper=2.65)

    # Boxed NOTES:- frame with inline vector jack circle-cross symbol!
    notes_sup05 = [
        "ALL DIMENSIONS ARE IN MILLIMETERS UNLESS OTHERWISE MENTIONED. DO NOT SCALE DIMENSIONS.",
        "CIRCLED CROSS SYMBOL (X) IN PLAN INDICATES HYDRAULIC JACKING PAD LOCATION ON C/L OF BEARING MIDWAY BETWEEN GIRDERS.",
        "CONCRETE GRADES: PRECAST PSC GIRDER = M50; CAST-IN-SITU DECK SLAB, END/INTERMEDIATE CROSS GIRDERS & CRASH BARRIER = M40.",
        "DECK SLAB THICKENS BY 150mm AT EXPANSION JOINT ENDS WITH 400mm HAUNCH TAPER (150/400 = 1:2.67) & 200x200 RECESS.",
    ]
    nx_b, ny_t, nw_b = 448.0, 174.0, 374.0
    yb_nb = sheet.draw_notes_block(nx_b + 5.0, ny_t - 4.0, notes_sup05, max_chars=82, line_step_mm=4.1, h_txt=1.82)
    sheet.paper_rect(nx_b, min(yb_nb - 4.0, 62.0), nw_b, ny_t - min(yb_nb - 4.0, 62.0), layer="CONC_CUT")
    # Vector jack symbol legend line inside bottom of notes box
    yj_leg = min(yb_nb - 1.0, 74.0)
    sheet.paper_circle(nx_b + 12.0, yj_leg, 2.0, layer="CONC_EDGE")
    sheet.paper_poly([(nx_b + 10.6, yj_leg - 1.4), (nx_b + 13.4, yj_leg + 1.4)], closed=False, layer="CONC_EDGE")
    sheet.paper_poly([(nx_b + 10.6, yj_leg + 1.4), (nx_b + 13.4, yj_leg - 1.4)], closed=False, layer="CONC_EDGE")
    sheet.paper_text(nx_b + 18.0, yj_leg, "= LOCATION OF HYDRAULIC JACK FOR BEARING REPLACEMENT (MIDWAY BETWEEN GIRDERS)", h_mm=1.68, layer="TEXT_BOLD", align="ML")

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-PSC-SUP-05"
    tb["sheet_title"] = f"DIMENSIONAL DETAILS OF SUPERSTRUCTURE (SH-1 OF 2)\nLONG. SECTION 1-1, FRAMING PLAN & SECTION A-A\n(SPAN 1x{L_exp/1000.0:.1f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized PSC I-Girder Superstructure Sheet 05 (Superstructure Dimensions SH-1)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="05_PSC_IGirder_SUP_SH05_Superstructure_Dimensions_SH01_Elev_Plan_SecAA")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_psc_igirder_sup_sh05(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
