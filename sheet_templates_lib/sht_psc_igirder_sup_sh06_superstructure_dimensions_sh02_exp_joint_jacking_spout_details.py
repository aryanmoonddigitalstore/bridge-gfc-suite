# -*- coding: utf-8 -*-
"""Standardized Sheet Template: PSC I-Girder Bridge — Superstructure Sheet 06 (`K-293` / `K-295` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_psc_igirder_sup_sh06_superstructure_dimensions_sh02_exp_joint_jacking_spout_details.py`
  - Bridge Type : Precast Post-Tensioned PSC I-Girder Bridge (`PSCI`)
  - Sheet Role  : Superstructure Sheet 06 of 10 — Composite Superstructure Dimensional Details SH-2 (Transverse Sections 1-1 w/ Flush Int-XG Soffit & Solid-Black Flare Shadows + 2-2 w/ 900x320 Bearing Pedestals & 1500 Jack Offset, Recessed Girder Detail "X" 1:50 w/ Concrete Pedestal & E-E Cut Arrows, Detail "E" 1:50 w/ Solid Flange Taper Bands & Herringbone Interface Hatch, Complete Notes)
  - Reference   : `06_DIMENSION_DETAIL_OF_SUPERSTRUCTURE_SH-2` (`37/37` HD sub-crops audited, `K-299` 1-to-1 upgraded!)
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


def _draw_transverse_superstructure_section(vp: Any, P: dict[str, Any], *, at_support: bool) -> None:
    W = float(P["deck_width_mm"])
    CW = float(P["carriageway_mm"])
    cb_h = float(P["crash_barrier_h_mm"])
    nG = max(2, int(P["n_girders"]))
    sp_g = float(P["girder_spacing_mm"])
    d_gir = float(P["d_girder_mm"])
    ds = float(P["deck_slab_mm"])
    wc = float(P["wearing_coat_mm"])
    camber = float(P["camber_pct"]) / 100.0
    gp = P["girder_profile"]
    tf_w, tf_h, th_h = float(gp["top_fl_w"]), float(gp["top_fl_h"]), float(gp["top_haunch_h"])
    web_w, bh_h, bf_h, bf_w, eb_w = float(gp["web_w"]), float(gp["bot_haunch_h"]), float(gp["bot_fl_h"]), float(gp["bot_fl_w"]), float(gp["end_block_w"])
    lip = round(0.5 * (tf_w - eb_w) * (th_h / max(1.0, 0.5 * (tf_w - web_w))), 1)

    def _yr(x: float) -> float:
        return -camber * min(abs(x), 0.5 * CW)

    ye = _yr(0.5 * CW)
    # Wearing coat + cambered cast-in-situ deck slab + SLOPE 2.5% arrows both sides
    vp.poly([(-0.5 * W, ye - wc - ds), (0.0, -wc - ds), (0.5 * W, ye - wc - ds), (0.5 * W, ye - wc), (0.0, -wc), (-0.5 * W, ye - wc)], closed=True, layer="CONC_CUT")
    vp.poly([(-0.5 * CW, ye), (0.0, 0.0), (0.5 * CW, ye)], closed=False, layer="CONC_FINE")
    for sgn in (-1.0, 1.0):
        vp.text(sgn * 1850.0, _yr(1850.0) + 190.0, f"SLOPE {P['camber_pct']:.1f}%", h_paper=1.65, align="BC")
        vp.seg(sgn * 1250.0, _yr(1250.0) + 110.0, sgn * 2450.0, _yr(2450.0) + 110.0, layer="DIM_ANNO")

    # NJ Crash Barriers + Downward Triangular Drip Beak + Detailed Drainage Spout (grating + sump + inclined 100mm GI pipe w/ 2 collar lugs & 45-deg cut!)
    for sgn in (-1.0, 1.0):
        xo, xi = sgn * 0.5 * W, sgn * 0.5 * CW
        yb = ye - wc
        vp.poly([(xo, yb), (xi, yb), (xi, yb + 75.0), (xi + sgn * 175.0, yb + 330.0), (xo - sgn * 175.0, yb + cb_h), (xo, yb + cb_h)], closed=True, layer="CONC_CUT")
        # Downward protruding triangular drip beak at outer cantilever soffit
        xd = xo - sgn * 120.0
        vp.poly([(xd - 35.0, ye - wc - ds), (xd, ye - wc - ds - 35.0), (xd + 35.0, ye - wc - ds)], closed=True, layer="CONC_EDGE")
        # Detailed Drainage Spout assembly
        vp.rect(xi - sgn * 160.0 if sgn > 0 else xi + 20.0, ye - 50.0, 140.0, 50.0, layer="CONC_EDGE")  # grating sump
        p_t1 = (xi - sgn * 50.0, ye - 50.0)
        p_t2 = (xi - sgn * 140.0, ye - 50.0)
        p_b1 = (xo - sgn * 190.0, ye - wc - ds - 340.0)
        p_b2 = (xo - sgn * 280.0, ye - wc - ds - 260.0)
        vp.poly([p_t1, p_t2, p_b2, p_b1], closed=True, layer="CONC_EDGE")
        # 2 collar lugs on inclined GI pipe
        for frac in (0.45, 0.72):
            cx_l = p_t1[0] + frac * (p_b1[0] - p_t1[0])
            cy_l = p_t1[1] + frac * (p_b1[1] - p_t1[1])
            vp.seg(cx_l - 65.0, cy_l + 30.0, cx_l + 45.0, cy_l - 30.0, layer="CONC_FINE")

    g_xs = [-0.5 * (nG - 1) * sp_g + i * sp_g for i in range(nG)]
    for gx in g_xs:
        yt = _yr(gx) - wc - ds
        yb = yt - d_gir
        if at_support:
            vp.poly([
                (gx - 0.5 * eb_w, yb), (gx + 0.5 * eb_w, yb), (gx + 0.5 * eb_w, yt - tf_h - lip),
                (gx + 0.5 * tf_w, yt - tf_h), (gx + 0.5 * tf_w, yt), (gx - 0.5 * tf_w, yt),
                (gx - 0.5 * tf_w, yt - tf_h), (gx - 0.5 * eb_w, yt - tf_h - lip),
            ], closed=True, layer="CONC_CUT")
            vp.spherical_bearing_icon(gx, yb - 135.0, 135.0, w_brg=560.0)
            # Concrete Bearing Pedestal `900x320` directly beneath bearing (NO floating bearings!)
            vp.rect(gx - 450.0, yb - 135.0 - 320.0, 900.0, 320.0, layer="CONC_CUT")
        else:
            # Solid-black rear end-block flare shadows flanking BOTH sides of all 3 girder webs!
            for sgn_f in (-1.0, 1.0):
                vp.filled_poly([
                    (gx + sgn_f * 0.5 * web_w, yb + bf_h + bh_h),
                    (gx + sgn_f * 0.5 * eb_w, yb + bf_h),
                    (gx + sgn_f * 0.5 * eb_w, yt - tf_h - lip),
                    (gx + sgn_f * 0.5 * web_w, yt - tf_h - th_h),
                ], layer="ANNO_FILL")
            vp.poly([
                (gx - 0.5 * bf_w, yb), (gx + 0.5 * bf_w, yb), (gx + 0.5 * bf_w, yb + bf_h),
                (gx + 0.5 * web_w, yb + bf_h + bh_h), (gx + 0.5 * web_w, yt - tf_h - th_h),
                (gx + 0.5 * tf_w, yt - tf_h), (gx + 0.5 * tf_w, yt), (gx - 0.5 * tf_w, yt),
                (gx - 0.5 * tf_w, yt - tf_h), (gx - 0.5 * web_w, yt - tf_h - th_h),
                (gx - 0.5 * web_w, yb + bf_h + bh_h), (gx - 0.5 * bf_w, yb + bf_h),
            ], closed=True, layer="CONC_CUT")
        y_cl_b = yb - (620.0 if at_support else 460.0)
        vp.centerline(gx, y_cl_b, gx, yt + 120.0)
        vp.text(gx, y_cl_b - 60.0, "C/L OF LONG. GIRDER", h_paper=1.42, align="TC")

    # Cross Girder Soffit Line: Flush at `y = yb + bf_h` (NO 300mm air gap on Sec 1-1!) + Jack Arrows & `1500 (TYP.)` (Sec 2-2)
    for i in range(len(g_xs) - 1):
        y1 = (_yr(g_xs[i]) - wc - ds - d_gir) + bf_h
        y2 = (_yr(g_xs[i + 1]) - wc - ds - d_gir) + bf_h
        w_half = 0.5 * (eb_w if at_support else bf_w)
        vp.seg(g_xs[i] + w_half, y1, g_xs[i + 1] - w_half, y2, layer="CONC_EDGE")
        if at_support:
            jx = 0.5 * (g_xs[i] + g_xs[i + 1])
            jy = 0.5 * (y1 + y2)
            vp.centerline(jx, jy - 620.0, jx, jy + 320.0)
            vp.filled_poly([(jx, jy), (jx - 75.0, jy - 250.0), (jx - 26.0, jy - 250.0), (jx - 26.0, jy - 500.0), (jx + 26.0, jy - 500.0), (jx + 26.0, jy - 250.0), (jx + 75.0, jy - 250.0)])
            vp.text(jx, jy - 650.0, "C/L OF JACK", h_paper=1.70, align="TC")
            if i == 0:
                vp.dim_h(g_xs[0], jx, jy - 220.0, jy, suffix="(TYP.)")

    y_cb_top = ye - wc + cb_h
    vp.centerline(0.0, -wc - ds - d_gir - 420.0, 0.0, y_cb_top + 520.0)
    vp.text(0.0, y_cb_top + 540.0, "C/L OF STRUCTURE", h_paper=1.65, align="BC")
    vp.dim_h(-0.5 * W, -0.5 * CW, y_cb_top + 860.0, y_cb_top)
    vp.dim_h(-0.5 * CW, 0.5 * CW, y_cb_top + 860.0, y_cb_top, suffix="CARRIAGEWAY")
    vp.dim_h(0.5 * CW, 0.5 * W, y_cb_top + 860.0, y_cb_top)
    vp.dim_h(-0.5 * W, 0.5 * W, y_cb_top + 1420.0, y_cb_top, suffix="DECK WIDTH")
    if len(g_xs) >= 2:
        vp.dim_h(g_xs[0], g_xs[1], -wc - ds - 0.52 * d_gir, -wc - ds - 0.52 * d_gir, suffix="(TYP.)")
    vp.dim_v(g_xs[-1] - 580.0, _yr(g_xs[-1]) - wc - ds - d_gir, _yr(g_xs[-1]) - wc - ds, g_xs[-1] - 0.5 * eb_w)

    # All complete non-colliding callouts (2-dot cross-girder leader ABOVE `2800`, 3-dot precast girder callout, explicit `wc` & `ds` deck callouts!)
    vp.leader(-0.5 * W + 120.0, ye - wc - ds - 25.0, -0.5 * W - 650.0, ye + 280.0, "DRIP COURSE (TYP.)", side="L")
    vp.leader(-0.5 * W + 210.0, ye - wc - ds - 240.0, -0.5 * W - 650.0, ye - wc - ds - 240.0, "DRAINAGE SPOUT (TYP.)", side="L")
    vp.leader(-1200.0, _yr(1200.0) - 0.5 * wc, -0.5 * W - 650.0, y_cb_top + 520.0, [f"{int(wc)}mm THICK RCC", "WEARING COAT"], side="L")
    vp.leader(1100.0, _yr(1100.0) - wc - 0.5 * ds, 0.5 * W + 650.0, y_cb_top + 520.0, [f"{int(ds)}mm THICK CAST-IN-SITU", "RCC DECK SLAB"], side="R")
    vp.leader(0.5 * W, ye + 0.55 * cb_h, 0.5 * W + 650.0, y_cb_top + 100.0, ["RCC CRASH BARRIER", "(TYP.)"], side="R")
    # Horizontal 2-dot cross-girder leader strictly ABOVE `2800` dim (`y = -wc - ds - 0.25*d_gir`)!
    y_xg_ld = -wc - ds - 0.24 * d_gir
    for i in range(len(g_xs) - 1):
        vp.rebar_dot(0.5 * (g_xs[i] + g_xs[i + 1]), y_xg_ld, 60.0)
    xg_lbl = ["CAST-IN-SITU RCC", "END CROSS GIRDER (400)"] if at_support else ["CAST-IN-SITU RCC", "INT. CROSS GIRDER (300)"]
    vp.seg(0.5 * (g_xs[0] + g_xs[1]), y_xg_ld, 0.5 * W + 620.0, y_xg_ld, layer="LEADERS")
    vp.leader(0.5 * W + 620.0, y_xg_ld, 0.5 * W + 650.0, y_xg_ld, xg_lbl, side="R")
    # 3-dot precast girder callout
    y_pg_ld = -wc - ds - 0.72 * d_gir
    for gx in g_xs:
        vp.rebar_dot(gx, y_pg_ld, 60.0)
    vp.seg(g_xs[0], y_pg_ld, 0.5 * W + 620.0, y_pg_ld, layer="LEADERS")
    vp.leader(0.5 * W + 620.0, y_pg_ld, 0.5 * W + 650.0, y_pg_ld, ["PRE CAST PSC", "LONGITUDINAL GIRDER (TYP.)"], side="R")


def build_psc_igirder_sup_sh06(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "06_PSC_IGirder_SUP_SH06_Superstructure_Dimensions_SH02_Secs_DetailX_DetailE",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized PSC I-Girder Superstructure Sheet 06 (Superstructure Dimensions SH-2)."""
    P = _deep_merge(DEFAULT_PARAMS, params)
    spans = [float(s) for s in (P.get("spans_exp_mm") or [45000.0])]
    L_exp = spans[0]
    e_brg = float(P["e_brg_abut_mm"])
    ej_gap = float(P["ej_gap_mm"])
    d_gir = float(P["d_girder_mm"])
    ds = float(P["deck_slab_mm"])
    wc = float(P["wearing_coat_mm"])
    gp = P["girder_profile"]
    tf_h, th_h = float(gp["top_fl_h"]), float(gp["top_haunch_h"])
    bh_h, bf_h = float(gp["bot_haunch_h"]), float(gp["bot_fl_h"])
    web_w, eb_w, bf_w = float(gp["web_w"]), float(gp["end_block_w"]), float(gp["bot_fl_w"])

    sheet = ConsultantSheet(sheet_id="PSC_IGIRDER_SUP_SH06", paper="A1", base_scale=50.0)

    # =========================================================================
    # VIEW 1 & 2: TRANSVERSE SECTIONS 1-1 (MID-SPAN) & 2-2 (SUPPORT) (1:50)
    # =========================================================================
    v_s1 = sheet.add_viewport(
        "Section_1_1_MidSpan_Transverse",
        origin_paper_mm=(215.0, 496.0),
        view_scale=50.0,
        crop_box_paper_mm=(14.0, 322.0, 445.0, 582.0),
    )
    _draw_transverse_superstructure_section(v_s1, P, at_support=False)
    v_s1.view_title(0.0, -wc - ds - d_gir - 980.0, "SECTION 1-1 (AT MID-SPAN)", "(SCALE 1:50)", title_h_paper=2.8)

    v_s2 = sheet.add_viewport(
        "Section_2_2_Support_Transverse",
        origin_paper_mm=(215.0, 232.0),
        view_scale=50.0,
        crop_box_paper_mm=(14.0, 46.0, 445.0, 318.0),
    )
    _draw_transverse_superstructure_section(v_s2, P, at_support=True)
    v_s2.view_title(0.0, -wc - ds - d_gir - 1280.0, "SECTION 2-2 (AT SUPPORT)", "(SCALE 1:50)", title_h_paper=2.8)

    # =========================================================================
    # VIEW 3: DETAIL "X" (SCALE 1:50 — Girder End Setback `250mm`, Concrete Pedestal, Section E-E Flags, Clear Leaders!)
    # =========================================================================
    v_dx = sheet.add_viewport(
        "Detail_X_Girder_End_And_Expansion_Joint",
        origin_paper_mm=(565.0, 422.0),
        view_scale=50.0,
        crop_box_paper_mm=(450.0, 362.0, 825.0, 582.0),
    )
    x_dk0 = 0.5 * ej_gap     # 20 mm
    x_g0 = e_brg - 500.0     # 250 mm (Precast Girder recessed 500mm from CL Brg!)
    x_eb_x = e_brg + 1800.0  # 2550 mm
    x_fl_x = x_eb_x + 2000.0 # 4550 mm
    x_cut_x = 5350.0
    y_dk_t = d_gir + ds
    y_wc_t = y_dk_t + wc

    v_dx.centerline(0.0, -520.0, 0.0, y_wc_t + 1650.0)
    v_dx.centerline(e_brg, -750.0, e_brg, y_wc_t + 1150.0)
    v_dx.axis_pointer(0.0, y_wc_t + 1480.0, "OF EXP. JOINT", side="R", len_paper=5.0, cl_symbol=True)
    v_dx.axis_pointer(e_brg, y_wc_t + 1020.0, "OF BRG.", side="R", len_paper=4.5, cl_symbol=True)

    # Girder recessed to x_g0 = 250 + Monolithic 400mm End Cross Girder + Bearing + 900x500 Concrete Pedestal!
    v_dx.poly([(x_g0, 0.0), (x_cut_x, 0.0), (x_cut_x, d_gir), (x_g0, d_gir)], closed=True, layer="CONC_CUT")
    v_dx.seg(x_g0, d_gir - tf_h, x_cut_x, d_gir - tf_h, layer="CONC_FINE")
    v_dx.seg(x_g0, bf_h, x_cut_x, bf_h, layer="CONC_FINE")
    # Deck slab cantilevering to x_dk0 = 20 housing closed 200x200 [X] recess + solid wearing coat
    v_dx.poly([
        (x_dk0, d_gir), (x_cut_x, d_gir), (x_cut_x, y_dk_t), (x_dk0 + 200.0, y_dk_t),
        (x_dk0 + 200.0, y_wc_t - 200.0), (x_dk0, y_wc_t - 200.0),
    ], closed=True, layer="CONC_CUT")
    v_dx.rect(x_dk0 + 200.0, y_dk_t, x_cut_x - (x_dk0 + 200.0), wc, layer="CONC_FINE")
    v_dx.rect(x_dk0, y_wc_t - 200.0, 200.0, 200.0, layer="CONC_EDGE")
    v_dx.seg(x_dk0, y_wc_t - 200.0, x_dk0 + 200.0, y_wc_t, layer="CONC_FINE")
    v_dx.seg(x_dk0, y_wc_t, x_dk0 + 200.0, y_wc_t - 200.0, layer="CONC_FINE")
    # 400mm End Cross Girder + Spherical Bearing + 900x500 Concrete Pedestal
    v_dx.poly([(e_brg - 200.0, d_gir), (e_brg - 200.0, bf_h), (e_brg + 200.0, bf_h), (e_brg + 200.0, d_gir)], closed=False, layer="CONC_EDGE")
    v_dx.spherical_bearing_icon(e_brg, -135.0, 135.0, w_brg=580.0)
    v_dx.rect(e_brg - 450.0, -135.0 - 500.0, 900.0, 500.0, layer="CONC_CUT")

    # 9 progressively condensed vertical flare shading lines
    v_dx.seg(x_eb_x, 0.0, x_eb_x, d_gir - tf_h, layer="CONC_FINE")
    v_dx.seg(x_eb_x, d_gir - tf_h, x_fl_x, d_gir - tf_h - th_h, layer="CONC_FINE")
    v_dx.seg(x_eb_x, bf_h, x_fl_x, bf_h + bh_h, layer="CONC_FINE")
    v_dx.seg(x_fl_x, d_gir - tf_h - th_h, x_cut_x, d_gir - tf_h - th_h, layer="CONC_FINE")
    v_dx.seg(x_fl_x, bf_h + bh_h, x_cut_x, bf_h + bh_h, layer="CONC_FINE")
    for kf in range(1, 10):
        u = (kf / 10.0) ** 1.35
        xf = x_eb_x + u * 2000.0
        v_dx.seg(xf, bf_h + u * bh_h, xf, (d_gir - tf_h) - u * th_h, layer="CONC_FINE")
    v_dx.zig_zag_break(x_cut_x, -150.0, x_cut_x, y_wc_t + 150.0)

    # Bold Section `E - E` cut arrows straddling End Cross Girder!
    v_dx.section_cut_arrow(-280.0, 0.45 * d_gir, "E", dir_dx=0.0, dir_dy=-1.0)
    v_dx.section_cut_arrow(x_cut_x + 250.0, 0.45 * d_gir, "E", dir_dx=0.0, dir_dy=-1.0)

    # Dimensions (`40 EXP. JOINT`, `750 | 1800 | 2000`, `500`, `400`, `2800+ds`) & Leaders STRICTLY ABOVE dim chain!
    v_dx.dim_h(-x_dk0, x_dk0, y_wc_t + 260.0, y_wc_t, outboard_side="L")
    v_dx.dim_h(0.0, e_brg, y_wc_t + 560.0, y_dk_t)
    v_dx.dim_h(e_brg, x_eb_x, y_wc_t + 560.0, y_dk_t)
    v_dx.dim_h(x_eb_x, x_fl_x, y_wc_t + 560.0, y_dk_t)
    v_dx.dim_h(x_g0, e_brg, -260.0, 0.0, outboard_side="L")
    v_dx.dim_h(e_brg - 200.0, e_brg + 200.0, 0.65 * d_gir, 0.65 * d_gir)
    v_dx.dim_v(x_cut_x + 360.0, 0.0, y_dk_t, x_cut_x)
    v_dx.leader(x_dk0 + 100.0, y_wc_t - 100.0, -520.0, y_wc_t + 260.0, ["200x200 RECESS FOR", "STRIP-SEAL EXP. JOINT"], side="L")
    v_dx.leader(e_brg - 200.0, 0.55 * d_gir, -520.0, 0.55 * d_gir, ["400 THK. CAST-IN-SITU", "RCC END CROSS GIRDER"], side="L")
    v_dx.leader(e_brg, -75.0, -520.0, -180.0, ["SPHERICAL BEARING", "& M45 PEDESTAL"], side="L")
    v_dx.leader(2600.0, y_dk_t + 0.5 * wc, 2950.0, y_wc_t + 1280.0, f"{int(wc)}mm THK. WEARING COAT", side="R")
    v_dx.leader(3750.0, d_gir + 0.5 * ds, 4050.0, y_wc_t + 920.0, f"{int(ds)}mm CAST-IN-SITU DECK SLAB", side="R")
    v_dx.leader(3200.0, 0.35 * d_gir, 3400.0, -320.0, ["PRE CAST PSC", "LONGITUDINAL GIRDER (TYP.)"], side="R")
    v_dx.view_title(2400.0, -880.0, 'DETAIL "X"', "(SCALE 1:50)", title_h_paper=2.6)

    # =========================================================================
    # VIEW 4: DETAIL "E" (`SCALE 1:50` — Girder Starts at `x_g0=250`, Solid Bottom-Flange Taper Bands, Herringbone Interface Hatch, Clear Dims!)
    # =========================================================================
    v_de = sheet.add_viewport(
        "Detail_E_End_Cross_Girder_And_Jacking_Plan",
        origin_paper_mm=(565.0, 274.0),
        view_scale=50.0,
        crop_box_paper_mm=(450.0, 200.0, 825.0, 360.0),
    )
    # Girder horizontal cut starting at x_g0 = 250 (orthographically aligned with Detail "X"!)
    v_de.poly([
        (x_g0, 0.5 * eb_w), (x_eb_x, 0.5 * eb_w), (x_fl_x, 0.5 * web_w),
        (x_cut_x, 0.5 * web_w), (x_cut_x, -0.5 * web_w), (x_fl_x, -0.5 * web_w),
        (x_eb_x, -0.5 * eb_w), (x_g0, -0.5 * eb_w),
    ], closed=True, layer="CONC_CUT")
    # TWO solid-black bottom-flange protrusion/taper bands flanking both sides of web (`x_eb_x .. x_cut_x`)!
    for sgn in (-1.0, 1.0):
        v_de.filled_poly([
            (x_eb_x, sgn * 0.5 * eb_w), (x_cut_x, sgn * 0.5 * bf_w),
            (x_cut_x, sgn * 0.5 * web_w), (x_fl_x, sgn * 0.5 * web_w),
        ], layer="ANNO_FILL")
    # 400mm End Cross-Girder Arms + Herringbone precast-interface hatch bands + zig-zag end breaks + Jacking Icons @ ±1500!
    v_de.centerline(x_g0 - 450.0, 0.0, x_cut_x + 450.0, 0.0)
    v_de.centerline(e_brg, -1950.0, e_brg, 1950.0)
    for sgn in (-1.0, 1.0):
        y_a0 = sgn * 0.5 * eb_w if sgn > 0 else -1800.0
        h_arm = 1800.0 - 0.5 * eb_w
        v_de.rect(e_brg - 200.0, y_a0, 400.0, h_arm, layer="CONC_CUT")
        # 200mm chevron/herringbone precast-interface hatch strip abutting girder face
        y_h0 = sgn * 0.5 * eb_w if sgn > 0 else -0.5 * eb_w - 200.0
        v_de.ansi31_hatch_poly([(e_brg - 200.0, y_h0), (e_brg + 200.0, y_h0), (e_brg + 200.0, y_h0 + 200.0), (e_brg - 200.0, y_h0 + 200.0)], pitch_paper=1.0, angle_deg=45.0)
        v_de.zig_zag_break(e_brg - 260.0, sgn * 1800.0, e_brg + 260.0, sgn * 1800.0)
        # Jack circle-cross at ±1500 + centerline
        v_de.circle(e_brg, sgn * 1500.0, 150.0, layer="CONC_EDGE")
        v_de.seg(e_brg - 105.0, sgn * 1500.0 - 105.0, e_brg + 105.0, sgn * 1500.0 + 105.0, layer="CONC_EDGE")
        v_de.seg(e_brg - 105.0, sgn * 1500.0 + 105.0, e_brg + 105.0, sgn * 1500.0 - 105.0, layer="CONC_EDGE")
        v_de.centerline(-550.0, sgn * 1500.0, e_brg + 650.0, sgn * 1500.0)
    v_de.zig_zag_break(x_cut_x, -650.0, x_cut_x, 650.0)

    # Clean non-colliding dims: LEFT chained jack offset dims (`1500/1500`), RIGHT `300` inside `900`, BOTTOM `1800 | 2000` cleanly below lower jack!
    v_de.dim_v(-420.0, 0.0, 1500.0, e_brg - 200.0)
    v_de.dim_v(-420.0, -1500.0, 0.0, e_brg - 200.0)
    v_de.dim_h(e_brg - 200.0, e_brg + 200.0, 2060.0, 1800.0)
    v_de.dim_h(e_brg, x_eb_x, -2100.0, -1800.0)
    v_de.dim_h(x_eb_x, x_fl_x, -2100.0, -0.5 * web_w)
    v_de.dim_v(x_cut_x + 280.0, -0.5 * web_w, 0.5 * web_w, x_cut_x)
    v_de.dim_v(x_cut_x + 740.0, -0.5 * bf_w, 0.5 * bf_w, x_cut_x)
    v_de.text(-620.0, 1500.0, "C/L OF JACK", h_paper=1.50, align="MR")
    v_de.text(-620.0, -1500.0, "C/L OF JACK", h_paper=1.50, align="MR")
    v_de.text(-620.0, 0.0, "C/L OF GIRDER/BRG", h_paper=1.50, align="MR")
    v_de.leader(e_brg + 200.0, 1150.0, e_brg + 1250.0, 1450.0, ["400 THICK CAST-IN-SITU", "RCC END CROSS GIRDER"], side="R")
    v_de.leader(3200.0, 220.0, 3400.0, 1100.0, ["PRE CAST PSC", "LONGITUDINAL GIRDER"], side="R")
    v_de.view_title(2400.0, -2580.0, 'DETAIL "E"', "(SCALE 1:50)", title_h_paper=2.6)

    # =========================================================================
    # VIEW 5: COMPLETE 8-POINT CONSTRUCTION & DESIGN NOTES (Bottom-Right)
    # =========================================================================
    notes_sup06 = [
        "ALL DIMENSIONS ARE IN MILLIMETERS UNLESS OTHERWISE MENTIONED. ONLY WRITTEN DIMENSIONS SHALL BE FOLLOWED.",
        "CONCRETE GRADES: a) CAST-IN-SITU DECK SLAB, CROSS GIRDERS & CRASH BARRIER = M40; b) PRECAST PSC LONGITUDINAL GIRDER = M50.",
        "CLEAR COVER TO OUTERMOST REINFORCEMENT: a) CAST-IN-SITU DECK & CROSS GIRDERS = 45mm; b) PRECAST PSC GIRDER = 40mm.",
        "REINFORCING STEEL SHALL BE HYSD TMT BARS (GRADE Fe-500D / Fe-550D) CONFORMING TO IS:1786 & TABLE 18.1 OF IRC:112-2020.",
        "19 T 13 TYPE HT CABLES (IS:14268 LOW-RELAXATION CLASS-2) SHALL BE USED FOR PRESTRESSING OF LONGITUDINAL GIRDERS.",
        "LOCATION OF HYDRAULIC JACK FOR BEARING REPLACEMENT IS SHOWN AS CIRCLED CROSS (X) ON C/L OF BEARING.",
        "LIFTING STRAP / STRAND LIFTING LOOPS SHALL BE PROVIDED AT SPECIFIED LIFTING POINTS FOR HANDLING OF PRECAST GIRDERS.",
        "MS PLATE SHUTTERING WEIGHT UP TO 100 kg/m2 MAX HAS BEEN CONSIDERED IN SUPERSTRUCTURE DESIGN AND SHALL NOT BE EXCEEDED.",
    ]
    sheet.draw_notes_block(455.0, 194.0, notes_sup06, max_chars=76, line_step_mm=3.65, h_txt=1.72)

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-PSC-SUP-06"
    tb["sheet_title"] = f"DIMENSIONAL DETAILS OF SUPERSTRUCTURE (SH-2 OF 2)\nSECTIONS 1-1 & 2-2, DETAIL 'X' & DETAIL 'E'\n(SPAN 1x{L_exp/1000.0:.1f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized PSC I-Girder Superstructure Sheet 06 (Superstructure Dimensions SH-2)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="06_PSC_IGirder_SUP_SH06_Superstructure_Dimensions_SH02_Secs_DetailX_DetailE")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_psc_igirder_sup_sh06(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
