# -*- coding: utf-8 -*-
"""Standardized Sheet Template: PSC I-Girder Bridge — Substructure Sheet 03 (`K-293` / `K-295`).

Filename Purpose (Self-Descriptive):
  `sht_psc_igirder_sub_sh03_abutment_dimensions_cap_footing_stoppers_open_or_pile.py`
  - Bridge Type : Precast Post-Tensioned PSC I-Girder Bridge (`PSCI`)
  - Sheet Role  : Substructure Sheet 03 — Complete Concrete Dimensional Details of Abutment, Return Wall, Cap, Pedestals & Seismic Stoppers
  - Reference   : `03_Dimension_Detail_of_Abutment` (`175/175` HD sub-crops audited, consultant cap-width contradiction auto-resolved)
  - Views Drawn :
      1. `SECTION A-A` (`1:60`) — Longitudinal Cross-Section through Abutment, Dirt Wall, 300x300 Corbel, Return Wall & Open/Pile Foundation
      2. `SECTION B-B` (`1:75`) — Transverse Front View showing Pedestals `h1..hn`, Hatched Seismic Stoppers, Battered Return Walls & Weep Holes
      3. `SECTION C-C` (`1:75`) — Return Wall Cross-Section (`450 -> 850` Earth-Face Batter + `600mm` Honeycomb Filter Media)
      4. `ABUTMENT CAP (A1/A2)` (`1:75`) — Plan of Cap, Pedestals, Jacking Axes & Stoppers
      5. `PLAN SHOWING DIMENSION DETAIL OF ABUTMENT FOOTING / PILE CAP` (`1:75`) — `300x300` Corner Haunches (`open_raft` <-> `bored_pile`)
      6. `LONGITUDINAL & TRANSVERSE SEISMIC STOPPERS` (`1:40` Plans + `SECTION X-X` & `SECTION Y-Y`)
      7. `DETAIL OF 14mm ELASTOMER PAD` (`1:5`) + `PEDESTAL DETAILS` Table + `LEVELS` Table + `NOTES:-` + Full-Width Consultant Titleblock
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


def build_psc_igirder_sub_sh03(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "03_PSC_IGirder_SUB_SH03_Abutment_Dimensions_Cap_Footing_Stoppers",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized PSC I-Girder Substructure Sheet 03 (`.dxf` + `.lsp` + `350 DPI` plots) from `params`."""
    P = _deep_merge(DEFAULT_PARAMS, params)
    spans = [float(s) for s in (P.get("spans_exp_mm") or [45000.0])]
    e_ab = float(P["e_brg_abut_mm"])
    ej_gap = float(P["ej_gap_mm"])
    W = float(P["deck_width_mm"])
    CW = float(P["carriageway_mm"])
    cb_w = float(P["crash_barrier_w_mm"])
    nG = max(2, int(P["n_girders"]))
    sp_g = float(P["girder_spacing_mm"])
    d_gir = float(P["d_girder_mm"])
    ds = float(P["deck_slab_mm"])
    wc = float(P["wearing_coat_mm"])
    camber = float(P["camber_pct"]) / 100.0

    frl_m = float(P["frl_m"])
    cap_top_m = float(P["cap_top_m"])
    gl_m = float(P["gl_m"])
    fdn_m = float(P["founding_m"])

    t_shaft = float(P["t_shaft_mm"])
    h_cap = float(P["h_cap_mm"])
    cap_front = float(P["cap_front_proj_mm"])
    t_dw = float(P["t_dirt_wall_mm"])
    corb_w = float(P["corbel_proj_mm"])
    corb_h = float(P["corbel_depth_mm"])
    ap_t = float(P["approach_thk_mm"])
    rw_top = float(P["return_wall_top_t_mm"])
    rw_bot = float(P["return_wall_bot_t_mm"])
    ped_l = float(P["ped_plan_l_mm"])
    ped_w = float(P["ped_plan_w_mm"])
    brg_h = float(P["bearing_h_mm"])
    # Single unified cap-width closure across Section A-A & Cap Plan (`100 + 1000 + 570 = 1670 mm`, K-299!)
    x_sh_l = -0.5 * t_shaft
    x_sh_r = 0.5 * t_shaft
    x_cap_l = x_sh_l - cap_front            # -600
    x_ej = e_ab                             # +750
    x_dw_l = x_ej + 0.5 * ej_gap            # +770 (40mm EJ = [730..770])
    x_dw_r = x_dw_l + t_dw                  # +1070
    cap_rear = x_dw_r - x_sh_r              # 570 mm exact!
    w_cap = x_dw_r - x_cap_l                # 1670 mm identical everywhere!

    is_pile = str(P.get("foundation_type", "open_raft")).lower().startswith(("pile", "bored"))
    of = P["open_footing"]
    bp = P["bored_pile"]

    toe_L = float(of["toe_mm"])
    heel_L = float(of["heel_mm"])
    h_ed = float(of["h_edge_mm"])
    h_ft = float(of["h_total_mm"])
    pcc_t = float(bp["pcc_thk_mm"]) if is_pile else float(of["pcc_thk_mm"])
    b_foot_L = toe_L + t_shaft + heel_L

    base_sc = 75.0
    sheet = ConsultantSheet(sheet_id="PSC_IGIRDER_SUB_SH03", paper="A1", base_scale=base_sc)

    y_fdn = 0.0
    y_gl = (gl_m - fdn_m) * 1000.0
    y_cap_top = (cap_top_m - fdn_m) * 1000.0
    y_cap_bot = y_cap_top - h_cap
    y_frl = (frl_m - fdn_m) * 1000.0
    y_fnd_top = (y_fdn + float(bp["cap_h_mm"])) if is_pile else (y_fdn + h_ft)
    h_super_crown = wc + ds + d_gir
    h_ped_brg_crown = max(350.0, (y_frl - y_cap_top) - h_super_crown)
    g_xs = [-0.5 * (nG - 1) * sp_g + i * sp_g for i in range(nG)]
    ped_brg_hs = [max(350.0, round(h_ped_brg_crown - camber * abs(gx))) for gx in g_xs]
    h_ped_min = min(ped_brg_hs)

    # =========================================================================
    # VIEW 1: SECTION A-A (Longitudinal Section of Abutment & Return Wall, SCALE 1:75)
    # =========================================================================
    v_aa = sheet.add_viewport(
        "Section_A_A_Longitudinal_Abutment",
        origin_paper_mm=(76.0, 350.0 if not is_pile else 372.0),
        view_scale=75.0,
        crop_box_paper_mm=(12.0, 310.0, 282.0, 582.0),
    )
    x_corb_r = x_dw_r + corb_w
    y_corb_t = y_frl - ap_t

    # Proper circular A1/A2 bubble centered on C/L OF EXPANSION JOINT + 40mm double EJ vertical lines!
    v_aa.oval_grid_bubble(x_ej, y_frl + 2450.0, "A1/A2", rx_paper=5.6, ry_paper=5.6)
    v_aa.centerline(0.0, y_fdn - 400.0, 0.0, y_frl + 1800.0)
    v_aa.centerline(x_ej, y_cap_top - 250.0, x_ej, y_frl + 2050.0)
    v_aa.seg(x_ej - 0.5 * ej_gap, y_cap_top, x_ej - 0.5 * ej_gap, y_frl + 300.0, layer="CONC_FINE")
    v_aa.seg(x_ej + 0.5 * ej_gap, y_cap_top, x_ej + 0.5 * ej_gap, y_frl + 300.0, layer="CONC_FINE")
    v_aa.axis_pointer(0.0, y_frl + 1520.0, "C/L OF BEARING", side="L", len_paper=6.2)
    v_aa.axis_pointer(x_ej, y_frl + 1850.0, "C/L OF EXPANSION JOINT", side="R", len_paper=6.2)

    # Shaft (with 2 pairs of dashed 1:20 weep holes!) + Separate 600mm Rectangular Cap + 600x570 Rear Haunch Bracket + Dirt Wall & Corbel
    v_aa.rect(x_sh_l, y_fnd_top, t_shaft, max(400.0, y_cap_bot - y_fnd_top), layer="CONC_CUT")
    for wy_sh in (y_gl + 450.0, y_gl + 1350.0):
        if y_fnd_top + 150.0 < wy_sh < y_cap_bot - 220.0:
            v_aa.seg(x_sh_r, wy_sh + 25.0, x_sh_l, wy_sh - 25.0, layer="CONC_HIDDEN")
            v_aa.seg(x_sh_r, wy_sh - 75.0, x_sh_l, wy_sh - 125.0, layer="CONC_HIDDEN")
    # 600mm deep rectangular abutment cap (`x_cap_l..x_dw_r`) + separate 600x570 triangular underside rear haunch bracket!
    v_aa.rect(x_cap_l, y_cap_bot, w_cap, h_cap, layer="CONC_CUT")
    v_aa.poly([(x_sh_r, y_cap_bot), (x_dw_r, y_cap_bot), (x_sh_r, y_cap_bot - h_cap)], closed=True, layer="CONC_CUT")
    # Dirt wall + 300x300 45-deg corbel
    dw_corb_pts = [
        (x_dw_l, y_cap_top),
        (x_dw_l, y_frl),
        (x_dw_r, y_frl),
        (x_dw_r, y_corb_t),
        (x_corb_r, y_corb_t),
        (x_corb_r, y_corb_t - corb_h),
        (x_dw_r, y_corb_t - corb_h - corb_w),
        (x_dw_r, y_cap_top),
    ]
    v_aa.poly(dw_corb_pts, closed=True, layer="CONC_CUT")

    # Pedestal + Bearing + Cross-Hatched Longitudinal Seismic Stopper + Hidden Vertical Stopper Edge behind pedestal
    v_aa.rect(-0.5 * ped_l, y_cap_top, ped_l, h_ped_min - brg_h, layer="CONC_CUT")
    v_aa.spherical_bearing_icon(0.0, y_cap_top + h_ped_min - brg_h, brg_h, w_brg=min(620.0, 0.72 * ped_l))
    v_aa.seg(x_dw_l - 540.0, y_cap_top, x_dw_l - 540.0, y_cap_top + h_ped_min + 200.0, layer="CONC_HIDDEN")
    stp_aa = [(x_dw_l - 540.0, y_cap_top), (x_dw_l - 20.0, y_cap_top), (x_dw_l - 20.0, y_cap_top + 1200.0), (x_dw_l - 540.0, y_cap_top + 1200.0)]
    v_aa.poly(stp_aa, closed=True, layer="CONC_EDGE")
    v_aa.ansi31_hatch_poly(stp_aa, pitch_paper=1.35, angle_deg=45.0)
    v_aa.ansi31_hatch_poly(stp_aa, pitch_paper=1.35, angle_deg=135.0)

    # Return Wall Rear Elevation + ALL 5 Staggered Rows of 100mm Weep Holes @ 1000 c/c (horiz & vert) + `1000 (TYP.)` dims!
    rw_L = heel_L if not is_pile else max(4200.0, float(P["approach_len_mm"]) + 700.0)
    x_rw_end = x_sh_r + rw_L
    v_aa.poly([(x_dw_r, y_frl), (x_rw_end, y_frl), (x_rw_end, y_fnd_top), (x_sh_r, y_fnd_top)], closed=False, layer="CONC_EDGE")
    wh_ys_aa: list[float] = []
    for r_row in range(5):
        wy = y_fnd_top + 750.0 + r_row * 1000.0
        if wy < y_frl - 420.0:
            wh_ys_aa.append(wy)
            x_off = 1500.0 if (r_row % 2 == 1) else 1000.0
            wx = x_sh_r + x_off
            while wx <= x_rw_end - 550.0:
                v_aa.circle(wx, wy, 55.0, layer="CONC_FINE")
                wx += 1000.0
    if len(wh_ys_aa) >= 2:
        v_aa.dim_h(x_sh_r + 2000.0, x_sh_r + 3000.0, wh_ys_aa[0] - 420.0, wh_ys_aa[0], suffix="(TYP.)")
        v_aa.dim_v(x_sh_r + 4400.0, wh_ys_aa[0], wh_ys_aa[1], x_sh_r + 4000.0, suffix="(TYP.)")

    if not is_pile:
        x_toe_aa = x_sh_l - toe_L
        x_heel_aa = x_sh_r + heel_L
        ft_aa = [
            (x_toe_aa, y_fdn),
            (x_heel_aa, y_fdn),
            (x_heel_aa, y_fdn + h_ed),
            (x_sh_r, y_fdn + h_ft),
            (x_sh_l, y_fdn + h_ft),
            (x_toe_aa, y_fdn + h_ed),
        ]
        v_aa.poly(ft_aa, closed=True, layer="CONC_CUT")
        # Dashed transition line at y_fdn + h_ed + horizontal contour lines across upper 1000mm tapered footing prism!
        v_aa.seg(x_toe_aa, y_fdn + h_ed, x_heel_aa, y_fdn + h_ed, layer="CONC_HIDDEN")
        for kf in range(1, 5):
            u = kf / 5.0
            yf_c = y_fdn + h_ed + u * (h_ft - h_ed)
            v_aa.seg(x_toe_aa + u * toe_L, yf_c, x_sh_l, yf_c, layer="HATCH_FINE")
            v_aa.seg(x_sh_r, yf_c, x_heel_aa - u * heel_L, yf_c, layer="HATCH_FINE")
        v_aa.sand_stipple_rect(x_toe_aa - 150.0, y_fdn - pcc_t, b_foot_L + 300.0, pcc_t)
        v_aa.dim_v(x_toe_aa - 550.0, y_fdn, y_fdn + h_ed, x_toe_aa)
        v_aa.dim_v(x_toe_aa - 550.0, y_fdn + h_ed, y_fdn + h_ft, x_sh_l)
        v_aa.dim_v(x_toe_aa - 1280.0, y_fdn, y_fdn + h_ft, x_toe_aa)
        v_aa.dim_h(x_toe_aa, x_sh_l, y_fdn - 650.0, y_fdn)
        v_aa.dim_h(x_sh_l, x_sh_r, y_fdn - 650.0, y_fdn, vertical_text=True)
        v_aa.dim_h(x_sh_r, x_heel_aa, y_fdn - 650.0, y_fdn)
        v_aa.dim_h(x_toe_aa, x_heel_aa, y_fdn - 1300.0, y_fdn)
        v_aa.leader(x_toe_aa + 400.0, y_fdn - pcc_t, x_toe_aa + 950.0, y_fdn - 1650.0, [f"{int(round(pcc_t))}mm THK PCC", "LEVELING COURSE M-15"], side="R", h_paper=1.75)
        y_aa_title = y_fdn - 2200.0
    else:
        dp = float(bp["pile_dia_mm"])
        pt_p = float(bp["pile_pitch_mm"])
        nl_p = max(2, int(bp["n_piles_long_abut"]))
        cw_p = (nl_p - 1) * pt_p + 2.0 * (150.0 + 0.5 * dp)
        cap_h_p = float(bp["cap_h_mm"])
        y_p_cut = y_fdn - 2200.0
        v_aa.rect(-0.5 * cw_p, y_fdn, cw_p, cap_h_p, layer="CONC_CUT")
        v_aa.sand_stipple_rect(-0.5 * cw_p - 150.0, y_fdn - pcc_t, cw_p + 300.0, pcc_t)
        for il in range(nl_p):
            px = -0.5 * (nl_p - 1) * pt_p + il * pt_p
            v_aa.rect(px - 0.5 * dp, y_p_cut, dp, y_fdn - y_p_cut, layer="CONC_CUT")
            v_aa.centerline(px, y_p_cut - 200.0, px, y_fdn + cap_h_p + 150.0)
            v_aa.zig_zag_break(px - 0.6 * dp, y_p_cut, px + 0.6 * dp, y_p_cut)
        v_aa.dim_h(-0.5 * cw_p, 0.5 * cw_p, y_p_cut - 550.0, y_fdn)
        y_aa_title = y_p_cut - 1350.0

    # Complete Cap, Corbel & EJ Dimensions on Section A-A (unified `100 | 1000 | 570 = 1670` + `600` haunch + 5 corbel dims!)
    v_aa.dim_h(x_cap_l, 0.0, y_frl + 960.0, y_cap_top, outboard_side="L")
    v_aa.dim_h(0.0, x_ej, y_frl + 960.0, y_frl)
    v_aa.dim_h(x_ej - 0.5 * ej_gap, x_ej + 0.5 * ej_gap, y_frl + 500.0, y_frl, suffix="EXP. JOINT", outboard_side="R")
    v_aa.dim_v(x_cap_l - 500.0, y_cap_bot, y_cap_top, x_cap_l)
    v_aa.dim_v(x_cap_l - 500.0, y_cap_top, y_cap_top + h_ped_min, -0.5 * ped_l, suffix="(MIN.)")
    v_aa.dim_v(x_dw_r + 380.0, y_cap_bot - h_cap, y_cap_bot, x_dw_r, x_sh_r)
    # Staggered cap width sub-chain `100 | 1000 | 570` + `1670` total (ample vertical gap!)
    v_aa.dim_h(x_cap_l, x_sh_l, y_cap_bot - 950.0, y_cap_bot, outboard_side="L")
    v_aa.dim_h(x_sh_l, x_sh_r, y_cap_bot - 950.0, y_cap_bot)
    v_aa.dim_h(x_sh_r, x_dw_r, y_cap_bot - 950.0, y_cap_bot, outboard_side="R")
    v_aa.dim_h(x_cap_l, x_dw_r, y_cap_bot - 1680.0, y_cap_bot)
    # 5 Corbel dims (`300` dirt wall + `300` corbel horiz; `300 + 300 + 300` vert)
    v_aa.dim_h(x_dw_l, x_dw_r, y_frl + 220.0, y_frl, outboard_side="R")
    v_aa.dim_h(x_dw_r, x_corb_r, y_corb_t + 180.0, y_corb_t, outboard_side="R")
    v_aa.dim_v(x_corb_r + 320.0, y_corb_t, y_frl, x_dw_r, text_dy_paper=0.7)
    v_aa.dim_v(x_corb_r + 320.0, y_corb_t - corb_h, y_corb_t, x_corb_r)
    v_aa.dim_v(x_corb_r + 320.0, y_corb_t - corb_h - corb_w, y_corb_t - corb_h, x_dw_r, x_corb_r, text_dy_paper=-0.7)

    # All 7 Component Leaders cleanly separated
    v_aa.leader(0.0, y_cap_top + h_ped_min - 0.5 * brg_h, x_cap_l - 1200.0, y_cap_top + h_ped_min + 750.0, ["POT-PTFE / SPHERICAL", "BEARING (TYP.)"], side="L", h_paper=1.75)
    v_aa.leader(-0.5 * ped_l, y_cap_top + 0.45 * (h_ped_min - brg_h), x_cap_l - 1200.0, y_cap_top + 280.0, "BEARING PEDESTAL", side="L", h_paper=1.75)
    v_aa.leader(x_dw_l - 280.0, y_cap_top + 950.0, x_cap_l - 1200.0, y_cap_top + 1750.0, ["LONGITUDINAL", "SEISMIC STOPPER"], side="L", h_paper=1.75)
    v_aa.leader(x_cap_l, y_cap_bot + 0.5 * h_cap, x_cap_l - 1200.0, y_cap_bot - 220.0, "ABUTMENT CAP", side="L", h_paper=1.75)
    v_aa.leader(x_sh_l, 0.5 * (y_fnd_top + y_cap_bot), x_cap_l - 1200.0, 0.5 * (y_fnd_top + y_cap_bot), ["RCC WALL TYPE", "ABUTMENT SHAFT"], side="L", h_paper=1.75)
    v_aa.leader(x_dw_r, y_frl - 140.0, x_corb_r + 1250.0, y_frl + 650.0, ["DIRT WALL &", "300x300 CORBEL"], side="R", h_paper=1.75)
    v_aa.leader(x_rw_end, 0.5 * (y_frl + y_fnd_top), x_rw_end + 480.0, 0.5 * (y_frl + y_fnd_top), ["RCC SOLID", "RETURN WALL"], side="R", h_paper=1.75)
    if wh_ys_aa:
        v_aa.leader(x_sh_r + 3000.0, wh_ys_aa[-1], x_rw_end + 480.0, wh_ys_aa[-1] + 220.0, "WEEP HOLES (TYP.)", side="R", h_paper=1.75)

    # Section Cut C-C pointing LEFT (`dir_dx=-1.0`) with circular C bubble at top & matching thick L-tail flag below footing!
    x_cc_cut = 0.55 * (x_sh_r + x_rw_end)
    v_aa.centerline(x_cc_cut, y_fdn - 950.0, x_cc_cut, y_frl + 1100.0)
    v_aa.section_cut_arrow(x_cc_cut, y_frl + 960.0, "C", dir_dx=-1.0, dir_dy=0.0, tail_len_paper=5.5)
    v_aa.poly([(x_cc_cut, y_fdn - 950.0), (x_cc_cut - 420.0, y_fdn - 950.0)], closed=False, layer="CONC_CUT")
    v_aa.view_title(0.32 * rw_L, y_aa_title, "SECTION A-A", "(SCALE 1:75)")

    # =========================================================================
    # VIEW 2: SECTION B-B (Transverse Front View — ZERO raised crash barriers, 2.5% camber crown, clean H1/H2/H3!)
    # =========================================================================
    v_bb = sheet.add_viewport(
        "Section_B_B_Transverse_Abutment",
        origin_paper_mm=(414.0, 350.0 if not is_pile else 372.0),
        view_scale=75.0,
        crop_box_paper_mm=(286.0, 310.0, 552.0, 582.0),
    )
    # Dirt wall with 2.5% camber crown (return walls flush at y_frl_edge, ZERO erroneous 950mm crash barriers!) + 3 dashed corbel lines!
    y_frl_edge = y_frl - camber * (0.5 * W)
    v_bb.poly([(-0.5 * W, y_cap_top), (0.5 * W, y_cap_top), (0.5 * W, y_frl_edge), (0.0, y_frl), (-0.5 * W, y_frl_edge)], closed=True, layer="CONC_EDGE")
    for dy_cb in (ap_t, ap_t + corb_h, ap_t + corb_h + corb_w):
        v_bb.seg(-0.5 * W + rw_top, y_frl_edge - dy_cb, 0.5 * W - rw_top, y_frl_edge - dy_cb, layer="CONC_HIDDEN")
    # Full-height 45-deg concrete cut hatched battered return walls (`450 -> 850`, terminating flush at y_frl_edge!)
    for sgn in (-1.0, 1.0):
        xo = sgn * 0.5 * W
        rw_cut = [(xo, y_fnd_top), (xo, y_frl_edge), (xo - sgn * rw_top, y_frl_edge), (xo - sgn * rw_bot, y_fnd_top)]
        v_bb.poly(rw_cut, closed=True, layer="CONC_CUT")
        v_bb.ansi31_hatch_poly(rw_cut, pitch_paper=1.6, angle_deg=45.0)
        v_bb.dim_h(min(xo, xo - sgn * rw_bot), max(xo, xo - sgn * rw_bot), y_fnd_top + 450.0, y_fnd_top)

    v_bb.rect(-0.5 * W, y_cap_bot, W, h_cap, layer="CONC_CUT")
    v_bb.rect(-0.5 * W, y_fnd_top, W, max(400.0, y_cap_bot - y_fnd_top), layer="CONC_CUT")

    # Pedestals + Bearings + Clean Non-Clashing Vertical H1/H2/H3 Dimension Arrows!
    v_bb.centerline(0.0, y_fdn - 350.0, 0.0, y_frl + 1500.0)
    v_bb.text(0.0, y_frl + 1580.0, "C/L OF CARRIAGEWAY", h_paper=1.9, align="BC")
    for gi, (gx, ph_i) in enumerate(zip(g_xs, ped_brg_hs), start=1):
        v_bb.rect(gx - 0.5 * ped_w, y_cap_top, ped_w, ph_i - brg_h, layer="CONC_CUT")
        v_bb.spherical_bearing_icon(gx, y_cap_top + ph_i - brg_h, brg_h, w_brg=min(620.0, 0.72 * ped_w))
        v_bb.centerline(gx, y_cap_bot - 350.0, gx, y_cap_top + 1650.0)
        # Clean H1/H2/H3 pedestal height callout directly above bearing (ZERO clash with hatched stoppers!)
        v_bb.leader(gx, y_cap_top + ph_i, gx + (260.0 if gi != len(g_xs) else -260.0), y_cap_top + ph_i + 420.0, f"H{gi}={int(ph_i)}", side=("R" if gi != len(g_xs) else "L"), shoulder_paper=1.8, h_paper=1.7)
    v_bb.text(g_xs[0], y_cap_top + 1740.0, "C/L OF LONGITUDINAL GIRDER (TYP.)", h_paper=1.75, align="BL")
    v_bb.text(g_xs[-1], y_cap_bot - 420.0, "C/L OF BRG.", h_paper=1.8, align="TC")

    # Cross-Hatched Outer Transverse Stoppers + 14mm Elastomer Pad Strip on inner face!
    for sgn in (-1.0, 1.0):
        xs0 = (0.5 * W - 700.0) if sgn > 0 else (-0.5 * W)
        ts_p = [(xs0, y_cap_top), (xs0 + 700.0, y_cap_top), (xs0 + 700.0, y_cap_top + h_ped_min + 200.0), (xs0, y_cap_top + h_ped_min + 200.0)]
        v_bb.poly(ts_p, closed=True, layer="CONC_CUT")
        v_bb.ansi31_hatch_poly(ts_p, pitch_paper=1.35, angle_deg=45.0)
        v_bb.ansi31_hatch_poly(ts_p, pitch_paper=1.35, angle_deg=135.0)
        x_pad = xs0 if sgn > 0 else (xs0 + 700.0)
        v_bb.filled_poly([(x_pad - sgn * 35.0, y_cap_top + 40.0), (x_pad, y_cap_top + 40.0), (x_pad, y_cap_top + h_ped_min + 160.0), (x_pad - sgn * 35.0, y_cap_top + h_ped_min + 160.0)], layer="ANNO_FILL")

    # Cross-Hatched Inner Longitudinal Stoppers + Bold Upward Jacking Arrows + `1500 (TYP.)` + `C/L OF JACK`!
    jack_xs_bb: list[float] = []
    for i in range(len(g_xs) - 1):
        jx = 0.5 * (g_xs[i] + g_xs[i + 1])
        jack_xs_bb.append(jx)
        ls_p = [(jx - 375.0, y_cap_top), (jx + 375.0, y_cap_top), (jx + 375.0, y_cap_top + 1200.0), (jx - 375.0, y_cap_top + 1200.0)]
        v_bb.poly(ls_p, closed=True, layer="CONC_CUT")
        v_bb.ansi31_hatch_poly(ls_p, pitch_paper=1.35, angle_deg=45.0)
        v_bb.ansi31_hatch_poly(ls_p, pitch_paper=1.35, angle_deg=135.0)
        v_bb.centerline(jx, y_cap_bot - 300.0, jx, y_cap_top + 1400.0)
        v_bb.filled_poly([(jx, y_cap_top + 1020.0), (jx - 85.0, y_cap_top + 720.0), (jx - 35.0, y_cap_top + 720.0), (jx - 35.0, y_cap_top + 180.0), (jx + 35.0, y_cap_top + 180.0), (jx + 35.0, y_cap_top + 720.0), (jx + 85.0, y_cap_top + 720.0)], layer="ANNO_FILL")
    if jack_xs_bb:
        v_bb.text(jack_xs_bb[0], y_cap_bot - 420.0, "C/L OF JACK", h_paper=1.8, align="TC")
        v_bb.dim_h(jack_xs_bb[0], g_xs[1], y_cap_top + 1480.0, y_cap_top + 1200.0, suffix="(TYP.)")

    # Staggered weep holes (7 upper, 6 lower) + Dashed GL line with earth_ground_symbol on BOTH sides!
    for r_row, wy in enumerate((y_fnd_top + 550.0, y_fnd_top + 1450.0)):
        if wy < y_cap_bot - 350.0:
            for ix in range(-3, 3 if r_row == 0 else 4):
                wx = (ix + (0.5 if r_row == 0 else 0.0)) * 1000.0
                v_bb.circle(wx, wy, 50.0, layer="CONC_FINE")
    v_bb.seg(-0.5 * W - 1400.0, y_gl, -0.5 * W, y_gl, layer="CONC_HIDDEN")
    v_bb.seg(0.5 * W, y_gl, 0.5 * W + 1400.0, y_gl, layer="CONC_HIDDEN")
    v_bb.earth_ground_symbol(-0.5 * W - 950.0, y_gl)
    v_bb.earth_ground_symbol(0.5 * W + 950.0, y_gl)
    v_bb.text(-0.5 * W - 950.0, y_gl + 120.0, "G.L", h_paper=1.85, align="BC")

    if not is_pile:
        v_bb.rect(-0.5 * W, y_fdn, W, h_ed, layer="CONC_CUT")
        v_bb.rect(-0.5 * W, y_fdn + h_ed, W, h_ft - h_ed, layer="CONC_CUT")
        v_bb.sand_stipple_rect(-0.5 * W - 150.0, y_fdn - pcc_t, W + 300.0, pcc_t)
        v_bb.dim_h(-0.5 * W, 0.5 * W, y_fdn - 620.0, y_fdn, suffix="\\XRCC WALL TYPE ABUTMENT")
        v_bb.dim_v(0.5 * W + 450.0, y_fdn, y_fdn + h_ed, 0.5 * W)
        v_bb.dim_v(0.5 * W + 450.0, y_fdn + h_ed, y_fdn + h_ft, 0.5 * W)
        v_bb.dim_v(0.5 * W + 1080.0, y_fdn, y_fdn + h_ft, 0.5 * W)
        v_bb.level_flag(None, -0.5 * W - 1450.0, y_fdn, "FOUNDING LVL.", h_paper=1.85)
        v_bb.leader(0.5 * W + 60.0, y_fdn - pcc_t, 0.5 * W + 1150.0, y_fdn - 680.0, [f"{int(round(pcc_t))}mm THK PCC", "LEVELING COURSE M-15"], side="R", h_paper=1.75)
        y_bb_title = y_fdn - 2200.0
    else:
        dp = float(bp["pile_dia_mm"])
        pt_p = float(bp["pile_pitch_mm"])
        nt_p = max(2, int(bp["n_piles_trans_abut"]))
        cl_p = max(W, (nt_p - 1) * pt_p + 2.0 * (150.0 + 0.5 * dp))
        y_p_cut = y_fdn - 2200.0
        v_bb.rect(-0.5 * cl_p, y_fdn, cl_p, float(bp["cap_h_mm"]), layer="CONC_CUT")
        v_bb.sand_stipple_rect(-0.5 * cl_p - 150.0, y_fdn - pcc_t, cl_p + 300.0, pcc_t)
        for jt in range(nt_p):
            px = -0.5 * (nt_p - 1) * pt_p + jt * pt_p
            v_bb.rect(px - 0.5 * dp, y_p_cut, dp, y_fdn - y_p_cut, layer="CONC_CUT")
            v_bb.zig_zag_break(px - 0.6 * dp, y_p_cut, px + 0.6 * dp, y_p_cut)
        v_bb.dim_h(-0.5 * cl_p, 0.5 * cl_p, y_p_cut - 550.0, y_fdn)
        y_bb_title = y_p_cut - 1350.0

    v_bb.dim_h(-0.5 * W, -0.5 * CW, y_frl + 550.0, y_frl_edge, vertical_text=True, text_dy_paper=1.6)
    v_bb.dim_h(-0.5 * CW, 0.5 * CW, y_frl + 550.0, y_frl_edge, suffix="CARRIAGEWAY")
    v_bb.dim_h(0.5 * CW, 0.5 * W, y_frl + 550.0, y_frl_edge, vertical_text=True, text_dy_paper=1.6)
    v_bb.dim_h(-0.5 * W, 0.5 * W, y_frl + 1150.0, y_frl_edge, suffix="DECK WIDTH")
    for gi_d in range(len(g_xs) - 1):
        v_bb.dim_h(g_xs[gi_d], g_xs[gi_d + 1], y_cap_bot - 880.0, y_cap_top, suffix="C/C GIRDER")
    v_bb.dim_v(-0.5 * W - 450.0, y_cap_bot, y_cap_top, -0.5 * W)
    v_bb.dim_v(0.5 * W + 450.0, y_cap_bot, y_cap_top, 0.5 * W)
    v_bb.leader(-0.5 * W, y_cap_top + 520.0, -0.5 * W - 1100.0, y_cap_top + 1150.0, ["LONGITUDINAL CUM", "TRANSVERSE SEISMIC", "STOPPER (TYP.)"], side="L", h_paper=1.75)
    v_bb.view_title(0.0, y_bb_title, "SECTION B-B", "(SCALE 1:75)")

    # =========================================================================
    # VIEW 3: SECTION C-C (Return Wall + FLAT HORIZONTAL Heel Footing Slab + 5 Dashed Weep Holes, 1:75!)
    # =========================================================================
    v_cc = sheet.add_viewport(
        "Section_C_C_Return_Wall_And_Filter_Media",
        origin_paper_mm=(636.0, 350.0),
        view_scale=75.0,
        crop_box_paper_mm=(554.0, 310.0, 696.0, 582.0),
    )
    # CRITICAL GEOMETRY FIX: Transverse cut C-C footing heel top is FLAT HORIZONTAL (NOT sloped!), cut left by vertical zig_zag_break!
    y_cc_foot_top = y_fdn + h_ed + 350.0  # typical cut depth along tapered heel ("VARIES")
    x_cc_cut = -2550.0
    rw_pts_cc = [(-rw_top, y_frl), (0.0, y_frl), (0.0, y_fdn), (x_cc_cut, y_fdn), (x_cc_cut, y_cc_foot_top), (-rw_bot, y_cc_foot_top)]
    v_cc.poly(rw_pts_cc, closed=True, layer="CONC_CUT")
    v_cc.zig_zag_break(x_cc_cut, y_fdn - pcc_t - 150.0, x_cc_cut, y_cc_foot_top + 250.0)
    v_cc.dim_v(x_cc_cut - 420.0, y_fdn, y_cc_foot_top, x_cc_cut, suffix="(VARIES)", short_outboard=True)
    v_cc.sand_stipple_rect(x_cc_cut, y_fdn - pcc_t, abs(x_cc_cut) + 150.0, pcc_t)
    fm_cc = [(-rw_top, y_frl - 300.0), (-rw_top - 600.0, y_frl - 300.0), (-rw_bot - 600.0, y_cc_foot_top), (-rw_bot, y_cc_foot_top)]
    v_cc.poly(fm_cc, closed=True, layer="CONC_EDGE")
    v_cc.honeycomb_filter_hatch(fm_cc, hex_r_mm=115.0)
    # 5 rows of dashed (`CONC_HIDDEN`) 1:20 sloped weep holes above G.L. + dual-arrow leader!
    wh_cc_ys: list[float] = []
    for k_w in range(5):
        wy = y_gl + 450.0 + k_w * 1000.0
        if wy < y_frl - 500.0:
            wh_cc_ys.append(wy)
            u = (wy - y_cc_foot_top) / max(1.0, y_frl - y_cc_foot_top)
            rc = rw_bot + u * (rw_top - rw_bot)
            v_cc.seg(-rc, wy + 25.0, 0.0, wy - 25.0, layer="CONC_HIDDEN")
            v_cc.seg(-rc, wy - 75.0, 0.0, wy - 125.0, layer="CONC_HIDDEN")
    if len(wh_cc_ys) >= 2:
        v_cc.leader(0.0, wh_cc_ys[1], 750.0, wh_cc_ys[1] + 500.0, ["WEEP HOLES", "SLOPE 1 IN 20", "(TYP.)"], side="R", h_paper=1.75)
        sheet.ms_leader([v_cc.to_ms(0.0, wh_cc_ys[0]), v_cc.to_ms(750.0, wh_cc_ys[1] + 500.0)], dimstyle=v_cc.dimstyle, layer="DIM_ANNO")
    v_cc.dim_h(-rw_top, 0.0, y_frl + 480.0, y_frl)
    v_cc.dim_h(-rw_bot, 0.0, y_cc_foot_top - 480.0, y_cc_foot_top)
    v_cc.leader(-0.5 * (rw_top + rw_bot) - 600.0, 0.5 * (y_frl + y_cc_foot_top), -rw_bot - 950.0, 0.5 * (y_frl + y_cc_foot_top), ["600 THICK", "FILTER MEDIA"], side="L", h_paper=1.75)
    v_cc.leader(0.0, y_frl - 1200.0, 650.0, y_frl - 1000.0, ["RCC SOLID", "RETURN WALL"], side="R", h_paper=1.75)
    v_cc.leader(-1200.0, y_fdn - pcc_t, -1200.0, y_fdn - 950.0, [f"{int(round(pcc_t))} THICK PCC M15", "LEVELLING COURSE"], side="L", h_paper=1.75)
    # Dashed G.L. line + earth_ground_symbol + FOUNDING LVL flag
    v_cc.seg(0.0, y_gl, 1200.0, y_gl, layer="CONC_HIDDEN")
    v_cc.earth_ground_symbol(650.0, y_gl)
    v_cc.text(650.0, y_gl + 120.0, "G.L", h_paper=1.9, align="BC")
    v_cc.level_flag(0.0, 1050.0, y_fdn, "FOUNDING LVL.", h_paper=1.9)
    v_cc.view_title(-900.0, y_fdn - 2200.0, "SECTION C-C", "(SCALE 1:75)")

    # =========================================================================
    # VIEW 4: ABUTMENT CAP PLAN (A1/A2) (Unified 1670mm Width, Bearing Plates, Jacks & Sec B-B Cut!)
    # =========================================================================
    v_cp = sheet.add_viewport(
        "Abutment_Cap_Plan",
        origin_paper_mm=(770.0, 448.0),
        view_scale=75.0,
        crop_box_paper_mm=(698.0, 310.0, 828.0, 582.0),
    )
    # Exact unified coordinates matching Section A-A: x = x_cap_l (-600) .. x_dw_r (+1070), C/L Bearing at x=0, EJ at x=x_ej (+750)!
    v_cp.rect(x_cap_l, -0.5 * W, w_cap, W, layer="CONC_CUT")
    v_cp.rect(x_dw_l, -0.5 * W, t_dw, W, layer="CONC_EDGE")
    v_cp.seg(x_ej - 0.5 * ej_gap, -0.5 * W, x_ej - 0.5 * ej_gap, 0.5 * W, layer="CONC_FINE")
    v_cp.centerline(0.0, -0.5 * W - 450.0, 0.0, 0.5 * W + 1150.0)
    v_cp.centerline(x_ej, -0.5 * W - 300.0, x_ej, 0.5 * W + 1500.0)
    v_cp.centerline(x_cap_l - 450.0, 0.0, x_dw_r + 500.0, 0.0)
    v_cp.text(x_dw_r + 550.0, 0.0, "C/L OF CARRIAGEWAY", h_paper=1.65, align="ML")
    v_cp.axis_pointer(0.0, 0.5 * W + 1020.0, "C/L OF BEARING", side="L", len_paper=4.5, h_paper=1.65)
    v_cp.axis_pointer(x_ej, 0.5 * W + 1380.0, "C/L OF EXPANSION JOINT", side="L", len_paper=5.5, h_paper=1.65)

    for gy in g_xs:
        v_cp.rect(-0.5 * ped_l, gy - 0.5 * ped_w, ped_l, ped_w, layer="CONC_CUT")
        # Concentric hatched POT-PTFE bearing plate inside pedestal
        bp_pl = [(-260.0, gy - 260.0), (260.0, gy - 260.0), (260.0, gy + 260.0), (-260.0, gy + 260.0)]
        v_cp.poly(bp_pl, closed=True, layer="BEARING_STEEL")
        v_cp.ansi31_hatch_poly(bp_pl, pitch_paper=1.1, angle_deg=45.0)
        v_cp.centerline(x_cap_l - 220.0, gy, x_dw_r + 220.0, gy)
    for sgn in (-1.0, 1.0):
        ys0 = (0.5 * W - 700.0) if sgn > 0 else (-0.5 * W)
        # Centered squarely on x = 0 (`C/L OF BEARING`, -400..+400)!
        tsp = [(-400.0, ys0), (400.0, ys0), (400.0, ys0 + 700.0), (-400.0, ys0 + 700.0)]
        v_cp.poly(tsp, closed=True, layer="CONC_EDGE")
        v_cp.ansi31_hatch_poly(tsp, pitch_paper=1.35, angle_deg=45.0)
        v_cp.ansi31_hatch_poly(tsp, pitch_paper=1.35, angle_deg=135.0)
    for i in range(len(g_xs) - 1):
        jy = 0.5 * (g_xs[i] + g_xs[i + 1])
        lsp_p = [(x_dw_l - 540.0, jy - 375.0), (x_dw_l - 20.0, jy - 375.0), (x_dw_l - 20.0, jy + 375.0), (x_dw_l - 540.0, jy + 375.0)]
        v_cp.poly(lsp_p, closed=True, layer="CONC_EDGE")
        v_cp.ansi31_hatch_poly(lsp_p, pitch_paper=1.35, angle_deg=45.0)
        v_cp.ansi31_hatch_poly(lsp_p, pitch_paper=1.35, angle_deg=135.0)
        # Circular cross-hatched jacking pad on C/L OF BEARING (`x=0, y=jy`)
        v_cp.circle(0.0, jy, 180.0, layer="BEARING_STEEL")
        v_cp.seg(-140.0, jy - 140.0, 140.0, jy + 140.0, layer="HATCH_FINE")
        v_cp.seg(-140.0, jy + 140.0, 140.0, jy - 140.0, layer="HATCH_FINE")
    # Top width chain (`600 | 750 | 320` + `40`) + left `8400` + both `3000 C/C GIRDER` + `1500` jack + Sec B-B cut!
    v_cp.dim_h(x_cap_l, 0.0, 0.5 * W + 450.0, 0.5 * W, outboard_side="L")
    v_cp.dim_h(0.0, x_ej, 0.5 * W + 450.0, 0.5 * W)
    v_cp.dim_h(x_ej, x_dw_r, 0.5 * W + 450.0, 0.5 * W, outboard_side="R")
    v_cp.dim_h(x_cap_l, x_dw_r, -0.5 * W - 650.0, -0.5 * W)
    v_cp.dim_v(x_cap_l - 1150.0, -0.5 * W, 0.5 * W, x_cap_l, suffix="\\X(LENGTH OF ABUTMENT CAP)", short_outboard=False)
    for gi_c in range(len(g_xs) - 1):
        v_cp.dim_v(x_cap_l - 520.0, g_xs[gi_c], g_xs[gi_c + 1], x_cap_l, suffix="C/C", short_outboard=False)
    if len(g_xs) >= 2:
        v_cp.dim_v(x_dw_r + 380.0, g_xs[0], 0.5 * (g_xs[0] + g_xs[1]), x_dw_r, short_outboard=False)
    v_cp.leader(x_dw_l + 0.5 * t_dw, -0.5 * W + 1200.0, x_dw_r + 480.0, -0.5 * W + 1200.0, "DIRT WALL", side="R", h_paper=1.65)
    v_cp.section_cut_arrow(x_cap_l - 220.0, 0.5 * W + 280.0, "B", dir_dx=1.0, dir_dy=0.0, tail_len_paper=4.5)
    v_cp.poly([(x_cap_l - 220.0, -0.5 * W - 280.0), (x_cap_l + 180.0, -0.5 * W - 280.0)], closed=False, layer="CONC_CUT")
    v_cp.view_title(0.5 * (x_cap_l + x_dw_r), -0.5 * W - 1550.0, "ABUTMENT CAP (A1/A2)", "(SCALE 1:75)")

    # =========================================================================
    # VIEW 5: PLAN OF ABUTMENT FOOTING / PILE CAP (Traffic Dir, Sec A-A Cut, Stippled Wall & All Leaders!)
    # =========================================================================
    v_fp = sheet.add_viewport(
        "Plan_of_Abutment_Foundation",
        origin_paper_mm=(78.0, 178.0),
        view_scale=75.0,
        crop_box_paper_mm=(12.0, 46.0, 268.0, 305.0),
    )
    if not is_pile:
        x_t = -0.5 * t_shaft - toe_L
        x_h = 0.5 * t_shaft + heel_L
        xm_fp = 0.5 * (x_t + x_h)
        v_fp.text(xm_fp, 0.5 * W + 920.0, "<--- TRAFFIC DIRECTION --->", h_paper=2.1, layer="TEXT_BOLD", align="BC")
        v_fp.rect(x_t - 150.0, -0.5 * W - 150.0, b_foot_L + 300.0, W + 300.0, layer="CONC_FINE")
        v_fp.rect(x_t, -0.5 * W, b_foot_L, W, layer="CONC_CUT")
        v_fp.sand_stipple_rect(-0.5 * t_shaft, -0.5 * W, t_shaft, W)
        v_fp.rect(-0.5 * t_shaft, -0.5 * W, t_shaft, W, layer="CONC_CUT")
        # Return wall inner battered toe lines + 300x300 45-deg corner haunches + concrete stipple!
        hn = 300.0
        for sgn in (-1.0, 1.0):
            yw = sgn * (0.5 * W - rw_bot)
            v_fp.sand_stipple_rect(0.5 * t_shaft, yw if sgn > 0 else -0.5 * W, heel_L, rw_bot)
            v_fp.poly([(0.5 * t_shaft, yw - sgn * hn), (0.5 * t_shaft + hn, yw), (x_h, yw)], closed=False, layer="CONC_CUT")
            v_fp.dim_v(x_h + 420.0, min(sgn * 0.5 * W, yw), max(sgn * 0.5 * W, yw), x_h)
        v_fp.centerline(0.0, -0.5 * W - 450.0, 0.0, 0.5 * W + 520.0)
        v_fp.text(0.0, 0.5 * W + 580.0, "C/L OF ABUTMENT SHAFT", h_paper=1.75, align="BC")
        v_fp.centerline(x_t - 450.0, 0.0, x_h + 450.0, 0.0)
        v_fp.text(x_h + 520.0, 0.0, "C/L OF CARRIAGEWAY", h_paper=1.75, align="ML")
        # Section A-A cut marker (left pointing UP + right L-tail!)
        v_fp.section_cut_arrow(x_t - 450.0, 0.0, "A", dir_dx=0.0, dir_dy=1.0, tail_len_paper=5.0)
        v_fp.poly([(x_h + 450.0, 0.0), (x_h + 450.0, 380.0)], closed=False, layer="CONC_CUT")
        v_fp.dim_v(x_t - 820.0, -0.5 * W, 0.5 * W, x_t, suffix="\\X(TOTAL LENGTH OF ABUTMENT)", short_outboard=False)
        v_fp.dim_h(x_t, -0.5 * t_shaft, -0.5 * W - 650.0, -0.5 * W)
        v_fp.dim_h(-0.5 * t_shaft, 0.5 * t_shaft, -0.5 * W - 650.0, -0.5 * W, vertical_text=True)
        v_fp.dim_h(0.5 * t_shaft, x_h, -0.5 * W - 650.0, -0.5 * W)
        v_fp.dim_h(x_t, x_h, -0.5 * W - 1300.0, -0.5 * W)
        v_fp.leader(0.5 * t_shaft + 150.0, 0.5 * W - rw_bot - 150.0, 0.5 * t_shaft + 2400.0, 0.5 * W - 1850.0, ["HAUNCH", "300x300"], side="R", h_paper=1.75)
        v_fp.leader(0.0, -0.5 * W + 1800.0, x_h + 520.0, -0.5 * W + 1800.0, "ABUTMENT SHAFT", side="R", h_paper=1.75)
        v_fp.leader(x_h, -0.5 * W + 1000.0, x_h + 520.0, -0.5 * W + 1000.0, "ABUTMENT FOOTING", side="R", h_paper=1.75)
        v_fp.leader(x_h + 150.0, -0.5 * W - 150.0, x_h + 520.0, -0.5 * W - 520.0, "PCC LEVELING COURSE", side="R", h_paper=1.75)
        v_fp.view_title(xm_fp, -0.5 * W - 2100.0, "PLAN SHOWING DIMENSION DETAIL OF ABUTMENT FOOTING", "(SCALE 1:75)", title_h_paper=2.8)
    else:
        dp = float(bp["pile_dia_mm"])
        pt_p = float(bp["pile_pitch_mm"])
        nl_p = max(2, int(bp["n_piles_long_abut"]))
        nt_p = max(2, int(bp["n_piles_trans_abut"]))
        cw_p = (nl_p - 1) * pt_p + 2.0 * (150.0 + 0.5 * dp)
        cl_p = max(W, (nt_p - 1) * pt_p + 2.0 * (150.0 + 0.5 * dp))
        v_fp.text(0.0, 0.5 * cl_p + 820.0, "<--- TRAFFIC DIRECTION --->", h_paper=2.1, layer="TEXT_BOLD", align="BC")
        v_fp.rect(-0.5 * cw_p, -0.5 * cl_p, cw_p, cl_p, layer="CONC_CUT")
        v_fp.rect(-0.5 * t_shaft, -0.5 * W, t_shaft, W, layer="CONC_EDGE")
        v_fp.centerline(0.0, -0.5 * cl_p - 350.0, 0.0, 0.5 * cl_p + 450.0)
        v_fp.centerline(-0.5 * cw_p - 350.0, 0.0, 0.5 * cw_p + 350.0, 0.0)
        v_fp.section_cut_arrow(-0.5 * cw_p - 350.0, 0.0, "A", dir_dx=0.0, dir_dy=1.0, tail_len_paper=5.0)
        for il in range(nl_p):
            px = -0.5 * (nl_p - 1) * pt_p + il * pt_p
            for jt in range(nt_p):
                py = -0.5 * (nt_p - 1) * pt_p + jt * pt_p
                v_fp.circle(px, py, 0.5 * dp, layer="CONC_HIDDEN")
                v_fp.centerline(px - 0.6 * dp, py, px + 0.6 * dp, py)
                v_fp.centerline(px, py - 0.6 * dp, px, py + 0.6 * dp)
        v_fp.dim_v(-0.5 * cw_p - 650.0, -0.5 * cl_p, 0.5 * cl_p, -0.5 * cw_p, short_outboard=False)
        v_fp.dim_h(-0.5 * cw_p, 0.5 * cw_p, -0.5 * cl_p - 650.0, -0.5 * cl_p)
        v_fp.view_title(0.0, -0.5 * cl_p - 1650.0, "PLAN SHOWING DIMENSION DETAIL OF ABUTMENT PILE CAP", "(SCALE 1:75)", title_h_paper=2.8)

    # =========================================================================
    # VIEW 6: ENLARGED LONGITUDINAL & TRANSVERSE SEISMIC STOPPERS (1:40) + 14mm PAD (True 1:5!)
    # =========================================================================
    v_st = sheet.add_viewport(
        "Seismic_Stopper_Plans_And_Sections_XX_YY",
        origin_paper_mm=(345.0, 224.0),
        view_scale=40.0,
        crop_box_paper_mm=(272.0, 46.0, 566.0, 305.0),
    )
    # 6A. Longitudinal Stopper Plan (top-left of v_st)
    v_st.rect(-720.0, -900.0, 1620.0, 1800.0, layer="CONC_FINE")
    v_st.zig_zag_break(-720.0, -920.0, 900.0, -920.0)
    v_st.zig_zag_break(-720.0, 920.0, 900.0, 920.0)
    lsp_pl = [(0.0, -375.0), (520.0, -375.0), (520.0, 375.0), (0.0, 375.0)]
    v_st.poly(lsp_pl, closed=True, layer="CONC_CUT")
    v_st.ansi31_hatch_poly(lsp_pl, pitch_paper=1.35, angle_deg=45.0)
    v_st.ansi31_hatch_poly(lsp_pl, pitch_paper=1.35, angle_deg=135.0)
    v_st.rect(540.0, -900.0, t_dw, 1800.0, layer="CONC_EDGE")
    v_st.seg(520.0, -900.0, 520.0, 900.0, layer="CONC_FINE")
    v_st.centerline(530.0, -960.0, 530.0, 1180.0)
    v_st.text(530.0, 1230.0, "C/L OF EXPANSION GAP.", h_paper=1.65, align="BC")
    v_st.sand_stipple_rect(-600.0, -780.0, 480.0, 1560.0)  # Stippled End Cross Girder (`120mm` clear gap)
    v_st.dim_h(-120.0, 0.0, 620.0, 375.0, outboard_side="L")
    v_st.dim_h(0.0, 520.0, 620.0, 375.0)
    v_st.dim_v(1080.0, -375.0, 375.0, 520.0)  # Moved cleanly OUTSIDE hatch!
    v_st.section_cut_arrow(-680.0, 0.0, "X", dir_dx=0.0, dir_dy=1.0, tail_len_paper=4.2)
    v_st.section_cut_arrow(860.0, 0.0, "X", dir_dx=0.0, dir_dy=1.0, tail_len_paper=4.2)
    v_st.leader(-360.0, -450.0, -820.0, -680.0, ["END CROSS", "GIRDER"], side="L", h_paper=1.65)
    v_st.leader(260.0, -375.0, 260.0, -760.0, ["LONGITUDINAL SEISMIC", "STOPPER (TYP.)"], side="R", h_paper=1.65)
    v_st.leader(540.0 + 0.5 * t_dw, 680.0, 1020.0, 880.0, "DIRT WALL", side="R", h_paper=1.65)
    v_st.view_title(180.0, -1180.0, "LONGITUDINAL SEISMIC STOPPER PLAN", "(SCALE 1:40)", title_h_paper=2.35)

    # 6B. Section X-X (top-right of v_st, dx = 4200 mm — WITH Bearing Pedestal + POT-PTFE Bearing + Dirt Wall!)
    dx_xx = 4200.0
    v_st.rect(dx_xx - 1020.0, -h_cap, 2000.0, h_cap, layer="CONC_CUT")
    v_st.zig_zag_break(dx_xx - 1020.0, -h_cap - 80.0, dx_xx - 1020.0, 150.0)
    # Missing Pedestal + POT-PTFE Bearing seated under End Cross Girder!
    v_st.rect(dx_xx - 860.0, 0.0, 720.0, h_ped_min - brg_h, layer="CONC_CUT")
    v_st.spherical_bearing_icon(dx_xx - 500.0, h_ped_min - brg_h, brg_h, w_brg=500.0)
    v_st.sand_stipple_rect(dx_xx - 820.0, h_ped_min, 700.0, 950.0)
    v_st.rect(dx_xx - 820.0, h_ped_min, 700.0, 950.0, layer="CONC_CUT")
    sxx_p = [(dx_xx, 0.0), (dx_xx + 520.0, 0.0), (dx_xx + 520.0, 1200.0), (dx_xx, 1200.0)]
    v_st.poly(sxx_p, closed=True, layer="CONC_CUT")
    v_st.ansi31_hatch_poly(sxx_p, pitch_paper=1.35, angle_deg=45.0)
    v_st.ansi31_hatch_poly(sxx_p, pitch_paper=1.35, angle_deg=135.0)
    v_st.rect(dx_xx + 540.0, 0.0, t_dw, 1450.0, layer="CONC_EDGE")
    v_st.zig_zag_break(dx_xx + 520.0, 1450.0, dx_xx + 880.0, 1450.0)
    v_st.centerline(dx_xx - 500.0, -h_cap - 150.0, dx_xx - 500.0, 1650.0)
    v_st.centerline(dx_xx + 530.0, -250.0, dx_xx + 530.0, 1750.0)
    v_st.text(dx_xx - 500.0, 1700.0, "C/L OF GIRDER/BEARING", h_paper=1.6, align="BC")
    v_st.text(dx_xx + 530.0, 1800.0, "C/L OF EXPANSION GAP.", h_paper=1.6, align="BC")
    v_st.dim_h(dx_xx - 500.0, dx_xx + 530.0, 1520.0, 1200.0)
    v_st.dim_h(dx_xx - 120.0, dx_xx, 1100.0, 950.0, outboard_side="L")
    v_st.dim_h(dx_xx, dx_xx + 520.0, 1340.0, 1200.0)
    v_st.dim_v(dx_xx - 1180.0, 0.0, h_ped_min, dx_xx - 860.0, suffix="(MIN.)", short_outboard=True)
    v_st.dim_v(dx_xx - 1180.0, h_ped_min, h_ped_min + 250.0, dx_xx - 820.0, short_outboard=True, text_dy_paper=1.4)
    v_st.dim_v(dx_xx + 1080.0, 0.0, 1200.0, dx_xx + 520.0, suffix="(MIN.)")
    v_st.leader(dx_xx - 500.0, h_ped_min + 650.0, dx_xx - 1220.0, h_ped_min + 980.0, "END CROSS GIRDER", side="L", h_paper=1.6)
    v_st.leader(dx_xx - 500.0, h_ped_min - 0.5 * brg_h, dx_xx - 1220.0, -250.0, ["POT-PTFE BEARING", "& PEDESTAL"], side="L", h_paper=1.6)
    v_st.leader(dx_xx + 540.0 + t_dw, 900.0, dx_xx + 1150.0, 1080.0, "DIRT WALL", side="R", h_paper=1.6)
    v_st.view_title(dx_xx + 120.0, -1180.0, "SECTION X-X", "(SCALE 1:40)", title_h_paper=2.35)

    # 6C. Transverse Stopper Plan (bottom-left of v_st, dy = -3550 mm)
    dy_yy = -3550.0
    v_st.rect(-680.0, dy_yy - 1020.0, 1620.0, 2040.0, layer="CONC_FINE")
    v_st.rect(640.0, dy_yy - 1020.0, t_dw, 2040.0, layer="CONC_EDGE")
    v_st.centerline(620.0, dy_yy - 1100.0, 620.0, dy_yy + 1220.0)
    v_st.text(620.0, dy_yy + 1280.0, "C/L OF EXPANSION GAP.", h_paper=1.6, align="BC")
    v_st.centerline(0.0, dy_yy - 1100.0, 0.0, dy_yy + 1050.0)
    v_st.text(-50.0, dy_yy + 1080.0, "C/L OF GIRDER/BEARING", h_paper=1.6, align="BR")
    tsp_pl = [(-400.0, dy_yy + 125.0), (400.0, dy_yy + 125.0), (400.0, dy_yy + 825.0), (-400.0, dy_yy + 825.0)]
    v_st.poly(tsp_pl, closed=True, layer="CONC_CUT")
    v_st.ansi31_hatch_poly(tsp_pl, pitch_paper=1.35, angle_deg=45.0)
    v_st.ansi31_hatch_poly(tsp_pl, pitch_paper=1.35, angle_deg=135.0)
    v_st.rect(-450.0, dy_yy - 900.0, 900.0, 900.0, layer="CONC_CUT")  # Pedestal 900x900
    v_st.sand_stipple_rect(-280.0, dy_yy - 730.0, 560.0, 560.0)  # Inner stippled bearing square
    v_st.dim_h(-400.0, 400.0, dy_yy + 980.0, dy_yy + 825.0)
    v_st.dim_v(1140.0, dy_yy + 125.0, dy_yy + 825.0, 400.0)
    v_st.dim_v(-780.0, dy_yy - 900.0, dy_yy, -450.0)
    v_st.dim_h(-450.0, 450.0, dy_yy - 1160.0, dy_yy - 900.0)
    v_st.section_cut_arrow(0.0, dy_yy + 920.0, "Y", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.8)
    v_st.section_cut_arrow(0.0, dy_yy - 960.0, "Y", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.8)
    v_st.leader(400.0, dy_yy + 480.0, 1080.0, dy_yy + 620.0, ["TRANSVERSE", "SEISMIC STOPPER"], side="R", h_paper=1.6)
    v_st.leader(-450.0, dy_yy - 450.0, -960.0, dy_yy - 550.0, ["900x900", "PEDESTAL"], side="L", h_paper=1.6)
    v_st.view_title(0.0, dy_yy - 1480.0, "TRANSVERSE SEISMIC STOPPER PLAN", "(SCALE 1:40)", title_h_paper=2.35)

    # 6D. Section Y-Y (bottom-right of v_st — WITH 800-wide dotted superstructure girder block + 200mm stopper overlap!)
    v_st.rect(dx_xx - 920.0, dy_yy - h_cap, 2000.0, h_cap, layer="CONC_CUT")
    v_st.rect(dx_xx - 850.0, dy_yy, 900.0, h_ped_min - brg_h, layer="CONC_CUT")
    v_st.spherical_bearing_icon(dx_xx - 400.0, dy_yy + h_ped_min - brg_h, brg_h, w_brg=560.0)
    # 800-wide dotted superstructure girder block sitting flush on bearing (`x = dx_xx - 800 .. dx_xx`), overlapping stopper by 200mm!
    v_st.rect(dx_xx - 800.0, dy_yy + h_ped_min, 800.0, 820.0, layer="CONC_HIDDEN")
    v_st.sand_stipple_rect(dx_xx - 800.0, dy_yy + h_ped_min, 800.0, 820.0)
    v_st.centerline(dx_xx - 400.0, dy_yy - h_cap - 150.0, dx_xx - 400.0, dy_yy + h_ped_min + 1080.0)
    v_st.text(dx_xx - 400.0, dy_yy + h_ped_min + 1140.0, "C/L OF GIRDER/BEARING", h_paper=1.6, align="BC")
    syy_p = [(dx_xx + 125.0, dy_yy), (dx_xx + 825.0, dy_yy), (dx_xx + 825.0, dy_yy + h_ped_min + 200.0), (dx_xx + 125.0, dy_yy + h_ped_min + 200.0)]
    v_st.poly(syy_p, closed=True, layer="CONC_CUT")
    v_st.ansi31_hatch_poly(syy_p, pitch_paper=1.35, angle_deg=45.0)
    v_st.ansi31_hatch_poly(syy_p, pitch_paper=1.35, angle_deg=135.0)
    v_st.dim_h(dx_xx - 800.0, dx_xx, dy_yy + h_ped_min + 920.0, dy_yy + h_ped_min + 820.0)
    v_st.dim_h(dx_xx, dx_xx + 125.0, dy_yy + h_ped_min + 360.0, dy_yy + h_ped_min, outboard_side="L")
    v_st.dim_h(dx_xx + 125.0, dx_xx + 825.0, dy_yy + h_ped_min + 580.0, dy_yy + h_ped_min + 200.0)
    v_st.dim_v(dx_xx + 1260.0, dy_yy, dy_yy + h_ped_min + 200.0, dx_xx + 825.0, suffix="(MIN.)")
    v_st.dim_v(dx_xx - 1150.0, dy_yy + h_ped_min, dy_yy + h_ped_min + 200.0, dx_xx - 800.0, short_outboard=True, text_dy_paper=0.8)
    v_st.dim_v(dx_xx - 1150.0, dy_yy, dy_yy + h_ped_min, dx_xx - 850.0, short_outboard=True, text_dy_paper=-0.6)
    v_st.leader(dx_xx - 800.0, dy_yy + h_ped_min + 600.0, dx_xx - 1280.0, dy_yy + h_ped_min + 820.0, "SUPERSTRUCTURE GIRDER", side="L", h_paper=1.6)
    v_st.leader(dx_xx + 825.0, dy_yy + 240.0, dx_xx + 1320.0, dy_yy - 180.0, ["TRANSVERSE", "SEISMIC STOPPER"], side="R", h_paper=1.6)
    v_st.view_title(dx_xx + 200.0, dy_yy - 1480.0, "SECTION Y-Y", "(SCALE 1:40)", title_h_paper=2.35)

    # 6E. Detail of 14mm Elastomer Pad — CRITICAL GEOMETRY & SCALE FIX (True SCALE 1:5, 6mm recessed INTO right stopper concrete!)
    v_ep = sheet.add_viewport(
        "Detail_of_14mm_Elastomer_Buffer_Pad",
        origin_paper_mm=(614.0, 266.0),
        view_scale=5.0,
        crop_box_paper_mm=(568.0, 240.0, 690.0, 306.0),
    )
    # Stopper concrete on RIGHT (x = 0..105, y = -35..175) with 6mm recess carved INTO concrete (0,150)->(6,144)->(6,6)->(0,0)!
    v_ep.poly([
        (105.0, 175.0), (0.0, 175.0), (0.0, 150.0), (6.0, 144.0), (6.0, 6.0), (0.0, 0.0), (0.0, -35.0), (105.0, -35.0),
    ], closed=False, layer="CONC_CUT")
    v_ep.zig_zag_break(105.0, -38.0, 105.0, 178.0)
    v_ep.zig_zag_break(-4.0, -35.0, 108.0, -35.0)
    # Solid black 6-vertex 14mm elastomer pad (8mm proud + 6mm embedded = 14mm!)
    v_ep.filled_poly([(-8.0, 0.0), (0.0, 0.0), (6.0, 6.0), (6.0, 144.0), (0.0, 150.0), (-8.0, 150.0)], layer="ANNO_FILL")
    v_ep.dim_h(-8.0, 0.0, 195.0, 150.0, outboard_side="L")
    v_ep.dim_h(0.0, 6.0, 195.0, 150.0, outboard_side="R")
    v_ep.dim_h(-8.0, 6.0, -24.0, 0.0, outboard_side="L")
    v_ep.dim_v(28.0, 0.0, 6.0, 6.0, text_dy_paper=-1.5)
    v_ep.dim_v(28.0, 6.0, 144.0, 6.0, short_outboard=False)
    v_ep.dim_v(28.0, 144.0, 150.0, 6.0, text_dy_paper=0.2)
    v_ep.dim_v(28.0, 150.0, 175.0, 0.0, text_dy_paper=1.8)
    v_ep.leader(-8.0, 75.0, -38.0, 75.0, ["14 THICK", "ELASTOMER PAD"], side="L", shoulder_paper=2.6, h_paper=1.65)
    v_ep.leader(52.0, 95.0, 125.0, 95.0, ["TRANSVERSE / LONG.", "SEISMIC STOPPER"], side="R", shoulder_paper=2.4, h_paper=1.6)
    v_ep.view_title(25.0, -76.0, "DETAIL OF ELASTOMER PAD", "(SCALE 1:5)", title_h_paper=2.2)

    # =========================================================================
    # VIEW 7: PEDESTAL TABLE, BOXED LEGENDS, LEVELS + CAP NOTE BOX, BOXED NOTES & TITLEBLOCK
    # =========================================================================
    ped_rows = [[f"H{i+1}", f"{int(ph)}", f"{int(ped_l)}x{int(ped_w)}"] for i, ph in enumerate(ped_brg_hs)]
    yb_ped = sheet.draw_data_table(
        696.0,
        296.0,
        "PEDESTAL DETAILS:-",
        ["PEDESTAL\nMARK", "PEDESTAL +\nBRG. H (mm)", "PEDESTAL\nSIZE (mm)"],
        [34.0, 48.0, 46.0],
        ped_rows,
        row_h_mm=5.2,
    )
    yb_leg = sheet.draw_data_table(
        696.0,
        yb_ped - 5.0,
        "LEGENDS:-",
        ["SYMBOL", "DESCRIPTION"],
        [32.0, 96.0],
        [["F.R.L", "FINISHED ROAD LEVEL"], ["G.L.", "GROUND LEVEL"]],
        row_h_mm=5.0,
    )
    yb_lvl = sheet.draw_data_table(
        572.0,
        228.0,
        "LEVELS:-",
        ["SUPPORT", "F.R.L", "G.L.", "ABUT CAP TOP*", "FOUNDING LVL"],
        [34.0, 48.0, 48.0, 60.0, 62.0],
        [["A1 / A2", f"{frl_m:.3f} m", f"{gl_m:.3f} m", f"{cap_top_m:.3f} m", f"{fdn_m:.3f} m"]],
        row_h_mm=6.0,
    )
    # Double-bordered callout box `* CAP TOP LEVEL SHALL BE VERIFIED AT SITE`!
    bx_n, by_n, bw_n, bh_n = 572.0, yb_lvl - 10.5, 252.0, 7.2
    sheet.paper_rect(bx_n, by_n, bw_n, bh_n, layer="CONC_CUT")
    sheet.paper_rect(bx_n + 1.0, by_n + 1.0, bw_n - 2.0, bh_n - 2.0, layer="CONC_FINE")
    sheet.paper_text(bx_n + 0.5 * bw_n, by_n + 0.5 * bh_n, "* CAP TOP LEVEL SHALL BE VERIFIED AT SITE BEFORE CASTING", h_mm=2.05, layer="TEXT_BOLD", align="MC")
    # Register clean combined Pedestal/Legends/Levels viewport box (`y = by_n - 2 .. 302`) so NOTHING leaks into Notes!
    sheet.add_viewport("Pedestal_And_Level_Tables", (572.0, by_n), view_scale=base_sc, crop_box_paper_mm=(569.0, by_n - 2.0, 828.0, 302.0))

    # Boxed NOTES:- with aligned a)..f) concrete grades & cover lists + Note 6 (L-L / T-T) + Note 7 (Weep holes)!
    ny_nt_top = by_n - 6.0
    notes_sub03 = [
        "ALL DIMENSIONS ARE IN MILLIMETERS & LEVELS IN METERS UNLESS OTHERWISE MENTIONED. DO NOT SCALE DIMENSIONS.",
        "THIS DRAWING SHALL BE READ IN CONJUNCTION WITH GAD & RELEVANT REINFORCEMENT DRAWINGS.",
        "CONCRETE GRADES: a) ABUTMENT CAP & SHAFT - M35;  b) DIRT WALL & RETURN WALL - M35;  c) FOUNDATION - M35;  d) BEARING PEDESTAL & SEISMIC STOPPERS - M40;  e) LEVELLING COURSE - M15.",
        "CLEAR COVER TO OUTERMOST REINFORCEMENT: a) ABUTMENT CAP & DIRT WALL - 45mm;  b) BEARING PEDESTAL & SEISMIC STOPPERS - 45mm;  c) SHAFT & RETURN WALL (OTHER FACE) - 50mm;  d) FOUNDATION & EARTH FACES - 75mm.",
        "REINFORCING STEEL SHALL BE HYSD TMT BARS (GRADE Fe-550D / Fe-500D) CONFORMING TO IS:1786 & IRC:112-2020.",
        "L-L AND T-T REPRESENTS LONGITUDINAL AND TRANSVERSE AXIS RESPECTIVELY.",
        "100mm DIA PVC WEEP HOLES @ 1000mm C/C STAGGERED AT 1V:20H SLOPE WITH 600mm THICK GRANULAR FILTER MEDIA (IRC:78 APPENDIX-8) SHALL BE PROVIDED.",
    ]
    yb_notes = sheet.draw_notes_block(575.0, ny_nt_top, notes_sub03, max_chars=74, line_step_mm=3.55, h_txt=1.82)
    sheet.paper_rect(572.0, max(44.5, yb_notes - 1.5), 252.0, (ny_nt_top + 4.5) - max(44.5, yb_notes - 1.5), layer="CONC_EDGE")

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-PSC-SUB-03"
    fnd_tag = "PILE FDN." if is_pile else "OPEN FDN."
    tb["sheet_title"] = f"DIMENSION DETAILS OF ABUTMENT, CAP,\nRETURN WALL, PEDESTAL & STOPPERS ({fnd_tag})\n(SPAN {spans[0]/1000.0:.1f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized PSC I-Girder Substructure Sheet 03 (Abutment Dimensions)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--foundation", default="", choices=["", "open_raft", "bored_pile"])
    ap.add_argument("--stem", default="03_PSC_IGirder_SUB_SH03_Abutment_Dimensions_Cap_Footing_Stoppers")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    if args.foundation:
        ov["foundation_type"] = args.foundation
    print(json.dumps(build_psc_igirder_sub_sh03(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
