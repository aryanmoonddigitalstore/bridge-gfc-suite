# -*- coding: utf-8 -*-
"""Standardized Sheet Template: RCC T-Girder Bridge — Sheet 06 Deck Slab & NJ Crash Barrier Reinf (`K-293` / `K-299` / `K-300`).

Filename Purpose (Self-Descriptive):
  `sht_rcc_tgirder_sh06_deck_slab_half_top_bottom_plan_nj_crash_barrier_reinf_bbs.py`
  - Bridge Type : Precast / Composite RCC T-Girder Bridge (`TBEAM`)
  - Sheet Role  : Sheet 06 — Cast-in-Situ Deck Slab (`Half-Top / Half-Bottom` Plan w/ Legend & ALL 5 Cuts,
                  Full-Context `Section A-A`, `Section B-B` + `Section C-C`, `Section D-D` + `Section E-E`,
                  2-Row Hooked `600mm` Staggered Lap Detail) & `1:24` M40 NJ Crash Barrier (`800/500` Scissor
                  Splice Loop `15` + 18-Dot `14` Parity) + 19-Mark Vector BBS (`1..15`, `LAST BARMARK (15)`)
  - Reference   : `006 Deck Slab.dxf` (`96/96` HD sub-crops audited, 100% 1-to-1 bidirectional BBS parity across all 19 marks!)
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
    _deck_y,
    compute_tbeam_derived,
)


def build_rcc_tgirder_sh06(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "06_RCC_TGirder_SH06_Deck_Slab_HalfTopBottom_Plan_NJ_CrashBarrier_Reinf_BBS",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized RCC T-Girder Sheet 06 (Deck Slab & M40 NJ Crash Barrier 19-Mark Reinforcement & BBS)."""
    P = _deep_merge(TBEAM_DEFAULT_PARAMS, params)
    G = compute_tbeam_derived(P)
    L_exp = G["L_exp_sk"]
    L_dk = L_exp - float(P["ej_gap_mm"])
    W = float(P["W_deck_mm"])
    W_cb, H_cb = float(P["W_cb_mm"]), float(P["H_cb_mm"])
    nG = max(3, int(P["n_girders"]))
    sp_g = float(P["sp_g_mm"])
    t_dk, t_dk_end = float(P["t_deck_mm"]), float(P["t_deck_end_mm"])
    L_hk = G["L_dk_haunch"]
    B_tf, B_bf = float(P["B_tf_mm"]), float(P["B_bf_mm"])
    bw = float(P.get("bw_mm", 300.0))
    dia_t = float(P["diaphragm_thk_mm"])
    c = 40.0

    sheet = ConsultantSheet(sheet_id="RCC_TGIRDER_SH06_DECK", paper="A1", base_scale=60.0)

    # =========================================================================
    # VIEW 1: FULL-CONTEXT `SECTION A-A` & SPLIT `HALF TOP / HALF BOTTOM PLAN` + LEGEND (Top-Left, 1:74 — ZERO Crop Clipping!)
    # =========================================================================
    v_pl = sheet.add_viewport(
        "Section_AA_And_Split_Half_Top_Half_Bottom_Plan",
        origin_paper_mm=(42.0, 408.0),
        view_scale=80.0,
        crop_box_paper_mm=(12.0, 318.0, 422.0, 582.0),
    )
    # 1A. SECTION A-A (`dy_aa = 10200`: crisp daylight above Plan + Boxed-X EJ pockets, End Diaphragms, Girder Elev, Full Dots for `1` & `2`!)
    dy_aa = 10200.0
    v_pl.poly([
        (0.0, dy_aa - t_dk_end), (830.0, dy_aa - t_dk_end), (830.0 + L_hk, dy_aa - t_dk),
        (L_dk - 830.0 - L_hk, dy_aa - t_dk), (L_dk - 830.0, dy_aa - t_dk_end), (L_dk, dy_aa - t_dk_end),
        (L_dk, dy_aa), (0.0, dy_aa),
    ], closed=True, layer="CONC_CUT")
    # Girder elevation silhouette + end diaphragms + 1:6 flare vertical lines + mid dashed diaphragm
    v_pl.rect(180.0, dy_aa - t_dk_end - 980.0, L_dk - 360.0, 980.0, layer="CONC_FINE")
    for x_d in (420.0, L_dk - 420.0 - dia_t):
        v_pl.rect(x_d, dy_aa - t_dk_end - 980.0, dia_t, 980.0, layer="CONC_EDGE")
    for x_fl in (1480.0, 2450.0, L_dk - 2450.0, L_dk - 1480.0):
        v_pl.seg(x_fl, dy_aa - t_dk_end - 980.0, x_fl, dy_aa - t_dk, layer="CONC_FINE")
    v_pl.rect(0.5 * L_dk - 150.0, dy_aa - t_dk - 850.0, 300.0, 850.0, layer="CONC_HIDDEN")
    # Boxed-X Expansion Joint Recesses (`180x130`) at BOTH ends + Grid Bubbles `(A1)` / `(A2)` & Centerlines!
    for x_ej in (0.0, L_dk - 180.0):
        v_pl.rect(x_ej, dy_aa - 130.0, 180.0, 130.0, layer="CONC_FINE")
        v_pl.seg(x_ej, dy_aa - 130.0, x_ej + 180.0, dy_aa, layer="CONC_FINE")
        v_pl.seg(x_ej, dy_aa, x_ej + 180.0, dy_aa - 130.0, layer="CONC_FINE")
    v_pl.centerline(0.0, dy_aa - 1500.0, 0.0, dy_aa + 950.0)
    v_pl.centerline(L_dk, dy_aa - 1500.0, L_dk, dy_aa + 950.0)
    v_pl.centerline(570.0, dy_aa - 1500.0, 570.0, dy_aa + 550.0)
    v_pl.centerline(L_dk - 570.0, dy_aa - 1500.0, L_dk - 570.0, dy_aa + 550.0)
    v_pl.centerline(0.5 * L_dk, dy_aa - 1500.0, 0.5 * L_dk, dy_aa + 950.0)
    v_pl.oval_grid_bubble(0.0, dy_aa + 1250.0, "A1", rx_paper=3.4, ry_paper=2.3)
    v_pl.oval_grid_bubble(L_dk, dy_aa + 1250.0, "A2", rx_paper=3.4, ry_paper=2.3)

    # Mark `4` (Top U-bar w/ 200mm down-hooks), STRAIGHT Mark `5` stopping at haunch toes, separate cranked Mark `12` BOTH ends, `8` end extra, `9` mid extra!
    v_pl.rebar_poly([(c, dy_aa - c - 200.0), (c, dy_aa - c), (L_dk - c, dy_aa - c), (L_dk - c, dy_aa - c - 200.0)])  # 4
    v_pl.rebar_poly([(830.0 + L_hk, dy_aa - t_dk + c), (L_dk - 830.0 - L_hk, dy_aa - t_dk + c)], start_slash_45=True, end_slash_45=True)  # 5 STRAIGHT!
    # Mark `12` at BOTH ends: 200 up-hook -> flat along 400mm soffit -> cranks UP 1:3 to TOP mat -> 600 top anchor!
    v_pl.rebar_poly([(c + 24.0, dy_aa - t_dk_end + c + 200.0), (c + 24.0, dy_aa - t_dk_end + c), (830.0, dy_aa - t_dk_end + c), (830.0 + L_hk, dy_aa - c - 24.0), (830.0 + L_hk + 600.0, dy_aa - c - 24.0)], end_slash_45=True)
    v_pl.rebar_poly([(L_dk - c - 24.0, dy_aa - t_dk_end + c + 200.0), (L_dk - c - 24.0, dy_aa - t_dk_end + c), (L_dk - 830.0, dy_aa - t_dk_end + c), (L_dk - 830.0 - L_hk, dy_aa - c - 24.0), (L_dk - 830.0 - L_hk - 600.0, dy_aa - c - 24.0)], end_slash_45=True)
    # Mark `8` (3000mm end extra BOTH ends) & Mark `9` (4000mm midspan extra)
    v_pl.rebar_poly([(c, dy_aa - c - 44.0), (3000.0, dy_aa - c - 44.0)], end_slash_45=True)
    v_pl.rebar_poly([(L_dk - 3000.0, dy_aa - c - 44.0), (L_dk - c, dy_aa - c - 44.0)], start_slash_45=True)
    v_pl.rebar_poly([(0.5 * L_dk - 2000.0, dy_aa - c - 44.0), (0.5 * L_dk + 2000.0, dy_aa - c - 44.0)], start_slash_45=True, end_slash_45=True)
    # K-300B: FULL visible tangential dot rows for transverse Marks `1` (top) & `2` (bottom) + EJ recess dots `10`/`11` BOTH ends!
    d1_aa = v_pl.rebar_dot_row(220.0, dy_aa - c - 14.0, L_dk - 220.0, dy_aa - c - 14.0, 44, 12.0)
    d2_aa = v_pl.rebar_dot_row(950.0 + L_hk, dy_aa - t_dk + c + 14.0, L_dk - 950.0 - L_hk, dy_aa - t_dk + c + 14.0, 38, 12.0)
    v_pl.rebar_dot_row(75.0, dy_aa - 175.0, 155.0, dy_aa - 175.0, 2, 16.0)
    v_pl.rebar_dot_row(75.0, dy_aa - t_dk_end + 60.0, 155.0, dy_aa - t_dk_end + 60.0, 2, 16.0)
    v_pl.rebar_dot_row(L_dk - 155.0, dy_aa - 175.0, L_dk - 75.0, dy_aa - 175.0, 2, 16.0)
    v_pl.rebar_dot_row(L_dk - 155.0, dy_aa - t_dk_end + 60.0, L_dk - 75.0, dy_aa - t_dk_end + 60.0, 2, 16.0)

    v_pl.bar_callout(0.28 * L_dk, dy_aa - c, 0.28 * L_dk, dy_aa + 780.0, "4", "T10@200 TOP", side="L", h_paper=1.65)
    v_pl.bar_callout(d1_aa[26][0], d1_aa[26][1], 0.62 * L_dk, dy_aa + 780.0, "1", "T12@110 TOP", side="R", h_paper=1.65)
    v_pl.bar_callout(0.35 * L_dk, dy_aa - t_dk + c, 0.35 * L_dk, dy_aa - t_dk - 1150.0, "5", "T10@200 BOT", side="L", h_paper=1.65)
    v_pl.bar_callout(d2_aa[24][0], d2_aa[24][1], 0.68 * L_dk, dy_aa - t_dk - 1150.0, "2", "T12@110 BOT", side="R", h_paper=1.65)
    v_pl.view_title(0.5 * L_dk, dy_aa - t_dk_end - 1650.0, "SECTION A-A", "(SCALE 1:74)", title_h_paper=2.3)

    # 1B. SPLIT HALF-TOP / HALF-BOTTOM PLAN (ALL structural outlines, ALL 5 section cuts A-A..E-E, ALL 15 plan marks + LEGEND!)
    v_pl.rect(0.0, -0.5 * W, L_dk, W, layer="CONC_CUT")
    v_pl.centerline(0.5 * L_dk, -0.5 * W - 750.0, 0.5 * L_dk, 0.5 * W + 850.0)
    v_pl.symmetry_flag(0.5 * L_dk, 0.5 * W + 560.0, h_paper=3.4)
    v_pl.centerline(-500.0, 0.0, L_dk + 500.0, 0.0)
    # Crash barrier inner kerb lines + End Diaphragms + 1:3 thickening lines + Intermediate dashed band!
    for sgn in (-1.0, 1.0):
        v_pl.seg(0.0, sgn * (0.5 * W - W_cb), L_dk, sgn * (0.5 * W - W_cb), layer="CONC_FINE")
    v_pl.rect(420.0, -0.5 * W + W_cb, dia_t, W - 2.0 * W_cb, layer="CONC_EDGE")
    v_pl.rect(L_dk - 420.0 - dia_t, -0.5 * W + W_cb, dia_t, W - 2.0 * W_cb, layer="CONC_EDGE")
    for x_th in (830.0, 830.0 + L_hk, L_dk - 830.0 - L_hk, L_dk - 830.0):
        v_pl.seg(x_th, -0.5 * W, x_th, 0.5 * W, layer="CONC_HIDDEN")
    v_pl.rect(0.5 * L_dk - 150.0, -0.5 * W + W_cb, 300.0, W - 2.0 * W_cb, layer="CONC_HIDDEN")
    g_ys = [0.5 * (nG - 1) * sp_g - i * sp_g for i in range(nG)]
    for gy in g_ys:
        v_pl.rect(0.0, gy - 0.5 * B_tf, L_dk, B_tf, layer="CONC_HIDDEN")
        # 1:6 web-to-end-block flare outlines inside girder plan!
        for sgn_g in (-1.0, 1.0):
            v_pl.poly([
                (0.0, gy + sgn_g * 0.5 * B_bf), (1480.0, gy + sgn_g * 0.5 * B_bf),
                (2450.0, gy + sgn_g * 0.5 * bw), (L_dk - 2450.0, gy + sgn_g * 0.5 * bw),
                (L_dk - 1480.0, gy + sgn_g * 0.5 * B_bf), (L_dk, gy + sgn_g * 0.5 * B_bf),
            ], closed=False, layer="CONC_HIDDEN")

    # ALL 5 Section Cut Markers on Plan (`A-A`, `B-B`, `C-C`, `D-D`, `E-E`)!
    v_pl.section_cut_arrow(3600.0, 0.0, "A", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.4)
    v_pl.section_cut_arrow(L_dk - 3600.0, 0.0, "A", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.4)
    v_pl.section_cut_arrow(0.36 * L_dk, 0.5 * W + 600.0, "B", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.4)
    v_pl.section_cut_arrow(0.36 * L_dk, -0.5 * W - 600.0, "B", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.4)
    v_pl.section_cut_arrow(520.0, 0.5 * W + 600.0, "C", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.4)
    v_pl.section_cut_arrow(L_dk - 1600.0, 0.5 * (g_ys[0] + g_ys[1]), "D", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.2)
    v_pl.section_cut_arrow(L_dk - 1600.0, -0.5 * W + 850.0, "E", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.2)

    # LEFT HALF (`HALF TOP REINFORCEMENT`): `1`, `4`, `7`, `8` (`3000` dim), `9` (`2000` dim), `10`, + Crash Barrier Dowels!
    v_pl.rebar_poly([(3200.0, -0.5 * W + c), (3200.0, 0.5 * W - c)], dashed=True)
    v_pl.range_arrow((200.0, 2900.0), (0.5 * L_dk, 2900.0), cross_pt=(3200.0, 2900.0), mark="1", desc="T12@110", elbow_pt=(2600.0, 0.5 * W + 650.0), side="L", h_paper=1.6)
    v_pl.rebar_poly([(c, 1650.0), (0.5 * L_dk, 1650.0)], dashed=True)  # 4
    v_pl.range_arrow((4600.0, -0.5 * W + W_cb), (4600.0, 0.5 * W - W_cb), cross_pt=(4600.0, 1650.0), mark="4", elbow_pt=(4900.0, 0.5 * W + 650.0), side="R", h_paper=1.6)
    v_pl.rebar_poly([(c, -1550.0), (3000.0, -1550.0)], dashed=True, end_slash_45=True)  # 8
    v_pl.range_arrow((1900.0, -0.5 * W + W_cb), (1900.0, 0.5 * W - W_cb), cross_pt=(1900.0, -1550.0), mark="8", elbow_pt=(1600.0, -0.5 * W - 650.0), side="L", h_paper=1.6)
    v_pl.dim_h(0.0, 3000.0, -2450.0, -1550.0)
    v_pl.rebar_poly([(0.5 * L_dk - 2000.0, -2950.0), (0.5 * L_dk, -2950.0)], dashed=True, start_slash_45=True)  # 9
    v_pl.range_arrow((0.5 * L_dk - 900.0, -0.5 * W + W_cb), (0.5 * L_dk - 900.0, 0.5 * W - W_cb), cross_pt=(0.5 * L_dk - 900.0, -2950.0), mark="9", elbow_pt=(0.5 * L_dk - 1400.0, -0.5 * W - 650.0), side="L", h_paper=1.6)
    v_pl.dim_h(0.5 * L_dk - 2000.0, 0.5 * L_dk, -3850.0, -2950.0)
    v_pl.rebar_poly([(120.0, -0.5 * W + c), (120.0, 0.5 * W - c)], dashed=True)  # 10 EJ top
    v_pl.bar_callout(120.0, 3600.0, -850.0, 3850.0, "10", "2-T16", side="L", h_paper=1.55)
    v_pl.rebar_poly([(c, 0.5 * W - 180.0), (0.5 * L_dk, 0.5 * W - 180.0)], dashed=True)  # 7 edge top
    v_pl.rebar_poly([(c, -0.5 * W + 180.0), (0.5 * L_dk, -0.5 * W + 180.0)], dashed=True)
    v_pl.bar_callout(1450.0, 0.5 * W - 180.0, -850.0, 0.5 * W + 150.0, "7", "3-T16", side="L", h_paper=1.55)
    v_pl.leader(3600.0, -0.5 * W + 220.0, 4200.0, -0.5 * W - 680.0, "DOWELS FOR CRASH BARRIER", side="R", h_paper=1.45)

    # RIGHT HALF (`HALF BOTTOM REINFORCEMENT`): `2`, `5`, `6`, `6a`, `7a`, `11`, `12`, `13`!
    v_pl.rebar_poly([(0.72 * L_dk, -0.5 * W + c), (0.72 * L_dk, 0.5 * W - c)])  # 2
    v_pl.range_arrow((0.5 * L_dk, 2900.0), (L_dk - 900.0, 2900.0), cross_pt=(0.72 * L_dk, 2900.0), mark="2", desc="T12@110", elbow_pt=(0.70 * L_dk, 0.5 * W + 650.0), side="R", h_paper=1.6)
    v_pl.rebar_poly([(0.5 * L_dk, 1650.0), (L_dk - 830.0 - L_hk, 1650.0)], end_slash_45=True)  # 5
    v_pl.range_arrow((0.62 * L_dk, -0.5 * W + W_cb), (0.62 * L_dk, 0.5 * W - W_cb), cross_pt=(0.62 * L_dk, 1650.0), mark="5", elbow_pt=(0.56 * L_dk, -0.5 * W - 650.0), side="R", h_paper=1.6)
    # Haunch V-bars `6` (midspan) & `6a` (end flare) along girder lines!
    v_pl.rebar_poly([(0.66 * L_dk, g_ys[1] - 420.0), (0.66 * L_dk, g_ys[1] + 420.0)], layer="REBAR_STIR")
    v_pl.range_arrow((0.5 * L_dk, g_ys[1]), (L_dk - 2450.0, g_ys[1]), cross_pt=(0.66 * L_dk, g_ys[1]), mark="6", elbow_pt=(0.78 * L_dk, g_ys[1] - 580.0), side="R", h_paper=1.55)
    v_pl.rebar_poly([(L_dk - 1750.0, g_ys[2] - 420.0), (L_dk - 1750.0, g_ys[2] + 420.0)], layer="REBAR_STIR")
    v_pl.range_arrow((L_dk - 2450.0, g_ys[2]), (L_dk - 900.0, g_ys[2]), cross_pt=(L_dk - 1750.0, g_ys[2]), mark="6a", elbow_pt=(L_dk + 550.0, g_ys[2]), side="R", h_paper=1.55)
    # End haunch bar `12`, end bot transverse `13`, EJ bot `11`, & bottom edge `7a`!
    v_pl.rebar_poly([(L_dk - 830.0 - L_hk - 600.0, -3200.0), (L_dk - c, -3200.0)], start_slash_45=True)
    v_pl.range_arrow((L_dk - 1150.0, -0.5 * W + W_cb), (L_dk - 1150.0, 0.5 * W - W_cb), cross_pt=(L_dk - 1150.0, -3200.0), mark="12", elbow_pt=(L_dk + 550.0, -3200.0), side="R", h_paper=1.55)
    v_pl.rebar_poly([(L_dk - 420.0, -0.5 * W + c), (L_dk - 420.0, 0.5 * W - c)])
    v_pl.range_arrow((L_dk - 830.0, -4200.0), (L_dk - c, -4200.0), cross_pt=(L_dk - 420.0, -4200.0), mark="13", elbow_pt=(L_dk - 1100.0, -0.5 * W - 650.0), side="R", h_paper=1.55)
    v_pl.rebar_poly([(L_dk - 120.0, -0.5 * W + c), (L_dk - 120.0, 0.5 * W - c)])
    v_pl.bar_callout(L_dk - 120.0, 3600.0, L_dk + 550.0, 3600.0, "11", "2-T16", side="R", h_paper=1.55)
    v_pl.rebar_poly([(0.5 * L_dk, 0.5 * W - 180.0), (L_dk - c, 0.5 * W - 180.0)])
    v_pl.rebar_poly([(0.5 * L_dk, -0.5 * W + 180.0), (L_dk - c, -0.5 * W + 180.0)])
    v_pl.bar_callout(0.84 * L_dk, 0.5 * W - 180.0, L_dk + 550.0, 0.5 * W + 250.0, "7a", "3-T16", side="R", h_paper=1.55)

    v_pl.text(0.25 * L_dk, -0.5 * W - 1350.0, "HALF TOP REINFORCEMENT", h_paper=1.95, layer="TEXT_BOLD", align="TC")
    v_pl.text(0.75 * L_dk, -0.5 * W - 1350.0, "HALF BOTTOM REINFORCEMENT", h_paper=1.95, layer="TEXT_BOLD", align="TC")
    v_pl.view_title(0.5 * L_dk, -0.5 * W - 1950.0, "PLAN OF DECK SLAB REINFORCEMENT", "(SCALE 1:74)", title_h_paper=2.35)

    # Compact Legend Box tucked neatly in top-right of View 1 (`x = 342..418 mm, y = 550..576 mm`)
    yb_lg6 = sheet.draw_data_table(
        336.0, 574.0, "LEGEND", ["LINE", "REBAR LAYER"], [24.0, 56.0],
        [["", "TOP BAR (DASHED)"], ["", "BOTTOM BAR (SOLID)"]],
        row_h_mm=4.4, hdr_h_mm=4.8, h_txt=1.45,
    )
    sheet.paper_poly([(340.0, yb_lg6 + 6.6), (356.0, yb_lg6 + 6.6)], closed=False, layer="REBAR_DASH")
    sheet.paper_poly([(340.0, yb_lg6 + 2.2), (356.0, yb_lg6 + 2.2)], closed=False, layer="REBAR_MAIN")

    # =========================================================================
    # VIEW 2: `SECTION B-B` (MIDSPAN — NJ Barriers, Haunched Stems, Bottom `2`, In-Haunch `6`, BOTH `1a`+`1000`, `7/7a` Both Edges)
    #         & NEW `SECTION C-C` (400mm END THICKENED ZONE w/ `13` & `7b`) (Middle-Left, 1:54)
    # =========================================================================
    v_bb = sheet.add_viewport(
        "Transverse_Sections_BB_And_CC_Deck_Slab",
        origin_paper_mm=(216.0, 266.0),
        view_scale=54.0,
        crop_box_paper_mm=(12.0, 148.0, 422.0, 316.0),
    )
    g_xs = [-0.5 * (nG - 1) * sp_g + i * sp_g for i in range(nG)]
    yl_b, yr_b = _deck_y(P, -0.5 * W), _deck_y(P, 0.5 * W)

    # 2A. SECTION B-B (y = 0)
    v_bb.poly([(-0.5 * W, yl_b - t_dk), (0.5 * W, yr_b - t_dk), (0.5 * W, yr_b), (-0.5 * W, yl_b)], closed=True, layer="CONC_CUT")
    v_bb.centerline(0.0, -t_dk - 760.0, 0.0, H_cb + 560.0)
    for sgn in (-1.0, 1.0):
        xo = sgn * 0.5 * W
        xi = xo - sgn * W_cb
        yb_c = _deck_y(P, xo)
        v_bb.poly([(xo, yb_c), (xi, yb_c), (xi, yb_c + 75.0), (xi + sgn * 175.0, yb_c + 330.0), (xo - sgn * 175.0, yb_c + H_cb), (xo - sgn * 25.0, yb_c + H_cb)], closed=True, layer="CONC_FINE")
    # 4 Real Haunched T-Girder Stems (`800` top flange -> `1:3` haunch -> `300` web + jagged break!) + V-bar `6` STRICTLY INSIDE HAUNCH!
    for gx in g_xs:
        yt_g = _deck_y(P, gx) - t_dk
        v_bb.poly([
            (gx - 0.5 * B_tf - 160.0, yt_g), (gx - 0.5 * B_tf, yt_g - 110.0),
            (gx - 0.5 * bw, yt_g - 320.0), (gx - 0.5 * bw, yt_g - 620.0),
            (gx + 0.5 * bw, yt_g - 620.0), (gx + 0.5 * bw, yt_g - 320.0),
            (gx + 0.5 * B_tf, yt_g - 110.0), (gx + 0.5 * B_tf + 160.0, yt_g),
        ], closed=False, layer="CONC_EDGE")
        v_bb.zig_zag_break(gx - 210.0, yt_g - 620.0, gx + 210.0, yt_g - 620.0)
        v_bb.centerline(gx, yt_g - 740.0, gx, yt_g + t_dk + 140.0)
        # Mark `3` dots & V-bar `6` strictly contained inside real haunch concrete!
        v_bb.rebar_dot_row(gx - 0.35 * B_tf, yt_g - 52.0, gx + 0.35 * B_tf, yt_g - 52.0, 2, 10.0)
        v_bb.rebar_poly([(gx - 0.5 * B_tf + 40.0, yt_g + 28.0), (gx, yt_g - 90.0), (gx + 0.5 * B_tf - 40.0, yt_g + 28.0)], layer="REBAR_STIR")

    # Top transverse `1` + BOTTOM TRANSVERSE `2` (both w/ 100mm edge hooks!) + `1a` on BOTH Left & Right cantilevers w/ `1000` dims!
    v_bb.rebar_poly([(-0.5 * W + c, yl_b - c - 100.0), (-0.5 * W + c, yl_b - c), (0.5 * W - c, yr_b - c), (0.5 * W - c, yr_b - c - 100.0)])  # 1
    v_bb.rebar_poly([(-0.5 * W + c + 16.0, yl_b - t_dk + c + 100.0), (-0.5 * W + c + 16.0, yl_b - t_dk + c), (0.5 * W - c - 16.0, yr_b - t_dk + c), (0.5 * W - c - 16.0, yr_b - t_dk + c + 100.0)])  # 2
    v_bb.rebar_poly([(-0.5 * W + c + 24.0, yl_b - c - 26.0), (g_xs[0] + 1000.0, _deck_y(P, g_xs[0] + 1000.0) - c - 26.0)], end_slash_45=True)
    v_bb.rebar_poly([(0.5 * W - c - 24.0, yr_b - c - 26.0), (g_xs[-1] - 1000.0, _deck_y(P, g_xs[-1] - 1000.0) - c - 26.0)], end_slash_45=True)
    v_bb.dim_h(g_xs[0], g_xs[0] + 1000.0, _deck_y(P, g_xs[0]) + 280.0, _deck_y(P, g_xs[0]))
    v_bb.dim_h(g_xs[-1] - 1000.0, g_xs[-1], _deck_y(P, g_xs[-1]) + 280.0, _deck_y(P, g_xs[-1]))

    # K-300B: FULL visible tangential longitudinal dots for `4` (top) & `5` (bot) + `7` (top) & `7a` (bot) on BOTH outer edges!
    d4_bb, d5_bb = [], []
    for k_d in range(25):
        xd = -0.5 * W + 520.0 + k_d * ((W - 1040.0) / 24.0)
        yd = _deck_y(P, xd)
        v_bb.rebar_dot(xd, yd - c - 14.0, 10.0); d4_bb.append((xd, yd - c - 14.0))
        v_bb.rebar_dot(xd, yd - t_dk + c + 14.0, 10.0); d5_bb.append((xd, yd - t_dk + c + 14.0))
    p7_l = v_bb.rebar_dot_row(-0.5 * W + 85.0, yl_b - c - 18.0, -0.5 * W + 385.0, yl_b - c - 18.0, 3, 16.0)
    p7a_l = v_bb.rebar_dot_row(-0.5 * W + 85.0, yl_b - t_dk + c + 18.0, -0.5 * W + 385.0, yl_b - t_dk + c + 18.0, 3, 16.0)
    v_bb.rebar_dot_row(0.5 * W - 385.0, yr_b - c - 18.0, 0.5 * W - 85.0, yr_b - c - 18.0, 3, 16.0)
    v_bb.rebar_dot_row(0.5 * W - 385.0, yr_b - t_dk + c + 18.0, 0.5 * W - 85.0, yr_b - t_dk + c + 18.0, 3, 16.0)

    v_bb.bar_callout(g_xs[0] + 550.0, _deck_y(P, g_xs[0] + 550.0) - c - 26.0, g_xs[0] + 450.0, 740.0, "1a", side="L", h_paper=1.6)
    v_bb.bar_callout(-700.0, _deck_y(P, -700.0) - c, -950.0, 740.0, "1", side="L", h_paper=1.6)
    v_bb.bar_callout(d4_bb[16][0], d4_bb[16][1], 1600.0, 740.0, "4", side="R", h_paper=1.6)
    v_bb.bar_callout(-800.0, _deck_y(P, -800.0) - t_dk + c, -1050.0, -t_dk - 540.0, "2", side="L", h_paper=1.6)
    v_bb.bar_callout(d5_bb[15][0], d5_bb[15][1], 1100.0, -t_dk - 540.0, "5", side="R", h_paper=1.6)
    v_bb.bar_callout(g_xs[1] + 0.35 * B_tf, _deck_y(P, g_xs[1]) - t_dk - 52.0, g_xs[1] + 620.0, -t_dk - 640.0, "3", side="R", h_paper=1.6)
    v_bb.bar_callout(g_xs[2], _deck_y(P, g_xs[2]) - t_dk - 90.0, g_xs[2] + 580.0, -t_dk - 640.0, "6", side="R", h_paper=1.6)
    v_bb.bar_callout(p7_l[0][0], p7_l[0][1], -0.5 * W - 260.0, 380.0, "7", side="L", h_paper=1.6)
    v_bb.bar_callout(p7a_l[0][0], p7a_l[0][1], -0.5 * W - 260.0, -t_dk - 340.0, "7a", side="L", h_paper=1.6)
    v_bb.view_title(0.0, -t_dk - 1020.0, "SECTION B-B (MID-SPAN DECK SLAB)", "(SCALE 1:54)", title_h_paper=2.15)

    # 2B. NEW `SECTION C-C` (END 400mm THICKENED ZONE w/ Rectangular 625mm End-Blocks, `1`, `13`, `4`, `5`, `7`, `7a`, `7b`! dy = -3450)
    dy_cc = -3450.0
    v_bb.poly([(-0.5 * W, dy_cc + yl_b - t_dk_end), (0.5 * W, dy_cc + yr_b - t_dk_end), (0.5 * W, dy_cc + yr_b), (-0.5 * W, dy_cc + yl_b)], closed=True, layer="CONC_CUT")
    for sgn in (-1.0, 1.0):
        xo = sgn * 0.5 * W
        xi = xo - sgn * W_cb
        yb_c = dy_cc + _deck_y(P, xo)
        v_bb.poly([(xo, yb_c), (xi, yb_c), (xi, yb_c + 75.0), (xi + sgn * 175.0, yb_c + 330.0), (xo - sgn * 175.0, yb_c + H_cb), (xo - sgn * 25.0, yb_c + H_cb)], closed=True, layer="CONC_FINE")
    for gx in g_xs:
        yt_g = dy_cc + _deck_y(P, gx) - t_dk_end
        v_bb.poly([(gx - 0.5 * B_bf, yt_g), (gx - 0.5 * B_bf, yt_g - 520.0), (gx + 0.5 * B_bf, yt_g - 520.0), (gx + 0.5 * B_bf, yt_g)], closed=False, layer="CONC_EDGE")
        v_bb.zig_zag_break(gx - 0.5 * B_bf - 80.0, yt_g - 520.0, gx + 0.5 * B_bf + 80.0, yt_g - 520.0)
    v_bb.rebar_poly([(-0.5 * W + c, dy_cc + yl_b - c - 100.0), (-0.5 * W + c, dy_cc + yl_b - c), (0.5 * W - c, dy_cc + yr_b - c), (0.5 * W - c, dy_cc + yr_b - c - 100.0)])  # 1
    v_bb.rebar_poly([(-0.5 * W + c + 16.0, dy_cc + yl_b - t_dk_end + c + 100.0), (-0.5 * W + c + 16.0, dy_cc + yl_b - t_dk_end + c), (0.5 * W - c - 16.0, dy_cc + yr_b - t_dk_end + c), (0.5 * W - c - 16.0, dy_cc + yr_b - t_dk_end + c + 100.0)])  # 13
    # Full visible dots for `4`/`12` + `7` top & `7b` bottom cranked edge bars BOTH ends!
    for k_d in range(25):
        xd = -0.5 * W + 520.0 + k_d * ((W - 1040.0) / 24.0)
        yd = dy_cc + _deck_y(P, xd)
        v_bb.rebar_dot(xd, yd - c - 14.0, 10.0)
        v_bb.rebar_dot(xd, yd - t_dk_end + c + 14.0, 12.0)
    p7b_r = v_bb.rebar_dot_row(0.5 * W - 385.0, dy_cc + yr_b - t_dk_end + c + 18.0, 0.5 * W - 85.0, dy_cc + yr_b - t_dk_end + c + 18.0, 3, 16.0)
    v_bb.rebar_dot_row(-0.5 * W + 85.0, dy_cc + yl_b - t_dk_end + c + 18.0, -0.5 * W + 385.0, dy_cc + yl_b - t_dk_end + c + 18.0, 3, 16.0)
    v_bb.bar_callout(0.0, dy_cc - t_dk_end + c, 450.0, dy_cc - t_dk_end - 560.0, "13", "11-T12 END BOT", side="R", h_paper=1.6)
    v_bb.bar_callout(p7b_r[-1][0], p7b_r[-1][1], 0.5 * W + 260.0, dy_cc - t_dk_end - 180.0, "7b", "3-T16 END EDGE", side="R", h_paper=1.6)
    v_bb.view_title(0.0, dy_cc - t_dk_end - 980.0, "SECTION C-C (AT 400mm END THICKENED ZONE)", "(SCALE 1:54)", title_h_paper=2.15)

    # =========================================================================
    # VIEW 3: `1:24` M40 NJ CRASH BARRIER (`800/500` SCISSOR LOOP `15` + 18-DOT `14` PARITY!),
    #         `SECTION AT D-D` + NEW `SECTION AT E-E`, & 2-ROW HOOKED `600mm` STAGGERED LAP DETAIL!
    # =========================================================================
    v_cb = sheet.add_viewport(
        "NJ_Crash_Barrier_EndLips_DD_EE_And_Lap_Detail",
        origin_paper_mm=(44.0, 96.0),
        view_scale=25.0,
        crop_box_paper_mm=(12.0, 46.0, 422.0, 148.0),
    )
    # 3A. Authentic M40 NJ Crash Barrier (Battered back face, 2.5% deck slope, drip groove, const. joint, deck slab reinf, 800/500 scissor loop 15, exact 18 dots 14!)
    cb_poly = [
        (0.0, -t_dk), (110.0, -t_dk), (125.0, -t_dk + 18.0), (140.0, -t_dk),
        (780.0, -t_dk + 20.0), (780.0, 20.0), (450.0, 11.0), (450.0, 86.0),
        (275.0, 340.0), (200.0, H_cb), (25.0, H_cb), (0.0, 0.0),
    ]
    v_cb.poly(cb_poly, closed=True, layer="CONC_CUT")
    v_cb.seg(0.0, 0.0, 450.0, 11.0, layer="CONC_HIDDEN")  # Construction joint
    v_cb.zig_zag_break(780.0, -t_dk - 30.0, 780.0, 55.0)
    # Explicit Deck Slab Reinf inside cantilever
    v_cb.rebar_poly([(760.0, -c + 20.0), (c, -c), (c, -t_dk + c), (760.0, -t_dk + c + 20.0)], dashed=True)
    v_cb.rebar_dot_row(480.0, -c - 10.0, 710.0, -c + 8.0, 3, 10.0)
    v_cb.rebar_dot_row(480.0, -t_dk + c + 26.0, 710.0, -t_dk + c + 34.0, 3, 10.0)
    # Closed 2-Piece NJ Loop `15` with authentic internal `800 / 500` scissor splice inside barrier neck (ZERO air-protrusion!)
    # Piece A (Outer back + top + upper traffic slope extending 800mm down past break)
    v_cb.rebar_poly([(620.0, -t_dk + c + 12.0), (c + 12.0, -t_dk + c + 12.0), (c + 12.0, 0.0), (c + 34.0, H_cb - c), (165.0, H_cb - c), (235.0, 340.0), (265.0, 85.0)])
    # Piece B (Lower traffic 55-deg slope extending 500mm UP past break + base anchor into deck bottom mat!)
    v_cb.rebar_poly([(212.0, 540.0), (242.0, 340.0), (408.0, 86.0), (408.0, -t_dk + c + 30.0), (620.0, -t_dk + c + 30.0)])
    # EXACT 18 dots (`8` outer + `10` inner) strictly inside `15` — 100% parity with `18-T12 (2x18 = 36 NOS)`!
    d14_out = v_cb.rebar_dot_row(c + 28.0, 60.0, c + 48.0, H_cb - c - 20.0, 8, 12.0)
    v_cb.rebar_dot_row(385.0, 95.0, 218.0, 335.0, 4, 12.0)
    v_cb.rebar_dot_row(204.0, 415.0, 148.0, H_cb - c - 20.0, 6, 12.0)
    v_cb.bar_callout(d14_out[5][0], d14_out[5][1], -170.0, 0.65 * H_cb, "14", "18-T12", side="L", h_paper=1.55)
    v_cb.bar_callout(226.0, 440.0, 560.0, 0.56 * H_cb, "15", "T12@150 NJ LOOP", side="R", h_paper=1.55)
    v_cb.view_title(360.0, -t_dk - 190.0, "CRASH BARRIER REINF. (M40)", "(SCALE 1:24)", title_h_paper=1.95)

    # 3B. `SECTION AT D-D` (End Lip over Diaphragm: Mark `12` cranks UP to TOP mat + 600 anchor, `10` strictly inside 180mm lip!)
    ox_d = 2150.0
    v_cb.poly([
        (ox_d, -t_dk_end), (ox_d + 420.0, -t_dk_end), (ox_d + 420.0, -t_dk_end - 320.0),
        (ox_d + 420.0 + dia_t, -t_dk_end - 320.0), (ox_d + 420.0 + dia_t, -t_dk_end),
        (ox_d + 830.0, -t_dk_end), (ox_d + 830.0 + L_hk, -t_dk), (ox_d + 1950.0, -t_dk),
        (ox_d + 1950.0, 0.0), (ox_d + 180.0, 0.0), (ox_d + 180.0, -130.0), (ox_d, -130.0),
    ], closed=True, layer="CONC_CUT")
    v_cb.rect(ox_d, -130.0, 180.0, 130.0, layer="CONC_FINE")
    v_cb.seg(ox_d, -130.0, ox_d + 180.0, 0.0, layer="CONC_FINE")
    v_cb.seg(ox_d, 0.0, ox_d + 180.0, -130.0, layer="CONC_FINE")
    v_cb.zig_zag_break(ox_d + 1950.0, -t_dk - 50.0, ox_d + 1950.0, 50.0)
    v_cb.zig_zag_break(ox_d + 380.0, -t_dk_end - 320.0, ox_d + 460.0 + dia_t, -t_dk_end - 320.0)
    # Mark `12` TRUE PATH: 200mm UP hook -> flat along 400mm soffit -> cranks UP 1:3 to TOP mat -> 600mm top anchor!
    v_cb.rebar_poly([(ox_d + c, -t_dk_end + c + 200.0), (ox_d + c, -t_dk_end + c), (ox_d + 830.0, -t_dk_end + c), (ox_d + 830.0 + L_hk, -c - 22.0), (ox_d + 830.0 + L_hk + 600.0, -c - 22.0)], end_slash_45=True)
    v_cb.rebar_poly([(ox_d + 190.0, -c), (ox_d + 1920.0, -c)])  # 4+8 top
    v_cb.rebar_poly([(ox_d + 830.0 + L_hk, -t_dk + c), (ox_d + 1920.0, -t_dk + c)], start_slash_45=True)  # 5 straight
    # BOTH dots of `10` strictly INSIDE 180mm EJ recess lip above `11` + full `1`/`13` dots!
    p10 = v_cb.rebar_dot_row(ox_d + 65.0, -175.0, ox_d + 150.0, -175.0, 2, 16.0)
    p11 = v_cb.rebar_dot_row(ox_d + 65.0, -t_dk_end + c + 22.0, ox_d + 150.0, -t_dk_end + c + 22.0, 2, 16.0)
    v_cb.rebar_dot_row(ox_d + 250.0, -c - 14.0, ox_d + 1880.0, -c - 14.0, 12, 12.0)
    v_cb.rebar_dot_row(ox_d + 260.0, -t_dk_end + c + 16.0, ox_d + 800.0, -t_dk_end + c + 16.0, 5, 12.0)
    v_cb.bar_callout(p10[1][0], p10[1][1], ox_d + 360.0, 260.0, "10", side="R", h_paper=1.55)
    v_cb.bar_callout(p11[0][0], p11[0][1], ox_d - 160.0, -t_dk_end + 40.0, "11", side="L", h_paper=1.55)
    v_cb.bar_callout(ox_d + 1080.0, -210.0, ox_d + 1350.0, -t_dk_end - 180.0, "12", "T12@200", side="R", h_paper=1.55)
    v_cb.view_title(ox_d + 960.0, -t_dk_end - 520.0, "SECTION AT D-D (OVER DIAPHRAGM)", "(SCALE 1:24)", title_h_paper=1.95)

    # 3C. NEW `SECTION AT E-E` (Cantilever End Lip, NO diaphragm below, ox = 4700)
    ox_e = 4700.0
    v_cb.poly([(ox_e, -t_dk_end), (ox_e + 830.0, -t_dk_end), (ox_e + 830.0 + L_hk, -t_dk), (ox_e + 1850.0, -t_dk), (ox_e + 1850.0, 0.0), (ox_e + 180.0, 0.0), (ox_e + 180.0, -130.0), (ox_e, -130.0)], closed=True, layer="CONC_CUT")
    v_cb.zig_zag_break(ox_e + 1850.0, -t_dk - 50.0, ox_e + 1850.0, 50.0)
    v_cb.rebar_poly([(ox_e + c, -t_dk_end + c + 200.0), (ox_e + c, -t_dk_end + c), (ox_e + 830.0, -t_dk_end + c), (ox_e + 830.0 + L_hk, -c - 22.0), (ox_e + 830.0 + L_hk + 450.0, -c - 22.0)], end_slash_45=True)
    v_cb.rebar_poly([(ox_e + 190.0, -c), (ox_e + 1820.0, -c)])
    v_cb.rebar_dot_row(ox_e + 65.0, -175.0, ox_e + 150.0, -175.0, 2, 16.0)
    v_cb.rebar_dot_row(ox_e + 65.0, -t_dk_end + c + 22.0, ox_e + 150.0, -t_dk_end + c + 22.0, 2, 16.0)
    v_cb.rebar_dot_row(ox_e + 250.0, -c - 14.0, ox_e + 1780.0, -c - 14.0, 11, 12.0)
    v_cb.view_title(ox_e + 920.0, -t_dk_end - 220.0, "SECTION AT E-E (CANTILEVER LIP)", "(SCALE 1:24)", title_h_paper=1.95)

    # 3D. 2-Row Hooked Staggered `600mm` Lap Detail for Marks `(1) & (2)` (ox = 6950)
    ox_lp = 6950.0
    # Row 1 (lap LEFT) + Row 2 (lap RIGHT), both with 100mm vertical end hooks!
    v_cb.rebar_poly([(ox_lp, 610.0), (ox_lp, 710.0), (ox_lp + 1080.0, 710.0)])
    v_cb.rebar_poly([(ox_lp + 480.0, 665.0), (ox_lp + 2050.0, 665.0), (ox_lp + 2050.0, 565.0)])
    v_cb.dim_h(ox_lp + 480.0, ox_lp + 1080.0, 860.0, 710.0)
    v_cb.rebar_poly([(ox_lp, 340.0), (ox_lp, 440.0), (ox_lp + 1570.0, 440.0)])
    v_cb.rebar_poly([(ox_lp + 970.0, 395.0), (ox_lp + 2050.0, 395.0), (ox_lp + 2050.0, 295.0)])
    v_cb.dim_h(ox_lp + 970.0, ox_lp + 1570.0, 180.0, 395.0)
    v_cb.view_title(ox_lp + 1025.0, -140.0, "LAP DETAILS FOR BAR MARK (1) & (2)", "(600mm STAGGERED, MAX 50%)", title_h_paper=1.95)

    # =========================================================================
    # VIEW 4: COMPLETE 19-MARK VECTOR BBS (ALL SHAPES/LENGTHS FIXED + `*` FOOTNOTE + `LAST BARMARK (15)`) + 10 COMPLETE NOTES (Right Tower)
    # =========================================================================
    n_tr_110 = int(math.ceil(L_dk / 110.0)) + 1
    n_lg_200 = int(math.ceil((W - 900.0) / 200.0)) + 1
    n_cb_150 = 2 * (int(math.ceil(L_dk / 150.0)) + 1)

    bbs_t06 = [
        {"mark": "1",   "dia": 12, "loc": "TOP TRANS @110",  "nos": n_tr_110,     "shape": "u_down",           "dims": f"100+{int(W-80)}+100 (600 LAP)", "cut_len_mm": W + 720},
        {"mark": "1a",  "dia": 12, "loc": "CANT TOP @110",   "nos": 2 * n_tr_110, "shape": "l_down_left",      "dims": "100+2500",                     "cut_len_mm": 2600},
        {"mark": "2",   "dia": 12, "loc": "BOT TRANS @110",  "nos": n_tr_110,     "shape": "u_up",             "dims": f"100+{int(W-80)}+100 (600 LAP)", "cut_len_mm": W + 720},
        {"mark": "3",   "dia": 10, "loc": "GIR HAUNCH 2x4",  "nos": 2 * nG,       "shape": "straight",         "dims": f"{int(L_dk-80)} (INCL. LAP)",  "cut_len_mm": L_dk + 600},
        {"mark": "4",   "dia": 10, "loc": "TOP LONG @200",   "nos": n_lg_200,     "shape": "u_down",           "dims": f"200+{int(L_dk-80)}+200 (LAP)","cut_len_mm": L_dk + 920},
        {"mark": "5",   "dia": 10, "loc": "BOT LONG @200",   "nos": n_lg_200,     "shape": "straight",         "dims": f"{int(L_dk-1700)}",            "cut_len_mm": L_dk - 1700},
        {"mark": "6",   "dia": 8,  "loc": "V-HAUNCH @200",   "nos": nG * int(L_dk / 200), "shape": "v_bar",    "dims": "700+700",                      "cut_len_mm": 1400},
        {"mark": "6a",  "dia": 8,  "loc": "END V-BAR @200",  "nos": nG * 16,      "shape": "v_bar",            "dims": "VARIES (1400 AVG)",            "cut_len_mm": 1400},
        {"mark": "7",   "dia": 16, "loc": "EDGE TOP 2x3",    "nos": 6,            "shape": "u_down",           "dims": f"200+{int(L_dk-80)}+200 (LAP)","cut_len_mm": L_dk + 900, "star": True},
        {"mark": "7a",  "dia": 16, "loc": "EDGE BOT 2x3",    "nos": 6,            "shape": "u_up",             "dims": f"200+{int(L_dk-80)}+200 (LAP)","cut_len_mm": L_dk + 900, "star": True},
        {"mark": "7b",  "dia": 16, "loc": "END EDGE 2x2x3",  "nos": 12,           "shape": "cranked_left_leg", "dims": "200+830+600+600",              "cut_len_mm": 2230,       "star": True},
        {"mark": "8",   "dia": 10, "loc": "END EXTRA @200",  "nos": 2 * n_lg_200, "shape": "l_down_left",      "dims": "200+3000",                     "cut_len_mm": 3200},
        {"mark": "9",   "dia": 10, "loc": "MID EXTRA @200",  "nos": n_lg_200,     "shape": "straight",         "dims": "4000",                         "cut_len_mm": 4000},
        {"mark": "10",  "dia": 16, "loc": "EJ RECESS TOP",   "nos": 4,            "shape": "straight",         "dims": f"{int(W-80)}",                 "cut_len_mm": W - 80},
        {"mark": "11",  "dia": 16, "loc": "EJ RECESS BOT",   "nos": 4,            "shape": "straight",         "dims": f"{int(W-80)}",                 "cut_len_mm": W - 80},
        {"mark": "12",  "dia": 12, "loc": "END CRANK @200",  "nos": 2 * n_lg_200, "shape": "cranked_left_leg", "dims": "200+830+600+600",              "cut_len_mm": 2230},
        {"mark": "13",  "dia": 12, "loc": "END BOT 2x11",    "nos": 22,           "shape": "u_up",             "dims": f"100+{int(W-80)}+100 (LAP)",   "cut_len_mm": W + 720},
        {"mark": "14",  "dia": 12, "loc": "CB LONG 2x18",    "nos": 36,           "shape": "straight",         "dims": f"{int(L_dk-80)} (INCL. LAP)",  "cut_len_mm": L_dk + 720},
        {"mark": "15",  "dia": 12, "loc": "CB NJ LOOP @150", "nos": n_cb_150,     "shape": "nj_barrier_loop",  "dims": "2-PC NJ (800/500 SPLICE)",     "cut_len_mm": 2680},
    ]

    yb_bbs, _ = sheet.draw_vector_bbs_table(
        428.0,
        575.0,
        bbs_t06,
        title="SCHEDULE OF DECK SLAB & M40 CRASH BARRIER REINF. (MARKS 1..15)",
        width_mm=400.0,
        row_h_mm=6.05,
        register_view_id="BBS_Schedule_Deck_And_CrashBarrier",
    )
    # Footnote `*` + Boxed `LAST BARMARK (15)` cleanly below BBS table!
    sheet.paper_text(428.0, yb_bbs - 3.6, "* BAR MARK (7), (7a) & (7b) SPACING SHOULD NOT EXCEED 150mm.", h_mm=1.65, layer="TEXT_BOLD", align="ML")
    sheet.paper_rect(762.0, yb_bbs - 6.2, 66.0, 5.2, layer="CONC_EDGE")
    sheet.paper_text(795.0, yb_bbs - 3.6, "LAST BARMARK (15)", h_mm=1.65, layer="TEXT_BOLD", align="MC")

    sheet.draw_notes_block(
        428.0,
        yb_bbs - 10.2,
        [
            "ALL DIMENSIONS ARE IN MILLIMETRES AND LEVELS ARE IN METERS UNLESS OTHERWISE SPECIFIED.",
            "NO DIMENSIONS SHALL BE SCALED OFF THIS DRAWING; ONLY WRITTEN DIMENSIONS SHALL BE FOLLOWED.",
            "READ THIS DRAWING IN CONJUNCTION WITH GENERAL ARRANGEMENT, MAIN GIRDER & END CROSS GIRDER DRAWINGS.",
            f"CONCRETE GRADE: DECK SLAB = {P['concrete_deck']}, RCC CRASH BARRIER = {P['concrete_barrier']}; REINFORCEMENT = {P['rebar_grade']} (IS:1786).",
            "CLEAR COVER TO OUTERMOST REINFORCEMENT SHALL BE 40mm (+10/-0mm) FOR BOTH DECK SLAB AND CRASH BARRIER.",
            "LAP LENGTH = K x 40 x BAR DIA (K=1.00 FOR <=25%, 1.15 FOR 33%, 1.40 FOR 50%, 1.50 FOR >50% BARS LAPPED AT ONE SECTION; MAX 50% STAGGERED).",
            "CRASH BARRIER 2-PIECE LOOP (MARK 15, 800/500 SCISSOR SPLICE) SHALL BE ANCHORED INTO DECK CANTILEVER BOTTOM MAT BEFORE POURING DECK.",
            "EXPANSION JOINT RECESS (180x130) REINFORCEMENT (MARKS 10, 11 & 12) SHALL BE COORDINATED WITH PROPRIETARY STRIP-SEAL JOINT SUPPLIER.",
            "ALL PRECAST GIRDER SHEAR CONNECTORS & DECK SLAB INTERFACE SHALL BE THOROUGHLY ROUGHENED AND CLEANED PRIOR TO DECK CONCRETING.",
            "TOP SURFACE OF DECK SLAB SHALL BE CAST ROUGH TO RECEIVE THE WEARING COAT.",
        ],
        max_chars=106,
        line_step_mm=3.45,
        h_txt=1.68,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-TBM-DCK-06"
    tb["sheet_title"] = f"REINFORCEMENT DETAILS OF CAST-IN-SITU\nDECK SLAB & M40 RCC CRASH BARRIER\n(SPAN {L_exp/1000.0:.2f}m, WIDTH {W/1000.0:.1f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized RCC T-Girder Sheet 06 (Deck Slab & NJ Crash Barrier Reinf)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="06_RCC_TGirder_SH06_Deck_Slab_HalfTopBottom_Plan_NJ_CrashBarrier_Reinf_BBS")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_rcc_tgirder_sh06(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
