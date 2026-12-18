# -*- coding: utf-8 -*-
"""Standardized Sheet Template: Composite Steel Girder Bridge — Sheet 06 Wall Abutment & Pile Cap Dimensions (`K-293` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_steel_composite_sh06_wall_abutment_pile_cap_concrete_dimensions_detail_y.py`
  - Bridge Type : Composite Steel Plate Girder / RCC Girder Bridge on Bored Pile Foundations (`SPLATE`)
  - Sheet Role  : Sheet 06 — Wall-Type Abutment Concrete Dimensional Details (`ELEVATION L-L` w/ Flat Horizontal Return Wall,
                  Pedestals Centered on `CL BRG. = 0`, Broken `100mm` PCC, `600mm` Filter Media & Weep Holes; `ELEVATION T-T`
                  w/ Asymmetric `0/450` Overhang or Full Split `9000+50+11000` Support; `PLAN` w/ Hidden Stem/Chamfers,
                  Hatched Circular POT-PTFE Bearings & Exact 6 Crossed-X `⊗` Jacks; Enlarged `DETAIL 'Y'` w/ `180+120` Corbel
                  & `20mm` Hatched Bitumen Felt Pad; Dynamic Schedule, Ref Notes & Graphical Jack Legend!)
  - Reference   : `06 ASTRA IRC STR DET OF PILE CAP ABUTMENT1.dxf` (`32/32` HD sub-crops audited)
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


def _draw_broken_pcc(vp, x_l: float, w_pc: float, y_b: float, p_xs: list[float], dp: float) -> None:
    edges = [x_l - 100.0]
    for px in sorted(p_xs):
        edges.extend([px - 0.5 * dp, px + 0.5 * dp])
    edges.append(x_l + w_pc + 100.0)
    for k in range(0, len(edges) - 1, 2):
        if edges[k + 1] > edges[k] + 10.0:
            vp.sand_stipple_rect(edges[k], y_b - 100.0, edges[k + 1] - edges[k], 100.0)


def build_steel_composite_sh06(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "06_Steel_Composite_SH06_Wall_Abutment_PileCap_Concrete_Dimensions_DetailY",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized Composite Steel Girder Sheet 06 (Wall Abutment & Pile Cap Concrete Dimensional Details)."""
    P = _deep_merge(STEEL_COMPOSITE_DEFAULT_PARAMS, params)
    split_gap = bool(P.get("split_50mm_gap", False))
    dp, sp, ed, hc = float(P["pile_dia_mm"]), float(P["pile_pitch_mm"]), float(P["pile_edge_mm"]), float(P["pile_cap_h_mm"])
    stem_t, cap_w, cap_h = float(P["abut_stem_t_mm"]), float(P["abut_cap_w_mm"]), float(P["abut_cap_h_mm"])
    dw_t, rw_t = float(P["dirt_wall_t_mm"]), float(P["return_wall_t_mm"])
    cap_l = 2.0 * sp + 2.0 * ed  # 8700 mm
    W_srv, W_dsm, gap = float(P["W_ds_srv_mm"]), float(P["W_ds_main_mm"]), float(P["split_gap_mm"])
    cap_tr = (W_srv + gap + W_dsm) if split_gap else 12300.0
    h_stem = 3900.0
    h_dw = 2450.0
    ped_w = 700.0

    sheet = ConsultantSheet(sheet_id="STEEL_COMP_SH06_ABUT_DIMS", paper="A1", base_scale=75.0)

    # =========================================================================
    # VIEW 1: ELEVATION ALONG L-L AXIS (Flat Return Wall, Pedestal @ `CL BRG.=0`, Broken PCC, Filter Media & Weep Holes!, 1:70)
    # =========================================================================
    v_ll = sheet.add_viewport(
        "Elevation_Along_LL_Axis_Wall_Abutment",
        origin_paper_mm=(106.0, 446.0),
        view_scale=70.0,
        crop_box_paper_mm=(12.0, 326.0, 246.0, 582.0),
    )
    # Pile Cap (`8700 x 1800`) + Broken `100mm` M15 PCC + 3 Bored Piles w/ 50mm Hidden Embedment!
    v_ll.rect(-0.5 * cap_l, -hc, cap_l, hc, layer="CONC_CUT")
    p_ll = [-sp, 0.0, sp]
    _draw_broken_pcc(v_ll, -0.5 * cap_l, cap_l, -hc, p_ll, dp)
    for px in p_ll:
        v_ll.rect(px - 0.5 * dp, -hc - 3400.0, dp, 3400.0, layer="CONC_EDGE")
        v_ll.rect(px - 0.5 * dp, -hc, dp, 50.0, layer="CONC_HIDDEN")
        v_ll.centerline(px, -hc - 3700.0, px, 250.0)
        v_ll.zig_zag_break(px - 0.58 * dp, -hc - 3400.0, px + 0.58 * dp, -hc - 3400.0)

    # 1200mm Stem + 1650x600 Tapered Cap + 300 Dirt Wall + 200x(180+120) Corbel + FLAT HORIZONTAL Return Wall BEHIND Dirt Wall + Approach Slab!
    v_ll.rect(-0.5 * stem_t, 0.0, stem_t, h_stem, layer="CONC_CUT")
    v_ll.poly([
        (-0.5 * stem_t, h_stem), (0.5 * stem_t, h_stem), (0.5 * cap_w, h_stem + 300.0),
        (0.5 * cap_w, h_stem + cap_h), (-0.5 * cap_w, h_stem + cap_h), (-0.5 * cap_w, h_stem + 300.0),
    ], closed=True, layer="CONC_CUT")
    x_dw0 = -0.5 * cap_w  # -825
    y_dw_top = h_stem + cap_h + h_dw
    v_ll.poly([
        (x_dw0, h_stem + cap_h), (x_dw0 + dw_t, h_stem + cap_h), (x_dw0 + dw_t, y_dw_top),
        (x_dw0, y_dw_top), (x_dw0, y_dw_top - 300.0),
        (x_dw0 - 200.0, y_dw_top - 300.0), (x_dw0 - 200.0, y_dw_top - 480.0),
        (x_dw0, y_dw_top - 600.0),
    ], closed=True, layer="CONC_CUT")
    # FLAT HORIZONTAL Return Wall stopping cleanly BEHIND dirt wall (`x = -4350 .. -825`) + 3500x300 Approach Slab over 100mm PCC!
    v_ll.rect(-0.5 * cap_l, 0.0, 0.5 * cap_l + x_dw0, y_dw_top, layer="CONC_EDGE")
    v_ll.rect(x_dw0 - 3500.0, y_dw_top - 300.0, 3480.0, 300.0, layer="CONC_CUT")
    v_ll.sand_stipple_rect(x_dw0 - 3500.0, y_dw_top - 400.0, 3300.0, 100.0)
    # 600mm Hatched Filter Media & Staggered 100 DIA Weep Holes (1:20)
    fm_p = [(-0.5 * stem_t - 600.0, 0.0), (-0.5 * stem_t, 0.0), (-0.5 * stem_t, h_stem), (-0.5 * stem_t - 600.0, h_stem)]
    v_ll.poly(fm_p, closed=True, layer="CONC_FINE")
    v_ll.ansi31_hatch_poly(fm_p, pitch_paper=1.35)
    for kw in range(3):
        yw = 850.0 + kw * 1000.0
        v_ll.seg(-0.5 * stem_t, yw, 0.5 * stem_t, yw - 60.0, layer="CONC_HIDDEN")

    # Pedestal CENTERED SQUARELY ON `CL BRG. = x = 0.0` (matching View 3 Plan 100%!) + POT-PTFE Bearing + CL EXP. JOINT (`x=-500`) + Detail 'Y' Ring!
    v_ll.rect(-0.5 * ped_w, h_stem + cap_h, ped_w, 220.0, layer="CONC_CUT")
    v_ll.spherical_bearing_icon(0.0, h_stem + cap_h + 220.0, 140.0, w_brg=540.0)
    v_ll.centerline(0.0, h_stem + cap_h - 400.0, 0.0, y_dw_top + 650.0)
    v_ll.text(0.0, y_dw_top + 780.0, "CL BRG.", h_paper=1.45, layer="TEXT_BOLD", align="BC")
    v_ll.centerline(-500.0, h_stem + cap_h, -500.0, y_dw_top + 350.0)
    v_ll.circle(x_dw0 - 80.0, y_dw_top - 420.0, 420.0, layer="CONC_FINE")
    v_ll.leader(x_dw0 - 480.0, y_dw_top - 220.0, -0.5 * cap_l + 400.0, y_dw_top + 520.0, "DETAIL 'Y'", side="L", h_paper=1.55)

    # Clean Dims & ALL 3 Level Flags (ZERO pile/label collision!)
    v_ll.dim_h(-0.5 * cap_l, -sp, -hc - 520.0, -hc)
    v_ll.dim_h(-sp, 0.0, -hc - 520.0, -hc)
    v_ll.dim_h(0.0, sp, -hc - 520.0, -hc)
    v_ll.dim_h(sp, 0.5 * cap_l, -hc - 520.0, -hc)
    v_ll.dim_h(-0.5 * cap_l, 0.5 * cap_l, -hc - 1150.0, -hc)
    v_ll.dim_h(-0.5 * cap_w, 0.5 * cap_w, h_stem + cap_h - 900.0, h_stem + cap_h)
    v_ll.dim_v(0.5 * cap_l + 550.0, -hc, 0.0, 0.5 * cap_l)
    v_ll.dim_v(0.5 * cap_l + 550.0, 0.0, h_stem, 0.5 * stem_t)
    v_ll.dim_v(0.5 * cap_l + 550.0, h_stem, h_stem + cap_h, 0.5 * cap_w)
    v_ll.dim_v(0.5 * cap_l + 550.0, h_stem + cap_h, y_dw_top, x_dw0 + dw_t)
    v_ll.level_flag(0.5 * cap_l, 0.5 * cap_l + 1350.0, 0.0, f"TOP {P['pile_cap_top_abut_m']:.3f}", h_paper=1.4)
    v_ll.level_flag(0.5 * cap_l, 0.5 * cap_l + 1350.0, -hc, f"BOT {P['pile_cap_top_abut_m']-1.8:.3f}", h_paper=1.4)
    v_ll.level_flag(sp, 0.5 * cap_l + 1350.0, -hc - 3200.0, f"F.L. {P['founding_abut_m']:.3f}", h_paper=1.4)
    v_ll.view_title(0.0, -hc - 4250.0, "ELEVATION ALONG L-L AXIS", "(SCALE 1:70)", title_h_paper=2.4)

    # =========================================================================
    # VIEW 2: ELEVATION ALONG T-T AXIS (Asymmetric `0/450` Overhang or Full Split `9000+50+11000`, Broken PCC, Stepped Pedestals, `CL JACK`!, 1:75/100)
    # =========================================================================
    sc_tt = 100.0 if split_gap else 75.0
    v_tt = sheet.add_viewport(
        "Elevation_Along_TT_Axis_Wall_Abutment",
        origin_paper_mm=(404.0, 446.0),
        view_scale=sc_tt,
        crop_box_paper_mm=(250.0, 326.0, 560.0, 582.0),
    )
    if split_gap:
        # Exact split `9000 + 50 + 11000 = 20050` w/ asymmetric 6-pile grid (`750|3600|3600|1050 | 50 | 2500|3600|3600|1300`)!
        x0_t = -0.5 * cap_tr
        v_tt.rect(x0_t, -hc, W_srv, hc, layer="CONC_CUT")
        v_tt.rect(x0_t + W_srv + gap, -hc, W_dsm, hc, layer="CONC_CUT")
        p_tr_xs = [x0_t + 750.0 + i * sp for i in range(6)]
        _draw_broken_pcc(v_tt, x0_t, cap_tr, -hc, p_tr_xs, dp)
        v_tt.rect(x0_t, 0.0, W_srv, h_stem + cap_h - 1900.0, layer="CONC_CUT")
        v_tt.rect(x0_t + W_srv + gap, 0.0, W_dsm, h_stem + cap_h, layer="CONC_CUT")
        ped_xs_h = [(x0_t + g, h_stem + cap_h - 1900.0, 220.0) for g in (1500.0, 4500.0, 7500.0)] + [
            (x0_t + W_srv + gap + g, h_stem + cap_h, 220.0) for g in (1225.0, 4075.0, 6925.0, 9775.0)
        ]
    else:
        # Single US Abutment: `12300` pile cap, FLUSH LEFT (`0`) + `450mm` RIGHT overhang (`w_ab = 11850`)!
        x0_t = -0.5 * cap_tr  # -6150 .. +6150
        v_tt.rect(x0_t, -hc, cap_tr, hc, layer="CONC_CUT")
        p_tr_xs = [x0_t + ed + i * sp for i in range(4)]
        _draw_broken_pcc(v_tt, x0_t, cap_tr, -hc, p_tr_xs, dp)
        w_ab = cap_tr - 450.0  # 11850 flush LEFT at x0_t!
        v_tt.rect(x0_t, 0.0, w_ab, h_stem + cap_h, layer="CONC_CUT")
        v_tt.seg(x0_t, h_stem, x0_t + w_ab, h_stem, layer="CONC_HIDDEN")
        v_tt.seg(x0_t, h_stem + 300.0, x0_t + w_ab, h_stem + 300.0, layer="CONC_HIDDEN")
        v_tt.rect(x0_t, h_stem + cap_h, w_ab, h_dw, layer="CONC_EDGE")
        # Asymmetric US girder pedestals (`1500 | 3x2850 | 1800`) stepped for 2.5% crossfall!
        ped_xs_h = [(x0_t + 1500.0 + i * 2850.0, h_stem + cap_h, 220.0 + (3 - i) * 71.0) for i in range(4)]
        v_tt.dim_h(x0_t + w_ab, x0_t + cap_tr, 600.0, 0.0, outboard_side="R")
        v_tt.dim_h(x0_t, x0_t + w_ab, y_dw_top + 650.0, y_dw_top)

    for px in p_tr_xs:
        v_tt.rect(px - 0.5 * dp, -hc - 3200.0, dp, 3200.0, layer="CONC_EDGE")
        v_tt.rect(px - 0.5 * dp, -hc, dp, 50.0, layer="CONC_HIDDEN")
        v_tt.centerline(px, -hc - 3500.0, px, 250.0)
        v_tt.zig_zag_break(px - 0.58 * dp, -hc - 3200.0, px + 0.58 * dp, -hc - 3200.0)
    for gx, y_base, ph in ped_xs_h:
        v_tt.rect(gx - 0.5 * ped_w, y_base, ped_w, ph, layer="CONC_CUT")
        v_tt.centerline(gx, y_base - 300.0, gx, y_base + ph + 350.0)
    # Upward jack arrows in inner bays `@ ±700mm` from girder CLs
    for idx_g in range(len(ped_xs_h) - 1):
        g1, y1, _ = ped_xs_h[idx_g]
        g2, _, _ = ped_xs_h[idx_g + 1]
        if g2 - g1 < 3400.0:
            for jx in (g1 + 700.0, g2 - 700.0):
                v_tt.filled_poly([(jx, y1), (jx - 55.0, y1 - 180.0), (jx + 55.0, y1 - 180.0)], layer="ANNO_FILL")

    # Pile spacing chain + Overall pile cap dim clear of piles!
    v_tt.dim_h(-0.5 * cap_tr, p_tr_xs[0], -hc - 550.0, -hc)
    for ip in range(len(p_tr_xs) - 1):
        v_tt.dim_h(p_tr_xs[ip], p_tr_xs[ip + 1], -hc - 550.0, -hc)
    v_tt.dim_h(p_tr_xs[-1], 0.5 * cap_tr, -hc - 550.0, -hc)
    v_tt.dim_h(-0.5 * cap_tr, 0.5 * cap_tr, -hc - 1200.0, -hc)
    v_tt.view_title(0.0, -hc - 4150.0, "ELEVATION ALONG T-T AXIS", f"(SCALE 1:{int(sc_tt)})", title_h_paper=2.4)

    # =========================================================================
    # VIEW 3: PLAN OF ABUTMENT CAP, RETURN WALLS & PILE CAP (Pedestals @ `CL BRG.=0`, Hidden Stem/Chamfers, ONLY 6 `⊗` Jacks!, 1:75)
    # =========================================================================
    v_pl = sheet.add_viewport(
        "Plan_Abutment_Cap_ReturnWalls_And_PileCap",
        origin_paper_mm=(144.0, 182.0),
        view_scale=75.0,
        crop_box_paper_mm=(12.0, 46.0, 314.0, 322.0),
    )
    w_pl = 12300.0
    v_pl.rect(-0.5 * cap_l, -0.5 * w_pl, cap_l, w_pl, layer="CONC_CUT")
    v_pl.centerline(-0.5 * cap_l - 800.0, 0.0, 0.5 * cap_l + 800.0, 0.0)
    v_pl.centerline(0.0, -0.5 * w_pl - 800.0, 0.0, 0.5 * w_pl + 800.0)
    v_pl.oval_grid_bubble(0.5 * cap_l + 1150.0, 0.0, "L", rx_paper=2.8, ry_paper=2.2)
    v_pl.oval_grid_bubble(0.0, 0.5 * w_pl + 1550.0, "T", rx_paper=2.8, ry_paper=2.2)
    for px in (-sp, 0.0, sp):
        for py in (-1.5 * sp, -0.5 * sp, 0.5 * sp, 1.5 * sp):
            v_pl.circle(px, py, 0.5 * dp, layer="CONC_HIDDEN")
            v_pl.seg(px - 220.0, py, px + 220.0, py, layer="HATCH_FINE")
            v_pl.seg(px, py - 220.0, px, py + 220.0, layer="HATCH_FINE")

    # Asymmetric `450` top / `0` bottom setback: `y_ab_bot = -6150`, `y_ab_top = +5700` (`11850` width)!
    y_ab_b, y_ab_t = -0.5 * w_pl, 0.5 * w_pl - 450.0
    # Solid `1650` Abutment Cap + Hidden `1200` Stem underneath + Return Walls stopping CLEANLY at cap face (`-825`) + Hidden `300x300` chamfers!
    v_pl.rect(-0.5 * cap_w, y_ab_b, cap_w, y_ab_t - y_ab_b, layer="CONC_CUT")
    v_pl.rect(-0.5 * stem_t, y_ab_b, stem_t, y_ab_t - y_ab_b, layer="CONC_HIDDEN")
    v_pl.seg(-0.5 * cap_w + dw_t, y_ab_b, -0.5 * cap_w + dw_t, y_ab_t, layer="CONC_FINE")  # Dirt wall front line
    # Top & Bottom `500mm` Return Walls stopping cleanly at `-0.5*cap_w = -825`!
    v_pl.rect(-0.5 * cap_l, y_ab_t - rw_t, 0.5 * cap_l - 0.5 * cap_w, rw_t, layer="CONC_CUT")
    v_pl.rect(-0.5 * cap_l, y_ab_b, 0.5 * cap_l - 0.5 * cap_w, rw_t, layer="CONC_CUT")
    # Hidden `300x300` inner re-entrant chamfers at stem-to-return-wall junction!
    v_pl.seg(-0.5 * stem_t - 300.0, y_ab_t - rw_t, -0.5 * stem_t, y_ab_t - rw_t - 300.0, layer="CONC_HIDDEN")
    v_pl.seg(-0.5 * stem_t - 300.0, y_ab_b + rw_t, -0.5 * stem_t, y_ab_b + rw_t + 300.0, layer="CONC_HIDDEN")

    # Pedestals CENTERED AT `x = 0.0` (`CL BRG.`) + Circular Hatched POT-PTFE Bearings + EXACT 6 Crossed-X `⊗` Jacks (ZERO outside G1/G4!)
    g_ys_p = [y_ab_b + 1500.0 + i * 2850.0 for i in range(4)]
    for gi, gy in enumerate(g_ys_p):
        v_pl.rect(-0.5 * ped_w, gy - 0.5 * ped_w, ped_w, ped_w, layer="CONC_EDGE")
        v_pl.circle(0.0, gy, 240.0, layer="BEARING_STEEL")
        v_pl.seg(-170.0, gy - 170.0, 170.0, gy + 170.0, layer="HATCH_FINE")
        v_pl.seg(-170.0, gy + 170.0, 170.0, gy - 170.0, layer="HATCH_FINE")
        for jy_off in (-700.0, 700.0):
            if (gi == 0 and jy_off < 0) or (gi == 3 and jy_off > 0):
                continue  # ONLY 6 jacks on 4G (strictly inside outer girders!)
            v_pl.circle(0.0, gy + jy_off, 145.0, layer="CONC_FINE")
            v_pl.seg(-105.0, gy + jy_off - 105.0, 105.0, gy + jy_off + 105.0, layer="CONC_FINE")
            v_pl.seg(-105.0, gy + jy_off + 105.0, 105.0, gy + jy_off - 105.0, layer="CONC_FINE")

    v_pl.dim_h(-0.5 * cap_l, 0.5 * cap_l, 0.5 * w_pl + 680.0, 0.5 * w_pl)
    v_pl.dim_v(0.5 * cap_l + 680.0, -0.5 * w_pl, 0.5 * w_pl, 0.5 * cap_l)
    v_pl.dim_v(-0.5 * cap_l - 650.0, y_ab_b, y_ab_t, -0.5 * cap_l)
    v_pl.view_title(0.0, -0.5 * w_pl - 1150.0, "PLAN OF WALL ABUTMENT, RETURN WALLS & PILE CAP", "(SCALE 1:75)", title_h_paper=2.4)

    # =========================================================================
    # VIEW 4: ENLARGED `DETAIL 'Y'` (`180+120` Corbel, `20mm` Hatched Bitumen Felt Pad & Joint Filler, Zig-Zag Breaks!, 1:20)
    # =========================================================================
    v_dy = sheet.add_viewport(
        "Enlarged_Detail_Y_Approach_Corbel_And_Dirt_Wall",
        origin_paper_mm=(432.0, 132.0),
        view_scale=20.0,
        crop_box_paper_mm=(322.0, 46.0, 560.0, 322.0),
    )
    v_dy.poly([
        (0.0, 0.0), (dw_t, 0.0), (dw_t, 2450.0), (0.0, 2450.0),
        (0.0, 2150.0), (-200.0, 2150.0), (-200.0, 1970.0), (0.0, 1850.0),
    ], closed=True, layer="CONC_CUT")
    v_dy.zig_zag_break(-50.0, 0.0, dw_t + 50.0, 0.0)
    # Actual `20mm` Hatched Bitumen Felt Bearing Pad (`y=2150..2170`) + `20mm` Vertical Joint Filler (`x=-20..0`) + Approach Slab!
    bf_p = [(-200.0, 2150.0), (-20.0, 2150.0), (-20.0, 2170.0), (-200.0, 2170.0)]
    v_dy.poly(bf_p, closed=True, layer="CONC_FINE")
    v_dy.ansi31_hatch_poly(bf_p, pitch_paper=0.7)
    v_dy.rect(-20.0, 2150.0, 20.0, 300.0, layer="CONC_FINE")
    v_dy.rect(-1350.0, 2170.0, 1330.0, 280.0, layer="CONC_EDGE")
    v_dy.zig_zag_break(-1350.0, 2130.0, -1350.0, 2490.0)
    # Clean non-slicing dims (`200`, `300`, `180`, `120`, `300` approach, `2450`)!
    v_dy.dim_h(-200.0, 0.0, 1620.0, 1970.0, 1850.0)
    v_dy.dim_h(0.0, dw_t, 2650.0, 2450.0)
    v_dy.dim_v(-380.0, 1970.0, 2150.0, -200.0)
    v_dy.dim_v(-380.0, 1850.0, 1970.0, -200.0, text_dy_paper=-1.5)
    v_dy.dim_v(-1520.0, 2150.0, 2450.0, -1350.0)
    v_dy.dim_v(dw_t + 220.0, 0.0, 2450.0, dw_t)
    v_dy.leader(-650.0, 2320.0, -820.0, 2740.0, ["300 THK. M30 APPROACH SLAB", "ON 20mm BITUMEN FELT PAD", "+ 20mm JOINT FILLER"], side="L", h_paper=1.5)
    v_dy.view_title(-250.0, -290.0, "DETAIL 'Y' (APPROACH CORBEL & DIRT WALL)", "(SCALE 1:20)", title_h_paper=2.3)

    # =========================================================================
    # VIEW 5 & 6: DYNAMIC SCHEDULE + REF NOTES (`yb_dt - 13.5`) + GRAPHICAL JACK LEGEND!
    # =========================================================================
    cap_desc = f"8700 (L-L) x (9000+50+11000) x 1800" if split_gap else "8700 (L-L) x 12300 (T-T) x 1800 DEEP"
    yb_dt = sheet.draw_data_table(
        566.0, 572.0,
        "WALL ABUTMENT & PILE CAP DIMENSIONAL SCHEDULE",
        ["STRUCTURAL ELEMENT", "SPECIFIED DIMENSIONS (mm)"],
        [112.0, 148.0],
        [
            ["BORED PILES (M35)", "1200 DIA @ 3600 C/C (50mm CAP EMBEDMENT)"],
            ["PILE CAP (M35 + 100 PCC)", cap_desc],
            ["WALL ABUTMENT STEM", "1200 THICK SOLID WALL (FLUSH L / 450 R)"],
            ["ABUTMENT CAP", "1650 WIDE x 600 DEEP (300 VERT + 300 TAPER)"],
            ["DIRT WALL & CORBEL 'Y'", "300 THK DIRT WALL + 200x(180+120) CORBEL"],
            ["APPROACH SLAB (M30)", "3500 LONG x 300 THK ON 20mm BITUMEN PAD"],
            ["SOLID RETURN WALLS", "500 THICK WITH 300x300 INNER CHAMFERS"],
            ["BEARING PEDESTALS", "700 x 700 (JACKS @ 700mm FROM CL BRG.)"],
        ],
        row_h_mm=6.2, hdr_h_mm=7.5, h_txt=1.62,
        register_view_id="Abutment_Dimensional_Schedule",
    )
    yb_nt = sheet.draw_notes_block(
        566.0, yb_dt - 13.5,
        [
            "ALL DIMENSIONS ARE IN mm AND LEVELS IN METERS. NO DIMENSIONS SHALL BE SCALED OFF THIS DRAWING.",
            "CONCRETE GRADE = M35 IN BORED PILES, PILE CAP, ABUTMENT STEM, CAP, DIRT WALL & RETURN WALLS; M40 IN PEDESTALS; M30 IN APPROACH SLAB; M15 IN 100mm PCC.",
            "REINFORCEMENT = Fe-500 (IS:1786); CLEAR COVER = 75mm IN PILE & PILE CAP, 50mm IN ABUTMENT STEM/CAP/WALLS.",
            "MIN BOND LENGTH = 40d; TENSION LAP = 72d (MAX 50% BARS LAPPED AT ONE SECTION, STAGGERED).",
            "1200mm DIA BORED PILES SAFE CAPACITY = 250T VERTICAL / 30T HORIZONTAL (VERIFY BY LOAD TESTS PER IS:2911).",
            "100mm DIA PVC WEEP HOLES @ 1000mm C/C STAGGERED (1:20 SLOPE) WITH 600mm GRANULAR FILTER MEDIA BACKING.",
            "L-L AXIS IS ALONG BRIDGE TRAFFIC; T-T AXIS IS TRANSVERSE ALONG ABUTMENT. REFER SHEETS 07..10 FOR REINF.",
        ],
        max_chars=74, line_step_mm=3.65, h_txt=1.70,
    )
    # Graphical Jacking Legend cleanly below notes!
    yb_lg6 = sheet.draw_data_table(
        566.0, yb_nt - 10.0, "LEGEND", ["SYMBOL", "DESCRIPTION"], [36.0, 224.0],
        [["(X)", "HYDRAULIC JACK LOCATION IN PLAN (@ +/-700mm FROM CL BRG.)"], ["UP ARROW", "HYDRAULIC JACK LOCATION IN ELEVATION"]],
        row_h_mm=5.6, hdr_h_mm=6.4, h_txt=1.60,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-STL-ABT-06"
    tb["sheet_title"] = "CONCRETE DIMENSIONAL DETAILS OF WALL ABUTMENT,\nRETURN WALLS, CORBEL DETAIL 'Y' & PILE CAP"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized Composite Steel Girder Sheet 06 (Wall Abutment Concrete Dimensions)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="06_Steel_Composite_SH06_Wall_Abutment_PileCap_Concrete_Dimensions_DetailY")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_steel_composite_sh06(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
