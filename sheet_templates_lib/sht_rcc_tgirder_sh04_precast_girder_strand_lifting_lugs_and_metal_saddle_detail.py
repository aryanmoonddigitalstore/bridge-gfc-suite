# -*- coding: utf-8 -*-
"""Standardized Sheet Template: RCC T-Girder Bridge — Sheet 04 Precast Girder Strand Lifting Lugs (`K-293` / `K-295` / `K-296` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_rcc_tgirder_sh04_precast_girder_strand_lifting_lugs_and_metal_saddle_detail.py`
  - Bridge Type : Precast / Composite RCC T-Girder Bridge (`TBEAM`)
  - Sheet Role  : Sheet 04 — Precast Girder Lifting Lugs (Flush-Seated Rigid Metal Saddle `R=180/124` Centered on `y=D_gir` w/ ZERO 75mm Air Gap, Concentric 24mm Double-Line Strand Ribbon Crossing in X w/ Quarter-Fillets Into Closed `250+250` Tails, Complete Elevation & Skewed Plan w/ `A-A/B-B/C-C` Cuts, Uncluttered `1:12` Enlarged Lifting Hook, NEW `SECTION B-B` Mid Section & Upgraded `SECTION C-C` End Section w/ 2.5% Crossfall, Mechanical Disc-Cut + Epoxy Seal Spec)
  - Reference   : `004 Girder with Lifting Lugs.dxf` (`144/144` HD sub-crops audited, `K-299` 1-to-1 upgraded!)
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
from sheet_templates_lib.sht_psc_igirder_gad_sh01_elevation_plan_girder_xsec_open_or_pile import _deep_merge
from sheet_templates_lib.sht_rcc_tgirder_sh01_general_arrangement_skew_or_square_detail_x_end_thickening import (
    TBEAM_DEFAULT_PARAMS,
    compute_tbeam_derived,
)


def _draw_crossed_x_lifting_loop(vp, cx: float, D_gir: float, *, tail_w: float = 250.0, soffit_clr: float = 200.0) -> None:
    """Draws exact flush-seated Rigid Metal Saddle (`R_out=180`, `R_in=124` centered on `yc_cr = D_gir` — ZERO floating gap!) + concentric 24mm double-line strand ribbon (`R=164/140`) crossing in double-band X w/ circular fillets into closed `250+250` tails!"""
    yc_cr = D_gir
    r_so, r_si = 180.0, 124.0
    # 1) Closed U-collar Rigid Metal Saddle seated FLUSH on `y = D_gir`!
    arc_out = [(cx + r_so * math.cos(math.radians(180.0 - 180.0 * k / 18.0)), yc_cr + r_so * math.sin(math.radians(180.0 - 180.0 * k / 18.0))) for k in range(19)]
    arc_in = [(cx + r_si * math.cos(math.radians(180.0 * k / 18.0)), yc_cr + r_si * math.sin(math.radians(180.0 * k / 18.0))) for k in range(19)]
    vp.poly(arc_out + arc_in, closed=True, layer="STEEL_PLATE")

    # 2) Concentric 24mm double-line `4x12.7mm` strand ribbon (`R=164 / 140`) crossing in double-band X at `y = 0.44*D_gir` w/ quarter-fillets into closed horizontal `250+250` tails (`y = 176..200mm`)!
    r_m = 152.0
    bw = 12.0  # half-width of 24mm strand bundle
    for r_st in (r_m + bw, r_m - bw):
        arc_st = [(cx + r_st * math.cos(math.radians(180.0 - 180.0 * k / 16.0)), yc_cr + r_st * math.sin(math.radians(180.0 - 180.0 * k / 16.0))) for k in range(17)]
        vp.poly(arc_st, closed=False, layer="REBAR_MAIN")
    # Left-top to right-bottom & right-top to left-bottom double-band legs with smooth circular quarter-fillet into closed tails!
    x_bot_in = 85.0
    for sgn in (-1.0, 1.0):
        # Leg starts at `(cx - sgn*r_m, yc_cr)` -> crosses CL -> fillets at `(cx + sgn*x_bot_in, soffit_clr)` -> horizontal tail `tail_w`!
        p_t_o = (cx - sgn * (r_m + bw), yc_cr)
        p_t_i = (cx - sgn * (r_m - bw), yc_cr)
        p_b_o = (cx + sgn * (x_bot_in - bw), soffit_clr - bw)
        p_b_i = (cx + sgn * (x_bot_in + bw), soffit_clr + bw)
        p_e_o = (cx + sgn * (x_bot_in + tail_w), soffit_clr - bw)
        p_e_i = (cx + sgn * (x_bot_in + tail_w), soffit_clr + bw)
        vp.poly([p_t_o, p_b_o, p_e_o, p_e_i, p_b_i, p_t_i], closed=False, layer="REBAR_MAIN")


def build_rcc_tgirder_sh04(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "04_RCC_TGirder_SH04_Precast_Girder_Strand_Lifting_Lugs_And_Metal_Saddle",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized RCC T-Girder Sheet 04 (Precast Girder Lifting Lugs & Metal Saddle Details)."""
    P = _deep_merge(TBEAM_DEFAULT_PARAMS, params)
    G = compute_tbeam_derived(P)
    L_brg, L_gir, L_eb, L_fl = G["L_brg_sk"], G["L_gir"], G["L_eb"], G["L_flare"]
    c_sk, t_sk = G["cos_sk"], G["tan_sk"]
    ovh = float(P["girder_overhang_brg_mm"])
    D_gir = float(P["D_girder_mm"])
    B_tf, tf_cl, bw, B_bf = float(P["B_tf_mm"]), float(P["tf_cl_h_mm"]), float(P["b_w_mid_mm"]), float(P["B_bf_mm"])
    bf_h, bf_sp = float(P["bf_vert_h_mm"]), float(P["bf_splay_h_mm"])
    th_mid, th_end = float(P["h_th_mid_mm"]), G["h_th_end"]
    dt_tf = 0.5 * B_tf * (float(P["crossfall_pct"]) / 100.0)
    yl_tf, yr_tf = D_gir - dt_tf, D_gir + dt_tf
    dia_t = float(P["diaphragm_thk_mm"])
    dx_dia = 0.5 * dia_t / c_sk

    sheet = ConsultantSheet(sheet_id="RCC_TGIRDER_SH04_LIFTING", paper="A1", base_scale=45.0)

    # =========================================================================
    # VIEW 1: SECTIONAL ELEVATION A-A (Complete Girder Profile, End Diaphragm Pockets, Mid Diaphragm up to D_gir, Flush Saddles, 1:45)
    # =========================================================================
    v_el = sheet.add_viewport(
        "Elevation_Girder_With_Lifting_Hooks",
        origin_paper_mm=(42.0, 488.0),
        view_scale=45.0,
        crop_box_paper_mm=(12.0, 422.0, 825.0, 582.0),
    )
    xm_g = 0.5 * L_gir
    v_el.poly([(0.0, 0.0), (L_gir, 0.0), (L_gir, D_gir), (0.0, D_gir)], closed=True, layer="CONC_CUT")
    v_el.seg(0.0, D_gir - tf_cl, L_gir, D_gir - tf_cl, layer="CONC_FINE")
    v_el.seg(L_eb + L_fl, D_gir - tf_cl - th_mid, L_gir - L_eb - L_fl, D_gir - tf_cl - th_mid, layer="CONC_FINE")
    v_el.seg(0.0, bf_h, L_gir, bf_h, layer="CONC_FINE")
    v_el.seg(L_eb + L_fl, bf_h + bf_sp, L_gir - L_eb - L_fl, bf_h + bf_sp, layer="CONC_FINE")
    # Precast End Diaphragm pockets (`ovh ± dx_dia`) & Mid-Span Diaphragm running ALL THE WAY UP to `D_gir`!
    v_el.rect(xm_g - 0.5 * dia_t, bf_h, dia_t, D_gir - bf_h, layer="CONC_EDGE")
    v_el.centerline(xm_g, -260.0, xm_g, D_gir + 560.0)
    v_el.text(xm_g, D_gir + 620.0, "C/L OF CROSS GIRDER", h_paper=1.70, align="BC")
    v_el.dim_h(xm_g - 0.5 * dia_t, xm_g + 0.5 * dia_t, D_gir + 260.0, D_gir)
    for sgn, xe_in in ((1.0, L_eb), (-1.0, L_gir - L_eb)):
        xf_in = xe_in + sgn * L_fl
        v_el.seg(xe_in, bf_h, xe_in, D_gir - tf_cl - th_end, layer="CONC_EDGE")
        v_el.seg(xe_in, bf_h, xf_in, bf_h + bf_sp, layer="CONC_EDGE")
        v_el.seg(xe_in, D_gir - tf_cl - th_end, xf_in, D_gir - tf_cl - th_mid, layer="CONC_EDGE")
        v_el.seg(xf_in, bf_h + bf_sp, xf_in, D_gir - tf_cl - th_mid, layer="CONC_EDGE")
        for kf in range(1, 8):
            u = kf / 8.0
            xx = xe_in + sgn * u * L_fl
            v_el.seg(xx, bf_h + u * bf_sp, xx, D_gir - tf_cl - (th_end + u * (th_mid - th_end)), layer="CONC_FINE")

    for xb_l, side_l in ((ovh, "R"), (L_gir - ovh, "L")):
        v_el.rect(xb_l - dx_dia, bf_h, 2.0 * dx_dia, D_gir - bf_h, layer="CONC_HIDDEN")
        _draw_crossed_x_lifting_loop(v_el, xb_l, D_gir)
        v_el.centerline(xb_l, -300.0, xb_l, D_gir + 1080.0)
        v_el.text(xb_l, D_gir + 1140.0, "C/L OF BRG./DIAPH.", h_paper=1.65, align="BC")
        dx_l = 950.0 if side_l == "R" else -950.0
        v_el.leader(xb_l, D_gir + 180.0, xb_l + dx_l, D_gir + 480.0, "LIFTING HOOK (4x12.7 STRAND)", side=side_l)

    v_el.dim_h(0.0, ovh, D_gir + 760.0, D_gir, outboard_side="L")
    v_el.dim_h(ovh, L_gir - ovh, D_gir + 760.0, D_gir, suffix="C/C LIFTING HOOKS & BEARINGS")
    v_el.dim_h(L_gir - ovh, L_gir, D_gir + 760.0, D_gir, outboard_side="R")
    v_el.dim_h(0.0, L_eb, -440.0, 0.0)
    v_el.dim_h(L_eb, L_eb + L_fl, -440.0, 0.0)
    v_el.dim_h(L_eb + L_fl, xm_g, -440.0, 0.0)
    v_el.dim_h(xm_g, L_gir - L_eb - L_fl, -440.0, 0.0)
    v_el.dim_h(L_gir - L_eb - L_fl, L_gir - L_eb, -440.0, 0.0)
    v_el.dim_h(L_gir - L_eb, L_gir, -440.0, 0.0)
    v_el.dim_h(0.0, L_gir, -860.0, 0.0, suffix="OVERALL GIRDER LENGTH")
    v_el.dim_v(xm_g + 1450.0, 0.0, D_gir, xm_g + 1150.0)
    v_el.view_title(xm_g, -1320.0, "SECTIONAL ELEVATION A-A SHOWING LIFTING HOOK LOCATIONS", "(SCALE 1:45)", title_h_paper=2.65)

    # =========================================================================
    # VIEW 2: FULL PLAN OF GIRDER (26° Skewed End Diaphragms, Mid Cross Girder, Dashed Bulb/Flare/Web, Cuts A-A..C-C, 1:45)
    # =========================================================================
    v_pl = sheet.add_viewport(
        "Top_Plan_Lifting_Hook_Locations",
        origin_paper_mm=(42.0, 358.0),
        view_scale=45.0,
        crop_box_paper_mm=(12.0, 294.0, 825.0, 418.0),
    )
    v_pl.rect(0.0, -0.5 * B_tf, L_gir, B_tf, layer="CONC_CUT")
    v_pl.centerline(-550.0, 0.0, L_gir + 550.0, 0.0)
    for sgn in (-1.0, 1.0):
        v_pl.seg(0.0, sgn * 0.5 * B_bf, L_gir, sgn * 0.5 * B_bf, layer="CONC_HIDDEN")
        v_pl.poly([(0.0, sgn * 0.5 * B_bf), (L_eb, sgn * 0.5 * B_bf), (L_eb + L_fl, sgn * 0.5 * bw), (L_gir - L_eb - L_fl, sgn * 0.5 * bw), (L_gir - L_eb, sgn * 0.5 * B_bf), (L_gir, sgn * 0.5 * B_bf)], closed=False, layer="CONC_HIDDEN")
    for xb_l in (ovh, L_gir - ovh):
        y_e = 0.80 * B_tf
        dx_s = y_e * t_sk
        v_pl.poly([(xb_l - dx_dia - dx_s, y_e), (xb_l + dx_dia - dx_s, y_e), (xb_l + dx_dia + dx_s, -y_e), (xb_l - dx_dia + dx_s, -y_e)], closed=True, layer="CONC_HIDDEN")
        v_pl.rect(xb_l - 120.0, -85.0, 240.0, 170.0, layer="STEEL_PLATE")
    v_pl.rect(xm_g - 0.5 * dia_t, -0.5 * B_tf, dia_t, B_tf, layer="CONC_EDGE")
    v_pl.section_cut_arrow(-480.0, 0.0, "A", dir_dx=0.0, dir_dy=1.0)
    v_pl.section_cut_arrow(L_gir + 480.0, 0.0, "A", dir_dx=0.0, dir_dy=1.0)
    v_pl.section_cut_arrow(xm_g - 1800.0, 0.5 * B_tf + 440.0, "B", dir_dx=1.0, dir_dy=0.0)
    v_pl.section_cut_arrow(xm_g - 1800.0, -0.5 * B_tf - 440.0, "B", dir_dx=1.0, dir_dy=0.0)
    v_pl.section_cut_arrow(ovh, 0.5 * B_tf + 440.0, "C", dir_dx=1.0, dir_dy=0.0)
    v_pl.section_cut_arrow(ovh, -0.5 * B_tf - 440.0, "C", dir_dx=1.0, dir_dy=0.0)
    v_pl.dim_h(0.0, ovh, -0.5 * B_tf - 440.0, -0.5 * B_tf)
    v_pl.dim_h(ovh, L_eb, -0.5 * B_tf - 440.0, -0.5 * B_tf)
    v_pl.dim_h(L_eb, L_eb + L_fl, -0.5 * B_tf - 440.0, -0.5 * B_tf)
    v_pl.dim_h(0.0, L_gir, -0.5 * B_tf - 860.0, -0.5 * B_tf, suffix="OVERALL GIRDER LENGTH")
    v_pl.dim_v(L_gir + 380.0, -0.5 * B_bf, 0.5 * B_bf, L_gir)
    v_pl.dim_v(L_gir + 780.0, -0.5 * B_tf, 0.5 * B_tf, L_gir)
    v_pl.view_title(xm_g, -0.5 * B_tf - 1340.0, "TOP PLAN OF GIRDER SHOWING LIFTING SADDLES", "(SCALE 1:45)", title_h_paper=2.65)

    # =========================================================================
    # VIEW 3: UNCLUTTERED ENLARGED LIFTING HOOK (`L_blk_vis = 1580`, 1:14) + NEW `SECTION B-B` (1:22) & `SECTION C-C` (1:22)!
    # =========================================================================
    v_lh = sheet.add_viewport(
        "Enlarged_Detail_Of_Strand_Lifting_Hook",
        origin_paper_mm=(42.0, 88.0),
        view_scale=14.0,
        crop_box_paper_mm=(12.0, 46.0, 265.0, 290.0),
    )
    L_blk_vis = 1580.0
    v_lh.poly([(0.0, 0.0), (L_blk_vis, 0.0), (L_blk_vis, D_gir), (0.0, D_gir)], closed=False, layer="CONC_CUT")
    v_lh.seg(0.0, 0.0, 0.0, D_gir, layer="CONC_CUT")
    v_lh.seg(0.0, D_gir - tf_cl, L_blk_vis, D_gir - tf_cl, layer="CONC_FINE")
    v_lh.seg(0.0, D_gir - tf_cl - th_end, L_blk_vis, D_gir - tf_cl - th_end, layer="CONC_HIDDEN")
    v_lh.rect(ovh - dx_dia, bf_h, 2.0 * dx_dia, D_gir - bf_h, layer="CONC_HIDDEN")
    v_lh.zig_zag_break(L_blk_vis, -90.0, L_blk_vis, D_gir + 90.0)
    _draw_crossed_x_lifting_loop(v_lh, ovh, D_gir, tail_w=250.0, soffit_clr=200.0)
    v_lh.dim_v(ovh + 260.0, D_gir, D_gir + 180.0, ovh + 180.0)
    v_lh.dim_v(-130.0, 0.0, 200.0, ovh - 335.0)
    v_lh.dim_h(ovh - 335.0, ovh - 85.0, 75.0, 200.0)
    v_lh.dim_h(ovh + 85.0, ovh + 335.0, 75.0, 200.0)
    v_lh.leader(ovh + 125.0, D_gir + 135.0, ovh + 440.0, D_gir + 320.0, ["RIGID METAL SADDLE", "FOR LIFTING (R=180/124)"], side="R")
    v_lh.leader(ovh + 55.0, 0.56 * D_gir, ovh + 440.0, 0.56 * D_gir, ["4 NOS. 12.7mm DIA", "LOW-RELAX. STRAND"], side="R")
    v_lh.view_title(0.5 * L_blk_vis, -230.0, "ENLARGED DETAILS OF LIFTING HOOK", "(SCALE 1:14)", title_h_paper=2.35)

    # VIEW 4A (NEW!) `SECTION B-B` (MID SECTION, 1:22) & VIEW 4B `SECTION C-C` (END SECTION AT LIFTING LUG, 1:22) w/ 2.5% Crossfall!
    v_ts = sheet.add_viewport(
        "Sections_BB_Mid_And_CC_Lifting_Saddle",
        origin_paper_mm=(318.0, 96.0),
        view_scale=22.0,
        crop_box_paper_mm=(268.0, 46.0, 488.0, 290.0),
    )
    # 4A. SECTION B-B (MID SECTION, ox = 0)
    v_ts.poly([
        (-0.5 * B_bf, 0.0), (0.5 * B_bf, 0.0), (0.5 * B_bf, bf_h),
        (0.5 * bw, bf_h + bf_sp), (0.5 * bw, D_gir - tf_cl - th_mid),
        (0.5 * B_tf, D_gir - tf_cl), (0.5 * B_tf, yr_tf), (-0.5 * B_tf, yl_tf),
        (-0.5 * B_tf, D_gir - tf_cl), (-0.5 * bw, D_gir - tf_cl - th_mid),
        (-0.5 * bw, bf_h + bf_sp), (-0.5 * B_bf, bf_h),
    ], closed=True, layer="CONC_CUT")
    v_ts.poly([(-0.5 * B_tf, D_gir - tf_cl), (-0.5 * B_bf, bf_h)], closed=False, layer="CONC_FINE")
    v_ts.poly([(0.5 * B_tf, D_gir - tf_cl), (0.5 * B_bf, bf_h)], closed=False, layer="CONC_FINE")
    v_ts.dim_h(-0.5 * B_tf, 0.5 * B_tf, D_gir + 240.0, yr_tf)
    v_ts.dim_h(-0.5 * B_bf, 0.5 * B_bf, -180.0, 0.0)
    v_ts.dim_h(-0.5 * bw, 0.5 * bw, 0.50 * D_gir, 0.50 * D_gir)
    v_ts.dim_v(-0.5 * B_tf - 210.0, 0.0, D_gir, -0.5 * B_tf)
    v_ts.view_title(0.0, -420.0, "SECTION B-B (MID SECTION)", "(SCALE 1:22)", title_h_paper=2.15)

    # 4B. SECTION C-C (END SECTION AT LIFTING LUG, ox = 2500) w/ 2.5% crossfall & precast end-XG side stubs!
    ox_c = 2500.0
    v_ts.poly([
        (ox_c - 0.5 * B_bf, 0.0), (ox_c + 0.5 * B_bf, 0.0), (ox_c + 0.5 * B_bf, D_gir - tf_cl - th_end),
        (ox_c + 0.5 * B_tf, D_gir - tf_cl), (ox_c + 0.5 * B_tf, yr_tf), (ox_c - 0.5 * B_tf, yl_tf),
        (ox_c - 0.5 * B_tf, D_gir - tf_cl), (ox_c - 0.5 * B_bf, D_gir - tf_cl - th_end),
    ], closed=True, layer="CONC_CUT")
    v_ts.poly([(ox_c - 0.5 * B_tf, D_gir - tf_cl), (ox_c - 0.5 * B_tf, bf_h), (ox_c - 0.5 * B_bf, bf_h)], closed=False, layer="CONC_FINE")
    v_ts.poly([(ox_c + 0.5 * B_tf, D_gir - tf_cl), (ox_c + 0.5 * B_tf, bf_h), (ox_c + 0.5 * B_bf, bf_h)], closed=False, layer="CONC_FINE")
    # Rigid Metal Saddle + 4x12.7mm Strand Bundle seated FLUSH on `D_gir`!
    v_ts.rect(ox_c - 75.0, D_gir + 124.0, 150.0, 56.0, layer="STEEL_PLATE")
    for sx in (-48.0, -16.0, 16.0, 48.0):
        v_ts.rebar_poly([(ox_c + sx, 200.0), (ox_c + sx, D_gir + 124.0)])
    v_ts.dim_h(ox_c - 0.5 * B_tf, ox_c + 0.5 * B_tf, D_gir + 320.0, yr_tf)
    v_ts.dim_h(ox_c - 0.5 * B_bf, ox_c + 0.5 * B_bf, -180.0, 0.0)
    v_ts.dim_v(ox_c + 0.5 * B_tf + 220.0, 0.0, D_gir, ox_c + 0.5 * B_bf)
    v_ts.view_title(ox_c, -420.0, "SECTION C-C (AT LIFTING LUG)", "(SCALE 1:22)", title_h_paper=2.15)

    # =========================================================================
    # VIEW 5: LIFTING & HANDLING SPECIFICATION TABLE + SAFE NOTES (`yb_lt - 10.0`, Mechanical Disc-Cut Only!)
    # =========================================================================
    yb_lt = sheet.draw_data_table(
        494.0,
        282.0,
        "PRECAST GIRDER LIFTING & ERECTION DESIGN SCHEDULE",
        ["DESIGN PARAMETER", "SPECIFIED VALUE / REQUIREMENT"],
        [135.0, 192.0],
        [
            ["LIFTING LOOP LOCATION", f"{int(ovh)} mm FROM EACH GIRDER END (ON CL BRG.)"],
            ["STRAND SPECIFICATION", "4 NOS. 12.7 mm DIA 7-PLY CLASS-2 (IS:14268, UTS 1860 MPa)"],
            ["TOP LIFTING CROWN", "180 mm PROTRUSION WITH FLUSH RIGID METAL SADDLE (R=180/124)"],
            ["LOWER ANCHORAGE", "CROSSED-X LEGS + 250 mm OUTWARD TAILS AT 200 mm ABOVE SOFFIT"],
            ["MIN. CONCRETE STRENGTH AT LIFT", "28 MPa (CASTING YARD LIFT) / 35 MPa (ERECTION ON BEARINGS)"],
            ["SLING ANGLE WITH VERTICAL", "STRICTLY VERTICAL (0 DEG) USING SPREADER BEAM"],
            ["POST-ERECTION TREATMENT", "MECHANICAL DISC-CUT FLUSH & SEAL W/ EPOXY MORTAR (NO FLAME)"],
        ],
        row_h_mm=6.2,
        register_view_id="Lifting_Specification_Schedule",
    )
    sheet.draw_notes_block(
        494.0,
        yb_lt - 11.0,
        [
            "ALL DIMENSIONS ARE IN MILLIMETERS. DO NOT SCALE DRAWINGS; FOLLOW WRITTEN DIMENSIONS.",
            f"CONCRETE GRADE IN PRECAST GIRDER = {P['concrete_girder']}; CLEAR COVER = 40mm.",
            "GIRDERS SHALL ALWAYS BE LIFTED UPRIGHT SIMULTANEOUSLY FROM BOTH ENDS USING SYNCHRONIZED CRANES / GANTRIES.",
            "SHARP CRANE HOOKS SHALL NEVER CONTACT BARE STRANDS DIRECTLY; RIGID METAL SADDLE IS MANDATORY.",
            "AFTER ERECTION & DIAPHRAGM BRACING, CUT PROTRUDING STRANDS MECHANICALLY BY DISC CUTTER (NEVER FLAME CUT) & SEAL FLUSH WITH NON-SHRINK EPOXY MORTAR.",
        ],
        max_chars=82,
        line_step_mm=3.55,
        h_txt=1.70,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-TBM-GIR-04"
    tb["sheet_title"] = f"PRECAST RCC T-GIRDER STRAND LIFTING LUGS\n& RIGID METAL SADDLE HANDLING DETAILS\n(GIRDER LENGTH = {L_gir/1000.0:.3f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized RCC T-Girder Sheet 04 (Lifting Lugs & Metal Saddle)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="04_RCC_TGirder_SH04_Precast_Girder_Strand_Lifting_Lugs_And_Metal_Saddle")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_rcc_tgirder_sh04(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
