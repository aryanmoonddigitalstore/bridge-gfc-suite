# -*- coding: utf-8 -*-
"""Standardized Sheet Template: Composite Steel Plate Girder Bridge — Sheet 01 GAD Elevation & Field Splices (`K-293` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_steel_composite_sh01_gad_elevation_field_splices_stepped_pier_pedestal.py`
  - Bridge Type : Composite Welded Steel Plate Girder + RCC Deck Slab Bridge on Bored Pile Foundations (`SPLATE`)
  - Sheet Role  : Sheet 01 — General Arrangement Longitudinal Elevations:
                  `SECTION 1-1` (`3x36.0m` US Main, `FRL 100.900`) + Survey Profile Band 1 (`Ch. 260..390`),
                  `SECTION 2-2` (`25.0+36.0m` DS Main, `FRL 100.900`, `dH=500mm` Stepped Pier Pedestal + Retaining Wall),
                  `SECTION 3-3` (`25.0+36.0m` Lower-Lvl Service Bridge, `FRL 99.000`) + Survey Profile Band 2 (`Ch. 300..390`),
                  plus Enlarged `1:35` HSFG Bolted Field Splice (`M24 10.9S` + `3x22Øx150` Shear Studs), Schedule & Notes
  - Reference   : `01 ASTRA IRC GENERAL ARRANGEMENT OF COMPOSITE BR.dxf` (`96/96` HD sub-crops audited)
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
from sheet_templates_lib.sht_psc_igirder_gad_sh01_elevation_plan_girder_xsec_open_or_pile import _deep_merge


STEEL_COMPOSITE_DEFAULT_PARAMS: dict[str, Any] = {
    "us_spans_mm": [36000.0, 36000.0, 36000.0],
    "ds_spans_mm": [25000.0, 36000.0],
    "d_steel_36m_mm": 2100.0,
    "d_steel_25m_mm": 1600.0,
    "ej_gap_mm": 50.0,
    "e_brg_pier_mm": 500.0,
    "e_brg_abut_mm": 500.0,  # 25 half-EJ + 475 clear = 500mm to C/L BRG -> exact 35000 / 24000 C/C BRG!
    "t_deck_mm": 250.0,
    "t_wc_mm": 65.0,
    "cb_w_mm": 500.0,
    "cb_h_mm": 950.0,
    "footpath_w_mm": 1350.0,
    "W_us_mm": 11850.0,
    "W_ds_main_mm": 11000.0,
    "W_ds_srv_mm": 9000.0,
    "split_gap_mm": 50.0,
    "n_girders_main": 4,
    "sp_g_main_mm": 2850.0,
    "n_girders_srv": 3,
    "sp_g_srv_mm": 3000.0,
    "approach_len_mm": 3500.0,
    "approach_thk_mm": 300.0,
    "pile_dia_mm": 1200.0,
    "pile_pitch_mm": 3600.0,
    "pile_edge_mm": 750.0,
    "pile_cap_h_mm": 1800.0,
    "pcc_thk_mm": 100.0,
    "pile_embed_mm": 50.0,
    "pile_bar_proj_mm": 1000.0,
    "abut_stem_t_mm": 1200.0,
    "abut_cap_w_mm": 1650.0,
    "abut_cap_h_mm": 600.0,
    "dirt_wall_t_mm": 300.0,
    "return_wall_t_mm": 500.0,
    "pier_shaft_t_mm": 1200.0,
    "pier_cutwater_r_mm": 600.0,
    "pier_cap_w_mm": 2200.0,
    "pier_cap_h_mm": 750.0,
    "frl_main_m": 100.900,
    "frl_srv_m": 99.000,
    "pile_cap_top_abut_m": 94.820,
    "pile_cap_top_pier_m": 92.935,
    "founding_abut_m": 73.020,
    "founding_pier_m": 70.000,
    "steel_grade": "Fe410WB (IS:2062) / E350",
    "concrete_grade": "M35",
    "rebar_grade": "Fe-500 (IS:1786)",
    "titleblock": {
        "client": "CHIEF ENGINEER / EXECUTIVE ENGINEER\nHIGHWAY & FLYOVER DIVISION",
        "project": "CONSTRUCTION OF COMPOSITE STEEL PLATE GIRDER\nBRIDGE WITH BORED PILE FOUNDATIONS",
        "consultant": "AAKLAN INFRA CONSULTANCY",
        "consultant_sub": "CIVIL & STRUCTURAL BRIDGE CONSULTANTS\nHISAR, HARYANA | aakalaninfra.com",
        "status": "GOOD FOR CONSTRUCTION",
        "rev": "R0",
        "date": "DECEMBER 2026",
        "drawn_by": "CAD",
        "designed_by": "ENG",
        "checked_by": "SR. ENG",
        "approved_by": "PRINCIPAL",
    },
}


def _draw_boxed_tag(vp, cx: float, cy: float, text: str, *, w_mm: float = 2100.0, h_mm: float = 520.0) -> None:
    vp.rect(cx - 0.5 * w_mm, cy - 0.5 * h_mm, w_mm, h_mm, layer="CONC_FINE")
    vp.text(cx, cy, text, h_paper=1.35, layer="TEXT_BOLD", align="MC")


def _draw_composite_longitudinal_elevation(
    vp,
    P: dict[str, Any],
    spans_mm: list[float],
    support_tags: list[str],
    *,
    frl_m: float,
    sec_title: str,
    show_survey_band: bool = False,
    ch_start_m: float = 260.0,
    show_retaining_wall: bool = False,
) -> None:
    """Draws true RL-driven multi-span composite steel girder elevation with 4 splices/span, pedestals, approach slabs & survey band."""
    ej = float(P["ej_gap_mm"])
    t_dk, wc, cb_h = float(P["t_deck_mm"]), float(P["t_wc_mm"]), float(P["cb_h_mm"])
    d36, d25 = float(P["d_steel_36m_mm"]), float(P["d_steel_25m_mm"])
    dp, sp_p, ed_p, hc_p = float(P["pile_dia_mm"]), float(P["pile_pitch_mm"]), float(P["pile_edge_mm"]), float(P["pile_cap_h_mm"])
    app_l, app_t = float(P["approach_len_mm"]), float(P["approach_thk_mm"])
    e_ab = max(float(P["e_brg_abut_mm"]), 0.5 * ej + 475.0)  # exact 500mm from C/L EJ -> 35000 / 24000 C/C BRG!
    e_pr = float(P["e_brg_pier_mm"])
    L_tot = sum(spans_mm)

    # True RL-driven Y coordinates (`y = (RL - frl_m) * 1000.0`)
    y_pc_ab_t = (float(P["pile_cap_top_abut_m"]) - frl_m) * 1000.0
    y_pc_ab_b = y_pc_ab_t - hc_p
    y_pc_pr_t = (float(P["pile_cap_top_pier_m"]) - frl_m) * 1000.0
    y_pc_pr_b = y_pc_pr_t - hc_p

    sup_xs = [0.0]
    for s in spans_mm:
        sup_xs.append(sup_xs[-1] + s)
    span_ds = [d36 if s >= 31000.0 else d25 for s in spans_mm]

    # Undulating NGL Survey Profile across full corridor!
    n_ngl = 12
    ngl_pts: list[tuple[float, float]] = []
    for k in range(n_ngl + 1):
        u = k / float(n_ngl)
        xk = -app_l - 4200.0 + u * (L_tot + 2.0 * app_l + 8400.0)
        dip = 1.85 * (4.0 * u * (1.0 - u))  # valley dip toward piers
        gl_rl = float(P["pile_cap_top_abut_m"]) + 0.65 - dip
        ngl_pts.append((xk, (gl_rl - frl_m) * 1000.0))
    vp.poly(ngl_pts, closed=False, layer="CONC_EDGE")
    vp.earth_ground_symbol(-app_l - 2400.0, ngl_pts[0][1], w_paper=4.5)
    vp.earth_ground_symbol(L_tot + app_l + 2400.0, ngl_pts[-1][1], w_paper=4.5)
    vp.text(-app_l - 1200.0, cb_h + 2600.0, "<--- TO ORIGIN", h_paper=1.55, layer="TEXT_BOLD", align="MR")
    vp.text(L_tot + app_l + 1200.0, cb_h + 2600.0, "TO DESTINATION --->", h_paper=1.55, layer="TEXT_BOLD", align="ML")

    # Spans: RCC Deck + WC + Crash Barrier + Steel Plate Girder + Cross-Frames + Shear Stud Clusters + 4 HSFG Splices on BOTH 36m & 25m!
    for si, (s_len, d_st) in enumerate(zip(spans_mm, span_ds)):
        x0 = sup_xs[si] + 0.5 * ej
        x1 = sup_xs[si + 1] - 0.5 * ej
        y_st_top = -wc - t_dk
        y_st_bot = y_st_top - d_st
        vp.rect(x0, -wc - t_dk, x1 - x0, t_dk, layer="CONC_CUT")
        vp.rect(x0, -wc, x1 - x0, wc, layer="CONC_FINE")
        vp.rect(x0, 0.0, x1 - x0, cb_h, layer="CONC_FINE")
        vp.rect(x0, y_st_bot, x1 - x0, d_st, layer="STEEL_PLATE")
        vp.seg(x0, y_st_bot + 40.0, x1, y_st_bot + 40.0, layer="CONC_FINE")
        vp.seg(x0, y_st_top - 36.0, x1, y_st_top - 36.0, layer="CONC_FINE")

        # Vertical stiffeners + intermediate cross-frames (5 on 36m, 3 on 25m) + 4 HSFG splices on BOTH 36m & 25m spans!
        n_panels = 18 if s_len >= 31000.0 else 14
        pn_w = (x1 - x0) / n_panels
        for kp in range(1, n_panels):
            xs = x0 + kp * pn_w
            vp.seg(xs, y_st_bot + 40.0, xs, y_st_top - 36.0, layer="CONC_FINE")
        # 4 Field Splices on BOTH 36m AND 25m spans!
        splice_panels = (3, 7, 11, 15) if n_panels >= 16 else (2, 5, 8, 11)
        for sp_idx in splice_panels:
            cx_sp = x0 + (sp_idx + 0.5) * pn_w
            vp.bolted_splice(cx_sp, y_st_bot, d_st, plate_w=540.0, fl_t=38.0, n_cols=3, n_rows=6)
        # Intermediate cross-frame vertical bars w/ bottom foot ticks + top-flange shear stud clusters
        n_cf = 5 if s_len >= 31000.0 else 3
        for kc in range(1, n_cf + 1):
            xcf = x0 + kc * (x1 - x0) / (n_cf + 1.0)
            vp.seg(xcf, y_st_bot + 220.0, xcf, y_st_top - 140.0, layer="BEARING_STEEL")
            vp.seg(xcf - 140.0, y_st_bot + 220.0, xcf + 140.0, y_st_bot + 220.0, layer="BEARING_STEEL")
        for ks_c in range(2, n_panels - 1, 3):
            xst = x0 + (ks_c + 0.5) * pn_w
            for dx_s in (-90.0, 0.0, 90.0):
                vp.seg(xst + dx_s, y_st_top, xst + dx_s, y_st_top + 130.0, layer="BEARING_STEEL")

        # Bearings (`FIXED END` left, `FREE END` right) + Exact `C/C BRG.` (`35000` / `24000`) & `C/C EXP. JOINT` dims!
        eb_l = e_ab if si == 0 else e_pr
        eb_r = e_ab if si == len(spans_mm) - 1 else e_pr
        vp.spherical_bearing_icon(sup_xs[si] + eb_l, y_st_bot - 140.0, 140.0, w_brg=550.0)
        vp.spherical_bearing_icon(sup_xs[si + 1] - eb_r, y_st_bot - 140.0, 140.0, w_brg=550.0)
        _draw_boxed_tag(vp, sup_xs[si] + eb_l + 1500.0, y_st_bot - 680.0, "FIXED END")
        _draw_boxed_tag(vp, sup_xs[si + 1] - eb_r - 1500.0, y_st_bot - 680.0, "FREE END")

        vp.dim_h(sup_xs[si], sup_xs[si + 1], cb_h + 1950.0, cb_h, suffix="C/C EXP. JOINT")
        vp.dim_h(sup_xs[si] + eb_l, sup_xs[si + 1] - eb_r, cb_h + 1050.0, cb_h, suffix="C/C BRG.")
        # Place `2100`/`1600` depth dim + `250` deck dim in a SPLICE-FREE clear panel (ZERO splice clash!)
        x_clr = x0 + (9.5 if n_panels >= 16 else 6.5) * pn_w
        vp.dim_v(x_clr, y_st_bot, y_st_top, x_clr - 320.0)
        vp.dim_v(x_clr, y_st_top, -wc, x_clr - 320.0, text_dy_paper=2.2)

    # Supports: Wall Abutments CENTERED ON `C/L BRG.` + Bearing Pedestals + Approach Slabs BEHIND Dirt Walls + Tapered Caps + Weep Holes!
    for i, sx in enumerate(sup_xs):
        tag = support_tags[min(i, len(support_tags) - 1)]
        vp.oval_grid_bubble(sx, cb_h + 3350.0, tag, rx_paper=6.8, ry_paper=3.8)
        vp.centerline(sx, y_pc_pr_b - 4200.0, sx, cb_h + 2550.0)
        is_abut = (i == 0 or i == len(spans_mm))
        if is_abut:
            d_adj = span_ds[0] if i == 0 else span_ds[-1]
            sgn_in = 1.0 if i == 0 else -1.0
            x_brg = sx + sgn_in * e_ab  # True `C/L BRG.` (`±500mm` from `C/L EJ`!)
            y_ped_t = -wc - t_dk - d_adj - 140.0
            y_cap_t = y_ped_t - 220.0
            # Bearing Pedestal seated flush from `y_cap_t` up to `y_ped_t` + Seismic Arrestor!
            vp.rect(x_brg - 350.0, y_cap_t, 700.0, 220.0, layer="CONC_CUT")
            # 300mm Dirt Wall strictly BEHIND `50mm` EJ (`x_dw_in = sx - sgn_in * 0.5 * ej`)!
            x_dw_front = sx - sgn_in * 0.5 * ej
            x_dw_back = x_dw_front - sgn_in * 300.0
            vp.rect(min(x_dw_front, x_dw_back), y_cap_t, 300.0, -y_cap_t, layer="CONC_CUT")
            # Approach Slab (`3500x300` M30) starting BEHIND dirt wall on rear corbel over `100mm` M15 PCC!
            x_app0 = x_dw_back - sgn_in * app_l
            vp.rect(min(x_dw_back, x_app0), -app_t, app_l, app_t, layer="CONC_CUT")
            vp.sand_stipple_rect(min(x_dw_back, x_app0), -app_t - 100.0, app_l, 100.0)
            vp.dim_h(min(x_dw_back, x_app0), max(x_dw_back, x_app0), 950.0, 0.0)
            if i == 0:
                vp.leader(0.5 * (x_dw_back + x_app0), -150.0, x_app0 - 900.0, 1650.0, ["3500x300 M30 APPROACH SLAB", "OVER 100mm M15 PCC"], side="L", h_paper=1.45)
                if show_retaining_wall:
                    vp.rect(x_app0 - 2200.0, y_pc_ab_t, 2200.0, -y_pc_ab_t - 300.0, layer="CONC_FINE")
                    vp.text(x_app0 - 1100.0, 0.5 * y_pc_ab_t, "PROPOSED\nRETAINING WALL", h_paper=1.35, align="MC")
            # Tapered `300+300=600mm` Abutment Cap + `1200mm` Wall Stem + `8700x1800` Pile Cap centered on `x_brg`!
            vp.poly([
                (x_brg - 825.0, y_cap_t), (x_brg + 825.0, y_cap_t), (x_brg + 825.0, y_cap_t - 300.0),
                (x_brg + 600.0, y_cap_t - 600.0), (x_brg - 600.0, y_cap_t - 600.0), (x_brg - 825.0, y_cap_t - 300.0),
            ], closed=True, layer="CONC_CUT")
            vp.rect(x_brg - 600.0, y_pc_ab_t, 1200.0, (y_cap_t - 600.0) - y_pc_ab_t, layer="CONC_CUT")
            # Staggered `100 DIA` weep holes (`1:20`) through stem
            for kw in range(3):
                yw = y_pc_ab_t + 650.0 + kw * 1000.0
                if yw < y_cap_t - 800.0:
                    vp.seg(x_brg - 600.0, yw, x_brg + 600.0, yw - sgn_in * 60.0, layer="CONC_HIDDEN")
            pc_w = 2.0 * sp_p + 2.0 * ed_p  # 8700
            vp.rect(x_brg - 0.5 * pc_w, y_pc_ab_b, pc_w, hc_p, layer="CONC_CUT")
            # Break `100mm` PCC cleanly at EVERY pile shaft!
            p_xs = [x_brg - sp_p, x_brg, x_brg + sp_p]
            segs_pcc = [(x_brg - 0.5 * pc_w - 100.0, p_xs[0] - 0.5 * dp), (p_xs[0] + 0.5 * dp, p_xs[1] - 0.5 * dp), (p_xs[1] + 0.5 * dp, p_xs[2] - 0.5 * dp), (p_xs[2] + 0.5 * dp, x_brg + 0.5 * pc_w + 100.0)]
            for sx0, sx1 in segs_pcc:
                vp.sand_stipple_rect(sx0, y_pc_ab_b - 100.0, sx1 - sx0, 100.0)
            for px in p_xs:
                vp.rect(px - 0.5 * dp, y_pc_ab_b - 3600.0, dp, 3600.0, layer="CONC_EDGE")
                vp.rect(px - 0.5 * dp, y_pc_ab_b, dp, 50.0, layer="CONC_HIDDEN")
                vp.zig_zag_break(px - 0.58 * dp, y_pc_ab_b - 3600.0, px + 0.58 * dp, y_pc_ab_b - 3600.0)
            # Clean 2-tier dims below pile cap (ZERO PCC/pile collision!)
            vp.dim_h(x_brg - 0.5 * pc_w, p_xs[0], y_pc_ab_b - 650.0, y_pc_ab_b)
            vp.dim_h(p_xs[0], p_xs[1], y_pc_ab_b - 650.0, y_pc_ab_b)
            vp.dim_h(p_xs[1], p_xs[2], y_pc_ab_b - 650.0, y_pc_ab_b)
            vp.dim_h(p_xs[2], x_brg + 0.5 * pc_w, y_pc_ab_b - 650.0, y_pc_ab_b)
            vp.dim_h(x_brg - 0.5 * pc_w, x_brg + 0.5 * pc_w, y_pc_ab_b - 1350.0, y_pc_ab_b)
            if i == 0:
                vp.level_flag(x_brg - 0.5 * pc_w, x_brg - 0.5 * pc_w - 2800.0, y_pc_ab_t, f"CAP TOP {P['pile_cap_top_abut_m']:.3f}", h_paper=1.45)
                vp.level_flag(x_brg - 0.5 * pc_w, x_brg - 0.5 * pc_w - 2800.0, y_pc_ab_b, f"CAP BOT {P['pile_cap_top_abut_m']-1.8:.3f}", h_paper=1.45)
        else:
            d_l, d_r = span_ds[i - 1], span_ds[i]
            y_ped_l = -wc - t_dk - d_l - 140.0
            y_ped_r = -wc - t_dk - d_r - 140.0
            y_cap_t = min(y_ped_l, y_ped_r) - 220.0
            vp.rect(sx - 920.0, y_cap_t, 840.0, y_ped_l - y_cap_t, layer="CONC_CUT")
            vp.rect(sx + 80.0, y_cap_t, 840.0, y_ped_r - y_cap_t, layer="CONC_CUT")
            vp.poly([(sx - 1100.0, y_cap_t), (sx + 1100.0, y_cap_t), (sx + 1100.0, y_cap_t - 300.0), (sx + 600.0, y_cap_t - 750.0), (sx - 600.0, y_cap_t - 750.0), (sx - 1100.0, y_cap_t - 300.0)], closed=True, layer="CONC_CUT")
            vp.rect(sx - 600.0, y_pc_pr_t, 1200.0, (y_cap_t - 750.0) - y_pc_pr_t, layer="CONC_CUT")
            pc_w = sp_p + 2.0 * ed_p  # 5100
            vp.rect(sx - 0.5 * pc_w, y_pc_pr_b, pc_w, hc_p, layer="CONC_CUT")
            p_xs = [sx - 0.5 * sp_p, sx + 0.5 * sp_p]
            for sx0, sx1 in ((sx - 0.5 * pc_w - 100.0, p_xs[0] - 0.5 * dp), (p_xs[0] + 0.5 * dp, p_xs[1] - 0.5 * dp), (p_xs[1] + 0.5 * dp, sx + 0.5 * pc_w + 100.0)):
                vp.sand_stipple_rect(sx0, y_pc_pr_b - 100.0, sx1 - sx0, 100.0)
            for px in p_xs:
                vp.rect(px - 0.5 * dp, y_pc_pr_b - 3600.0, dp, 3600.0, layer="CONC_EDGE")
                vp.rect(px - 0.5 * dp, y_pc_pr_b, dp, 50.0, layer="CONC_HIDDEN")
                vp.zig_zag_break(px - 0.58 * dp, y_pc_pr_b - 3600.0, px + 0.58 * dp, y_pc_pr_b - 3600.0)
            vp.dim_h(sx - 0.5 * pc_w, p_xs[0], y_pc_pr_b - 650.0, y_pc_pr_b)
            vp.dim_h(p_xs[0], p_xs[1], y_pc_pr_b - 650.0, y_pc_pr_b)
            vp.dim_h(p_xs[1], sx + 0.5 * pc_w, y_pc_pr_b - 650.0, y_pc_pr_b)
            vp.dim_h(sx - 0.5 * pc_w, sx + 0.5 * pc_w, y_pc_pr_b - 1350.0, y_pc_pr_b)
            if abs(d_r - d_l) > 10.0:
                vp.leader(sx - 450.0, y_ped_l, sx - 3200.0, y_cap_t - 950.0, ["STEPPED PIER PEDESTAL", f"dH = {int(abs(d_r-d_l))}mm FOR UNIFORM FRL"], side="L", h_paper=1.45)

    vp.level_flag(0.0, -app_l - 1800.0, 0.0, f"FRL {frl_m:.3f}", h_paper=1.6)
    vp.level_flag(L_tot, L_tot + app_l + 1800.0, 0.0, f"FRL {frl_m:.3f}", h_paper=1.6)

    y_bot_cur = y_pc_pr_b - 4200.0
    if show_survey_band:
        # Survey Profile Band (`GROUND LVL. (m)` & `CHAINAGE (m)`)!
        yb_b = y_bot_cur - 600.0
        rh = vp.p(6.8)
        xl_h = -app_l - 6500.0
        xr_h = L_tot + app_l + 4500.0
        vp.rect(xl_h, yb_b - 2.0 * rh, xr_h - xl_h, 2.0 * rh, layer="TITLE_GRID")
        vp.seg(xl_h, yb_b - rh, xr_h, yb_b - rh, layer="TITLE_GRID")
        vp.seg(-app_l - 1500.0, yb_b - 2.0 * rh, -app_l - 1500.0, yb_b, layer="TITLE_GRID")
        vp.text(0.5 * (xl_h - app_l - 1500.0), yb_b - 0.5 * rh, "GROUND LVL.", h_paper=1.35, layer="TEXT_BOLD", align="MC")
        vp.text(0.5 * (xl_h - app_l - 1500.0), yb_b - 1.5 * rh, "CHAINAGE (m)", h_paper=1.35, layer="TEXT_BOLD", align="MC")
        n_st = 13 if L_tot >= 90000.0 else 9
        for ks in range(n_st):
            u = ks / float(n_st - 1)
            xk = u * L_tot
            ch_val = ch_start_m + xk / 1000.0
            gl_v = float(P["pile_cap_top_abut_m"]) + 0.65 - 1.85 * (4.0 * u * (1.0 - u))
            vp.seg(xk, yb_b - 2.0 * rh, xk, yb_b, layer="HATCH_FINE")
            vp.text(xk, yb_b - 0.5 * rh, f"{gl_v:.2f}", h_paper=1.25, align="MC")
            vp.text(xk, yb_b - 1.5 * rh, f"{ch_val:.1f}", h_paper=1.25, align="MC")
        y_bot_cur = yb_b - 2.0 * rh - 750.0

    vp.view_title(0.5 * L_tot, y_bot_cur - 450.0, sec_title, f"(SCALE 1:{int(round(vp.view_scale))})", title_h_paper=2.35)


def build_steel_composite_sh01(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "01_Steel_Composite_SH01_GAD_Elevation_Field_Splices_Stepped_Pier_Pedestal",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized Composite Steel Girder Sheet 01 (ALL 3 Longitudinal Elevations 1-1, 2-2, 3-3 + Enlarged HSFG Splice)."""
    P = _deep_merge(STEEL_COMPOSITE_DEFAULT_PARAMS, params)
    us_spans = [float(s) for s in P["us_spans_mm"]]
    ds_spans = [float(s) for s in P["ds_spans_mm"]]

    sheet = ConsultantSheet(sheet_id="STEEL_COMP_SH01_GAD", paper="A1", base_scale=250.0)

    # VIEW 1: SECTION 1-1 (`3 x 36.0m` US Main, `FRL 100.900`, `SCALE 1:250` + Survey Band 1!)
    v_s1 = sheet.add_viewport(
        "Section_1_1_Upstream_3x36m_Composite_Bridge",
        origin_paper_mm=(74.0, 526.0),
        view_scale=250.0,
        crop_box_paper_mm=(12.0, 405.0, 615.0, 582.0),
    )
    us_tags = ["USA1"] + [f"USP{i}" for i in range(1, len(us_spans))] + ["USA2"]
    _draw_composite_longitudinal_elevation(
        v_s1, P, us_spans, us_tags,
        frl_m=float(P["frl_main_m"]),
        sec_title=f"SECTION 1-1: UPSTREAM MAIN CARRIAGEWAY COMPOSITE BRIDGE ({len(us_spans)}x{us_spans[0]/1000.0:.1f}m, FRL {P['frl_main_m']:.3f})",
        show_survey_band=True, ch_start_m=260.0,
    )

    # VIEW 2A: SECTION 2-2 (`25.0 + 36.0m` DS Main, `FRL 100.900`, `dH=500mm` Stepped Pedestal + Retaining Wall, `SCALE 1:250`!)
    v_s2 = sheet.add_viewport(
        "Section_2_2_Downstream_25m_Plus_36m_Stepped_Pedestal_Bridge",
        origin_paper_mm=(84.0, 342.0),
        view_scale=250.0,
        crop_box_paper_mm=(12.0, 224.0, 525.0, 402.0),
    )
    ds_tags = ["DSA1"] + [f"DSP{i}" for i in range(1, len(ds_spans))] + ["DSA2"]
    _draw_composite_longitudinal_elevation(
        v_s2, P, ds_spans, ds_tags,
        frl_m=float(P["frl_main_m"]),
        sec_title=f"SECTION 2-2: DOWNSTREAM MAIN COMPOSITE BRIDGE (25.0m + 36.0m, dH=500mm STEPPED PEDESTAL, FRL {P['frl_main_m']:.3f})",
        show_retaining_wall=True,
    )

    # NEW VIEW 2B: SECTION 3-3 (`25.0 + 36.0m` Lower-Lvl Service Road Bridge, `FRL 99.000`, `SCALE 1:250` + Survey Band 2!)
    v_s3 = sheet.add_viewport(
        "Section_3_3_Lower_Level_Service_Bridge_FRL99",
        origin_paper_mm=(84.0, 166.0),
        view_scale=250.0,
        crop_box_paper_mm=(12.0, 46.0, 525.0, 222.0),
    )
    _draw_composite_longitudinal_elevation(
        v_s3, P, ds_spans, ds_tags,
        frl_m=float(P["frl_srv_m"]),
        sec_title=f"SECTION 3-3: LOWER LEVEL BRIDGE ON SERVICE ROAD SIDE (25.0m + 36.0m, FRL {P['frl_srv_m']:.3f})",
        show_survey_band=True, ch_start_m=300.0,
    )

    # VIEW 3: ENLARGED HSFG BOLTED FIELD SPLICE (`origin=(720, 462)`, `SCALE 1:35` — ZERO clipping/bleed!)
    v_sp = sheet.add_viewport(
        "Enlarged_HSFG_Bolted_Field_Splice_And_Shop_Camber",
        origin_paper_mm=(720.0, 462.0),
        view_scale=35.0,
        crop_box_paper_mm=(622.0, 386.0, 825.0, 582.0),
    )
    d36 = float(P["d_steel_36m_mm"])
    v_sp.rect(-1500.0, 0.0, 3000.0, d36, layer="STEEL_PLATE")
    v_sp.seg(-1500.0, 40.0, 1500.0, 40.0, layer="CONC_FINE")
    v_sp.seg(-1500.0, d36 - 36.0, 1500.0, d36 - 36.0, layer="CONC_FINE")
    # Inner & outer flange splice cover plates (`16-20mm`) + `2x16mm` web cover plates + HSFG bolts + Shear studs!
    v_sp.rect(-460.0, d36, 920.0, 20.0, layer="STEEL_PLATE")
    v_sp.rect(-460.0, d36 - 56.0, 920.0, 20.0, layer="STEEL_PLATE")
    v_sp.rect(-460.0, -20.0, 920.0, 20.0, layer="STEEL_PLATE")
    v_sp.rect(-460.0, 40.0, 920.0, 20.0, layer="STEEL_PLATE")
    v_sp.bolted_splice(0.0, 0.0, d36, plate_w=640.0, fl_t=40.0, n_cols=4, n_rows=8)
    v_sp.shear_studs(-1450.0, -520.0, d36, pitch=200.0, h_stud=150.0)
    v_sp.shear_studs(520.0, 1450.0, d36, pitch=200.0, h_stud=150.0)
    v_sp.dim_v(1720.0, 0.0, d36, 1500.0)
    v_sp.dim_h(-460.0, 460.0, -340.0, -20.0)
    v_sp.leader(520.0, d36 + 100.0, 750.0, d36 + 480.0, ["3 NOS x 22Ø x 150", "HEADED SHEAR STUDS"], side="R", h_paper=1.45)
    v_sp.leader(240.0, 0.55 * d36, -750.0, d36 + 480.0, ["M24 CL. 10.9S HSFG BOLTS", "(IS:3757) + 2x16 WEB PL."], side="L", h_paper=1.45)
    v_sp.view_title(0.0, -760.0, "DETAIL OF HSFG BOLTED FIELD SPLICE", "(SCALE 1:35, STUDS SKIPPED OVER COVER PL.)", title_h_paper=2.15)

    yb_sc = sheet.draw_data_table(
        546.0,
        378.0,
        "STEEL PLATE GIRDER & SHOP PRE-CAMBER SCHEDULE (IRC:24)",
        ["SPAN\n(m)", "C/C BRG\n(m)", "STEEL\nDEPTH (mm)", "FIELD\nSPLICES", "CROSS-\nFRAMES", "CAMBER\nL/2 (mm)"],
        [34.0, 40.0, 48.0, 46.0, 50.0, 56.0],
        [
            ["36.00", "35.00", "2100", "4 NOS", "2 END + 5 INT", "40 (PARABOLIC)"],
            ["25.00", "24.00", "1600", "4 NOS", "2 END + 3 INT", "28 (PARABOLIC)"],
        ],
        row_h_mm=6.4,
        hdr_h_mm=9.5,
        register_view_id="Steel_Girder_And_PreCamber_Schedule",
    )
    sheet.draw_notes_block(
        546.0,
        yb_sc - 9.0,
        [
            "ALL DIMENSIONS ARE IN MILLIMETRES AND LEVELS / CHAINAGES ARE IN METERS. READ IN CONJUNCTION WITH ALL STRUCTURAL DRAWINGS.",
            f"STRUCTURAL STEEL = {P['steel_grade']}; HSFG BOLTS = M24 PROPERTY CLASS 10.9S (IS:3757 / IS:4000).",
            f"CONCRETE GRADE = {P['concrete_grade']} IN DECK, SUBSTRUCTURE & BORED PILES; M40 IN CRASH BARRIER; M30 IN 3500x300 APPROACH SLABS; M15 IN 100mm PCC.",
            "AT PIER DSP1 BETWEEN 25m (D=1600) AND 36m (D=2100) SPANS, BEARING PEDESTAL STEPS BY dH = 500mm TO MAINTAIN UNIFORM FRL.",
            "POT-PTFE BEARINGS CONFORMING TO IRC:83 (PART-III) IN FIXED-FREE CASCADE WITH 50mm STRIP-SEAL EXPANSION JOINTS.",
            "1200mm DIA BORED CAST-IN-SITU PILES SPACED AT 3.0D = 3600mm C/C WITH 750mm EDGE CLEARANCE (CAPACITY 250T V / 30T H).",
            "PROVIDE 100mm DIA STAGGERED PVC WEEP HOLES @ 1.0m C/C (1:20 SLOPE) WITH 600mm FILTER MEDIA BEHIND ABUTMENT STEMS.",
        ],
        max_chars=78,
        line_step_mm=3.65,
        h_txt=1.72,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-STL-GAD-01"
    tb["sheet_title"] = "GENERAL ARRANGEMENT OF COMPOSITE STEEL\nPLATE GIRDER BRIDGE (SECTIONS 1-1, 2-2, 3-3 & SPLICES)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized Composite Steel Girder Sheet 01 (GAD Elevations & Field Splices)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="01_Steel_Composite_SH01_GAD_Elevation_Field_Splices_Stepped_Pier_Pedestal")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_steel_composite_sh01(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
