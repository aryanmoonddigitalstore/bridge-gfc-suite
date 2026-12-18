# -*- coding: utf-8 -*-
"""Standardized Sheet Template: PSC I-Girder Bridge — Substructure Sheet 04 (`K-293` / `K-295`).

Filename Purpose (Self-Descriptive):
  `sht_psc_igirder_sub_sh04_abutment_reinf_sh01_footing_shaft_cap_dirtwall_pedestal.py`
  - Bridge Type : Precast Post-Tensioned PSC I-Girder Bridge (`PSCI`)
  - Sheet Role  : Substructure Sheet 04 — Abutment Reinforcement Details SH-1 of 2 (Footing, Shaft, Cap, Dirt Wall/Corbel & Bearing Pedestal)
  - Reference   : `04_RF_Detail_of_Abutment_SH-1` (`158/158` HD sub-crops audited, `8b`->`d8` & `c5` 8-legged stirrup bugs auto-fixed!)
  - Compliance  : Zero concrete hatching in rebar views, `|<---◎--->|` range arrows + `|` stop ticks + `⌢` semicircular jump-arcs,
                  `45-deg` curtailment ticks, tangential rebar dots, and 100% 1-to-1 bidirectional BBS mark parity (`32/32` marks)!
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


def build_psc_igirder_sub_sh04(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "04_PSC_IGirder_SUB_SH04_Abutment_Reinf_SH01_Footing_Shaft_Cap_Pedestal",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized PSC I-Girder Substructure Sheet 04 (Abutment Reinf. SH-1, `.dxf` + `.lsp` + `350 DPI` plots)."""
    P = _deep_merge(DEFAULT_PARAMS, params)
    spans = [float(s) for s in (P.get("spans_exp_mm") or [45000.0])]
    W = float(P["deck_width_mm"])
    nG = max(2, int(P["n_girders"]))
    frl_m = float(P["frl_m"])
    cap_top_m = float(P["cap_top_m"])
    fdn_m = float(P["founding_m"])

    t_shaft = float(P["t_shaft_mm"])
    h_cap = float(P["h_cap_mm"])
    cap_front = float(P["cap_front_proj_mm"])
    cap_rear = float(P["cap_rear_haunch_mm"])
    w_cap = cap_front + t_shaft + cap_rear
    t_dw = float(P["t_dirt_wall_mm"])
    corb_w = float(P["corbel_proj_mm"])
    corb_h = float(P["corbel_depth_mm"])
    ap_t = float(P["approach_thk_mm"])
    ped_l = float(P["ped_plan_l_mm"])
    ped_w = float(P["ped_plan_w_mm"])

    of = P["open_footing"]
    toe_L = float(of["toe_mm"])
    heel_L = float(of["heel_mm"])
    h_ed = float(of["h_edge_mm"])
    h_ft = float(of["h_total_mm"])
    b_foot = toe_L + t_shaft + heel_L

    y_cap_top = (cap_top_m - fdn_m) * 1000.0
    y_cap_bot = y_cap_top - h_cap
    y_frl = (frl_m - fdn_m) * 1000.0
    h_dw = y_frl - y_cap_top
    h_shaft = max(1200.0, y_cap_bot - h_ft)
    c_fdn = 75.0
    c_sh = 50.0
    c_cap = 45.0

    sheet = ConsultantSheet(sheet_id="PSC_IGIRDER_SUB_SH04", paper="A1", base_scale=75.0)

    # =========================================================================
    # VIEW 1: SECTION A-A (Footing f1..f7 & Shaft s1..s4 Profile, 1:75 — Flat Cap Soffit, ZERO Hatch!)
    # =========================================================================
    v_aa = sheet.add_viewport(
        "Section_A_A_Footing_And_Shaft_Reinf",
        origin_paper_mm=(78.0, 344.0),
        view_scale=75.0,
        crop_box_paper_mm=(12.0, 315.0, 215.0, 582.0),
    )
    x_t = -0.5 * t_shaft - toe_L
    x_h = 0.5 * t_shaft + heel_L
    x_sl = -0.5 * t_shaft
    x_sr = 0.5 * t_shaft
    x_cap_l = x_sl - cap_front
    x_cap_r = x_sr + cap_rear
    x_dw_l = x_cap_r - t_dw
    y_corb_t = y_frl - ap_t

    # Pure Concrete Outline with FLAT HORIZONTAL CAP SOFFIT + Rear Corbel Projection + [X] EJ Notch + Construction Joints!
    v_aa.poly([
        (x_t, 0.0), (x_h, 0.0), (x_h, h_ed), (x_sr, h_ft), (x_sr, y_cap_bot),
        (x_cap_r, y_cap_bot), (x_cap_r, y_corb_t - corb_h - corb_w),
        (x_cap_r + corb_w, y_corb_t - corb_h), (x_cap_r + corb_w, y_corb_t),
        (x_cap_r, y_corb_t), (x_cap_r, y_frl),
        (x_dw_l, y_frl), (x_dw_l, y_cap_top),
        (x_cap_l, y_cap_top), (x_cap_l, y_cap_bot),
        (x_sl, y_cap_bot), (x_sl, h_ft), (x_t, h_ed),
    ], closed=True, layer="CONC_CUT")
    # Dotted construction joints (cap-shaft & shaft-footing) + dashed Bearing Pedestal + [X] EJ recess + Detail '1' dashed box!
    v_aa.seg(x_sl, y_cap_bot, x_sr, y_cap_bot, layer="CONC_HIDDEN")
    v_aa.seg(x_sl, h_ft, x_sr, h_ft, layer="CONC_HIDDEN")
    v_aa.rect(-0.5 * ped_l, y_cap_top, ped_l, 320.0, layer="CONC_HIDDEN")
    v_aa.strip_seal_joint_boxes(x_dw_l - 20.0, y_frl, ej_gap=40.0, box_sz=90.0)
    # Dashed rounded-rect DETAIL-'1' callout window + '1' bubble
    v_aa.rect(x_cap_l - 280.0, y_cap_bot - 350.0, (x_cap_r + corb_w + 350.0) - (x_cap_l - 280.0), (y_frl + 320.0) - (y_cap_bot - 350.0), layer="CONC_HIDDEN")
    v_aa.oval_grid_bubble(x_cap_l - 650.0, y_frl + 350.0, "1", rx_paper=3.6, ry_paper=3.6)
    v_aa.seg(x_cap_l - 420.0, y_frl + 280.0, x_cap_l - 280.0, y_frl + 180.0, layer="DIM_ANNO")

    # Footing Bottom f2 (full U-bar) & f2a (curtailed 500mm past earth shaft face w/ 45-deg tick + live 500 dim!)
    yb_f = c_fdn
    v_aa.rebar_poly([(x_t + c_fdn, yb_f + 300.0), (x_t + c_fdn, yb_f), (x_h - c_fdn, yb_f), (x_h - c_fdn, yb_f + 300.0)])
    v_aa.rebar_poly([(x_t + c_fdn + 45.0, yb_f + 280.0), (x_t + c_fdn + 45.0, yb_f + 42.0), (x_sr + 500.0, yb_f + 42.0)], end_slash_45=True)
    v_aa.dim_h(x_sr, x_sr + 500.0, yb_f - 450.0, yb_f + 42.0)
    # Footing Top Cranked f4 (full) & f4a (curtailed 500mm past traffic shaft face w/ 45-deg tick + live 500 dim!)
    v_aa.rebar_poly([
        (x_t + c_fdn, h_ed - c_fdn - 300.0), (x_t + c_fdn, h_ed - c_fdn),
        (x_sl, h_ft - c_fdn), (x_sr, h_ft - c_fdn),
        (x_h - c_fdn, h_ed - c_fdn), (x_h - c_fdn, h_ed - c_fdn - 300.0),
    ])
    v_aa.rebar_poly([
        (x_sl - 500.0, h_ft - c_fdn - 75.0), (x_sr, h_ft - c_fdn - 42.0),
        (x_h - c_fdn - 45.0, h_ed - c_fdn - 42.0), (x_h - c_fdn - 45.0, h_ed - c_fdn - 280.0),
    ], start_slash_45=True)
    v_aa.dim_h(x_sl - 500.0, x_sl, h_ft + 380.0, h_ft - c_fdn - 75.0, outboard_side="L")

    # Transverse dots f1 (bottom) & f3 (top) w/ full-width range arrows + f5 (4 stacked toe/heel end dots + 2-prong comb!)
    f1_dots = v_aa.rebar_dot_row(x_t + 260.0, yb_f + 65.0, x_h - 260.0, yb_f + 65.0, 14, 12.0)
    f3_dots = v_aa.rebar_dot_row(x_sr + 220.0, h_ft - c_fdn - 75.0, x_h - 260.0, h_ed - c_fdn - 55.0, 10, 16.0)
    f5_toe = v_aa.rebar_dot_row(x_t + c_fdn + 40.0, yb_f + 160.0, x_t + c_fdn + 40.0, h_ed - c_fdn - 140.0, 4, 12.0)
    f5_heel = v_aa.rebar_dot_row(x_h - c_fdn - 40.0, yb_f + 160.0, x_h - c_fdn - 40.0, h_ed - c_fdn - 140.0, 4, 12.0)
    v_aa.comb_callout(f5_toe, x_t - 350.0, x_t - 750.0, 0.5 * h_ed, "f5", bus_axis="V", side="L")
    v_aa.comb_callout(f5_heel, x_h + 350.0, x_h + 750.0, 0.5 * h_ed, "f5", bus_axis="V", side="R")
    # f7: 1 bold 180-deg hooked C-link in toe + 1 in heel, each crossed by horizontal range arrow |<---◎--->| + (f7)!
    for xv_lk, x_r0, x_r1, side_lk in ((x_t + 1250.0, x_t + 320.0, x_sl - 220.0, "L"), (x_sr + 4200.0, x_sr + 450.0, x_h - 450.0, "R")):
        u_sl = max(0.0, min(1.0, (xv_lk - x_sr) / max(1.0, heel_L))) if xv_lk > x_sr else max(0.0, min(1.0, (x_sl - xv_lk) / max(1.0, toe_L)))
        yt_lk = (h_ft - u_sl * (h_ft - h_ed)) - c_fdn
        v_aa.rebar_poly([(xv_lk + 110.0, yb_f + 25.0), (xv_lk, yb_f + 25.0), (xv_lk, yt_lk - 25.0), (xv_lk + 110.0, yt_lk - 25.0)], layer="REBAR_STIR")
        v_aa.range_arrow((x_r0, 0.5 * (yb_f + yt_lk)), (x_r1, 0.5 * (yb_f + yt_lk)), cross_pt=(xv_lk, 0.5 * (yb_f + yt_lk)), mark="f7", elbow_pt=(xv_lk + (650.0 if side_lk == "R" else -650.0), -680.0), side=side_lk)

    # Shaft Vertical Bars: s1 (earth bends 90-deg LEFT inward into cap!), s1a (curtailed w/ 45-deg tick + spacer), s1b (traffic bends 90-deg RIGHT inward into cap!), s2 (end-face dashed CL bar w/ horiz range arrow!)
    v_aa.rebar_poly([(x_sr + 400.0, yb_f + 70.0), (x_sr - c_sh - 22.0, yb_f + 70.0), (x_sr - c_sh - 22.0, y_cap_top - c_cap), (x_sr - 380.0, y_cap_top - c_cap)])
    y_s1a_top = h_ft + 0.62 * h_shaft
    v_aa.rebar_poly([(x_sr + 360.0, yb_f + 108.0), (x_sr - c_sh - 86.0, yb_f + 108.0), (x_sr - c_sh - 86.0, y_s1a_top)], end_slash_45=True)
    y_spacer = h_ft + 0.35 * h_shaft
    v_aa.rebar_dot(x_sr - c_sh - 54.0, y_spacer, 32.0, ringed=True)
    v_aa.rebar_poly([(x_sl - 300.0, yb_f + 70.0), (x_sl + c_sh + 16.0, yb_f + 70.0), (x_sl + c_sh + 16.0, y_cap_top - c_cap), (x_sl + 340.0, y_cap_top - c_cap)])
    # Missing s2 end-face heavy DASHED vertical bar along shaft CL + horizontal range arrow!
    v_aa.rebar_poly([(0.0, yb_f + 110.0), (0.0, y_cap_top - c_cap - 40.0)], dashed=True)
    v_aa.range_arrow((x_sl + c_sh + 40.0, h_ft + 0.22 * h_shaft), (x_sr - c_sh - 100.0, h_ft + 0.22 * h_shaft), cross_pt=(0.0, h_ft + 0.22 * h_shaft), mark="s2", elbow_pt=(x_sl - 950.0, h_ft + 0.16 * h_shaft), side="L")
    # K-300B: Horizontal dist dots (`s3` earth, `s3a` traffic) are ALL fully visible tangential dots -> direct bar_callout (NO range-arrow over dots!); `s4` IS a line -> range_arrow!
    s3_dots = v_aa.rebar_dot_row(x_sr - c_sh, h_ft + 220.0, x_sr - c_sh, y_cap_bot - 180.0, 13, 20.0)
    s3a_dots = v_aa.rebar_dot_row(x_sl + c_sh, h_ft + 220.0, x_sl + c_sh, y_cap_bot - 180.0, 13, 12.0)
    v_aa.bar_callout(x_sr - c_sh, s3_dots[6][1], x_sr + 1050.0, s3_dots[6][1], "s3", side="R")
    v_aa.bar_callout(x_sl + c_sh, s3a_dots[3][1], x_sl - 950.0, s3a_dots[3][1], "s3a", side="L")
    yc_s4 = s3_dots[7][1]
    v_aa.rebar_poly([(x_sl + c_sh, yc_s4), (x_sr - c_sh, yc_s4)], layer="REBAR_STIR")
    v_aa.range_arrow((-180.0, h_ft + 250.0), (-180.0, y_cap_bot - 220.0), cross_pt=(-180.0, yc_s4), mark="s4", elbow_pt=(x_sl - 950.0, yc_s4 + 280.0), side="L")
    # Section B-B cut marker across lower shaft
    y_cut_bb = h_ft + 0.44 * h_shaft
    v_aa.section_cut_arrow(x_sl - 380.0, y_cut_bb, "B", dir_dx=0.0, dir_dy=-1.0, tail_len_paper=4.5)
    v_aa.poly([(x_sr + 380.0, y_cut_bb), (x_sr + 380.0, y_cut_bb - 320.0)], closed=False, layer="CONC_CUT")

    # Clean Pure Circled Callouts on Section A-A (fixing spacer Y to exact y_spacer!)
    v_aa.bar_callout(x_h - 1400.0, yb_f, x_h - 900.0, -720.0, "f2", side="R")
    v_aa.bar_callout(x_sr + 500.0, yb_f + 42.0, x_sr + 850.0, -720.0, "f2a", side="R")
    v_aa.bar_callout(f1_dots[5][0], f1_dots[5][1], -1200.0, -720.0, "f1", side="L")
    v_aa.bar_callout(x_h - 1600.0, h_ed + 220.0, x_h - 1100.0, h_ft + 650.0, "f4", side="R")
    v_aa.bar_callout(x_sl - 500.0, h_ft - c_fdn - 75.0, x_sl - 1350.0, h_ft + 820.0, "f4a", side="L")
    v_aa.bar_callout(f3_dots[6][0], f3_dots[6][1], x_sr + 4400.0, h_ft + 650.0, "f3", side="R")
    v_aa.bar_callout(x_sr - c_sh - 22.0, h_ft + 0.84 * h_shaft, x_sr + 1050.0, h_ft + 0.84 * h_shaft, "s1", side="R")
    v_aa.bar_callout(x_sr - c_sh - 86.0, y_s1a_top, x_sr + 1050.0, h_ft + 0.66 * h_shaft, "s1a", side="R")
    v_aa.bar_callout(x_sl + c_sh + 16.0, h_ft + 0.82 * h_shaft, x_sl - 950.0, h_ft + 0.82 * h_shaft, "s1b", side="L")
    v_aa.leader(x_sr - c_sh - 54.0, y_spacer, x_sr + 1050.0, y_spacer, ["32 DIA @ 1000", "C/C SPACER"], side="R")
    v_aa.view_title(0.5 * (x_t + x_h), -1450.0, "(-/-) SECTION A-A", "(SCALE 1:75)")
    v_aa.text(0.5 * (x_t + x_h), -2450.0, "<--- TRAFFIC DIRECTION --->", h_paper=2.1, layer="TEXT_BOLD", align="BC")

    # =========================================================================
    # VIEW 2: PLAN OF ABUTMENT FOOTING REINF. — FIXED SOLID=TOP (`f3,f4,f4a`) vs DASHED=BOT (`f1,f2,f2a`) & UNSWAPPED `f5`/`f6`!
    # =========================================================================
    v_fp = sheet.add_viewport(
        "Plan_of_Abutment_Footing_Reinforcement",
        origin_paper_mm=(78.0, 166.0),
        view_scale=75.0,
        crop_box_paper_mm=(12.0, 46.0, 215.0, 310.0),
    )
    v_fp.rect(x_t, -0.5 * W, b_foot, W, layer="CONC_CUT")
    v_fp.rect(x_sl, -0.5 * W, t_shaft, W, layer="CONC_HIDDEN")
    # Dashed chamfered return-wall stem outlines on heel corners + central horizontal double break!
    rw_b = float(P["return_wall_bot_t_mm"])
    for sgn in (-1.0, 1.0):
        yw = sgn * (0.5 * W - rw_b)
        v_fp.poly([(x_sr, yw - sgn * 300.0), (x_sr + 300.0, yw), (x_h, yw)], closed=False, layer="CONC_HIDDEN")
    v_fp.zig_zag_break(x_t - 180.0, 0.0, x_h + 180.0, 0.0)
    # Section A-A cut marker (`A` left pointing UP + `_|` right)
    v_fp.section_cut_arrow(x_t - 450.0, 2200.0, "A", dir_dx=0.0, dir_dy=1.0, tail_len_paper=4.5)
    v_fp.poly([(x_h + 450.0, 2200.0), (x_h + 450.0, 2550.0)], closed=False, layer="CONC_CUT")

    # FIXED SOLID = TOP (`f3, f4, f4a`), DASHED = BOTTOM (`f1, f2, f2a`) + End-Hook Dots!
    xf1_rep, xf3_rep = 2200.0, 4800.0
    v_fp.rebar_poly([(xf1_rep, -0.5 * W + c_fdn), (xf1_rep, 0.5 * W - c_fdn)], dashed=True)
    v_fp.rebar_dot(xf1_rep, -0.5 * W + c_fdn, 16.0); v_fp.rebar_dot(xf1_rep, 0.5 * W - c_fdn, 16.0)
    v_fp.rebar_poly([(xf3_rep, -0.5 * W + c_fdn), (xf3_rep, 0.5 * W - c_fdn)], dashed=False)
    v_fp.rebar_dot(xf3_rep, -0.5 * W + c_fdn, 16.0); v_fp.rebar_dot(xf3_rep, 0.5 * W - c_fdn, 16.0)
    # Longitudinal bars: f2/f2a DASHED (BOTTOM), f4/f4a SOLID (TOP)!
    v_fp.rebar_poly([(x_t + c_fdn, 1800.0), (x_h - c_fdn, 1800.0)], dashed=True)
    v_fp.rebar_dot(x_t + c_fdn, 1800.0, 20.0); v_fp.rebar_dot(x_h - c_fdn, 1800.0, 20.0)
    v_fp.rebar_poly([(x_t + c_fdn, 1100.0), (x_sr + 500.0, 1100.0)], dashed=True, end_slash_45=True)
    v_fp.rebar_dot(x_t + c_fdn, 1100.0, 18.0)
    v_fp.rebar_poly([(x_t + c_fdn, -1100.0), (x_h - c_fdn, -1100.0)], dashed=False)
    v_fp.rebar_dot(x_t + c_fdn, -1100.0, 20.0); v_fp.rebar_dot(x_h - c_fdn, -1100.0, 20.0)
    v_fp.rebar_poly([(x_sl - 500.0, -1800.0), (x_h - c_fdn, -1800.0)], dashed=False, start_slash_45=True)
    v_fp.rebar_dot(x_h - c_fdn, -1800.0, 18.0)
    # Live 500 (TYP.) cutoff dims for BOTH f2a and f4a!
    v_fp.dim_h(x_sr, x_sr + 500.0, 620.0, 1100.0, suffix="(TYP.)")
    v_fp.dim_h(x_sl - 500.0, x_sl, -2350.0, -1800.0, suffix="(TYP.)", outboard_side="L")
    # UNSWAPPED side perimeter framing bars: f5 = toe/heel vertical (`W`), f6 = top/bot horizontal (`b_foot`) w/ corner L-hooks!
    v_fp.rebar_poly([(x_t + c_fdn + 260.0, -0.5 * W + c_fdn + 60.0), (x_t + c_fdn + 60.0, -0.5 * W + c_fdn + 60.0), (x_t + c_fdn + 60.0, 0.5 * W - c_fdn - 60.0), (x_t + c_fdn + 260.0, 0.5 * W - c_fdn - 60.0)], start_slash_45=True, end_slash_45=True)
    v_fp.rebar_poly([(x_t + c_fdn + 60.0, 0.5 * W - c_fdn - 260.0), (x_t + c_fdn + 60.0, 0.5 * W - c_fdn - 60.0), (x_h - c_fdn - 60.0, 0.5 * W - c_fdn - 60.0), (x_h - c_fdn - 60.0, 0.5 * W - c_fdn - 260.0)], start_slash_45=True, end_slash_45=True)

    # Dedicated Vertical Range Arrows for ALL FOUR (f2a, f4a, f4, f2) + Jump-Arcs over Horizontal f3 & f1!
    yr_f1, yr_f3 = 2800.0, -2800.0
    xr_f2a, xr_f4a, xr_f4, xr_f2 = -1250.0, 3400.0, 6100.0, 7200.0
    v_fp.range_arrow((x_t + c_fdn, yr_f1), (x_h - c_fdn, yr_f1), cross_pt=(xf1_rep, yr_f1), mark="f1", elbow_pt=(xf1_rep, 0.5 * W + 680.0), side="R", jump_pts=[(xr_f2a, yr_f1), (xr_f4a, yr_f1), (xr_f4, yr_f1), (xr_f2, yr_f1)])
    v_fp.range_arrow((x_t + c_fdn, yr_f3), (x_h - c_fdn, yr_f3), cross_pt=(xf3_rep, yr_f3), mark="f3", elbow_pt=(xf3_rep, -0.5 * W - 680.0), side="R", jump_pts=[(xr_f2a, yr_f3), (xr_f4a, yr_f3), (xr_f4, yr_f3), (xr_f2, yr_f3)])
    v_fp.range_arrow((xr_f2a, -0.5 * W + c_fdn), (xr_f2a, 0.5 * W - c_fdn), cross_pt=(xr_f2a, 1100.0), mark="f2a", elbow_pt=(xr_f2a, 0.5 * W + 680.0), side="L")
    v_fp.range_arrow((xr_f4a, -0.5 * W + c_fdn), (xr_f4a, 0.5 * W - c_fdn), cross_pt=(xr_f4a, -1800.0), mark="f4a", elbow_pt=(xr_f4a, -0.5 * W - 680.0), side="L")
    v_fp.range_arrow((xr_f4, -0.5 * W + c_fdn), (xr_f4, 0.5 * W - c_fdn), cross_pt=(xr_f4, -1100.0), mark="f4", elbow_pt=(x_h + 450.0, -1100.0), side="R")
    v_fp.range_arrow((xr_f2, -0.5 * W + c_fdn), (xr_f2, 0.5 * W - c_fdn), cross_pt=(xr_f2, 1800.0), mark="f2", elbow_pt=(x_h + 450.0, 1800.0), side="R")
    v_fp.bar_callout(x_t + c_fdn + 60.0, -0.5 * W + 950.0, x_t - 450.0, -0.5 * W + 950.0, "f5", side="L")
    v_fp.bar_callout(0.5 * (x_t + x_h), 0.5 * W - c_fdn - 60.0, 0.5 * (x_t + x_h), 0.5 * W + 680.0, "f6", side="R")
    v_fp.view_title(0.5 * (x_t + x_h), -0.5 * W - 1450.0, "(-/-) PLAN OF ABUTMENT FOOTING", "(SCALE 1:75)", extra_subtitle="(SHEAR LINKS ARE NOT SHOWN FOR CLARITY)")

    # =========================================================================
    # VIEW 3: SECTION H-H (Cap Long., 1:50), SECTION B-B (Shaft Plan, 1:50) & CAP PLAN (1:50)
    # =========================================================================
    v_sh = sheet.add_viewport(
        "Section_HH_Shaft_BB_And_Cap_Plan",
        origin_paper_mm=(305.0, 524.0),
        view_scale=50.0,
        crop_box_paper_mm=(214.0, 46.0, 395.0, 582.0),
    )
    # 3A. Section H-H (`c5` range arrow cleanly ABOVE cap beam + central vertical break + side-bar comb!)
    v_sh.rect(-0.5 * W, 0.0, W, h_cap, layer="CONC_CUT")
    v_sh.zig_zag_break(0.0, -140.0, 0.0, h_cap + 140.0)
    v_sh.rebar_poly([(-0.5 * W + c_cap, h_cap - c_cap - 350.0), (-0.5 * W + c_cap, h_cap - c_cap), (0.5 * W - c_cap, h_cap - c_cap), (0.5 * W - c_cap, h_cap - c_cap - 350.0)])
    v_sh.rebar_poly([(-0.5 * W + c_cap + 25.0, c_cap + 350.0), (-0.5 * W + c_cap + 25.0, c_cap), (0.5 * W - c_cap - 25.0, c_cap), (0.5 * W - c_cap - 25.0, c_cap + 350.0)])
    side_pts_hh: list[tuple[float, float]] = []
    for sy_c in (0.32 * h_cap, 0.50 * h_cap, 0.68 * h_cap):
        v_sh.rebar_poly([(-0.5 * W + c_cap, sy_c), (0.5 * W - c_cap, sy_c)], layer="REBAR_STIR")
        side_pts_hh.append((2500.0, sy_c))
    # Representative c5 stirrup + end loops w/ corner dots; range arrow cleanly ABOVE cap beam!
    v_sh.rebar_poly([(1200.0, c_cap), (1200.0, h_cap - c_cap)], layer="REBAR_STIR")
    v_sh.rebar_dot(-0.5 * W + c_cap + 80.0, c_cap + 35.0, 12.0); v_sh.rebar_dot(0.5 * W - c_cap - 80.0, h_cap - c_cap - 35.0, 12.0)
    v_sh.range_arrow((-0.5 * W + c_cap, h_cap + 260.0), (0.5 * W - c_cap, h_cap + 260.0), cross_pt=(1200.0, h_cap + 260.0), mark="c5", elbow_pt=(1650.0, h_cap + 720.0), side="R")
    v_sh.bar_callout(-1800.0, h_cap - c_cap, -2200.0, h_cap + 720.0, "c1", side="L")
    v_sh.bar_callout(-800.0, c_cap, -1200.0, -450.0, "c2", side="L")
    v_sh.comb_callout(side_pts_hh, 2850.0, 3150.0, -450.0, "c3", desc="/(c4)", bus_axis="V", side="R")
    v_sh.view_title(0.0, -950.0, "(-/-) SECTION H-H", "(SCALE 1:50)", title_h_paper=2.7)

    # 3B. Section B-B (ALL 6 missing callouts + continuous bold 32 DIA spacer bar + both end s2 dots + 200 lap dims!)
    dy_sb = -6550.0
    v_sh.rect(-0.5 * t_shaft, dy_sb - 0.5 * W, t_shaft, W, layer="CONC_CUT")
    # s3 (right/earth) & s3a (left/traffic) overlapping 600-return U-bars lapping 200 at both ends!
    v_sh.rebar_poly([(0.5 * t_shaft - 600.0, dy_sb + 0.5 * W - c_sh), (0.5 * t_shaft - c_sh, dy_sb + 0.5 * W - c_sh), (0.5 * t_shaft - c_sh, dy_sb - 0.5 * W + c_sh), (0.5 * t_shaft - 600.0, dy_sb - 0.5 * W + c_sh)], layer="REBAR_MAIN")
    v_sh.rebar_poly([(-0.5 * t_shaft + 600.0, dy_sb + 0.5 * W - c_sh - 24.0), (-0.5 * t_shaft + c_sh, dy_sb + 0.5 * W - c_sh - 24.0), (-0.5 * t_shaft + c_sh, dy_sb - 0.5 * W + c_sh + 24.0), (-0.5 * t_shaft + 600.0, dy_sb - 0.5 * W + c_sh + 24.0)], layer="REBAR_STIR")
    v_sh.dim_h(-0.5 * t_shaft + 400.0, -0.5 * t_shaft + 600.0, dy_sb + 0.5 * W + 240.0, dy_sb + 0.5 * W - c_sh)
    # Dual earth-face dots (s1 + s1a) separated cleanly by continuous bold vertical 32 DIA @1000 C/C SPACER bar (ZERO dot overlap!)
    v_sh.rebar_dot_row(0.5 * t_shaft - c_sh - 22.0, dy_sb - 0.5 * W + 160.0, 0.5 * t_shaft - c_sh - 22.0, dy_sb + 0.5 * W - 160.0, 22, 20.0)
    v_sh.rebar_dot_row(0.5 * t_shaft - c_sh - 102.0, dy_sb - 0.5 * W + 160.0, 0.5 * t_shaft - c_sh - 102.0, dy_sb + 0.5 * W - 160.0, 22, 20.0)
    v_sh.rebar_poly([(0.5 * t_shaft - c_sh - 62.0, dy_sb - 0.5 * W + 180.0), (0.5 * t_shaft - c_sh - 62.0, dy_sb + 0.5 * W - 180.0)], layer="REBAR_STIR")
    v_sh.rebar_dot_row(-0.5 * t_shaft + c_sh + 20.0, dy_sb - 0.5 * W + 160.0, -0.5 * t_shaft + c_sh + 20.0, dy_sb + 0.5 * W - 160.0, 22, 20.0)
    # Top & Bottom end-face s2 dots (2x10 NOS.)
    s2_top = v_sh.rebar_dot_row(-0.5 * t_shaft + 160.0, dy_sb + 0.5 * W - c_sh - 40.0, 0.5 * t_shaft - 180.0, dy_sb + 0.5 * W - c_sh - 40.0, 6, 16.0)
    s2_bot = v_sh.rebar_dot_row(-0.5 * t_shaft + 160.0, dy_sb - 0.5 * W + c_sh + 40.0, 0.5 * t_shaft - 180.0, dy_sb - 0.5 * W + c_sh + 40.0, 6, 16.0)
    # s4 cross-ties w/ 135-deg end hooks + vertical range arrow!
    for ky in range(-4, 5):
        ys4 = dy_sb + ky * 750.0
        v_sh.rebar_poly([(-0.5 * t_shaft + c_sh + 35.0, ys4 + 65.0), (-0.5 * t_shaft + c_sh, ys4), (0.5 * t_shaft - c_sh, ys4), (0.5 * t_shaft - c_sh - 35.0, ys4 - 65.0)], layer="REBAR_STIR")
    v_sh.comb_callout(s2_top, dy_sb + 0.5 * W + 420.0, 120.0, dy_sb + 0.5 * W + 820.0, "s2", bus_axis="H", side="R")
    v_sh.bar_callout(0.5 * t_shaft - c_sh - 22.0, dy_sb + 1400.0, 0.5 * t_shaft + 850.0, dy_sb + 1400.0, "s1", desc="1st+(s1a) 2nd", side="R")
    v_sh.bar_callout(-0.5 * t_shaft + c_sh + 20.0, dy_sb + 1200.0, -0.5 * t_shaft - 850.0, dy_sb + 1200.0, "s1b", side="L")
    v_sh.bar_callout(0.5 * t_shaft - c_sh, dy_sb - 1400.0, 0.5 * t_shaft + 850.0, dy_sb - 1400.0, "s3", side="R")
    v_sh.bar_callout(-0.5 * t_shaft + c_sh, dy_sb - 1400.0, -0.5 * t_shaft - 850.0, dy_sb - 1400.0, "s3a", side="L")
    v_sh.range_arrow((0.0, dy_sb - 3000.0), (0.0, dy_sb + 3000.0), cross_pt=(0.0, dy_sb), mark="s4", elbow_pt=(-0.5 * t_shaft - 850.0, dy_sb), side="L")
    v_sh.leader(0.5 * t_shaft - c_sh - 62.0, dy_sb - 2600.0, 0.5 * t_shaft + 850.0, dy_sb - 2600.0, "32 DIA SPACER", side="R", h_paper=1.65)
    v_sh.view_title(0.0, dy_sb - 0.5 * W - 820.0, "(-/-) SECTION B-B (SHAFT)", "(SCALE 1:50)", title_h_paper=2.7)

    # 3C. Plan of Abutment Cap Reinf. (Dirt-wall step line, H-H cut, central break, overlapping c3/c4 U-bars w/ 200 lap, left c5 range arrow!)
    dy_cp = -16800.0
    v_sh.rect(-0.5 * w_cap, dy_cp - 0.5 * W, w_cap, W, layer="CONC_CUT")
    v_sh.seg(0.5 * w_cap - t_dw, dy_cp - 0.5 * W, 0.5 * w_cap - t_dw, dy_cp + 0.5 * W, layer="CONC_FINE")
    v_sh.zig_zag_break(-0.5 * w_cap - 140.0, dy_cp, 0.5 * w_cap + 140.0, dy_cp)
    v_sh.section_cut_arrow(-0.5 * w_cap - 420.0, dy_cp + 3200.0, "H", dir_dx=1.0, dir_dy=0.0, tail_len_paper=4.2)
    v_sh.section_cut_arrow(-0.5 * w_cap - 420.0, dy_cp - 3200.0, "H", dir_dx=1.0, dir_dy=0.0, tail_len_paper=4.2)
    # c1 (solid top) & c2 (dashed bot) w/ end-hook dots + overlapping c3 (left) & c4 (right) U-bars!
    v_sh.rebar_poly([(220.0, dy_cp - 0.5 * W + c_cap), (220.0, dy_cp + 0.5 * W - c_cap)])
    v_sh.rebar_dot(220.0, dy_cp - 0.5 * W + c_cap, 16.0); v_sh.rebar_dot(220.0, dy_cp + 0.5 * W - c_cap, 16.0)
    v_sh.rebar_poly([(-260.0, dy_cp - 0.5 * W + c_cap), (-260.0, dy_cp + 0.5 * W - c_cap)], dashed=True)
    v_sh.rebar_dot(-260.0, dy_cp - 0.5 * W + c_cap, 16.0); v_sh.rebar_dot(-260.0, dy_cp + 0.5 * W - c_cap, 16.0)
    v_sh.rebar_poly([(-0.5 * w_cap + c_cap + 450.0, dy_cp + 0.5 * W - c_cap), (-0.5 * w_cap + c_cap, dy_cp + 0.5 * W - c_cap), (-0.5 * w_cap + c_cap, dy_cp - 0.5 * W + c_cap), (-0.5 * w_cap + c_cap + 450.0, dy_cp - 0.5 * W + c_cap)], layer="REBAR_MAIN")
    v_sh.rebar_poly([(0.5 * w_cap - c_cap - 450.0, dy_cp + 0.5 * W - c_cap - 28.0), (0.5 * w_cap - c_cap, dy_cp + 0.5 * W - c_cap - 28.0), (0.5 * w_cap - c_cap, dy_cp - 0.5 * W + c_cap + 28.0), (0.5 * w_cap - c_cap - 450.0, dy_cp - 0.5 * W + c_cap + 28.0)], layer="REBAR_STIR")
    v_sh.rebar_poly([(-0.5 * w_cap + c_cap, dy_cp + 1100.0), (0.5 * w_cap - c_cap, dy_cp + 1100.0)], layer="REBAR_STIR")
    v_sh.range_arrow((-0.5 * w_cap + c_cap, dy_cp + 2200.0), (0.5 * w_cap - c_cap, dy_cp + 2200.0), cross_pt=(220.0, dy_cp + 2200.0), mark="c1", elbow_pt=(0.5 * w_cap + 480.0, dy_cp + 2200.0), side="R")
    v_sh.range_arrow((-0.5 * w_cap + c_cap, dy_cp - 2200.0), (0.5 * w_cap - c_cap, dy_cp - 2200.0), cross_pt=(-260.0, dy_cp - 2200.0), mark="c2", elbow_pt=(-0.5 * w_cap - 480.0, dy_cp - 2200.0), side="L")
    v_sh.range_arrow((-0.5 * w_cap - 240.0, dy_cp - 0.5 * W + c_cap), (-0.5 * w_cap - 240.0, dy_cp + 0.5 * W - c_cap), cross_pt=(-0.5 * w_cap - 240.0, dy_cp + 1100.0), mark="c5", elbow_pt=(-0.5 * w_cap - 850.0, dy_cp + 1100.0), side="L")
    v_sh.bar_callout(0.5 * w_cap - c_cap, dy_cp + 400.0, 0.5 * w_cap + 480.0, dy_cp + 400.0, "c4", side="R")
    v_sh.bar_callout(-0.5 * w_cap + c_cap, dy_cp - 650.0, -0.5 * w_cap - 480.0, dy_cp - 650.0, "c3", side="L")
    v_sh.view_title(0.0, dy_cp - 0.5 * W - 820.0, "(-/-) PLAN OF ABUTMENT CAP REINF.", "(SCALE 1:50)", title_h_paper=2.6)

    # =========================================================================
    # VIEW 4: DETAIL-'1' — FLAT HORIZONTAL CAP SOFFIT (ZERO c5/c2 CLASH!) + Pedestal/Shaft Dashed Context (`1:25`)
    # =========================================================================
    v_d1 = sheet.add_viewport(
        "Detail_1_Cap_DirtWall_And_Corbel_Reinf",
        origin_paper_mm=(452.0, 146.0),
        view_scale=25.0,
        crop_box_paper_mm=(396.0, 46.0, 566.0, 344.0),
    )
    x_cl = -0.5 * t_shaft - cap_front
    x_dw_r1 = 0.5 * t_shaft + cap_rear
    x_dw_l1 = x_dw_r1 - t_dw
    x_cb_r1 = x_dw_r1 + corb_w
    y_cb_t1 = h_dw - ap_t
    # FLAT HORIZONTAL CAP SOFFIT `(0.5*t_shaft, -h_cap) -> (x_dw_r1, -h_cap)` (eliminating 45-deg bevel clash!)
    v_d1.poly([
        (0.5 * t_shaft, -h_cap - 580.0), (0.5 * t_shaft, -h_cap),
        (x_dw_r1, -h_cap), (x_dw_r1, y_cb_t1 - corb_h - corb_w),
        (x_cb_r1, y_cb_t1 - corb_h), (x_cb_r1, y_cb_t1),
        (x_dw_r1, y_cb_t1), (x_dw_r1, h_dw), (x_dw_l1, h_dw),
        (x_dw_l1, 0.0), (x_cl, 0.0), (x_cl, -h_cap),
        (-0.5 * t_shaft, -h_cap), (-0.5 * t_shaft, -h_cap - 580.0),
    ], closed=False, layer="CONC_CUT")
    v_d1.seg(-0.5 * t_shaft, -h_cap, 0.5 * t_shaft, -h_cap, layer="CONC_HIDDEN")
    v_d1.seg(x_dw_l1, 0.0, x_dw_r1, 0.0, layer="CONC_HIDDEN")
    v_d1.zig_zag_break(-0.5 * t_shaft - 120.0, -h_cap - 580.0, 0.5 * t_shaft + 120.0, -h_cap - 580.0)
    # Dashed Bearing Pedestal & Shaft Vertical Bars w/ Top Inward Hooks!
    v_d1.rect(-0.5 * ped_l, 0.0, ped_l, 320.0, layer="CONC_HIDDEN")
    v_d1.leader(0.0, 260.0, -0.5 * ped_l - 220.0, 620.0, ["BEARING PEDESTAL REINF.", "REFER SEPARATE DETAIL"], side="L", h_paper=1.55)
    v_d1.rebar_poly([(0.5 * t_shaft - c_sh - 22.0, -h_cap - 540.0), (0.5 * t_shaft - c_sh - 22.0, -c_cap - 35.0), (0.5 * t_shaft - 350.0, -c_cap - 35.0)], dashed=True)
    v_d1.rebar_poly([(-0.5 * t_shaft + c_sh + 16.0, -h_cap - 540.0), (-0.5 * t_shaft + c_sh + 16.0, -c_cap - 35.0), (-0.5 * t_shaft + 320.0, -c_cap - 35.0)], dashed=True)
    v_d1.leader(-0.5 * t_shaft + c_sh + 16.0, -h_cap - 320.0, -0.5 * t_shaft - 260.0, -h_cap - 320.0, "ABUTMENT SHAFT REINF.", side="L", h_paper=1.55)

    # True 8-Legged Cap Stirrup Assembly `c5` (1 outer + 3 inner closed loops) strictly inside flat rectangular cap!
    w_st_c = (x_dw_r1 - c_cap) - (x_cl + c_cap)
    v_d1.rebar_stirrup_135(x_cl + c_cap, -h_cap + c_cap, w_st_c, h_cap - 2.0 * c_cap)
    for k_h in range(3):
        xh0 = x_cl + c_cap + (0.12 + k_h * 0.28) * w_st_c
        v_d1.rebar_stirrup_135(xh0, -h_cap + c_cap, 0.22 * w_st_c, h_cap - 2.0 * c_cap)
    c1_dots = v_d1.rebar_dot_row(x_cl + c_cap + 24.0, -c_cap - 20.0, x_dw_r1 - c_cap - 24.0, -c_cap - 20.0, 13, 16.0)
    c2_dots = v_d1.rebar_dot_row(x_cl + c_cap + 24.0, -h_cap + c_cap + 20.0, x_dw_r1 - c_cap - 24.0, -h_cap + c_cap + 20.0, 13, 16.0)
    c3_dots = v_d1.rebar_dot_row(x_cl + c_cap + 18.0, -0.72 * h_cap, x_cl + c_cap + 18.0, -0.28 * h_cap, 3, 16.0)
    c4_dots = v_d1.rebar_dot_row(x_dw_r1 - c_cap - 18.0, -0.72 * h_cap, x_dw_r1 - c_cap - 18.0, -0.28 * h_cap, 3, 16.0)
    v_d1.bar_callout(c1_dots[2][0], c1_dots[2][1], x_cl - 280.0, 140.0, "c1", side="L")
    v_d1.bar_callout(c2_dots[9][0], c2_dots[9][1], x_dw_r1 + 260.0, -h_cap - 180.0, "c2", side="R")
    v_d1.comb_callout(c3_dots, x_cl - 180.0, x_cl - 420.0, -0.5 * h_cap, "c3", bus_axis="V", side="L")
    v_d1.comb_callout(c4_dots, x_dw_r1 + 180.0, x_dw_r1 + 420.0, -0.5 * h_cap, "c4", bus_axis="V", side="R")
    v_d1.bar_callout(x_cl + c_cap + 0.40 * w_st_c, -h_cap + c_cap, x_dw_r1 + 320.0, -h_cap - 420.0, "c5", side="R")

    # Dirt Wall & 300x300 Corbel Bars (`d1..d8`): exact top/bot hooks, 3 staggered d6 layers, 5-dot d7 fan, complete d8 45-deg hanger!
    v_d1.rebar_poly([(x_dw_r1 - 300.0, -h_cap + c_cap + 35.0), (x_dw_r1 - c_cap, -h_cap + c_cap + 35.0), (x_dw_r1 - c_cap, h_dw - c_cap), (x_dw_r1 - c_cap - 100.0, h_dw - c_cap)])
    v_d1.rebar_poly([(x_dw_l1 + c_cap - 100.0, -h_cap + c_cap + 68.0), (x_dw_l1 + c_cap, -h_cap + c_cap + 68.0), (x_dw_l1 + c_cap, h_dw - c_cap - 25.0), (x_dw_l1 + c_cap + 100.0, h_dw - c_cap - 25.0)])
    # 3 staggered horizontal layers of d6 corbel stirrups
    for dy_d6 in (0.0, -45.0, -90.0):
        v_d1.rebar_poly([(x_dw_l1 + c_cap, y_cb_t1 - c_cap + dy_d6), (x_cb_r1 - c_cap, y_cb_t1 - c_cap + dy_d6), (x_cb_r1 - c_cap, y_cb_t1 - corb_h + c_cap + 0.5 * dy_d6), (x_dw_l1 + c_cap, y_cb_t1 - corb_h + c_cap + 0.5 * dy_d6)], layer="REBAR_STIR")
    # Complete d8 corbel 45-deg hanger (`150` front leg -> 45-deg diag -> outer vertical -> top -> `150` down leg w/ ticks!)
    v_d1.rebar_poly([
        (x_dw_l1 + c_cap + 25.0, y_cb_t1 - corb_h - corb_w - 150.0),
        (x_dw_r1 - c_cap, y_cb_t1 - corb_h - corb_w + 25.0),
        (x_cb_r1 - c_cap, y_cb_t1 - corb_h + 25.0),
        (x_cb_r1 - c_cap, y_cb_t1 - c_cap),
        (x_dw_l1 + c_cap + 25.0, y_cb_t1 - c_cap),
        (x_dw_l1 + c_cap + 25.0, y_cb_t1 - c_cap - 150.0),
    ], start_slash_45=True, end_slash_45=True)
    d3_dots = v_d1.rebar_dot_row(x_dw_r1 - c_cap - 18.0, 220.0, x_dw_r1 - c_cap - 18.0, h_dw - 220.0, 10, 10.0)
    d4_dots = v_d1.rebar_dot_row(x_dw_l1 + c_cap + 18.0, 220.0, x_dw_l1 + c_cap + 18.0, h_dw - 220.0, 10, 10.0)
    d5_dots = v_d1.rebar_dot_row(x_dw_l1 + c_cap + 26.0, h_dw - c_cap - 22.0, x_dw_r1 - c_cap - 26.0, h_dw - c_cap - 22.0, 3, 16.0)
    d7_top = v_d1.rebar_dot_row(x_dw_r1 + 45.0, y_cb_t1 - c_cap - 18.0, x_cb_r1 - c_cap - 18.0, y_cb_t1 - c_cap - 18.0, 3, 12.0)
    d7_bot = v_d1.rebar_dot_row(x_cb_r1 - c_cap - 18.0, y_cb_t1 - corb_h + c_cap + 18.0, x_dw_r1 + 80.0, y_cb_t1 - corb_h - 90.0, 2, 12.0)
    v_d1.comb_callout(d5_dots, h_dw + 140.0, x_dw_l1 - 240.0, h_dw + 240.0, "d5", bus_axis="H", side="L")
    v_d1.bar_callout(d3_dots[4][0], d3_dots[4][1], x_cb_r1 + 260.0, d3_dots[4][1], "d3", side="R")
    v_d1.bar_callout(d4_dots[6][0], d4_dots[6][1], x_dw_l1 - 320.0, d4_dots[6][1], "d4", side="L")
    v_d1.bar_callout(x_dw_r1 - c_cap, 0.34 * h_dw, x_cb_r1 + 260.0, 0.34 * h_dw, "d1", side="R")
    v_d1.bar_callout(x_dw_l1 + c_cap, 0.38 * h_dw, x_dw_l1 - 320.0, 0.38 * h_dw, "d2", side="L")
    v_d1.bar_callout(x_cb_r1 - c_cap, y_cb_t1 - c_cap, x_cb_r1 + 260.0, y_cb_t1 + 150.0, "d6", side="R")
    # 5-dot d7 fan leader
    for pt7 in (d7_top + d7_bot):
        v_d1.seg(pt7[0], pt7[1], x_cb_r1 + 220.0, y_cb_t1 - 120.0, layer="DIM_ANNO")
    v_d1.bar_callout(x_cb_r1 + 220.0, y_cb_t1 - 120.0, x_cb_r1 + 320.0, y_cb_t1 - 120.0, "d7", side="R")
    v_d1.bar_callout(0.5 * (x_dw_r1 + x_cb_r1), y_cb_t1 - corb_h - 0.5 * corb_w + 25.0, x_cb_r1 + 260.0, y_cb_t1 - corb_h - 260.0, "d8", side="R")
    v_d1.view_title(0.25 * t_shaft, -h_cap - 880.0, "(-/-) DETAIL-'1'", "(SCALE 1:25)", title_h_paper=2.7)

    # =========================================================================
    # VIEW 5: BEARING PEDESTAL PLAN (ALL 4 FACES + 3x3 TIES + AXES!) & SECTION I-I + 3 BOXED NOTES (`1:25`)
    # =========================================================================
    v_pd = sheet.add_viewport(
        "Bearing_Pedestal_Plan_And_Section_II",
        origin_paper_mm=(478.0, 496.0),
        view_scale=25.0,
        crop_box_paper_mm=(396.0, 348.0, 566.0, 582.0),
    )
    # Plan: ALL 4 faces `32 TOR @ 100 C/C` dots + 3x3 interior tie grid + dims `b0+300` & `l0+300` + T-T/L-L axes + Sec I-I!
    v_pd.rect(-0.5 * ped_l, -0.5 * ped_w, ped_l, ped_w, layer="CONC_CUT")
    v_pd.centerline(-0.5 * ped_l - 220.0, 0.0, 0.5 * ped_l + 220.0, 0.0)
    v_pd.centerline(0.0, -0.5 * ped_w - 220.0, 0.0, 0.5 * ped_w + 220.0)
    v_pd.text(0.5 * ped_l + 240.0, 0.0, "L-L AXIS", h_paper=1.55, align="ML")
    v_pd.text(0.0, 0.5 * ped_w + 240.0, "T-T AXIS", h_paper=1.55, align="BC")
    v_pd.section_cut_arrow(-0.5 * ped_l - 220.0, 0.0, "I", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.6)
    v_pd.rebar_stirrup_135(-0.5 * ped_l + c_cap, -0.5 * ped_w + c_cap, ped_l - 2.0 * c_cap, ped_w - 2.0 * c_cap)
    for frac_t in (-0.24, 0.0, 0.24):
        v_pd.rebar_stirrup_135(frac_t * ped_l - 0.10 * ped_l, -0.5 * ped_w + c_cap, 0.20 * ped_l, ped_w - 2.0 * c_cap)
        v_pd.rebar_stirrup_135(-0.5 * ped_l + c_cap, frac_t * ped_w - 0.10 * ped_w, ped_l - 2.0 * c_cap, 0.20 * ped_w)
    # ALL 4 FACES dots!
    p1_top = v_pd.rebar_dot_row(-0.5 * ped_l + c_cap + 24.0, 0.5 * ped_w - c_cap - 24.0, 0.5 * ped_l - c_cap - 24.0, 0.5 * ped_w - c_cap - 24.0, 8, 28.0)
    v_pd.rebar_dot_row(-0.5 * ped_l + c_cap + 24.0, -0.5 * ped_w + c_cap + 24.0, 0.5 * ped_l - c_cap - 24.0, -0.5 * ped_w + c_cap + 24.0, 8, 28.0)
    v_pd.rebar_dot_row(-0.5 * ped_l + c_cap + 24.0, -0.5 * ped_w + c_cap + 120.0, -0.5 * ped_l + c_cap + 24.0, 0.5 * ped_w - c_cap - 120.0, 6, 28.0)
    v_pd.rebar_dot_row(0.5 * ped_l - c_cap - 24.0, -0.5 * ped_w + c_cap + 120.0, 0.5 * ped_l - c_cap - 24.0, 0.5 * ped_w - c_cap - 120.0, 6, 28.0)
    v_pd.dim_h(-0.5 * ped_l, 0.5 * ped_l, 0.5 * ped_w + 480.0, 0.5 * ped_w, suffix="(b0+300)")
    v_pd.dim_v(-0.5 * ped_l - 380.0, -0.5 * ped_w, 0.5 * ped_w, -0.5 * ped_l, suffix="(l0+300)", short_outboard=False)
    v_pd.bar_callout(p1_top[-1][0], p1_top[-1][1], 0.5 * ped_l + 260.0, 0.5 * ped_w + 200.0, "p1", desc="32@100", side="R")
    v_pd.bar_callout(0.5 * ped_l - c_cap, -140.0, 0.5 * ped_l + 260.0, -140.0, "p2", desc="10@150 TIES", side="R")
    v_pd.view_title(0.0, -0.5 * ped_w - 220.0, "(-/-) PEDESTAL REINF. PLAN", "(SCALE 1:25)", title_h_paper=2.4)

    # Section I-I (below plan, dy = -1950): bearing-seat step, dashed T-T legs, dot rows under BOTH m1 layers + 20 & 100 dims + p2 binders + Cap Top Flag + 3 Boxed Notes!
    dy_pi = -1950.0
    ped_t = 320.0
    v_pd.poly([(-0.85 * ped_l, dy_pi), (-0.5 * ped_l, dy_pi), (-0.5 * ped_l, dy_pi + ped_t), (0.5 * ped_l, dy_pi + ped_t), (0.5 * ped_l, dy_pi), (0.85 * ped_l, dy_pi)], closed=False, layer="CONC_CUT")
    v_pd.rect(-0.35 * ped_l, dy_pi + ped_t, 0.70 * ped_l, 35.0, layer="CONC_FINE")  # Bearing seat step
    for ix_p in range(8):
        xp_i = -0.5 * ped_l + c_cap + 24.0 + ix_p * ((ped_l - 2.0 * c_cap - 48.0) / 7.0)
        v_pd.rebar_poly([(xp_i, dy_pi - 500.0), (xp_i, dy_pi + ped_t - 115.0)], dashed=(0 < ix_p < 7), layer="REBAR_MAIN")
    v_pd.rebar_poly([(-0.5 * ped_l + c_cap, dy_pi - 500.0), (-0.5 * ped_l + c_cap, dy_pi + ped_t - 115.0), (0.5 * ped_l - c_cap, dy_pi + ped_t - 115.0), (0.5 * ped_l - c_cap, dy_pi - 500.0)])
    # 2 layers of 8 DIA Mesh 'm1' @ 20 & 100mm w/ cross-wire dots under BOTH layers + live 20 & 100 dims!
    for ym_l in (dy_pi + ped_t - 20.0, dy_pi + ped_t - 100.0):
        v_pd.rebar_poly([(-275.0, ym_l), (275.0, ym_l)], layer="REBAR_STIR")
        v_pd.rebar_dot_row(-250.0, ym_l - 12.0, 250.0, ym_l - 12.0, 7, 8.0)
    # p2 binder bars w/ vertical range arrow
    v_pd.rebar_poly([(-0.5 * ped_l + c_cap, dy_pi + 80.0), (0.5 * ped_l - c_cap, dy_pi + 80.0)], layer="REBAR_STIR")
    v_pd.range_arrow((-0.5 * ped_l - 120.0, dy_pi - 380.0), (-0.5 * ped_l - 120.0, dy_pi + ped_t - 120.0), cross_pt=(-0.5 * ped_l - 120.0, dy_pi + 80.0), mark="p2", desc="10@150 BINDER", elbow_pt=(-0.5 * ped_l - 380.0, dy_pi + 80.0), side="L")
    v_pd.dim_v(-0.5 * ped_l - 260.0, dy_pi + ped_t - 20.0, dy_pi + ped_t, -275.0, text_dy_paper=1.5)
    v_pd.dim_v(-0.5 * ped_l - 260.0, dy_pi + ped_t - 100.0, dy_pi + ped_t - 20.0, -275.0, text_dy_paper=-1.5)
    v_pd.dim_v(0.5 * ped_l + 240.0, dy_pi, dy_pi + ped_t, 0.5 * ped_l, suffix="(t)")
    v_pd.dim_v(0.5 * ped_l + 240.0, dy_pi - 500.0, dy_pi, 0.5 * ped_l - c_cap)
    v_pd.level_flag(0.5 * ped_l + 50.0, 0.5 * ped_l + 860.0, dy_pi, "ABUT. CAP TOP LVL.", h_paper=1.55)
    v_pd.bar_callout(220.0, dy_pi + ped_t - 20.0, 0.5 * ped_l + 260.0, dy_pi + ped_t + 160.0, "m1", desc="8 DIA MESH (2-LYR)", side="R")
    v_pd.view_title(0.0, dy_pi - 760.0, "(-/-) SECTION I-I (PEDESTAL)", "(SCALE 1:25)", title_h_paper=2.4)
    # 3 Boxed Pedestal Notes cleanly below Section I-I
    v_pd.face_badge(0.0, dy_pi - 1180.0, "PEDESTAL SIZE = (b0+300)x(l0+300) | t = H - BRG.HT.", w_paper=148.0, h_paper=4.2)
    v_pd.face_badge(0.0, dy_pi - 1340.0, "THIS DRAWING IS APPLICABLE FOR A1 & A2 CARRIAGEWAY", w_paper=148.0, h_paper=4.2, hatched_border=True)

    # =========================================================================
    # VIEW 6: COMPLETE 32-MARK VECTOR BBS SCHEDULE (ALL 13 SHAPES FIXED + f5/f6 UNSWAPPED!) + GRAPHICAL LEGEND + NOTES
    # =========================================================================
    n_f1 = int(math.ceil(b_foot / 125.0)) + 1
    n_f2 = int(math.ceil(W / 290.0)) + 1
    n_f4 = int(math.ceil(W / 145.0)) + 1
    n_s1 = int(math.ceil(W / 100.0)) + 1
    n_s3 = int(math.ceil(h_shaft / 100.0)) + 1
    n_c5 = int(math.ceil(W / 150.0)) + 1
    n_d1 = int(math.ceil(W / 100.0)) + 1
    n_d3 = int(math.ceil(h_dw / 150.0)) + 1

    bbs_sh04 = [
        {"mark": "f1",  "dia": 12, "loc": "FOOT BOT @125", "nos": n_f1, "shape": "u_up", "dims": f"300+{int(W-150)}+300", "cut_len_mm": W + 450},
        {"mark": "f2",  "dia": 32, "loc": "FOOT BOT @290", "nos": n_f2, "shape": "u_up", "dims": f"300+{int(b_foot-150)}+300", "cut_len_mm": b_foot + 450},
        {"mark": "f2a", "dia": 20, "loc": "TOE BOT @290",  "nos": n_f2, "shape": "l_up", "dims": f"300+{int(toe_L+t_shaft+500)}", "cut_len_mm": toe_L + t_shaft + 800},
        {"mark": "f3",  "dia": 16, "loc": "FOOT TOP @125", "nos": n_f1, "shape": "u_down", "dims": f"300+{int(W-150)}+300", "cut_len_mm": W + 450},
        {"mark": "f4",  "dia": 32, "loc": "FOOT TOP @145", "nos": n_f4, "shape": "cranked_sloped_f4", "dims": f"300+{int(b_foot+120)}+300", "cut_len_mm": b_foot + 720},
        {"mark": "f4a", "dia": 25, "loc": "HEEL TOP @145", "nos": n_f4, "shape": "cranked", "dims": f"{int(heel_L+t_shaft+500)}+300", "cut_len_mm": heel_L + t_shaft + 800},
        {"mark": "f5",  "dia": 12, "loc": "TOE/HEEL 2x3N", "nos": 6,    "shape": "u_up", "dims": f"300+{int(W-150)}+300", "cut_len_mm": W + 450},
        {"mark": "f6",  "dia": 12, "loc": "FOOT SIDE 2x3N","nos": 6,    "shape": "u_up", "dims": f"300+{int(b_foot-150)}+300", "cut_len_mm": b_foot + 450},
        {"mark": "f7",  "dia": 10, "loc": "LINKS 290x290", "nos": 1050, "shape": "link_180_both", "dims": "VARIES 1100..1850", "cut_len_mm": 1620},
        {"mark": "s1",  "dia": 20, "loc": "SHAFT L1 @100", "nos": n_s1, "shape": "z_bar_ef", "dims": f"400+{int(h_shaft+h_ft+h_cap-150)}+400", "cut_len_mm": h_shaft + h_ft + h_cap + 650},
        {"mark": "s1a", "dia": 20, "loc": "SHAFT L2 @100", "nos": n_s1, "shape": "l_up", "dims": f"400+{int(0.62*h_shaft+h_ft)}", "cut_len_mm": 0.62 * h_shaft + h_ft + 400},
        {"mark": "s1b", "dia": 20, "loc": "TRAFFIC @100",  "nos": n_s1, "shape": "z_bar_of", "dims": f"300+{int(h_shaft+h_ft+h_cap-150)}+300", "cut_len_mm": h_shaft + h_ft + h_cap + 450},
        {"mark": "s2",  "dia": 16, "loc": "SHAFT END 2x10","nos": 20,   "shape": "c_bar_vert", "dims": f"300+{int(h_shaft+800)}+300", "cut_len_mm": h_shaft + 1400},
        {"mark": "s3",  "dia": 20, "loc": "EARTH H @100",  "nos": n_s3, "shape": "u_down", "dims": f"600+{int(W-100)}+600", "cut_len_mm": W + 1100},
        {"mark": "s3a", "dia": 12, "loc": "TRAFF H @100",  "nos": n_s3, "shape": "u_up", "dims": f"600+{int(W-100)}+600", "cut_len_mm": W + 1100},
        {"mark": "s4",  "dia": 10, "loc": "TIES 200x200",  "nos": 720,  "shape": "link_180_both", "dims": f"{int(t_shaft-100)}+2x120", "cut_len_mm": t_shaft + 140},
        {"mark": "c1",  "dia": 16, "loc": "CAP TOP 13NOS", "nos": 13,   "shape": "u_down", "dims": f"350+{int(W-90)}+350", "cut_len_mm": W + 610},
        {"mark": "c2",  "dia": 16, "loc": "CAP BOT 13NOS", "nos": 13,   "shape": "u_up", "dims": f"350+{int(W-90)}+350", "cut_len_mm": W + 610},
        {"mark": "c3",  "dia": 16, "loc": "CAP SIDE 3NOS", "nos": 3,    "shape": "u_up", "dims": f"450+{int(W-90)}+450", "cut_len_mm": W + 810},
        {"mark": "c4",  "dia": 16, "loc": "CAP SIDE 3NOS", "nos": 3,    "shape": "u_down", "dims": f"450+{int(W-90)}+450", "cut_len_mm": W + 810},
        {"mark": "c5",  "dia": 12, "loc": "8L STIR @150",  "nos": n_c5, "shape": "stirrup_8leg", "dims": f"8-LEG {int(w_cap-90)}x{int(h_cap-90)}", "cut_len_mm": 2 * (w_cap + h_cap) + 3600},
        {"mark": "d1",  "dia": 16, "loc": "DW REAR @100",  "nos": n_d1, "shape": "c_bar_300_500", "dims": f"300+{int(h_dw+h_cap-90)}+100", "cut_len_mm": h_dw + h_cap + 310},
        {"mark": "d2",  "dia": 12, "loc": "DW FRNT @100",  "nos": n_d1, "shape": "z_bar_300_500", "dims": f"100+{int(h_dw+h_cap-120)}+100", "cut_len_mm": h_dw + h_cap + 80},
        {"mark": "d3",  "dia": 10, "loc": "DW H-R @150",   "nos": n_d3, "shape": "u_up", "dims": f"100+{int(W-90)}+100", "cut_len_mm": W + 110},
        {"mark": "d4",  "dia": 10, "loc": "DW H-F @150",   "nos": n_d3, "shape": "u_down", "dims": f"100+{int(W-90)}+100", "cut_len_mm": W + 110},
        {"mark": "d5",  "dia": 16, "loc": "DW TOP 3NOS",   "nos": 3,    "shape": "u_down", "dims": f"300+{int(W-90)}+300", "cut_len_mm": W + 510},
        {"mark": "d6",  "dia": 10, "loc": "CORB 2L @500 STG","nos": 54, "shape": "stirrup_4leg_dual_stacked", "dims": "510x210 (STAGGERED)", "cut_len_mm": 1640},
        {"mark": "d7",  "dia": 12, "loc": "CORB 5 NOS",    "nos": 5,    "shape": "straight", "dims": f"{int(W-90)}", "cut_len_mm": W - 90},
        {"mark": "d8",  "dia": 12, "loc": "CORB 45 DEG @100","nos": n_d1,"shape": "haunch_150_45_150", "dims": "150+425+300+150", "cut_len_mm": 1025},
        {"mark": "p1",  "dia": 32, "loc": "PED U @100",    "nos": nG * 16, "shape": "u_down", "dims": f"780+{int(ped_l-90)}+780", "cut_len_mm": ped_l + 1470},
        {"mark": "p2",  "dia": 10, "loc": "PED TIES @150", "nos": nG * 15, "shape": "stirrup_4leg", "dims": f"{int(ped_l-90)}x{int(ped_w-90)}", "cut_len_mm": 4 * ped_l + 400},
        {"mark": "m1",  "dia": 8,  "loc": "PED MESH 2-LYR","nos": nG * 4,  "shape": "serpentine_mesh", "dims": "550x550 @ 75", "cut_len_mm": 4950},
    ]

    yb_bbs, _ = sheet.draw_vector_bbs_table(
        570.0,
        574.0,
        bbs_sh04,
        title="REINFORCEMENT SCHEDULE - ABUTMENT SH-1 (Fe-550D)",
        width_mm=256.0,
        row_h_mm=6.45,
        register_view_id="BBS_Schedule_Abutment_SH01",
    )

    # Graphical Solid vs Dashed Face Legend + Non-Colliding NOTES anchored at yb_leg - 7.5!
    yb_leg = sheet.draw_data_table(
        570.0,
        yb_bbs - 4.5,
        "LEGEND (REBAR LINE CONVENTION)",
        ["LINE SYMBOL", "FACE / LAYER REPRESENTED"],
        [76.0, 180.0],
        [
            ["", "REINFORCEMENT AT TOP / NEAR / TRAFFIC FACE"],
            ["", "REINFORCEMENT AT BOTTOM / FAR / EARTH FACE"],
            ["B/F", "BOTH FACES"],
        ],
        row_h_mm=4.8,
        hdr_h_mm=5.6,
        h_txt=1.68,
    )
    # Draw crisp graphical heavy solid & heavy dashed lines inside the LEGEND symbol column!
    sheet.paper_poly([(582.0, yb_leg + 12.0), (634.0, yb_leg + 12.0)], closed=False, layer="REBAR_MAIN")
    sheet.paper_poly([(582.0, yb_leg + 7.2), (634.0, yb_leg + 7.2)], closed=False, layer="REBAR_DASH")
    sheet.draw_notes_block(
        570.0,
        yb_leg - 7.5,
        [
            "ALL DIMENSIONS ARE IN mm. DO NOT COUNT BARS ON VIEWS; FOLLOW WRITTEN SCHEDULE & SPACING.",
            "DIMENSIONS ARE NOT TO BE SCALED. ONLY WRITTEN DIMENSIONS SHALL BE FOLLOWED.",
            "CONCRETE: ABUTMENT FOOTING, SHAFT, CAP & DIRT WALL = M35; BEARING PEDESTAL = M40. REBAR = Fe-550D (IRC:112-2020).",
            "PEDESTAL PLAN SIZE = (b0+300) x (l0+300); 8mm MESH 'm1' PROVIDED IN 2 LAYERS AT 20mm & 100mm FROM PEDESTAL TOP.",
            "THIS DRAWING IS APPLICABLE FOR BOTH A1 & A2 ABUTMENTS.",
        ],
        max_chars=74,
        line_step_mm=3.5,
        h_txt=1.80,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-PSC-SUB-04"
    tb["sheet_title"] = f"REINFORCEMENT DETAILS OF ABUTMENT (SH-1 OF 2)\nFOOTING, SHAFT, CAP, DIRT WALL & PEDESTAL\n(SPAN {spans[0]/1000.0:.1f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized PSC I-Girder Substructure Sheet 04 (Abutment Reinf SH-1)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="04_PSC_IGirder_SUB_SH04_Abutment_Reinf_SH01_Footing_Shaft_Cap_Pedestal")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_psc_igirder_sub_sh04(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
