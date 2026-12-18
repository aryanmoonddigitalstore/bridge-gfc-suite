# -*- coding: utf-8 -*-
"""Standardized Sheet Template: PSC I-Girder Bridge — Superstructure Sheet 09 (`K-293` / `K-295` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_psc_igirder_sup_sh09_intermediate_cross_girder_reinf_web_dowels_bbs.py`
  - Bridge Type : Precast Post-Tensioned PSC I-Girder Bridge (`PSCI`)
  - Sheet Role  : Superstructure Sheet 09 of 10 — Cast-in-Situ Intermediate Cross-Girder Reinforcement (100% Canonical Reference `i1..i5` Semantics: `i1/i1a` Top `3-25Ø` Inside Deck, `i2..i2c` Cambered Bottom Dowels `1700`/`2000`, `i3..i3c` Side-Face Dowels `16Ø@250`, `i4` Full-Depth Closed Stirrups Into Deck, `i4a` Pocket Stirrups in Enlarged `1:25` Details "3" & Symmetric "4", `i5` `10Ø@300` C-Links, Thick Horizontal `32Ø` Spacers & 3-Tier IRC:112 Lap Diagram)
  - Reference   : `09_RF_DETAILS_OF_INTERMEDIATE_CROSS_GIRDER` (`37/37` HD sub-crops audited, `K-299` 1-to-1 upgraded!)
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


def build_psc_igirder_sup_sh09(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "09_PSC_IGirder_SUP_SH09_Intermediate_Cross_Girder_Reinf_WebDowels_BBS",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized PSC I-Girder Superstructure Sheet 09 (Intermediate Cross-Girder Reinforcement)."""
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
    camber = float(P["camber_pct"]) / 100.0
    gp = P["girder_profile"]
    bw = float(gp["web_w"])
    tf_w, tf_h = float(gp["top_fl_w"]), float(gp["top_fl_h"])
    bulb_w, bulb_h = float(gp.get("bulb_w", gp["bot_fl_w"])), float(gp.get("bulb_h", gp["bot_fl_h"]))
    splay_h = float(gp.get("splay_h", gp["bot_haunch_h"]))
    tf_splay = float(gp.get("top_splay_h", gp["top_haunch_h"]))

    xg_t = 300.0
    h_xg = d_gir - bulb_h  # Cross-girder soffit flush at top of bottom flange (`y = yb + bulb_h`)!
    c_xg = 45.0
    n_int_xg = max(1, int(P.get("n_int_xg", 1)))

    sheet = ConsultantSheet(sheet_id="PSC_IGIRDER_SUP_SH09", paper="A1", base_scale=40.0)

    # =========================================================================
    # VIEW 1: ELEVATION SHOWING REINF. IN INTERMEDIATE CROSS GIRDER (Top-Left, 1:42)
    # =========================================================================
    v_el = sheet.add_viewport(
        "Elevation_Intermediate_Cross_Girder_Reinforcement",
        origin_paper_mm=(152.0, 502.0),
        view_scale=42.0,
        crop_box_paper_mm=(12.0, 354.0, 344.0, 582.0),
    )
    def _yr(x: float) -> float:
        return -camber * min(abs(x), 0.5 * CW)

    ye = _yr(0.5 * CW)
    v_el.poly([(-0.5 * W, ye - ds), (0.0, -ds), (0.5 * W, ye - ds), (0.5 * W, ye), (0.0, 0.0), (-0.5 * W, ye)], closed=True, layer="CONC_CUT")
    for sgn in (-1.0, 1.0):
        xo, xi = sgn * 0.5 * W, sgn * 0.5 * CW
        v_el.poly([(xo, ye), (xi, ye), (xi + sgn * 160.0, ye + cb_h), (xo, ye + cb_h)], closed=True, layer="CONC_FINE")

    g_xs = [-0.5 * (nG - 1) * sp_g + i * sp_g for i in range(nG)]
    for gx in g_xs:
        yt = _yr(gx) - ds
        yb = yt - d_gir
        ig_poly = [
            (gx - 0.5 * bulb_w, yb), (gx + 0.5 * bulb_w, yb), (gx + 0.5 * bulb_w, yb + bulb_h),
            (gx + 0.5 * bw, yb + bulb_h + splay_h), (gx + 0.5 * bw, yt - tf_h - tf_splay),
            (gx + 0.5 * tf_w, yt - tf_h), (gx + 0.5 * tf_w, yt), (gx - 0.5 * tf_w, yt),
            (gx - 0.5 * tf_w, yt - tf_h), (gx - 0.5 * bw, yt - tf_h - tf_splay),
            (gx - 0.5 * bw, yb + bulb_h + splay_h), (gx - 0.5 * bulb_w, yb + bulb_h),
        ]
        # K-300: Clean unhatched precast I-girder outline (ZERO concrete hatching in rebar views!)
        v_el.poly(ig_poly, closed=True, layer="CONC_EDGE")

    # Cambered 2.5% cross-girder soffit between adjacent girders!
    for bi in range(len(g_xs) - 1):
        y1 = _yr(g_xs[bi]) - ds - h_xg
        y2 = _yr(g_xs[bi + 1]) - ds - h_xg
        v_el.seg(g_xs[bi] + 0.5 * bulb_w, y1, g_xs[bi + 1] - 0.5 * bulb_w, y2, layer="CONC_CUT")

    # 1) TOP MAIN `i1` & `i1a` (`3-25Ø` each): FULL DECK WIDTH INSIDE DECK SLAB w/ `100mm` down-hooks at BOTH ends!
    v_el.rebar_poly([
        (-0.5 * W + c_xg, ye - c_xg - 100.0), (-0.5 * W + c_xg, ye - c_xg),
        (0.0, -c_xg), (0.5 * W - c_xg, ye - c_xg), (0.5 * W - c_xg, ye - c_xg - 100.0),
    ])
    v_el.rebar_poly([
        (-0.5 * W + c_xg + 35.0, ye - c_xg - 150.0), (-0.5 * W + c_xg + 35.0, ye - c_xg - 56.0),
        (0.0, -c_xg - 56.0), (0.5 * W - c_xg - 35.0, ye - c_xg - 56.0), (0.5 * W - c_xg - 35.0, ye - c_xg - 150.0),
    ])

    # 2) BOTTOM MAIN CAMBERED DOWELS: `i2/i2a` (outer girders projecting `1700` into bay) & `i2b/i2c` (central girder crowned @ CL projecting `2000` BOTH sides!)
    for sgn in (-1.0, 1.0):
        xo_g = g_xs[-1 if sgn > 0 else 0]
        x_end_2 = xo_g - sgn * (0.5 * bw + 1700.0)
        for dy_b in (0.0, 56.0):
            v_el.rebar_poly([(xo_g, _yr(xo_g) - ds - h_xg + c_xg + dy_b), (x_end_2, _yr(x_end_2) - ds - h_xg + c_xg + dy_b)])
            v_el.rebar_dot(xo_g, _yr(xo_g) - ds - h_xg + c_xg + dy_b, 20.0)
    for dy_b in (24.0, 80.0):
        v_el.rebar_poly([
            (-0.5 * bw - 2000.0, _yr(2000.0) - ds - h_xg + c_xg + dy_b),
            (0.0, -ds - h_xg + c_xg + dy_b),
            (0.5 * bw + 2000.0, _yr(2000.0) - ds - h_xg + c_xg + dy_b),
        ])

    # 3) SIDE-FACE HORIZ. DOWELS (`i3/i3a` outer, `i3b/i3c` center) w/ vertical range arrows inside all 3 girder webs!
    y_bot_avg = -ds - h_xg
    for ky in range(1, 5):
        ysf = y_bot_avg + c_xg + ky * (h_xg - 2.0 * c_xg) / 5.0
        v_el.rebar_poly([(g_xs[0] + 60.0, ysf), (g_xs[-1] - 60.0, ysf)], dashed=(ky % 2 == 0))
    for gx in g_xs:
        v_el.range_arrow((gx - 90.0, y_bot_avg + 240.0), (gx - 90.0, -ds - 240.0), cross_pt=(gx - 90.0, -ds - 0.5 * h_xg))
        v_el.range_arrow((gx + 90.0, y_bot_avg + 240.0), (gx + 90.0, -ds - 240.0), cross_pt=(gx + 90.0, -ds - 0.5 * h_xg))

    # 4) ONE full-bay `(i4)` closed stirrup (`2L-12@125`) range arrow per bay!
    for bi in range(len(g_xs) - 1):
        xl_b = g_xs[bi] + 0.5 * bulb_w + 70.0
        xr_b = g_xs[bi + 1] - 0.5 * bulb_w - 70.0
        xm_b = 0.5 * (xl_b + xr_b)
        v_el.rebar_poly([(xm_b, _yr(xm_b) - ds - h_xg + c_xg), (xm_b, _yr(xm_b) - c_xg)], layer="REBAR_STIR")
        v_el.range_arrow((xl_b, -ds - 0.36 * h_xg), (xr_b, -ds - 0.36 * h_xg), cross_pt=(xm_b, -ds - 0.36 * h_xg), mark="i4", desc="2L-12@125" if bi == 0 else "", elbow_pt=(xm_b, 480.0) if bi == 0 else (xm_b, 380.0), side="L" if bi == 0 else "R")

    # Bold Section Cut `D-D` arrows (right bay, pointing LEFT) + Rounded Detail boxes "3" & "4"!
    v_el.section_cut_arrow(1500.0, 500.0, "D", dir_dx=-1.0, dir_dy=0.0)
    v_el.section_cut_arrow(1500.0, y_bot_avg - 500.0, "D", dir_dx=-1.0, dir_dy=0.0)
    v_el.rect(g_xs[0] - 580.0, y_bot_avg - 160.0, 1280.0, d_gir + 120.0, layer="CONC_HIDDEN")
    v_el.text(g_xs[0] - 520.0, -ds - 200.0, 'DETAIL "3"', h_paper=1.60, layer="TEXT_BOLD", align="BL")
    v_el.rect(-580.0, y_bot_avg - 160.0, 1160.0, d_gir + 120.0, layer="CONC_HIDDEN")
    v_el.text(-520.0, -ds - 200.0, 'DETAIL "4"', h_paper=1.60, layer="TEXT_BOLD", align="BL")

    # Clean non-colliding callouts (strictly clear of girder bulbs!)
    v_el.bar_callout(-550.0, -c_xg, -780.0, 880.0, "i1", "3-25 TOP L1", side="L")
    v_el.bar_callout(650.0, -c_xg - 56.0, 1100.0, 880.0, "i1a", "3-25 TOP L2", side="R")
    v_el.bar_callout(g_xs[0] + 1150.0, _yr(g_xs[0] + 1150.0) - ds - h_xg + c_xg, g_xs[0] + 750.0, y_bot_avg - 760.0, "i2", "(i2)/(i2a) 1700", side="L")
    v_el.bar_callout(g_xs[0] + 1450.0, _yr(g_xs[0] + 1450.0) - ds - h_xg + c_xg + 56.0, g_xs[0] + 1850.0, y_bot_avg - 760.0, "i2a", "3-20 L2", side="R")
    v_el.bar_callout(0.0, -ds - h_xg + c_xg + 24.0, -250.0, y_bot_avg - 960.0, "i2b", "(i2b)/(i2c) 2000", side="L")
    v_el.bar_callout(600.0, -ds - h_xg + c_xg + 80.0, 950.0, y_bot_avg - 960.0, "i2c", "3-20 CTR L2", side="R")
    v_el.view_title(0.0, y_bot_avg - 1480.0, "ELEVATION OF INTERMEDIATE CROSS GIRDER REINF.", "(SCALE 1:42)", title_h_paper=2.45)

    # =========================================================================
    # VIEW 2: SECTION D-D (`300mm` — 3 Bars/Row, Stirrup `i4` INSIDE DECK, Thick HORIZONTAL `32Ø` Spacers, 1:25)
    # =========================================================================
    v_sd = sheet.add_viewport(
        "Section_D_D_Intermediate_Cross_Girder",
        origin_paper_mm=(446.0, 496.0),
        view_scale=25.0,
        crop_box_paper_mm=(344.0, 354.0, 558.0, 582.0),
    )
    v_sd.poly([(-720.0, 0.0), (720.0, 0.0), (720.0, -ds), (0.5 * xg_t, -ds), (0.5 * xg_t, -ds - h_xg), (-0.5 * xg_t, -ds - h_xg), (-0.5 * xg_t, -ds), (-720.0, -ds)], closed=True, layer="CONC_CUT")
    v_sd.zig_zag_break(-720.0, -ds - 80.0, -720.0, 80.0)
    v_sd.zig_zag_break(720.0, -ds - 80.0, 720.0, 80.0)
    # Dashed DECK SLAB REINFORCEMENT inside deck slab
    v_sd.rebar_poly([(-680.0, -c_xg), (680.0, -c_xg)], dashed=True)
    v_sd.rebar_poly([(-680.0, -ds + c_xg), (680.0, -ds + c_xg)], dashed=True)
    # CLOSED STIRRUP `i4` EXTENDING ALL THE WAY UP INTO DECK SLAB!
    v_sd.rebar_stirrup_135(-0.5 * xg_t + c_xg, -ds - h_xg + c_xg, xg_t - 2.0 * c_xg, h_xg + ds - 2.0 * c_xg)
    # Top 3-bar rows `i1`/`i1a` INSIDE DECK SLAB + Thick HORIZONTAL `32Ø` Spacer Bar!
    v_sd.rebar_dot_row(-0.5 * xg_t + c_xg + 22.0, -c_xg - 22.0, 0.5 * xg_t - c_xg - 22.0, -c_xg - 22.0, 3, 25.0)
    v_sd.rebar_poly([(-0.5 * xg_t + c_xg + 10.0, -c_xg - 56.0), (0.5 * xg_t - c_xg - 10.0, -c_xg - 56.0)], layer="REBAR_MAIN")
    v_sd.rebar_dot_row(-0.5 * xg_t + c_xg + 22.0, -c_xg - 90.0, 0.5 * xg_t - c_xg - 22.0, -c_xg - 90.0, 3, 25.0)
    # Bottom 3-bar rows `i2+i2b` / `i2a+i2c` + Thick HORIZONTAL `32Ø` Spacer Bar!
    v_sd.rebar_dot_row(-0.5 * xg_t + c_xg + 22.0, -ds - h_xg + c_xg + 22.0, 0.5 * xg_t - c_xg - 22.0, -ds - h_xg + c_xg + 22.0, 3, 32.0)
    v_sd.rebar_poly([(-0.5 * xg_t + c_xg + 10.0, -ds - h_xg + c_xg + 58.0), (0.5 * xg_t - c_xg - 10.0, -ds - h_xg + c_xg + 58.0)], layer="REBAR_MAIN")
    v_sd.rebar_dot_row(-0.5 * xg_t + c_xg + 22.0, -ds - h_xg + c_xg + 92.0, 0.5 * xg_t - c_xg - 22.0, -ds - h_xg + c_xg + 92.0, 3, 20.0)
    # Side-face bars `16Ø @ 250` + 180°/135° hooked crosstie link `i5` w/ vertical range arrow!
    sf_l = v_sd.rebar_dot_row(-0.5 * xg_t + c_xg + 16.0, -ds - h_xg + 320.0, -0.5 * xg_t + c_xg + 16.0, -ds - 320.0, 7, 16.0)
    v_sd.rebar_dot_row(0.5 * xg_t - c_xg - 16.0, -ds - h_xg + 320.0, 0.5 * xg_t - c_xg - 16.0, -ds - 320.0, 7, 16.0)
    ylk = sf_l[3][1]
    v_sd.rebar_poly([
        (-0.5 * xg_t + c_xg + 38.0, ylk + 30.0), (-0.5 * xg_t + c_xg, ylk + 30.0),
        (-0.5 * xg_t + c_xg, ylk), (0.5 * xg_t - c_xg, ylk),
        (0.5 * xg_t - c_xg, ylk - 30.0), (0.5 * xg_t - c_xg - 38.0, ylk - 30.0),
    ], layer="REBAR_STIR")
    v_sd.range_arrow((0.0, -ds - h_xg + 320.0), (0.0, -ds - 320.0), cross_pt=(0.0, ylk), mark="i5", desc="10@300 C-LINK", elbow_pt=(-0.5 * xg_t - 340.0, ylk), side="L")
    v_sd.bar_callout(0.5 * xg_t - c_xg - 16.0, sf_l[4][1], 0.5 * xg_t + 340.0, sf_l[4][1], "i3", "(i3)/(i3a)+(i3b)/(i3c) B/F", side="R")
    v_sd.dim_h(-0.5 * xg_t, 0.5 * xg_t, -ds - h_xg - 230.0, -ds - h_xg)
    v_sd.dim_v(-0.5 * xg_t - 300.0, -ds - h_xg, -ds, -0.5 * xg_t)
    v_sd.bar_callout(-0.5 * xg_t + c_xg, -ds - 0.68 * h_xg, -0.5 * xg_t - 320.0, -ds - 0.68 * h_xg, "i4", "2L-12@125", side="L")
    v_sd.leader(0.5 * xg_t - c_xg - 15.0, -c_xg - 56.0, 0.5 * xg_t + 300.0, 220.0, ["32 DIA SPACER BAR", "SPACING @1000 C/C"], side="R")
    v_sd.leader(-480.0, -c_xg, -740.0, 220.0, ["DECK SLAB", "REINFORCEMENT"], side="L")
    v_sd.view_title(0.0, -ds - h_xg - 560.0, "SECTION D-D (MID-BAY)", "(SCALE 1:25)", title_h_paper=2.50)

    # =========================================================================
    # VIEW 3: ENLARGED `1:25` DETAILS "3" (OUTER GIRDER) & SYMMETRIC "4" (CENTRAL GIRDER) + `i4a` POCKET STIRRUPS!
    # =========================================================================
    v_dw = sheet.add_viewport(
        "Details_3_And_4_Precast_Web_Continuity_Dowels",
        origin_paper_mm=(68.0, 295.0),
        view_scale=28.0,
        crop_box_paper_mm=(12.0, 46.0, 558.0, 350.0),
    )
    def _draw_ig_detail_bg(ox: float) -> None:
        ig_p = [
            (ox - 0.5 * bulb_w, -d_gir), (ox + 0.5 * bulb_w, -d_gir), (ox + 0.5 * bulb_w, -h_xg),
            (ox + 0.5 * bw, -h_xg + splay_h), (ox + 0.5 * bw, -tf_h - tf_splay),
            (ox + 0.5 * tf_w, -tf_h), (ox + 0.5 * tf_w, 0.0), (ox - 0.5 * tf_w, 0.0),
            (ox - 0.5 * tf_w, -tf_h), (ox - 0.5 * bw, -tf_h - tf_splay),
            (ox - 0.5 * bw, -h_xg + splay_h), (ox - 0.5 * bulb_w, -h_xg),
        ]
        v_dw.poly(ig_p, closed=True, layer="CONC_EDGE")
        # 2 pairs of `(i4a)` pocket stirrups per girder splay side projecting above top w/ top & bot dots!
        for sgn_s in (-1.0, 1.0):
            for ks_p in (1, 2):
                xp = ox + sgn_s * (0.5 * bw + ks_p * 95.0)
                v_dw.rebar_poly([(xp, -h_xg + 45.0), (xp, 120.0)], layer="REBAR_STIR")
                v_dw.rebar_dot(xp, 120.0, 14.0)
                v_dw.rebar_dot(xp, -h_xg + 45.0, 14.0)

    # 3A. DETAIL "3" (Outer Girder: `i3` 2000 & `i3a` 1000 w/ outer dots & web range arrow; bottom `i2/i2a` sloping up @ 2.5% projecting `1700`!)
    _draw_ig_detail_bg(0.0)
    v_dw.rebar_poly([(-0.5 * bw + 45.0, -450.0), (-0.5 * bw + 45.0, -650.0), (0.5 * bw + 2000.0, -650.0)])  # i3 (2000 proj + 200 bend)
    v_dw.rebar_poly([(-0.5 * bw + 85.0, -900.0), (-0.5 * bw + 85.0, -1100.0), (0.5 * bw + 1000.0, -1100.0)])  # i3a (1000 proj + 200 bend)
    v_dw.rebar_dot(-0.5 * bw + 45.0, -650.0, 16.0)
    v_dw.rebar_dot(-0.5 * bw + 85.0, -1100.0, 16.0)
    for dy_2 in (0.0, 56.0):
        v_dw.rebar_poly([(0.0, -h_xg + 55.0 + dy_2), (0.5 * bw + 1700.0, -h_xg + 55.0 + dy_2 + camber * 1700.0)])  # i2/i2a cambered 1700!
    v_dw.dim_h(0.5 * bw, 0.5 * bw + 2000.0, -460.0, -650.0)
    v_dw.dim_h(0.5 * bw, 0.5 * bw + 1000.0, -1320.0, -1100.0)
    v_dw.dim_h(0.5 * bw, 0.5 * bw + 1700.0, -h_xg - 220.0, -h_xg)
    v_dw.bar_callout(0.5 * bw + 1450.0, -650.0, 0.5 * bw + 1950.0, -180.0, "i3", "16@250 (2000)", side="R")
    v_dw.bar_callout(0.5 * bw + 750.0, -1100.0, 0.5 * bw + 1350.0, -1550.0, "i3a", "16@250 (1000)", side="R")
    v_dw.bar_callout(0.5 * bw + 190.0, 120.0, 0.5 * bw + 520.0, 320.0, "i4a", "2x2-2L12 POCKET STIR", side="R")
    v_dw.view_title(950.0, -d_gir - 420.0, 'DETAIL "3" (OUTER GIRDER)', "(SCALE 1:28)", title_h_paper=2.30)

    # 3B. DETAIL "4" (SYMMETRIC Central Girder: `i3c` 1000 BOTH sides, `i3b` 2000 BOTH sides, bottom `i2b/i2c` crowned 2000 BOTH sides + `i4a`!)
    dx4 = 7200.0
    _draw_ig_detail_bg(dx4)
    v_dw.rebar_poly([(dx4 - 0.5 * bw - 1000.0, -650.0), (dx4 + 0.5 * bw + 1000.0, -650.0)])  # i3c SYMMETRIC 1000 BOTH sides!
    v_dw.rebar_poly([(dx4 - 0.5 * bw - 2000.0, -1120.0), (dx4 + 0.5 * bw + 2000.0, -1120.0)])  # i3b SYMMETRIC 2000 BOTH sides!
    for dy_2 in (0.0, 56.0):
        v_dw.rebar_poly([
            (dx4 - 0.5 * bw - 2000.0, -h_xg + 55.0 + dy_2 - camber * 2000.0),
            (dx4, -h_xg + 55.0 + dy_2),
            (dx4 + 0.5 * bw + 2000.0, -h_xg + 55.0 + dy_2 - camber * 2000.0),
        ])  # i2b/i2c crowned 2000 BOTH sides!
    v_dw.dim_h(dx4 - 0.5 * bw - 1000.0, dx4 - 0.5 * bw, -450.0, -650.0)
    v_dw.dim_h(dx4 + 0.5 * bw, dx4 + 0.5 * bw + 1000.0, -450.0, -650.0)
    v_dw.dim_h(dx4 - 0.5 * bw - 2000.0, dx4 - 0.5 * bw, -1380.0, -1120.0)
    v_dw.dim_h(dx4 + 0.5 * bw, dx4 + 0.5 * bw + 2000.0, -1380.0, -1120.0)
    v_dw.dim_h(dx4 - 0.5 * bw - 2000.0, dx4 - 0.5 * bw, -h_xg - 220.0, -h_xg)
    v_dw.dim_h(dx4 + 0.5 * bw, dx4 + 0.5 * bw + 2000.0, -h_xg - 220.0, -h_xg)
    v_dw.bar_callout(dx4 + 0.5 * bw + 800.0, -650.0, dx4 + 0.5 * bw + 1300.0, -180.0, "i3c", "16@250 (1000 EACH)", side="R")
    v_dw.bar_callout(dx4 + 0.5 * bw + 1600.0, -1120.0, dx4 + 0.5 * bw + 2050.0, -1620.0, "i3b", "16@250 (2000 EACH)", side="R")
    v_dw.view_title(dx4, -d_gir - 420.0, 'DETAIL "4" (CENTRAL GIRDER)', "(SCALE 1:28)", title_h_paper=2.30)

    # =========================================================================
    # VIEW 4: CANONICAL 13-MARK VECTOR BBS + FULL REFERENCE NOTES + 3-TIER LAP DIAGRAM (Right Tower)
    # =========================================================================
    n_sf_rows = max(4, int(math.ceil((h_xg - 260.0) / 250.0)))
    n_stir_bay = (nG - 1) * max(6, int(math.ceil((sp_g - bulb_w) / 125.0)))

    bbs_sup09 = [
        {"mark": "i1",  "dia": 25, "loc": "TOP L1 3 NOS",   "nos": 3 * n_int_xg,  "shape": "u_down",          "dims": f"100+{int(W-90)}+100",  "cut_len_mm": W + 110},
        {"mark": "i1a", "dia": 25, "loc": "TOP L2 3 NOS",   "nos": 3 * n_int_xg,  "shape": "u_down",          "dims": f"100+{int(W-150)}+100", "cut_len_mm": W + 50},
        {"mark": "i2",  "dia": 32, "loc": "BOT L1 OUT 1.7m","nos": 6 * n_int_xg,  "shape": "straight",        "dims": f"{int(bw+1700)}",       "cut_len_mm": bw + 1700},
        {"mark": "i2a", "dia": 20, "loc": "BOT L2 OUT 1.7m","nos": 6 * n_int_xg,  "shape": "straight",        "dims": f"{int(bw+1700)}",       "cut_len_mm": bw + 1700},
        {"mark": "i2b", "dia": 20, "loc": "BOT L1 CTR 2+2m","nos": 3 * n_int_xg,  "shape": "straight",        "dims": f"{int(bw+4000)}",       "cut_len_mm": bw + 4000},
        {"mark": "i2c", "dia": 20, "loc": "BOT L2 CTR 2+2m","nos": 3 * n_int_xg,  "shape": "straight",        "dims": f"{int(bw+4000)}",       "cut_len_mm": bw + 4000},
        {"mark": "i3",  "dia": 16, "loc": "SF OUT @250 2m", "nos": 4 * n_sf_rows * n_int_xg, "shape": "l_up", "dims": f"200+{int(bw+2000)}",   "cut_len_mm": bw + 2200},
        {"mark": "i3a", "dia": 16, "loc": "SF OUT @250 1m", "nos": 4 * n_sf_rows * n_int_xg, "shape": "l_up", "dims": f"200+{int(bw+1000)}",   "cut_len_mm": bw + 1200},
        {"mark": "i3b", "dia": 16, "loc": "SF CTR @250 2m", "nos": 2 * n_sf_rows * n_int_xg, "shape": "straight", "dims": f"{int(bw+4000)}",   "cut_len_mm": bw + 4000},
        {"mark": "i3c", "dia": 16, "loc": "SF CTR @250 1m", "nos": 2 * n_sf_rows * n_int_xg, "shape": "straight", "dims": f"{int(bw+2000)}",   "cut_len_mm": bw + 2000},
        {"mark": "i4",  "dia": 12, "loc": "2L STIR @125",   "nos": n_stir_bay * n_int_xg, "shape": "stirrup_vertical", "dims": f"{int(xg_t-90)}x{int(h_xg+ds-90)}", "cut_len_mm": 2 * (xg_t + h_xg + ds) - 120},
        {"mark": "i4a", "dia": 12, "loc": "POCKET STIR 2/S","nos": 4 * nG * n_int_xg, "shape": "stirrup_vertical", "dims": f"{int(xg_t-90)}x{int(h_xg+ds-90)}", "cut_len_mm": 2 * (xg_t + h_xg + ds) - 120},
        {"mark": "i5",  "dia": 10, "loc": "C-LINK @300 STG","nos": 48 * n_int_xg, "shape": "link_180_both",   "dims": f"110+{int(xg_t-90)}+110", "cut_len_mm": xg_t + 130},
    ]

    yb_bbs, _ = sheet.draw_vector_bbs_table(
        564.0,
        575.0,
        bbs_sup09,
        title=f"SCHEDULE OF INTERMEDIATE CROSS GIRDER REINF. ({n_int_xg} NO.)",
        width_mm=262.0,
        row_h_mm=7.1,
        register_view_id="BBS_Schedule_Intermediate_Cross_Girder",
    )

    yb_n = sheet.draw_notes_block(
        564.0,
        yb_bbs - 4.5,
        [
            "ALL DIMENSIONS ARE IN mm. DO NOT COUNT BARS FROM VIEWS; FOLLOW WRITTEN SCHEDULE & SPACING.",
            "CONCRETE IN INTERMEDIATE CROSS GIRDER = M40, CLEAR COVER = 45mm, REBAR = Fe-500D (IS:1786 & IRC:112-2020).",
            "DOWEL BARS i2, i2a, i2b, i2c, i3, i3a, i3b & i3c SHALL BE LEFT PROJECTING (1000/1700/2000mm) DURING GIRDER CASTING.",
            "32mm DIA HORIZONTAL SPACER BARS @ 1000 C/C SHALL SEPARATE TWO-LAYER TOP (i1/i1a) & BOTTOM (i2..i2c) REINFORCEMENT.",
            "NOT MORE THAN 50% OF BARS SHALL BE LAPPED AT ANY SECTION; MIN. LAP LENGTH >= 60*DIA (IRC:112 CL. 15.2.5).",
            "TRANSVERSE DISTRIBUTION REINFORCEMENT IN LAP ZONES SHALL CONFORM TO IRC:112 CL. 15.2.2 DIAGRAM BELOW.",
        ],
        max_chars=78,
        line_step_mm=3.25,
        h_txt=1.55,
    )
    draw_irc112_lap_zone_diagram(sheet, 564.0, yb_n - 2.0, width_mm=260.0)

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-PSC-SUP-09"
    tb["sheet_title"] = f"REINFORCEMENT DETAILS OF CAST-IN-SITU\nINTERMEDIATE CROSS GIRDER\n(SPAN 1x{L_exp/1000.0:.1f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized PSC I-Girder Superstructure Sheet 09 (Intermediate Cross Girder Reinf)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="09_PSC_IGirder_SUP_SH09_Intermediate_Cross_Girder_Reinf_WebDowels_BBS")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_psc_igirder_sup_sh09(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
