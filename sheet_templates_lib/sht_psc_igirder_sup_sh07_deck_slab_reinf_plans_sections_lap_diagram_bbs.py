# -*- coding: utf-8 -*-
"""Standardized Sheet Template: PSC I-Girder Bridge — Superstructure Sheet 07 (`K-293` / `K-295` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_psc_igirder_sup_sh07_deck_slab_reinf_plans_sections_lap_diagram_bbs.py`
  - Bridge Type : Precast Post-Tensioned PSC I-Girder Bridge (`PSCI`)
  - Sheet Role  : Superstructure Sheet 07 of 10 — Cast-in-Situ Deck Slab Reinforcement (`d1..d8` Flat-Top Sections A-A, C-C, D-D & Separate Cantilever E-E, Zero-Floating-Dot Section B-B w/ Crash Barriers & T-Girder Outlines, Full Top/Bottom Plans w/ 3 Girders + 5 Cuts + 7 End Zones, Full 3-Tier IRC:112 Cl. 15.2.2 Lap Diagram & 14-Mark Vector BBS)
  - Reference   : `07_RF_DETAILS_OF_DECK_SLAB` (`64/64` HD sub-crops audited, `K-299` 1-to-1 upgraded!)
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


def draw_irc112_lap_zone_diagram(sheet: ConsultantSheet, x0_mm: float, y_top_mm: float, width_mm: float = 256.0) -> float:
    """Draws full 3-tier IRC:112 Cl. 15.2.2 Transverse Reinforcement Lap-Zone Staggering Diagram in paper mm (`K-299`)."""
    sheet.paper_text(x0_mm, y_top_mm, "ARRANGEMENT OF TRANSVERSE REINF. IN LAP ZONE (IRC:112 CL. 15.2.2):-", h_mm=1.92, layer="TEXT_BOLD", align="BL")
    cx = x0_mm + 0.50 * width_mm
    hw = 0.44 * width_mm

    # TIER 1: (AS PER DRAWING) — uniform d1 @ SPACING St over LAP LENGTH = Lp
    yt0 = y_top_mm - 5.2
    sheet.paper_poly([(cx - hw, yt0), (cx + 0.30 * hw, yt0)], closed=False, layer="REBAR_MAIN")
    sheet.paper_poly([(cx - 0.30 * hw, yt0 - 1.8), (cx + hw, yt0 - 1.8)], closed=False, layer="REBAR_MAIN")
    for k in range(-6, 7):
        xt = cx + k * (0.14 * hw)
        sheet.paper_circle(xt, yt0 + 1.0, 0.45, layer="REBAR_STIR")
    sheet.paper_poly([(cx - 0.30 * hw, yt0 + 2.2), (cx - 0.30 * hw, yt0 - 5.0)], closed=False, layer="DIM_ANNO")
    sheet.paper_poly([(cx + 0.30 * hw, yt0 + 2.2), (cx + 0.30 * hw, yt0 - 5.0)], closed=False, layer="DIM_ANNO")
    sheet.paper_poly([(cx - 0.30 * hw, yt0 - 3.8), (cx + 0.30 * hw, yt0 - 3.8)], closed=False, layer="DIM_ANNO")
    sheet.paper_text(cx, yt0 - 2.9, "LAP LENGTH = Lp  (d1 @ SPACING St)", h_mm=1.35, align="MC")
    sheet.paper_text(cx, yt0 - 6.3, "(AS PER DRAWING)", h_mm=1.42, layer="TEXT_BOLD", align="MC")

    # TIER 2: (TO BE DONE AT SITE) — (TENSION ZONE): d1@St | d1@2St/3 | d1@St | d1@2St/3 | d1@St, Lp/3 | Lp/3 | Lp/3
    yt1 = yt0 - 11.8
    sheet.paper_poly([(cx - hw, yt1), (cx + 0.33 * hw, yt1)], closed=False, layer="REBAR_MAIN")
    sheet.paper_poly([(cx - 0.33 * hw, yt1 - 1.8), (cx + hw, yt1 - 1.8)], closed=False, layer="REBAR_MAIN")
    for x_d in (-0.33, -0.11, 0.11, 0.33):
        sheet.paper_poly([(cx + x_d * hw, yt1 + 2.0), (cx + x_d * hw, yt1 - 5.6)], closed=False, layer="DIM_ANNO")
    sheet.paper_poly([(cx - 0.33 * hw, yt1 - 4.4), (cx + 0.33 * hw, yt1 - 4.4)], closed=False, layer="DIM_ANNO")
    sheet.paper_text(cx - 0.65 * hw, yt1 + 2.3, "d1@St", h_mm=1.25, align="MC")
    sheet.paper_text(cx - 0.22 * hw, yt1 + 2.3, "d1@2St/3", h_mm=1.25, align="MC")
    sheet.paper_text(cx, yt1 + 2.3, "d1@St", h_mm=1.25, align="MC")
    sheet.paper_text(cx + 0.22 * hw, yt1 + 2.3, "d1@2St/3", h_mm=1.25, align="MC")
    sheet.paper_text(cx + 0.65 * hw, yt1 + 2.3, "d1@St", h_mm=1.25, align="MC")
    sheet.paper_text(cx - 0.22 * hw, yt1 - 3.4, "Lp/3", h_mm=1.30, align="MC")
    sheet.paper_text(cx, yt1 - 3.4, "Lp/3", h_mm=1.30, align="MC")
    sheet.paper_text(cx + 0.22 * hw, yt1 - 3.4, "Lp/3", h_mm=1.30, align="MC")
    sheet.paper_text(cx, yt1 - 7.0, "(TO BE DONE AT SITE - TENSION ZONE)", h_mm=1.42, layer="TEXT_BOLD", align="MC")

    # TIER 3: (COMPRESSION ZONE): <=150mm, AT LEAST ONE BAR BEYOND LAPPING ZONE ON BOTH SIDE, Lp/3+4d | Lp/3 | Lp/3+4d w/ inner dividers
    yt2 = yt1 - 12.6
    sheet.paper_poly([(cx - hw, yt2), (cx + 0.30 * hw, yt2)], closed=False, layer="REBAR_MAIN")
    sheet.paper_poly([(cx - 0.30 * hw, yt2 - 1.8), (cx + hw, yt2 - 1.8)], closed=False, layer="REBAR_MAIN")
    for x_d in (-0.42, -0.11, 0.11, 0.42):
        sheet.paper_poly([(cx + x_d * hw, yt2 + 2.0), (cx + x_d * hw, yt2 - 5.6)], closed=False, layer="DIM_ANNO")
    sheet.paper_poly([(cx - 0.42 * hw, yt2 - 4.4), (cx + 0.42 * hw, yt2 - 4.4)], closed=False, layer="DIM_ANNO")
    sheet.paper_text(cx - 0.26 * hw, yt2 - 3.4, "Lp/3+4d", h_mm=1.28, align="MC")
    sheet.paper_text(cx, yt2 - 3.4, "Lp/3", h_mm=1.28, align="MC")
    sheet.paper_text(cx + 0.26 * hw, yt2 - 3.4, "Lp/3+4d", h_mm=1.28, align="MC")
    sheet.paper_text(cx, yt2 + 2.4, "<=150mm (AT LEAST ONE BAR BEYOND LAPPING ZONE ON BOTH SIDES)", h_mm=1.28, align="MC")
    sheet.paper_text(cx, yt2 - 7.0, "(COMPRESSION ZONE)   |   WHERE: d1 = TRANS. BAR DIA, St = SPACING IN DRG.", h_mm=1.36, layer="TEXT_BOLD", align="MC")
    return yt2 - 9.2


def build_psc_igirder_sup_sh07(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "07_PSC_IGirder_SUP_SH07_Deck_Slab_Reinf_Plans_Sections_LapDiagram_BBS",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized PSC I-Girder Superstructure Sheet 07 (Deck Slab Reinforcement)."""
    P = _deep_merge(DEFAULT_PARAMS, params)
    spans = [float(s) for s in (P.get("spans_exp_mm") or [45000.0])]
    L_exp = spans[0]
    ej_gap = float(P["ej_gap_mm"])
    L_deck = L_exp - ej_gap
    L_half = 0.5 * L_deck
    W = float(P["deck_width_mm"])
    CW = float(P["carriageway_mm"])
    cb_h = float(P["crash_barrier_h_mm"])
    nG = max(2, int(P["n_girders"]))
    sp_g = float(P["girder_spacing_mm"])
    ds = float(P["deck_slab_mm"])
    wc = float(P["wearing_coat_mm"])
    camber = float(P["camber_pct"]) / 100.0
    gp = P["girder_profile"]
    tf_w, tf_h, th_h, web_w = float(gp["top_fl_w"]), float(gp["top_fl_h"]), float(gp["top_haunch_h"]), float(gp["web_w"])
    c_dk = 45.0

    z_end_d2a = round(0.145 * L_exp / 100.0) * 100.0  # 6500 mm on 45m
    z_mid_d2b = round(0.063 * L_exp / 50.0) * 50.0    # 2850 mm on 45m

    sheet = ConsultantSheet(sheet_id="PSC_IGIRDER_SUP_SH07", paper="A1", base_scale=60.0)

    # =========================================================================
    # VIEW 1: SECTION A-A (Flat-Top Deck Slab w/ End Cross-Girder Stem & Mid Cross-Girder Stem, 1:55)
    # =========================================================================
    v_aa = sheet.add_viewport(
        "Section_A_A_Longitudinal_Deck_Slab",
        origin_paper_mm=(26.0, 508.0),
        view_scale=56.0,
        crop_box_paper_mm=(12.0, 442.0, 312.0, 582.0),
    )
    L_vis_aa = 14800.0
    # FLAT horizontal top deck face + left overhang turning 90-deg down into full-depth End Cross Girder stem + right half Mid Cross Girder stem!
    v_aa.poly([
        (0.0, 0.0), (L_vis_aa, 0.0), (L_vis_aa, -ds - 520.0), (L_vis_aa - 150.0, -ds - 520.0),
        (L_vis_aa - 150.0, -ds), (930.0, -ds), (930.0, -ds - 520.0), (530.0, -ds - 520.0),
        (530.0, -ds - 150.0), (0.0, -ds - 150.0),
    ], closed=True, layer="CONC_CUT")
    v_aa.zig_zag_break(450.0, -ds - 520.0, 1010.0, -ds - 520.0)
    v_aa.zig_zag_break(L_vis_aa - 220.0, -ds - 520.0, L_vis_aa + 60.0, -ds - 520.0)
    v_aa.centerline(L_vis_aa, -ds - 650.0, L_vis_aa, 720.0)
    v_aa.text(L_vis_aa, 780.0, "C/L OF SYMMETRY", h_paper=1.85, layer="TEXT_BOLD", align="BC")

    # Longitudinal top bars d2+d2a (w/ left hook & 45-deg slash @ 6500), d2b (2850 w/ right 90-deg down-hook at CL), bottom d4 (w/ hook), d7 C-hook down ECG face!
    v_aa.rebar_poly([(50.0, -c_dk - 110.0), (50.0, -c_dk), (L_vis_aa, -c_dk)])  # d2
    v_aa.rebar_poly([(95.0, -c_dk - 110.0), (95.0, -c_dk - 26.0), (z_end_d2a, -c_dk - 26.0)], end_slash_45=True)  # d2a
    v_aa.rebar_poly([(L_vis_aa - z_mid_d2b, -c_dk - 26.0), (L_vis_aa - 45.0, -c_dk - 26.0), (L_vis_aa - 45.0, -ds + c_dk)], start_slash_45=True)  # d2b
    v_aa.rebar_poly([(580.0, -ds - 110.0), (580.0, -ds + c_dk), (L_vis_aa, -ds + c_dk)])  # d4
    v_aa.rebar_poly([(50.0, -c_dk - 80.0), (50.0, -ds - 150.0 + c_dk), (530.0 + 355.0, -ds - 150.0 + c_dk), (530.0 + 355.0, -ds - 460.0)])  # d7 C-hook down ECG face!
    # Start dots + full-span range arrows `<--- (d1) --->` (top) & `<--- (d3) --->` (bottom)!
    # K-300B: Cross-sectional dots `d1` (top) & `d3` (bot) MUST be 100% fully visible tangential dots along full span (NO 1-dot range-arrow!)
    n_d1_aa = max(24, min(60, int(round((L_vis_aa - 570.0) / 250.0))))
    n_d3_aa = max(22, min(56, int(round((L_vis_aa - 1350.0) / 250.0))))
    d1_aa_pts = v_aa.rebar_dot_row(450.0, -c_dk - 14.0, L_vis_aa - 120.0, -c_dk - 14.0, n_d1_aa, 12.0)
    d3_aa_pts = v_aa.rebar_dot_row(1150.0, -ds + c_dk + 14.0, L_vis_aa - 200.0, -ds + c_dk + 14.0, n_d3_aa, 12.0)
    v_aa.bar_callout(d1_aa_pts[len(d1_aa_pts) // 3][0], -c_dk - 14.0, d1_aa_pts[len(d1_aa_pts) // 3][0] + 450.0, 620.0, "d1", "12@100 TOP", side="R")
    v_aa.bar_callout(d3_aa_pts[len(d3_aa_pts) // 3][0], -ds + c_dk + 14.0, d3_aa_pts[len(d3_aa_pts) // 3][0] + 450.0, -ds - 640.0, "d3", "12@100 BOT", side="R")

    v_aa.dim_h(0.0, z_end_d2a, 960.0, 0.0)
    v_aa.dim_h(L_vis_aa - z_mid_d2b, L_vis_aa, 960.0, 0.0)
    v_aa.bar_callout(2200.0, -c_dk, 2200.0, 480.0, "d2", "(d2)+(d2a) 10@150", side="R")
    v_aa.bar_callout(z_end_d2a, -c_dk - 26.0, z_end_d2a + 450.0, 520.0, "d2a", "END 6500", side="R")
    v_aa.bar_callout(L_vis_aa - z_mid_d2b, -c_dk - 26.0, L_vis_aa - z_mid_d2b - 550.0, 520.0, "d2b", "(d2)+(d2b) 2850", side="L")
    v_aa.bar_callout(9500.0, -ds + c_dk, 9800.0, -ds - 640.0, "d4", "10@150 BOT", side="R")
    v_aa.bar_callout(885.0, -ds - 320.0, 1550.0, -ds - 580.0, "d7", "12@150 C-HOOK", side="R")
    v_aa.view_title(0.5 * L_vis_aa, -ds - 1180.0, "SECTION A-A", "(SCALE 1:56)", title_h_paper=2.6)

    # =========================================================================
    # VIEW 2: SECTION B-B (ZERO Floating Dots! Both NJ Crash Barriers + Solid T-Girder Outlines + Cambered d8!, 1:55)
    # =========================================================================
    v_bb = sheet.add_viewport(
        "Section_B_B_Transverse_Deck_Slab",
        origin_paper_mm=(136.0, 354.0),
        view_scale=55.0,
        crop_box_paper_mm=(12.0, 275.0, 252.0, 438.0),
    )
    ye_b = -camber * 0.5 * W
    v_bb.poly([(-0.5 * W, ye_b - ds), (0.0, -ds), (0.5 * W, ye_b - ds), (0.5 * W, ye_b), (0.0, 0.0), (-0.5 * W, ye_b)], closed=True, layer="CONC_CUT")
    v_bb.poly([(-0.5 * CW, ye_b + wc), (0.0, wc), (0.5 * CW, ye_b + wc)], closed=False, layer="CONC_FINE")
    # BOTH Left & Right NJ Crash Barriers!
    for sgn in (-1.0, 1.0):
        xo, xi = sgn * 0.5 * W, sgn * 0.5 * CW
        v_bb.poly([(xo, ye_b), (xi, ye_b), (xi, ye_b + 75.0), (xi + sgn * 175.0, ye_b + 330.0), (xo - sgn * 175.0, ye_b + cb_h), (xo, ye_b + cb_h)], closed=True, layer="CONC_EDGE")
    # Solid T-Girder top-flange + haunch + web + jagged break outlines!
    g_xs = [-0.5 * (nG - 1) * sp_g + i * sp_g for i in range(nG)]
    for gx in g_xs:
        yt_g = -camber * abs(gx) - ds
        v_bb.poly([
            (gx - 0.5 * tf_w, yt_g), (gx - 0.5 * tf_w, yt_g - tf_h),
            (gx - 0.5 * web_w, yt_g - tf_h - th_h), (gx - 0.5 * web_w, yt_g - 680.0),
            (gx + 0.5 * web_w, yt_g - 680.0), (gx + 0.5 * web_w, yt_g - tf_h - th_h),
            (gx + 0.5 * tf_w, yt_g - tf_h), (gx + 0.5 * tf_w, yt_g),
        ], closed=False, layer="CONC_EDGE")
        v_bb.zig_zag_break(gx - 220.0, yt_g - 680.0, gx + 220.0, yt_g - 680.0)

    # Transverse Top d1, Bottom d3, Camber-Following 500mm Edge U-Bars d8 (strictly inside slab!) + Exact 4-dot d5/d5a groups BOTH edges (ZERO floating dots!)
    v_bb.rebar_poly([(-0.5 * W + c_dk, ye_b - c_dk - 85.0), (-0.5 * W + c_dk, ye_b - c_dk), (0.0, -c_dk), (0.5 * W - c_dk, ye_b - c_dk), (0.5 * W - c_dk, ye_b - c_dk - 85.0)])
    v_bb.rebar_poly([(-0.5 * W + c_dk + 20.0, ye_b - ds + c_dk + 85.0), (-0.5 * W + c_dk + 20.0, ye_b - ds + c_dk), (0.0, -ds + c_dk), (0.5 * W - c_dk - 20.0, ye_b - ds + c_dk), (0.5 * W - c_dk - 20.0, ye_b - ds + c_dk + 85.0)])
    for sgn in (-1.0, 1.0):
        xe_u = sgn * (0.5 * W - c_dk - 10.0)
        xi_u = xe_u - sgn * 500.0
        ye_u = -camber * abs(xe_u)
        yi_u = -camber * abs(xi_u)
        v_bb.rebar_poly([(xi_u, yi_u - c_dk - 18.0), (xe_u, ye_u - c_dk - 18.0), (xe_u, ye_u - ds + c_dk + 18.0), (xi_u, yi_u - ds + c_dk + 18.0)])
        # Exact 4-dot edge groups (`4x d5` top, `4x d5a` bottom) strictly inside concrete!
        for k4 in range(4):
            xd4 = sgn * (0.5 * W - 90.0 - k4 * 85.0)
            yd4 = -camber * abs(xd4)
            v_bb.rebar_dot(xd4, yd4 - c_dk - 26.0, 15.0)
            v_bb.rebar_dot(xd4, yd4 - ds + c_dk + 26.0, 15.0)
        # Pulled-out mini U-icon near `(d8)`
        v_bb.rebar_poly([(xe_u - sgn * 300.0, ye_b - ds - 340.0), (xe_u, ye_b - ds - 340.0), (xe_u, ye_b - ds - 440.0), (xe_u - sgn * 300.0, ye_b - ds - 440.0)], layer="REBAR_MAIN")
    # K-300B: Full visible camber-aligned tangential longitudinal dots `(d2)+(d2a)` top and `(d4)` bottom STRICTLY INSIDE concrete slab (NO range-arrow over dots!)
    n_bb_dots = 27
    x_bb_span = 0.5 * W - 460.0
    for kd_i in range(n_bb_dots):
        xd_b = -x_bb_span + kd_i * (2.0 * x_bb_span / (n_bb_dots - 1))
        yd_b = -camber * abs(xd_b)
        v_bb.rebar_dot(xd_b, yd_b - c_dk - 16.0, 11.0)
        v_bb.rebar_dot(xd_b, yd_b - ds + c_dk + 16.0, 11.0)

    v_bb.bar_callout(0.0, -c_dk - 16.0, 900.0, 740.0, "d2", "(d2)+(d2a) 10@150 TOP", side="R")
    v_bb.bar_callout(0.0, -ds + c_dk + 16.0, 900.0, -ds - 1020.0, "d4", "10@150 BOT", side="R")
    v_bb.bar_callout(-0.5 * W + 260.0, ye_b - c_dk - 18.0, -0.5 * W - 320.0, 560.0, "d8", "12@200 EDGE U (500)", side="L")
    v_bb.bar_callout(-0.5 * W + 90.0, ye_b - c_dk - 26.0, -0.5 * W - 360.0, 120.0, "d5", "4-16 TOP", side="L")
    v_bb.bar_callout(-0.5 * W + 90.0, ye_b - ds + c_dk + 26.0, -0.5 * W - 360.0, -380.0, "d5a", "4-16 BOT", side="L")
    v_bb.bar_callout(1400.0, -camber * 1400.0 - c_dk, 1800.0, 260.0, "d1", "12@100 TOP", side="R")
    v_bb.bar_callout(-1400.0, -camber * 1400.0 - ds + c_dk, -1800.0, -ds - 520.0, "d3", "12@100 BOT", side="L")
    v_bb.view_title(0.0, -ds - 1420.0, "SECTION B-B", "(SCALE 1:55)", title_h_paper=2.6)

    # =========================================================================
    # VIEW 3: ALL THREE SEPARATE ENLARGED END SECTIONS (`C-C`, `D-D`, `E-E`, FLAT TOP FACE, 1:28)
    # =========================================================================
    v_cd = sheet.add_viewport(
        "Enlarged_Sections_CC_DD_EE_Thickened_End_Lip",
        origin_paper_mm=(345.0, 522.0),
        view_scale=28.0,
        crop_box_paper_mm=(314.0, 275.0, 558.0, 582.0),
    )
    # 3A. SECTION C-C (Between Girders: Flat top + ECG stem + 8-dot d6 manifold + 2-dot d6a + d7 C-loop w/ `150` & `400` dims!)
    v_cd.poly([(0.0, 0.0), (1950.0, 0.0), (1950.0, -ds), (950.0, -ds), (950.0, -ds - 560.0), (550.0, -ds - 560.0), (550.0, -ds - 150.0), (0.0, -ds - 150.0)], closed=True, layer="CONC_CUT")
    v_cd.zig_zag_break(470.0, -ds - 560.0, 1030.0, -ds - 560.0)
    v_cd.rebar_poly([(50.0, -c_dk - 110.0), (50.0, -c_dk), (1900.0, -c_dk)])  # d2+d2a
    v_cd.rebar_poly([(600.0, -ds - 120.0), (600.0, -ds + c_dk), (1900.0, -ds + c_dk)])  # d4
    # ECG stirrups
    for x_ec in (600.0, 900.0):
        v_cd.rebar_poly([(x_ec, -ds - 520.0), (x_ec, -c_dk - 10.0)], layer="REBAR_STIR", dashed=True)
    # d7 C-loop (`150` soffit dim & `400` vertical tail down ECG right face!)
    v_cd.rebar_poly([(50.0, -c_dk - 20.0), (50.0, -ds - 150.0 + c_dk), (905.0, -ds - 150.0 + c_dk), (905.0, -ds - 520.0)])
    # d6 8-dot unified manifold (4 top + 2 face + 2 bot-left) + d6a 2 bot-right dots
    d6_pts = [(95.0, -c_dk - 22.0), (210.0, -c_dk - 22.0), (325.0, -c_dk - 22.0), (440.0, -c_dk - 22.0), (75.0, -140.0), (75.0, -230.0), (140.0, -ds - 150.0 + c_dk + 20.0), (290.0, -ds - 150.0 + c_dk + 20.0)]
    for px, py in d6_pts:
        v_cd.rebar_dot(px, py, 14.0)
    d6a_pts = [(430.0, -ds - 150.0 + c_dk + 20.0), (520.0, -ds - 150.0 + c_dk + 20.0)]
    for px, py in d6a_pts:
        v_cd.rebar_dot(px, py, 14.0)
    v_cd.dim_v(-220.0, -ds - 150.0, -ds, 0.0)
    v_cd.dim_v(1160.0, -ds - 520.0, -ds - 120.0, 950.0)
    v_cd.bar_callout(d6_pts[0][0], d6_pts[0][1], 1100.0, 220.0, "d6", "8-16 MANIFOLD", side="R")
    v_cd.bar_callout(d6a_pts[1][0], d6a_pts[1][1], 1350.0, -ds - 260.0, "d6a", "2-16 BOT", side="R")
    v_cd.bar_callout(905.0, -ds - 420.0, 1350.0, -ds - 480.0, "d7", "12@150 C-LOOP", side="R")
    v_cd.view_title(950.0, -ds - 820.0, "SECTION C-C (BETWEEN GIRDERS)", "(SCALE 1:28)", title_h_paper=2.15)

    # 3B. SECTION D-D (Along Girder CL, dy = -2150: ECG stem + dashed precast Girder outline + d6 8-dot + d7a C-hairpin 400 past ECG & 250 bottom leg!)
    dy_dd = -2150.0
    v_cd.poly([(0.0, dy_dd), (1950.0, dy_dd), (1950.0, dy_dd - ds), (950.0, dy_dd - ds), (950.0, dy_dd - ds - 540.0), (550.0, dy_dd - ds - 540.0), (550.0, dy_dd - ds - 150.0), (0.0, dy_dd - ds - 150.0)], closed=True, layer="CONC_CUT")
    # Dashed hidden precast Longitudinal Girder outline starting at x=250
    v_cd.poly([(250.0, dy_dd - ds - 540.0), (250.0, dy_dd - ds), (1950.0, dy_dd - ds)], closed=False, layer="CONC_HIDDEN")
    v_cd.rebar_poly([(50.0, dy_dd - c_dk), (1900.0, dy_dd - c_dk)])
    # d7a C-hairpin: 400mm past ECG w/ 45-deg slash, down left face, 250mm bottom leg!
    v_cd.rebar_poly([(1350.0, dy_dd - c_dk - 26.0), (50.0, dy_dd - c_dk - 26.0), (50.0, dy_dd - ds - 150.0 + c_dk), (300.0, dy_dd - ds - 150.0 + c_dk)], start_slash_45=True)
    for px, py in d6_pts:
        v_cd.rebar_dot(px, dy_dd + py, 14.0)
    v_cd.dim_h(950.0, 1350.0, dy_dd + 240.0, dy_dd)
    v_cd.bar_callout(50.0, dy_dd - 220.0, 1280.0, dy_dd - ds - 320.0, "d7a", "12@150 C-HAIRPIN", side="R")
    v_cd.view_title(950.0, dy_dd - ds - 800.0, "SECTION D-D (ALONG GIRDER CL)", "(SCALE 1:28)", title_h_paper=2.15)

    # 3C. SECTION E-E (NEW SEPARATE VIEW — Outer Cantilever Wing, dy = -4300: Sloped thickened soffit, NO ECG stem, d4a CRANKED BAR 750 past knee!)
    dy_ee = -4300.0
    v_cd.poly([(0.0, dy_ee), (1950.0, dy_ee), (1950.0, dy_ee - ds), (950.0, dy_ee - ds), (550.0, dy_ee - ds - 150.0), (0.0, dy_ee - ds - 150.0)], closed=True, layer="CONC_CUT")
    v_cd.rebar_poly([(50.0, dy_ee - c_dk), (1900.0, dy_ee - c_dk)])
    # d4a CRANKED BAR: 200mm left leg -> overhang soffit -> cranks UP along taper -> 750mm past knee w/ 45-deg slash!
    v_cd.rebar_poly([
        (50.0, dy_ee - c_dk - 70.0), (50.0, dy_ee - ds - 150.0 + c_dk),
        (550.0, dy_ee - ds - 150.0 + c_dk), (950.0, dy_ee - ds + c_dk), (1700.0, dy_ee - ds + c_dk),
    ], end_slash_45=True)
    for px, py in d6_pts:
        v_cd.rebar_dot(px, dy_ee + py, 14.0)
    for px, py in d6a_pts:
        v_cd.rebar_dot(px, dy_ee + py, 14.0)
    v_cd.dim_h(950.0, 1700.0, dy_ee - ds - 260.0, dy_ee - ds)
    v_cd.bar_callout(760.0, dy_ee - ds - 75.0, 1300.0, dy_ee - ds - 480.0, "d4a", "10@150 CRANKED", side="R")
    v_cd.view_title(950.0, dy_ee - ds - 780.0, "SECTION E-E (CANTILEVER WING)", "(SCALE 1:28)", title_h_paper=2.15)

    # =========================================================================
    # VIEW 4: TOP HALF PLAN & BOTTOM HALF PLAN (3 Hidden Girders, All 5 Cuts A-A..E-E, 7 End Zones, 1:95)
    # =========================================================================
    v_pl = sheet.add_viewport(
        "Top_Half_Plan_And_Bottom_Half_Plan_Deck_Slab",
        origin_paper_mm=(30.0, 152.0),
        view_scale=95.0,
        crop_box_paper_mm=(12.0, 46.0, 558.0, 272.0),
    )

    def _draw_plan_bg(ox: float) -> None:
        v_pl.rect(ox, -0.5 * W, L_half, W, layer="CONC_CUT")
        # Crash barrier inner edges + ALL 3 hidden PSC I-girders + End & Mid Cross Girders!
        for sgn in (-1.0, 1.0):
            v_pl.seg(ox, sgn * 0.5 * CW, ox + L_half, sgn * 0.5 * CW, layer="CONC_FINE")
        for gy in g_xs:
            v_pl.seg(ox + 250.0, gy - 0.5 * tf_w, ox + L_half, gy - 0.5 * tf_w, layer="CONC_HIDDEN")
            v_pl.seg(ox + 250.0, gy + 0.5 * tf_w, ox + L_half, gy + 0.5 * tf_w, layer="CONC_HIDDEN")
        v_pl.rect(ox + 530.0, g_xs[0], 400.0, g_xs[-1] - g_xs[0], layer="CONC_HIDDEN")
        v_pl.rect(ox + L_half - 150.0, g_xs[0], 150.0, g_xs[-1] - g_xs[0], layer="CONC_HIDDEN")
        v_pl.centerline(ox + L_half, -0.5 * W - 650.0, ox + L_half, 0.5 * W + 920.0)
        # C/L OF SYMMETRY twin-flag
        v_pl.seg(ox + L_half - 180.0, 0.5 * W + 820.0, ox + L_half + 180.0, 0.5 * W + 820.0, layer="CONC_CUT")
        v_pl.seg(ox + L_half - 180.0, 0.5 * W + 680.0, ox + L_half + 180.0, 0.5 * W + 680.0, layer="CONC_CUT")
        v_pl.text(ox + L_half, 0.5 * W + 1020.0, "C/L OF SYMMETRY", h_paper=1.75, layer="TEXT_BOLD", align="BC")

    # 4A. TOP HALF PLAN (x = 0 .. L_half)
    _draw_plan_bg(0.0)
    # Section cut flags A-A..E-E on Top Half Plan
    v_pl.section_cut_arrow(3800.0, 1400.0, "A", dir_dx=0.0, dir_dy=1.0)
    v_pl.section_cut_arrow(12500.0, 0.5 * W + 750.0, "B", dir_dx=1.0, dir_dy=0.0)
    v_pl.section_cut_arrow(12500.0, -0.5 * W - 750.0, "B", dir_dx=1.0, dir_dy=0.0)
    v_pl.section_cut_arrow(1200.0, 1500.0, "C", dir_dx=0.0, dir_dy=1.0)
    v_pl.section_cut_arrow(1200.0, 0.0, "D", dir_dx=0.0, dir_dy=1.0)
    v_pl.section_cut_arrow(1200.0, 0.5 * W - 450.0, "E", dir_dx=0.0, dir_dy=1.0)
    # Edge bars 4x(d5) top & bottom + 500mm edge U-bars (d8) + 4x(d6) left edge + d1/d2/d2a/d2b!
    v_pl.rebar_poly([(4200.0, -0.5 * W + c_dk), (4200.0, 0.5 * W - c_dk)])  # d1
    v_pl.rebar_poly([(245.0, 1800.0), (L_half, 1800.0)])  # d2
    v_pl.rebar_poly([(245.0, 1050.0), (z_end_d2a, 1050.0)], end_slash_45=True)  # d2a
    v_pl.rebar_poly([(L_half - z_mid_d2b, -1200.0), (L_half, -1200.0)], start_slash_45=True)  # d2b
    v_pl.rebar_poly([(150.0, -0.5 * W + c_dk), (150.0, 0.5 * W - c_dk)])  # d6 left edge
    for sgn in (-1.0, 1.0):
        v_pl.rebar_poly([(150.0, sgn * (0.5 * W - 180.0)), (L_half, sgn * (0.5 * W - 180.0))])  # d5
        v_pl.rebar_poly([(8500.0, sgn * (0.5 * W - 500.0)), (8500.0, sgn * (0.5 * W - c_dk))])  # d8
    v_pl.range_arrow((245.0, 2900.0), (L_half, 2900.0), cross_pt=(4200.0, 2900.0), mark="d1", elbow_pt=(4200.0, 0.5 * W + 650.0), side="R", jump_pts=[(11500.0, 2900.0)])
    v_pl.range_arrow((11500.0, -0.5 * W + 450.0), (11500.0, 0.5 * W - 450.0), cross_pt=(11500.0, 1800.0), mark="d2", elbow_pt=(13200.0, 0.5 * W + 650.0), side="R")
    v_pl.range_arrow((245.0, 0.5 * W + 380.0), (L_half, 0.5 * W + 380.0), cross_pt=(8500.0, 0.5 * W + 380.0), mark="d8", elbow_pt=(8500.0, 0.5 * W + 860.0), side="L")
    v_pl.dim_h(0.0, z_end_d2a, -0.5 * W - 650.0, -0.5 * W)
    v_pl.dim_h(L_half - z_mid_d2b, L_half, -0.5 * W - 650.0, -0.5 * W)
    v_pl.view_title(0.5 * L_half, -0.5 * W - 1550.0, "TOP HALF PLAN", "(SCALE 1:95)", title_h_paper=2.65)

    # 4B. BOTTOM HALF PLAN (dx_bp = L_half + 4800 — ALL 7 left-end longitudinal zones d4a/d7a/d7 + d6/d6a + d5a/d8/d3/d4!)
    dx_bp = L_half + 4800.0
    _draw_plan_bg(dx_bp)
    v_pl.rebar_poly([(dx_bp + 5200.0, -0.5 * W + c_dk), (dx_bp + 5200.0, 0.5 * W - c_dk)])  # d3
    v_pl.rebar_poly([(dx_bp + 950.0, -1500.0), (dx_bp + L_half, -1500.0)])  # d4
    # 7 Left-End Longitudinal Zones: (d4a) top/bot wings, (d7a) over G1/G2/G3, (d7) in Bays 1 & 2!
    for y_z, m_z, l_z in [
        (0.5 * W - 650.0, "d4a", 1700.0),
        (g_xs[2], "d7a", 1350.0),
        (0.5 * (g_xs[1] + g_xs[2]), "d7", 950.0),
        (g_xs[1], "d7a", 1350.0),
        (0.5 * (g_xs[0] + g_xs[1]), "d7", 950.0),
        (g_xs[0], "d7a", 1350.0),
        (-0.5 * W + 650.0, "d4a", 1700.0),
    ]:
        v_pl.rebar_poly([(dx_bp + 80.0, y_z), (dx_bp + l_z, y_z)])
    v_pl.range_arrow((dx_bp + 150.0, 2600.0), (dx_bp + L_half, 2600.0), cross_pt=(dx_bp + 5200.0, 2600.0), mark="d3", elbow_pt=(dx_bp + 5200.0, 0.5 * W + 650.0), side="R", jump_pts=[(dx_bp + 12500.0, 2600.0)])
    v_pl.range_arrow((dx_bp + 12500.0, -0.5 * W + 450.0), (dx_bp + 12500.0, 0.5 * W - 450.0), cross_pt=(dx_bp + 12500.0, -1500.0), mark="d4", elbow_pt=(dx_bp + 14200.0, -0.5 * W - 650.0), side="R")
    v_pl.view_title(dx_bp + 0.5 * L_half, -0.5 * W - 1550.0, "BOTTOM HALF PLAN", "(SCALE 1:95)", title_h_paper=2.65)

    # =========================================================================
    # VIEW 5: 14-MARK VECTOR BBS (Ref-Exact Shapes!) + 5 COMPLETE NOTES + 3-TIER IRC:112 LAP DIAGRAM (Right Tower)
    # =========================================================================
    n_trans = int(math.ceil(L_deck / 100.0)) + 1
    n_long = int(math.ceil((W - 900.0) / 150.0)) + 1
    n_ej_150 = int(math.ceil(W / 150.0))
    n_edge_u = 2 * (int(math.ceil(L_deck / 200.0)) + 1)

    bbs_sup07 = [
        {"mark": "d1",  "dia": 12, "loc": "TOP TRANS @100", "nos": n_trans,    "shape": "u_down",          "dims": f"100+{int(W-90)}+100", "cut_len_mm": W + 110},
        {"mark": "d2",  "dia": 10, "loc": "TOP LONG @150",  "nos": n_long,     "shape": "u_down",          "dims": "12000 STOCK + LAP",    "cut_len_mm": 12000},
        {"mark": "d2a", "dia": 10, "loc": "TOP END ALT d2", "nos": 2 * n_long, "shape": "l_down_left",     "dims": f"200+{int(z_end_d2a)}", "cut_len_mm": z_end_d2a + 200},
        {"mark": "d2b", "dia": 10, "loc": "TOP MID ALT d2", "nos": n_long,     "shape": "l_down_left",     "dims": f"{int(2*z_mid_d2b)}+150", "cut_len_mm": 2 * z_mid_d2b + 150},
        {"mark": "d3",  "dia": 12, "loc": "BOT TRANS @100", "nos": n_trans,    "shape": "u_up",            "dims": f"100+{int(W-90)}+100", "cut_len_mm": W + 110},
        {"mark": "d4",  "dia": 10, "loc": "BOT LONG @150",  "nos": n_long,     "shape": "u_up",            "dims": "12000 STOCK + LAP",    "cut_len_mm": 12000},
        {"mark": "d4a", "dia": 10, "loc": "WING CRANK @150","nos": 2 * 16,     "shape": "cranked_left_leg","dims": "200+500+430+750",      "cut_len_mm": 1880},
        {"mark": "d5",  "dia": 16, "loc": "EDGE TOP 2x4",   "nos": 8,          "shape": "u_down",          "dims": "12000 STOCK + LAP",    "cut_len_mm": 12000},
        {"mark": "d5a", "dia": 16, "loc": "EDGE BOT 2x4",   "nos": 8,          "shape": "u_up",            "dims": "12000 STOCK + LAP",    "cut_len_mm": 12000},
        {"mark": "d6",  "dia": 16, "loc": "EJ MANIFOLD 8/E","nos": 16,         "shape": "u_down",          "dims": f"100+{int(W-90)}+100", "cut_len_mm": W + 110},
        {"mark": "d6a", "dia": 16, "loc": "EJ SEG BOT 10N", "nos": 10,         "shape": "d6a_seg",         "dims": "SEG BETWEEN GIRDERS",  "cut_len_mm": 2600},
        {"mark": "d7",  "dia": 12, "loc": "EJ C-LOOP @150", "nos": 2 * n_ej_150,"shape": "g_hook_d7",      "dims": "280+855+400",          "cut_len_mm": 1535},
        {"mark": "d7a", "dia": 12, "loc": "EJ GIRDER @150", "nos": 2 * 18,     "shape": "c_hairpin_d7a",   "dims": "1300+280+250",         "cut_len_mm": 1830},
        {"mark": "d8",  "dia": 12, "loc": "CANT EDGE @200", "nos": n_edge_u,   "shape": "hairpin_180",     "dims": f"500+{int(ds-90)}+500","cut_len_mm": 1000 + ds - 90},
    ]

    yb_bbs, _ = sheet.draw_vector_bbs_table(
        564.0,
        575.0,
        bbs_sup07,
        title="SCHEDULE OF DECK SLAB REINFORCEMENT (M40 / Fe-500D)",
        width_mm=262.0,
        row_h_mm=7.1,
        register_view_id="BBS_Schedule_Deck_Slab",
    )

    yb_n = sheet.draw_notes_block(
        564.0,
        yb_bbs - 4.5,
        [
            "ALL DIMENSIONS ARE IN mm. DO NOT COUNT BARS FROM VIEWS; FOLLOW WRITTEN SCHEDULE & SPACING.",
            "CONCRETE IN CAST-IN-SITU DECK SLAB = M40, CLEAR COVER = 45mm, REBAR = Fe-500D CONFORMING TO IS:1786 & IRC:112-2020.",
            "NOT MORE THAN 50% OF BARS SHALL BE LAPPED AT ANY CROSS SECTION; MIN. LAP LENGTH >= 60*DIA (IRC:112 CL. 15.2.5).",
            "TRANSVERSE DISTRIBUTION BARS IN LAP ZONES SHALL BE PROVIDED AT 2*St/3 AS PER IRC:112 CL. 15.2.2 DIAGRAM BELOW.",
            "CRASH BARRIER STARTER BARS & DRAINAGE SPOUT BLOCKOUTS SHALL BE POSITIONED PRIOR TO DECK CONCRETING.",
        ],
        max_chars=78,
        line_step_mm=3.35,
        h_txt=1.62,
    )
    draw_irc112_lap_zone_diagram(sheet, 564.0, yb_n - 2.5, width_mm=260.0)

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-PSC-SUP-07"
    tb["sheet_title"] = f"REINFORCEMENT DETAILS OF CAST-IN-SITU\nRCC DECK SLAB (PLANS, SECTIONS & BBS)\n(SPAN 1x{L_exp/1000.0:.1f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized PSC I-Girder Superstructure Sheet 07 (Deck Slab Reinforcement)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="07_PSC_IGirder_SUP_SH07_Deck_Slab_Reinf_Plans_Sections_LapDiagram_BBS")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_psc_igirder_sup_sh07(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
