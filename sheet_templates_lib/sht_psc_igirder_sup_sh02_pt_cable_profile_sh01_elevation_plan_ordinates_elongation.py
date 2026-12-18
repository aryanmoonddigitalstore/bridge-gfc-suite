# -*- coding: utf-8 -*-
"""Standardized Sheet Template: PSC I-Girder Bridge — Superstructure Sheet 02 (`K-293` / `K-295` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_psc_igirder_sup_sh02_pt_cable_profile_sh01_elevation_plan_ordinates_elongation.py`
  - Bridge Type : Precast Post-Tensioned PSC I-Girder Bridge (`PSCI`)
  - Sheet Role  : Superstructure Sheet 02 of 10 — PT Cable Profile SH-1 (Exact 3-Segment Piecewise C1 Draped Profile Matching 0.380..4.547 deg Emergence Angles, Dashed-Concrete Half-Plan, End/Mid Sections 1:40, Authentic U-Chair Cable Support Detail, 21-Station 1000mm Ordinate Table, Jacking/Elongation Table w/ C4=10 & C6=12+4 Dummy, Graphical LEGEND, Reference Drawings & Full IRC:18/112 Notes)
  - Reference   : `02_CABLE_PROFILE_SH-1` (`46/46` HD sub-crops audited, `K-299` 1-to-1 upgraded!)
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


def _piecewise_cable_y_and_slope(cab: dict[str, Any], x_from_sym: float, x_end: float) -> tuple[float, float]:
    """Exact 3-segment C1-smooth draped PT profile: flat midspan (0..x_s) -> parabola (x_s..x_t) -> straight tangent (x_t..x_end)."""
    x = min(x_end, max(0.0, abs(x_from_sym)))
    ym = float(cab["y_mid"])
    ye = float(cab["y_end"])
    xs = float(cab["x_start"])
    xt = float(cab["x_tan"])
    denom = max(100.0, x_end - 0.5 * (xs + xt))
    m_end = (ye - ym) / denom
    if x <= xs:
        return ym, 0.0
    if x <= xt:
        lp = max(1.0, xt - xs)
        u = x - xs
        return ym + 0.5 * (m_end / lp) * (u * u), (m_end / lp) * u
    y_t = ym + 0.5 * m_end * (xt - xs)
    return y_t + m_end * (x - xt), m_end


def build_psc_igirder_sup_sh02(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "02_PSC_IGirder_SUP_SH02_PT_Cable_Profile_SH01_Ordinates_Elongation",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized PSC I-Girder Superstructure Sheet 02 (PT Cable Profile SH-1)."""
    P = _deep_merge(DEFAULT_PARAMS, params)
    spans = [float(s) for s in (P.get("spans_exp_mm") or [45000.0])]
    L_exp = spans[0]
    e_brg_exp = float(P["e_brg_abut_mm"])
    L_c2c = L_exp - 2.0 * e_brg_exp
    e_gir_brg = 500.0
    L_gir = L_c2c + 2.0 * e_gir_brg
    L_half = 0.5 * L_gir
    recess_mm = 150.0
    x_end_sym = L_half - recess_mm  # 22100 mm for 45m span
    kx = x_end_sym / 22100.0

    d_gir = float(P["d_girder_mm"])
    t_dk = float(P.get("deck_slab_mm", P.get("t_deck_mm", 220.0)))
    t_wc = float(P.get("wearing_coat_mm", P.get("t_wc_mm", 65.0)))
    gp = P["girder_profile"]
    tf_w = float(gp["top_fl_w"])
    tf_h = float(gp["top_fl_h"])
    th_h = float(gp["top_haunch_h"])
    web_w = float(gp["web_w"])
    bh_h = float(gp["bot_haunch_h"])
    bf_h = float(gp["bot_fl_h"])
    bf_w = float(gp["bot_fl_w"])
    eb_len = 2300.0
    fl_len = 2000.0

    kd = d_gir / 2800.0
    cables = [
        {"id": 1, "y_end": round(250 * kd, 2),  "y_mid": round(140 * kd, 2), "z_end": 200.0,  "z_mid": 200.0,  "x_start": 3950.0 * kx, "x_tan": 7050.0 * kx, "strands": "19",           "P0_t": 307.704, "elong": 134.987},
        {"id": 2, "y_end": round(250 * kd, 2),  "y_mid": round(140 * kd, 2), "z_end": -200.0, "z_mid": -200.0, "x_start": 3950.0 * kx, "x_tan": 7050.0 * kx, "strands": "19",           "P0_t": 307.704, "elong": 134.987},
        {"id": 3, "y_end": round(1050 * kd, 2), "y_mid": round(140 * kd, 2), "z_end": 0.0,    "z_mid": 0.0,    "x_start": 2950.0 * kx, "x_tan": 7050.0 * kx, "strands": "19",           "P0_t": 384.630, "elong": 168.643},
        {"id": 4, "y_end": round(1400 * kd, 2), "y_mid": round(340 * kd, 2), "z_end": 0.0,    "z_mid": 0.0,    "x_start": 2950.0 * kx, "x_tan": 7050.0 * kx, "strands": "10",           "P0_t": 202.437, "elong": 168.120},
        {"id": 5, "y_end": round(1750 * kd, 2), "y_mid": round(540 * kd, 2), "z_end": 0.0,    "z_mid": 0.0,    "x_start": 2950.0 * kx, "x_tan": 7050.0 * kx, "strands": "12",           "P0_t": 242.924, "elong": 167.850},
        {"id": 6, "y_end": round(2100 * kd, 2), "y_mid": round(740 * kd, 2), "z_end": 0.0,    "z_mid": 0.0,    "x_start": 2950.0 * kx, "x_tan": 7050.0 * kx, "strands": "12 + 4 Dummy", "P0_t": 242.924, "elong": 167.610},
    ]

    def _cy(cab: dict[str, Any], x_from_sym: float) -> float:
        return _piecewise_cable_y_and_slope(cab, x_from_sym, x_end_sym)[0]

    def _c_angle_deg(cab: dict[str, Any]) -> float:
        _, sl = _piecewise_cable_y_and_slope(cab, x_end_sym, x_end_sym)
        return math.degrees(math.atan(sl))

    def _cable_total_len_m(cab: dict[str, Any]) -> float:
        # Exact arc length over full span + 2000mm (1000mm jacking grip each end)
        n_seg = 80
        arc_half = 0.0
        px, py = 0.0, _cy(cab, 0.0)
        for k in range(1, n_seg + 1):
            nx = x_end_sym * (k / float(n_seg))
            ny = _cy(cab, nx)
            arc_half += math.hypot(nx - px, ny - py)
            px, py = nx, ny
        return (2.0 * arc_half + 2000.0) / 1000.0

    sheet = ConsultantSheet(sheet_id="PSC_IGIRDER_SUP_SH02", paper="A1", base_scale=55.0)

    # =========================================================================
    # VIEW 1: CABLE PROFILE IN ELEVATION & PLAN (Half-Span to C/L of Symmetry, 1:55)
    # =========================================================================
    v_el = sheet.add_viewport(
        "Cable_Profile_In_Elevation_And_Plan",
        origin_paper_mm=(42.0, 456.0),
        view_scale=55.0,
        crop_box_paper_mm=(12.0, 344.0, 462.0, 582.0),
    )
    # Local x = 0 at Girder End Face (recess at x=150mm), x = L_half at C/L of Symmetry!
    # Deck slab + wearing coat + left [X] EJ recess block
    x_ovh = -230.0  # 250mm deck overhang left of girder end (minus 20mm half EJ gap)
    v_el.poly([(x_ovh, d_gir), (L_half, d_gir), (L_half, d_gir + t_dk), (x_ovh, d_gir + t_dk)], closed=True, layer="CONC_EDGE")
    v_el.seg(x_ovh + 200.0, d_gir + t_dk + t_wc, L_half, d_gir + t_dk + t_wc, layer="CONC_FINE")
    v_el.rect(x_ovh, d_gir + t_dk + t_wc - 200.0, 200.0, 200.0, layer="CONC_EDGE")
    v_el.seg(x_ovh, d_gir + t_dk + t_wc - 200.0, x_ovh + 200.0, d_gir + t_dk + t_wc, layer="CONC_FINE")
    v_el.seg(x_ovh, d_gir + t_dk + t_wc, x_ovh + 200.0, d_gir + t_dk + t_wc - 200.0, layer="CONC_FINE")

    # Girder elevation w/ 150mm anchorage recess, End Cross Girder (400mm on C/L BRG.), top/bot flange & inclined flare
    v_el.poly([
        (0.0, 0.0), (L_half, 0.0), (L_half, d_gir), (0.0, d_gir),
        (0.0, d_gir - 350.0), (recess_mm, d_gir - 350.0), (recess_mm, 120.0), (0.0, 120.0),
    ], closed=True, layer="CONC_CUT")
    # End Cross Girder 400mm centered on C/L BRG (x = e_gir_brg = 500)
    v_el.rect(e_gir_brg - 200.0, bf_h, 400.0, d_gir - bf_h, layer="CONC_HIDDEN")
    # Continuous top flange & bottom flange + inclined flare trapezoid lines
    v_el.seg(0.0, d_gir - tf_h, L_half, d_gir - tf_h, layer="CONC_FINE")
    v_el.seg(eb_len, 0.0, eb_len, d_gir - tf_h, layer="CONC_FINE")
    v_el.seg(eb_len, d_gir - tf_h, eb_len + fl_len, d_gir - tf_h - th_h, layer="CONC_FINE")
    v_el.seg(eb_len, bf_h, eb_len + fl_len, bf_h + bh_h, layer="CONC_FINE")
    v_el.seg(eb_len + fl_len, bf_h + bh_h, eb_len + fl_len, d_gir - tf_h - th_h, layer="CONC_FINE")
    v_el.seg(eb_len + fl_len, d_gir - tf_h - th_h, L_half, d_gir - tf_h - th_h, layer="CONC_FINE")
    v_el.seg(eb_len + fl_len, bf_h + bh_h, L_half, bf_h + bh_h, layer="CONC_FINE")
    v_el.seg(0.0, bf_h, L_half, bf_h, layer="CONC_FINE")

    # Key centerlines
    v_el.centerline(x_ovh - 20.0, -450.0, x_ovh - 20.0, d_gir + 1500.0)
    v_el.centerline(e_gir_brg, -550.0, e_gir_brg, d_gir + 1150.0)
    v_el.centerline(L_half, -3650.0, L_half, d_gir + 1800.0)
    v_el.axis_pointer(e_gir_brg, d_gir + 1020.0, "OF BRG.", side="R", len_paper=4.5, cl_symbol=True)
    # C/L OF SYMMETRY twin-flag symbol
    v_el.seg(L_half - 160.0, d_gir + 1650.0, L_half + 160.0, d_gir + 1650.0, layer="CONC_CUT")
    v_el.seg(L_half - 160.0, d_gir + 1510.0, L_half + 160.0, d_gir + 1510.0, layer="CONC_CUT")
    v_el.text(L_half, d_gir + 1880.0, "C/L OF SYMMETRY", h_paper=2.0, layer="TEXT_BOLD", align="BC")

    # Vertical dashed station gridlines (key cumulative stations from C/L of Symmetry)
    key_x_sym = [21550.0 * kx, 17550.0 * kx, 13550.0 * kx, 9550.0 * kx, 7050.0 * kx, 3950.0 * kx, 2950.0 * kx]
    for xs in key_x_sym:
        xg = L_half - xs
        v_el.seg(xg, -160.0, xg, d_gir + 380.0, layer="CONC_HIDDEN")

    # 3-Segment Draped PT Cables C1..C6 in Elevation + End/Tangent/Start markers + Angles + Right Bubbles
    for cab in cables:
        pts_c = [(L_half - (x_end_sym * (1.0 - i / 48.0)), _cy(cab, x_end_sym * (1.0 - i / 48.0))) for i in range(49)]
        v_el.poly(pts_c, closed=False, layer="PT_CABLE")
        # End-of-cable square+circle marker at anchorage recess
        v_el.rect(recess_mm - 55.0, cab["y_end"] - 55.0, 110.0, 110.0, layer="CONC_EDGE")
        v_el.circle(recess_mm, cab["y_end"], 32.0, layer="PT_CABLE")
        # Start-of-curve hexagon marker & End-of-curve triangle marker
        x_sc = L_half - cab["x_start"]
        y_sc = _cy(cab, cab["x_start"])
        v_el.circle(x_sc, y_sc, 45.0, layer="CONC_EDGE")
        x_tc = L_half - cab["x_tan"]
        y_tc = _cy(cab, cab["x_tan"])
        v_el.poly([(x_tc - 45.0, y_tc + 55.0), (x_tc + 45.0, y_tc + 55.0), (x_tc, y_tc - 30.0)], closed=True, layer="CONC_EDGE")
        ang_deg = _c_angle_deg(cab)
        if cab["id"] == 1:
            v_el.text(-180.0, cab["y_end"], f"C1,C2 ({ang_deg:.3f} deg)", h_paper=1.55, align="MR")
        elif cab["id"] >= 3:
            v_el.text(-180.0, cab["y_end"], f"C{cab['id']} ({ang_deg:.3f} deg)", h_paper=1.55, align="MR")
        # Right circled cable number near midspan
        if cab["id"] != 2:
            xr_b = L_half + (380.0 if cab["id"] != 1 else 780.0)
            v_el.circle(xr_b, cab["y_mid"], 115.0, layer="CONC_EDGE")
            lbl_r = "1,2" if cab["id"] == 1 else str(cab["id"])
            v_el.text(xr_b, cab["y_mid"], lbl_r, h_paper=1.45, layer="TEXT_BOLD", align="MC")

    # Station dimension ladder above girder + bottom/left/right vertical chains
    v_el.dim_h(0.0, e_gir_brg, d_gir + 580.0, d_gir + t_dk)
    v_el.dim_h(e_gir_brg, L_half, d_gir + 580.0, d_gir + t_dk, suffix="(HALF C/C BRG.)")
    v_el.dim_h(recess_mm, L_half, d_gir + 1220.0, d_gir + t_dk, suffix="TO ANCHOR FACE")
    v_el.dim_h(L_half - 7050.0 * kx, L_half, d_gir + 900.0, d_gir + t_dk)
    v_el.dim_h(L_half - 2950.0 * kx, L_half, -360.0, 0.0)
    v_el.dim_h(0.0, eb_len, -360.0, 0.0)
    v_el.dim_h(eb_len, eb_len + fl_len, -360.0, 0.0)
    # Left vertical chain (250 | 800 | 350 | 350 | 350 inside 2800)
    v_el.dim_v(-1750.0, 0.0, cables[0]["y_end"], 0.0)
    v_el.dim_v(-1750.0, cables[0]["y_end"], cables[2]["y_end"], 0.0)
    v_el.dim_v(-1750.0, cables[2]["y_end"], cables[3]["y_end"], 0.0)
    v_el.dim_v(-1750.0, cables[3]["y_end"], cables[4]["y_end"], 0.0)
    v_el.dim_v(-1750.0, cables[4]["y_end"], cables[5]["y_end"], 0.0)
    v_el.dim_v(-2450.0, 0.0, d_gir, 0.0)
    # X-Y coordinate compass at bottom-right of elevation
    v_el.seg(L_half - 1600.0, -780.0, L_half - 400.0, -780.0, layer="CONC_EDGE")
    v_el.seg(L_half - 400.0, -780.0, L_half - 400.0, -280.0, layer="CONC_EDGE")
    v_el.text(L_half - 1700.0, -780.0, "+X", h_paper=1.45, align="MR")
    v_el.text(L_half - 400.0, -220.0, "+Y", h_paper=1.45, align="BC")
    v_el.view_title(0.5 * L_half, -1080.0, "CABLE PROFILE IN ELEVATION", "(SCALE 1:55)", title_h_paper=2.55)

    # Cable Profile in Plan (ALL concrete outlines DASHED, SOLID PT_CABLE centerlines!)
    dy_pl = -2650.0
    v_el.centerline(-350.0, dy_pl, L_half + 450.0, dy_pl)
    v_el.text(0.5 * L_half, dy_pl + 680.0, "C/L OF GIRDER", h_paper=1.65, align="BC")
    # Dashed top flange (±500), continuous full-length bottom flange (±450) so C1/C2 stay inside concrete, inner web flare & end-XG stubs
    v_el.seg(0.0, dy_pl + 0.5 * tf_w, L_half, dy_pl + 0.5 * tf_w, layer="CONC_HIDDEN")
    v_el.seg(0.0, dy_pl - 0.5 * tf_w, L_half, dy_pl - 0.5 * tf_w, layer="CONC_HIDDEN")
    v_el.poly([(0.0, dy_pl + 0.5 * bf_w), (L_half, dy_pl + 0.5 * bf_w), (L_half, dy_pl - 0.5 * bf_w), (0.0, dy_pl - 0.5 * bf_w)], closed=True, layer="CONC_HIDDEN")
    v_el.poly([
        (eb_len, dy_pl + 0.5 * bf_w), (eb_len + fl_len, dy_pl + 0.5 * web_w), (L_half, dy_pl + 0.5 * web_w),
    ], closed=False, layer="CONC_HIDDEN")
    v_el.poly([
        (eb_len, dy_pl - 0.5 * bf_w), (eb_len + fl_len, dy_pl - 0.5 * web_w), (L_half, dy_pl - 0.5 * web_w),
    ], closed=False, layer="CONC_HIDDEN")
    # End-XG stubs w/ zig-zag breaks
    for sgn in (-1.0, 1.0):
        v_el.rect(e_gir_brg - 200.0, dy_pl + sgn * 0.5 * bf_w if sgn > 0 else dy_pl - 0.5 * bf_w - 420.0, 400.0, 420.0, layer="CONC_HIDDEN")
    for cab in cables:
        v_el.poly([(recess_mm, dy_pl + cab["z_end"]), (L_half, dy_pl + cab["z_mid"])], closed=False, layer="PT_CABLE")
        v_el.circle(recess_mm, dy_pl + cab["z_end"], 32.0, layer="PT_CABLE")
    v_el.dim_v(-650.0, dy_pl, dy_pl + 200.0, recess_mm)
    v_el.dim_v(-650.0, dy_pl - 200.0, dy_pl, recess_mm)
    v_el.text(-1100.0, dy_pl + 380.0, "(+)Z", h_paper=1.45, align="MR")
    v_el.text(-1100.0, dy_pl - 380.0, "(-)Z", h_paper=1.45, align="MR")
    v_el.view_title(0.5 * L_half, dy_pl - 1220.0, "CABLE PROFILE IN PLAN", "(SCALE 1:55)", title_h_paper=2.55)

    # =========================================================================
    # VIEW 2: END VIEW OF BEAM (1:40), SECTION AT MID SPAN (1:40) & AUTHENTIC CABLE SUPPORT DETAIL
    # =========================================================================
    v_sc = sheet.add_viewport(
        "End_View_MidSpan_Section_And_Cable_Support",
        origin_paper_mm=(492.0, 468.0),
        view_scale=40.0,
        crop_box_paper_mm=(466.0, 346.0, 626.0, 582.0),
    )
    # End View (x = 0) with 6 square 300x300 anchor plates + hatched ducts + right vertical chain
    lip_drop = 0.5 * (tf_w - bf_w) * (th_h / max(1.0, 0.5 * (tf_w - web_w)))
    v_sc.poly([
        (-0.5 * bf_w, 0.0), (0.5 * bf_w, 0.0), (0.5 * bf_w, d_gir - tf_h - lip_drop),
        (0.5 * tf_w, d_gir - tf_h), (0.5 * tf_w, d_gir), (-0.5 * tf_w, d_gir),
        (-0.5 * tf_w, d_gir - tf_h), (-0.5 * bf_w, d_gir - tf_h - lip_drop),
    ], closed=True, layer="CONC_CUT")
    v_sc.centerline(0.0, -250.0, 0.0, d_gir + 250.0)
    for cab in cables:
        v_sc.rect(cab["z_end"] - 150.0, cab["y_end"] - 150.0, 300.0, 300.0, layer="CONC_EDGE")
        v_sc.circle(cab["z_end"], cab["y_end"], 58.0, layer="PT_CABLE")
        v_sc.rebar_dot(cab["z_end"], cab["y_end"], 24.0)
        if cab["id"] >= 3:
            v_sc.text(0.5 * bf_w + 180.0, cab["y_end"], f"({cab['id']})", h_paper=1.45, layer="TEXT_BOLD", align="ML")
    v_sc.dim_h(-0.5 * bf_w, -200.0, -220.0, 0.0)
    v_sc.dim_h(-200.0, 200.0, -220.0, 0.0)
    v_sc.dim_h(200.0, 0.5 * bf_w, -220.0, 0.0)
    v_sc.dim_h(-0.5 * bf_w, 0.5 * bf_w, -540.0, 0.0)
    v_sc.view_title(0.0, -900.0, "END VIEW OF BEAM", "(SCALE 1:40)", title_h_paper=2.25)

    # Mid-Span Section (dx = 2600)
    dx_ms = 2600.0
    v_sc.poly([
        (dx_ms - 0.5 * bf_w, 0.0), (dx_ms + 0.5 * bf_w, 0.0), (dx_ms + 0.5 * bf_w, bf_h),
        (dx_ms + 0.5 * web_w, bf_h + bh_h), (dx_ms + 0.5 * web_w, d_gir - tf_h - th_h),
        (dx_ms + 0.5 * tf_w, d_gir - tf_h), (dx_ms + 0.5 * tf_w, d_gir),
        (dx_ms - 0.5 * tf_w, d_gir), (dx_ms - 0.5 * tf_w, d_gir - tf_h),
        (dx_ms - 0.5 * web_w, d_gir - tf_h - th_h), (dx_ms - 0.5 * web_w, bf_h + bh_h),
        (dx_ms - 0.5 * bf_w, bf_h),
    ], closed=True, layer="CONC_CUT")
    v_sc.centerline(dx_ms, -250.0, dx_ms, d_gir + 250.0)
    for cab in cables:
        v_sc.circle(dx_ms + cab["z_mid"], cab["y_mid"], 50.0, layer="PT_CABLE")
        v_sc.rebar_dot(dx_ms + cab["z_mid"], cab["y_mid"], 22.0)
    v_sc.dim_v(dx_ms + 0.5 * tf_w + 350.0, 0.0, cables[0]["y_mid"], dx_ms + 0.5 * bf_w)
    v_sc.dim_v(dx_ms + 0.5 * tf_w + 350.0, cables[0]["y_mid"], cables[3]["y_mid"], dx_ms + 0.5 * bf_w)
    v_sc.dim_v(dx_ms + 0.5 * tf_w + 350.0, cables[3]["y_mid"], cables[4]["y_mid"], dx_ms + 0.5 * bf_w)
    v_sc.dim_v(dx_ms + 0.5 * tf_w + 350.0, cables[4]["y_mid"], cables[5]["y_mid"], dx_ms + 0.5 * bf_w)
    v_sc.dim_h(dx_ms - 0.5 * bf_w, dx_ms + 0.5 * bf_w, -540.0, 0.0)
    v_sc.view_title(dx_ms, -900.0, "SECTION AT MID SPAN", "(SCALE 1:40)", title_h_paper=2.25)

    # Authentic Cable Support Chair Detail (below sections, dy = -2650)
    dy_ch = -2650.0
    xc_ch = 1150.0
    for sgn in (-1.0, 1.0):
        # Double-line vertical web stirrups w/ break ticks
        v_sc.rect(xc_ch + sgn * 320.0 - 18.0, dy_ch, 36.0, 1150.0, layer="REBAR_STIR")
    # 150mm U-cradle chair w/ 45-deg tips + multi-strand cable + binding-wire zig-zag ties
    v_sc.rebar_poly([
        (xc_ch - 380.0, dy_ch + 620.0), (xc_ch - 320.0, dy_ch + 560.0),
        (xc_ch - 320.0, dy_ch + 410.0), (xc_ch + 320.0, dy_ch + 410.0),
        (xc_ch + 320.0, dy_ch + 560.0), (xc_ch + 380.0, dy_ch + 620.0),
    ])
    v_sc.circle(xc_ch, dy_ch + 520.0, 95.0, layer="PT_CABLE")
    for k in range(6):
        ang = math.radians(k * 60.0)
        v_sc.rebar_dot(xc_ch + 48.0 * math.cos(ang), dy_ch + 520.0 + 48.0 * math.sin(ang), 14.0)
    v_sc.rebar_dot(xc_ch, dy_ch + 520.0, 14.0)
    # Binding wire diagonal tie crosses at stirrup junctions
    for sgn in (-1.0, 1.0):
        xj = xc_ch + sgn * 320.0
        v_sc.seg(xj - 45.0, dy_ch + 365.0, xj + 45.0, dy_ch + 455.0, layer="CONC_FINE")
        v_sc.seg(xj - 45.0, dy_ch + 455.0, xj + 45.0, dy_ch + 365.0, layer="CONC_FINE")
    v_sc.dim_v(xc_ch - 560.0, dy_ch + 410.0, dy_ch + 560.0, xc_ch - 320.0)
    v_sc.leader(xc_ch - 320.0, dy_ch + 960.0, xc_ch - 750.0, dy_ch + 960.0, ["STIRRUPS"], side="L")
    v_sc.leader(xc_ch + 95.0, dy_ch + 550.0, xc_ch + 750.0, dy_ch + 780.0, ["CABLE"], side="R")
    v_sc.leader(xc_ch + 320.0, dy_ch + 410.0, xc_ch + 750.0, dy_ch + 340.0, ["10 DIA @ 1000 C/C", "APPROX. (CHAIR BAR)"], side="R")
    v_sc.view_title(xc_ch, dy_ch - 260.0, "TYP. SUPPORTING ARRANGEMENT", "FOR CABLES (NTS)", title_h_paper=2.1)

    # =========================================================================
    # VIEW 3A: 21-STATION SITE-PITCH 1000mm ORDINATE TABLE (Middle-Left)
    # =========================================================================
    xs_sym_21 = [round(v * kx) for v in (
        22100, 21100, 20000, 19000, 18000, 17000, 16000, 15000, 14000, 13000,
        12000, 11000, 10000, 9000, 8000, 7050, 6000, 5000, 3950, 2950, 0,
    )]
    ord_hdrs = ["CABLE", "AXIS"] + [f"{int(xv)}" for xv in xs_sym_21]
    ord_cws = [22.0, 12.0] + [27.2] * len(xs_sym_21)  # total = 34 + 571.2 = 605.2 mm (16..621.2!)
    ord_rows: list[list[Any]] = []
    for cab in cables:
        ord_rows.append([f"Cable-{cab['id']}", "y"] + [f"{_cy(cab, xv):.2f}" for xv in xs_sym_21])
        ord_rows.append([f"Cable-{cab['id']}", "z"] + [f"{cab['z_mid']:.0f}" for _ in xs_sym_21])

    yb_ord = sheet.draw_data_table(
        16.0,
        336.0,
        "21-STATION PT CABLE ORDINATES (mm) MEASURED FROM GIRDER SOFFIT (y) & WEB C/L (z); X FROM C/L SYMMETRY",
        ord_hdrs,
        ord_cws,
        ord_rows,
        row_h_mm=4.4,
        hdr_h_mm=6.2,
        h_txt=1.32,
        register_view_id="PT_Cable_21Station_Ordinate_Table",
    )

    # =========================================================================
    # VIEW 3B: JACKING FORCE, EMERGENCE ANGLE & ELONGATION TABLE (Bottom-Left)
    # =========================================================================
    el_rows: list[list[Any]] = []
    for cab in cables:
        ang_deg = _c_angle_deg(cab)
        L_cab_m = _cable_total_len_m(cab)
        el_mm = float(cab["elong"]) * kx
        el_rows.append([f"C{cab['id']}", f"{L_cab_m:.3f}", f"{el_mm:.3f}", f"{ang_deg:.3f}", cab["strands"], f"{cab['P0_t']:.3f}", "1860"])

    yb_el = sheet.draw_data_table(
        16.0,
        yb_ord - 11.0,
        "JACKING FORCE, EMERGENCE ANGLE & THEORETICAL ELONGATION SCHEDULE (IS:14268 LOW-RELAXATION STRANDS)",
        ["CABLE\nNO.", "TOTAL LEN\n(m)", "ELONGATION /\nEND (mm)", "EMERGENCE\nANGLE (deg)", "NO. OF\nSTRANDS", "JACKING\nFORCE (T)", "U.T.S.\n(MPa)"],
        [26.0, 42.0, 48.0, 50.0, 48.0, 48.0, 38.0],
        el_rows,
        row_h_mm=5.4,
        hdr_h_mm=7.6,
        h_txt=1.60,
        register_view_id="PT_Jacking_Force_And_Elongation_Table",
    )

    # STRESSING SEQUENCE + GRAPHICAL LEGEND + REFERENCE DRAWINGS (Bottom-Center, x=326..620)
    yb_seq = sheet.draw_notes_block(
        326.0,
        yb_ord - 11.0,
        [
            "STAGE-1: CABLES C1, C2, C4, C5, C6 STRESSED AT 14 DAYS OR CUBE STRENGTH >= 45 MPa (C1 & C2 SIMULTANEOUSLY).",
            "STAGE-2: CABLE C3 STRESSED AT 28 DAYS OR CUBE STRENGTH >= 50 MPa AFTER DECK CONCRETING.",
            "CABLE LENGTHS INCLUDE 1000mm EXTRA JACKING GRIP EACH END; ANCHOR SLIP LOSS = 6mm PER END.",
        ],
        title="STRESSING SEQUENCE:-",
        max_chars=74,
        line_step_mm=3.55,
        h_txt=1.65,
        register_view_id="",
    )

    # 6-Row Graphical LEGEND:- box
    lx, lw = 326.0, 144.0
    ly_t = yb_seq - 4.0
    ly_b = max(48.0, ly_t - 40.0)
    sheet.paper_rect(lx, ly_b, lw, ly_t - ly_b, layer="CONC_CUT")
    sheet.paper_text(lx + 3.0, ly_t - 3.6, "LEGEND:-", h_mm=1.95, layer="TEXT_BOLD", align="ML")
    leg_items = [
        ("sq_circ", "END OF CABLE (ANCHORAGE)"),
        ("hex",     "START OF PARABOLIC CURVE"),
        ("tri",     "END OF PARABOLIC CURVE"),
        ("line",    "PT CABLE CENTERLINE (C1..C6)"),
        ("dash",    "CONCRETE OUTLINE IN PLAN"),
        ("sym",     "C/L OF SYMMETRY OF GIRDER"),
    ]
    for li, (sym_k, txt) in enumerate(leg_items):
        ym = ly_t - 8.2 - li * 5.2
        sx_c = lx + 10.0
        if sym_k == "sq_circ":
            sheet.paper_rect(sx_c - 1.6, ym - 1.6, 3.2, 3.2, layer="CONC_EDGE")
            sheet.paper_circle(sx_c, ym, 0.9, layer="PT_CABLE")
        elif sym_k == "hex":
            sheet.paper_circle(sx_c, ym, 1.4, layer="CONC_EDGE")
        elif sym_k == "tri":
            sheet.paper_poly([(sx_c - 1.5, ym + 1.3), (sx_c + 1.5, ym + 1.3), (sx_c, ym - 1.3)], closed=True, layer="CONC_EDGE")
        elif sym_k == "line":
            sheet.paper_poly([(sx_c - 4.5, ym), (sx_c + 4.5, ym)], closed=False, layer="PT_CABLE")
        elif sym_k == "dash":
            sheet.paper_poly([(sx_c - 4.5, ym), (sx_c + 4.5, ym)], closed=False, layer="CONC_HIDDEN")
        else:
            sheet.paper_poly([(sx_c, ym - 2.0), (sx_c, ym + 2.0)], closed=False, layer="CENTER_AXIS")
            sheet.paper_poly([(sx_c - 2.5, ym + 0.5), (sx_c + 2.5, ym + 0.5)], closed=False, layer="CONC_CUT")
            sheet.paper_poly([(sx_c - 2.5, ym - 0.5), (sx_c + 2.5, ym - 0.5)], closed=False, layer="CONC_CUT")
        sheet.paper_text(lx + 18.5, ym, txt, h_mm=1.52, layer="TEXT_STD", align="ML")

    # Neutral REFERENCE DRAWINGS block right of LEGEND
    rx, rw = 476.0, 145.0
    sheet.paper_rect(rx, ly_b, rw, ly_t - ly_b, layer="CONC_CUT")
    sheet.paper_text(rx + 3.0, ly_t - 3.6, "REFERENCE DRAWINGS:-", h_mm=1.95, layer="TEXT_BOLD", align="ML")
    refs = [
        "1. AIC-PSC-GAD-01 : GENERAL ARRANGEMENT",
        "2. AIC-PSC-SUP-03 : END BLOCK & SPIRALS",
        "3. AIC-PSC-SUP-04 : GIRDER DIMENSIONS",
        "4. AIC-PSC-SUP-10 : GIRDER REINFORCEMENT",
        "5. AIC-PSC-SUP-08 : END CROSS GIRDER",
    ]
    for ri, rtxt in enumerate(refs):
        sheet.paper_text(rx + 3.5, ly_t - 8.8 - ri * 5.6, rtxt, h_mm=1.50, layer="TEXT_STD", align="ML", width_factor=0.84)

    # =========================================================================
    # VIEW 4: COMPLETE PRESTRESSING SYSTEM & OPERATION NOTES (Right Tower)
    # =========================================================================
    notes_sup02 = [
        "ALL DIMENSIONS ARE IN mm UNLESS NOTED. GRADES: PSC GIRDER = M50; DECK SLAB, CRASH BARRIER & CROSS GIRDERS = M40.",
        "ALL LEVELS, CAMBER & CLEARANCES SHALL BE VERIFIED WITH APPROVED GAD & LONGITUDINAL GIRDER DRAWINGS BEFORE CASTING.",
        "PRESTRESSING SYSTEM: 15.2mm NOMINAL DIA. 7-PLY LOW-RELAXATION CLASS-2 STRANDS (IS:14268, UTS = 1860 MPa, Es = 195,000 MPa).",
        "HDPE CORRUGATED SHEATHING (IRC:18 / IRC:112): FRICTION u = 0.17/rad, WOBBLE k = 0.0020/m, ANCHOR SLIP = 6mm PER END.",
        "STRESSING PARAMETERS (4c): (i) MIN. RADIUS OF CURVATURE >= 10.6m; (ii) EXTRA 1000mm JACKING GRIP AT EACH END; (iii) DUMMY STRANDS IN C6 (4 NOS.) SHALL BE WITHDRAWN AFTER GROUTING; (iv) APPLY 2 COATS OF 200 MICRON EPOXY ON CUT ENDS; (v) RECHECK SLIP AFTER 24 HOURS; (vi) MIN. 600mm JACK GRIP CLEARANCE; (vii) INITIAL SLACKNESS REMOVAL AT 5 kg/sq.cm.",
        "CABLE SUPPORT: SUPPORT ON 10mm DIA BAR CHAIRS @ MAX. 1000mm C/C TIED FIRMLY TO WEB STIRRUPS (+/-5mm TOLERANCE).",
        "ELONGATION CORRECTION: CORRECT THEORETICAL ELONGATION FOR ACTUAL TESTED Es & STRAND AREA A_p AS dL_corr = dL_th x (Es_th*Ap_th)/(Es_act*Ap_act).",
        "ACCEPTANCE PROTOCOL: MEASURED ELONGATION SHALL BE WITHIN +/-5% OF CORRECTED VALUE. IF OUTSIDE LIMIT: (a) RECALIBRATE JACK & GAUGE; (b) VERIFY STRAND Es/AREA & FRICTION LOSS; (c) REFER TO DESIGN CONSULTANT BEFORE FURTHER STRESSING.",
        "GROUTING & SEALING: GROUT WITH NON-SHRINK CEMENT GROUT (W/C <= 0.40) WITHIN 7 DAYS OF STRESSING & SEAL POCKETS FLUSH WITH EPOXY MORTAR.",
    ]
    sheet.draw_notes_block(630.0, 574.0, notes_sup02, title="NOTES:-", max_chars=52, line_step_mm=3.55, h_txt=1.65)

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-PSC-SUP-02"
    tb["sheet_title"] = f"PT CABLE PROFILE FOR PSC I-GIRDER (SH-1 OF 2)\nELEVATION, PLAN, 21-STA ORDINATES & ELONGATION\n(SPAN 1x{L_exp/1000.0:.1f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized PSC I-Girder Superstructure Sheet 02 (PT Cable Profile SH-1)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="02_PSC_IGirder_SUP_SH02_PT_Cable_Profile_SH01_Ordinates_Elongation")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_psc_igirder_sup_sh02(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
