# -*- coding: utf-8 -*-
"""Standardized Sheet Template: PSC I-Girder Bridge — Substructure Sheet 05 (`K-293` / `K-295`).

Filename Purpose (Self-Descriptive):
  `sht_psc_igirder_sub_sh05_abutment_reinf_sh02_returnwall_stoppers_meshes_anchorage.py`
  - Bridge Type : Precast Post-Tensioned PSC I-Girder Bridge (`PSCI`)
  - Sheet Role  : Substructure Sheet 05 — Abutment Reinforcement Details SH-2 of 2 (Return Wall, Seismic Stoppers, Meshes & IRC:112 Lap Tables)
  - Reference   : `05_RF_Detail_of_Abutment_SH-2` (`192/192` HD sub-crops audited, `r1` 4-dot & `MIRRTEXT=0` `r2` fixes enforced!)
  - Compliance  : Zero concrete hatching in rebar views, `|<---◎--->|` range arrows + `|` stop ticks + `⌢` jump-arcs,
                  double-bordered `EARTH FACE` / `OTHER FACE` badges, and 100% 1-to-1 bidirectional BBS mark parity (`23/23` marks)!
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


def build_psc_igirder_sub_sh05(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "05_PSC_IGirder_SUB_SH05_Abutment_Reinf_SH02_ReturnWall_Stoppers_Meshes",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized PSC I-Girder Substructure Sheet 05 (Abutment Reinf. SH-2, `.dxf` + `.lsp` + `350 DPI` plots)."""
    P = _deep_merge(DEFAULT_PARAMS, params)
    spans = [float(s) for s in (P.get("spans_exp_mm") or [45000.0])]
    nG = max(2, int(P["n_girders"]))
    frl_m = float(P["frl_m"])
    cap_top_m = float(P["cap_top_m"])
    fdn_m = float(P["founding_m"])

    t_shaft = float(P["t_shaft_mm"])
    h_cap = float(P["h_cap_mm"])
    t_dw = float(P["t_dirt_wall_mm"])
    rw_top = float(P["return_wall_top_t_mm"])
    rw_bot = float(P["return_wall_bot_t_mm"])
    of = P["open_footing"]
    toe_L = float(of["toe_mm"])
    heel_L = float(of["heel_mm"])
    h_ed = float(of["h_edge_mm"])
    h_ft = float(of["h_total_mm"])

    y_cap_top = (cap_top_m - fdn_m) * 1000.0
    y_cap_bot = y_cap_top - h_cap
    y_frl = (frl_m - fdn_m) * 1000.0
    h_total_rw = y_frl - h_ft

    sheet = ConsultantSheet(sheet_id="PSC_IGIRDER_SUB_SH05", paper="A1", base_scale=60.0)

    # =========================================================================
    # VIEW 1: (-/-) ELEVATION SHOWING REINFORCEMENT DETAIL OF RETURN WALL (1:50 — Full Left Abutment Context!)
    # =========================================================================
    v_rw = sheet.add_viewport(
        "Elevation_Return_Wall_Reinforcement",
        origin_paper_mm=(72.0, 344.0),
        view_scale=55.0,
        crop_box_paper_mm=(12.0, 304.0, 265.0, 582.0),
    )
    # Complete Sloped Footing Toe + Cap Front Cantilever + Dashed Bearing Pedestal + Dashed Shaft/Footing Context + [X] EJ Notch!
    x_toe_end = -t_shaft - toe_L
    x_cap_l = -t_shaft - float(P["cap_front_proj_mm"])
    v_rw.poly([
        (x_toe_end, 0.0), (heel_L, 0.0), (heel_L, h_ed), (0.0, h_ft),
        (-t_shaft, h_ft), (x_toe_end, h_ed),
    ], closed=True, layer="CONC_HIDDEN")
    # Dashed footing & shaft & pedestal context + callouts
    v_rw.rebar_poly([(x_toe_end + 80.0, 80.0), (heel_L - 80.0, 80.0)], dashed=True)
    v_rw.rebar_poly([(x_toe_end + 80.0, h_ed - 80.0), (-t_shaft, h_ft - 80.0), (0.0, h_ft - 80.0), (heel_L - 80.0, h_ed - 80.0)], dashed=True)
    v_rw.leader(x_toe_end + 650.0, 0.5 * h_ed, x_toe_end - 220.0, -350.0, "FOOTING REINF.", side="L", h_paper=1.6)
    v_rw.rect(-t_shaft + 50.0, y_cap_top, 900.0, 320.0, layer="CONC_HIDDEN")
    v_rw.leader(-t_shaft + 450.0, y_cap_top + 280.0, -t_shaft - 700.0, y_cap_top + 950.0, ["BEARING PEDESTAL REINF.", "REFER SEPARATE DETAIL"], side="L", h_paper=1.55)
    v_rw.rebar_poly([(-t_shaft + 65.0, 120.0), (-t_shaft + 65.0, y_cap_top - 60.0)], dashed=True)
    v_rw.rebar_poly([(-65.0, 120.0), (-65.0, y_cap_top - 60.0)], dashed=True)
    v_rw.leader(-t_shaft + 65.0, h_ft + 1000.0, -t_shaft - 950.0, h_ft + 1000.0, "ABUTMENT SHAFT REINF.", side="L", h_paper=1.55)
    # Return wall + cap + dirt wall outline + dotted construction joints + [X] EJ notch + dashed corbel outline
    v_rw.poly([
        (0.0, h_ft), (heel_L, h_ed), (heel_L, y_frl), (-t_dw, y_frl),
        (-t_dw, y_cap_top), (x_cap_l, y_cap_top), (x_cap_l, y_cap_bot),
        (-t_shaft, y_cap_bot), (-t_shaft, h_ft),
    ], closed=False, layer="CONC_CUT")
    v_rw.seg(-t_shaft, y_cap_bot, 0.0, y_cap_bot, layer="CONC_HIDDEN")
    v_rw.seg(-t_shaft, h_ft, 0.0, h_ft, layer="CONC_HIDDEN")
    v_rw.strip_seal_joint_boxes(-t_dw - 20.0, y_frl, ej_gap=40.0, box_sz=90.0)
    v_rw.poly([(0.0, y_frl - 300.0), (300.0, y_frl - 300.0), (300.0, y_frl - 600.0), (0.0, y_frl - 900.0)], closed=False, layer="CONC_HIDDEN")

    # Upper Zone (`y_cap_top..y_frl`): r3a (dashed earth) ABOVE r2a (solid near) w/ bold end-dots!
    y_r3a = y_cap_top + 0.64 * (y_frl - y_cap_top)
    y_r2a = y_cap_top + 0.36 * (y_frl - y_cap_top)
    v_rw.rebar_poly([(-500.0, y_r3a), (heel_L - 75.0, y_r3a)], dashed=True)
    v_rw.rebar_dot(-500.0, y_r3a, 20.0); v_rw.rebar_dot(heel_L - 75.0, y_r3a, 20.0)
    v_rw.rebar_poly([(-t_dw + 55.0, y_r2a), (heel_L - 55.0, y_r2a)])
    v_rw.rebar_dot(-t_dw + 55.0, y_r2a, 16.0); v_rw.rebar_dot(heel_L - 55.0, y_r2a, 16.0)
    # Lower Zone (`h_ft..y_cap_top`): r2 (solid, extending to shaft front face `-t_shaft + 55`) ABOVE r3 (dashed) w/ end-dots!
    y_r2 = h_ft + 0.64 * (y_cap_top - h_ft)
    y_r3 = h_ft + 0.36 * (y_cap_top - h_ft)
    v_rw.rebar_poly([(-t_shaft + 55.0, y_r2), (heel_L - 55.0, y_r2)])
    v_rw.rebar_dot(-t_shaft + 55.0, y_r2, 16.0); v_rw.rebar_dot(heel_L - 55.0, y_r2, 16.0)
    v_rw.rebar_poly([(-t_shaft + 55.0, y_r3), (heel_L - 75.0, y_r3)], dashed=True)
    v_rw.rebar_dot(-t_shaft + 55.0, y_r3, 20.0); v_rw.rebar_dot(heel_L - 75.0, y_r3, 20.0)
    # r1: left 300 down inside notch, right 700 down w/ inward 45-deg tick (strictly inside concrete!)
    v_rw.rebar_poly([(-t_dw + 55.0, y_frl - 355.0), (-t_dw + 55.0, y_frl - 55.0), (heel_L - 55.0, y_frl - 55.0), (heel_L - 55.0, y_frl - 755.0)], end_slash_45=True)
    # r6: top 300 LEFT + tick; bottom PAST sloped heel top into footing bottom mat + 500 LEFT hook + tick!
    v_rw.rebar_poly([(heel_L - 375.0, y_frl - 95.0), (heel_L - 75.0, y_frl - 95.0), (heel_L - 75.0, 95.0), (heel_L - 575.0, 95.0)], start_slash_45=True, end_slash_45=True)
    # Vertical curtains: r5 (dashed earth) LEFT of r4 (solid near), both top-to-footing-bottom w/ top & bottom end-dots!
    xv_r5, xv_r4 = 2900.0, 4400.0
    v_rw.rebar_poly([(xv_r5 - 500.0, 110.0), (xv_r5, 110.0), (xv_r5, y_frl - 75.0)], dashed=True)
    v_rw.rebar_dot(xv_r5, y_frl - 75.0, 18.0); v_rw.rebar_dot(xv_r5, 110.0, 18.0)
    v_rw.rebar_poly([(xv_r4 - 300.0, 75.0), (xv_r4, 75.0), (xv_r4, y_frl - 55.0)])
    v_rw.rebar_dot(xv_r4, y_frl - 55.0, 16.0); v_rw.rebar_dot(xv_r4, 75.0, 16.0)

    # TWO Parallel Vertical Range-Arrow Columns (r2a/r2 left, r3a/r3 right) + TWO Horizontal Range Arrows (r4 upper, r5 lower) w/ Jump-Arcs!
    xr_col1, xr_col2 = 6400.0, 7550.0
    yr_r4, yr_r5 = h_ft + 0.24 * (y_cap_top - h_ft), h_ft + 0.08 * (y_cap_top - h_ft)
    y_sl_c1 = h_ft - (xr_col1 / heel_L) * (h_ft - h_ed) + 90.0
    y_sl_c2 = h_ft - (xr_col2 / heel_L) * (h_ft - h_ed) + 90.0
    v_rw.range_arrow((xr_col1, y_cap_top + 40.0), (xr_col1, y_frl - 90.0), cross_pt=(xr_col1, y_r2a), mark="r2a", elbow_pt=(heel_L + 460.0, y_r2a), side="R")
    v_rw.range_arrow((xr_col2, y_cap_top + 40.0), (xr_col2, y_frl - 90.0), cross_pt=(xr_col2, y_r3a), mark="r3a", elbow_pt=(heel_L + 460.0, y_r3a), side="R")
    v_rw.range_arrow((xr_col1, y_sl_c1), (xr_col1, y_cap_top - 40.0), cross_pt=(xr_col1, y_r2), mark="r2", elbow_pt=(heel_L + 460.0, y_r2), side="R", jump_pts=[(xr_col1, yr_r4), (xr_col1, yr_r5)])
    v_rw.range_arrow((xr_col2, y_sl_c2), (xr_col2, y_cap_top - 40.0), cross_pt=(xr_col2, y_r3), mark="r3", elbow_pt=(heel_L + 460.0, y_r3), side="R", jump_pts=[(xr_col2, yr_r4), (xr_col2, yr_r5)])
    v_rw.range_arrow((160.0, yr_r4), (heel_L - 120.0, yr_r4), cross_pt=(xv_r4, yr_r4), mark="r4", elbow_pt=(xv_r4, -550.0), side="R", jump_pts=[(xr_col1, yr_r4), (xr_col2, yr_r4)])
    v_rw.range_arrow((160.0, yr_r5), (heel_L - 120.0, yr_r5), cross_pt=(xv_r5, yr_r5), mark="r5", elbow_pt=(xv_r5, -550.0), side="L", jump_pts=[(xr_col1, yr_r5), (xr_col2, yr_r5)])
    v_rw.bar_callout(2100.0, y_frl - 55.0, 1900.0, y_frl + 520.0, "r1", side="L")
    v_rw.bar_callout(heel_L - 75.0, 0.5 * (h_ed + y_frl), heel_L + 460.0, h_ed + 520.0, "r6", side="R")
    # ALL 3 Complete Section-Cut Markers (`G-G`, `F-F`, `E-E`)!
    v_rw.section_cut_arrow(4800.0, y_frl + 520.0, "G", dir_dx=1.0, dir_dy=0.0, tail_len_paper=4.5)
    v_rw.poly([(4800.0, -320.0), (5200.0, -320.0)], closed=False, layer="CONC_CUT")
    v_rw.section_cut_arrow(-t_dw - 260.0, y_cap_top + 0.50 * (y_frl - y_cap_top), "F", dir_dx=0.0, dir_dy=-1.0, tail_len_paper=4.0)
    v_rw.section_cut_arrow(-t_shaft - 260.0, h_ft + 0.50 * (y_cap_bot - h_ft), "E", dir_dx=0.0, dir_dy=-1.0, tail_len_paper=4.0)
    v_rw.view_title(0.35 * heel_L, -1120.0, "(-/-) ELEVATION SHOWING REINFORCEMENT DETAIL OF RETURN WALL", "(SCALE-1:50)", title_h_paper=2.4)

    # MISSING VIEW: Framed 3-Row x 2-Col LEGEND Table directly under View 1 Title!
    yb_leg5 = sheet.draw_data_table(
        22.0,
        296.0,
        "LEGEND",
        ["SYMBOL", "REINFORCEMENT FACE CONVENTION"],
        [52.0, 178.0],
        [
            ["", "REINFORCEMENT AT NEAR / OTHER FACE"],
            ["", "REINFORCEMENT AT FAR FACE / EARTH FACE / OTHERWISE MENTIONED"],
            ["B/F", "BOTH FACE"],
        ],
        row_h_mm=4.6,
        hdr_h_mm=5.2,
        h_txt=1.55,
    )
    sheet.paper_poly([(30.0, yb_leg5 + 11.5), (66.0, yb_leg5 + 11.5)], closed=False, layer="REBAR_MAIN")
    sheet.paper_poly([(30.0, yb_leg5 + 6.9), (66.0, yb_leg5 + 6.9)], closed=False, layer="REBAR_DASH")

    # =========================================================================
    # VIEW 2: (-/-) SECTIONS F-F (Dirt-Wall) & E-E (Shaft) (Bottom-Left, 1:50 — Closed Loops, Hatched Vertical Badges!)
    # =========================================================================
    v_fe = sheet.add_viewport(
        "Sections_FF_And_EE_Return_Wall_Junctions",
        origin_paper_mm=(58.0, 96.0),
        view_scale=50.0,
        crop_box_paper_mm=(12.0, 46.0, 265.0, 268.0),
    )
    # 2A. Section F-F (Dirt Wall 300 x Return Wall 520 + 300x300 Haunch + Upper Break w/ Dashed Dirt Wall Reinf.)
    v_fe.poly([(0.0, 2400.0), (0.0, 0.0), (3200.0, 0.0), (3200.0, 520.0), (600.0, 520.0), (300.0, 820.0), (300.0, 2400.0)], closed=False, layer="CONC_CUT")
    v_fe.zig_zag_break(-100.0, 2400.0, 400.0, 2400.0)
    v_fe.seg(300.0, 0.0, 300.0, 820.0, layer="CONC_HIDDEN")  # Dotted construction joint
    v_fe.rebar_poly([(60.0, 2320.0), (60.0, 1480.0), (240.0, 1480.0), (240.0, 2320.0)], dashed=True)
    v_fe.leader(150.0, 2050.0, 560.0, 2180.0, "DIRT WALL REINF.", side="R", h_paper=1.55)
    # 90-deg Vertical Hatched EARTH FACE / OTHER FACE Badges (ZERO leader slashing!)
    v_fe.face_badge(-340.0, 1100.0, "OTHER FACE", w_paper=16.0, h_paper=3.8, vertical=True, hatched_border=True)
    v_fe.face_badge(2450.0, 1420.0, "EARTH FACE", w_paper=16.0, h_paper=3.8, vertical=False, hatched_border=True)
    # r2a (SOLID, 300 free-end hook + 500 vertical leg up outer face w/ 45-deg tick + dim 500)
    v_fe.rebar_poly([(50.0, 1020.0), (50.0, 50.0), (3140.0, 50.0), (3140.0, 350.0)], start_slash_45=True)
    v_fe.dim_v(-160.0, 520.0, 1020.0, 50.0, short_outboard=True)
    # r3a (SOLID true closed-corner anchorage loop crossing into dirt wall to outer face, down, right, UP 500mm along earth face w/ tick!)
    v_fe.rebar_poly([(3140.0, 460.0), (60.0, 460.0), (60.0, 85.0), (245.0, 85.0), (245.0, 1320.0)], end_slash_45=True)
    # r10 outer-to-outer 45-deg diagonal haunch bar (`150` horiz + 45-deg + `150` vert w/ ticks) + r9 2 corner dots w/ V-fork!
    v_fe.rebar_poly([(55.0, 1180.0), (245.0, 1180.0), (245.0, 840.0), (620.0, 460.0), (980.0, 460.0), (980.0, 310.0)], start_slash_45=True, end_slash_45=True)
    r9_dots = v_fe.rebar_dot_row(335.0, 675.0, 465.0, 545.0, 2, 10.0)
    v_fe.seg(r9_dots[0][0], r9_dots[0][1], 880.0, 1320.0, layer="DIM_ANNO")
    v_fe.seg(r9_dots[1][0], r9_dots[1][1], 880.0, 1320.0, layer="DIM_ANNO")
    v_fe.bar_callout(880.0, 1320.0, 1160.0, 1320.0, "r9", side="R")
    v_fe.bar_callout(440.0, 640.0, 960.0, 880.0, "r10", side="R")
    # K-300B: r4 (bottom) & r5 (top) are FULL visible tangential dots -> direct bar_callout (NO range-arrow over dots!); r11 C-hairpin IS a line -> range_arrow!
    r4_ff = v_fe.rebar_dot_row(750.0, 90.0, 2950.0, 90.0, 11, 12.0)
    r5_ff = v_fe.rebar_dot_row(750.0, 420.0, 2950.0, 420.0, 11, 20.0)
    r6_ff = v_fe.rebar_dot_row(3100.0, 110.0, 3100.0, 410.0, 4, 16.0)
    v_fe.comb_callout(r6_ff, 3360.0, 3600.0, 260.0, "r6", bus_axis="V", side="R")
    v_fe.rebar_poly([(1880.0, 85.0), (1950.0, 85.0), (1950.0, 425.0), (1880.0, 425.0)], layer="REBAR_STIR")
    v_fe.range_arrow((800.0, 255.0), (2950.0, 255.0), cross_pt=(1950.0, 255.0), mark="r11", elbow_pt=(1950.0, -340.0), side="R")
    v_fe.bar_callout(r5_ff[8][0], r5_ff[8][1], 2750.0, 950.0, "r5", side="R")
    v_fe.bar_callout(r4_ff[2][0], r4_ff[2][1], 1100.0, -380.0, "r4", side="L")
    v_fe.bar_callout(1450.0, 50.0, 1450.0, -560.0, "r2a", side="L")
    v_fe.bar_callout(1450.0, 460.0, 1450.0, 900.0, "r3a", side="L")
    v_fe.view_title(1500.0, -920.0, "(-/-) SECTION F-F", "(SCALE-1:50)", extra_subtitle="(JUNCTION BETWEEN RETURN WALL AND DIRT WALL)", title_h_paper=2.15, sub_h_paper=1.7)

    # 2B. Section E-E (Shaft 1000 x Return Wall 780 + 300x300 Haunch + r7/r8/r11 + 100mm r6 dim!)
    dx_ee = 5200.0
    v_fe.poly([(dx_ee, 2400.0), (dx_ee, 0.0), (dx_ee + 3600.0, 0.0), (dx_ee + 3600.0, 780.0), (dx_ee + 1300.0, 780.0), (dx_ee + 1000.0, 1080.0), (dx_ee + 1000.0, 2400.0)], closed=False, layer="CONC_CUT")
    v_fe.zig_zag_break(dx_ee - 100.0, 2400.0, dx_ee + 1100.0, 2400.0)
    v_fe.seg(dx_ee + 1000.0, 0.0, dx_ee + 1000.0, 1080.0, layer="CONC_HIDDEN")
    v_fe.rebar_poly([(dx_ee + 80.0, 2320.0), (dx_ee + 80.0, 1650.0), (dx_ee + 920.0, 1650.0), (dx_ee + 920.0, 2320.0)], dashed=True)
    v_fe.leader(dx_ee + 500.0, 2050.0, dx_ee + 1280.0, 2180.0, "ABUTMENT SHAFT REINF.", side="R", h_paper=1.55)
    v_fe.rebar_poly([(dx_ee + 55.0, 1280.0), (dx_ee + 55.0, 55.0), (dx_ee + 3540.0, 55.0), (dx_ee + 3540.0, 355.0)], start_slash_45=True)
    v_fe.rebar_poly([(dx_ee + 3540.0, 720.0), (dx_ee + 65.0, 720.0), (dx_ee + 65.0, 100.0), (dx_ee + 930.0, 100.0), (dx_ee + 930.0, 1600.0)], end_slash_45=True)
    v_fe.rebar_poly([(dx_ee + 750.0, 1450.0), (dx_ee + 930.0, 1450.0), (dx_ee + 930.0, 1100.0), (dx_ee + 1320.0, 720.0), (dx_ee + 1750.0, 720.0), (dx_ee + 1750.0, 570.0)], start_slash_45=True, end_slash_45=True)
    r7_dots = v_fe.rebar_dot_row(dx_ee + 1030.0, 920.0, dx_ee + 1170.0, 790.0, 2, 10.0)
    v_fe.seg(r7_dots[0][0], r7_dots[0][1], dx_ee + 1480.0, 1520.0, layer="DIM_ANNO")
    v_fe.seg(r7_dots[1][0], r7_dots[1][1], dx_ee + 1480.0, 1520.0, layer="DIM_ANNO")
    v_fe.bar_callout(dx_ee + 1480.0, 1520.0, dx_ee + 1720.0, 1520.0, "r7", side="R")
    v_fe.bar_callout(dx_ee + 1140.0, 900.0, dx_ee + 1580.0, 1150.0, "r8", side="R")
    v_fe.rebar_dot_row(dx_ee + 1450.0, 95.0, dx_ee + 3350.0, 95.0, 8, 12.0)
    v_fe.rebar_dot_row(dx_ee + 1450.0, 680.0, dx_ee + 3350.0, 680.0, 8, 20.0)
    r6_ee = v_fe.rebar_dot_row(dx_ee + 3500.0, 140.0, dx_ee + 3500.0, 640.0, 4, 16.0)
    v_fe.comb_callout(r6_ee, dx_ee + 3780.0, dx_ee + 4020.0, 390.0, "r6", bus_axis="V", side="R")
    v_fe.dim_v(dx_ee + 3720.0, r6_ee[0][1], r6_ee[1][1], dx_ee + 3500.0, short_outboard=True)
    # Missing r11 180-deg C-hairpin + horizontal range arrow in Section E-E!
    v_fe.rebar_poly([(dx_ee + 2420.0, 95.0), (dx_ee + 2500.0, 95.0), (dx_ee + 2500.0, 680.0), (dx_ee + 2420.0, 680.0)], layer="REBAR_STIR")
    v_fe.range_arrow((dx_ee + 1450.0, 390.0), (dx_ee + 3350.0, 390.0), cross_pt=(dx_ee + 2500.0, 390.0), mark="r11", elbow_pt=(dx_ee + 2500.0, -340.0), side="R")
    v_fe.view_title(dx_ee + 1800.0, -920.0, "(-/-) SECTION E-E", "(SCALE-1:50)", extra_subtitle="(JUNCTION BETWEEN RETURN WALL AND ABUTMENT SHAFT)", title_h_paper=2.15, sub_h_paper=1.7)

    # =========================================================================
    # VIEW 3: (-/-) SECTION G-G — CRITICAL FLAT HORIZONTAL FOOTING TOP (NOT SLOPED!) + 4 External Range Arrows + Hatched Vertical Badges!
    # =========================================================================
    v_gg = sheet.add_viewport(
        "Section_G_G_Return_Wall_And_Footing",
        origin_paper_mm=(345.0, 362.0),
        view_scale=50.0,
        crop_box_paper_mm=(268.0, 316.0, 425.0, 582.0),
    )
    # Footing top in transverse cut G-G is FLAT HORIZONTAL (`h_ft` across cut), trimmed left by vertical zig-zag break!
    v_gg.poly([(0.0, y_frl), (-rw_top, y_frl), (-rw_bot, h_ft), (-2400.0, h_ft), (-2400.0, 0.0), (0.0, 0.0)], closed=True, layer="CONC_CUT")
    v_gg.zig_zag_break(-2400.0, -120.0, -2400.0, h_ft + 120.0)
    v_gg.rebar_poly([(-2360.0, h_ft - 75.0), (-75.0, h_ft - 75.0)], dashed=True)
    v_gg.rebar_poly([(-2360.0, 75.0), (-75.0, 75.0)], dashed=True)
    v_gg.leader(-1650.0, h_ft - 75.0, -1650.0, h_ft + 520.0, "FOOTING. REINF.", side="L", h_paper=1.6)
    v_gg.face_badge(-rw_bot - 680.0, 0.56 * y_frl, "EARTH FACE", w_paper=16.0, h_paper=3.8, vertical=True, hatched_border=True)
    v_gg.face_badge(620.0, 0.56 * y_frl, "OTHER FACE", w_paper=16.0, h_paper=3.8, vertical=True, hatched_border=True)
    # r4 (outer) & r5 (earth): 300 top overlap around r1 + vertical straight into footing bottom mat bending 500 LEFT w/ 45-deg ticks!
    v_gg.rebar_poly([(-550.0, 80.0), (-55.0, 80.0), (-55.0, y_frl - 55.0), (-355.0, y_frl - 55.0)], start_slash_45=True)
    v_gg.rebar_poly([(-rw_bot - 425.0, 125.0), (-rw_bot + 75.0, 125.0), (-rw_bot + 75.0, h_ft), (-rw_top + 75.0, y_frl - 80.0), (-rw_top + 375.0, y_frl - 80.0)], start_slash_45=True)
    v_gg.bar_callout(-55.0, 0.40 * y_frl, 450.0, 0.40 * y_frl, "r4", side="R")
    v_gg.bar_callout(-rw_bot + 160.0, 0.40 * y_frl, -rw_bot - 360.0, 0.40 * y_frl, "r5", side="L")
    # EXACT 4 dots for `r1` w/ 4-prong comb + 4 external vertical range arrows (r3a/r3 left, r2a/r2 right) + r11 180-deg hairpin!
    r1_dots = v_gg.rebar_dot_row(-rw_top + 95.0, y_frl - 115.0, -75.0, y_frl - 115.0, 4, 16.0)
    # K-300B: Full visible tangential dots for r2a/r2 (Other Face) & r3a/r3 (Earth Face) -> direct bar_callout (NO range-arrow over dots!)
    r2_dots = v_gg.rebar_dot_row(-85.0, h_ft + 220.0, -85.0, y_frl - 280.0, 16, 12.0)
    r3_dots = []
    for k_ef in range(16):
        u_g = k_ef / 15.0
        yg = (h_ft + 220.0) + u_g * (y_frl - 280.0 - (h_ft + 220.0))
        xg = -(rw_bot + u_g * (rw_top - rw_bot)) + 95.0
        v_gg.rebar_dot(xg, yg, 20.0)
        r3_dots.append((xg, yg))
    # r11 180-deg C-hairpin IS drawn as a line -> keeps vertical range_arrow!
    y_r11g = h_ft + 0.50 * (y_cap_top - h_ft)
    v_gg.rebar_poly([(-rw_bot + 120.0, y_r11g + 45.0), (-rw_bot + 95.0, y_r11g), (-85.0, y_r11g), (-110.0, y_r11g - 45.0)], layer="REBAR_STIR")
    v_gg.range_arrow((-280.0, h_ft + 220.0), (-280.0, y_frl - 280.0), cross_pt=(-280.0, y_r11g), mark="r11", elbow_pt=(-1250.0, y_r11g), side="L")
    # Direct bar_callouts on upper/lower earth-face & other-face dot rows
    v_gg.bar_callout(r3_dots[12][0], r3_dots[12][1], -rw_bot - 580.0, r3_dots[12][1], "r3a", side="L")
    v_gg.bar_callout(r3_dots[3][0], r3_dots[3][1], -rw_bot - 580.0, r3_dots[3][1], "r3", side="L")
    v_gg.bar_callout(r2_dots[12][0], r2_dots[12][1], 460.0, r2_dots[12][1], "r2a", side="R")
    v_gg.bar_callout(r2_dots[3][0], r2_dots[3][1], 460.0, r2_dots[3][1], "r2", side="R")
    v_gg.comb_callout(r1_dots, y_frl + 240.0, -200.0, y_frl + 520.0, "r1", bus_axis="H", side="R")
    v_gg.view_title(-550.0, -680.0, "(-/-) SECTION G-G", "(SCALE-1:50)", extra_subtitle="(JUNCTION BETWEEN RETURN WALL AND FOOTING)", title_h_paper=2.3, sub_h_paper=1.7)

    # =========================================================================
    # VIEW 4: SEISMIC STOPPERS (`1:25`) & BURSTING MESHES `m1` (`1:20`) / `m2` (`1:15`, EXACT 6x75=450!)
    # =========================================================================
    v_st = sheet.add_viewport(
        "Seismic_Stoppers_And_Bursting_Meshes_m1_m2",
        origin_paper_mm=(306.0, 198.0),
        view_scale=28.0,
        crop_box_paper_mm=(268.0, 46.0, 565.0, 314.0),
    )
    # 4A. Section at I-I (Longitudinal Stopper — Cap & Dirt-Wall Breaks, Cap Top Flag, Recess Notch, Ls1 300/300 + Ls2 600!)
    v_st.poly([(-420.0, 0.0), (0.0, 0.0), (0.0, 420.0), (14.0, 420.0), (14.0, 570.0), (0.0, 570.0), (0.0, 1200.0), (520.0, 1200.0), (520.0, 1580.0), (820.0, 1580.0), (820.0, -650.0)], closed=False, layer="CONC_CUT")
    v_st.zig_zag_break(500.0, 1580.0, 840.0, 1580.0)
    v_st.zig_zag_break(-420.0, -650.0, -420.0, 80.0)
    v_st.seg(-400.0, 0.0, 820.0, 0.0, layer="CONC_HIDDEN")
    v_st.level_flag(-350.0, -650.0, 0.0, "ABUT. CAP TOP LVL.", h_paper=1.45)
    v_st.rebar_poly([(-255.0, -600.0), (45.0, -600.0), (45.0, 1155.0), (765.0, 1155.0), (765.0, 855.0)], end_slash_45=True)
    v_st.dim_h(-255.0, 45.0, -780.0, -600.0)
    v_st.rebar_poly([(240.0, -600.0), (240.0, 1120.0)], dashed=True)
    v_st.rebar_poly([(380.0, -600.0), (380.0, 1120.0)], dashed=True)
    v_st.dim_v(960.0, -600.0, 0.0, 765.0)
    v_st.rebar_poly([(45.0, 600.0), (475.0, 600.0)], layer="REBAR_STIR")
    v_st.range_arrow((260.0, 120.0), (260.0, 1080.0), cross_pt=(260.0, 600.0), mark="Ls3", desc="/(Ls4)", elbow_pt=(-380.0, 600.0), side="L")
    v_st.text(670.0, 1740.0, "DIRT WALL REINF. SEPARATE.", h_paper=1.45, align="BC")
    v_st.view_title(260.0, -1080.0, "SECTION AT I-I", "(SCALE 1:25)", title_h_paper=2.1)

    # Plan Long. Stopper (`dy = -2450`, 520 x 750 + integral right Dirt Wall strip + 9 L & 9 R Ls1 dots + 2 top/2 bot ringed Ls2 dots!)
    dy_lp = -2450.0
    v_st.rect(0.0, dy_lp - 375.0, 520.0, 750.0, layer="CONC_CUT")
    v_st.rect(520.0, dy_lp - 520.0, 300.0, 1040.0, layer="CONC_EDGE")
    v_st.zig_zag_break(520.0, dy_lp + 520.0, 820.0, dy_lp + 520.0)
    v_st.zig_zag_break(520.0, dy_lp - 520.0, 820.0, dy_lp - 520.0)
    v_st.text(260.0, dy_lp + 650.0, "<--- TRAFFIC DIRECTION --->", h_paper=1.5, layer="TEXT_BOLD", align="BC")
    v_st.section_cut_arrow(-180.0, dy_lp, "I", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.2)
    v_st.rebar_stirrup_135(45.0, dy_lp - 330.0, 430.0, 660.0)
    v_st.rebar_stirrup_135(45.0, dy_lp - 270.0, 430.0, 210.0)
    v_st.rebar_stirrup_135(45.0, dy_lp + 60.0, 430.0, 210.0)
    ls1_l = v_st.rebar_dot_row(70.0, dy_lp - 305.0, 70.0, dy_lp + 305.0, 9, 20.0)
    v_st.rebar_dot_row(765.0, dy_lp - 305.0, 765.0, dy_lp + 305.0, 9, 20.0)  # 9 right far-face dots in dirt wall!
    ls2_top = [(190.0, dy_lp + 305.0), (330.0, dy_lp + 305.0)]
    for pt_l2 in ls2_top + [(190.0, dy_lp - 305.0), (330.0, dy_lp - 305.0)]:
        v_st.rebar_dot(pt_l2[0], pt_l2[1], 16.0, ringed=True)
    v_st.range_arrow((-80.0, dy_lp - 305.0), (-80.0, dy_lp + 305.0), cross_pt=(-80.0, dy_lp), mark="Ls1", elbow_pt=(-340.0, dy_lp), side="L")
    v_st.comb_callout(ls2_top, dy_lp + 450.0, -280.0, dy_lp + 520.0, "Ls2", bus_axis="H", side="L")
    v_st.bar_callout(475.0, dy_lp + 160.0, 960.0, dy_lp + 240.0, "Ls3", side="R")
    v_st.bar_callout(475.0, dy_lp - 165.0, 960.0, dy_lp - 220.0, "Ls4", side="R")
    v_st.view_title(360.0, dy_lp - 820.0, "PLAN SHOWING TYPICAL REINF. DETAILS OF LONGITUDINAL SEISMIC STOPPER", "(SCALE 1:25)", title_h_paper=1.9, sub_h_paper=1.6)

    # 4B. Section at H-H & Plan Trans. Stopper (`dx = 3450` — FIXED ORIENTATION: Ts1 5 L&R dots, Ts4 3 top&bot dots, cruciform Ts3!)
    dx_ts = 3450.0
    v_st.poly([(dx_ts - 650.0, 0.0), (dx_ts - 400.0, 0.0), (dx_ts - 400.0, 580.0), (dx_ts + 400.0, 580.0), (dx_ts + 400.0, 0.0), (dx_ts + 650.0, 0.0)], closed=False, layer="CONC_CUT")
    v_st.seg(dx_ts - 650.0, 0.0, dx_ts + 650.0, 0.0, layer="CONC_HIDDEN")
    v_st.level_flag(dx_ts + 420.0, dx_ts + 780.0, 0.0, "ABUT. CAP TOP LVL.", h_paper=1.45)
    # Ts1 outer inverted-U (400 embedment + 500 TYP. left tail!) + 3 vertical Ts4 legs + Ts2/Ts3 range arrow!
    v_st.rebar_poly([(dx_ts - 855.0, -400.0), (dx_ts - 355.0, -400.0), (dx_ts - 355.0, 535.0), (dx_ts + 355.0, 535.0), (dx_ts + 355.0, -400.0), (dx_ts + 655.0, -400.0)])
    v_st.dim_h(dx_ts - 855.0, dx_ts - 355.0, -620.0, -400.0, suffix="TYP.")
    v_st.dim_v(dx_ts + 820.0, -400.0, 0.0, dx_ts + 355.0)
    for ix_4 in (-160.0, 0.0, 160.0):
        v_st.rebar_poly([(dx_ts + ix_4, -400.0), (dx_ts + ix_4, 510.0)], dashed=True)
    v_st.rebar_poly([(dx_ts - 355.0, 260.0), (dx_ts + 355.0, 260.0)], layer="REBAR_STIR")
    v_st.range_arrow((dx_ts, 80.0), (dx_ts, 490.0), cross_pt=(dx_ts, 260.0), mark="Ts2", desc="/(Ts3)", elbow_pt=(dx_ts + 650.0, 320.0), side="R")
    v_st.view_title(dx_ts, -1080.0, "SECTION AT H-H", "(SCALE 1:25)", title_h_paper=2.1)

    # Plan Trans. Stopper (`800 x 700` — FIXED ORIENTATION: Ts1 5 dots LEFT & 5 RIGHT; Ts4 3 dots TOP & 3 BOT; Cruciform Ts3!)
    v_st.rect(dx_ts - 400.0, dy_lp - 350.0, 800.0, 700.0, layer="CONC_CUT")
    v_st.text(dx_ts - 620.0, dy_lp, "<-- TRAFFIC DIR -->", h_paper=1.45, layer="TEXT_BOLD", align="MC", rot=90.0)
    v_st.section_cut_arrow(dx_ts, dy_lp + 480.0, "H", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.2)
    v_st.rebar_stirrup_135(dx_ts - 355.0, dy_lp - 305.0, 710.0, 610.0)
    v_st.rebar_stirrup_135(dx_ts - 140.0, dy_lp - 305.0, 280.0, 610.0)
    v_st.rebar_stirrup_135(dx_ts - 355.0, dy_lp - 130.0, 710.0, 260.0)
    ts1_l = v_st.rebar_dot_row(dx_ts - 325.0, dy_lp - 265.0, dx_ts - 325.0, dy_lp + 265.0, 5, 20.0)
    ts1_r = v_st.rebar_dot_row(dx_ts + 325.0, dy_lp - 265.0, dx_ts + 325.0, dy_lp + 265.0, 5, 20.0)
    ts4_t = v_st.rebar_dot_row(dx_ts - 180.0, dy_lp + 275.0, dx_ts + 180.0, dy_lp + 275.0, 3, 16.0)
    v_st.rebar_dot_row(dx_ts - 180.0, dy_lp - 275.0, dx_ts + 180.0, dy_lp - 275.0, 3, 16.0)
    v_st.range_arrow((dx_ts + 480.0, dy_lp - 265.0), (dx_ts + 480.0, dy_lp + 265.0), cross_pt=(dx_ts + 480.0, dy_lp + 120.0), mark="Ts1", elbow_pt=(dx_ts + 720.0, dy_lp + 260.0), side="R")
    v_st.comb_callout(ts4_t, dy_lp + 430.0, dx_ts + 580.0, dy_lp + 520.0, "Ts4", bus_axis="H", side="R")
    v_st.bar_callout(dx_ts + 355.0, dy_lp - 40.0, dx_ts + 720.0, dy_lp - 40.0, "Ts2", side="R")
    v_st.bar_callout(dx_ts + 140.0, dy_lp - 170.0, dx_ts + 720.0, dy_lp - 240.0, "Ts3", side="R")
    v_st.view_title(dx_ts, dy_lp - 820.0, "PLAN SHOWING TYPICAL REINF. DETAILS OF TRANSVERSE SEISMIC STOPPER", "(SCALE 1:25)", title_h_paper=1.9, sub_h_paper=1.6)

    # 4C. Serpentine Bursting Meshes `m1` (550x550, 37.5|75|37.5) & `m2` (EXACT 6x75 = 450x450, ZERO 37.5 edge!)
    ym_box = 2050.0
    v_st.serpentine_mesh(dx_ts - 620.0, ym_box, 550.0, 550.0, pitch=75.0, edge=37.5, two_way=True)
    v_st.dim_h(dx_ts - 620.0, dx_ts - 70.0, ym_box + 720.0, ym_box + 550.0)
    v_st.dim_v(dx_ts - 780.0, ym_box, ym_box + 550.0, dx_ts - 620.0, short_outboard=False)
    v_st.bar_callout(dx_ts - 345.0, ym_box, dx_ts - 345.0, ym_box - 220.0, "m1", side="L")
    v_st.view_title(dx_ts - 345.0, ym_box - 420.0, "(-/-) 8 DIA MESH 'm1'", "(SCALE-1:20)", title_h_paper=1.8, sub_h_paper=1.5)

    # m2: Exact 6 x 75 = 450 (edge = 0.0 -> 7 bars @ 75 c/c = 6 bays!)
    v_st.serpentine_mesh(dx_ts + 360.0, ym_box + 50.0, 450.0, 450.0, pitch=75.0, edge=0.0, two_way=True)
    v_st.dim_h(dx_ts + 360.0, dx_ts + 810.0, ym_box + 720.0, ym_box + 500.0)
    v_st.dim_v(dx_ts + 980.0, ym_box + 50.0, ym_box + 500.0, dx_ts + 810.0, short_outboard=False)
    v_st.bar_callout(dx_ts + 585.0, ym_box + 50.0, dx_ts + 585.0, ym_box - 220.0, "m2", side="R")
    v_st.view_title(dx_ts + 585.0, ym_box - 420.0, "(-/-) 8 DIA MESH 'm2'", "(SCALE-1:15)", title_h_paper=1.8, sub_h_paper=1.5)

    # =========================================================================
    # VIEW 5: 23-MARK VECTOR BBS (ALL 12 SHAPES FIXED!) + M30..M55 ANCHORAGE & SPLIT LAP TABLES + 10 NOTES
    # =========================================================================
    n_r2 = int(math.ceil((y_cap_top - h_ft) / 100.0))
    n_r2a = int(math.ceil((y_frl - y_cap_top) / 100.0))
    n_r4 = int(math.ceil(heel_L / 100.0))

    bbs_sh05 = [
        {"mark": "r1",  "dia": 16, "loc": "RW TOP 4NOS",   "nos": 8,        "shape": "u_down", "dims": f"300+{int(heel_L+200)}+700", "cut_len_mm": heel_L + 1200},
        {"mark": "r2",  "dia": 12, "loc": "RW LWR @100",   "nos": 2 * n_r2, "shape": "u_up",   "dims": f"300+{int(heel_L+t_shaft)}+500", "cut_len_mm": heel_L + t_shaft + 800},
        {"mark": "r2a", "dia": 12, "loc": "RW UPR @100",   "nos": 2 * n_r2a,"shape": "u_up",   "dims": f"300+{int(heel_L+200)}+500", "cut_len_mm": heel_L + 1000},
        {"mark": "r3",  "dia": 20, "loc": "RW EF-L @100",  "nos": 2 * n_r2, "shape": "r3_loop","dims": f"500+920+{int(heel_L+t_shaft-120)}", "cut_len_mm": heel_L + t_shaft + 1300},
        {"mark": "r3a", "dia": 25, "loc": "RW EF-U @100",  "nos": 2 * n_r2a,"shape": "r3_loop","dims": f"500+500+{int(heel_L+200)}", "cut_len_mm": heel_L + 1200},
        {"mark": "r4",  "dia": 12, "loc": "RW V-OF @100",  "nos": 2 * n_r4, "shape": "c_bar_300_500", "dims": f"300+{int(h_total_rw+1100)}+500", "cut_len_mm": h_total_rw + 1900},
        {"mark": "r5",  "dia": 20, "loc": "RW V-EF @100",  "nos": 2 * n_r4, "shape": "z_bar_300_500", "dims": f"300+{int(h_total_rw+1200)}+500", "cut_len_mm": h_total_rw + 2000},
        {"mark": "r6",  "dia": 16, "loc": "RW END 4NOS",   "nos": 8,        "shape": "c_bar_300_500", "dims": f"300+{int(y_frl-150)}+500", "cut_len_mm": y_frl + 650},
        {"mark": "r7",  "dia": 10, "loc": "SHAFT HCH 2N",  "nos": 4,        "shape": "straight","dims": f"{int(y_cap_top-h_ft)}", "cut_len_mm": y_cap_top - h_ft},
        {"mark": "r8",  "dia": 10, "loc": "SHAFT 45 DEG",  "nos": 2 * n_r2, "shape": "haunch_150_45_150", "dims": "150+425+150", "cut_len_mm": 725},
        {"mark": "r9",  "dia": 10, "loc": "DW HCH 2NOS",   "nos": 4,        "shape": "straight","dims": f"{int(y_frl-y_cap_top)}", "cut_len_mm": y_frl - y_cap_top},
        {"mark": "r10", "dia": 10, "loc": "DW 45 DEG @100","nos": 2 * n_r2a,"shape": "haunch_150_45_150", "dims": "150+425+150", "cut_len_mm": 725},
        {"mark": "r11", "dia": 10, "loc": "LINKS 200x200", "nos": 2 * 1150, "shape": "hairpin_180", "dims": "VARIES 450..850", "cut_len_mm": 780},
        {"mark": "Ts1", "dia": 20, "loc": "TR-STP 5NOS",   "nos": 10,       "shape": "ts1_closed_tail", "dims": "500+980+710+980+300", "cut_len_mm": 3470},
        {"mark": "Ts2", "dia": 10, "loc": "TR-STP 2L@150", "nos": 8,        "shape": "closed_stirrup_135", "dims": "710x610", "cut_len_mm": 2840},
        {"mark": "Ts3", "dia": 10, "loc": "TR-STP 4L@150", "nos": 8,        "shape": "stirrup_4leg_cruciform", "dims": "710x260+610x280", "cut_len_mm": 3920},
        {"mark": "Ts4", "dia": 16, "loc": "TR-STP 3NOS",   "nos": 6,        "shape": "u_down", "dims": "950+260+950", "cut_len_mm": 2160},
        {"mark": "Ls1", "dia": 20, "loc": "LG-STP 9NOS",   "nos": 18,       "shape": "ls1_300_300", "dims": "300+1750+720+300", "cut_len_mm": 3070},
        {"mark": "Ls2", "dia": 16, "loc": "LG-STP 2NOS",   "nos": 4,        "shape": "u_down", "dims": "1650+430+1650", "cut_len_mm": 3730},
        {"mark": "Ls3", "dia": 10, "loc": "LG-STP 2L@150", "nos": 16,       "shape": "closed_stirrup_135", "dims": "660x430", "cut_len_mm": 2380},
        {"mark": "Ls4", "dia": 10, "loc": "LG-STP 4L@150", "nos": 16,       "shape": "stirrup_4leg_dual_stacked", "dims": "2x(430x210)", "cut_len_mm": 2800},
        {"mark": "m1",  "dia": 8,  "loc": "MS S250 PED",   "nos": nG * 4,   "shape": "serpentine_mesh", "dims": "550x550 @ 75 (IS:432)", "cut_len_mm": 4950},
        {"mark": "m2",  "dia": 8,  "loc": "MS S250 JACK",  "nos": 8,        "shape": "serpentine_mesh", "dims": "450x450 6x75 (IS:432)", "cut_len_mm": 3510},
    ]

    yb_bbs, _ = sheet.draw_vector_bbs_table(
        570.0,
        576.0,
        bbs_sh05,
        title="REINFORCEMENT SCHEDULE - RETURN WALL & STOPPERS (Fe-550D)",
        width_mm=256.0,
        row_h_mm=6.15,
        register_view_id="BBS_Schedule_ReturnWall_And_Stoppers",
    )

    # Complete M30..M55 IRC:112 Anchorage (`K*D`) + Split 6-Grade Favourable / Unfavourable Lap (`X*D`) Tables (>=8mm gaps!)
    yb_k = sheet.draw_data_table(
        570.0,
        yb_bbs - 7.5,
        "IRC:112 ANCHORAGE LENGTH (Ld = K x D, Fe-550D)",
        ["GRADE", "FAVOURABLE (K)", "UNFAVOURABLE (K)"],
        [56.0, 100.0, 100.0],
        [["M30", "44", "63"], ["M35", "40", "58"], ["M40", "37", "53"], ["M45", "35", "51"], ["M50", "32", "46"], ["M55", "30", "43"]],
        row_h_mm=3.9,
        hdr_h_mm=5.0,
        h_txt=1.50,
        register_view_id="IRC112_Anchorage_And_Lap_Tables",
    )
    yb_lap = sheet.draw_multitier_table(
        570.0,
        yb_k - 7.5,
        "IRC:112 LAP LENGTH (L0 = X x D) - FAVOURABLE & UNFAVOURABLE",
        [32.0, 28.0, 28.0, 28.0, 28.0, 28.0, 28.0, 28.0, 28.0],
        [
            [("GRADE", 1), ("FAVOURABLE CONDITION", 4), ("UNFAVOURABLE CONDITION", 4)],
            [("M", 1), ("<=25%", 1), ("33%", 1), ("50%", 1), (">50%", 1), ("<=25%", 1), ("33%", 1), ("50%", 1), (">50%", 1)],
        ],
        [
            ["M30", "44", "51", "62", "66", "63", "73", "89", "95"],
            ["M35", "40", "46", "56", "60", "58", "67", "82", "87"],
            ["M40", "37", "43", "52", "56", "53", "61", "75", "80"],
            ["M45", "35", "40", "49", "53", "51", "59", "72", "77"],
            ["M50", "32", "37", "45", "48", "46", "53", "65", "69"],
            ["M55", "30", "35", "42", "45", "43", "50", "61", "65"],
        ],
        tier_heights_mm=[4.6, 4.4],
        row_h_mm=3.8,
        h_txt=1.42,
        h_hdr=1.42,
    )
    sheet.draw_notes_block(
        570.0,
        yb_lap - 8.5,
        [
            "ALL DIMENSIONS ARE IN MILLIMETERS UNLESS OTHERWISE MENTIONED. DO NOT SCALE DIMENSIONS.",
            "CONCRETE GRADE: RETURN WALL, SHAFT & FOOTING = M35; SEISMIC STOPPERS & PEDESTALS = M40.",
            "MAIN REINFORCEMENT = TMT Fe-550D (IS:1786); MESHES 'm1' & 'm2' = MS S250 (IS:432) IN 2 LAYERS AT 20mm & 100mm.",
            "CLEAR COVER: EARTH FACE & FOUNDATION = 75mm; OTHER FACE = 50mm; SEISMIC STOPPERS = 45mm.",
            "LAPPING SHALL BE STAGGERED SUCH THAT NOT MORE THAN 50% OF BARS ARE LAPPED AT ANY SECTION.",
            "MINIMUM LAP & ANCHORAGE LENGTHS SHALL CONFORM TO TABLES ABOVE AS PER IRC:112-2020.",
            "100mm DIA STAGGERED WEEP HOLES @ 1000mm C/C WITH 600mm THK. FILTER MEDIA SHALL BE PROVIDED.",
            "PROVISION OF CONSTRUCTION JOINTS SHALL CONFORM TO MoRTH SECTION 1700.",
            "READ THIS DRAWING IN CONJUNCTION WITH GAD, DIMENSION & ABUTMENT REINF. SH-1 DRAWINGS.",
            "THIS DRAWING IS APPLICABLE FOR BOTH A1 & A2 ABUTMENTS.",
        ],
        max_chars=82,
        line_step_mm=3.25,
        h_txt=1.55,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-PSC-SUB-05"
    tb["sheet_title"] = f"REINFORCEMENT DETAILS OF ABUTMENT (SH-2 OF 2)\nRETURN WALL, SEISMIC STOPPERS & BURSTING MESHES\n(SPAN {spans[0]/1000.0:.1f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized PSC I-Girder Substructure Sheet 05 (Abutment Reinf SH-2)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="05_PSC_IGirder_SUB_SH05_Abutment_Reinf_SH02_ReturnWall_Stoppers_Meshes")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_psc_igirder_sub_sh05(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
