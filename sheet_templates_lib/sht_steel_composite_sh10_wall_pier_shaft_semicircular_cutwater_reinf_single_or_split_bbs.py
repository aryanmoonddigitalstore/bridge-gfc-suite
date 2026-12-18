# -*- coding: utf-8 -*-
"""Standardized Sheet Template: Wall Pier Shaft with Semicircular Cutwaters Reinf — Single (`PG2` SH-12) or Split (`PG4` SH-15) (`K-293` / `K-299` / `K-300`).

Filename Purpose (Self-Descriptive):
  `sht_steel_composite_sh10_wall_pier_shaft_semicircular_cutwater_reinf_single_or_split_bbs.py`
  - Bridge Type : Girder Bridge Wall-Type Pier (`1200mm` Thick, `R=600mm` Semicircular Cutwaters)
  - Sheet Role  : Sheets 12 & 15 — Complete Dimensional & Reinforcement Details + 3-Part `1:25` LVL G/H Links + Vector BBS:
      * `split_50mm_gap=False` -> Sheet 12 (`PG2` Single-Width `1200x10550` Stadium Wall Pier, Exact 4-Mark BBS `1, 2, 3, 4`)
      * `split_50mm_gap=True`  -> Sheet 15 (`PG4` Split-Width Stepped Twin D-Shaped Half-Stadium Piers `8500+50+10775` on ONE Monolithic `20050mm` Pile Cap, `dH=1900mm`, Stepped Pedestals `dH=500mm`, Exact 7-Mark BBS `1, 1a, 2, 2a, 3, 3a, 4`!)
  - v2.6 Upgrades (`K-299` + `K-300`):
      * Removed phantom Mark `1a` from Single SH-12; added genuine `if split:` geometry, D-shaped `half_stadium_binder` (`2/2a`), flush-end vertical bars (`3/3a`), and monolithic `20050mm` pile cap for Split SH-15!
      * Smooth `36`-segment cutwater semicircles + ALL `11` nose dots (`range(1,12)` -> `2x11=22`!), cosine cutwater shading lines, broken `100mm` PCC, `50mm` dashed embedment, top+bottom `300mm` hooks on Mark `(3)` (`u_up`), binder `(2)` dots OUTSIDE verticals (`K-300B`), & dedicated `PLAN OF PIER` + 3-Part `1:25` `LVL. G / LVL. H / PART ELEVATION`!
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
from sheet_templates_lib.sht_steel_composite_sh01_gad_elevation_field_splices_stepped_pier_pedestal import (
    STEEL_COMPOSITE_DEFAULT_PARAMS,
)
from sheet_templates_lib.sht_steel_composite_sh07_abutment_bored_pile_and_pile_cap_reinf_single_or_split_bbs import (
    _draw_broken_pcc_between_piles,
)


def _stadium_pts(cx: float, cy: float, straight_len: float, r: float, *, n_arc: int = 36) -> list[tuple[float, float]]:
    """Ultra-smooth (`36`-seg) vertical stadium / racetrack polygon with semicircular `R` cutwaters at top & bottom."""
    hl = 0.5 * straight_len
    pts: list[tuple[float, float]] = []
    for k in range(n_arc + 1):
        ang = math.radians(180.0 * k / n_arc)
        pts.append((cx + r * math.cos(ang), cy + hl + r * math.sin(ang)))
    for k in range(n_arc + 1):
        ang = math.radians(180.0 + 180.0 * k / n_arc)
        pts.append((cx + r * math.cos(ang), cy - hl + r * math.sin(ang)))
    return pts


def _half_stadium_pts_h(x_flat: float, x_outer: float, cy: float, r: float, *, n_arc: int = 36) -> list[tuple[float, float]]:
    """Horizontal D-shaped half-stadium (`x_flat` square face at 50mm gap, `x_outer` semicircular `R` cutwater nose)."""
    pts: list[tuple[float, float]] = []
    if x_outer < x_flat:
        xc_l = x_outer + r
        pts.append((x_flat, cy - r))
        pts.append((x_flat, cy + r))
        for k in range(n_arc + 1):
            ang = math.radians(90.0 + 180.0 * k / n_arc)
            pts.append((xc_l + r * math.cos(ang), cy + r * math.sin(ang)))
    else:
        xc_r = x_outer - r
        pts.append((x_flat, cy + r))
        pts.append((x_flat, cy - r))
        for k in range(n_arc + 1):
            ang = math.radians(-90.0 + 180.0 * k / n_arc)
            pts.append((xc_r + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def _stadium_pts_h(cx: float, cy: float, straight_len: float, r: float, *, n_arc: int = 36) -> list[tuple[float, float]]:
    """Horizontal full stadium polygon centered at `(cx, cy)`."""
    hl = 0.5 * straight_len
    pts: list[tuple[float, float]] = []
    for k in range(n_arc + 1):
        ang = math.radians(-90.0 + 180.0 * k / n_arc)
        pts.append((cx + hl + r * math.cos(ang), cy + r * math.sin(ang)))
    for k in range(n_arc + 1):
        ang = math.radians(90.0 + 180.0 * k / n_arc)
        pts.append((cx - hl + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def build_steel_composite_sh10(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized Wall Pier Shaft w/ Semicircular Cutwaters Reinf Sheet (Single SH-12 or Split SH-15)."""
    P = _deep_merge(STEEL_COMPOSITE_DEFAULT_PARAMS, params)
    split = bool(P.get("split_50mm_gap", False))
    pw_t = float(P["pier_shaft_t_mm"])  # 1200
    r_cw = float(P["pier_cutwater_r_mm"])  # 600
    cap_w, cap_h = float(P["pier_cap_w_mm"]), float(P["pier_cap_h_mm"])  # 2200 x 750
    hc, dp, sp = float(P["pile_cap_h_mm"]), float(P["pile_dia_mm"]), float(P["pile_pitch_mm"])
    W_srv, W_dsm, gap = float(P["W_ds_srv_mm"]), float(P["W_ds_main_mm"]), float(P["split_gap_mm"])
    h_main = 5200.0
    h_srv = 3300.0  # Stepped dH = 1900mm on split PG4!
    c = 50.0
    len_str_1 = 9350.0  # Total 9350 + 1200 = 10550
    w_pc_tot = (W_srv + gap + W_dsm) if split else 12300.0  # 20050 monolithic split cap or 12300 single

    if not stem:
        stem = ("15_Steel_Composite_SH15_Wall_Pier_Shaft_Cutwater_Reinf_Split50mmGap_PG4_BBS" if split
                else "12_Steel_Composite_SH12_Wall_Pier_Shaft_Cutwater_Reinf_SingleWidth_PG2_BBS")

    sheet = ConsultantSheet(sheet_id="STEEL_COMP_WALL_PIER_SHAFT_RF", paper="A1", base_scale=75.0)

    # =========================================================================
    # VIEW 1: ELEVATION ALONG L-L & ELEVATION ALONG T-T (Top-Left, Standard 1:100 / 1:75)
    # =========================================================================
    sc_el = 100.0 if split else 75.0
    v_el = sheet.add_viewport(
        "Elevation_LL_And_TT_Wall_Pier",
        origin_paper_mm=(52.0 if split else 64.0, 442.0),
        view_scale=sc_el,
        crop_box_paper_mm=(12.0, 368.0, 376.0, 582.0),
    )
    # --- 1A) L-L Elevation (ox = 0) ---
    l_xs = [-0.5 * sp, 0.5 * sp]
    v_el.rect(-2550.0, -hc, 5100.0, hc, layer="CONC_CUT")
    _draw_broken_pcc_between_piles(v_el, -2700.0, 2700.0, -hc - 100.0, 100.0, l_xs, dp)
    for px in l_xs:
        v_el.rect(px - 0.5 * dp, -hc - 2100.0, dp, 2100.0, layer="CONC_EDGE")
        v_el.poly([(px - 0.5 * dp, -hc), (px - 0.5 * dp, -hc + 50.0), (px + 0.5 * dp, -hc + 50.0), (px + 0.5 * dp, -hc)], closed=False, layer="CONC_HIDDEN")
        v_el.pile_wave_break(px, -hc - 1350.0, dp)
    v_el.rect(-0.5 * pw_t, 0.0, pw_t, h_main, layer="CONC_CUT")
    v_el.poly([
        (-0.5 * pw_t, h_main), (0.5 * pw_t, h_main), (0.5 * cap_w, h_main + 450.0),
        (0.5 * cap_w, h_main + cap_h), (-0.5 * cap_w, h_main + cap_h), (-0.5 * cap_w, h_main + 450.0),
    ], closed=True, layer="CONC_CUT")
    # Pedestals on cap top: Stepped dH=500mm twin pedestals if split (25m vs 36m span), or 2000mm twin pedestal!
    if split:
        v_el.rect(-1000.0, h_main + cap_h, 950.0, 760.0, layer="CONC_EDGE")  # 25m span side (+500mm step!)
        v_el.rect(50.0, h_main + cap_h, 950.0, 260.0, layer="CONC_EDGE")    # 36m span side
        v_el.dim_v(-1450.0, h_main + cap_h + 260.0, h_main + cap_h + 760.0, -1000.0)
    else:
        v_el.rect(-1000.0, h_main + cap_h, 2000.0, 260.0, layer="CONC_EDGE")
    v_el.centerline(0.0, -hc - 2350.0, 0.0, h_main + cap_h + 1350.0)
    v_el.axis_pointer(0.0, h_main + cap_h + 1100.0, "EXP. JOINT", side="R", len_paper=5.0, h_paper=1.55, cl_symbol=True)
    # Fixed `5100` dim clear of piles (top `1950|1200|1950` + overall `5100` at top of pile cap!)
    v_el.dim_h(-2550.0, -600.0, 650.0, 0.0)
    v_el.dim_h(-600.0, 600.0, 650.0, 0.0)
    v_el.dim_h(600.0, 2550.0, 650.0, 0.0)
    v_el.dim_h(-2550.0, 2550.0, 1450.0, 0.0)
    v_el.level_flag(-2550.0, -2950.0, 0.0, "RL 92.935", h_paper=1.55)
    v_el.level_flag(-2550.0, -2950.0, -hc, "RL 91.135", h_paper=1.55)
    v_el.view_title(0.0, -hc - 2850.0, "ELEVATION ALONG L-L", f"(SCALE 1:{int(round(sc_el))})", title_h_paper=2.05)

    # --- 1B) T-T Elevation (ox_tt) ---
    ox_tt = 2550.0 + 0.5 * w_pc_tot + (2800.0 if split else 2500.0)
    x0 = ox_tt - 0.5 * w_pc_tot
    if split:
        # ONE continuous monolithic `20050mm` pile cap on 6 piles!
        p_tt = [x0 + 750.0, x0 + 4350.0, x0 + 7950.0, x0 + W_srv + gap + 2500.0, x0 + W_srv + gap + 6100.0, x0 + W_srv + gap + 9700.0]
        v_el.rect(x0, -hc, w_pc_tot, hc, layer="CONC_CUT")
        _draw_broken_pcc_between_piles(v_el, x0 - 150.0, x0 + w_pc_tot + 150.0, -hc - 100.0, 100.0, p_tt, dp)
        # Left Service Shaft (`500` overhang + `8500` shaft, `h_srv=3300`, 3 pedestals) + `50mm` GAP + Right Main (`10775` shaft + `225` overhang, `h_main=5200`, 4 pedestals)
        xs_s0 = x0 + 500.0
        xs_m0 = x0 + 500.0 + 8500.0 + gap  # = x0 + 9050
        v_el.rect(xs_s0, 0.0, 8500.0, h_srv, layer="CONC_CUT")
        v_el.rect(xs_s0, h_srv, 8500.0, cap_h, layer="CONC_CUT")
        v_el.seg(xs_s0, h_srv + 450.0, xs_s0 + 8500.0, h_srv + 450.0, layer="CONC_FINE")
        v_el.rect(xs_m0, 0.0, 10775.0, h_main, layer="CONC_CUT")
        v_el.rect(xs_m0, h_main, 10775.0, cap_h, layer="CONC_CUT")
        v_el.seg(xs_m0, h_main + 450.0, xs_m0 + 10775.0, h_main + 450.0, layer="CONC_FINE")
        # Cosine-spaced vertical shading on outer R=600 cutwaters ONLY (inner gap faces are flat square!)
        for ksh in (1, 2, 3):
            off_c = r_cw * (1.0 - math.cos(math.radians(22.5 * ksh)))
            v_el.seg(xs_s0 + off_c, 0.0, xs_s0 + off_c, h_srv, layer="CONC_FINE")
            v_el.seg(xs_m0 + 10775.0 - off_c, 0.0, xs_m0 + 10775.0 - off_c, h_main, layer="CONC_FINE")
        v_el.seg(xs_s0 + r_cw, 0.0, xs_s0 + r_cw, h_srv, layer="CONC_FINE")
        v_el.seg(xs_m0 + 10775.0 - r_cw, 0.0, xs_m0 + 10775.0 - r_cw, h_main, layer="CONC_FINE")
        # 3 Service Pedestals + 4 Main Pedestals
        for px_s in (xs_s0 + 1400.0, xs_s0 + 4250.0, xs_s0 + 7100.0):
            v_el.rect(px_s - 500.0, h_srv + cap_h, 1000.0, 260.0, layer="CONC_EDGE")
        for px_m in (xs_m0 + 1112.5, xs_m0 + 3962.5, xs_m0 + 6812.5, xs_m0 + 9662.5):
            v_el.rect(px_m - 500.0, h_main + cap_h, 1000.0, 260.0, layer="CONC_EDGE")
        v_el.dim_h(x0, xs_s0, h_main + cap_h + 750.0, h_srv + cap_h, outboard_side="L")
        v_el.dim_h(xs_s0, xs_s0 + 8500.0, h_main + cap_h + 750.0, h_srv + cap_h)
        v_el.dim_h(xs_m0, xs_m0 + 10775.0, h_main + cap_h + 750.0, h_main + cap_h)
        v_el.dim_h(x0, x0 + w_pc_tot, h_main + cap_h + 1500.0, h_main + cap_h)
        v_el.text(xs_s0 + 8525.0, h_main + cap_h + 150.0, "50 GAP", h_paper=1.5, layer="TEXT_BOLD", align="BC")
        v_el.dim_v(x0 + w_pc_tot + 650.0, 0.0, h_main, xs_m0 + 10775.0)
        v_el.dim_v(x0 - 650.0, 0.0, h_srv, xs_s0)
    else:
        p_tt = [ox_tt - 1.5 * sp + j * sp for j in range(4)]
        v_el.rect(x0, -hc, w_pc_tot, hc, layer="CONC_CUT")
        _draw_broken_pcc_between_piles(v_el, x0 - 150.0, x0 + w_pc_tot + 150.0, -hc - 100.0, 100.0, p_tt, dp)
        # Asymmetric `500 | 10550 | 1250` shaft (`600 | 9350 | 600`)
        xp_0 = x0 + 500.0
        v_el.rect(xp_0, 0.0, 10550.0, h_main, layer="CONC_CUT")
        v_el.rect(xp_0, h_main, 10550.0, cap_h, layer="CONC_CUT")
        v_el.seg(xp_0, h_main + 450.0, xp_0 + 10550.0, h_main + 450.0, layer="CONC_FINE")
        for ksh in (1, 2, 3):
            off_c = r_cw * (1.0 - math.cos(math.radians(22.5 * ksh)))
            v_el.seg(xp_0 + off_c, 0.0, xp_0 + off_c, h_main, layer="CONC_FINE")
            v_el.seg(xp_0 + 10550.0 - off_c, 0.0, xp_0 + 10550.0 - off_c, h_main, layer="CONC_FINE")
        v_el.seg(xp_0 + r_cw, 0.0, xp_0 + r_cw, h_main, layer="CONC_FINE")
        v_el.seg(xp_0 + 10550.0 - r_cw, 0.0, xp_0 + 10550.0 - r_cw, h_main, layer="CONC_FINE")
        for g_i in range(4):
            pgx = xp_0 + 1000.0 + g_i * 2850.0
            v_el.rect(pgx - 500.0, h_main + cap_h, 1000.0, 260.0, layer="CONC_EDGE")
        v_el.dim_h(x0, xp_0, h_main + cap_h + 750.0, h_main + cap_h, outboard_side="L")
        v_el.dim_h(xp_0, xp_0 + 10550.0, h_main + cap_h + 750.0, h_main + cap_h)
        v_el.dim_h(xp_0 + 10550.0, x0 + w_pc_tot, h_main + cap_h + 750.0, h_main + cap_h, outboard_side="R")
        v_el.dim_h(x0, x0 + w_pc_tot, h_main + cap_h + 1500.0, h_main + cap_h)
        v_el.dim_v(x0 + w_pc_tot + 600.0, 0.0, h_main, xp_0 + 10550.0)

    for px in p_tt:
        v_el.rect(px - 0.5 * dp, -hc - 2100.0, dp, 2100.0, layer="CONC_EDGE")
        v_el.poly([(px - 0.5 * dp, -hc), (px - 0.5 * dp, -hc + 50.0), (px + 0.5 * dp, -hc + 50.0), (px + 0.5 * dp, -hc)], closed=False, layer="CONC_HIDDEN")
        v_el.pile_wave_break(px, -hc - 1350.0, dp)
    v_el.view_title(ox_tt, -hc - 2850.0, "ELEVATION ALONG T-T AXIS", f"(SCALE 1:{int(round(sc_el))})", title_h_paper=2.05)

    # =========================================================================
    # VIEW 2: SECTION B-B & SECTION A-A (Wall Pier Shaft Reinf — Bottom-Left, 1:100 / 1:75)
    # =========================================================================
    sc_sc = 100.0 if split else 75.0
    v_sc = sheet.add_viewport(
        "Section_BB_And_Section_AA_Wall_Pier_Reinf",
        origin_paper_mm=(52.0 if split else 64.0, 232.0),
        view_scale=sc_sc,
        crop_box_paper_mm=(12.0, 152.0, 376.0, 365.0),
    )
    # --- 2A) Section B-B (ox = 0): Full 5100 cap + 2 piles + PCC + NO phantom 1a + Binder (2) dots OUTSIDE vertical bars (K-300B)! ---
    v_sc.rect(-2550.0, -hc, 5100.0, hc, layer="CONC_CUT")
    _draw_broken_pcc_between_piles(v_sc, -2700.0, 2700.0, -hc - 100.0, 100.0, l_xs, dp)
    for px in l_xs:
        v_sc.rect(px - 0.5 * dp, -hc - 1500.0, dp, 1500.0, layer="CONC_EDGE")
        v_sc.pile_wave_break(px, -hc - 1050.0, dp)
    v_sc.rect(-0.5 * pw_t, 0.0, pw_t, h_main, layer="CONC_CUT")
    v_sc.poly([
        (-0.5 * pw_t, h_main), (0.5 * pw_t, h_main), (0.5 * cap_w, h_main + 450.0),
        (0.5 * cap_w, h_main + cap_h), (-0.5 * cap_w, h_main + cap_h), (-0.5 * cap_w, h_main + 450.0),
    ], closed=True, layer="CONC_CUT")
    # Vertical bars `(1)` on BOTH faces (zero phantom `1a` on single!) w/ 300 outward hooks at bottom & top
    # Horizontal binder `(2)` dots placed OUTSIDE vertical bars (`|x| = 0.5*pw_t - c - 12`, verticals inside at `0.5*pw_t - c - 36`!)
    for sgn in (-1.0, 1.0):
        x_dot_b = sgn * (0.5 * pw_t - c - 12.0)
        x_vert = sgn * (0.5 * pw_t - c - 36.0)
        v_sc.rebar_poly([(x_vert + sgn * 300.0, -hc + 100.0), (x_vert, -hc + 100.0), (x_vert, h_main + cap_h - 100.0), (x_vert + sgn * 300.0, h_main + cap_h - 100.0)])
        v_sc.rebar_dot_row(x_dot_b, 200.0, x_dot_b, h_main - 180.0, 18, 16.0)
    # Cross-link `(4)` representative line + K-300A range arrow (routed LEFT to keep B-B/A-A corridor 100% open!)
    v_sc.rebar_poly([(-0.5 * pw_t + c + 24.0, 2600.0), (0.5 * pw_t - c - 24.0, 2600.0)], layer="REBAR_STIR")
    v_sc.range_arrow((0.0, 350.0), (0.0, h_main - 250.0), cross_pt=(0.0, 2600.0), mark="4", desc="T10 LINKS\n@400V STG", elbow_pt=(-0.5 * pw_t - 750.0, 2750.0), side="L", h_paper=1.55)
    v_sc.bar_callout(-0.5 * pw_t + c + 36.0, 4150.0, -0.5 * pw_t - 750.0, 4350.0, "1", "T25 FACE VERT\n(BOTH FACES)", side="L", h_paper=1.55)
    v_sc.bar_callout(-0.5 * pw_t + c + 12.0, 1250.0, -0.5 * pw_t - 750.0, 1250.0, "2", "T16@150\nOUTER BINDER", side="L", h_paper=1.55)
    v_sc.text(-0.5 * pw_t - 120.0, -hc + 250.0, "300", h_paper=1.45, layer="TEXT_STD", align="MR")
    v_sc.text(0.5 * pw_t + 120.0, -hc + 250.0, "300", h_paper=1.45, layer="TEXT_STD", align="ML")
    v_sc.view_title(0.0, -hc - 2150.0, "SECTION B-B", f"(SCALE 1:{int(round(sc_sc))})", title_h_paper=2.05)

    # --- 2B) Section A-A (ox_aa = ox_tt): Longitudinal Shaft Reinf w/ top+bot 300mm inward hooks on `(3)` (`u_up` `]`)! ---
    ox_aa = ox_tt
    xa0 = ox_aa - 0.5 * w_pc_tot
    v_sc.rect(xa0, -hc, w_pc_tot, hc, layer="CONC_CUT")
    _draw_broken_pcc_between_piles(v_sc, xa0 - 150.0, xa0 + w_pc_tot + 150.0, -hc - 100.0, 100.0, p_tt, dp)
    for px in p_tt:
        v_sc.rect(px - 0.5 * dp, -hc - 1500.0, dp, 1500.0, layer="CONC_EDGE")
        v_sc.pile_wave_break(px, -hc - 1050.0, dp)

    if split:
        # Left Service Shaft (`8500`, `h_srv=3300`) + 50mm GAP + Right Main Shaft (`10775`, `h_main=5200`)
        xs_s0 = xa0 + 500.0
        xs_m0 = xa0 + 500.0 + 8500.0 + gap
        for x_sh, w_sh, h_sh, m_v, m_b, m_n in (
            (xs_s0, 8500.0, h_srv, "1a", "2a", "3a"),
            (xs_m0, 10775.0, h_main, "1", "2", "3"),
        ):
            v_sc.rect(x_sh, 0.0, w_sh, h_sh, layer="CONC_CUT")
            v_sc.rect(x_sh, h_sh, w_sh, cap_h, layer="CONC_CUT")
            # Nose & flat-end verticals `(3)`/`(3a)` w/ BOTH top AND bottom 300mm inward hooks (`u_up` `]`!)
            for xl_n, sgn_in in ((x_sh + c + 24.0, 1.0), (x_sh + w_sh - c - 24.0, -1.0)):
                v_sc.rebar_poly([
                    (xl_n + sgn_in * 300.0, -hc + 100.0), (xl_n, -hc + 100.0),
                    (xl_n, h_sh + cap_h - 100.0), (xl_n + sgn_in * 300.0, h_sh + cap_h - 100.0),
                ])
            # Representative face vertical `(1)`/`(1a)` + horizontal range arrow (`K-300A`!)
            xv_rep = x_sh + 0.35 * w_sh
            v_sc.rebar_poly([(xv_rep, -hc + 100.0), (xv_rep, h_sh + cap_h - 100.0)])
            v_sc.range_arrow(
                (x_sh + 650.0, 0.35 * h_sh), (x_sh + w_sh - 650.0, 0.35 * h_sh),
                cross_pt=(xv_rep, 0.35 * h_sh),
                mark=m_v, desc=f"T25 VERT ({'SRV' if m_v=='1a' else 'MAIN'})",
                elbow_pt=(x_sh + 0.35 * w_sh, h_sh + cap_h + 1050.0), side="R" if m_v == "1" else "L", h_paper=1.5,
            )
            # Representative D-binder `(2)`/`(2a)` + vertical range arrow (2a routed UP into step bay clear of B-B!)
            yb_rep = 0.68 * h_sh
            v_sc.rebar_poly([(x_sh + c, yb_rep), (x_sh + w_sh - c, yb_rep)], layer="REBAR_STIR")
            el_2 = (x_sh + w_sh + 650.0, yb_rep + 350.0) if m_b == "2" else (x_sh + 0.72 * w_sh + 450.0, h_sh + cap_h + 1050.0)
            v_sc.range_arrow(
                (x_sh + 0.72 * w_sh, 180.0), (x_sh + 0.72 * w_sh, h_sh - 180.0),
                cross_pt=(x_sh + 0.72 * w_sh, yb_rep),
                mark=m_b, desc=f"T16@150 D-BINDER",
                elbow_pt=el_2, side="R", h_paper=1.5,
            )
        v_sc.bar_callout(xs_s0 + c + 24.0, 1450.0, xs_s0 - 650.0, 1200.0, "3a", "2x11-T25\nSRV ENDS", side="L", h_paper=1.5)
        v_sc.bar_callout(xs_m0 + 10775.0 - c - 24.0, 2100.0, xs_m0 + 10775.0 + 650.0, 1850.0, "3", "2x11-T25\nMAIN ENDS", side="R", h_paper=1.5)
    else:
        xp_0 = xa0 + 500.0
        v_sc.rect(xp_0, 0.0, 10550.0, h_main, layer="CONC_CUT")
        v_sc.rect(xp_0, h_main, 10550.0, cap_h, layer="CONC_CUT")
        for g_i in range(4):
            pgx = xp_0 + 1000.0 + g_i * 2850.0
            v_sc.rect(pgx - 500.0, h_main + cap_h, 1000.0, 260.0, layer="CONC_EDGE")
        # Nose bars `(3)` w/ BOTH top & bottom 300mm inward hooks!
        for xl_n, sgn_in in ((xp_0 + c + 24.0, 1.0), (xp_0 + 10550.0 - c - 24.0, -1.0)):
            v_sc.rebar_poly([
                (xl_n + sgn_in * 300.0, -hc + 100.0), (xl_n, -hc + 100.0),
                (xl_n, h_main + cap_h - 100.0), (xl_n + sgn_in * 300.0, h_main + cap_h - 100.0),
            ])
        # Representative vertical `(1)` + horizontal range arrow (`K-300A`!)
        xv_r = xp_0 + 3600.0
        v_sc.rebar_poly([(xv_r, -hc + 100.0), (xv_r, h_main + cap_h - 100.0)])
        v_sc.range_arrow((xp_0 + 650.0, 1900.0), (xp_0 + 9900.0, 1900.0), cross_pt=(xv_r, 1900.0), mark="1", desc="160-T25 VERT", elbow_pt=(xv_r + 650.0, h_main + cap_h + 1050.0), side="R", h_paper=1.55)
        # Representative binder `(2)` + vertical range arrow
        v_sc.rebar_poly([(xp_0 + c, 3450.0), (xp_0 + 10550.0 - c, 3450.0)], layer="REBAR_STIR")
        v_sc.range_arrow((xp_0 + 7400.0, 180.0), (xp_0 + 7400.0, h_main - 180.0), cross_pt=(xp_0 + 7400.0, 3450.0), mark="2", desc="T16@150 STADIUM", elbow_pt=(xp_0 + 10550.0 + 650.0, 3450.0), side="R", h_paper=1.55)
        v_sc.bar_callout(xp_0 + c + 24.0, 2600.0, xp_0 - 650.0, 2600.0, "3", "2x11-T25\nCUTWATER", side="L", h_paper=1.55)
    v_sc.view_title(ox_aa, -hc - 2150.0, "SECTION A-A", f"(SCALE 1:{int(round(sc_sc))})", title_h_paper=2.05)

    # =========================================================================
    # VIEW 3: HORIZONTAL `PLAN OF PIER` (DIMENSIONAL) & `REINF. PLAN OF PIER` (Bottom-Left, 1:100 / 1:75)
    # =========================================================================
    v_hp = sheet.add_viewport(
        "Pier_Dimensional_And_Reinf_Plans_Horizontal",
        origin_paper_mm=(195.0, 112.0),
        view_scale=(100.0 if split else 75.0),
        crop_box_paper_mm=(12.0, 46.0, 376.0, 150.0),
    )
    if split:
        # Horizontal D-shaped Twin Split Piers (`8500 + 50 + 10775 = 19325mm`) in Reinf Plan!
        x_tot0 = -0.5 * 19325.0
        x_s_l, x_s_r = x_tot0, x_tot0 + 8500.0
        x_m_l, x_m_r = x_s_r + gap, x_s_r + gap + 10775.0
        # Outer concrete D-shapes (`36`-seg outer R=600 cutwaters + flat square ends at 50mm gap!)
        v_hp.poly(_half_stadium_pts_h(x_s_r, x_s_l, 0.0, r_cw), closed=True, layer="CONC_CUT")
        v_hp.poly(_half_stadium_pts_h(x_m_l, x_m_r, 0.0, r_cw), closed=True, layer="CONC_CUT")
        # D-shaped horizontal binders `(2a)` SRV & `(2)` MAIN!
        v_hp.poly(_half_stadium_pts_h(x_s_r - c, x_s_l + c, 0.0, r_cw - c), closed=True, layer="REBAR_STIR")
        v_hp.poly(_half_stadium_pts_h(x_m_l + c, x_m_r - c, 0.0, r_cw - c), closed=True, layer="REBAR_STIR")
        # FULL visible face vertical dots `(1a)` SRV & `(1)` MAIN (`K-300B`!) + alternating 180-deg cross-links `(4)`!
        for x_str0, x_str1, n_dots in ((x_s_l + r_cw, x_s_r - 120.0, 26), (x_m_l + 120.0, x_m_r - r_cw, 34)):
            p_top = v_hp.rebar_dot_row(x_str0, r_cw - c - 34.0, x_str1, r_cw - c - 34.0, n_dots, 25.0)
            p_bot = v_hp.rebar_dot_row(x_str0, -r_cw + c + 34.0, x_str1, -r_cw + c + 34.0, n_dots, 25.0)
            for idx_k in range(0, n_dots, 2):
                xl = p_top[idx_k][0]
                v_hp.rebar_poly([(xl, -r_cw + c + 24.0), (xl, r_cw - c - 24.0)], layer="REBAR_STIR", dashed=(idx_k % 4 == 2))
        # ALL `11` nose arc dots (`range(1,12)`) on outer noses + `11` flush-end dots along BOTH flat faces at 50mm gap!
        r_d = r_cw - c - 34.0
        for ka in range(1, 12):
            ang_l = math.radians(90.0 + 180.0 * ka / 12.0)
            v_hp.rebar_dot(x_s_l + r_cw + r_d * math.cos(ang_l), r_d * math.sin(ang_l), 25.0)
            ang_r = math.radians(-90.0 + 180.0 * ka / 12.0)
            v_hp.rebar_dot(x_m_r - r_cw + r_d * math.cos(ang_r), r_d * math.sin(ang_r), 25.0)
        v_hp.rebar_dot_row(x_s_r - c - 34.0, -r_d + 40.0, x_s_r - c - 34.0, r_d - 40.0, 11, 25.0)
        v_hp.rebar_dot_row(x_m_l + c + 34.0, -r_d + 40.0, x_m_l + c + 34.0, r_d - 40.0, 11, 25.0)
        v_hp.dim_h(x_s_l, x_s_r, r_cw + 550.0, r_cw)
        v_hp.dim_h(x_m_l, x_m_r, r_cw + 550.0, r_cw)
        v_hp.dim_h(x_s_l, x_m_r, r_cw + 1250.0, r_cw)
        v_hp.dim_v(x_s_l - 650.0, -r_cw, r_cw, x_s_l)
        v_hp.section_cut_arrow(x_s_l - 350.0, 0.0, "A", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.0, scale_mult=0.72)
        v_hp.section_cut_arrow(x_m_r + 350.0, 0.0, "A", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.0, scale_mult=0.72)
        v_hp.text(x_s_r + 0.5 * gap, -r_cw - 500.0, "50mm EXP. GAP (FLUSH FLAT ENDS)", h_paper=1.5, layer="TEXT_BOLD", align="TC")
        v_hp.view_title(0.0, -r_cw - 1450.0, "REINF. PLAN OF SPLIT D-SHAPED PIER SHAFTS (19325mm)", "(SCALE 1:100, OUTER R=600 CUTWATERS)", title_h_paper=2.0)
    else:
        # Single-width Horizontal Reinf Plan of `1200 x 10550` Stadium Pier (`36`-seg smooth arcs + ALL 11 nose dots!)
        v_hp.poly(_stadium_pts_h(0.0, 0.0, len_str_1, r_cw), closed=True, layer="CONC_CUT")
        v_hp.poly(_stadium_pts_h(0.0, 0.0, len_str_1, r_cw - c), closed=True, layer="REBAR_STIR")
        p_t = v_hp.rebar_dot_row(-0.5 * len_str_1, r_cw - c - 34.0, 0.5 * len_str_1, r_cw - c - 34.0, 34, 25.0)
        v_hp.rebar_dot_row(-0.5 * len_str_1, -r_cw + c + 34.0, 0.5 * len_str_1, -r_cw + c + 34.0, 34, 25.0)
        for idx_k in range(0, 34, 2):
            xl = p_t[idx_k][0]
            v_hp.rebar_poly([(xl, -r_cw + c + 24.0), (xl, r_cw - c - 24.0)], layer="REBAR_STIR", dashed=(idx_k % 4 == 2))
        r_d = r_cw - c - 34.0
        for ka in range(1, 12):  # ALL 11 nose dots (`2x11 = 22`!)
            ang_l = math.radians(90.0 + 180.0 * ka / 12.0)
            v_hp.rebar_dot(-0.5 * len_str_1 + r_d * math.cos(ang_l), r_d * math.sin(ang_l), 25.0)
            ang_r = math.radians(-90.0 + 180.0 * ka / 12.0)
            v_hp.rebar_dot(0.5 * len_str_1 + r_d * math.cos(ang_r), r_d * math.sin(ang_r), 25.0)
        v_hp.dim_h(-0.5 * len_str_1 - r_cw, -0.5 * len_str_1, r_cw + 550.0, r_cw, outboard_side="L")
        v_hp.dim_h(-0.5 * len_str_1, 0.5 * len_str_1, r_cw + 550.0, r_cw)
        v_hp.dim_h(0.5 * len_str_1, 0.5 * len_str_1 + r_cw, r_cw + 550.0, r_cw, outboard_side="R")
        v_hp.dim_h(-0.5 * len_str_1 - r_cw, 0.5 * len_str_1 + r_cw, r_cw + 1250.0, r_cw)
        v_hp.dim_v(-0.5 * len_str_1 - r_cw - 550.0, -r_cw, r_cw, -0.5 * len_str_1 - r_cw)
        v_hp.section_cut_arrow(-0.5 * len_str_1 - r_cw - 250.0, 0.0, "A", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.0, scale_mult=0.72)
        v_hp.section_cut_arrow(0.5 * len_str_1 + r_cw + 250.0, 0.0, "A", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.0, scale_mult=0.72)
        v_hp.section_cut_arrow(0.0, -r_cw - 350.0, "B", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.0, scale_mult=0.72)
        v_hp.section_cut_arrow(0.0, r_cw + 350.0, "B", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.0, scale_mult=0.72)
        v_hp.view_title(0.0, -r_cw - 1350.0, "REINF. PLAN OF STADIUM PIER (1200x10550)", "(SCALE 1:75, R=600mm CUTWATERS)", title_h_paper=2.0)

    # =========================================================================
    # VIEW 4: DEDICATED DIMENSIONAL `PLAN OF PIER` (Top-Center) + 3-PART `1:25` `LVL. G / LVL. H / PART ELEV` (Bottom-Center)
    # =========================================================================
    v_dp = sheet.add_viewport(
        "Dimensional_Plan_Of_Pier_And_Staggered_Links",
        origin_paper_mm=(458.0, 488.0),
        view_scale=(125.0 if split else 100.0),
        crop_box_paper_mm=(376.0, 355.0, 558.0, 582.0),
    )
    # Dimensional Concrete Plan of Pier on Pile Cap (`5100 x 12300` or `5100 x 20050`)
    v_dp.rect(-0.5 * w_pc_tot, -2550.0, w_pc_tot, 5100.0, layer="CONC_EDGE")
    if split:
        xs_sl = -0.5 * w_pc_tot + 500.0
        xs_ml = xs_sl + 8500.0 + gap
        v_dp.poly(_half_stadium_pts_h(xs_sl + 8500.0, xs_sl, 0.0, r_cw), closed=True, layer="CONC_CUT")
        v_dp.poly(_half_stadium_pts_h(xs_ml, xs_ml + 10775.0, 0.0, r_cw), closed=True, layer="CONC_CUT")
    else:
        xp_c = -0.5 * w_pc_tot + 500.0 + 0.5 * 10550.0
        v_dp.poly(_stadium_pts_h(xp_c, 0.0, len_str_1, r_cw), closed=True, layer="CONC_CUT")
    v_dp.centerline(-0.5 * w_pc_tot - 700.0, 0.0, 0.5 * w_pc_tot + 700.0, 0.0)
    v_dp.centerline(0.0, -3200.0, 0.0, 3200.0)
    v_dp.oval_grid_bubble(0.5 * w_pc_tot + 1150.0, 0.0, "T", rx_paper=3.2, ry_paper=2.4)
    v_dp.oval_grid_bubble(0.0, 3600.0, "L", rx_paper=3.2, ry_paper=2.4)
    v_dp.dim_h(-0.5 * w_pc_tot, 0.5 * w_pc_tot, -3250.0, -2550.0)
    v_dp.dim_v(-0.5 * w_pc_tot - 950.0, -2550.0, 2550.0, -0.5 * w_pc_tot)
    v_dp.view_title(0.0, -4550.0, "PLAN OF PIER (DIMENSIONAL)", f"(SCALE 1:{int(round(v_dp.view_scale))})", title_h_paper=2.0)

    # 3-Part Enlarged `1:25` Staggered Links (`LVL. G`, `LVL. H`, `PART ELEVATION @ 400V`) (Center-Right, Y=46..350)
    v_lk = sheet.add_viewport(
        "Enlarged_1to25_Staggered_Links_LVL_GH_PartElev",
        origin_paper_mm=(424.0, 265.0),
        view_scale=25.0,
        crop_box_paper_mm=(380.0, 46.0, 558.0, 352.0),
    )
    for yl_0, lbl_l, shift in ((1250.0, "PLAN AT LVL. G", 0), (-350.0, "PLAN AT LVL. H", 1)):
        v_lk.rect(0.0, yl_0, 2400.0, pw_t, layer="CONC_CUT")
        v_lk.rebar_poly([(0.0, yl_0 + c), (2400.0, yl_0 + c)], layer="REBAR_STIR")
        v_lk.rebar_poly([(0.0, yl_0 + pw_t - c), (2400.0, yl_0 + pw_t - c)], layer="REBAR_STIR")
        xs_v = [180.0 + k * 236.0 for k in range(10)]
        for k, xv in enumerate(xs_v):
            v_lk.rebar_dot(xv, yl_0 + c + 32.0, 25.0)
            v_lk.rebar_dot(xv, yl_0 + pw_t - c - 32.0, 25.0)
            if (k % 2) == shift:
                v_lk.rebar_poly([(xv + 24.0, yl_0 + c + 140.0), (xv + 24.0, yl_0 + c), (xv - 24.0, yl_0 + c), (xv - 24.0, yl_0 + pw_t - c), (xv + 24.0, yl_0 + pw_t - c), (xv + 24.0, yl_0 + pw_t - c - 140.0)], layer="REBAR_STIR")
        v_lk.text(1200.0, yl_0 - 220.0, lbl_l, h_paper=1.65, layer="TEXT_BOLD", align="TC")
    v_lk.dim_h(180.0, 416.0, 1250.0 + pw_t + 220.0, 1250.0 + pw_t)
    # PART ELEVATION showing 400mm vertical pitch stagger
    yp_e = -2450.0
    v_lk.rect(0.0, yp_e, 2400.0, 1450.0, layer="CONC_CUT")
    for k in range(10):
        xv = 180.0 + k * 236.0
        v_lk.rebar_poly([(xv, yp_e + 60.0), (xv, yp_e + 1390.0)])
        ylk = yp_e + (320.0 if (k % 2 == 0) else 720.0)
        v_lk.rebar_dot(xv, ylk, 16.0, ringed=True)
        v_lk.rebar_dot(xv, ylk + 400.0 if ylk + 400.0 < yp_e + 1350.0 else ylk - 400.0, 16.0, ringed=True)
    v_lk.dim_v(-220.0, yp_e + 320.0, yp_e + 720.0, 180.0)
    v_lk.text(1200.0, yp_e - 240.0, "PART ELEVATION (LINKS @ 400 V)", h_paper=1.65, layer="TEXT_BOLD", align="TC")
    v_lk.view_title(1200.0, yp_e - 680.0, "STAGGERED 180-DEG LINKS (MARK 4)", "(SCALE 1:25)", title_h_paper=2.0)

    # =========================================================================
    # VIEW 5: EXACT 4-MARK (SINGLE) OR 7-MARK (SPLIT) VECTOR BBS + NOTES (Right Tower)
    # =========================================================================
    if split:
        bbs_p10 = [
            {"mark": "1",  "dia": 25, "loc": "MAIN FACE VERT", "nos": 174, "shape": "u_up",                "dims": "300+7560+300",               "cut_len_mm": 8160},
            {"mark": "1a", "dia": 25, "loc": "SRV FACE VERT",  "nos": 136, "shape": "u_up",                "dims": "300+5660+300",               "cut_len_mm": 6260},
            {"mark": "2",  "dia": 16, "loc": "MAIN D-BINDER",  "nos": 36,  "shape": "half_stadium_binder", "dims": "10175+R550+1100+2x72d",      "cut_len_mm": 25482},
            {"mark": "2a", "dia": 16, "loc": "SRV D-BINDER",   "nos": 23,  "shape": "half_stadium_binder", "dims": "7900+R550+1100+2x72d",       "cut_len_mm": 20932},
            {"mark": "3",  "dia": 25, "loc": "MAIN NOSE/END",  "nos": 22,  "shape": "u_up",                "dims": "300+7560+300",               "cut_len_mm": 8160},
            {"mark": "3a", "dia": 25, "loc": "SRV NOSE/END",   "nos": 22,  "shape": "u_up",                "dims": "300+5660+300",               "cut_len_mm": 6260},
            {"mark": "4",  "dia": 10, "loc": "LINKS 236x400",  "nos": 956, "shape": "link_180_both",       "dims": "120+1100+120",               "cut_len_mm": 1340},
        ]
        row_h_b = 8.0
        sched_title = "SCHEDULE OF SPLIT WALL PIER SHAFTS (PG4 - DSP1)"
    else:
        bbs_p10 = [
            {"mark": "1", "dia": 25, "loc": "FACE VERT MAIN",  "nos": 160, "shape": "u_up",           "dims": "300+7560+300",               "cut_len_mm": 8160},
            {"mark": "2", "dia": 16, "loc": "STADIUM @150",    "nos": 36,  "shape": "stadium_binder", "dims": "9350 STRT + R550 + 2x72d",   "cut_len_mm": 24460},
            {"mark": "3", "dia": 25, "loc": "NOSE ARCS 2x11",  "nos": 22,  "shape": "u_up",           "dims": "300+7560+300",               "cut_len_mm": 8160},
            {"mark": "4", "dia": 10, "loc": "LINKS 236x400",   "nos": 520, "shape": "link_180_both",  "dims": "120+1100+120",               "cut_len_mm": 1340},
        ]
        row_h_b = 8.8
        sched_title = "SCHEDULE OF WALL PIER SHAFT (PG2 - USP1 & USP2)"

    yb_bbs, _ = sheet.draw_vector_bbs_table(
        564.0,
        575.0,
        bbs_p10,
        title=sched_title,
        width_mm=263.0,
        row_h_mm=row_h_b,
        register_view_id="BBS_Schedule_Wall_Pier_Shaft",
    )
    notes_p10 = [
        "CONCRETE GRADE IN WALL PIER SHAFT = M35, REINFORCEMENT = Fe-500 (IS:1786), CLEAR COVER = 50mm.",
        "WALL PIER SHAFT (1200mm THICK) HAS HYDRODYNAMIC R = 600mm SEMICIRCULAR CUTWATERS ON OUTER ENDS.",
        "HORIZONTAL STADIUM / D-SHAPED BINDERS (2, 2a) PLACE OUTSIDE VERTICAL BARS WITH STAGGERED 2x72*DIA (2304mm) LAPS.",
        "ALL FACE & NOSE VERTICAL BARS (1, 1a, 3, 3a) HAVE 300mm 90-DEG HOOKS AT BOTH PILE CAP BOTTOM & PIER CAP TOP.",
        "10mm DIA 180-DEG CROSS-LINKS (4) ARE STAGGERED AT ALTERNATE VERTICAL BARS (236mm H x 400mm V AT LVL. G & LVL. H).",
    ]
    if split:
        notes_p10.append("SPLIT PIER PG4 (DSP1): MONOLITHIC 20050mm PILE CAP SUPPORTS STEPPED SHAFTS (SRV 8500 H=3300 | 50 GAP | MAIN 10775 H=5200).")
        notes_p10.append("STEP TWIN BEARING PEDESTALS BY dH = 500mm ALONG L-L AT 25m/36m SPAN TRANSITION.")
    else:
        notes_p10.append("APPLICABLE PIER LOCATION: PG2 SINGLE-WIDTH WALL PIER (USP1 & USP2), ASYMMETRIC OFFSET 500 | 10550 | 1250 ON 12300 CAP.")

    sheet.draw_notes_block(
        564.0,
        yb_bbs - 7.5,
        notes_p10,
        max_chars=74,
        line_step_mm=3.65,
        h_txt=1.75,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-STL-PIR-15" if split else "AIC-STL-PIR-12"
    sp_lbl = "SPLIT PG4 - DSP1" if split else "SINGLE PG2 - USP1/USP2"
    tb["sheet_title"] = f"WALL PIER SHAFT WITH R=600 CUTWATERS ({sp_lbl})\nDIMENSIONAL & REINFORCEMENT DETAILS + BBS"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized Wall Pier Shaft w/ Semicircular Cutwaters Reinf (Single or Split)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--split-50mm-gap", action="store_true")
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    if args.split_50mm_gap:
        ov["split_50mm_gap"] = True
    print(json.dumps(build_steel_composite_sh10(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
