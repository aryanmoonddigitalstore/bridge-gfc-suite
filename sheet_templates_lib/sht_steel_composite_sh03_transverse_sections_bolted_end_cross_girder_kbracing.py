# -*- coding: utf-8 -*-
"""Standardized Sheet Template: Composite Steel Girder Bridge — Sheet 03 Transverse Cross-Sections (`K-293` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_steel_composite_sh03_transverse_sections_bolted_end_cross_girder_kbracing.py`
  - Bridge Type : Composite Welded Steel Plate Girder + RCC Deck Slab Bridge on Bored Pile Foundations (`SPLATE`)
  - Sheet Role  : Sheet 03 — Full `60.0m` Continuous Corridor (`9000+50+11000+50+28000 Existing+50+11850 = 60000`) Transverse
                  Sections `4-4` (At Wall Abutments) & `5-5` (At Wall Piers w/ Flush `600mm` Cutwaters & Bolted End Cross-Girders),
                  One-Way `2.5%` Cross-Fall, Variable-Height Pedestals, Separate `y_cap_srv` (`1900mm` Lower!), Continuous 6-Pile DS
                  Grid, Broken `100mm` PCC, Enlarged Flush-Gusset `1:25` End Cross-Girder & Dedicated `1:25` K-Bracing Frame!
  - Reference   : `02 ASTRA IRC GENERAL ARRANGEMENT AT SECTION1.dxf` (`48/48` HD sub-crops audited)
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
from sheet_templates_lib.sht_steel_composite_sh01_gad_elevation_field_splices_stepped_pier_pedestal import (
    STEEL_COMPOSITE_DEFAULT_PARAMS,
)


def _draw_composite_unit(
    vp,
    x_left: float,
    oy_high: float,
    *,
    W: float,
    g_rel_xs: list[float],
    slope_dir: float,  # -1.0 means high on RIGHT sloping down LEFT; +1.0 means high on LEFT sloping down RIGHT
    d_st: float,
    t_dk: float,
    wc: float,
    cb_w: float,
    cb_h: float,
    cb_sides: tuple[str, ...],  # e.g. ("L", "R"), ("L",), ("R",)
    fp_side: str = "NONE",      # "L" | "R" | "NONE"
    fp_w: float = 1000.0,
) -> float:
    """Draws one composite deck unit with TRUE one-way 2.5% crossfall, exact crash barriers/footpath, variable-height pedestals, & bolted solid-web end cross-girders."""
    s = 0.025
    x_right = x_left + W

    def _y_frl(x: float) -> float:
        if slope_dir < 0.0:  # High on RIGHT, sloping down LEFT
            return oy_high - s * (x_right - x)
        return oy_high - s * (x - x_left)

    yl, yr = _y_frl(x_left), _y_frl(x_right)
    # RCC Deck Slab + 65mm AC Wearing Coat
    vp.poly([(x_left, yl - wc - t_dk), (x_right, yr - wc - t_dk), (x_right, yr - wc), (x_left, yl - wc)], closed=True, layer="CONC_CUT")
    vp.seg(x_left, yl, x_right, yr, layer="CONC_FINE")
    # Crash Barriers ONLY on specified sides (true IRC NJ stepped profile + railing!)
    for side_c in cb_sides:
        sgn = -1.0 if side_c == "L" else 1.0
        xo = x_left if sgn < 0 else x_right
        xi = xo - sgn * cb_w
        yb = _y_frl(xo) - wc
        vp.poly([(xo, yb), (xi, yb), (xi, yb + 75.0), (xi + sgn * 175.0, yb + 330.0), (xo - sgn * 175.0, yb + cb_h), (xo, yb + cb_h)], closed=True, layer="CONC_CUT")
    # Footpath (1000mm DS Service Left, 1350mm US Main Right) w/ 300mm kerb & 3 conduits (ZERO deck clash!)
    if fp_side in ("L", "R"):
        sgn_f = -1.0 if fp_side == "L" else 1.0
        xf_o = (x_left + cb_w) if sgn_f < 0 else (x_right - cb_w)
        xf_i = xf_o - sgn_f * fp_w
        y_fb = _y_frl(0.5 * (xf_o + xf_i)) - wc
        vp.rect(min(xf_o, xf_i), y_fb, fp_w, 300.0, layer="CONC_CUT")
        for kc in range(3):
            vp.circle(min(xf_o, xf_i) + (0.25 + 0.25 * kc) * fp_w, y_fb + 150.0, 48.0, layer="CONC_FINE")

    g_xs = [x_left + gr for gr in g_rel_xs]
    # Pre-compute uniform cap top below lowest girder so EVERY variable-height pedestal seats FLUSH on cap!
    ybs = [_y_frl(gx) - wc - t_dk - d_st for gx in g_xs]
    y_cap_top = min(ybs) - 140.0 - 220.0

    for gx, yb in zip(g_xs, ybs):
        yt = yb + d_st
        vp.rect(gx - 260.0, yt - 40.0, 520.0, 40.0, layer="STEEL_PLATE")
        vp.rect(gx - 280.0, yb, 560.0, 44.0, layer="STEEL_PLATE")
        vp.rect(gx - 12.0, yb + 44.0, 24.0, d_st - 84.0, layer="STEEL_PLATE")
        vp.rect(gx - 220.0, yb + 44.0, 440.0, d_st - 84.0, layer="CONC_FINE")
        vp.spherical_bearing_icon(gx, yb - 140.0, 140.0, w_brg=540.0)
        # Variable-height pedestal flush from y_cap_top up to yb - 140!
        vp.rect(gx - 350.0, y_cap_top, 700.0, (yb - 140.0) - y_cap_top, layer="CONC_CUT")

    # Bolted Solid-Web End Cross-Girders (3x9 bolt grids + jacking stiffeners @ 700mm + upward jack arrows!)
    for bi in range(len(g_xs) - 1):
        xl, xr = g_xs[bi] + 220.0, g_xs[bi + 1] - 220.0
        yt_b = min(_y_frl(g_xs[bi]), _y_frl(g_xs[bi + 1])) - wc - t_dk - 110.0
        yb_b = yt_b - 0.68 * d_st
        vp.rect(xl, yb_b, xr - xl, yt_b - yb_b, layer="STEEL_PLATE")
        for jx in (g_xs[bi] + 700.0, g_xs[bi + 1] - 700.0):
            vp.seg(jx, yb_b, jx, yt_b, layer="CONC_FINE")
            vp.filled_poly([(jx, yb_b), (jx - 55.0, yb_b - 190.0), (jx - 20.0, yb_b - 190.0), (jx - 20.0, yb_b - 380.0), (jx + 20.0, yb_b - 380.0), (jx + 20.0, yb_b - 190.0), (jx + 55.0, yb_b - 190.0)])

    vp.dim_h(x_left, x_right, oy_high + cb_h + 750.0, oy_high + cb_h)
    vp.text(0.5 * (x_left + x_right), oy_high + 220.0, "2.5% SLOPE -->" if slope_dir > 0 else "<-- 2.5% SLOPE", h_paper=1.35, align="BC")
    return y_cap_top


def _draw_broken_pcc_and_piles(vp, x_pc_l: float, w_pc: float, y_pc_b: float, p_xs: list[float], dp: float) -> None:
    """Draws 100mm M15 PCC cleanly broken at EVERY pile shaft + bored piles w/ 50mm hidden embedment & zig-zag breaks."""
    edges = [x_pc_l - 100.0]
    for px in sorted(p_xs):
        edges.extend([px - 0.5 * dp, px + 0.5 * dp])
    edges.append(x_pc_l + w_pc + 100.0)
    for k in range(0, len(edges) - 1, 2):
        if edges[k + 1] > edges[k] + 10.0:
            vp.sand_stipple_rect(edges[k], y_pc_b - 100.0, edges[k + 1] - edges[k], 100.0)
    for px in p_xs:
        vp.rect(px - 0.5 * dp, y_pc_b - 3500.0, dp, 3500.0, layer="CONC_EDGE")
        vp.rect(px - 0.5 * dp, y_pc_b, dp, 50.0, layer="CONC_HIDDEN")
        vp.centerline(px, y_pc_b - 3800.0, px, y_pc_b + 1900.0)
        vp.zig_zag_break(px - 0.58 * dp, y_pc_b - 3500.0, px + 0.58 * dp, y_pc_b - 3500.0)


def _draw_existing_bridge_band(vp, x_l: float, w_ex: float, oy_frl: float, y_bot: float) -> None:
    """Draws 45-deg hatched `28000mm` Existing Bridge (`2000 FP + 11000 CW + 1850 Median + 11000 CW + 2150 FP`) w/ bottom zigzag break."""
    poly_ex = [(x_l, y_bot), (x_l + w_ex, y_bot), (x_l + w_ex, oy_frl), (x_l, oy_frl)]
    vp.poly(poly_ex, closed=True, layer="CONC_EDGE")
    vp.ansi31_hatch_poly(poly_ex, pitch_paper=2.4)
    vp.zig_zag_break(x_l - 200.0, y_bot, x_l + w_ex + 200.0, y_bot)
    # Railings & central median on Existing Bridge
    for xr in (x_l + 80.0, x_l + w_ex - 80.0):
        vp.seg(xr, oy_frl, xr, oy_frl + 950.0, layer="CONC_EDGE")
    vp.rect(x_l + 13000.0, oy_frl, 1850.0, 850.0, layer="CONC_EDGE")
    vp.text(x_l + 0.5 * w_ex, oy_frl - 1900.0, "EXISTING BRIDGE (28000 WIDE)", h_paper=1.85, layer="TEXT_BOLD", align="MC")
    vp.dim_h(x_l, x_l + w_ex, oy_frl + 1700.0, oy_frl + 950.0)


def build_steel_composite_sh03(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "03_Steel_Composite_SH03_Transverse_Sections_Bolted_End_CrossGirder_KBracing",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized Composite Steel Girder Sheet 03 (Full 60m Corridor Sec 4-4 & 5-5 + End Cross-Girder + K-Bracing)."""
    P = _deep_merge(STEEL_COMPOSITE_DEFAULT_PARAMS, params)
    W_srv, W_ds, W_us = float(P["W_ds_srv_mm"]), float(P["W_ds_main_mm"]), float(P["W_us_mm"])
    W_ex = 28000.0
    gap = float(P["split_gap_mm"])
    d36 = float(P["d_steel_36m_mm"])
    t_dk, wc, cb_w, cb_h = float(P["t_deck_mm"]), float(P["t_wc_mm"]), float(P["cb_w_mm"]), float(P["cb_h_mm"])
    dp, sp_p, hc_p = float(P["pile_dia_mm"]), float(P["pile_pitch_mm"]), float(P["pile_cap_h_mm"])
    frl_m, frl_s = float(P["frl_main_m"]), float(P["frl_srv_m"])
    df_lvl = (frl_m - frl_s) * 1000.0  # 1900 mm

    # Exact `60000mm` Continuous Corridor X positions:
    x_srv = 0.0
    x_dsm = W_srv + gap                     # 9050
    x_ex  = x_dsm + W_ds + gap              # 20100
    x_us  = x_ex + W_ex + gap               # 48150 -> x_end = 60000!
    W_tot = x_us + W_us                     # 60000 exact!

    # Asymmetric & Exact Girder Positions inside each bridge!
    g_srv = [1500.0, 4500.0, 7500.0]
    g_dsm = [1225.0, 4075.0, 6925.0, 9775.0]
    g_us  = [1500.0, 4350.0, 7200.0, 10050.0]  # 1500 | 2850 | 2850 | 2850 | 1800 = 11850!

    # Exact continuous 6-pile DS grid (`750 + 5x3600 + 1300 = 20050`) & 4-pile US grid (`750 + 3x3600 + 750 = 12300`, flush LEFT + 450 RIGHT!)
    p_ds_6 = [750.0 + i * 3600.0 for i in range(6)]
    p_us_4 = [x_us + 750.0 + i * 3600.0 for i in range(4)]

    sheet = ConsultantSheet(sheet_id="STEEL_COMP_SH03_XSECS", paper="A1", base_scale=125.0)

    # =========================================================================
    # VIEW 1: SECTION 4-4 AT WALL ABUTMENTS (`60000mm` FULL CORRIDOR, `SCALE 1:125` — SEPARATE `y_cap_srv`!)
    # =========================================================================
    v_s4 = sheet.add_viewport(
        "Section_4_4_At_Wall_Abutment_Full_60m_Corridor",
        origin_paper_mm=(42.0, 514.0),
        view_scale=125.0,
        crop_box_paper_mm=(12.0, 326.0, 560.0, 582.0),
    )
    y_cap_srv4 = _draw_composite_unit(v_s4, x_srv, -df_lvl, W=W_srv, g_rel_xs=g_srv, slope_dir=-1.0, d_st=d36, t_dk=t_dk, wc=wc, cb_w=cb_w, cb_h=cb_h, cb_sides=("L", "R"), fp_side="L", fp_w=1000.0)
    y_cap_dsm4 = _draw_composite_unit(v_s4, x_dsm, 0.0,     W=W_ds,  g_rel_xs=g_dsm, slope_dir=-1.0, d_st=d36, t_dk=t_dk, wc=wc, cb_w=cb_w, cb_h=cb_h, cb_sides=("L",),      fp_side="NONE")
    y_cap_us4  = _draw_composite_unit(v_s4, x_us,  0.0,     W=W_us,  g_rel_xs=g_us,  slope_dir=1.0,  d_st=d36, t_dk=t_dk, wc=wc, cb_w=cb_w, cb_h=cb_h, cb_sides=("R",),      fp_side="R", fp_w=1350.0)

    # Common RL-based pile cap top (`94.820 - 100.900 = -6080`) — service wall is shorter & NEVER engulfs its girders!
    y_pc4_t = min(y_cap_srv4 - 1600.0, (float(P["pile_cap_top_abut_m"]) - frl_m) * 1000.0)
    y_pc4_b = y_pc4_t - hc_p
    _draw_existing_bridge_band(v_s4, x_ex, W_ex, 0.0, y_pc4_b - 600.0)
    # DS Service Wall (`y_cap_srv4`!), DS Main Wall (`y_cap_dsm4`!), flush 50mm split pile caps + continuous 6-pile grid!
    v_s4.rect(x_srv, y_pc4_t, W_srv, y_cap_srv4 - y_pc4_t, layer="CONC_CUT")
    v_s4.seg(x_srv, y_cap_srv4 - 600.0, x_srv + W_srv, y_cap_srv4 - 600.0, layer="CONC_HIDDEN")
    v_s4.rect(x_dsm, y_pc4_t, W_ds, y_cap_dsm4 - y_pc4_t, layer="CONC_CUT")
    v_s4.seg(x_dsm, y_cap_dsm4 - 600.0, x_dsm + W_ds, y_cap_dsm4 - 600.0, layer="CONC_HIDDEN")
    v_s4.rect(x_srv, y_pc4_b, W_srv, hc_p, layer="CONC_CUT")
    v_s4.rect(x_dsm, y_pc4_b, W_ds, hc_p, layer="CONC_CUT")
    _draw_broken_pcc_and_piles(v_s4, x_srv, W_srv + gap + W_ds, y_pc4_b, p_ds_6, dp)
    # US Wall (`11850`) + `12300` pile cap flush LEFT (`0`) + `450` RIGHT overhang + 4 piles!
    v_s4.rect(x_us, y_pc4_t, W_us, y_cap_us4 - y_pc4_t, layer="CONC_CUT")
    v_s4.seg(x_us, y_cap_us4 - 600.0, x_us + W_us, y_cap_us4 - 600.0, layer="CONC_HIDDEN")
    v_s4.rect(x_us, y_pc4_b, 12300.0, hc_p, layer="CONC_CUT")
    _draw_broken_pcc_and_piles(v_s4, x_us, 12300.0, y_pc4_b, p_us_4, dp)

    v_s4.dim_h(0.0, W_tot, cb_h + 2150.0, cb_h, suffix="CORRIDOR")
    v_s4.dim_h(x_srv, x_dsm + W_ds, y_pc4_b - 680.0, y_pc4_b)
    v_s4.dim_h(x_us, x_us + 12300.0, y_pc4_b - 680.0, y_pc4_b)
    v_s4.level_flag(x_srv, x_srv - 2200.0, y_pc4_t, f"CAP TOP {P['pile_cap_top_abut_m']:.3f}", h_paper=1.4)
    v_s4.leader(x_srv + W_srv + 25.0, y_cap_dsm4 - 1200.0, x_srv + 2800.0, 2200.0, "50mm EXP. JOINT", side="L", h_paper=1.45)
    v_s4.view_title(0.5 * W_tot, y_pc4_b - 4400.0, "SECTION 4-4 (AT WALL ABUTMENTS - FULL 60.0m CORRIDOR)", "(SCALE 1:125)", title_h_paper=2.45)

    # =========================================================================
    # VIEW 2: SECTION 5-5 AT WALL PIERS (`60000mm` FULL CORRIDOR, `at_support=True`, FLUSH `600mm` CUTWATERS!, `SCALE 1:125`)
    # =========================================================================
    v_s5 = sheet.add_viewport(
        "Section_5_5_At_Wall_Pier_Full_60m_Corridor",
        origin_paper_mm=(42.0, 248.0),
        view_scale=125.0,
        crop_box_paper_mm=(12.0, 46.0, 560.0, 322.0),
    )
    y_cp_srv5 = _draw_composite_unit(v_s5, x_srv, -df_lvl, W=W_srv, g_rel_xs=g_srv, slope_dir=-1.0, d_st=d36, t_dk=t_dk, wc=wc, cb_w=cb_w, cb_h=cb_h, cb_sides=("L", "R"), fp_side="L", fp_w=1000.0)
    y_cp_dsm5 = _draw_composite_unit(v_s5, x_dsm, 0.0,     W=W_ds,  g_rel_xs=g_dsm, slope_dir=-1.0, d_st=d36, t_dk=t_dk, wc=wc, cb_w=cb_w, cb_h=cb_h, cb_sides=("L",),      fp_side="NONE")
    y_cp_us5  = _draw_composite_unit(v_s5, x_us,  0.0,     W=W_us,  g_rel_xs=g_us,  slope_dir=1.0,  d_st=d36, t_dk=t_dk, wc=wc, cb_w=cb_w, cb_h=cb_h, cb_sides=("R",),      fp_side="R", fp_w=1350.0)

    y_pc5_t = min(y_cp_srv5 - 2400.0, (float(P["pile_cap_top_pier_m"]) - frl_m) * 1000.0)
    y_pc5_b = y_pc5_t - hc_p
    _draw_existing_bridge_band(v_s5, x_ex, W_ex, 0.0, y_pc5_b - 600.0)

    def _draw_cutwater_shading(vp, x_cw: float, y0: float, y1: float) -> None:
        for k in range(1, 5):
            xk = x_cw + 600.0 * (k / 5.0)
            vp.seg(xk, y0, xk, y1, layer="HATCH_FINE")

    # Exact Section 5-5 Pier Cap & Flush `600mm` Cutwater Widths (ZERO extra +300 overhang!):
    # DS Service (`8500` flush at 50mm gap: `500` inset | `600` left cutwater + `7900` straight)
    v_s5.rect(x_srv + 500.0, y_cp_srv5 - 750.0, 8500.0, 750.0, layer="CONC_CUT")
    v_s5.rect(x_srv + 500.0, y_pc5_t, 8500.0, (y_cp_srv5 - 750.0) - y_pc5_t, layer="CONC_CUT")
    _draw_cutwater_shading(v_s5, x_srv + 500.0, y_pc5_t, y_cp_srv5 - 750.0)
    # DS Main (`10775` flush at 50mm gap: `10175` straight + `600` right cutwater | `225` inset)
    v_s5.rect(x_dsm, y_cp_dsm5 - 750.0, 10775.0, 750.0, layer="CONC_CUT")
    v_s5.rect(x_dsm, y_pc5_t, 10775.0, (y_cp_dsm5 - 750.0) - y_pc5_t, layer="CONC_CUT")
    _draw_cutwater_shading(v_s5, x_dsm + 10175.0, y_pc5_t, y_cp_dsm5 - 750.0)
    # US Main (`10550`: `500` left inset | `600` cutwater + `9350` straight + `600` cutwater | `1250` right inset)
    v_s5.rect(x_us + 500.0, y_cp_us5 - 750.0, 10550.0, 750.0, layer="CONC_CUT")
    v_s5.rect(x_us + 500.0, y_pc5_t, 10550.0, (y_cp_us5 - 750.0) - y_pc5_t, layer="CONC_CUT")
    _draw_cutwater_shading(v_s5, x_us + 500.0, y_pc5_t, y_cp_us5 - 750.0)
    _draw_cutwater_shading(v_s5, x_us + 500.0 + 9950.0, y_pc5_t, y_cp_us5 - 750.0)
    # Pile Caps + Broken PCC + Piles!
    v_s5.rect(x_srv, y_pc5_b, W_srv, hc_p, layer="CONC_CUT")
    v_s5.rect(x_dsm, y_pc5_b, W_ds, hc_p, layer="CONC_CUT")
    _draw_broken_pcc_and_piles(v_s5, x_srv, W_srv + gap + W_ds, y_pc5_b, p_ds_6, dp)
    v_s5.rect(x_us, y_pc5_b, 12300.0, hc_p, layer="CONC_CUT")
    _draw_broken_pcc_and_piles(v_s5, x_us, 12300.0, y_pc5_b, p_us_4, dp)

    v_s5.level_flag(x_srv, x_srv - 2200.0, y_pc5_t, f"CAP TOP {P['pile_cap_top_pier_m']:.3f}", h_paper=1.4)
    v_s5.view_title(0.5 * W_tot, y_pc5_b - 4400.0, "SECTION 5-5 (AT WALL PIERS - BOLTED END CROSS-GIRDERS & CUTWATERS)", "(SCALE 1:125)", title_h_paper=2.45)

    # =========================================================================
    # VIEW 3: ENLARGED FLUSH-GUSSET BOLTED END CROSS-GIRDER (`1:28`, ZERO 48mm Floating Gap!)
    # =========================================================================
    v_xg = sheet.add_viewport(
        "Enlarged_Bolted_Solid_Web_End_Jacking_Cross_Girder",
        origin_paper_mm=(696.0, 520.0),
        view_scale=28.0,
        crop_box_paper_mm=(564.0, 396.0, 825.0, 582.0),
    )
    sp_g = float(P["sp_g_main_mm"])
    v_xg.rect(-0.60 * sp_g, 0.0, 1.20 * sp_g, t_dk, layer="CONC_CUT")
    v_xg.rect(-0.60 * sp_g, t_dk, 1.20 * sp_g, wc, layer="CONC_FINE")
    for sgn in (-1.0, 1.0):
        gx = sgn * 0.5 * sp_g
        v_xg.rect(gx - 250.0, -40.0, 500.0, 40.0, layer="STEEL_PLATE")
        v_xg.rect(gx - 270.0, -d36, 540.0, 44.0, layer="STEEL_PLATE")
        v_xg.rect(gx - 12.0, -d36 + 44.0, 24.0, d36 - 84.0, layer="STEEL_PLATE")
        v_xg.spherical_bearing_icon(gx, -d36 - 140.0, 140.0, w_brg=520.0)
        v_xg.rect(gx - 350.0, -d36 - 360.0, 700.0, 220.0, layer="CONC_CUT")
        # FLUSH Gusset Plate starting right at main girder web (`gx - sgn*12.0` -> ZERO 48mm gap!) + 3x9 HSFG bolts!
        x_w = gx - sgn * 12.0
        x_in = gx - sgn * 240.0
        v_xg.rect(min(x_w, x_in), -0.76 * d36, abs(x_w - x_in), 0.66 * d36, layer="STEEL_PLATE")
        for ic in range(3):
            for ir in range(9):
                v_xg.circle(x_in + sgn * (36.0 + ic * 58.0), -0.73 * d36 + ir * (0.60 * d36 / 8.0), 13.0, layer="CONC_FINE")

    # Solid-Web End Cross-Girder w/ 25mm top/bot flange lines + Headed Shear Studs + Jacking Stiffeners @ 700mm!
    v_xg.rect(-0.5 * sp_g + 240.0, -0.78 * d36, sp_g - 480.0, 0.70 * d36, layer="STEEL_PLATE")
    v_xg.seg(-0.5 * sp_g + 240.0, -0.08 * d36 - 25.0, 0.5 * sp_g - 240.0, -0.08 * d36 - 25.0, layer="CONC_FINE")
    v_xg.seg(-0.5 * sp_g + 240.0, -0.78 * d36 + 25.0, 0.5 * sp_g - 240.0, -0.78 * d36 + 25.0, layer="CONC_FINE")
    v_xg.shear_studs(-0.5 * sp_g + 280.0, 0.5 * sp_g - 280.0, -0.08 * d36, pitch=220.0, h_stud=120.0)
    for sgn in (-1.0, 1.0):
        jx = sgn * (0.5 * sp_g - 700.0)
        jy = -0.78 * d36
        v_xg.seg(jx, jy, jx, -0.08 * d36, layer="CONC_EDGE")  # Full-depth jacking stiffener!
        v_xg.filled_poly([(jx, jy), (jx - 50.0, jy - 170.0), (jx - 18.0, jy - 170.0), (jx - 18.0, jy - 340.0), (jx + 18.0, jy - 340.0), (jx + 18.0, jy - 170.0), (jx + 50.0, jy - 170.0)])
        v_xg.dim_h(min(sgn * 0.5 * sp_g, jx), max(sgn * 0.5 * sp_g, jx), -d36 - 480.0, jy)
    v_xg.dim_h(-0.5 * sp_g, 0.5 * sp_g, t_dk + wc + 240.0, t_dk + wc)
    v_xg.view_title(0.0, -d36 - 860.0, "ENLARGED BOLTED END CROSS-GIRDER & JACKS", "(SCALE 1:28, CL JACK @ 700mm)", title_h_paper=2.2)

    # =========================================================================
    # NEW VIEW 4: DEDICATED `1:28` INTERMEDIATE K-BRACING FRAME (Right Middle!) + GENERAL NOTES (Right Bottom)
    # =========================================================================
    v_kb = sheet.add_viewport(
        "Enlarged_Intermediate_KBracing_Frame",
        origin_paper_mm=(696.0, 326.0),
        view_scale=28.0,
        crop_box_paper_mm=(564.0, 206.0, 825.0, 392.0),
    )
    v_kb.rect(-0.60 * sp_g, 0.0, 1.20 * sp_g, t_dk, layer="CONC_CUT")
    for sgn in (-1.0, 1.0):
        gx = sgn * 0.5 * sp_g
        v_kb.rect(gx - 250.0, -40.0, 500.0, 40.0, layer="STEEL_PLATE")
        v_kb.rect(gx - 270.0, -d36, 540.0, 44.0, layer="STEEL_PLATE")
        v_kb.rect(gx - 12.0, -d36 + 44.0, 24.0, d36 - 84.0, layer="STEEL_PLATE")
    xl_k, xr_k = -0.5 * sp_g + 12.0, 0.5 * sp_g - 12.0
    yt_k, yb_k = -220.0, -d36 + 220.0
    # Top chord, bottom chord & K-diagonals (double-line rolled sections!)
    for yc_k in (yt_k, yb_k):
        v_kb.rect(xl_k, yc_k - 55.0, xr_k - xl_k, 110.0, layer="STEEL_PLATE")
    v_kb.poly([(xl_k + 80.0, yt_k - 55.0), (0.0, yb_k + 55.0), (xr_k - 80.0, yt_k - 55.0)], closed=False, layer="STEEL_PLATE")
    v_kb.poly([(xl_k + 80.0, yt_k - 145.0), (0.0, yb_k - 35.0), (xr_k - 80.0, yt_k - 145.0)], closed=False, layer="STEEL_PLATE")
    v_kb.dim_v(0.5 * sp_g + 380.0, -d36, 0.0, 0.5 * sp_g + 270.0)
    v_kb.view_title(0.0, -d36 - 480.0, "INTERMEDIATE K-BRACING CROSS-FRAME", "(SCALE 1:28, 5/36m & 3/25m SPAN)", title_h_paper=2.2)

    sheet.draw_notes_block(
        566.0,
        196.0,
        [
            "FULL 60.0m WIDENING CORRIDOR: 9.00m DS SERVICE (RL 99.000) + 50mm GAP + 11.00m DS MAIN (RL 100.900) + 50mm GAP + 28.00m EXISTING BRIDGE + 50mm GAP + 11.85m US MAIN (RL 100.900).",
            "SOLID-WEB BOLTED END CROSS-GIRDERS (3-COL x 9-ROW HSFG BOLTS + TOP SHEAR STUDS + FULL-DEPTH JACK STIFFENERS) ARE PROVIDED AT EVERY ABUTMENT & PIER FOR JACKING @ 700mm.",
            "INTERMEDIATE K-BRACING FRAMES (5 PER 36m SPAN, 3 PER 25m SPAN) PROVIDE LATERAL-TORSIONAL STABILITY DURING DECK CONCRETING & SERVICE.",
            "FOOTPATHS (1000mm DS SERVICE, 1350mm US MAIN, 300mm KERB) CARRY 3 NOS. UTILITY CONDUITS AND ARE DESIGNED FOR 5.0 kN/m2 LIVE LOAD.",
        ],
        max_chars=74,
        line_step_mm=3.55,
        h_txt=1.70,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-STL-GAD-03"
    tb["sheet_title"] = "COMPOSITE STEEL GIRDER TRANSVERSE SECTIONS\n(FULL 60m CORRIDOR SEC 4-4 & 5-5, END CROSS-GIRDER & K-BRACING)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized Composite Steel Girder Sheet 03 (Transverse Cross-Sections)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="03_Steel_Composite_SH03_Transverse_Sections_Bolted_End_CrossGirder_KBracing")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_steel_composite_sh03(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
