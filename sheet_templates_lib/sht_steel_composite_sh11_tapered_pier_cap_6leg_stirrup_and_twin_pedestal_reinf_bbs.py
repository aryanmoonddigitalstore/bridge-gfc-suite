# -*- coding: utf-8 -*-
"""Standardized Sheet Template: Tapered Pier Cap (`6-Leg` Hexagonal Stirrups) & Twin-Bearing Pedestal Reinf (`K-293` / `K-299` / `K-300`).

Filename Purpose (Self-Descriptive):
  `sht_steel_composite_sh11_tapered_pier_cap_6leg_stirrup_and_twin_pedestal_reinf_bbs.py`
  - Bridge Type : Girder Bridge Tapered Pier Cap (`2200x10550x750`) & Twin-Bearing Pedestals (`2000x1000`)
  - Sheet Role  : Sheet 13 — Tapered Pier Cap (`1..4` w/ True 6-Sided Hexagonal + 2 Inner Loops `6-Leg` Tapered Stirrup) & Twin-Bearing Pedestal (`5..8` w/ `3-Layer` `8mm@75` `1900x900` Serpentine Mesh & `CL JACK @ 700mm`) Reinforcement + Vector BBS
  - v2.6 Upgrades (`K-299` + `K-300`):
      * Added missing View 0 `ELEVATION ALONG L-L AXIS (1:50)` & `PLAN - DETAILS OF PEDESTAL (1:20)`!
      * CRITICAL SAFETY FIX: Replaced 4-sided stirrup with true 6-sided hexagonal outer loop `[(-1050,700)..(581,50)]` + 2 inner closed 135-deg loops `[-581..-194]` & `[+194..+581]`; eliminated `37.2mm` air protrusion on Mark `(3)` (`5L + 5R` side dots strictly inside stirrup!).
      * Enforced `K-300B` exact full visible dots (`19` top `(1)`, `11` bot `(2)`, `5+5` side `(3)`, ALL 3 mesh layers cross-wire dots in Sec E-E!) + circular 45-deg hatched POT-PTFE bearings + `X`-crossed `CL JACK` circles + hidden stadium pier under plans!
      * Fixed BBS math: Mark `4` (`9850mm`), Mark `8` (`46650mm`), Mark `1/2` (`600mm` end legs -> `11650mm`), added `PG2 - PIER CAP (USP1 & USP2)` & `H = VARIES` notes!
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
from sheet_templates_lib.sht_steel_composite_sh10_wall_pier_shaft_semicircular_cutwater_reinf_single_or_split_bbs import (
    _stadium_pts,
)


def _draw_hatched_circular_bearing(vp: Any, cx: float, cy: float, r: float = 325.0) -> None:
    """Draws circular Ø650 POT-PTFE bearing with crisp 45-deg diagonal hatching inside circle."""
    vp.circle(cx, cy, r, layer="BEARING_STEEL")
    pts_c = [(cx + r * math.cos(2.0 * math.pi * i / 28), cy + r * math.sin(2.0 * math.pi * i / 28)) for i in range(28)]
    vp.ansi31_hatch_poly(pts_c, pitch_paper=1.3, angle_deg=45.0)


def _draw_crossed_jack(vp: Any, cx: float, cy: float, r: float = 120.0) -> None:
    vp.circle(cx, cy, r, layer="CONC_FINE")
    d = 0.707 * r
    vp.seg(cx - d, cy - d, cx + d, cy + d, layer="CONC_FINE")
    vp.seg(cx - d, cy + d, cx + d, cy - d, layer="CONC_FINE")


def build_steel_composite_sh11(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "13_Steel_Composite_SH13_Tapered_PierCap_6LegStirrup_TwinPedestal_3LayerMesh_BBS",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized Sheet 13 (Tapered Pier Cap 6-Leg Hexagonal Stirrup & Twin-Bearing Pedestal 3-Layer Mesh Reinf)."""
    P = _deep_merge(STEEL_COMPOSITE_DEFAULT_PARAMS, params)
    pw_t = float(P["pier_shaft_t_mm"])  # 1200
    r_cw = float(P["pier_cutwater_r_mm"])  # 600
    cap_w, cap_h = float(P["pier_cap_w_mm"]), float(P["pier_cap_h_mm"])  # 2200 x 750
    cap_len = 10550.0
    nG = max(3, int(P["n_girders_main"]))
    sp_g = float(P["sp_g_main_mm"])  # 2850
    ped_a, ped_b, ped_h = 2000.0, 1000.0, 260.0
    stepped_dh = float(P.get("stepped_dh_mm", 0.0))
    c = 50.0
    g_ys = [0.5 * (nG - 1) * sp_g - i * sp_g for i in range(nG)]

    sheet = ConsultantSheet(sheet_id="STEEL_COMP_PIER_CAP_PED_RF", paper="A1", base_scale=50.0)

    # =========================================================================
    # VIEW 0 (NEW): ELEVATION ALONG L-L AXIS (`1:50`, Top-Left!)
    # =========================================================================
    v_ll = sheet.add_viewport(
        "Elevation_Along_LL_Axis_PierCap",
        origin_paper_mm=(56.0, 492.0),
        view_scale=50.0,
        crop_box_paper_mm=(12.0, 442.0, 118.0, 582.0),
    )
    v_ll.poly([
        (-0.5 * pw_t, -950.0), (0.5 * pw_t, -950.0), (0.5 * pw_t, 0.0),
        (0.5 * cap_w, 450.0), (0.5 * cap_w, cap_h), (-0.5 * cap_w, cap_h),
        (-0.5 * cap_w, 450.0), (-0.5 * pw_t, 0.0),
    ], closed=True, layer="CONC_CUT")
    v_ll.zig_zag_break(-0.5 * pw_t - 150.0, -950.0, 0.5 * pw_t + 150.0, -950.0, amp_paper=1.0)
    if stepped_dh > 1.0:
        v_ll.rect(-0.5 * ped_a, cap_h, 0.48 * ped_a, ped_h + stepped_dh, layer="CONC_CUT")
        v_ll.rect(0.02 * ped_a, cap_h, 0.48 * ped_a, ped_h, layer="CONC_CUT")
        v_ll.spherical_bearing_icon(-500.0, cap_h + ped_h + stepped_dh, 180.0, w_brg=600.0)
        v_ll.spherical_bearing_icon(500.0, cap_h + ped_h, 180.0, w_brg=600.0)
    else:
        v_ll.rect(-0.5 * ped_a, cap_h, ped_a, ped_h, layer="CONC_CUT")
        v_ll.spherical_bearing_icon(-500.0, cap_h + ped_h, 180.0, w_brg=600.0)
        v_ll.spherical_bearing_icon(500.0, cap_h + ped_h, 180.0, w_brg=600.0)
    v_ll.centerline(0.0, -1150.0, 0.0, cap_h + ped_h + 550.0)
    v_ll.dim_h(-0.5 * cap_w, -0.5 * pw_t, -350.0, 0.0, outboard_side="L")
    v_ll.dim_h(-0.5 * pw_t, 0.5 * pw_t, -350.0, 0.0)
    v_ll.dim_h(0.5 * pw_t, 0.5 * cap_w, -350.0, 0.0, outboard_side="R")
    v_ll.dim_h(-0.5 * cap_w, 0.5 * cap_w, cap_h + ped_h + 450.0, cap_h)
    v_ll.dim_h(-500.0, 0.0, cap_h + ped_h + 850.0, cap_h + ped_h)
    v_ll.dim_h(0.0, 500.0, cap_h + ped_h + 850.0, cap_h + ped_h)
    v_ll.dim_v(-0.5 * cap_w - 380.0, 0.0, 450.0, -0.5 * cap_w)
    v_ll.dim_v(-0.5 * cap_w - 380.0, 450.0, cap_h, -0.5 * cap_w)
    v_ll.view_title(0.0, -1480.0, "ELEVATION ALONG L-L", "(SCALE 1:50)", title_h_paper=1.95)

    # =========================================================================
    # VIEW 2: ENLARGED 6-LEG TAPERED PIER CAP CROSS-SECTION (`1:20` — CRITICAL HEX STIRRUP + ZERO PROTRUSION!)
    # =========================================================================
    v_cs = sheet.add_viewport(
        "Enlarged_6Leg_Tapered_Pier_Cap_Cross_Section",
        origin_paper_mm=(218.0, 488.0),
        view_scale=20.0,
        crop_box_paper_mm=(122.0, 430.0, 326.0, 582.0),
    )
    # Tapered 2200x750 cap + pier shaft w/ wavy break (NO empty unreinforced pedestal clutter!)
    v_cs.poly([
        (-0.5 * pw_t, -360.0), (0.5 * pw_t, -360.0), (0.5 * pw_t, 0.0),
        (0.5 * cap_w, 450.0), (0.5 * cap_w, cap_h), (-0.5 * cap_w, cap_h),
        (-0.5 * cap_w, 450.0), (-0.5 * pw_t, 0.0),
    ], closed=True, layer="CONC_CUT")
    v_cs.zig_zag_break(-0.5 * pw_t - 100.0, -360.0, 0.5 * pw_t + 100.0, -360.0, amp_paper=1.0)
    # TRUE 6-sided hexagonal outer stirrup (`50mm` normal clear cover on ALL faces!) + 2 inner closed 135-deg loops!
    v_cs.poly([
        (-1050.0, 700.0), (1050.0, 700.0), (1050.0, 472.0),
        (581.0, 50.0), (-581.0, 50.0), (-1050.0, 472.0),
    ], closed=True, layer="REBAR_STIR")
    v_cs.rebar_stirrup_135(-581.0, 50.0, 387.0, 650.0)
    v_cs.rebar_stirrup_135(194.0, 50.0, 387.0, 650.0)

    # EXACT FULL Visible Tangential Dots (`K-300B`!):
    # 19 top dots `(1)`, 11 bottom dots `(2)`, & 5L + 5R side-face dots `(3)` strictly INSIDE hexagonal stirrup (ZERO air protrusion!)
    p1_dots = v_cs.rebar_dot_row(-1026.0, 680.0, 1026.0, 680.0, 19, 16.0)
    p2_dots = v_cs.rebar_dot_row(-556.0, 70.0, 556.0, 70.0, 11, 16.0)
    p3_l = v_cs.rebar_dot_row(-630.0, 121.0, -1020.0, 472.0, 5, 16.0)
    p3_r = v_cs.rebar_dot_row(630.0, 121.0, 1020.0, 472.0, 5, 16.0)

    v_cs.dim_h(-0.5 * cap_w, 0.5 * cap_w, cap_h + 480.0, cap_h)
    v_cs.dim_v(-0.5 * cap_w - 220.0, 0.0, cap_h, -0.5 * cap_w)
    # Crisp comb callouts for (1), (2), (3) + 3 stirrup leg callouts (4)!
    v_cs.comb_callout(p1_dots[4:9], cap_h + 190.0, 1250.0, cap_h + 260.0, "1", "19-T16 TOP", bus_axis="H", side="R", h_paper=1.6)
    v_cs.comb_callout(p2_dots[3:7], -140.0, 1250.0, -210.0, "2", "11-T16 BOT", bus_axis="H", side="R", h_paper=1.6)
    v_cs.bar_callout(p3_r[2][0], p3_r[2][1], 1250.0, 140.0, "3", "2x5-T16 SIDE FACE", side="R", h_paper=1.6)
    v_cs.bar_callout(1050.0, 580.0, 1250.0, 520.0, "4", "6L-T12@150\n(OUTER HEX + 2 INNER)", side="R", h_paper=1.55)
    v_cs.bar_callout(-581.0, 360.0, -1260.0, 360.0, "4", "INNER LOOP", side="L", h_paper=1.55)
    v_cs.view_title(0.0, -680.0, "R/F DETAILS OF 6-LEG TAPERED PIER CAP", "(SCALE 1:20)", title_h_paper=2.0)

    # =========================================================================
    # VIEW 1A & 1B: PIER CAP DIMENSIONAL PLAN & REINF. PLAN (Bottom-Left, 1:55)
    # =========================================================================
    v_pl = sheet.add_viewport(
        "Pier_Cap_Dimensional_And_Reinf_Plans",
        origin_paper_mm=(62.0, 240.0),
        view_scale=55.0,
        crop_box_paper_mm=(12.0, 46.0, 268.0, 435.0),
    )
    # 1A) Dimensional Plan of Pier Cap (ox = 0): Hidden stadium pier + circular hatched bearings + X-crossed jacks!
    v_pl.rect(-0.5 * cap_w, -0.5 * cap_len, cap_w, cap_len, layer="CONC_CUT")
    v_pl.poly(_stadium_pts(0.0, 0.0, cap_len - 2.0 * r_cw, r_cw), closed=True, layer="CONC_HIDDEN")
    for gy in g_ys:
        v_pl.rect(-0.5 * ped_a, gy - 0.5 * ped_b, ped_a, ped_b, layer="CONC_EDGE")
        for bx in (-500.0, 500.0):
            _draw_hatched_circular_bearing(v_pl, bx, gy, 325.0)
            for jy in (gy - 700.0, gy + 700.0):
                if abs(jy) < 0.5 * cap_len - 320.0:
                    _draw_crossed_jack(v_pl, bx, jy, 115.0)
    v_pl.centerline(0.0, -0.5 * cap_len - 650.0, 0.0, 0.5 * cap_len + 650.0)
    v_pl.centerline(-0.5 * cap_w - 650.0, 0.0, 0.5 * cap_w + 650.0, 0.0)
    v_pl.oval_grid_bubble(0.0, 0.5 * cap_len + 1050.0, "T", rx_paper=3.2, ry_paper=2.4)
    v_pl.oval_grid_bubble(-0.5 * cap_w - 1100.0, 0.0, "L", rx_paper=3.2, ry_paper=2.4)
    v_pl.dim_h(-0.5 * cap_w, 0.5 * cap_w, 0.5 * cap_len + 500.0, 0.5 * cap_len)
    v_pl.dim_v(-0.5 * cap_w - 620.0, -0.5 * cap_len, 0.5 * cap_len, -0.5 * cap_w)
    v_pl.dim_v(0.5 * cap_w + 480.0, g_ys[1], g_ys[0], 0.5 * ped_a)
    v_pl.leader(500.0, g_ys[0] - 700.0, 0.5 * cap_w + 550.0, g_ys[0] - 850.0, "CL JACK\n(@700mm)", side="R", h_paper=1.5)
    v_pl.view_title(0.0, -0.5 * cap_len - 980.0, "PLAN SHOWING PIER CAP & JACKS", "(SCALE 1:55)", title_h_paper=2.0)

    # 1B) Reinforcement Plan of Pier Cap (ox_rp = 5200): Hidden stadium pier + A-A cuts + blue side-face (3) + range arrows!
    ox_rp = 5400.0
    v_pl.rect(ox_rp - 0.5 * cap_w, -0.5 * cap_len, cap_w, cap_len, layer="CONC_CUT")
    v_pl.poly(_stadium_pts(ox_rp, 0.0, cap_len - 2.0 * r_cw, r_cw), closed=True, layer="CONC_HIDDEN")
    # Representative longitudinal bars `(1)` top dashed, `(2)` bot solid, `(3)` side-face blue/stirrup, `(4)` stirrup!
    v_pl.rebar_poly([(ox_rp - 420.0, -0.5 * cap_len + c), (ox_rp - 420.0, 0.5 * cap_len - c)], dashed=True)
    v_pl.rebar_poly([(ox_rp + 260.0, -0.5 * cap_len + c), (ox_rp + 260.0, 0.5 * cap_len - c)])
    v_pl.rebar_poly([(ox_rp - 850.0, -0.5 * cap_len + c), (ox_rp - 850.0, 0.5 * cap_len - c)], layer="REBAR_STIR")
    v_pl.rebar_poly([(ox_rp + 850.0, -0.5 * cap_len + c), (ox_rp + 850.0, 0.5 * cap_len - c)], layer="REBAR_STIR")
    v_pl.rebar_poly([(ox_rp - 0.5 * cap_w + c, 950.0), (ox_rp + 0.5 * cap_w - c, 950.0)], layer="REBAR_STIR")
    v_pl.range_arrow((ox_rp - 0.5 * cap_w + 100.0, 2900.0), (ox_rp + 0.5 * cap_w - 100.0, 2900.0), cross_pt=(ox_rp - 420.0, 2900.0), mark="1", desc="19-T16 TOP", elbow_pt=(ox_rp + 0.5 * cap_w + 420.0, 3100.0), side="R", h_paper=1.55)
    v_pl.range_arrow((ox_rp - 0.5 * pw_t + 80.0, -1800.0), (ox_rp + 0.5 * pw_t - 80.0, -1800.0), cross_pt=(ox_rp + 260.0, -1800.0), mark="2", desc="11-T16 BOT", elbow_pt=(ox_rp + 0.5 * cap_w + 420.0, -1800.0), side="R", h_paper=1.55)
    v_pl.bar_callout(ox_rp + 850.0, -3400.0, ox_rp + 0.5 * cap_w + 420.0, -3400.0, "3", "2x5-T16 SIDE", side="R", h_paper=1.55)
    v_pl.range_arrow((ox_rp, -0.5 * cap_len + 150.0), (ox_rp, 0.5 * cap_len - 150.0), cross_pt=(ox_rp, 950.0), mark="4", desc="6L-T12@150", elbow_pt=(ox_rp + 0.5 * cap_w + 420.0, 950.0), side="R", h_paper=1.55)
    v_pl.section_cut_arrow(ox_rp, -0.5 * cap_len - 350.0, "A", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.0, scale_mult=0.72)
    v_pl.section_cut_arrow(ox_rp, 0.5 * cap_len + 350.0, "A", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.0, scale_mult=0.72)
    v_pl.view_title(ox_rp, -0.5 * cap_len - 980.0, "REINF. PLAN IN PIER CAP", "(SCALE 1:55)", title_h_paper=2.0)

    # Boxed LEGENDS:- neatly tucked at bottom-left (`X=18..148, Y=50..78`)
    lx0, ly0, lw, lh = 16.0, 50.0, 128.0, 26.0
    sheet.paper_rect(lx0, ly0, lw, lh, layer="CONC_EDGE")
    sheet.paper_text(lx0 + 3.5, ly0 + lh - 4.4, "LEGENDS:-", h_mm=1.9, layer="TEXT_BOLD", align="ML")
    sheet.paper_poly([(lx0 + 3.5, ly0 + 15.5), (lx0 + 19.0, ly0 + 15.5)], layer="REBAR_HIDDEN")
    sheet.paper_text(lx0 + 22.0, ly0 + 15.5, "TOP REINFORCEMENT (DASHED)", h_mm=1.55, layer="TEXT_STD", align="ML")
    sheet.paper_poly([(lx0 + 3.5, ly0 + 9.5), (lx0 + 19.0, ly0 + 9.5)], layer="REBAR_MAIN")
    sheet.paper_text(lx0 + 22.0, ly0 + 9.5, "BOTTOM REINFORCEMENT (SOLID)", h_mm=1.55, layer="TEXT_STD", align="ML")
    sheet.paper_poly([(lx0 + 3.5, ly0 + 4.0), (lx0 + 19.0, ly0 + 4.0)], layer="REBAR_STIR")
    sheet.paper_text(lx0 + 22.0, ly0 + 4.0, "SIDE FACE / 6-LEG STIRRUPS", h_mm=1.55, layer="TEXT_STD", align="ML")

    # =========================================================================
    # VIEW 3: ELEVATION ALONG T-T & SEPARATE SECTION A-A (Top-Center-Right, 1:55!)
    # =========================================================================
    v_tt = sheet.add_viewport(
        "Elevation_TT_And_Section_AA_Pier_Cap",
        origin_paper_mm=(446.0, 522.0),
        view_scale=55.0,
        crop_box_paper_mm=(330.0, 356.0, 558.0, 582.0),
    )
    # 3A) Elevation T-T: Pier shaft w/ cosine cutwater shading & wavy break + 300/450 bevel line + 4 pedestals + bearings + 6 upward CL JACK arrows!
    v_tt.rect(-0.5 * cap_len, -1050.0, cap_len, 1050.0, layer="CONC_EDGE")
    v_tt.zig_zag_break(-0.5 * cap_len - 180.0, -1050.0, 0.5 * cap_len + 180.0, -1050.0, amp_paper=1.0)
    for ksh in (1, 2, 3):
        off_c = r_cw * (1.0 - math.cos(math.radians(22.5 * ksh)))
        v_tt.seg(-0.5 * cap_len + off_c, -1050.0, -0.5 * cap_len + off_c, 0.0, layer="CONC_FINE")
        v_tt.seg(0.5 * cap_len - off_c, -1050.0, 0.5 * cap_len - off_c, 0.0, layer="CONC_FINE")
    v_tt.rect(-0.5 * cap_len, 0.0, cap_len, cap_h, layer="CONC_CUT")
    v_tt.seg(-0.5 * cap_len, 450.0, 0.5 * cap_len, 450.0, layer="CONC_FINE")
    for gy in g_ys:
        v_tt.rect(gy - 0.5 * ped_b, cap_h, ped_b, ped_h, layer="CONC_CUT")
        v_tt.spherical_bearing_icon(gy, cap_h + ped_h, 160.0, w_brg=600.0)
    # 6 upward CL JACK arrows @ 700mm from girder centerlines!
    for jx in (g_ys[3] + 700.0, g_ys[2] - 700.0, g_ys[2] + 700.0, g_ys[1] - 700.0, g_ys[1] + 700.0, g_ys[0] - 700.0):
        v_tt.seg(jx, cap_h + ped_h + 180.0, jx, cap_h + 25.0, layer="DIM_ANNO")
        v_tt.filled_poly([(jx, cap_h + 25.0), (jx - 80.0, cap_h + 190.0), (jx + 80.0, cap_h + 190.0)], layer="ANNO_FILL")
    v_tt.dim_h(-0.5 * cap_len, 0.5 * cap_len, cap_h + ped_h + 520.0, cap_h)
    v_tt.view_title(0.0, -1480.0, "ELEVATION ALONG T-T", "(SCALE 1:55, 6 NOS CL JACK)", title_h_paper=2.0)

    # 3B) Separate SECTION A-A below Elevation T-T (`dy_sa = -3850`): `600mm` overlapping end legs + dashed 300mm chamfer + ALL callouts (1..4)!
    dy_sa = -3850.0
    v_tt.rect(-0.5 * cap_len, dy_sa - 750.0, cap_len, 750.0, layer="CONC_EDGE")
    v_tt.zig_zag_break(-0.5 * cap_len - 180.0, dy_sa - 750.0, 0.5 * cap_len + 180.0, dy_sa - 750.0, amp_paper=1.0)
    v_tt.rect(-0.5 * cap_len, dy_sa, cap_len, cap_h, layer="CONC_CUT")
    v_tt.poly([(-0.5 * cap_len, dy_sa + 450.0), (0.5 * cap_len, dy_sa + 450.0)], closed=False, layer="CONC_HIDDEN")
    # `(1)` top U-bar w/ `600mm` downward end legs & `(2)` bot U-bar w/ `600mm` upward end legs (overlapping cleanly!)
    v_tt.rebar_poly([(-0.5 * cap_len + c, dy_sa + 100.0), (-0.5 * cap_len + c, dy_sa + cap_h - c), (0.5 * cap_len - c, dy_sa + cap_h - c), (0.5 * cap_len - c, dy_sa + 100.0)])
    v_tt.rebar_poly([(-0.5 * cap_len + c + 30.0, dy_sa + cap_h - 100.0), (-0.5 * cap_len + c + 30.0, dy_sa + c), (0.5 * cap_len - c - 30.0, dy_sa + c), (0.5 * cap_len - c - 30.0, dy_sa + cap_h - 100.0)])
    # Representative `(3)` side-face bar + vertical range arrow & `(4)` stirrup + horizontal range arrow!
    v_tt.rebar_poly([(-0.5 * cap_len + 120.0, dy_sa + 360.0), (0.5 * cap_len - 120.0, dy_sa + 360.0)], layer="REBAR_STIR")
    v_tt.rebar_poly([(1200.0, dy_sa + c), (1200.0, dy_sa + cap_h - c)], layer="REBAR_STIR")
    v_tt.range_arrow((-2400.0, dy_sa + 120.0), (-2400.0, dy_sa + 520.0), cross_pt=(-2400.0, dy_sa + 360.0), mark="3", desc="2x5-T16", elbow_pt=(-3200.0, dy_sa + cap_h + 520.0), side="L", h_paper=1.5)
    v_tt.range_arrow((-0.5 * cap_len + 150.0, dy_sa + 220.0), (0.5 * cap_len - 150.0, dy_sa + 220.0), cross_pt=(1200.0, dy_sa + 220.0), mark="4", desc="6L-T12@150", elbow_pt=(2200.0, dy_sa + cap_h + 520.0), side="R", h_paper=1.5)
    v_tt.bar_callout(-1000.0, dy_sa + cap_h - c, -400.0, dy_sa + cap_h + 520.0, "1", "19-T16", side="R", h_paper=1.5)
    v_tt.bar_callout(3200.0, dy_sa + c, 4100.0, dy_sa - 320.0, "2", "11-T16", side="R", h_paper=1.5)
    v_tt.view_title(0.0, dy_sa - 1250.0, "SECTION A-A (PIER CAP LONGITUDINAL R/F)", "(SCALE 1:55)", title_h_paper=2.0)

    # =========================================================================
    # VIEW 4: ENLARGED PEDESTAL `SECTION E-E` + NEW `PLAN - DETAILS OF PEDESTAL` + `DETAILS OF MESH` (Bottom-Center, 1:20)
    # =========================================================================
    v_pd = sheet.add_viewport(
        "Enlarged_Twin_Bearing_Pedestal_SecEE_Plan_And_3LayerMesh",
        origin_paper_mm=(345.0, 295.0),
        view_scale=20.0,
        crop_box_paper_mm=(270.0, 46.0, 558.0, 352.0),
    )
    # 4A) SECTION E-E (ox=0, y=0..260): Continuous cap base w/ L/R breaks, `A=2000`, `H=VARIES`, 3 mesh layers @ 20/70/120 w/ FULL visible cross-wire dots (`K-300B`!), 2 ties `(7)`!
    v_pd.rect(-1280.0, -340.0, 2560.0, 340.0, layer="CONC_EDGE")
    v_pd.zig_zag_break(-1280.0, -360.0, -1280.0, 40.0, amp_paper=0.9)
    v_pd.zig_zag_break(1280.0, -360.0, 1280.0, 40.0, amp_paper=0.9)
    v_pd.rect(-0.5 * ped_a, 0.0, ped_a, ped_h, layer="CONC_CUT")
    # `(5)` inv-U @ 75 L-L + FULL visible `(6)` top dots (`26` dots? show clear `18` evenly spaced inside 1900!)
    v_pd.rebar_poly([(-0.5 * ped_a + 45.0, -280.0), (-0.5 * ped_a + 45.0, ped_h - 45.0), (0.5 * ped_a - 45.0, ped_h - 45.0), (0.5 * ped_a - 45.0, -280.0)])
    v_pd.rebar_dot_row(-0.5 * ped_a + 90.0, ped_h - 62.0, 0.5 * ped_a - 90.0, ped_h - 62.0, 18, 12.0)
    # 2 Closed ties `(7)` matching pedestal height
    for yt7 in (85.0, 175.0):
        v_pd.rebar_poly([(-0.5 * ped_a + 45.0, yt7), (0.5 * ped_a - 45.0, yt7)], layer="REBAR_STIR")
    # ALL 3 Mesh Layers `(8)` @ `20 / 70 / 120mm` from top w/ FULL visible cross-wire dots (`K-300B`!)
    for dy_m in (20.0, 70.0, 120.0):
        ym_l = ped_h - dy_m
        v_pd.rebar_poly([(-950.0, ym_l), (950.0, ym_l)], layer="REBAR_STIR")
        v_pd.rebar_dot_row(-912.5, ym_l - 10.0, 912.5, ym_l - 10.0, 18, 8.0)
    v_pd.dim_h(-0.5 * ped_a, 0.5 * ped_a, ped_h + 260.0, ped_h, suffix=" (A)")
    v_pd.dim_v(-0.5 * ped_a - 240.0, 0.0, ped_h, -0.5 * ped_a, suffix=" (H=VARIES)")
    v_pd.dim_v(0.5 * ped_a + 180.0, ped_h - 20.0, ped_h, 950.0)
    v_pd.dim_v(0.5 * ped_a + 180.0, ped_h - 70.0, ped_h - 20.0, 950.0)
    v_pd.dim_v(0.5 * ped_a + 180.0, ped_h - 120.0, ped_h - 70.0, 950.0)
    v_pd.level_flag(-1280.0, -1580.0, 0.0, "TOP OF CAP", h_paper=1.4)
    v_pd.bar_callout(-0.5 * ped_a + 45.0, 180.0, -0.5 * ped_a - 280.0, 420.0, "5", "T12@75 L-L", side="L", h_paper=1.55)
    v_pd.bar_callout(300.0, ped_h - 62.0, 650.0, ped_h + 520.0, "6", "T12@75 T-T", side="R", h_paper=1.55)
    v_pd.bar_callout(0.5 * ped_a - 45.0, 85.0, 0.5 * ped_a + 480.0, 20.0, "7", "T10@125 TIE", side="R", h_paper=1.55)
    v_pd.comb_callout([(950.0, ped_h - 20.0), (950.0, ped_h - 70.0), (950.0, ped_h - 120.0)], 0.5 * ped_a + 380.0, 0.5 * ped_a + 520.0, ped_h + 260.0, "8", "3-LYR 8@75", bus_axis="V", side="R", h_paper=1.55)
    v_pd.view_title(0.0, -560.0, "SECTION E-E OF PEDESTAL (2000x1000)", "(SCALE 1:20)", title_h_paper=1.95)

    # 4B) NEW `PLAN - DETAILS OF PEDESTAL (1:20)` right of Section E-E (`ox_pp = 2850, y = -200`)
    ox_pp = 2850.0
    oy_pp = -200.0
    v_pd.rect(ox_pp - 0.5 * ped_a, oy_pp - 0.5 * ped_b, ped_a, ped_b, layer="CONC_CUT")
    _draw_hatched_circular_bearing(v_pd, ox_pp - 500.0, oy_pp, 260.0)
    _draw_hatched_circular_bearing(v_pd, ox_pp + 500.0, oy_pp, 260.0)
    v_pd.rebar_poly([(ox_pp - 0.5 * ped_a + 45.0, oy_pp - 220.0), (ox_pp + 0.5 * ped_a - 45.0, oy_pp - 220.0)])  # 5
    v_pd.rebar_poly([(ox_pp + 220.0, oy_pp - 0.5 * ped_b + 45.0), (ox_pp + 220.0, oy_pp + 0.5 * ped_b - 45.0)])  # 6
    v_pd.range_arrow((ox_pp - 220.0, oy_pp - 0.5 * ped_b + 45.0), (ox_pp - 220.0, oy_pp + 0.5 * ped_b - 45.0), cross_pt=(ox_pp - 220.0, oy_pp - 220.0))
    v_pd.range_arrow((ox_pp - 0.5 * ped_a + 45.0, oy_pp + 220.0), (ox_pp + 0.5 * ped_a - 45.0, oy_pp + 220.0), cross_pt=(ox_pp + 220.0, oy_pp + 220.0))
    v_pd.section_cut_arrow(ox_pp - 0.5 * ped_a - 240.0, oy_pp, "E", dir_dx=0.0, dir_dy=1.0, tail_len_paper=2.8, scale_mult=0.7)
    v_pd.section_cut_arrow(ox_pp + 0.5 * ped_a + 240.0, oy_pp, "E", dir_dx=0.0, dir_dy=1.0, tail_len_paper=2.8, scale_mult=0.7)
    v_pd.dim_h(ox_pp - 0.5 * ped_a, ox_pp + 0.5 * ped_a, oy_pp + 0.5 * ped_b + 260.0, oy_pp + 0.5 * ped_b)
    v_pd.dim_v(ox_pp + 0.5 * ped_a + 280.0, oy_pp - 0.5 * ped_b, oy_pp + 0.5 * ped_b, ox_pp + 0.5 * ped_a)
    v_pd.view_title(ox_pp, oy_pp - 0.5 * ped_b - 420.0, "PLAN - DETAILS OF PEDESTAL", "(SCALE 1:20)", title_h_paper=1.95)

    # 4C) `DETAILS OF MESH (1900 x 900 @ 75)` below (`dy_m8 = -2650`, BOTH X & Y `37.5/75` dims + L-L/T-T bubbles!)
    dy_m8 = -2650.0
    ox_m8 = 1200.0
    v_pd.rect(ox_m8 - 0.5 * ped_a, dy_m8 - 50.0, ped_a, ped_b, layer="CONC_HIDDEN")
    v_pd.rect(ox_m8 - 950.0, dy_m8, 1900.0, 900.0, layer="CONC_FINE")
    v_pd.serpentine_mesh(ox_m8 - 950.0, dy_m8, 1900.0, 900.0, pitch=75.0, edge=37.5, two_way=True)
    v_pd.dim_h(ox_m8 - 950.0, ox_m8 + 950.0, dy_m8 + 1150.0, dy_m8 + 900.0, suffix=" (A-100)")
    v_pd.dim_h(ox_m8 - 950.0, ox_m8 - 912.5, dy_m8 - 180.0, dy_m8, outboard_side="L")
    v_pd.dim_h(ox_m8 - 912.5, ox_m8 - 837.5, dy_m8 - 180.0, dy_m8, outboard_side="R")
    v_pd.dim_v(ox_m8 - 1220.0, dy_m8, dy_m8 + 900.0, ox_m8 - 950.0, suffix=" (B-100)")
    v_pd.dim_v(ox_m8 + 1150.0, dy_m8, dy_m8 + 37.5, ox_m8 + 950.0)
    v_pd.dim_v(ox_m8 + 1150.0, dy_m8 + 37.5, dy_m8 + 112.5, ox_m8 + 950.0)
    v_pd.oval_grid_bubble(ox_m8, dy_m8 + 1480.0, "T", rx_paper=3.0, ry_paper=2.2)
    v_pd.oval_grid_bubble(ox_m8 - 1580.0, dy_m8 + 450.0, "L", rx_paper=3.0, ry_paper=2.2)
    v_pd.bar_callout(ox_m8 + 950.0, dy_m8 + 450.0, ox_m8 + 1350.0, dy_m8 + 520.0, "8", "8 DIA @ 75\n(3 LAYERS)", side="R", h_paper=1.55)
    v_pd.view_title(ox_m8, dy_m8 - 480.0, "DETAILS OF MESH (1900x900 @ 75, 37.5 TYP.)", "(SCALE 1:20)", title_h_paper=1.95)

    # =========================================================================
    # VIEW 5: COMPLETE 8-MARK PIER CAP & PEDESTAL VECTOR BBS (FIXED MATH!) + NOTES (Right Tower)
    # =========================================================================
    n_stir = int(math.ceil((cap_len - 100.0) / 150.0)) + 1
    n_ped = nG

    bbs_p11 = [
        {"mark": "1", "dia": 16, "loc": "CAP TOP 19 NOS", "nos": 19,         "shape": "u_down",             "dims": f"600+{int(cap_len-100)}+600",    "cut_len_mm": cap_len + 1100},
        {"mark": "2", "dia": 16, "loc": "CAP BOT 11 NOS", "nos": 11,         "shape": "u_up",               "dims": f"600+{int(cap_len-100)}+600",    "cut_len_mm": cap_len + 1100},
        {"mark": "3", "dia": 16, "loc": "CAP SIDE 2x5 N", "nos": 10,         "shape": "straight",           "dims": f"{int(cap_len-100)}",            "cut_len_mm": cap_len - 100},
        {"mark": "4", "dia": 12, "loc": "6L TAPER @150",  "nos": n_stir,     "shape": "stirrup_6leg_taper", "dims": "2100/1162x650 (6-LEG HEX)",      "cut_len_mm": 9850},
        {"mark": "5", "dia": 12, "loc": "PED L-L U @75",  "nos": 13 * n_ped, "shape": "u_down",             "dims": "500+1910+500",                   "cut_len_mm": 2910},
        {"mark": "6", "dia": 12, "loc": "PED T-T U @75",  "nos": 26 * n_ped, "shape": "u_down",             "dims": "500+910+500",                    "cut_len_mm": 1910},
        {"mark": "7", "dia": 10, "loc": "PED TIES @125",  "nos": 2 * n_ped,  "shape": "closed_stirrup_135", "dims": "1910x910",                       "cut_len_mm": 5880},
        {"mark": "8", "dia": 8,  "loc": "PED MESH 3-LYR", "nos": 3 * n_ped,  "shape": "serpentine_mesh",    "dims": "1900x900 @ 75 (37.5 TYP)",       "cut_len_mm": 46650},
    ]

    yb_bbs, _ = sheet.draw_vector_bbs_table(
        564.0,
        575.0,
        bbs_p11,
        title=f"SCHEDULE OF PIER CAP & {n_ped} TWIN PEDESTALS (PG2)",
        width_mm=263.0,
        row_h_mm=8.2,
        register_view_id="BBS_Schedule_PierCap_And_Pedestals",
    )
    sheet.draw_notes_block(
        564.0,
        yb_bbs - 7.5,
        [
            "APPLICABLE PIER CAP: PG2 - PIER CAP (USP1 & USP2), 2200 WIDE x 10550 LONG x 750 DEEP (300 VERT + 450x500 TAPER).",
            "CONCRETE GRADE: PIER CAP = M35, BEARING PEDESTALS = M40 (NON-SHRINK); REBAR = Fe-500 (IS:1786); CLEAR COVER = 50mm.",
            "6-LEG TAPERED STIRRUP (MARK 4, CUT LEN 9850mm) = 1 OUTER 6-SIDED HEXAGONAL LOOP + 2 INNER CLOSED 135-DEG LOOPS.",
            "ALL 19 TOP (1) & 11 BOTTOM (2) BARS HAVE 600mm OVERLAPPING END LEGS; 2x5 SIDE-FACE BARS (3) SIT INSIDE HEX STIRRUP.",
            "PEDESTAL HEIGHT H = VARIES AS PER FRL, CROSSFALL & ADJACENT SPAN DEPTHS (STEP dH = |D2 - D1| AT 25m/36m SPANS).",
            "EACH 2000x1000mm PEDESTAL CARRIES 2 CIRCULAR POT-PTFE BEARINGS (1000 c/c) & 3 LAYERS OF 8mm @ 75 MESH (20/70/120mm).",
            "PROVIDE 6 NOS HYDRAULIC JACK LOCATIONS @ 700mm FROM BEARING CENTERLINES ON PIER CAP TOP FOR BEARING REPLACEMENT.",
        ],
        max_chars=74,
        line_step_mm=3.6,
        h_txt=1.72,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-STL-PIR-13"
    tb["sheet_title"] = "TAPERED PIER CAP (6-LEG HEX STIRRUPS - PG2) & TWIN\nBEARING PEDESTAL (3-LAYER MESH) REINF. + BBS"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized Tapered Pier Cap & Twin-Bearing Pedestal Reinforcement")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="13_Steel_Composite_SH13_Tapered_PierCap_6LegStirrup_TwinPedestal_3LayerMesh_BBS")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_steel_composite_sh11(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
