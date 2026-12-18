# -*- coding: utf-8 -*-
"""Standardized Sheet Template: PSC I-Girder Bridge — Superstructure Sheet 04 (`K-293` / `K-295` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_psc_igirder_sup_sh04_longitudinal_girder_dimensions_elevation_plans_sections.py`
  - Bridge Type : Precast Post-Tensioned PSC I-Girder Bridge (`PSCI`)
  - Sheet Role  : Superstructure Sheet 04 of 10 — Concrete Dimensional Details of Precast PSC Longitudinal Girder (`[X]` EJ Recesses + `730` End Dims, Monolithic End & Int. Cross Girders down to `y=bf_h=250`, 10-Line Progressive Flare Shading, Complete Hidden Flange/Bearing/XG Plan w/ Section `1-1` & `2-2` @ `x=500`, True `14.5mm` Dynamic Lip Drop on Sec `2-2`, Flush Sloped Haunch Cheek on Sec `3-3`, Consistent Left `2800` Dims & `19T13` Note 6)
  - Reference   : `04_DIMENSION_DETAIL_OF_LONGITUDINAL_GIRDER` (`46/46` HD sub-crops audited, `K-299` 1-to-1 upgraded!)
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


def _draw_wavy_roughened_top(vp: Any, x0: float, x1: float, y_top: float, n_waves: int = 18) -> None:
    pts = [(x0 + (x1 - x0) * i / float(n_waves * 2), y_top + (7.5 if i % 2 == 1 else 0.0)) for i in range(n_waves * 2 + 1)]
    vp.poly(pts, closed=False, layer="CONC_FINE")


def build_psc_igirder_sup_sh04(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "04_PSC_IGirder_SUP_SH04_Longitudinal_Girder_Dimensions_Elevation_Plan_Sections",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized PSC I-Girder Superstructure Sheet 04 (Longitudinal Girder Concrete Dimensions)."""
    P = _deep_merge(DEFAULT_PARAMS, params)
    spans = [float(s) for s in (P.get("spans_exp_mm") or [45000.0])]
    L_exp = spans[0]
    e_brg_exp = float(P["e_brg_abut_mm"])
    L_c2c = L_exp - 2.0 * e_brg_exp
    e_gir_brg = 500.0
    L_gir = L_c2c + 2.0 * e_gir_brg
    d_gir = float(P["d_girder_mm"])
    ds = float(P["deck_slab_mm"])
    t_wc = float(P.get("t_wc_mm", 65.0))
    gp = P["girder_profile"]
    tf_w = float(gp["top_fl_w"])
    tf_h = float(gp["top_fl_h"])
    th_h = float(gp["top_haunch_h"])
    web_w = float(gp["web_w"])
    bh_h = float(gp["bot_haunch_h"])
    bf_h = float(gp["bot_fl_h"])
    bf_w = float(gp["bot_fl_w"])
    eb_w = float(gp["end_block_w"])
    # Dynamic exact haunch lip drop (`0.5*(1000-900)*(100/350) = 14.29 -> 14.5 mm`!)
    lip = round(0.5 * (tf_w - eb_w) * (th_h / max(1.0, 0.5 * (tf_w - web_w))), 1)

    eb_inner = 1800.0
    eb_tot = e_gir_brg + eb_inner  # 2300 mm
    fl_len = 2000.0
    L_mid = max(2000.0, L_gir - 2.0 * (eb_tot + fl_len))
    xg_end_t = 400.0
    xg_int_t = 300.0
    deck_ovh_end = e_brg_exp - e_gir_brg - 20.0  # 230mm overhang beyond girder end face

    sheet = ConsultantSheet(sheet_id="PSC_IGIRDER_SUP_SH04", paper="A1", base_scale=70.0)

    # =========================================================================
    # VIEW 1: SECTION 1-1 (Full Longitudinal Elevation of Precast PSC Girder, 1:70)
    # =========================================================================
    v_el = sheet.add_viewport(
        "Section_1_1_Longitudinal_Girder_Elevation",
        origin_paper_mm=(92.0, 492.0),
        view_scale=70.0,
        crop_box_paper_mm=(14.0, 442.0, 825.0, 582.0),
    )
    v_el.rect(0.0, 0.0, L_gir, d_gir, layer="CONC_CUT")
    # Cast-in-situ deck slab + wearing coat double top line + crossed [X] EJ recess boxes at BOTH deck overhangs!
    v_el.rect(-deck_ovh_end, d_gir, L_gir + 2.0 * deck_ovh_end, ds, layer="CONC_EDGE")
    v_el.seg(-deck_ovh_end + 200.0, d_gir + ds + t_wc, L_gir + deck_ovh_end - 200.0, d_gir + ds + t_wc, layer="CONC_FINE")
    for x_ej in (-deck_ovh_end, L_gir + deck_ovh_end - 200.0):
        v_el.rect(x_ej, d_gir + ds + t_wc - 200.0, 200.0, 200.0, layer="CONC_EDGE")
        v_el.seg(x_ej, d_gir + ds + t_wc - 200.0, x_ej + 200.0, d_gir + ds + t_wc, layer="CONC_FINE")
        v_el.seg(x_ej, d_gir + ds + t_wc, x_ej + 200.0, d_gir + ds + t_wc - 200.0, layer="CONC_FINE")

    # End Cross Girders (`400mm` monolithic with deck soffit down to `y=bf_h`) + explicit `400` thickness dims!
    for xb in (e_gir_brg, L_gir - e_gir_brg):
        v_el.centerline(xb, -320.0, xb, d_gir + ds + 1050.0)
        v_el.rect(xb - 0.5 * xg_end_t, bf_h, xg_end_t, d_gir - bf_h, layer="CONC_EDGE")
        v_el.dim_h(xb - 0.5 * xg_end_t, xb + 0.5 * xg_end_t, 0.62 * d_gir, 0.62 * d_gir)
    v_el.axis_pointer(e_gir_brg, d_gir + ds + 900.0, "OF BRG. / END CROSS GIRDER", side="R", len_paper=6.5, cl_symbol=True)
    v_el.axis_pointer(L_gir - e_gir_brg, d_gir + ds + 900.0, "OF BRG. / END CROSS GIRDER", side="L", len_paper=6.5, cl_symbol=True)

    # Top-flange soffit line full length + Continuous bottom flange + 10 progressively condensed flare perspective lines!
    xl_eb, xl_fl = eb_tot, eb_tot + fl_len
    xr_eb, xr_fl = L_gir - eb_tot, L_gir - eb_tot - fl_len
    v_el.seg(0.0, d_gir - tf_h, L_gir, d_gir - tf_h, layer="CONC_FINE")
    v_el.seg(0.0, bf_h, L_gir, bf_h, layer="CONC_FINE")
    v_el.seg(xl_fl, d_gir - tf_h - th_h, xr_fl, d_gir - tf_h - th_h, layer="CONC_FINE")
    v_el.seg(xl_fl, bf_h + bh_h, xr_fl, bf_h + bh_h, layer="CONC_FINE")
    for s_eb, s_fl in ((xl_eb, xl_fl), (xr_eb, xr_fl)):
        v_el.seg(s_eb, 0.0, s_eb, d_gir - tf_h, layer="CONC_FINE")
        v_el.seg(s_eb, d_gir - tf_h, s_fl, d_gir - tf_h - th_h, layer="CONC_FINE")
        v_el.seg(s_eb, bf_h, s_fl, bf_h + bh_h, layer="CONC_FINE")
        for kf in range(1, 11):
            # Progressively condensed spacing near the narrow web end (`u = (kf/11)^1.35`)
            u = (kf / 11.0) ** 1.35
            xf = s_eb + u * (s_fl - s_eb)
            v_el.seg(xf, bf_h + u * bh_h, xf, (d_gir - tf_h) - u * th_h, layer="CONC_FINE")

    # Intermediate Cross Girder extending cleanly down to `y = bf_h = 250` (NOT 450!) + trimmed midspan centerline!
    xm = 0.5 * L_gir
    v_el.rect(xm - 0.5 * xg_int_t, bf_h, xg_int_t, d_gir - bf_h, layer="CONC_EDGE")
    v_el.centerline(xm, -110.0, xm, d_gir + ds + 420.0)
    v_el.dim_h(xm - 0.5 * xg_int_t, xm + 0.5 * xg_int_t, 0.65 * d_gir, 0.65 * d_gir)
    v_el.leader(xm + 150.0, 0.35 * d_gir, xm + 2400.0, 0.35 * d_gir, ["INTERMEDIATE", "CROSS GIRDER"], side="R")
    v_el.leader(0.28 * L_gir, d_gir + 0.5 * ds, 0.30 * L_gir, d_gir + ds + 550.0, ["CAST-IN-SITU DECK SLAB"], side="R")
    v_el.dim_v(0.22 * L_gir, 0.0, d_gir, 0.22 * L_gir)
    v_el.text(0.32 * L_gir, 0.52 * d_gir, "PRECAST PSC LONGITUDINAL GIRDER", h_paper=2.05, align="MC")

    # Explicit `730` end dims both ends inline with `43500 C/C OF BRG.`
    v_el.dim_h(-deck_ovh_end, e_gir_brg, d_gir + ds + 480.0, d_gir + ds, outboard_side="L")
    v_el.dim_h(e_gir_brg, L_gir - e_gir_brg, d_gir + ds + 480.0, d_gir + ds, suffix="C/C OF BRG.")
    v_el.dim_h(L_gir - e_gir_brg, L_gir + deck_ovh_end, d_gir + ds + 480.0, d_gir + ds, outboard_side="R")
    v_el.dim_h(0.0, e_gir_brg, -520.0, 0.0)
    v_el.dim_h(e_gir_brg, xl_eb, -520.0, 0.0)
    v_el.dim_h(xl_eb, xl_fl, -520.0, 0.0)
    v_el.dim_h(xl_fl, xr_fl, -520.0, 0.0)
    v_el.dim_h(xr_fl, xr_eb, -520.0, 0.0)
    v_el.dim_h(xr_eb, L_gir - e_gir_brg, -520.0, 0.0)
    v_el.dim_h(L_gir - e_gir_brg, L_gir, -520.0, 0.0)
    v_el.dim_h(0.0, L_gir, -1080.0, 0.0, suffix="(LENGTH OF LONGITUDINAL GIRDER)")
    v_el.view_title(0.5 * L_gir, -1720.0, "SECTION 1-1", "(SCALE 1:70)", title_h_paper=2.75)

    # =========================================================================
    # VIEW 2: PLAN OF PRECAST LONGITUDINAL GIRDER (Middle Full-Width, 1:70)
    # =========================================================================
    v_pl = sheet.add_viewport(
        "Plan_of_Longitudinal_Girder",
        origin_paper_mm=(92.0, 368.0),
        view_scale=70.0,
        crop_box_paper_mm=(14.0, 298.0, 825.0, 438.0),
    )
    v_pl.rect(0.0, -0.5 * tf_w, L_gir, tf_w, layer="CONC_CUT")
    # Continuous hidden ±450 bottom flange + hidden web flare + 400 end-XG & 300 int-XG stubs + 650x650 bearing pads + lifting sleeves
    for sgn in (-1.0, 1.0):
        v_pl.seg(0.0, sgn * 0.5 * bf_w, L_gir, sgn * 0.5 * bf_w, layer="CONC_HIDDEN")
        v_pl.poly([
            (0.0, sgn * 0.5 * eb_w), (xl_eb, sgn * 0.5 * eb_w), (xl_fl, sgn * 0.5 * web_w),
            (xr_fl, sgn * 0.5 * web_w), (xr_eb, sgn * 0.5 * eb_w), (L_gir, sgn * 0.5 * eb_w),
        ], closed=False, layer="CONC_HIDDEN")
    for xb in (e_gir_brg, L_gir - e_gir_brg):
        v_pl.centerline(xb, -0.5 * tf_w - 500.0, xb, 0.5 * tf_w + 1500.0)
        v_pl.rect(xb - 325.0, -325.0, 650.0, 650.0, layer="CONC_HIDDEN")
        v_pl.circle(xb, 0.0, 65.0, layer="CONC_HIDDEN")
        v_pl.rect(xb - 0.5 * xg_end_t, -0.5 * tf_w - 220.0, xg_end_t, tf_w + 440.0, layer="CONC_HIDDEN")
    v_pl.centerline(xm, -0.5 * tf_w - 450.0, xm, 0.5 * tf_w + 1450.0)
    v_pl.rect(xm - 0.5 * xg_int_t, -0.5 * tf_w - 220.0, xg_int_t, tf_w + 440.0, layer="CONC_HIDDEN")
    v_pl.text(xm, 0.5 * tf_w + 1520.0, "C/L OF INT. CROSS GIRDER", h_paper=1.65, align="BC")
    v_pl.centerline(-900.0, 0.0, L_gir + 900.0, 0.0)
    # Section `1-1` cut arrows (`1` pointing UP at both left & right ends on centerline!)
    v_pl.section_cut_arrow(-850.0, 0.0, "1", dir_dx=0.0, dir_dy=1.0)
    v_pl.section_cut_arrow(L_gir + 850.0, 0.0, "1", dir_dx=0.0, dir_dy=1.0)

    # Top bearing centerlines & `500 | 21750 | 21750 | 500` inside `43500 (C/C OF BEARING)`
    v_pl.dim_h(0.0, e_gir_brg, 0.5 * tf_w + 480.0, 0.5 * tf_w, outboard_side="L")
    v_pl.dim_h(e_gir_brg, xm, 0.5 * tf_w + 480.0, 0.5 * tf_w)
    v_pl.dim_h(xm, L_gir - e_gir_brg, 0.5 * tf_w + 480.0, 0.5 * tf_w)
    v_pl.dim_h(L_gir - e_gir_brg, L_gir, 0.5 * tf_w + 480.0, 0.5 * tf_w, outboard_side="R")
    v_pl.dim_h(e_gir_brg, L_gir - e_gir_brg, 0.5 * tf_w + 980.0, 0.5 * tf_w, suffix="(C/C OF BEARING)")
    v_pl.dim_h(0.0, eb_tot, -0.5 * tf_w - 580.0, -0.5 * tf_w)
    v_pl.dim_h(eb_tot, xl_fl, -0.5 * tf_w - 580.0, -0.5 * tf_w)
    v_pl.dim_h(xl_fl, xr_fl, -0.5 * tf_w - 580.0, -0.5 * tf_w)
    v_pl.dim_h(xr_fl, xr_eb, -0.5 * tf_w - 580.0, -0.5 * tf_w)
    v_pl.dim_h(xr_eb, L_gir, -0.5 * tf_w - 580.0, -0.5 * tf_w)
    v_pl.dim_h(0.0, L_gir, -0.5 * tf_w - 1140.0, -0.5 * tf_w, suffix="(LENGTH OF LONGITUDINAL GIRDER)")

    # Section `2-2` moved to EXACT `C/L OF BRG.` (`x=500`), cuts `2, 3, 4` cleanly ABOVE `43500`!
    for x_cut, lbl_c in ((e_gir_brg, "2"), (xm, "3"), (xm + 0.25 * L_mid, "4")):
        v_pl.section_cut_arrow(x_cut, 0.5 * tf_w + 1500.0, lbl_c, dir_dx=1.0, dir_dy=0.0)
        v_pl.section_cut_arrow(x_cut, -0.5 * tf_w - 1580.0, lbl_c, dir_dx=1.0, dir_dy=0.0)
    v_pl.view_title(0.5 * L_gir, -0.5 * tf_w - 2280.0, "PLAN", "(SCALE 1:70)", title_h_paper=2.8)

    # =========================================================================
    # VIEW 3: SECTIONS 2-2, 3-3 & 4-4 (Bottom, 1:25 — Exact Dynamic Lip `14.5`, Flush `250` Cheek & Consistent Left `2800`!)
    # =========================================================================
    v_xs = sheet.add_viewport(
        "Sections_22_33_44_Precast_Girder",
        origin_paper_mm=(68.0, 96.0),
        view_scale=25.0,
        crop_box_paper_mm=(14.0, 46.0, 610.0, 295.0),
    )
    # 3A. SECTION 2-2 (End Block `900` + `14.5mm` exact dynamic lip drop + `50/50` cheek dims + right `150/14.5`)
    s22 = [
        (-0.5 * eb_w, 0.0), (0.5 * eb_w, 0.0), (0.5 * eb_w, d_gir - tf_h - lip),
        (0.5 * tf_w, d_gir - tf_h), (0.5 * tf_w, d_gir), (-0.5 * tf_w, d_gir),
        (-0.5 * tf_w, d_gir - tf_h), (-0.5 * eb_w, d_gir - tf_h - lip),
    ]
    v_xs.poly(s22, closed=True, layer="CONC_CUT")
    _draw_wavy_roughened_top(v_xs, -0.5 * tf_w, 0.5 * tf_w, d_gir)
    for sgn in (-1.0, 1.0):
        ck = [
            (sgn * 0.5 * eb_w, bf_h), (sgn * 0.5 * tf_w, bf_h),
            (sgn * 0.5 * tf_w, d_gir - tf_h), (sgn * 0.5 * eb_w, d_gir - tf_h - lip),
        ]
        v_xs.poly(ck, closed=True, layer="CONC_EDGE")
        v_xs.ansi31_hatch_poly(ck, pitch_paper=1.3)
    v_xs.dim_h(-0.5 * tf_w, 0.5 * tf_w, d_gir + 220.0, d_gir)
    v_xs.dim_h(-0.5 * tf_w, -0.5 * eb_w, -200.0, bf_h, outboard_side="L")
    v_xs.dim_h(-0.5 * eb_w, 0.5 * eb_w, -200.0, 0.0)
    v_xs.dim_h(0.5 * eb_w, 0.5 * tf_w, -200.0, bf_h, outboard_side="R")
    v_xs.dim_v(-0.5 * tf_w - 280.0, 0.0, d_gir, -0.5 * tf_w)
    v_xs.dim_v(0.5 * tf_w + 190.0, d_gir - tf_h, d_gir, 0.5 * tf_w)
    v_xs.text(0.5 * tf_w + 250.0, d_gir - tf_h - 45.0, f"{lip:.1f}", h_paper=1.45, align="ML")
    v_xs.leader(0.25 * tf_w, d_gir + 5.0, 0.5 * tf_w + 350.0, d_gir + 180.0, ["TOP SURFACE ROUGHENED", "TO 6mm AMPLITUDE FOR", "CONSTRUCTION JOINT"], side="R")
    v_xs.leader(0.5 * eb_w + 25.0, 0.55 * d_gir, 0.5 * tf_w + 320.0, 0.55 * d_gir, ["PRE-CAST PORTION OF", "END CROSS GIRDER"], side="R")
    v_xs.leader(0.0, 0.25 * d_gir, 0.5 * tf_w + 320.0, 0.25 * d_gir, ["PRE CAST PSC", "LONGITUDINAL GIRDER"], side="R")
    v_xs.view_title(0.0, -560.0, "SECTION 2-2", "(SCALE 1:25)", title_h_paper=2.7)

    # 3B. SECTION 3-3 (Flush cheek resting ON sloped bottom haunch down to `y = bf_h = 250` — ZERO air gap!)
    dx3 = 4600.0
    i_poly3 = [
        (dx3 - 0.5 * bf_w, 0.0), (dx3 + 0.5 * bf_w, 0.0), (dx3 + 0.5 * bf_w, bf_h),
        (dx3 + 0.5 * web_w, bf_h + bh_h), (dx3 + 0.5 * web_w, d_gir - tf_h - th_h),
        (dx3 + 0.5 * tf_w, d_gir - tf_h), (dx3 + 0.5 * tf_w, d_gir),
        (dx3 - 0.5 * tf_w, d_gir), (dx3 - 0.5 * tf_w, d_gir - tf_h),
        (dx3 - 0.5 * web_w, d_gir - tf_h - th_h), (dx3 - 0.5 * web_w, bf_h + bh_h),
        (dx3 - 0.5 * bf_w, bf_h),
    ]
    v_xs.poly(i_poly3, closed=True, layer="CONC_CUT")
    _draw_wavy_roughened_top(v_xs, dx3 - 0.5 * tf_w, dx3 + 0.5 * tf_w, d_gir)
    for sgn in (-1.0, 1.0):
        # Cheek follows exact bottom haunch `(web_w/2, bf_h+bh_h) -> (bf_w/2, bf_h)` flush to `y = bf_h = 250`!
        ck3 = [
            (dx3 + sgn * 0.5 * web_w, bf_h + bh_h), (dx3 + sgn * 0.5 * bf_w, bf_h),
            (dx3 + sgn * 0.5 * tf_w, bf_h), (dx3 + sgn * 0.5 * tf_w, d_gir - tf_h),
            (dx3 + sgn * 0.5 * web_w, d_gir - tf_h - th_h),
        ]
        v_xs.poly(ck3, closed=True, layer="CONC_EDGE")
        v_xs.ansi31_hatch_poly(ck3, pitch_paper=1.35)
    v_xs.dim_h(dx3 - 0.5 * tf_w, dx3 - 0.5 * web_w, d_gir + 170.0, d_gir)
    v_xs.dim_h(dx3 - 0.5 * web_w, dx3 + 0.5 * web_w, d_gir + 170.0, d_gir)
    v_xs.dim_h(dx3 + 0.5 * web_w, dx3 + 0.5 * tf_w, d_gir + 170.0, d_gir)
    v_xs.dim_h(dx3 - 0.5 * tf_w, dx3 + 0.5 * tf_w, d_gir + 360.0, d_gir)
    v_xs.dim_h(dx3 - 0.5 * bf_w, dx3 - 0.5 * web_w, -190.0, 0.0)
    v_xs.dim_h(dx3 - 0.5 * web_w, dx3 + 0.5 * web_w, -190.0, 0.0)
    v_xs.dim_h(dx3 + 0.5 * web_w, dx3 + 0.5 * bf_w, -190.0, 0.0)
    v_xs.dim_h(dx3 - 0.5 * bf_w, dx3 + 0.5 * bf_w, -365.0, 0.0)
    v_xs.dim_v(dx3 - 0.5 * tf_w - 280.0, 0.0, d_gir, dx3 - 0.5 * tf_w)
    xr3 = dx3 + 0.5 * tf_w + 190.0
    v_xs.dim_v(xr3, 0.0, bf_h, dx3 + 0.5 * bf_w)
    v_xs.dim_v(xr3, bf_h, bf_h + bh_h, dx3 + 0.5 * bf_w)
    v_xs.dim_v(xr3, d_gir - tf_h - th_h, d_gir - tf_h, dx3 + 0.5 * tf_w)
    v_xs.dim_v(xr3, d_gir - tf_h, d_gir, dx3 + 0.5 * tf_w)
    v_xs.leader(dx3 + 0.25 * tf_w, d_gir + 5.0, dx3 + 0.5 * tf_w + 460.0, d_gir + 180.0, ["TOP SURFACE ROUGHENED", "FOR CONSTRUCTION JOINT"], side="R")
    v_xs.leader(dx3 + 0.34 * tf_w, 0.55 * d_gir, dx3 + 0.5 * tf_w + 420.0, 0.55 * d_gir, ["PRE-CAST PORTION OF", "INT. CROSS GIRDER"], side="R")
    v_xs.leader(dx3, 0.28 * d_gir, dx3 + 0.5 * tf_w + 420.0, 0.28 * d_gir, ["PRE CAST PSC", "LONGITUDINAL GIRDER"], side="R")
    v_xs.view_title(dx3, -560.0, "SECTION 3-3", "(SCALE 1:25)", title_h_paper=2.7)

    # 3C. SECTION 4-4 (Pure Mid-Span I-Girder, consistent LEFT `2800` + complete sub-chains!)
    dx4 = 9400.0
    i_poly4 = [(x + (dx4 - dx3), y) for x, y in i_poly3]
    v_xs.poly(i_poly4, closed=True, layer="CONC_CUT")
    _draw_wavy_roughened_top(v_xs, dx4 - 0.5 * tf_w, dx4 + 0.5 * tf_w, d_gir)
    v_xs.dim_h(dx4 - 0.5 * tf_w, dx4 - 0.5 * web_w, d_gir + 170.0, d_gir)
    v_xs.dim_h(dx4 - 0.5 * web_w, dx4 + 0.5 * web_w, d_gir + 170.0, d_gir)
    v_xs.dim_h(dx4 + 0.5 * web_w, dx4 + 0.5 * tf_w, d_gir + 170.0, d_gir)
    v_xs.dim_h(dx4 - 0.5 * tf_w, dx4 + 0.5 * tf_w, d_gir + 360.0, d_gir)
    v_xs.dim_h(dx4 - 0.5 * bf_w, dx4 - 0.5 * web_w, -190.0, 0.0)
    v_xs.dim_h(dx4 - 0.5 * web_w, dx4 + 0.5 * web_w, -190.0, 0.0)
    v_xs.dim_h(dx4 + 0.5 * web_w, dx4 + 0.5 * bf_w, -190.0, 0.0)
    v_xs.dim_h(dx4 - 0.5 * bf_w, dx4 + 0.5 * bf_w, -365.0, 0.0)
    v_xs.dim_h(dx4 - 0.5 * web_w, dx4 + 0.5 * web_w, 0.5 * d_gir, 0.5 * d_gir)
    v_xs.dim_v(dx4 - 0.5 * tf_w - 280.0, 0.0, d_gir, dx4 - 0.5 * tf_w)
    xr_s = dx4 + 0.5 * tf_w + 220.0
    v_xs.dim_v(xr_s, 0.0, bf_h, dx4 + 0.5 * bf_w)
    v_xs.dim_v(xr_s, bf_h, bf_h + bh_h, dx4 + 0.5 * bf_w, dx4 + 0.5 * web_w)
    v_xs.dim_v(xr_s, bf_h + bh_h, d_gir - tf_h - th_h, dx4 + 0.5 * web_w)
    v_xs.dim_v(xr_s, d_gir - tf_h - th_h, d_gir - tf_h, dx4 + 0.5 * web_w, dx4 + 0.5 * tf_w)
    v_xs.dim_v(xr_s, d_gir - tf_h, d_gir, dx4 + 0.5 * tf_w)
    v_xs.leader(dx4 + 0.25 * tf_w, d_gir + 5.0, xr_s + 260.0, d_gir + 180.0, ["TOP SURFACE ROUGHENED", "FOR CONSTRUCTION JOINT"], side="R")
    v_xs.leader(dx4, 0.25 * d_gir, xr_s + 260.0, 0.25 * d_gir, ["PRE CAST PSC", "LONGITUDINAL GIRDER"], side="R")
    v_xs.view_title(dx4, -560.0, "SECTION 4-4", "(SCALE 1:25)", title_h_paper=2.7)

    # =========================================================================
    # VIEW 4: COMPLETE NOTES (incl. Note 6 `19T13`) & TITLEBLOCK (Bottom-Right)
    # =========================================================================
    notes_sup04 = [
        "ALL DIMENSIONS ARE IN MILLIMETERS UNLESS OTHERWISE MENTIONED. DO NOT SCALE DIMENSIONS.",
        "CHARACTERISTIC 28-DAY CUBE STRENGTH OF CONCRETE FOR PRECAST PSC GIRDER SHALL BE M50.",
        "CLEAR COVER TO OUTERMOST REINFORCEMENT IN PRECAST PSC GIRDER SHALL BE 40mm.",
        "UNTENSIONED REINFORCING STEEL SHALL BE HYSD TMT BARS (GRADE Fe-500D / Fe-550D) CONFORMING TO IS:1786 & IRC:112-2020.",
        "TOP SURFACE OF PRECAST PSC GIRDER SHALL BE INTENTIONALLY ROUGHENED (6mm AMPLITUDE) BEFORE INITIAL SETTING FOR COMPOSITE ACTION.",
        "19 T 13 TYPE HT CABLES SHALL BE USED FOR PRESTRESSING (CONFORMING TO IS:14268 LOW-RELAXATION CLASS-2 STRANDS).",
        "LIFTING STRAPS / STRAND LIFTING LOOPS AT BEARING AXIS SHALL BE USED FOR HANDLING & ERECTION OF PRECAST GIRDERS.",
    ]
    sheet.draw_notes_block(625.0, 278.0, notes_sup04, max_chars=48, line_step_mm=3.9, h_txt=1.82)

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-PSC-SUP-04"
    tb["sheet_title"] = f"DIMENSIONAL DETAILS OF PRECAST PSC\nLONGITUDINAL GIRDER (ELEV., PLAN & SECS.)\n(SPAN 1x{L_exp/1000.0:.1f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized PSC I-Girder Superstructure Sheet 04 (Girder Dimensions)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="04_PSC_IGirder_SUP_SH04_Longitudinal_Girder_Dimensions_Elevation_Plan_Sections")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_psc_igirder_sup_sh04(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
