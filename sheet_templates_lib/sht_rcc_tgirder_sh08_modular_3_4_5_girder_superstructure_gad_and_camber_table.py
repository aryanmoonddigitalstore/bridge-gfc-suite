# -*- coding: utf-8 -*-
"""Standardized Sheet Template: Modular 3 / 4 / 5-Girder RCC T-Beam Superstructure GAD & Camber Table (`K-293` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_rcc_tgirder_sh08_modular_3_4_5_girder_superstructure_gad_and_camber_table.py`
  - Bridge Type : Cast-in-Situ Monolithic RCC T-Beam & Slab Bridge (`TBEAM` — Normal Square Modular Series)
  - Sheet Role  : Sheets 08, 09 & 10 — Modular `3-Girder` (`W=8600`), `4-Girder` (`W=12100`), & `5-Girder` (`W=14750`)
                  Superstructure GAD with Standard Snapped Scales, Split Center Girder for Odd `nG`, Exact Sloping
                  `y_sof(x)` Haunch Corners, True Left `350` / Right `300->200` + `25x100` Drip Cantilevers, Bay-by-Bay
                  Cross-Girder Soffits, 4-Line Flared Plan, Table 1 + `L/4` Deflection Diagram + Sec C-C + Ref Drawings
  - Reference   : `GAD Plan and Elevation Sections for 3 / 4 / 5 Girder.dxf` (`216/216` HD sub-crops audited)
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


STD_SCALES = [25.0, 30.0, 40.0, 50.0, 60.0, 75.0, 100.0, 125.0, 150.0]


def _snap_scale(raw: float) -> float:
    for sc in STD_SCALES:
        if sc >= raw - 1e-6:
            return sc
    return STD_SCALES[-1]


MODULAR_VARIANTS: dict[int, dict[str, float]] = {
    3: {"n_girders": 3, "W_mm": 8600.0,  "CW_mm": 7500.0,  "sp_g_mm": 2500.0, "L_cant_mm": 1800.0},
    4: {"n_girders": 4, "W_mm": 12100.0, "CW_mm": 11000.0, "sp_g_mm": 2650.0, "L_cant_mm": 2075.0},
    5: {"n_girders": 5, "W_mm": 14750.0, "CW_mm": 13650.0, "sp_g_mm": 2650.0, "L_cant_mm": 2075.0},
}

MODULAR_TBEAM_DEFAULTS: dict[str, Any] = {
    "n_girders": 3,
    "bridge_at_km": "KM 14+250",
    "L_span_mm": 19050.0,
    "L_eff_mm": 18450.0,
    "ej_gap_mm": 40.0,
    "D_overall_mm": 2000.0,
    "t_slab_mm": 250.0,
    "wearing_coat_mm": 65.0,
    "cb_total_edge_mm": 550.0,  # 50 + 500
    "cb_h_mm": 900.0,
    "bw_mm": 325.0,
    "bf_bot_mm": 625.0,
    "bf_vert_mm": 250.0,
    "bf_splay_mm": 150.0,
    "flare_eb_mm": 900.0,
    "flare_tr_mm": 900.0,
    "diaphragm_thk_mm": 325.0,
    "camber_pct": 2.5,
    "deck_camber_type": "two_way",  # "two_way" | "one_way_left" | "one_way_right"
    "dl_camber_d1_mm": 9,
    "dl_camber_d2_mm": 6,
    "concrete_grade": "M30",
    "titleblock": {
        "client": "EXECUTIVE ENGINEER\nHIGHWAY / BRIDGE DIVISION",
        "project": "STANDARDIZED MODULAR RCC T-BEAM & SLAB\nSUPERSTRUCTURE (NORMAL SQUARE)",
        "consultant": "AAKLAN INFRA CONSULTANCY",
        "consultant_sub": "CIVIL & STRUCTURAL BRIDGE CONSULTANTS\nHISAR, HARYANA | aakalaninfra.com",
        "status": "GOOD FOR CONSTRUCTION",
        "rev": "R0",
        "date": "DECEMBER 2026",
        "drawn_by": "CAD",
        "designed_by": "ENG",
        "checked_by": "SR. ENG",
        "approved_by": "PRINCIPAL",
    },
}


def build_rcc_tgirder_modular_gad(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Modular `3 / 4 / 5`-Girder RCC T-Beam Superstructure GAD Sheet (Sheets 08, 09, or 10)."""
    raw = dict(params or {})
    nG = int(raw.get("n_girders", 3))
    preset = MODULAR_VARIANTS.get(nG, MODULAR_VARIANTS[3])
    P = _deep_merge(_deep_merge(MODULAR_TBEAM_DEFAULTS, preset), raw)
    nG = max(2, int(P["n_girders"]))
    sp_g = float(P["sp_g_mm"])
    L_cant = float(P.get("L_cant_mm", 1800.0))
    W = float(raw["W_mm"]) if "W_mm" in raw else ((nG - 1) * sp_g + 2.0 * L_cant)
    cb_edge = float(P["cb_total_edge_mm"])
    CW = W - 2.0 * cb_edge
    L_span, L_eff = float(P["L_span_mm"]), float(P["L_eff_mm"])
    e_brg = 0.5 * (L_span - L_eff)  # 300 mm (280 girder end + 20 half ej gap)
    ej_half = 0.5 * float(P["ej_gap_mm"])
    D = float(P["D_overall_mm"])
    ts, wc = float(P["t_slab_mm"]), float(P["wearing_coat_mm"])
    bw, bf_w = float(P["bw_mm"]), float(P["bf_bot_mm"])
    bf_v, bf_s = float(P["bf_vert_mm"]), float(P["bf_splay_mm"])
    fl_1, fl_2 = float(P["flare_eb_mm"]), float(P["flare_tr_mm"])
    dia_t = float(P["diaphragm_thk_mm"])
    cb_h = float(P["cb_h_mm"])
    s_cam = float(P["camber_pct"]) / 100.0
    cam_mode = str(P.get("deck_camber_type", "two_way")).strip().lower()

    def _y_road(x: float) -> float:
        if cam_mode == "one_way_left":
            return s_cam * (x + 0.5 * CW) - s_cam * 0.5 * CW
        if cam_mode == "one_way_right":
            return -s_cam * (x + 0.5 * CW) + s_cam * 0.5 * CW
        return -s_cam * abs(x)

    def _y_slab_top(x: float) -> float:
        return _y_road(x) - wc

    def _y_sof(x: float) -> float:
        return _y_slab_top(x) - ts

    if not stem:
        idx_sh = {3: "08", 4: "09", 5: "10"}.get(nG, "08")
        stem = f"{idx_sh}_RCC_TGirder_Modular_{nG}Girder_Superstructure_GAD_And_Camber_Table"

    sheet = ConsultantSheet(sheet_id=f"RCC_TBEAM_MODULAR_{nG}G_GAD", paper="A1", base_scale=50.0)

    # =========================================================================
    # VIEW 1: SECTIONAL ELEVATION A-A (Snapped Scale `1:50`, `900|900` from `x_g0=20`, Connected Flares, `[X]` EJ, Hatched WC!)
    # =========================================================================
    sc_el = _snap_scale(max(50.0, L_span / 450.0))
    v_el = sheet.add_viewport(
        "Sectional_Elevation_AA",
        origin_paper_mm=(44.0, 488.0),
        view_scale=sc_el,
        crop_box_paper_mm=(12.0, 424.0, 558.0, 582.0),
    )
    x_g0, x_g1 = ej_half, L_span - ej_half
    xf1_l, xf2_l = x_g0 + fl_1, x_g0 + fl_1 + fl_2
    xf1_r, xf2_r = x_g1 - fl_1, x_g1 - fl_1 - fl_2

    # Superstructure concrete silhouette (internal cut A-A -> NO blank barrier wall!)
    v_el.poly([(x_g0, 0.0), (x_g1, 0.0), (x_g1, D), (x_g0, D)], closed=True, layer="CONC_CUT")
    # 45-deg Hatched 65mm Wearing Coat + `[X]` Expansion Joint Pockets at BOTH ends!
    wc_poly = [(x_g0 + 180.0, D), (x_g1 - 180.0, D), (x_g1 - 180.0, D + wc), (x_g0 + 180.0, D + wc)]
    v_el.poly(wc_poly, closed=True, layer="CONC_FINE")
    v_el.ansi31_hatch_poly(wc_poly, pitch_paper=1.2)
    for x_ej in (x_g0, x_g1 - 180.0):
        v_el.rect(x_ej, D - 130.0, 180.0, 130.0, layer="CONC_FINE")
        v_el.seg(x_ej, D - 130.0, x_ej + 180.0, D, layer="CONC_FINE")
        v_el.seg(x_ej, D, x_ej + 180.0, D - 130.0, layer="CONC_FINE")
    v_el.leader(x_g0 + 90.0, D - 65.0, x_g0 - 520.0, D + 420.0, ["POCKET FOR EXP. JOINT", "(REFER NOTE 6)"], side="L", h_paper=1.5)

    # Deck soffit (`250`), bottom bulb (`250` + `150` splay), & CONNECTED top/bottom flare transition lines!
    v_el.seg(x_g0, D - ts, x_g1, D - ts, layer="CONC_FINE")
    v_el.seg(xf2_l, bf_v, xf2_r, bf_v, layer="CONC_FINE")
    v_el.seg(xf2_l, bf_v + bf_s, xf2_r, bf_v + bf_s, layer="CONC_FINE")
    v_el.seg(xf2_l, D - ts - 150.0, xf2_r, D - ts - 150.0, layer="CONC_FINE")
    # Left & Right End-Block Vertical & Connected Diagonal Flare Lines
    for xf1, xf2 in ((xf1_l, xf2_l), (xf1_r, xf2_r)):
        v_el.seg(xf1, 0.0, xf1, D - ts, layer="CONC_EDGE")
        v_el.seg(xf2, bf_v + bf_s, xf2, D - ts - 150.0, layer="CONC_EDGE")
        v_el.seg(xf1, D - ts, xf2, D - ts - 150.0, layer="CONC_EDGE")
        v_el.seg(xf1, bf_v, xf2, bf_v + bf_s, layer="CONC_EDGE")

    # End & Intermediate Cross Girders + Closed Bearing Pads + Centerlines!
    for xb in (e_brg, L_span - e_brg):
        v_el.rect(xb - 0.5 * dia_t, 250.0, dia_t, D - ts - 250.0, layer="CONC_CUT")
        v_el.rect(xb - 200.0, -70.0, 400.0, 70.0, layer="BEARING_STEEL")
        v_el.seg(xb - 200.0, -70.0, xb + 200.0, 0.0, layer="CONC_FINE")
        v_el.seg(xb - 200.0, 0.0, xb + 200.0, -70.0, layer="CONC_FINE")
        v_el.centerline(xb, -380.0, xb, D + 1150.0)
        v_el.text(xb, -450.0, "C/L BRG.", h_paper=1.55, layer="TEXT_BOLD", align="TC")
    v_el.rect(0.5 * L_span - 0.5 * dia_t, 250.0, dia_t, D - ts - 250.0, layer="CONC_CUT")
    v_el.centerline(0.5 * L_span, -260.0, 0.5 * L_span, D + 1480.0)
    v_el.symmetry_flag(0.5 * L_span, D + 1350.0, h_paper=3.2)
    v_el.text(0.5 * L_span, D + 1580.0, "C/L SYM. & MID-SPAN", h_paper=1.6, layer="TEXT_BOLD", align="BC")

    # Complete Dimension Chains (`280`, `900|900` BOTH ends from `x_g0`/`x_g1`, `18450 EFF. SPAN`, `19050 C/C EXP. JOINT`, `2000`, `250`, `325`)!
    v_el.dim_h(x_g0, xf1_l, D + 380.0, D)
    v_el.dim_h(xf1_l, xf2_l, D + 380.0, D)
    v_el.dim_h(xf2_r, xf1_r, D + 380.0, D)
    v_el.dim_h(xf1_r, x_g1, D + 380.0, D)
    v_el.dim_h(e_brg, L_span - e_brg, D + 740.0, D, suffix="EFF. SPAN (C/C BRG)")
    v_el.dim_h(0.0, L_span, D + 1120.0, D, suffix="C/C EXP. JOINT")
    v_el.dim_h(x_g0, e_brg, -220.0, 0.0, outboard_side="L")
    v_el.dim_h(0.5 * L_span - 0.5 * dia_t, 0.5 * L_span + 0.5 * dia_t, -220.0, 250.0)
    v_el.dim_v(-320.0, 0.0, D, x_g0)
    v_el.dim_v(L_span + 320.0, 0.0, 250.0, x_g1)
    v_el.view_title(0.5 * L_span, -820.0, "SECTIONAL ELEVATION A-A", f"(SCALE 1:{int(sc_el)})", title_h_paper=2.55)

    # =========================================================================
    # VIEW 2: SUPERSTRUCTURE FRAMING PLAN (Snapped Scale, ALL 4 Dashed Lines/Girder, Cuts A-A / Dog-Leg B-B / C-C, Spout!)
    # =========================================================================
    sc_pl = _snap_scale(max(50.0, W / 118.0, L_span / 450.0))
    v_pl = sheet.add_viewport(
        "Superstructure_Framing_Plan",
        origin_paper_mm=(44.0, 326.0),
        view_scale=sc_pl,
        crop_box_paper_mm=(12.0, 232.0, 558.0, 422.0),
    )
    v_pl.rect(x_g0, -0.5 * W, x_g1 - x_g0, W, layer="CONC_CUT")
    v_pl.seg(x_g0, 0.5 * CW, x_g1, 0.5 * CW, layer="CONC_EDGE")
    v_pl.seg(x_g0, -0.5 * CW, x_g1, -0.5 * CW, layer="CONC_EDGE")
    v_pl.centerline(0.5 * L_span, -0.5 * W - 580.0, 0.5 * L_span, 0.5 * W + 680.0)
    v_pl.symmetry_flag(0.5 * L_span, 0.5 * W + 480.0, h_paper=3.2)
    g_ys = [0.5 * (nG - 1) * sp_g - i * sp_g for i in range(nG)]
    for gi, gy in enumerate(g_ys):
        v_pl.centerline(x_g0 - 320.0, gy, x_g1 + 320.0, gy)
        # ALL 4 dashed lines per girder: outer full-length ±0.5*bf_w (`625 typ`) PLUS inner web ±0.5*bw (`325 typ`) flaring across `[xf1, xf2]`!
        for sgn in (-1.0, 1.0):
            v_pl.seg(x_g0, gy + sgn * 0.5 * bf_w, x_g1, gy + sgn * 0.5 * bf_w, layer="CONC_HIDDEN")
            v_pl.poly([
                (xf1_l, gy + sgn * 0.5 * bf_w), (xf2_l, gy + sgn * 0.5 * bw),
                (xf2_r, gy + sgn * 0.5 * bw), (xf1_r, gy + sgn * 0.5 * bf_w),
            ], closed=False, layer="CONC_HIDDEN")
        for xb in (e_brg, L_span - e_brg):
            v_pl.rect(xb - 250.0, gy - 200.0, 500.0, 400.0, layer="BEARING_STEEL")
        if gi == 0:
            v_pl.text(0.28 * L_span, gy + 0.5 * bf_w + 180.0, "C/L OF GIRDER (625 TYP. / 325 WEB)", h_paper=1.45, align="BC")

    for xd in (e_brg, 0.5 * L_span, L_span - e_brg):
        v_pl.rect(xd - 0.5 * dia_t, g_ys[-1] - 0.5 * bf_w, dia_t, g_ys[0] - g_ys[-1] + bf_w, layer="CONC_HIDDEN")
    # Drainage Spouts on low kerb line `@ 5000 c/c`
    for x_sp in (4500.0, 9500.0, 14500.0):
        v_pl.circle(x_sp, -0.5 * CW + 140.0, 110.0, layer="CONC_FINE")
    v_pl.leader(4500.0, -0.5 * CW + 140.0, 3200.0, -0.5 * W - 620.0, "DRAINAGE SPOUTS @ 5000 C/C", side="L", h_paper=1.45)

    # ALL 3 Section-Cut Markers (`A-A`, dog-leg `B-B`, `C-C`)!
    v_pl.section_cut_arrow(3600.0, 0.0, "A", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.4)
    v_pl.section_cut_arrow(L_span - 3600.0, 0.0, "A", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.4)
    v_pl.section_cut_arrow(e_brg + 2600.0, 0.5 * W + 520.0, "B", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.4)
    v_pl.section_cut_arrow(0.5 * L_span + 1600.0, -0.5 * W - 520.0, "B", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.4)
    v_pl.section_cut_arrow(xf1_l, -0.5 * W + 450.0, "C", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.2)

    v_pl.dim_h(x_g0, xf1_l, 0.5 * W + 420.0, 0.5 * W)
    v_pl.dim_h(xf1_l, xf2_l, 0.5 * W + 420.0, 0.5 * W)
    v_pl.dim_v(-550.0, -0.5 * CW, 0.5 * CW, x_g0)
    v_pl.dim_v(-1150.0, -0.5 * W, 0.5 * W, x_g0)
    v_pl.dim_v(x_g1 + 520.0, 0.5 * CW, 0.5 * W, x_g1, text_dy_paper=1.6)
    for bi in range(len(g_ys) - 1):
        v_pl.dim_v(x_g1 + 520.0, g_ys[bi + 1], g_ys[bi], x_g1)
    v_pl.view_title(0.5 * L_span, -0.5 * W - 1150.0, f"PLAN ({nG}-GIRDER SUPERSTRUCTURE, W = {int(W)}mm)", f"(SCALE 1:{int(sc_pl)})", title_h_paper=2.55)

    # =========================================================================
    # VIEW 3: TRANSVERSE SECTION B-B (HALF SUPPORT / HALF MID-SPAN — Snapped Scale, Split Center Girder, True Cantilevers & Exact `y_sof(x)`!)
    # =========================================================================
    sc_tr = _snap_scale(max(40.0, W / 205.0))
    v_bb = sheet.add_viewport(
        "Transverse_Section_BB_Half_Support_Half_MidSpan",
        origin_paper_mm=(165.0, 168.0),
        view_scale=sc_tr,
        crop_box_paper_mm=(12.0, 46.0, 326.0, 228.0),
    )
    g_xs = [-0.5 * (nG - 1) * sp_g + i * sp_g for i in range(nG)]
    yl_t, yr_t = _y_slab_top(-0.5 * W), _y_slab_top(0.5 * W)
    yc_t = _y_slab_top(0.0)
    # TRUE ASYMMETRIC CANTILEVER DECK PROFILE:
    # Left (Support) = `350` constant thickened; Right (Mid-Span) = `300` at outer girder tapering THINNER to `200` at tip + `25x100` drip groove!
    x_og_l = g_xs[0] - 0.5 * bf_w
    x_og_r = g_xs[-1] + 0.5 * bw + 300.0
    deck_pts = [
        (-0.5 * W, yl_t - 350.0), (x_og_l, _y_slab_top(x_og_l) - 350.0),
        (x_og_l + 150.0, _y_sof(x_og_l + 150.0)), (0.0, _y_sof(0.0)),
        (x_og_r, _y_sof(x_og_r)), (x_og_r + 80.0, _y_slab_top(x_og_r + 80.0) - 300.0),
        (0.5 * W - 200.0, yr_t - 200.0), (0.5 * W - 200.0, yr_t - 225.0),
        (0.5 * W - 100.0, yr_t - 225.0), (0.5 * W - 100.0, yr_t - 200.0),
        (0.5 * W, yr_t - 200.0), (0.5 * W, yr_t), (0.0, yc_t), (-0.5 * W, yl_t),
    ]
    v_bb.poly(deck_pts, closed=True, layer="CONC_CUT")
    # Dashed midspan `200->300` outline on left support cantilever + 65mm Wearing Course!
    v_bb.seg(-0.5 * W, yl_t - 200.0, x_og_l, _y_slab_top(x_og_l) - 300.0, layer="CONC_HIDDEN")
    v_bb.poly([(-0.5 * CW, _y_road(-0.5 * CW)), (0.0, _y_road(0.0)), (0.5 * CW, _y_road(0.5 * CW))], closed=False, layer="CONC_FINE")
    # Authentic NJ Crash Barriers + Top Handrail + Wavy Base Construction Joint + Left Drainage Spout!
    for sgn in (-1.0, 1.0):
        xo = sgn * 0.5 * W
        xi = sgn * 0.5 * CW
        yb_c = _y_slab_top(xo)
        v_bb.poly([
            (xo - sgn * 50.0, yb_c), (xi, yb_c), (xi, yb_c + 75.0), (xi + sgn * 175.0, yb_c + 330.0),
            (xo - sgn * 225.0, yb_c + cb_h), (xo - sgn * 75.0, yb_c + cb_h),
        ], closed=True, layer="CONC_CUT")
        # Top pipe railing post
        xp_r = xo - sgn * 150.0
        v_bb.seg(xp_r, yb_c + cb_h, xp_r, yb_c + cb_h + 260.0, layer="CONC_EDGE")
        v_bb.circle(xp_r, yb_c + cb_h + 260.0, 28.0, layer="CONC_EDGE")
    # Inclined drainage spout on left kerb
    v_bb.seg(-0.5 * CW + 80.0, _y_road(-0.5 * CW), -0.5 * CW - 180.0, _y_slab_top(-0.5 * CW) - 520.0, layer="CONC_EDGE")

    # Girders with EXACT `y_sof(x)` sloping haunch corners + explicit SPLIT CENTER GIRDER for Odd `nG in (3, 5)`!
    for gx in g_xs:
        yb = _y_slab_top(gx) - (D - wc)
        if gx < -1.0:  # Left half = Support (`625` web + `150x75` haunch)
            xl_h, xr_h = gx - 0.5 * bf_w - 150.0, gx + 0.5 * bf_w + 150.0
            v_bb.poly([
                (gx - 0.5 * bf_w, yb), (gx + 0.5 * bf_w, yb),
                (gx + 0.5 * bf_w, _y_sof(gx + 0.5 * bf_w) - 75.0), (xr_h, _y_sof(xr_h)),
                (xl_h, _y_sof(xl_h)), (gx - 0.5 * bf_w, _y_sof(gx - 0.5 * bf_w) - 75.0),
            ], closed=True, layer="CONC_CUT")
        elif abs(gx) <= 1.0:  # SPLIT CENTER GIRDER (Left = Support `312.5` + `150x75`, Right = Mid-Span `162.5` + `300x150` + bulb)!
            xl_h = gx - 0.5 * bf_w - 150.0
            xr_h = gx + 0.5 * bw + 300.0
            v_bb.poly([
                (gx - 0.5 * bf_w, yb), (gx + 0.5 * bf_w, yb),
                (gx + 0.5 * bf_w, yb + bf_v), (gx + 0.5 * bw, yb + bf_v + bf_s),
                (gx + 0.5 * bw, _y_sof(gx + 0.5 * bw) - 150.0), (xr_h, _y_sof(xr_h)),
                (xl_h, _y_sof(xl_h)), (gx - 0.5 * bf_w, _y_sof(gx - 0.5 * bf_w) - 75.0),
            ], closed=True, layer="CONC_CUT")
        else:  # Right half = Mid-span (`325` web + `300x150` haunch + `625x250+150` bulb)
            xl_h, xr_h = gx - 0.5 * bw - 300.0, gx + 0.5 * bw + 300.0
            v_bb.poly([
                (gx - 0.5 * bf_w, yb), (gx + 0.5 * bf_w, yb),
                (gx + 0.5 * bf_w, yb + bf_v), (gx + 0.5 * bw, yb + bf_v + bf_s),
                (gx + 0.5 * bw, _y_sof(gx + 0.5 * bw) - 150.0), (xr_h, _y_sof(xr_h)),
                (xl_h, _y_sof(xl_h)), (gx - 0.5 * bw, _y_sof(gx - 0.5 * bw) - 150.0),
                (gx - 0.5 * bw, yb + bf_v + bf_s), (gx - 0.5 * bf_w, yb + bf_v),
            ], closed=True, layer="CONC_CUT")
        v_bb.centerline(gx, yb - 240.0, gx, _y_sof(gx) + 80.0)

    # BAY-BY-BAY Cross-Girder Soffit ONLY in clear bays between adjacent girder webs (NEVER slicing solid interior webs!)
    for bi in range(len(g_xs) - 1):
        gl, gr = g_xs[bi], g_xs[bi + 1]
        x1_cg = gl + (0.5 * bf_w if gl < -1.0 else 0.5 * bw)
        x2_cg = gr - (0.5 * bf_w if gr <= 1.0 else 0.5 * bw)
        y1_cg = _y_slab_top(gl) - (D - wc) + 250.0
        y2_cg = _y_slab_top(gr) - (D - wc) + 250.0
        v_bb.seg(x1_cg, y1_cg, x2_cg, y2_cg, layer="CONC_EDGE")

    # Stop bridge CL cleanly ABOVE bottom dim text (zero clash!)
    yb_min = min(_y_slab_top(gx) - (D - wc) for gx in g_xs)
    v_bb.centerline(0.0, yb_min - 180.0, 0.0, cb_h + 620.0)
    v_bb.text(-0.26 * W, yb_min - 150.0, "END SECTION (AT SUPPORT)", h_paper=1.55, layer="TEXT_BOLD", align="TC")
    v_bb.text(0.26 * W, yb_min - 150.0, "INSIDE SECTION (AT MID-SPAN)", h_paper=1.55, layer="TEXT_BOLD", align="TC")
    v_bb.text(-0.22 * CW, _y_road(-0.22 * CW) + 120.0, f"SLOPE {P['camber_pct']:.1f}%", h_paper=1.45, align="BC")
    v_bb.text(0.22 * CW, _y_road(0.22 * CW) + 120.0, f"SLOPE {P['camber_pct']:.1f}%", h_paper=1.45, align="BC")

    v_bb.dim_h(-0.5 * CW, 0.5 * CW, cb_h + 360.0, cb_h, suffix="CARRIAGEWAY")
    v_bb.dim_h(-0.5 * W, 0.5 * W, cb_h + 760.0, cb_h, suffix="OVERALL")
    yb_d = yb_min - 480.0
    v_bb.dim_h(-0.5 * W, g_xs[0], yb_d, yb_min)
    for bi in range(len(g_xs) - 1):
        v_bb.dim_h(g_xs[bi], g_xs[bi + 1], yb_d, yb_min)
    v_bb.dim_h(g_xs[-1], 0.5 * W, yb_d, yb_min)
    v_bb.dim_v(-0.5 * W - 360.0, yl_t - 350.0, yl_t, -0.5 * W)
    v_bb.dim_v(0.5 * W + 360.0, yr_t - 200.0, yr_t, 0.5 * W)
    v_bb.view_title(0.0, yb_d - 420.0, "SECTION B-B (HALF SUPPORT / HALF MID-SPAN)", f"(SCALE 1:{int(sc_tr)})", title_h_paper=2.35)

    # =========================================================================
    # VIEW 4: TABLE 1 (`BRIDGE AT KM` + `hdr_h_mm=10.5`), DOWNWARD `L/4` DEFLECTION DIAGRAM, SEC C-C & NOTES + REF DRAWINGS (Right)
    # =========================================================================
    yb_t1 = sheet.draw_data_table(
        336.0,
        224.0,
        "TABLE 1: SCHEDULE OF DIMENSIONS & DEAD LOAD CAMBER",
        ["BRIDGE\nAT KM", "NO. OF\nGIRDERS", "OVERALL\nWIDTH (m)", "SPAN C/C\nEXP (m)", "EFF. SPAN\n'L' (m)", "DEPTH\n'D' (m)", "CAMBER d1\nAT L/2 (mm)", "CAMBER d2\nAT L/4 (mm)"],
        [26.0, 22.0, 25.0, 27.0, 27.0, 22.0, 32.0, 32.0],
        [[str(P.get("bridge_at_km", "KM 14+250")), f"{nG} NOS", f"{W/1000.0:.2f}", f"{L_span/1000.0:.2f}", f"{L_eff/1000.0:.2f}", f"{D/1000.0:.2f}", f"{int(P['dl_camber_d1_mm'])}", f"{int(P['dl_camber_d2_mm'])}"]],
        row_h_mm=7.4,
        hdr_h_mm=10.5,
        h_txt=1.55,
        register_view_id="Table1_Schedule_Of_Dimensions_And_Camber",
    )

    v_cc = sheet.add_viewport(
        "DL_Deflection_Diagram_And_Section_CC",
        origin_paper_mm=(356.0, 126.0),
        view_scale=30.0,
        crop_box_paper_mm=(334.0, 46.0, 558.0, 192.0),
    )
    # Parabolic Dead Load Deflection Diagram with explicit `L/4 | L/4 | L/4 | L/4` baseline dims!
    v_cc.seg(0.0, 740.0, 4000.0, 740.0, layer="CONC_FINE")
    cam_pts = [(4000.0 * (k / 20.0), 740.0 - 320.0 * 4.0 * (k / 20.0) * (1.0 - k / 20.0)) for k in range(21)]
    v_cc.poly(cam_pts, closed=False, layer="CONC_CUT")
    for kx in range(5):
        v_cc.seg(kx * 1000.0, 740.0, kx * 1000.0, 920.0, layer="DIM_ANNO")
    v_cc.seg(0.0, 860.0, 4000.0, 860.0, layer="DIM_ANNO")
    for kx in range(4):
        v_cc.text((kx + 0.5) * 1000.0, 910.0, "L/4", h_paper=1.65, layer="TEXT_BOLD", align="BC")
    for kx, lbl_d in ((1, "d2"), (2, "d1"), (3, "d2")):
        xx = kx * 1000.0
        yh = 740.0 - 320.0 * (1.0 if kx == 2 else 0.75)
        v_cc.seg(xx, 740.0, xx, yh, layer="DIM_ANNO")
        v_cc.text(xx + 75.0, 0.5 * (740.0 + yh), lbl_d, h_paper=1.8, layer="TEXT_BOLD", align="ML")
    v_cc.text(2000.0, 320.0, "DEAD LOAD DEFLECTION DIAGRAM (PRE-CAMBER UPWARD)", h_paper=1.75, layer="TEXT_BOLD", align="TC")

    # Section C-C (`900 + 900` cantilever thickening `350 -> 300mm` w/ right zigzag break & `VARIES` dim!)
    v_cc.poly([(0.0, -350.0), (900.0, -350.0), (1800.0, -300.0), (3200.0, -300.0), (3200.0, 0.0), (0.0, 0.0)], closed=True, layer="CONC_CUT")
    v_cc.zig_zag_break(3200.0, -360.0, 3200.0, 60.0)
    v_cc.dim_h(0.0, 900.0, -540.0, -350.0)
    v_cc.dim_h(900.0, 1800.0, -540.0, -300.0)
    v_cc.dim_v(-160.0, -350.0, 0.0, 0.0)
    v_cc.dim_v(3380.0, -300.0, 0.0, 3200.0, suffix="VARIES")
    v_cc.view_title(1600.0, -820.0, "SECTION C-C (CANTILEVER END THICKENING)", "(SCALE 1:30)", title_h_paper=2.2)

    yb_nt = sheet.draw_notes_block(
        568.0,
        572.0,
        [
            "ALL DIMENSIONS ARE IN MILLIMETRES UNLESS OTHERWISE SPECIFIED.",
            "DO NOT SCALE THE DRAWING. ONLY WRITTEN DIMENSIONS SHALL BE FOLLOWED.",
            f"CONCRETE IN ALL MONOLITHIC T-BEAM SUPERSTRUCTURE ELEMENTS SHALL BE OF GRADE {P['concrete_grade']} (CRASH BARRIER = M40).",
            "LONGITUDINAL GIRDERS SHALL BE GIVEN AN UPWARD PRE-CAMBER ON ACCOUNT OF DEAD LOAD DEFLECTION AS GIVEN IN TABLE 1.",
            "DRAINAGE SPOUTS SHALL BE SPACED @ 5000mm C/C ALONG LOW GUTTER LINE WITH CONTINUOUS 25x100mm DRIP COURSE UNDER CANTILEVER EDGE.",
            "EXPANSION JOINT POCKET RECESSES SHALL BE PROVIDED AT BOTH DECK ENDS TO SUIT APPROVED STRIP-SEAL EXPANSION JOINT.",
        ],
        max_chars=74,
        line_step_mm=3.9,
        h_txt=1.82,
    )
    sheet.draw_notes_block(
        568.0,
        yb_nt - 10.0,
        [
            "AIC-TBM-MOD-R1 : REINFORCEMENT DETAILS OF LONGITUDINAL MAIN GIRDERS.",
            "AIC-TBM-MOD-R2 : REINFORCEMENT DETAILS OF END & INTERMEDIATE CROSS GIRDERS.",
            "AIC-TBM-MOD-R3 : REINFORCEMENT DETAILS OF DECK SLAB & RCC CRASH BARRIER.",
            "AIC-TBM-BRG-07 : ELASTOMERIC BEARING & PEDESTAL MESH DETAILS.",
        ],
        title="REFERENCE DRAWINGS:-",
        max_chars=74,
        line_step_mm=3.8,
        h_txt=1.78,
    )

    tb = dict(P.get("titleblock") or {})
    idx_drg = {3: "08", 4: "09", 5: "10"}.get(nG, "08")
    tb["drg_no"] = f"AIC-TBM-MOD-{idx_drg}"
    tb["sheet_title"] = f"RCC T-BEAM & SLAB SUPERSTRUCTURE ({nG}-GIRDER)\nGENERAL ARRANGEMENT & CAMBER SCHEDULE\n(SPAN {L_span/1000.0:.2f}m, WIDTH {W/1000.0:.2f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Modular 3 / 4 / 5-Girder RCC T-Beam Superstructure GAD")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--n-girders", type=int, default=3, choices=[2, 3, 4, 5, 6])
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    if "n_girders" not in ov:
        ov["n_girders"] = args.n_girders
    print(json.dumps(build_rcc_tgirder_modular_gad(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
