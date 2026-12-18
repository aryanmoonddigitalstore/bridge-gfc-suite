# -*- coding: utf-8 -*-
"""Standardized Sheet Template: PSC I-Girder Bridge — Superstructure Sheet 08 (`K-293` / `K-295` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_psc_igirder_sup_sh08_end_cross_girder_reinf_jack_mesh_m2_web_dowels_bbs.py`
  - Bridge Type : Precast Post-Tensioned PSC I-Girder Bridge (`PSCI`)
  - Sheet Role  : Superstructure Sheet 08 of 10 — Cast-in-Situ End Cross-Girder Reinforcement (Full-Deck-Width Cambered `c1/c1a` w/ `300` Down-Hooks, `c2` Both Cantilevers, Shear-Key Strips, 2-Layer `c3/c3a` + `m2` Jack Mesh Dots, Asymmetric Section A-A w/ Stirrup Inside Deck & Thick HORIZONTAL `32Ø` Spacers, Symmetric Detail 2 `1000/2000` Both Sides + `c5a` Face Stirrups, Full `32.5|65x4|32.5` Mesh `m2`, 13-Mark BBS, 7 Notes & 3-Tier IRC:112 Lap Diagram)
  - Reference   : `08_RF_DETAILS_OF_END_CROSS_GIRDER` (`46/46` HD sub-crops audited, `K-299` 1-to-1 upgraded!)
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
from sheet_templates_lib.sht_psc_igirder_sup_sh07_deck_slab_reinf_plans_sections_lap_diagram_bbs import (
    draw_irc112_lap_zone_diagram,
)


def build_psc_igirder_sup_sh08(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "08_PSC_IGirder_SUP_SH08_End_Cross_Girder_Reinf_WebDowels_JackMesh_BBS",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized PSC I-Girder Superstructure Sheet 08 (End Cross-Girder Reinforcement)."""
    P = _deep_merge(DEFAULT_PARAMS, params)
    spans = [float(s) for s in (P.get("spans_exp_mm") or [45000.0])]
    L_exp = spans[0]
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
    eb_w = float(gp["end_block_w"])
    tf_w, tf_h = float(gp["top_fl_w"]), float(gp["top_fl_h"])
    xg_t = 400.0
    h_xg = d_gir - 250.0
    c_xg = 45.0

    sheet = ConsultantSheet(sheet_id="PSC_IGIRDER_SUP_SH08", paper="A1", base_scale=40.0)

    # =========================================================================
    # VIEW 1: ELEVATION SHOWING REINF. IN END CROSS GIRDER (Top-Left, 1:42)
    # =========================================================================
    v_el = sheet.add_viewport(
        "Elevation_End_Cross_Girder_Reinforcement",
        origin_paper_mm=(152.0, 502.0),
        view_scale=42.0,
        crop_box_paper_mm=(12.0, 354.0, 344.0, 582.0),
    )
    def _yr(x: float) -> float:
        return -camber * min(abs(x), 0.5 * CW)

    ye = _yr(0.5 * CW)
    # Cambered deck slab + wearing coat + NJ crash barriers
    v_el.poly([(-0.5 * W, ye - ds), (0.0, -ds), (0.5 * W, ye - ds), (0.5 * W, ye), (0.0, 0.0), (-0.5 * W, ye)], closed=True, layer="CONC_CUT")
    v_el.poly([(-0.5 * CW, ye + wc), (0.0, wc), (0.5 * CW, ye + wc)], closed=False, layer="CONC_FINE")
    for sgn in (-1.0, 1.0):
        xo, xi = sgn * 0.5 * W, sgn * 0.5 * CW
        v_el.poly([(xo, ye), (xi, ye), (xi + sgn * 160.0, ye + cb_h), (xo, ye + cb_h)], closed=True, layer="CONC_FINE")

    g_xs = [-0.5 * (nG - 1) * sp_g + i * sp_g for i in range(nG)]
    for gx in g_xs:
        yt = _yr(gx) - ds
        yb = yt - d_gir
        # K-300: Clean unhatched precast girder silhouettes + dashed shear-key interface lines ONLY (ZERO concrete hatching in rebar views!)
        gb_poly = [(gx - 0.5 * eb_w, yb), (gx + 0.5 * eb_w, yb), (gx + 0.5 * eb_w, yt - tf_h), (gx + 0.5 * tf_w, yt - tf_h), (gx + 0.5 * tf_w, yt), (gx - 0.5 * tf_w, yt), (gx - 0.5 * tf_w, yt - tf_h), (gx - 0.5 * eb_w, yt - tf_h)]
        v_el.poly(gb_poly, closed=True, layer="CONC_EDGE")
        for sgn_f in (-1.0, 1.0):
            xf_k = gx + sgn_f * 0.5 * eb_w
            v_el.seg(xf_k, yb + 250.0, xf_k, yt - tf_h, layer="CONC_HIDDEN")

    y_xg_bot = -ds - d_gir + 250.0
    x_xg_l = g_xs[0] - 0.5 * eb_w
    x_xg_r = g_xs[-1] + 0.5 * eb_w
    v_el.seg(x_xg_l, y_xg_bot, x_xg_r, y_xg_bot, layer="CONC_CUT")

    # c1 & c1a across FULL DECK WIDTH `W` following 2.5% crown camber bending 90-deg DOWN 300mm at BOTH outer cantilever edges!
    v_el.rebar_poly([
        (-0.5 * W + c_xg, ye - c_xg - 300.0), (-0.5 * W + c_xg, ye - c_xg),
        (0.0, -c_xg), (0.5 * W - c_xg, ye - c_xg), (0.5 * W - c_xg, ye - c_xg - 300.0),
    ])
    v_el.rebar_poly([
        (-0.5 * W + c_xg + 35.0, ye - c_xg - 340.0), (-0.5 * W + c_xg + 35.0, ye - c_xg - 60.0),
        (0.0, -c_xg - 60.0), (0.5 * W - c_xg - 35.0, ye - c_xg - 60.0), (0.5 * W - c_xg - 35.0, ye - c_xg - 340.0),
    ])
    # c2 on BOTH Left & Right cantilevers hooking 90-deg UP 300mm at outer edges & extending 500mm past outer girder inner faces!
    for sgn in (-1.0, 1.0):
        xo_c2 = sgn * (0.5 * W - c_xg - 20.0)
        xi_c2 = sgn * (abs(g_xs[0]) - 0.5 * eb_w - 500.0)
        v_el.rebar_poly([(xo_c2, ye - ds + c_xg + 300.0), (xo_c2, ye - ds + c_xg), (xi_c2, _yr(xi_c2) - ds + c_xg)])
    # c3 (2 parallel bottom layers hooking 90-deg UP 500mm inside BOTH outer girders) & c3a (2 straight layers through central girder)
    for dy_l in (0.0, 56.0):
        v_el.rebar_poly([(g_xs[0] - 0.5 * eb_w + c_xg, y_xg_bot + c_xg + 500.0), (g_xs[0] - 0.5 * eb_w + c_xg, y_xg_bot + c_xg + dy_l), (g_xs[0] + 0.5 * eb_w + 2000.0, y_xg_bot + c_xg + dy_l)])
        v_el.rebar_poly([(g_xs[-1] + 0.5 * eb_w - c_xg, y_xg_bot + c_xg + 500.0), (g_xs[-1] + 0.5 * eb_w - c_xg, y_xg_bot + c_xg + dy_l), (g_xs[-1] - 0.5 * eb_w - 2000.0, y_xg_bot + c_xg + dy_l)])
        v_el.rebar_poly([(-0.5 * eb_w - 2000.0, y_xg_bot + c_xg + dy_l + 24.0), (0.5 * eb_w + 2000.0, y_xg_bot + c_xg + dy_l + 24.0)])

    # Side-face staggered lap tiers + 6 vertical range arrows inside girder webs + horizontal bay dims!
    for ky_sf in range(1, 5):
        ysf = y_xg_bot + c_xg + ky_sf * (h_xg - 2.0 * c_xg) / 5.0
        v_el.rebar_poly([(x_xg_l + c_xg, ysf), (x_xg_r - c_xg, ysf)], dashed=(ky_sf % 2 == 0))
    for gi, gx in enumerate(g_xs):
        v_el.range_arrow((gx - 120.0, y_xg_bot + 260.0), (gx - 120.0, -ds - 260.0), cross_pt=(gx - 120.0, -ds - 0.5 * h_xg))
        v_el.range_arrow((gx + 120.0, y_xg_bot + 260.0), (gx + 120.0, -ds - 260.0), cross_pt=(gx + 120.0, -ds - 0.5 * h_xg))

    # Stirrups in BOTH clear bays + Hydraulic Jacking Arrows + 2-Layer m2 Jack Mesh Dots + Jack Centerlines!
    for bi in range(len(g_xs) - 1):
        xl_b = g_xs[bi] + 0.5 * eb_w + 80.0
        xr_b = g_xs[bi + 1] - 0.5 * eb_w - 80.0
        xm_b = 0.5 * (xl_b + xr_b)
        v_el.rebar_poly([(xm_b, y_xg_bot + c_xg), (xm_b, -c_xg)], layer="REBAR_STIR")
        v_el.range_arrow((xl_b, -ds - 0.35 * h_xg), (xr_b, -ds - 0.35 * h_xg), cross_pt=(xm_b, -ds - 0.35 * h_xg), mark="c5", elbow_pt=(xm_b, 480.0) if bi == 0 else (xm_b, 380.0), side="L" if bi == 0 else "R")
        # 2-Layer m2 Jack Mesh Dots above jack arrow + jack centerline
        v_el.centerline(xm_b, y_xg_bot - 640.0, xm_b, y_xg_bot + 360.0)
        v_el.rebar_dot_row(xm_b - 160.0, y_xg_bot + 35.0, xm_b + 160.0, y_xg_bot + 35.0, 5, 11.0)
        v_el.rebar_dot_row(xm_b - 160.0, y_xg_bot + 110.0, xm_b + 160.0, y_xg_bot + 110.0, 5, 11.0)
        v_el.filled_poly([(xm_b, y_xg_bot), (xm_b - 75.0, y_xg_bot - 260.0), (xm_b - 26.0, y_xg_bot - 260.0), (xm_b - 26.0, y_xg_bot - 520.0), (xm_b + 26.0, y_xg_bot - 520.0), (xm_b + 26.0, y_xg_bot - 260.0), (xm_b + 75.0, y_xg_bot - 260.0)])

    # Rounded Detail boxes "1" (left outer girder) & "2" (center girder) + Bold Section A-A cut flags (looking LEFT)!
    v_el.rect(g_xs[0] - 580.0, y_xg_bot - 140.0, 1380.0, d_gir + 120.0, layer="CONC_HIDDEN")
    v_el.text(g_xs[0] - 520.0, -ds - 200.0, 'DETAIL "1"', h_paper=1.65, layer="TEXT_BOLD", align="BL")
    v_el.rect(-620.0, y_xg_bot - 140.0, 1240.0, d_gir + 120.0, layer="CONC_HIDDEN")
    v_el.text(-560.0, -ds - 200.0, 'DETAIL "2"', h_paper=1.65, layer="TEXT_BOLD", align="BL")
    v_el.section_cut_arrow(1500.0, 460.0, "A", dir_dx=-1.0, dir_dy=0.0)
    v_el.section_cut_arrow(1500.0, y_xg_bot - 480.0, "A", dir_dx=-1.0, dir_dy=0.0)

    # Clean non-colliding callouts (c1/c1a well separated, c2 both cantilevers, c3 outer, c3a center!)
    v_el.bar_callout(-450.0, -c_xg, -700.0, 860.0, "c1", "4-32 TOP L1", side="L")
    v_el.bar_callout(650.0, -c_xg - 60.0, 1200.0, 860.0, "c1a", "4-25 TOP L2", side="R")
    v_el.bar_callout(-0.5 * W + 450.0, ye - ds + c_xg, -0.5 * W - 260.0, ye - ds - 380.0, "c2", "4-25 CANT", side="L")
    v_el.bar_callout(0.5 * W - 450.0, ye - ds + c_xg, 0.5 * W + 260.0, ye - ds - 380.0, "c2", "4-25 CANT", side="R")
    v_el.bar_callout(g_xs[0], y_xg_bot + c_xg, g_xs[0] - 420.0, y_xg_bot - 660.0, "c3", "2x3-20 BOT", side="L")
    v_el.bar_callout(0.0, y_xg_bot + c_xg + 56.0, 320.0, y_xg_bot - 660.0, "c3a", "2x3-20 CTR", side="R")
    v_el.view_title(0.0, y_xg_bot - 1220.0, "ELEVATION OF END CROSS GIRDER REINF.", "(SCALE 1:42)", title_h_paper=2.55)

    # =========================================================================
    # VIEW 2: ASYMMETRIC SECTION A-A (Stirrup `c5` Extended UP Into Deck Slab + Thick HORIZONTAL `32Ø` Spacers!, 1:25)
    # =========================================================================
    v_sa = sheet.add_viewport(
        "Section_A_A_End_Cross_Girder",
        origin_paper_mm=(446.0, 496.0),
        view_scale=25.0,
        crop_box_paper_mm=(344.0, 354.0, 558.0, 582.0),
    )
    # Asymmetric end-diaphragm profile: left thickened overhang (`x = -750..-200`) + right normal slab (`+200..+750`) w/ jagged break!
    v_sa.poly([
        (-750.0, 0.0), (750.0, 0.0), (750.0, -ds), (0.5 * xg_t, -ds),
        (0.5 * xg_t, -ds - h_xg), (-0.5 * xg_t, -ds - h_xg),
        (-0.5 * xg_t, -ds - 150.0), (-750.0, -ds - 150.0),
    ], closed=True, layer="CONC_CUT")
    v_sa.zig_zag_break(750.0, -ds - 80.0, 750.0, 80.0)
    # Dashed DECK SLAB REINFORCEMENT inside deck slab
    v_sa.rebar_poly([(-700.0, -c_xg), (720.0, -c_xg)], dashed=True)
    v_sa.rebar_poly([(-700.0, -ds + c_xg), (720.0, -ds + c_xg)], dashed=True)
    # CLOSED STIRRUP `c5` EXTENDED ALL THE WAY UP INTO DECK SLAB (`y = -ds-h_xg+c_xg .. -c_xg`)!
    v_sa.rebar_stirrup_135(-0.5 * xg_t + c_xg, -ds - h_xg + c_xg, xg_t - 2.0 * c_xg, h_xg + ds - 2.0 * c_xg)
    # Top c1/c1a INSIDE DECK SLAB separated by THICK HORIZONTAL `32Ø` SPACER BAR (NOT a round dot!)
    v_sa.rebar_dot_row(-0.5 * xg_t + c_xg + 24.0, -c_xg - 24.0, 0.5 * xg_t - c_xg - 24.0, -c_xg - 24.0, 4, 32.0)
    v_sa.rebar_poly([(-0.5 * xg_t + c_xg + 12.0, -c_xg - 58.0), (0.5 * xg_t - c_xg - 12.0, -c_xg - 58.0)], layer="REBAR_MAIN")  # Horizontal 32Ø spacer!
    v_sa.rebar_dot_row(-0.5 * xg_t + c_xg + 24.0, -c_xg - 92.0, 0.5 * xg_t - c_xg - 24.0, -c_xg - 92.0, 4, 25.0)
    # Bottom c3/c3a separated by THICK HORIZONTAL `32Ø` SPACER BAR!
    v_sa.rebar_dot_row(-0.5 * xg_t + c_xg + 22.0, -ds - h_xg + c_xg + 22.0, 0.5 * xg_t - c_xg - 22.0, -ds - h_xg + c_xg + 22.0, 3, 20.0)
    v_sa.rebar_poly([(-0.5 * xg_t + c_xg + 12.0, -ds - h_xg + c_xg + 56.0), (0.5 * xg_t - c_xg - 12.0, -ds - h_xg + c_xg + 56.0)], layer="REBAR_MAIN")
    v_sa.rebar_dot_row(-0.5 * xg_t + c_xg + 22.0, -ds - h_xg + c_xg + 90.0, 0.5 * xg_t - c_xg - 22.0, -ds - h_xg + c_xg + 90.0, 3, 20.0)
    # Side-face dots + 180-deg hooked `c6` link w/ vertical range arrow!
    sf_l = v_sa.rebar_dot_row(-0.5 * xg_t + c_xg + 18.0, -ds - h_xg + 360.0, -0.5 * xg_t + c_xg + 18.0, -ds - 360.0, 8, 12.0)
    v_sa.rebar_dot_row(0.5 * xg_t - c_xg - 18.0, -ds - h_xg + 360.0, 0.5 * xg_t - c_xg - 18.0, -ds - 360.0, 8, 12.0)
    yc6 = sf_l[3][1]
    v_sa.rebar_poly([
        (-0.5 * xg_t + c_xg + 42.0, yc6 + 32.0), (-0.5 * xg_t + c_xg, yc6 + 32.0),
        (-0.5 * xg_t + c_xg, yc6), (0.5 * xg_t - c_xg, yc6),
        (0.5 * xg_t - c_xg, yc6 - 32.0), (0.5 * xg_t - c_xg - 42.0, yc6 - 32.0),
    ], layer="REBAR_STIR")
    v_sa.range_arrow((0.0, -ds - h_xg + 360.0), (0.0, -ds - 360.0), cross_pt=(0.0, yc6), mark="c6", desc="10@300 LINKS", elbow_pt=(-0.5 * xg_t - 380.0, yc6), side="L")
    v_sa.bar_callout(0.5 * xg_t - c_xg - 18.0, sf_l[4][1], 0.5 * xg_t + 360.0, sf_l[4][1], "c4", "(c4)/(c4a)+(c4b) B/F", side="R")
    v_sa.dim_h(-0.5 * xg_t, 0.5 * xg_t, -ds - h_xg - 240.0, -ds - h_xg)
    v_sa.bar_callout(-0.5 * xg_t + c_xg, -ds - 0.65 * h_xg, -0.5 * xg_t - 340.0, -ds - 0.65 * h_xg, "c5", "2L-12@125", side="L")
    v_sa.leader(0.5 * xg_t - c_xg - 20.0, -c_xg - 58.0, 0.5 * xg_t + 340.0, 220.0, ["32 DIA SPACER BAR", "SPACING @1000 C/C"], side="R")
    v_sa.leader(-520.0, -c_xg, -780.0, 220.0, ["DECK SLAB", "REINFORCEMENT"], side="L")
    v_sa.view_title(0.0, -ds - h_xg - 580.0, "SECTION A-A", "(SCALE 1:25)", title_h_paper=2.55)

    # =========================================================================
    # VIEW 3: DETAILS "1" & "2" (SYMMETRIC 1000/2000 + c3a + BOTH Face Stirrups c5a!, 1:30)
    # =========================================================================
    v_dw = sheet.add_viewport(
        "Details_1_2_Web_Dowel_Splices",
        origin_paper_mm=(68.0, 272.0),
        view_scale=30.0,
        crop_box_paper_mm=(12.0, 158.0, 558.0, 350.0),
    )
    # Detail "1" (Outer Girder: clean unhatched rebar view per K-300!)
    eb1 = [(-450.0, -2300.0), (450.0, -2300.0), (450.0, 0.0), (-450.0, 0.0)]
    v_dw.poly(eb1, closed=True, layer="CONC_EDGE")
    v_dw.rebar_poly([(-650.0, -90.0), (950.0, -90.0)])  # c2 (`500` past inner face)
    v_dw.rebar_poly([(-390.0, -350.0), (-390.0, -750.0), (2450.0, -750.0)])  # c4 (2000 proj)
    v_dw.rebar_poly([(-340.0, -800.0), (-340.0, -1200.0), (1450.0, -1200.0)])  # c4a (1000 proj)
    v_dw.rebar_dot(-390.0, -750.0, 18.0)
    v_dw.rebar_dot(-340.0, -1200.0, 18.0)
    for dy_3 in (0.0, 60.0):
        v_dw.rebar_poly([(-390.0, -1650.0), (-390.0, -2150.0 + dy_3), (2450.0, -2150.0 + dy_3)])  # c3 2-layer bottom!
    for x_st in (-520.0, 520.0):
        v_dw.rebar_poly([(x_st, -2200.0), (x_st, -90.0)], layer="REBAR_STIR")  # BOTH left & right c5a face stirrups!
    v_dw.dim_h(450.0, 950.0, 140.0, 0.0)
    v_dw.dim_h(450.0, 1450.0, -1420.0, -1200.0)
    v_dw.dim_h(450.0, 2450.0, -540.0, -750.0)
    v_dw.bar_callout(1800.0, -750.0, 2150.0, -220.0, "c4", "12@200 (2000)", side="R")
    v_dw.bar_callout(1100.0, -1200.0, 1500.0, -1680.0, "c4a", "12@200 (1000)", side="R")
    v_dw.bar_callout(520.0, -1860.0, 950.0, -1920.0, "c5a", "2L-12 FACE STIR", side="R")
    v_dw.view_title(850.0, -2680.0, 'DETAIL "1" (OUTER GIRDER)', "(SCALE 1:30)", title_h_paper=2.35)

    # Detail "2" (SYMMETRIC Central Girder: clean unhatched rebar view per K-300!)
    dx2 = 7200.0
    eb2 = [(dx2 - 450.0, -2300.0), (dx2 + 450.0, -2300.0), (dx2 + 450.0, 0.0), (dx2 - 450.0, 0.0)]
    v_dw.poly(eb2, closed=True, layer="CONC_EDGE")
    v_dw.rebar_poly([(dx2 - 1450.0, -720.0), (dx2 + 1450.0, -720.0)])  # c4c SYMMETRIC 1000 L / 1000 R!
    v_dw.rebar_poly([(dx2 - 2450.0, -1220.0), (dx2 + 2450.0, -1220.0)])  # c4b SYMMETRIC 2000 L / 2000 R!
    for dy_3 in (0.0, 60.0):
        v_dw.rebar_poly([(dx2 - 2450.0, -2150.0 + dy_3), (dx2 + 2450.0, -2150.0 + dy_3)])  # c3a 2-layer SYMMETRIC 2000 L / 2000 R!
    for x_st in (dx2 - 520.0, dx2 + 520.0):
        v_dw.rebar_poly([(x_st, -2200.0), (x_st, -90.0)], layer="REBAR_STIR")
    v_dw.dim_h(dx2 - 1450.0, dx2 - 450.0, -480.0, -720.0)
    v_dw.dim_h(dx2 + 450.0, dx2 + 1450.0, -480.0, -720.0)
    v_dw.dim_h(dx2 - 2450.0, dx2 - 450.0, -1520.0, -1220.0)
    v_dw.dim_h(dx2 + 450.0, dx2 + 2450.0, -1520.0, -1220.0)
    v_dw.bar_callout(dx2 + 1100.0, -720.0, dx2 + 1500.0, -180.0, "c4c", "12@200 (1000 EACH)", side="R")
    v_dw.bar_callout(dx2 + 1850.0, -1220.0, dx2 + 2150.0, -1620.0, "c4b", "12@200 (2000 EACH)", side="R")
    v_dw.view_title(dx2, -2680.0, 'DETAIL "2" (CENTRAL GIRDER)', "(SCALE 1:30)", title_h_paper=2.35)

    # =========================================================================
    # VIEW 4: DETAIL OF 8Ø JACK MESH 'm2' (`325x325`, Complete `32.5 | 65x4 | 32.5` Pitch Chains!, 1:10)
    # =========================================================================
    v_m2 = sheet.add_viewport(
        "Detail_8Dia_Jack_Mesh_m2",
        origin_paper_mm=(78.0, 96.0),
        view_scale=10.0,
        crop_box_paper_mm=(14.0, 46.0, 260.0, 156.0),
    )
    v_m2.rect(0.0, 0.0, 325.0, 325.0, layer="CONC_FINE")
    v_m2.serpentine_mesh(0.0, 0.0, 325.0, 325.0, pitch=65.0, edge=32.5, two_way=True)
    # Complete top & left inner pitch chains: `32.5 | 65 | 65 | 65 | 65 | 32.5` inside `325`!
    m2_pts = [0.0, 32.5, 97.5, 162.5, 227.5, 292.5, 325.0]
    for im in range(len(m2_pts) - 1):
        v_m2.dim_h(m2_pts[im], m2_pts[im + 1], 375.0, 325.0)
        v_m2.dim_v(-75.0, m2_pts[im], m2_pts[im + 1], 0.0)
    v_m2.dim_h(0.0, 325.0, 465.0, 325.0)
    v_m2.dim_v(-155.0, 0.0, 325.0, 0.0)
    v_m2.bar_callout(325.0, 162.5, 430.0, 162.5, "m2", "8 DIA MS S250 MESH 'm2'\n325x325 @ 65 (2 LAYERS @ 20 & 100mm)", side="R")
    v_m2.view_title(162.5, -145.0, "DETAIL OF 8 DIA MESH 'm2' AT JACK", "(SCALE 1:10 - 2 LAYERS)", title_h_paper=2.15)

    # =========================================================================
    # VIEW 5: 13-MARK VECTOR BBS (Ref-Exact Lengths & Shapes!) + 7 COMPLETE NOTES + 3-TIER LAP DIAGRAM (Right Tower)
    # =========================================================================
    n_sf_rows = int(math.ceil((h_xg - 300.0) / 200.0))
    n_stir_bay = (nG - 1) * int(math.ceil((sp_g - eb_w) / 125.0))

    bbs_sup08 = [
        {"mark": "c1",  "dia": 32, "loc": "TOP L1 4 NOS",  "nos": 8,  "shape": "u_down",          "dims": f"300+{int(W-90)}+300",  "cut_len_mm": W + 510},
        {"mark": "c1a", "dia": 25, "loc": "TOP L2 4 NOS",  "nos": 8,  "shape": "u_down",          "dims": f"300+{int(W-150)}+300", "cut_len_mm": W + 450},
        {"mark": "c2",  "dia": 25, "loc": "CANT DOWEL 4N", "nos": 16, "shape": "l_up",            "dims": "300+2350",              "cut_len_mm": 2650},
        {"mark": "c3",  "dia": 20, "loc": "BOT L1 2x3 N",  "nos": 12, "shape": "l_up",            "dims": f"500+{int(eb_w+2000)}", "cut_len_mm": eb_w + 2500},
        {"mark": "c3a", "dia": 20, "loc": "BOT CTR 2x3 N", "nos": 12, "shape": "straight",        "dims": f"{int(eb_w+4000)}",     "cut_len_mm": eb_w + 4000},
        {"mark": "c4",  "dia": 12, "loc": "SIDE @200 2.0m","nos": 4 * n_sf_rows, "shape": "l_up", "dims": f"300+{int(eb_w+2000)}", "cut_len_mm": eb_w + 2300},
        {"mark": "c4a", "dia": 12, "loc": "SIDE @200 1.0m","nos": 4 * n_sf_rows, "shape": "l_up", "dims": f"300+{int(eb_w+1000)}", "cut_len_mm": eb_w + 1300},
        {"mark": "c4b", "dia": 12, "loc": "CTR @200 2+2m", "nos": 2 * n_sf_rows, "shape": "straight", "dims": f"{int(4000+eb_w)}", "cut_len_mm": 4000 + eb_w},
        {"mark": "c4c", "dia": 12, "loc": "CTR @200 1+1m", "nos": 2 * n_sf_rows, "shape": "straight", "dims": f"{int(2000+eb_w)}", "cut_len_mm": 2000 + eb_w},
        {"mark": "c5",  "dia": 12, "loc": "2L STIR @125",  "nos": 2 * n_stir_bay, "shape": "stirrup_vertical", "dims": f"{int(xg_t-90)}x{int(h_xg+ds-90)}", "cut_len_mm": 2 * (xg_t + h_xg + ds) - 120},
        {"mark": "c5a", "dia": 12, "loc": "FACE STIR 4x2", "nos": 16, "shape": "stirrup_vertical","dims": f"{int(xg_t-90)}x{int(h_xg+ds-90)}", "cut_len_mm": 2 * (xg_t + h_xg + ds) - 120},
        {"mark": "c6",  "dia": 10, "loc": "LINKS @300 STG","nos": 96, "shape": "link_180_both",   "dims": f"110+{int(xg_t-90)}+110", "cut_len_mm": xg_t + 130},
        {"mark": "m2",  "dia": 8,  "loc": "JACK MESH 2-LY","nos": 16, "shape": "serpentine_mesh", "dims": "325x325 @ 65 (2-WAY)",  "cut_len_mm": 3510},
    ]

    yb_bbs, _ = sheet.draw_vector_bbs_table(
        564.0,
        575.0,
        bbs_sup08,
        title="SCHEDULE OF END CROSS GIRDER REINFORCEMENT (2 ENDS)",
        width_mm=262.0,
        row_h_mm=7.1,
        register_view_id="BBS_Schedule_End_Cross_Girder",
    )

    yb_n = sheet.draw_notes_block(
        564.0,
        yb_bbs - 4.5,
        [
            "ALL DIMENSIONS ARE IN mm. DO NOT COUNT BARS FROM VIEWS; FOLLOW WRITTEN SCHEDULE & SPACING.",
            "CONCRETE IN CAST-IN-SITU END CROSS GIRDER = M40, CLEAR COVER = 45mm, MAIN REBAR = Fe-500D (IS:1786).",
            "DOWEL BARS c3, c3a, c4, c4a, c4b, c4c SHALL BE LEFT PROJECTING (1000 / 2000mm STAGGERED) DURING GIRDER CASTING.",
            "8mm DIA MILD STEEL (GRADE MS S250 PER IS:432) MESH 'm2' SHALL BE PROVIDED AT ALL JACK LOCATIONS IN 2 LAYERS AT 20mm & 100mm.",
            "32mm DIA HORIZONTAL SPACER BARS @ 1000 C/C SHALL SEPARATE TWO-LAYER TOP (c1/c1a) AND BOTTOM (c3/c3a) REINFORCEMENT.",
            "NOT MORE THAN 50% OF BARS SHALL BE LAPPED AT ANY SECTION; MIN. LAP LENGTH >= 60*DIA (IRC:112 CL. 15.2.5).",
            "TRANSVERSE DISTRIBUTION REINFORCEMENT IN LAP ZONES SHALL CONFORM TO IRC:112 CL. 15.2.2 DIAGRAM BELOW.",
        ],
        max_chars=78,
        line_step_mm=3.25,
        h_txt=1.55,
    )
    draw_irc112_lap_zone_diagram(sheet, 564.0, yb_n - 2.0, width_mm=260.0)

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-PSC-SUP-08"
    tb["sheet_title"] = f"REINFORCEMENT DETAILS OF CAST-IN-SITU\nEND CROSS GIRDER & JACKING MESH 'm2'\n(SPAN 1x{L_exp/1000.0:.1f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized PSC I-Girder Superstructure Sheet 08 (End Cross Girder Reinf)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="08_PSC_IGirder_SUP_SH08_End_Cross_Girder_Reinf_WebDowels_JackMesh_BBS")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_psc_igirder_sup_sh08(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
