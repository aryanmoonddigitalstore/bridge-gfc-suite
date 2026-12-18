# -*- coding: utf-8 -*-
"""Standardized Sheet Template: RCC T-Girder Bridge — Sheet 02 Main Girder Dimension Details (`K-293` / `K-295` / `K-296` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_rcc_tgirder_sh02_main_girder_dimension_details_1to6_flare_zero_kink_haunch.py`
  - Bridge Type : Precast / Composite RCC T-Girder Bridge (`TBEAM`)
  - Sheet Role  : Sheet 02 — Longitudinal Main Girder Dimensional Details (Exact `y=bf_h` `1:6` Flare & `35mm` End-Block Haunch Line, Full-Height Diaphragm Cheeks, Exact `dia_t/cos(sk)` Skew Plan Width w/ 4-Pair Hidden Lines & Section Cuts `A-A..C-C`, Open-L `Section C-C` Cheeks w/ Zero Bogus Bar + `160/100` & `160/35` Crossfall Dims + `2.5%` Indicators, Balanced A1 Layout & Plain Engineering Notes)
  - Reference   : `002 Dimension Details.dxf` (`48/48` HD sub-crops audited, `K-299` 1-to-1 upgraded!)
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
from sheet_templates_lib.sht_rcc_tgirder_sh01_general_arrangement_skew_or_square_detail_x_end_thickening import (
    TBEAM_DEFAULT_PARAMS,
    compute_tbeam_derived,
)


def build_rcc_tgirder_sh02(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "02_RCC_TGirder_SH02_Main_Girder_Dimension_Details_1to6_Flare_ZeroKink_Haunch",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized RCC T-Girder Sheet 02 (Main Girder Concrete Dimensional Details)."""
    P = _deep_merge(TBEAM_DEFAULT_PARAMS, params)
    G = compute_tbeam_derived(P)
    L_brg, L_gir, L_eb, L_fl, L_mid = G["L_brg_sk"], G["L_gir"], G["L_eb"], G["L_flare"], G["L_mid"]
    c_sk, t_sk = G["cos_sk"], G["tan_sk"]
    ovh = float(P["girder_overhang_brg_mm"])
    D_gir = float(P["D_girder_mm"])
    B_tf, tf_cl = float(P["B_tf_mm"]), float(P["tf_cl_h_mm"])
    bw, B_bf = float(P["b_w_mid_mm"]), float(P["B_bf_mm"])
    bf_h, bf_sp = float(P["bf_vert_h_mm"]), float(P["bf_splay_h_mm"])
    th_mid, th_end = float(P["h_th_mid_mm"]), G["h_th_end"]
    dt_tf = 0.5 * B_tf * (float(P["crossfall_pct"]) / 100.0)  # 10.0 mm -> 140 left, 160 right!
    dia_t = float(P["diaphragm_thk_mm"])
    dx_dia = 0.5 * dia_t / c_sk  # EXACT skew half-width (`300 / (2*cos(26°)) = 166.9mm`, true 300mm perp. width!)

    # Rebalanced A1 layout: `1:35` Elevation & Plan on left/full-width top (`543mm` long — fills A1 cleanly!)
    sheet = ConsultantSheet(sheet_id="RCC_TGIRDER_SH02_DIMS", paper="A1", base_scale=35.0)

    # =========================================================================
    # VIEW 1: SECTIONAL ELEVATION A-A OF MAIN T-GIRDER (Top Full-Width, 1:35)
    # =========================================================================
    v_el = sheet.add_viewport(
        "Sectional_Elevation_AA_Main_Girder",
        origin_paper_mm=(42.0, 488.0),
        view_scale=35.0,
        crop_box_paper_mm=(12.0, 422.0, 620.0, 582.0),
    )
    v_el.poly([(0.0, 0.0), (L_gir, 0.0), (L_gir, D_gir), (0.0, D_gir)], closed=True, layer="CONC_CUT")
    v_el.seg(0.0, D_gir - tf_cl, L_gir, D_gir - tf_cl, layer="CONC_EDGE")
    # Horizontal `th_end = 35mm` haunch line across BOTH end blocks + continuous `bf_h = 250`!
    v_el.seg(0.0, D_gir - tf_cl - th_end, L_eb, D_gir - tf_cl - th_end, layer="CONC_FINE")
    v_el.seg(L_gir - L_eb, D_gir - tf_cl - th_end, L_gir, D_gir - tf_cl - th_end, layer="CONC_FINE")
    v_el.seg(L_eb + L_fl, D_gir - tf_cl - th_mid, L_gir - L_eb - L_fl, D_gir - tf_cl - th_mid, layer="CONC_FINE")
    v_el.seg(0.0, bf_h, L_gir, bf_h, layer="CONC_FINE")
    v_el.seg(L_eb + L_fl, bf_h + bf_sp, L_gir - L_eb - L_fl, bf_h + bf_sp, layer="CONC_FINE")
    # 3 horizontal bevel shading lines on mid-span haunches
    for fh in (0.25, 0.50, 0.75):
        v_el.seg(L_eb + L_fl, bf_h + fh * bf_sp, L_gir - L_eb - L_fl, bf_h + fh * bf_sp, layer="HATCH_FINE")
        v_el.seg(L_eb + L_fl, D_gir - tf_cl - fh * th_mid, L_gir - L_eb - L_fl, D_gir - tf_cl - fh * th_mid, layer="HATCH_FINE")

    # End & Intermediate Diaphragm cheeks extending cleanly UP TO `y = D_gir`!
    xm_g = 0.5 * L_gir
    for xc_d, hw_d in ((ovh, dx_dia), (xm_g, 0.5 * dia_t), (L_gir - ovh, dx_dia)):
        v_el.rect(xc_d - hw_d, bf_h, 2.0 * hw_d, D_gir - bf_h, layer="CONC_EDGE")
    v_el.dim_h(xm_g - 0.5 * dia_t, xm_g + 0.5 * dia_t, D_gir + 320.0, D_gir)
    # Centerlines cleanly ABOVE top dim chain (`D_gir + 1380` — ZERO collision!)
    v_el.centerline(ovh, -320.0, ovh, D_gir + 1320.0)
    v_el.centerline(L_gir - ovh, -320.0, L_gir - ovh, D_gir + 1320.0)
    v_el.centerline(xm_g, -320.0, xm_g, D_gir + 960.0)
    v_el.text(ovh, D_gir + 1400.0, "CL BRG./DIAPH.", h_paper=1.80, align="BC")
    v_el.text(L_gir - ovh, D_gir + 1400.0, "CL BRG./DIAPH.", h_paper=1.80, align="BC")
    v_el.text(xm_g, D_gir + 1040.0, "CL OF CROSS GIRDER", h_paper=1.80, align="BC")

    # Exact `1:6` web flare starting at `y = bf_h = 250` (NOT `y=0`!)
    for sgn, xe_in in ((1.0, L_eb), (-1.0, L_gir - L_eb)):
        xf_in = xe_in + sgn * L_fl
        v_el.seg(xe_in, bf_h, xe_in, D_gir - tf_cl - th_end, layer="CONC_EDGE")
        v_el.seg(xe_in, D_gir - tf_cl - th_end, xf_in, D_gir - tf_cl - th_mid, layer="CONC_EDGE")
        v_el.seg(xe_in, bf_h, xf_in, bf_h + bf_sp, layer="CONC_EDGE")
        for kf in range(1, 9):
            u = kf / 9.0
            xx = xe_in + sgn * u * L_fl
            v_el.seg(xx, bf_h + u * bf_sp, xx, D_gir - tf_cl - (th_end + u * (th_mid - th_end)), layer="CONC_FINE")

    v_el.dim_h(0.0, ovh, D_gir + 720.0, D_gir, outboard_side="L")
    v_el.dim_h(ovh, L_gir - ovh, D_gir + 720.0, D_gir, suffix="C/C OF BEARING")
    v_el.dim_h(L_gir - ovh, L_gir, D_gir + 720.0, D_gir, outboard_side="R")
    v_el.dim_h(0.0, L_eb, -440.0, 0.0)
    v_el.dim_h(L_eb, L_eb + L_fl, -440.0, 0.0)
    v_el.dim_h(L_eb + L_fl, xm_g, -440.0, 0.0)
    v_el.dim_h(xm_g, L_gir - L_eb - L_fl, -440.0, 0.0)
    v_el.dim_h(L_gir - L_eb - L_fl, L_gir - L_eb, -440.0, 0.0)
    v_el.dim_h(L_gir - L_eb, L_gir, -440.0, 0.0)
    v_el.dim_h(0.0, L_gir, -860.0, 0.0, suffix="OVERALL GIRDER LENGTH")
    v_el.dim_v(xm_g + 1650.0, 0.0, D_gir, xm_g + 1350.0)
    v_el.view_title(xm_g, -1350.0, "SECTIONAL ELEVATION A-A", "(SCALE 1:35)", title_h_paper=2.65)

    # =========================================================================
    # VIEW 2: TOP PLAN OF MAIN GIRDER (`dx_dia = 0.5*dia_t/cos(sk)` Exact Trig, 4-Pair Hidden Lines, Cuts A-A..C-C, 1:35)
    # =========================================================================
    v_pl = sheet.add_viewport(
        "Plan_Main_Girder_Flare_And_Skew_Cheeks",
        origin_paper_mm=(42.0, 344.0),
        view_scale=35.0,
        crop_box_paper_mm=(12.0, 276.0, 620.0, 420.0),
    )
    v_pl.rect(0.0, -0.5 * B_tf, L_gir, B_tf, layer="CONC_CUT")
    v_pl.centerline(-550.0, 0.0, L_gir + 550.0, 0.0)
    # Continuous hidden `±0.5*B_bf` (625mm) bottom-bulb edges full length + flared `±0.5*B_bf -> ±0.5*bw` web + slope lines!
    for sgn in (-1.0, 1.0):
        v_pl.seg(0.0, sgn * 0.5 * B_bf, L_gir, sgn * 0.5 * B_bf, layer="CONC_HIDDEN")
        v_pl.poly([
            (0.0, sgn * 0.5 * B_bf), (L_eb, sgn * 0.5 * B_bf), (L_eb + L_fl, sgn * 0.5 * bw),
            (L_gir - L_eb - L_fl, sgn * 0.5 * bw), (L_gir - L_eb, sgn * 0.5 * B_bf), (L_gir, sgn * 0.5 * B_bf),
        ], closed=False, layer="CONC_HIDDEN")
    # Exact Skew End Diaphragm Cheeks (`dx_dia = 0.5*dia_t/cos(sk)` -> exact `300mm` perp. width!) w/ zig-zag outer ends & skewed centerlines!
    for xb_c in (ovh, L_gir - ovh):
        y_ext = 0.85 * B_tf
        dx_s = y_ext * t_sk
        v_pl.poly([
            (xb_c - dx_dia - dx_s, y_ext), (xb_c + dx_dia - dx_s, y_ext),
            (xb_c + dx_dia + dx_s, -y_ext), (xb_c - dx_dia + dx_s, -y_ext),
        ], closed=True, layer="CONC_HIDDEN")
        v_pl.centerline(xb_c - dx_s * 1.15, y_ext * 1.15, xb_c + dx_s * 1.15, -y_ext * 1.15)
        v_pl.zig_zag_break(xb_c - dx_dia - dx_s - 40.0, y_ext, xb_c + dx_dia - dx_s + 40.0, y_ext)
        v_pl.zig_zag_break(xb_c - dx_dia + dx_s - 40.0, -y_ext, xb_c + dx_dia + dx_s + 40.0, -y_ext)
    v_pl.rect(xm_g - 0.5 * dia_t, -0.5 * B_tf, dia_t, B_tf, layer="CONC_EDGE")
    v_pl.dim_h(xm_g - 0.5 * dia_t, xm_g + 0.5 * dia_t, 0.5 * B_tf + 320.0, 0.5 * B_tf)
    v_pl.dim_v(xm_g + 2400.0, -0.5 * bw, 0.5 * bw, xm_g + 2400.0)
    # ALL 3 Section Cut Flags (`A-A`, `B-B`, `C-C`)!
    v_pl.section_cut_arrow(-480.0, 0.0, "A", dir_dx=0.0, dir_dy=1.0)
    v_pl.section_cut_arrow(L_gir + 480.0, 0.0, "A", dir_dx=0.0, dir_dy=1.0)
    v_pl.section_cut_arrow(xm_g - 1800.0, 0.5 * B_tf + 480.0, "B", dir_dx=1.0, dir_dy=0.0)
    v_pl.section_cut_arrow(xm_g - 1800.0, -0.5 * B_tf - 480.0, "B", dir_dx=1.0, dir_dy=0.0)
    v_pl.section_cut_arrow(ovh + 520.0, 0.5 * B_tf + 480.0, "C", dir_dx=1.0, dir_dy=0.0)
    v_pl.section_cut_arrow(ovh + 520.0, -0.5 * B_tf - 480.0, "C", dir_dx=1.0, dir_dy=0.0)

    v_pl.dim_v(L_gir + 380.0, -0.5 * B_bf, 0.5 * B_bf, L_gir)
    v_pl.dim_v(L_gir + 780.0, -0.5 * B_tf, 0.5 * B_tf, L_gir)
    # Full symmetric bottom chain (`500|1278|975|6759|6759|975|1278|500` + `OVERALL`)!
    v_pl.dim_h(0.0, ovh, -0.5 * B_tf - 520.0, -0.5 * B_tf)
    v_pl.dim_h(ovh, L_eb, -0.5 * B_tf - 520.0, -0.5 * B_tf)
    v_pl.dim_h(L_eb, L_eb + L_fl, -0.5 * B_tf - 520.0, -0.5 * B_tf)
    v_pl.dim_h(L_eb + L_fl, xm_g, -0.5 * B_tf - 520.0, -0.5 * B_tf)
    v_pl.dim_h(xm_g, L_gir - L_eb - L_fl, -0.5 * B_tf - 520.0, -0.5 * B_tf)
    v_pl.dim_h(L_gir - L_eb - L_fl, L_gir - L_eb, -0.5 * B_tf - 520.0, -0.5 * B_tf)
    v_pl.dim_h(L_gir - L_eb, L_gir - ovh, -0.5 * B_tf - 520.0, -0.5 * B_tf)
    v_pl.dim_h(L_gir - ovh, L_gir, -0.5 * B_tf - 520.0, -0.5 * B_tf)
    v_pl.dim_h(0.0, L_gir, -0.5 * B_tf - 950.0, -0.5 * B_tf, suffix="OVERALL")
    v_pl.leader(xm_g, -0.5 * B_tf, xm_g + 1200.0, -0.5 * B_tf - 1250.0, ["PRECAST PORTION OF", "INT. CROSS GIRDER"], side="R")
    v_pl.view_title(xm_g, -0.5 * B_tf - 1480.0, "TOP PLAN OF MAIN GIRDER", "(SCALE 1:35)", title_h_paper=2.65)

    # =========================================================================
    # VIEW 3: ENLARGED MID SECTION B-B & END SECTION C-C (1:20 — Open-L Cheeks, Exact `160/100` & `160/35` Right Dims, `2.5%` Slope!)
    # =========================================================================
    v_xs = sheet.add_viewport(
        "Enlarged_Mid_Section_BB_And_End_Section_CC",
        origin_paper_mm=(112.0, 96.0),
        view_scale=20.0,
        crop_box_paper_mm=(12.0, 46.0, 518.0, 272.0),
    )
    yl_tf = D_gir - dt_tf
    yr_tf = D_gir + dt_tf
    # 1) MID SECTION B-B (ox = 0)
    mid_pts = [
        (-0.5 * B_bf, 0.0), (0.5 * B_bf, 0.0), (0.5 * B_bf, bf_h),
        (0.5 * bw, bf_h + bf_sp), (0.5 * bw, D_gir - tf_cl - th_mid),
        (0.5 * B_tf, yr_tf - (tf_cl + dt_tf)), (0.5 * B_tf, yr_tf),
        (-0.5 * B_tf, yl_tf), (-0.5 * B_tf, yl_tf - (tf_cl - dt_tf)),
        (-0.5 * bw, D_gir - tf_cl - th_mid), (-0.5 * bw, bf_h + bf_sp), (-0.5 * B_bf, bf_h),
    ]
    v_xs.poly(mid_pts, closed=True, layer="CONC_CUT")
    v_xs.poly([(-0.5 * B_tf, yl_tf - (tf_cl - dt_tf)), (-0.5 * B_bf, bf_h)], closed=False, layer="CONC_FINE")
    v_xs.poly([(0.5 * B_tf, yr_tf - (tf_cl + dt_tf)), (0.5 * B_bf, bf_h)], closed=False, layer="CONC_FINE")
    # Centerline broken around `300` & `625` dims!
    v_xs.centerline(0.0, -100.0, 0.0, 0.44 * D_gir)
    v_xs.centerline(0.0, 0.60 * D_gir, 0.0, D_gir + 200.0)
    v_xs.text(0.0, D_gir + 70.0, f"<- {P['crossfall_pct']:.1f}% SLOPE", h_paper=1.45, align="BC")
    v_xs.dim_h(-0.5 * B_tf, 0.5 * B_tf, D_gir + 260.0, yr_tf)
    v_xs.dim_h(-0.5 * B_bf, 0.5 * B_bf, -190.0, 0.0)
    v_xs.dim_h(-0.5 * bw, 0.5 * bw, 0.52 * D_gir, 0.52 * D_gir)
    v_xs.dim_v(-0.5 * B_tf - 220.0, 0.0, bf_h, -0.5 * B_bf)
    v_xs.dim_v(-0.5 * B_tf - 220.0, bf_h, bf_h + bf_sp, -0.5 * B_bf)
    v_xs.dim_v(-0.5 * B_tf - 220.0, D_gir - tf_cl - th_mid, yl_tf - (tf_cl - dt_tf), -0.5 * B_tf)
    v_xs.dim_v(-0.5 * B_tf - 220.0, yl_tf - (tf_cl - dt_tf), yl_tf, -0.5 * B_tf)
    # Right crossfall dims `160` + `100` AND non-stabbing `1590` anchored cleanly!
    v_xs.dim_v(0.5 * B_tf + 220.0, D_gir - tf_cl - th_mid, yr_tf - (tf_cl + dt_tf), 0.5 * B_tf)
    v_xs.dim_v(0.5 * B_tf + 220.0, yr_tf - (tf_cl + dt_tf), yr_tf, 0.5 * B_tf)
    v_xs.dim_v(0.5 * B_tf + 560.0, 0.0, D_gir, 0.5 * B_bf, 0.5 * B_tf)
    v_xs.leader(0.5 * B_bf + 30.0, bf_h + 180.0, 0.5 * B_tf + 680.0, bf_h + 260.0, ["PRECAST PORTION OF", "INT. CROSS GIRDER"], side="R")
    v_xs.view_title(0.0, -440.0, "SECTION B-B (MID-SPAN)", "(SCALE 1:20)", title_h_paper=2.45)

    # 2) END SECTION C-C (ox = 4450): Open 3-point `L` cheeks (ZERO bogus horizontal bar across 35mm haunch!) + Right `160/35` dims!
    ox_e = 4450.0
    end_pts = [
        (ox_e - 0.5 * B_bf, 0.0), (ox_e + 0.5 * B_bf, 0.0),
        (ox_e + 0.5 * B_bf, D_gir - tf_cl - th_end),
        (ox_e + 0.5 * B_tf, yr_tf - (tf_cl + dt_tf)), (ox_e + 0.5 * B_tf, yr_tf),
        (ox_e - 0.5 * B_tf, yl_tf), (ox_e - 0.5 * B_tf, yl_tf - (tf_cl - dt_tf)),
        (ox_e - 0.5 * B_bf, D_gir - tf_cl - th_end),
    ]
    v_xs.poly(end_pts, closed=True, layer="CONC_CUT")
    # Open 3-point L polylines for precast end cross-girder cheeks (NO closed rect crossing 35mm haunch!)
    v_xs.poly([(ox_e - 0.5 * B_tf, yl_tf - (tf_cl - dt_tf)), (ox_e - 0.5 * B_tf, bf_h), (ox_e - 0.5 * B_bf, bf_h)], closed=False, layer="CONC_FINE")
    v_xs.poly([(ox_e + 0.5 * B_tf, yr_tf - (tf_cl + dt_tf)), (ox_e + 0.5 * B_tf, bf_h), (ox_e + 0.5 * B_bf, bf_h)], closed=False, layer="CONC_FINE")
    v_xs.centerline(ox_e, -100.0, ox_e, D_gir + 200.0)
    v_xs.text(ox_e, D_gir + 70.0, f"<- {P['crossfall_pct']:.1f}% SLOPE", h_paper=1.45, align="BC")
    v_xs.dim_h(ox_e - 0.5 * B_tf, ox_e + 0.5 * B_tf, D_gir + 260.0, yr_tf)
    v_xs.dim_h(ox_e - 0.5 * B_bf, ox_e + 0.5 * B_bf, -190.0, 0.0)
    v_xs.dim_v(ox_e - 0.5 * B_tf - 220.0, D_gir - tf_cl - th_end, yl_tf - (tf_cl - dt_tf), ox_e - 0.5 * B_tf, short_outboard=True)
    v_xs.dim_v(ox_e - 0.5 * B_tf - 220.0, yl_tf - (tf_cl - dt_tf), yl_tf, ox_e - 0.5 * B_tf)
    v_xs.dim_v(ox_e + 0.5 * B_tf + 220.0, D_gir - tf_cl - th_end, yr_tf - (tf_cl + dt_tf), ox_e + 0.5 * B_tf, short_outboard=True)
    v_xs.dim_v(ox_e + 0.5 * B_tf + 220.0, yr_tf - (tf_cl + dt_tf), yr_tf, ox_e + 0.5 * B_tf)
    v_xs.dim_v(ox_e + 0.5 * B_tf + 560.0, 0.0, D_gir, ox_e + 0.5 * B_bf, ox_e + 0.5 * B_tf)
    v_xs.leader(ox_e + 0.5 * B_tf, bf_h + 180.0, ox_e + 0.5 * B_tf + 680.0, bf_h + 260.0, ["PRECAST PORTION OF", "END CROSS GIRDER"], side="R")
    v_xs.view_title(ox_e, -440.0, "SECTION C-C (END BLOCK)", "(SCALE 1:20)", title_h_paper=2.45)

    # =========================================================================
    # VIEW 4: BALANCED RIGHT TOWER — SUMMARY SCHEDULE & PLAIN ENGINEERING NOTES (x = 626..825!)
    # =========================================================================
    yb_tbl = sheet.draw_data_table(
        626.0,
        568.0,
        "PARAMETRIC MAIN GIRDER DIMENSION SUMMARY",
        ["PARAMETER", "END BLOCK", "1:6 FLARE", "MID-SPAN"],
        [66.0, 44.0, 44.0, 46.0],
        [
            ["ZONE LEN (mm)", f"{int(L_eb)}", f"{int(L_fl)}", f"{int(L_mid)}"],
            ["TOP FLG (mm)", f"{int(B_tf)}", f"{int(B_tf)}", "800 (140/160)"],
            ["TOP HAUNCH", f"{th_end:.0f}mm", f"{th_end:.0f}-{th_mid:.0f}", f"{th_mid:.0f}mm"],
            ["WEB THK (mm)", f"{int(B_bf)}", f"{int(B_bf)}-{int(bw)}", f"{int(bw)}"],
            ["BOT BULB", f"{int(B_bf)} SOLID", "TAPER", f"{int(B_bf)}x{int(bf_h+bf_sp)}"],
        ],
        row_h_mm=6.6,
        hdr_h_mm=7.4,
        h_txt=1.52,
        register_view_id="Parametric_Girder_Dimension_Summary",
    )
    sheet.draw_notes_block(
        626.0,
        yb_tbl - 14.0,
        [
            "ALL DIMENSIONS ARE IN MILLIMETERS. DO NOT SCALE DIMENSIONS.",
            f"TOP HAUNCH MAINTAINS CONSTANT 1:2.5 SLOPE ACROSS FLARE ZONE ({th_end:.0f}mm AT END BLOCK TO {th_mid:.0f}mm AT MID-SPAN WITH ZERO KINK).",
            f"WEB THICKENS AT EXACT 1:6 HORIZONTAL FLARE ({int(L_fl)}mm TRANSITION FROM {int(bw)}mm WEB TO {int(B_bf)}mm END BLOCK).",
            "END DIAPHRAGM CHEEKS ARE SKEWED AT BRIDGE SKEW ANGLE MAINTAINING TRUE 300mm PERPENDICULAR THICKNESS.",
            "TOP SURFACE OF PRECAST FLANGE SHALL BE LEFT ROUGHENED (6mm AMPLITUDE) FOR COMPOSITE ACTION WITH CAST-IN-SITU DECK SLAB.",
            f"CONCRETE GRADE FOR PRECAST GIRDER = {P['concrete_girder']}; CLEAR COVER = 40mm; REBAR = {P['rebar_grade']} (IS:1786).",
        ],
        max_chars=52,
        line_step_mm=3.75,
        h_txt=1.72,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-TBM-GIR-02"
    tb["sheet_title"] = f"DIMENSIONAL DETAILS OF PRECAST\nRCC LONGITUDINAL T-GIRDER\n(OVERALL LENGTH = {L_gir/1000.0:.3f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized RCC T-Girder Sheet 02 (Main Girder Dimension Details)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="02_RCC_TGirder_SH02_Main_Girder_Dimension_Details_1to6_Flare_ZeroKink_Haunch")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_rcc_tgirder_sh02(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
