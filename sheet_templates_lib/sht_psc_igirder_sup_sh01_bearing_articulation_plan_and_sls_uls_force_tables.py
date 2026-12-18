# -*- coding: utf-8 -*-
"""Standardized Sheet Template: PSC I-Girder Bridge — Superstructure Sheet 01 (`K-293` / `K-295` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_psc_igirder_sup_sh01_bearing_articulation_plan_and_sls_uls_force_tables.py`
  - Bridge Type : Precast Post-Tensioned PSC I-Girder Bridge (`PSCI`)
  - Sheet Role  : Superstructure Sheet 01 of 10 — Spherical / POT-PTFE Bearing Articulation Layout (`1:100`), Full 20-Row 3-Tier SLS/ULS Force-Translation-Rotation Tables (`B1..B4 x LC-1..LC-5`), Vector Graphical `LEGEND:-`, Boxed `GENERAL DATA:`, and Complete 12-Point IRC:83/MoRTH Notes
  - Reference   : `01_BEARING_FORCE` (`10/10` HD images audited, `K-299` 1-to-1 upgraded!)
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


def _draw_bearing_articulation_symbol(vp: Any, cx: float, cy: float, code: str, sz: float = 560.0) -> None:
    """Draws bold IRC:83 articulation symbol with thick-shaft arrows starting outside circle gap: FX, TG, LG, FR."""
    r = 0.34 * sz
    gap = 0.42 * sz
    arm = 0.92 * sz
    aw = 0.28 * sz
    ah = 0.14 * sz
    vp.circle(cx, cy, r, layer="CONC_CUT")
    c = code.upper()
    if c == "FX":
        # Fixed bearing: solid inner cross + concentric double ring
        vp.circle(cx, cy, 0.18 * sz, layer="CONC_EDGE")
        vp.seg(cx - r, cy, cx + r, cy, layer="CONC_CUT")
        vp.seg(cx, cy - r, cx, cy + r, layer="CONC_CUT")
    else:
        vp.seg(cx - r, cy, cx + r, cy, layer="CONC_FINE")
        vp.seg(cx, cy - r, cx, cy + r, layer="CONC_FINE")
    if c in ("LG", "FR"):
        for sgn in (-1.0, 1.0):
            xs = cx + sgn * gap
            xt = cx + sgn * arm
            vp.seg(xs, cy, xt - sgn * aw * 0.7, cy, layer="CONC_CUT")
            vp.filled_poly([(xt, cy), (xt - sgn * aw, cy + ah), (xt - sgn * aw, cy - ah)])
    if c in ("TG", "FR"):
        for sgn in (-1.0, 1.0):
            ys = cy + sgn * gap
            yt = cy + sgn * arm
            vp.seg(cx, ys, cx, yt - sgn * aw * 0.7, layer="CONC_CUT")
            vp.filled_poly([(cx, yt), (cx + ah, yt - sgn * aw), (cx - ah, yt - sgn * aw)])


def _draw_paper_bearing_symbol(sheet: ConsultantSheet, cx: float, cy: float, code: str, r_mm: float = 1.85) -> None:
    """Draws crisp vector bearing articulation icon directly in paper mm inside the graphical LEGEND table."""
    gap = r_mm * 1.25
    arm = r_mm * 2.85
    aw = r_mm * 0.92
    ah = r_mm * 0.46
    sheet.paper_circle(cx, cy, r_mm, layer="CONC_CUT")
    c = code.upper()
    if c == "FX":
        sheet.paper_circle(cx, cy, 0.52 * r_mm, layer="CONC_EDGE")
        sheet.paper_poly([(cx - r_mm, cy), (cx + r_mm, cy)], closed=False, layer="CONC_CUT")
        sheet.paper_poly([(cx, cy - r_mm), (cx, cy + r_mm)], closed=False, layer="CONC_CUT")
    else:
        sheet.paper_poly([(cx - r_mm, cy), (cx + r_mm, cy)], closed=False, layer="CONC_FINE")
        sheet.paper_poly([(cx, cy - r_mm), (cx, cy + r_mm)], closed=False, layer="CONC_FINE")
    if c in ("LG", "FR"):
        for sgn in (-1.0, 1.0):
            xs = cx + sgn * gap
            xt = cx + sgn * arm
            sheet.paper_poly([(xs, cy), (xt - sgn * aw * 0.65, cy)], closed=False, layer="CONC_CUT")
            sheet.paper_filled_poly([(xt, cy), (xt - sgn * aw, cy + ah), (xt - sgn * aw, cy - ah)])
    if c in ("TG", "FR"):
        for sgn in (-1.0, 1.0):
            ys = cy + sgn * gap
            yt = cy + sgn * arm
            sheet.paper_poly([(cx, ys), (cx, yt - sgn * aw * 0.65)], closed=False, layer="CONC_CUT")
            sheet.paper_filled_poly([(cx, yt), (cx + ah, yt - sgn * aw), (cx - ah, yt - sgn * aw)])


def build_psc_igirder_sup_sh01(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "01_PSC_IGirder_SUP_SH01_Bearing_Articulation_And_SLS_ULS_Force_Tables",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized PSC I-Girder Superstructure Sheet 01 (Bearing Forces & Articulation)."""
    P = _deep_merge(DEFAULT_PARAMS, params)
    spans = [float(s) for s in (P.get("spans_exp_mm") or [45000.0])]
    L_exp = spans[0]
    e_brg = float(P["e_brg_abut_mm"])
    L_c2c = L_exp - 2.0 * e_brg
    W = float(P["deck_width_mm"])
    nG = max(2, int(P["n_girders"]))
    sp_g = float(P["girder_spacing_mm"])

    k_sp = L_c2c / 43500.0
    bf = P.get("bearing_forces") or {}
    def _sc(val: float, key: str = "") -> str:
        v = float(bf.get(key, val * k_sp)) if key else (val * k_sp)
        return f"{int(round(v))}" if abs(v - round(v)) < 0.05 else f"{v:.1f}"

    dx_ir = int(round(max(12.0, 15.0 * k_sp)))
    dx_rv = int(round(max(28.0, 35.0 * k_sp)))
    dy_ir = 5
    dy_rv = 20

    sheet = ConsultantSheet(sheet_id="PSC_IGIRDER_SUP_SH01", paper="A1", base_scale=100.0)

    # =========================================================================
    # VIEW 1: PLAN SHOWING ARRANGEMENT OF BEARINGS (Top Full-Width, 1:100)
    # =========================================================================
    v_pl = sheet.add_viewport(
        "Plan_Showing_Arrangement_of_Bearings",
        origin_paper_mm=(165.0, 446.0),
        view_scale=100.0,
        crop_box_paper_mm=(16.0, 344.0, 825.0, 582.0),
    )
    # Exact grid bubbles meeting top of vertical centerlines cleanly
    y_bub = 0.5 * W + 6200.0
    v_pl.oval_grid_bubble(0.0, y_bub, "A1")
    v_pl.oval_grid_bubble(L_exp, y_bub, "A2")
    v_pl.centerline(0.0, -0.5 * W - 1100.0, 0.0, y_bub - 420.0)
    v_pl.centerline(L_exp, -0.5 * W - 1100.0, L_exp, y_bub - 420.0)
    v_pl.centerline(e_brg, -0.5 * W - 900.0, e_brg, 0.5 * W + 3800.0)
    v_pl.centerline(L_exp - e_brg, -0.5 * W - 900.0, L_exp - e_brg, 0.5 * W + 3800.0)

    v_pl.axis_pointer(0.0, 0.5 * W + 5100.0, "OF EXP. JOINT", side="R", len_paper=6.5, cl_symbol=True)
    v_pl.axis_pointer(L_exp, 0.5 * W + 5100.0, "OF EXP. JOINT", side="L", len_paper=6.5, cl_symbol=True)
    v_pl.axis_pointer(e_brg, 0.5 * W + 2100.0, "OF BEARING", side="R", len_paper=6.0, cl_symbol=True)
    v_pl.axis_pointer(L_exp - e_brg, 0.5 * W + 2100.0, "OF BEARING", side="L", len_paper=6.0, cl_symbol=True)

    # Deck outline + horizontal centerlines
    v_pl.rect(20.0, -0.5 * W, L_exp - 40.0, W, layer="CONC_CUT")
    v_pl.centerline(-4600.0, 0.0, 20.0, 0.0)
    v_pl.text(-4900.0, 0.0, "C/L OF DECK", h_paper=2.15, layer="TEXT_BOLD", align="MC", rot=90.0)

    # Clear dimension chains without ext-line overlap on centerlines
    v_pl.dim_h(0.0, L_exp, 0.5 * W + 4500.0, 0.5 * W + 150.0, suffix="EXP. JOINT TO EXP. JOINT")
    v_pl.dim_h(e_brg, L_exp - e_brg, 0.5 * W + 2950.0, 0.5 * W + 150.0, suffix="(C/C OF BEARING)")
    v_pl.dim_h(0.0, e_brg, -0.5 * W - 1150.0, -0.5 * W, outboard_side="L")
    v_pl.dim_h(L_exp - e_brg, L_exp, -0.5 * W - 1150.0, -0.5 * W, outboard_side="R")
    v_pl.dim_v(-2250.0, -0.5 * W, 0.5 * W, 20.0, suffix="DECK WIDTH", short_outboard=False)

    g_ys = [-0.5 * (nG - 1) * sp_g + i * sp_g for i in range(nG)]
    mid_idx = nG // 2
    for gi, gy in enumerate(g_ys):
        v_pl.centerline(20.0, gy, L_exp + 4800.0, gy)
        v_pl.text(L_exp + 5100.0, gy, "C/L OF BEARING", h_paper=1.95, layer="TEXT_STD", align="ML")
        code_a1 = "FX" if gi == mid_idx else "TG"
        code_a2 = "LG" if gi == mid_idx else "FR"
        _draw_bearing_articulation_symbol(v_pl, e_brg, gy, code_a1, sz=580.0)
        _draw_bearing_articulation_symbol(v_pl, L_exp - e_brg, gy, code_a2, sz=580.0)
        v_pl.text(e_brg + 1050.0, gy + 380.0, code_a1, h_paper=3.45, layer="TEXT_BOLD", align="BL")
        v_pl.text(L_exp - e_brg - 1050.0, gy + 380.0, code_a2, h_paper=3.45, layer="TEXT_BOLD", align="BR")

    v_pl.dim_v(L_exp + 1850.0, -0.5 * W, g_ys[0], L_exp - 20.0)
    for i in range(len(g_ys) - 1):
        v_pl.dim_v(L_exp + 1850.0, g_ys[i], g_ys[i + 1], L_exp - 20.0)
    v_pl.dim_v(L_exp + 1850.0, g_ys[-1], 0.5 * W, L_exp - 20.0)
    v_pl.view_title(0.5 * L_exp, -0.5 * W - 2650.0, "PLAN SHOWING ARRANGEMENT OF BEARINGS", "(SCALE 1:100)")

    # =========================================================================
    # VIEWS 2 & 3: FULL 20-ROW 3-TIER SLS & ULS BEARING FORCE TABLES (B1..B4 x LC-1..LC-5)
    # =========================================================================
    tbl_cws = [24.0, 21.0, 21.0, 20.0, 20.0, 22.0, 22.0, 22.0, 22.0, 24.0, 24.0, 24.0]  # sum = 266.0 mm
    hdr_tiers = [
        [("LOAD\nCASE", 1), ("VERTICAL\nFORCE (T)", 2), ("HORIZONTAL\nFORCE (T)", 2), ("TRANSLATION (mm)", 4), ("ROTATION (rad)", 3)],
        [("", 1), ("MAX", 1), ("MIN", 1), ("LONG.\n(HL)", 1), ("TRANS.\n(HT)", 1), ("LONGITUDINAL", 2), ("TRANSVERSE", 2), ("LONGITUDINAL", 2), ("TRANS.", 1)],
        [("NO.", 1), ("(T)", 1), ("(T)", 1), ("(T)", 1), ("(T)", 1), ("IRREV.", 1), ("REV.", 1), ("IRREV.", 1), ("REV.", 1), ("IRREV.", 1), ("REV.", 1), ("(Ry)", 1)],
    ]

    sls_rows: list[Any] = [
        {"banner": "B1 : FIXED BEARING (FX) - 1 NO. / SPAN"},
        ["LC-1", _sc(158, "v_sls_dl_t"), _sc(158), "7.1", "0", "0", "0", "0", "0", "0.005", "0.000", "0.002"],
        ["LC-2", _sc(287, "v_sls_max_t"), _sc(154), "15.1", "0", "0", "0", "0", "0", "0.012", "-0.008", "0.004"],
        ["LC-3", _sc(209), _sc(134), _sc(104.3, "hl_sls_eq_t"), _sc(52), "0", "0", "0", "0", "0.008", "-0.005", "0.003"],
        ["LC-4", _sc(237), _sc(106, "v_sls_min_t"), _sc(32.2), _sc(174, "ht_sls_eq_t"), "0", "0", "0", "0", "0.008", "-0.005", "0.004"],
        ["LC-5", _sc(292), _sc(142), _sc(104.3), _sc(55), "0", "0", "0", "0", "0.012", "-0.008", "0.004"],
        {"banner": "B2 : LONGITUDINAL GUIDED BEARING (LG) - 1 NO. / SPAN"},
        ["LC-1", _sc(158), _sc(158), "0", "0", f"+/-{dx_ir}", f"+/-{dx_rv}", "0", "0", "0.005", "0.000", "0.002"],
        ["LC-2", _sc(287), _sc(154), "0", "0", f"+/-{dx_ir}", f"+/-{dx_rv}", "0", "0", "0.012", "-0.008", "0.004"],
        ["LC-3", _sc(209), _sc(134), "0", _sc(52), f"+/-{dx_ir}", f"+/-{dx_rv}", "0", "0", "0.008", "-0.005", "0.003"],
        ["LC-4", _sc(237), _sc(106), "0", _sc(174), f"+/-{dx_ir}", f"+/-{dx_rv}", "0", "0", "0.008", "-0.005", "0.004"],
        ["LC-5", _sc(292), _sc(142), "0", _sc(174), f"+/-{dx_ir}", f"+/-{dx_rv}", "0", "0", "0.012", "-0.008", "0.004"],
        {"banner": f"B3 : TRANSVERSE GUIDED BEARING (TG) - {nG - 1} NOS. / SPAN"},
        ["LC-1", _sc(158), _sc(158), "7.1", "0", "0", "0", f"+/-{dy_ir}", f"+/-{dy_rv}", "0.005", "0.000", "0.002"],
        ["LC-2", _sc(287), _sc(154), "15.1", "0", "0", "0", f"+/-{dy_ir}", f"+/-{dy_rv}", "0.012", "-0.008", "0.004"],
        ["LC-3", _sc(209), _sc(134), _sc(104.3), "0", "0", "0", f"+/-{dy_ir}", f"+/-{dy_rv}", "0.008", "-0.005", "0.003"],
        ["LC-4", _sc(237), _sc(106), _sc(32.2), "0", "0", "0", f"+/-{dy_ir}", f"+/-{dy_rv}", "0.008", "-0.005", "0.004"],
        ["LC-5", _sc(292), _sc(142), _sc(104.3), "0", "0", "0", f"+/-{dy_ir}", f"+/-{dy_rv}", "0.012", "-0.008", "0.004"],
        {"banner": f"B4 : FREE SLIDING BEARING (FR) - {nG - 1} NOS. / SPAN"},
        ["LC-1", _sc(158), _sc(158), "0", "0", f"+/-{dx_ir}", f"+/-{dx_rv}", f"+/-{dy_ir}", f"+/-{dy_rv}", "0.005", "0.000", "0.002"],
        ["LC-2", _sc(287), _sc(154), "0", "0", f"+/-{dx_ir}", f"+/-{dx_rv}", f"+/-{dy_ir}", f"+/-{dy_rv}", "0.012", "-0.008", "0.004"],
        ["LC-3", _sc(209), _sc(134), "0", "0", f"+/-{dx_ir}", f"+/-{dx_rv}", f"+/-{dy_ir}", f"+/-{dy_rv}", "0.008", "-0.005", "0.003"],
        ["LC-4", _sc(237), _sc(106), "0", "0", f"+/-{dx_ir}", f"+/-{dx_rv}", f"+/-{dy_ir}", f"+/-{dy_rv}", "0.008", "-0.005", "0.004"],
        ["LC-5", _sc(292), _sc(142), "0", "0", f"+/-{dx_ir}", f"+/-{dx_rv}", f"+/-{dy_ir}", f"+/-{dy_rv}", "0.012", "-0.008", "0.004"],
    ]

    uls_rows: list[Any] = [
        {"banner": "B1 : FIXED BEARING (FX) - 1 NO. / SPAN"},
        ["LC-1", _sc(218, "v_uls_dl_t"), _sc(218), "10.0", "0", "0", "0", "0", "0", "0.007", "0.000", "0.003"],
        ["LC-2", _sc(411), _sc(213), "23.0", "0", "0", "0", "0", "0", "0", "0", "0"],
        ["LC-3", _sc(385), _sc(180), _sc(155, "hl_uls_eq_t"), _sc(78), "0", "0", "0", "0", "0.012", "-0.008", "0.005"],
        ["LC-4", _sc(427), _sc(138, "v_uls_min_t"), _sc(47.0), _sc(261, "ht_uls_eq_t"), "0", "0", "0", "0", "0.012", "-0.008", "0.005"],
        ["LC-5", _sc(431, "v_uls_max_t"), _sc(165), _sc(155), _sc(82), "0", "0", "0", "0", "0.016", "-0.010", "0.006"],
        {"banner": "B2 : LONGITUDINAL GUIDED BEARING (LG) - 1 NO. / SPAN"},
        ["LC-1", _sc(218), _sc(218), "0", "0", f"+/-{dx_ir+5}", f"+/-{dx_rv+10}", "0", "0", "0.007", "0.000", "0.003"],
        ["LC-2", _sc(411), _sc(213), "0", "0", f"+/-{dx_ir+5}", f"+/-{dx_rv+10}", "0", "0", "0", "0", "0"],
        ["LC-3", _sc(385), _sc(180), "0", _sc(78), f"+/-{dx_ir+5}", f"+/-{dx_rv+10}", "0", "0", "0.012", "-0.008", "0.005"],
        ["LC-4", _sc(324), _sc(141), "0", _sc(261), f"+/-{dx_ir+5}", f"+/-{dx_rv+10}", "0", "0", "0.012", "-0.008", "0.005"],
        ["LC-5", _sc(431), _sc(165), "0", _sc(261), f"+/-{dx_ir+5}", f"+/-{dx_rv+10}", "0", "0", "0.016", "-0.010", "0.006"],
        {"banner": f"B3 : TRANSVERSE GUIDED BEARING (TG) - {nG - 1} NOS. / SPAN"},
        ["LC-1", _sc(218), _sc(218), "10.0", "0", "0", "0", f"+/-{dy_ir+3}", f"+/-{dy_rv+5}", "0.007", "0.000", "0.003"],
        ["LC-2", _sc(411), _sc(213), "23.0", "0", "0", "0", f"+/-{dy_ir+3}", f"+/-{dy_rv+5}", "0", "0", "0"],
        ["LC-3", _sc(385), _sc(180), _sc(155), "0", "0", "0", f"+/-{dy_ir+3}", f"+/-{dy_rv+5}", "0.012", "-0.008", "0.005"],
        ["LC-4", _sc(427), _sc(138), _sc(47.0), "0", "0", "0", f"+/-{dy_ir+3}", f"+/-{dy_rv+5}", "0.012", "-0.008", "0.005"],
        ["LC-5", _sc(431), _sc(165), _sc(155), "0", "0", "0", f"+/-{dy_ir+3}", f"+/-{dy_rv+5}", "0.016", "-0.010", "0.006"],
        {"banner": f"B4 : FREE SLIDING BEARING (FR) - {nG - 1} NOS. / SPAN"},
        ["LC-1", _sc(218), _sc(218), "0", "0", f"+/-{dx_ir+5}", f"+/-{dx_rv+10}", f"+/-{dy_ir+3}", f"+/-{dy_rv+5}", "0.007", "0.000", "0.003"],
        ["LC-2", _sc(411), _sc(213), "0", "0", f"+/-{dx_ir+5}", f"+/-{dx_rv+10}", f"+/-{dy_ir+3}", f"+/-{dy_rv+5}", "0", "0", "0"],
        ["LC-3", _sc(385), _sc(180), "0", "0", f"+/-{dx_ir+5}", f"+/-{dx_rv+10}", f"+/-{dy_ir+3}", f"+/-{dy_rv+5}", "0.012", "-0.008", "0.005"],
        ["LC-4", _sc(324), _sc(141), "0", "0", f"+/-{dx_ir+5}", f"+/-{dx_rv+10}", f"+/-{dy_ir+3}", f"+/-{dy_rv+5}", "0.012", "-0.008", "0.005"],
        ["LC-5", _sc(431), _sc(165), "0", "0", f"+/-{dx_ir+5}", f"+/-{dx_rv+10}", f"+/-{dy_ir+3}", f"+/-{dy_rv+5}", "0.016", "-0.010", "0.006"],
    ]

    yb_sls = sheet.draw_multitier_table(
        16.0,
        332.0,
        "SUMMARY OF FORCES - SERVICEABILITY LIMIT STATE (SLS)",
        tbl_cws,
        hdr_tiers,
        sls_rows,
        tier_heights_mm=[7.6, 6.8, 5.2],
        row_h_mm=8.8,
        banner_h_mm=6.6,
        h_txt=1.55,
        h_hdr=1.45,
        register_view_id="SLS_Bearing_Force_Table",
    )
    sheet.draw_multitier_table(
        292.0,
        332.0,
        "SUMMARY OF FORCES - ULTIMATE LIMIT STATE (ULS)",
        tbl_cws,
        hdr_tiers,
        uls_rows,
        tier_heights_mm=[7.6, 6.8, 5.2],
        row_h_mm=8.8,
        banner_h_mm=6.6,
        h_txt=1.55,
        h_hdr=1.45,
        register_view_id="ULS_Bearing_Force_Table",
    )

    # Load Case Abbreviation Footer cleanly under tables
    sheet.paper_text(
        16.0,
        yb_sls - 5.2,
        "LOAD CASES:  LC-1 = DL + SIDL   |   LC-2 = MAX. VERTICAL (DL+SIDL+LL)   |   LC-3 = SEISMIC LONGITUDINAL (EQ-L)   |   LC-4 = SEISMIC TRANSVERSE (EQ-T)   |   LC-5 = MAX. COMBINED ENVELOPE",
        h_mm=1.62,
        layer="TEXT_STD",
        align="ML",
    )

    # =========================================================================
    # VIEW 4: COMPLETE 12-POINT NOTES + BOXED GENERAL DATA + GRAPHICAL LEGEND (Right Tower)
    # =========================================================================
    notes_sup01 = [
        "ALL DIMENSIONS ARE IN MILLIMETERS UNLESS OTHERWISE SPECIFIED.",
        "DESIGN, MATERIAL SPECIFICATIONS, FABRICATION & TESTING OF SPHERICAL BEARINGS SHALL CONFORM TO IRC:83 (PART-IV)-2014.",
        "BEARINGS SHALL BE PROCURED ONLY FROM MoRTH / NHAI APPROVED MANUFACTURERS WITH APPROVED SHOP DRAWINGS PRIOR TO FABRICATION.",
        "INSTALLATION & GROUTING OF BEARINGS SHALL BE CARRIED OUT STRICTLY UNDER THE DIRECT SUPERVISION OF MANUFACTURER'S REPRESENTATIVE.",
        "REFER SLS & ULS BEARING FORCE TABLES FOR VERTICAL LOADS, HORIZONTAL LOADS, TRANSLATIONS (IRREVERSIBLE & REVERSIBLE) & ROTATIONS.",
        "BEDDING / PLINTH GROUT MORTAR UNDER MASONRY PLATE SHALL BE HIGH-STRENGTH FREE-FLOWING NON-SHRINK GROUT (MIN. 80 MPa AT 28 DAYS).",
        "MANUFACTURER SHALL SUBMIT ROUTINE & ACCEPTANCE TEST CERTIFICATES PER IRC:83 (PART-IV) PRIOR TO DISPATCH FROM WORKS.",
        "TEMPORARY TRANSIT / ERECTION CLAMPS SHALL BE REMOVED ONLY AFTER GROUT HARDENING & FULL SUPERSTRUCTURE SEATING.",
        "ALL BEARINGS SHALL BE SEATED IN A TRULY HORIZONTAL PLANE ON M45 NON-SHRINK PEDESTALS WITH ACCURATE LINE & LEVEL.",
        "MANUFACTURER SHALL FURNISH A MINIMUM 10-YEAR TROUBLE-FREE PERFORMANCE WARRANTY FROM DATE OF OPENING TO TRAFFIC.",
        "ALL WORKMANSHIP & QUALITY ASSURANCE SHALL CONFORM TO LATEST MoRTH SPECIFICATIONS FOR ROAD & BRIDGE WORKS (SECTION 2000).",
        "CONTRACTOR & BEARING SUPPLIER SHALL JOINTLY VERIFY ANCHOR SLEEVE LOCATIONS IN ABUTMENT CAP, PEDESTAL & PRECAST GIRDER SOFFIT.",
    ]
    yb_notes = sheet.draw_notes_block(572.0, 332.0, notes_sup01, title="NOTES:-", max_chars=74, line_step_mm=3.55, h_txt=1.68)

    # Boxed GENERAL DATA block below NOTES
    gx, gw = 572.0, 250.0
    gy_top = yb_notes - 5.0
    gy_bot = gy_top - 26.0
    sheet.paper_rect(gx, gy_bot, gw, gy_top - gy_bot, layer="CONC_CUT")
    sheet.paper_text(gx + 3.0, gy_top - 4.2, "GENERAL DATA:", h_mm=2.15, layer="TEXT_BOLD", align="ML")
    sheet.paper_poly([(gx + 3.0, gy_top - 5.8), (gx + 38.0, gy_top - 5.8)], closed=False, layer="CONC_CUT")
    sheet.paper_text(gx + 4.0, gy_top - 10.5, "1. SEISMIC ZONE :  ZONE - V (IRC:6)", h_mm=1.72, layer="TEXT_STD", align="ML")
    sheet.paper_text(gx + 4.0, gy_top - 15.2, "2. GRADE OF CONCRETE :  ABUTMENT CAP = M35,  BEARING PEDESTAL = M45,", h_mm=1.72, layer="TEXT_STD", align="ML")
    sheet.paper_text(gx + 10.0, gy_top - 19.6, "PRECAST PSC GIRDER = M50,  CAST-IN-SITU DECK SLAB & X-GIRDERS = M40.", h_mm=1.72, layer="TEXT_STD", align="ML")

    # Graphical LEGEND:- table with 4th VECTOR SYMBOL CELL column below GENERAL DATA
    lx, lw = 572.0, 250.0
    ly_top = gy_bot - 6.0
    l_cws = [24.0, 118.0, 44.0, 64.0]
    l_hdrs = ["CODE", "BEARING TYPE (SPHERICAL)", "SYMBOL", "NO. OF BEARING\n/ SPAN"]
    l_rows = [
        ("FX", "FIXED BEARING (B1 - AT A1 CENTER)", "", "1"),
        ("TG", "TRANSVERSE GUIDED (B3 - AT A1 OUTER)", "", f"{nG - 1}"),
        ("LG", "LONGITUDINAL GUIDED (B2 - AT A2 CENTER)", "", "1"),
        ("FR", "FREE SLIDING BEARING (B4 - AT A2 OUTER)", "", f"{nG - 1}"),
    ]
    sheet.paper_text(lx + 0.5 * lw, ly_top, "LEGEND:-", h_mm=2.35, layer="TEXT_BOLD", align="BC")
    sheet.paper_poly([(lx + 0.5 * lw - 14.0, ly_top - 0.8), (lx + 0.5 * lw + 14.0, ly_top - 0.8)], closed=False, layer="CONC_CUT")
    y_lt = ly_top - 2.4
    lhdr = 7.4
    lrh = 11.2
    y_lhb = y_lt - lhdr
    y_lb = y_lhb - len(l_rows) * lrh
    sheet.paper_rect(lx, y_lb, lw, y_lt - y_lb, layer="CONC_CUT")
    sheet.paper_poly([(lx, y_lhb), (lx + lw, y_lhb)], closed=False, layer="CONC_CUT")
    lxs = [lx]
    for cw in l_cws:
        lxs.append(lxs[-1] + cw)
    for ci, hdr in enumerate(l_hdrs):
        if ci > 0:
            sheet.paper_poly([(lxs[ci], y_lb), (lxs[ci], y_lt)], closed=False, layer="TITLE_GRID")
        hlns = hdr.splitlines()
        ym = 0.5 * (y_lt + y_lhb) + 0.5 * (len(hlns) - 1) * 2.2
        for li, hl in enumerate(hlns):
            sheet.paper_text(0.5 * (lxs[ci] + lxs[ci + 1]), ym - li * 2.2, hl, h_mm=1.58, layer="TEXT_BOLD", align="MC")
    for ri, (code, desc, _, qty) in enumerate(l_rows):
        yr_t = y_lhb - ri * lrh
        yr_b = yr_t - lrh
        ym = 0.5 * (yr_t + yr_b)
        if ri > 0:
            sheet.paper_poly([(lx, yr_t), (lx + lw, yr_t)], closed=False, layer="TITLE_GRID")
        sheet.paper_text(0.5 * (lxs[0] + lxs[1]), ym, code, h_mm=2.10, layer="TEXT_BOLD", align="MC")
        sheet.paper_text(lxs[1] + 2.5, ym, desc, h_mm=1.58, layer="TEXT_STD", align="ML", width_factor=0.84)
        _draw_paper_bearing_symbol(sheet, 0.5 * (lxs[2] + lxs[3]), ym, code, r_mm=1.55)
        sheet.paper_text(0.5 * (lxs[3] + lxs[4]), ym, qty, h_mm=1.85, layer="TEXT_BOLD", align="MC")
    sheet.add_viewport(
        "Bearing_Legend_Table",
        (lx, max(44.0, y_lb)),
        view_scale=100.0,
        crop_box_paper_mm=(lx - 2.0, max(43.0, y_lb - 2.0), lx + lw + 2.0, gy_top + 2.0),
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-PSC-SUP-01"
    tb["sheet_title"] = f"DETAIL OF SPHERICAL BEARING ARTICULATION\n& SLS / ULS REACTION FORCES\n(SPAN 1x{L_exp/1000.0:.1f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized PSC I-Girder Superstructure Sheet 01 (Bearing Forces)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="01_PSC_IGirder_SUP_SH01_Bearing_Articulation_And_SLS_ULS_Force_Tables")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_psc_igirder_sup_sh01(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
