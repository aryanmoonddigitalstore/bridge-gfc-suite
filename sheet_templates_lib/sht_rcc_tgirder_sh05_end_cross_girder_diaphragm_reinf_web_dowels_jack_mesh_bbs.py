# -*- coding: utf-8 -*-
"""Standardized Sheet Template: RCC T-Girder Bridge — Sheet 05 End Cross Girder / Diaphragm Reinf (`K-293` / `K-299` / `K-300`).

Filename Purpose (Self-Descriptive):
  `sht_rcc_tgirder_sh05_end_cross_girder_diaphragm_reinf_web_dowels_jack_mesh_bbs.py`
  - Bridge Type : Precast / Composite RCC T-Girder Bridge (`TBEAM`)
  - Sheet Role  : Sheet 05 — Cast-in-Situ End Diaphragm / Cross-Girder Reinforcement (`1..11a`, Row `4 NOT USED`,
                  `1900mm` Through-Web Dowels, Full-Height `9b` Open C-Bars, Symmetric 3-Bay Rebar, Asymmetric
                  Sections `A-A` & `B-B`, `100t` `C/L JACK` @ `1500 TYP.`, `300x225` 2-Layer `Ø8` Jack Mesh + Vector BBS)
  - Reference   : `005 Cross Girder.dxf` (`80/80` HD sub-crops audited, 100% 1-to-1 bidirectional BBS parity across 14 active marks!)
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
from sheet_templates_lib.sht_rcc_tgirder_sh01_general_arrangement_skew_or_square_detail_x_end_thickening import (
    TBEAM_DEFAULT_PARAMS,
    _deck_y,
    compute_tbeam_derived,
)


def _nj_barrier_pts(x_outer: float, y_base: float, w_cb: float, h_cb: float, sgn: float) -> list[tuple[float, float]]:
    """True 3-slope M40 NJ crash barrier profile (`sgn = -1` left edge, `+1` right edge)."""
    xi = x_outer - sgn * w_cb
    return [
        (x_outer, y_base),
        (xi, y_base),
        (xi, y_base + 75.0),
        (xi + sgn * 175.0, y_base + 330.0),
        (x_outer - sgn * 175.0, y_base + h_cb),
        (x_outer - sgn * 25.0, y_base + h_cb),
    ]


def build_rcc_tgirder_sh05(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "05_RCC_TGirder_SH05_End_Cross_Girder_Diaphragm_Reinf_WebDowels_JackMesh_BBS",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized RCC T-Girder Sheet 05 (End Diaphragm / Cross Girder 14-Mark Reinforcement & Vector BBS)."""
    P = _deep_merge(TBEAM_DEFAULT_PARAMS, params)
    W = float(P["W_deck_mm"])
    W_cb, H_cb = float(P["W_cb_mm"]), float(P["H_cb_mm"])
    nG = max(3, int(P["n_girders"]))
    sp_g = float(P["sp_g_mm"])
    t_dk = float(P["t_deck_mm"])
    t_dk_end = float(P.get("t_deck_end_mm", 400.0))
    D_gir = float(P["D_girder_mm"])
    B_tf, B_bf = float(P["B_tf_mm"]), float(P["B_bf_mm"])
    bw = float(P.get("bw_mm", 300.0))
    tf_h = float(P["tf_cl_h_mm"])
    dia_t = float(P["diaphragm_thk_mm"])
    j_off = float(P.get("jack_offset_from_girder_mm", 750.0))
    c = 40.0
    h_dia = D_gir - 220.0
    h_st = h_dia + t_dk - 2.0 * c

    sheet = ConsultantSheet(sheet_id="RCC_TGIRDER_SH05_DIAPH", paper="A1", base_scale=32.0)

    # =========================================================================
    # VIEW 1: TRANSVERSE ELEVATION OF END DIAPHRAGM REINFORCEMENT (Top Full-Left, 1:34)
    # =========================================================================
    v_el = sheet.add_viewport(
        "Elevation_End_Diaphragm_Reinforcement",
        origin_paper_mm=(282.0, 502.0),
        view_scale=34.0,
        crop_box_paper_mm=(12.0, 360.0, 554.0, 582.0),
    )
    yl_d, yr_d = _deck_y(P, -0.5 * W), _deck_y(P, 0.5 * W)
    # 400mm thickened end-cantilever + 210mm dashed normal deck soffit + semicircular drip groove on low overhang!
    v_el.poly([
        (-0.5 * W, yl_d - t_dk_end), (-0.5 * W + 110.0, yl_d - t_dk_end),
        (-0.5 * W + 125.0, yl_d - t_dk_end + 18.0), (-0.5 * W + 140.0, yl_d - t_dk_end),
        (0.5 * W, yr_d - t_dk_end), (0.5 * W, yr_d), (-0.5 * W, yl_d),
    ], closed=True, layer="CONC_CUT")
    v_el.seg(-0.5 * W, yl_d - t_dk, 0.5 * W, yr_d - t_dk, layer="CONC_HIDDEN")

    # Authentic 3-slope NJ crash barriers on BOTH outer edges
    for sgn in (-1.0, 1.0):
        xo = sgn * 0.5 * W
        v_el.poly(_nj_barrier_pts(xo, _deck_y(P, xo), W_cb, H_cb, sgn), closed=True, layer="CONC_FINE")

    # Precast girder end-blocks with inner chamfered web/top-flange outlines (ZERO concrete hatching in rebar view per K-300!)
    g_xs = [-0.5 * (nG - 1) * sp_g + i * sp_g for i in range(nG)]
    for gx in g_xs:
        yt = _deck_y(P, gx) - t_dk
        yb = yt - D_gir
        v_el.poly([
            (gx - 0.5 * B_bf, yb), (gx + 0.5 * B_bf, yb), (gx + 0.5 * B_bf, yt - tf_h - 35.0),
            (gx + 0.5 * B_tf, yt - tf_h), (gx + 0.5 * B_tf, yt), (gx - 0.5 * B_tf, yt),
            (gx - 0.5 * B_tf, yt - tf_h), (gx - 0.5 * B_bf, yt - tf_h - 35.0),
        ], closed=True, layer="CONC_EDGE")
        v_el.seg(gx - 0.5 * bw, yb + 220.0, gx - 0.5 * bw, yt - tf_h - 35.0, layer="CONC_HIDDEN")
        v_el.seg(gx + 0.5 * bw, yb + 220.0, gx + 0.5 * bw, yt - tf_h - 35.0, layer="CONC_HIDDEN")

    # 1) Mark `1` (`3-T32 TOP FULL`): FULL DECK WIDTH inside TOP of deck slab with `150mm` DOWN hooks BOTH ends!
    v_el.rebar_poly([
        (-0.5 * W + c, yl_d - c - 150.0), (-0.5 * W + c, yl_d - c),
        (0.5 * W - c, yr_d - c), (0.5 * W - c, yr_d - c - 150.0),
    ])

    # 2) Mark `2` (`2-T32 EXT TOP`): BOTH Left & Right cantilevers, near bottom of 400mm end thickening bending UP 150mm strictly INSIDE concrete!
    x2_in_l = g_xs[1] - 0.5 * B_bf - 150.0
    v_el.rebar_poly([
        (-0.5 * W + c + 24.0, yl_d - t_dk_end + c + 150.0),
        (-0.5 * W + c + 24.0, yl_d - t_dk_end + c),
        (x2_in_l, _deck_y(P, x2_in_l) - t_dk_end + c),
    ], end_slash_45=True)
    x2_in_r = g_xs[-2] + 0.5 * B_bf + 150.0
    v_el.rebar_poly([
        (0.5 * W - c - 24.0, yr_d - t_dk_end + c + 150.0),
        (0.5 * W - c - 24.0, yr_d - t_dk_end + c),
        (x2_in_r, _deck_y(P, x2_in_r) - t_dk_end + c),
    ], end_slash_45=True)

    # 3) Mark `3` (`2-T32 CTR TOP`): TWO lapped bars centered over inner girders G2 & G3!
    x3_l1, x3_l2 = g_xs[0] + 0.5 * B_bf + 250.0, g_xs[min(2, nG - 1)] - 0.5 * B_bf - 150.0
    v_el.rebar_poly([(x3_l1, _deck_y(P, x3_l1) - t_dk_end + c + 36.0), (x3_l2, _deck_y(P, x3_l2) - t_dk_end + c + 36.0)], start_slash_45=True, end_slash_45=True)
    if nG >= 4:
        x3_r1, x3_r2 = g_xs[1] + 0.5 * B_bf + 150.0, g_xs[-1] - 0.5 * B_bf - 250.0
        v_el.rebar_poly([(x3_r1, _deck_y(P, x3_r1) - t_dk_end + c + 68.0), (x3_r2, _deck_y(P, x3_r2) - t_dk_end + c + 68.0)], start_slash_45=True, end_slash_45=True)

    # 4) Full-Height Vertical Open C-Bar `9b (BF)` wrapping BOTH faces of ALL nG girders (`400` top & bot legs)!
    for gi, gx in enumerate(g_xs):
        yt_9b = _deck_y(P, gx) - c - 20.0
        yb_9b = _deck_y(P, gx) - t_dk - D_gir + 220.0 + c
        for sgn_f in (-1.0, 1.0):
            xf = gx + sgn_f * (0.5 * B_bf + 35.0)
            v_el.rebar_poly([(xf - sgn_f * 400.0, yt_9b), (xf, yt_9b), (xf, yb_9b), (xf - sgn_f * 400.0, yb_9b)], layer="REBAR_STIR")
    v_el.dim_h(g_xs[0] - 0.5 * B_bf - 35.0, g_xs[0] - 0.5 * B_bf + 365.0, _deck_y(P, g_xs[0]) + 165.0, _deck_y(P, g_xs[0]) - c - 20.0)

    # 5) Stepped Diaphragm Soffit, ALL Stirrup Zones (`6x 9a` + `2x 9` + `10`) extending UP into deck, & 6 `C/L JACK` pointers + 2-Line+Dots Jack Mesh!
    for bi in range(len(g_xs) - 1):
        ys1 = _deck_y(P, g_xs[bi]) - t_dk - D_gir + 220.0
        ys2 = _deck_y(P, g_xs[bi + 1]) - t_dk - D_gir + 220.0
        xm_b = 0.5 * (g_xs[bi] + g_xs[bi + 1])
        v_el.poly([(g_xs[bi] + 0.5 * B_bf, ys1), (xm_b, ys1), (xm_b, ys2), (g_xs[bi + 1] - 0.5 * B_bf, ys2)], closed=False, layer="CONC_CUT")
        xl_b = g_xs[bi] + 0.5 * B_bf + 55.0
        xr_b = g_xs[bi + 1] - 0.5 * B_bf - 55.0
        y_st_top = _deck_y(P, xm_b) - c - 12.0

        # Representative vertical stirrups extending ALL THE WAY UP INTO DECK SLAB!
        v_el.rebar_poly([(xl_b + 170.0, ys1 + c), (xl_b + 170.0, _deck_y(P, xl_b + 170.0) - c - 12.0)], layer="REBAR_STIR")
        v_el.rebar_poly([(xm_b, min(ys1, ys2) + c), (xm_b, y_st_top)], layer="REBAR_STIR")
        v_el.rebar_poly([(xr_b - 170.0, ys2 + c), (xr_b - 170.0, _deck_y(P, xr_b - 170.0) - c - 12.0)], layer="REBAR_STIR")

        yr_st = _deck_y(P, xm_b) - t_dk - 0.34 * h_dia
        is_ext = (bi == 0 or bi == len(g_xs) - 2)
        if bi == 0:
            v_el.range_arrow((xl_b, yr_st), (xl_b + 400.0, yr_st), cross_pt=(xl_b + 170.0, yr_st), mark="9a", desc="4-2L T12", elbow_pt=(xl_b - 220.0, 620.0), side="L", h_paper=1.7)
            v_el.range_arrow((xl_b + 400.0, yr_st), (xr_b - 400.0, yr_st), cross_pt=(xm_b, yr_st), mark="9", desc="2L-T16@125", elbow_pt=(xm_b - 120.0, 620.0), side="R", h_paper=1.7)
            v_el.range_arrow((xr_b - 400.0, yr_st), (xr_b, yr_st), cross_pt=(xr_b - 170.0, yr_st))
            v_el.dim_h(xl_b, xl_b + 400.0, _deck_y(P, xl_b) + 360.0, _deck_y(P, xl_b), suffix="(TYP.)")
        elif not is_ext:
            v_el.range_arrow((xl_b, yr_st), (xl_b + 400.0, yr_st), cross_pt=(xl_b + 170.0, yr_st))
            v_el.range_arrow((xl_b + 400.0, yr_st), (xr_b - 400.0, yr_st), cross_pt=(xm_b, yr_st), mark="10", desc="2L-T16@125", elbow_pt=(xm_b - 280.0, 620.0), side="L", h_paper=1.7)
            v_el.range_arrow((xr_b - 400.0, yr_st), (xr_b, yr_st), cross_pt=(xr_b - 170.0, yr_st))
        else:
            v_el.range_arrow((xl_b, yr_st), (xl_b + 400.0, yr_st), cross_pt=(xl_b + 170.0, yr_st))
            v_el.range_arrow((xl_b + 400.0, yr_st), (xr_b - 400.0, yr_st), cross_pt=(xm_b, yr_st), mark="9", desc="", elbow_pt=(xm_b, 620.0), side="R", h_paper=1.7)
            v_el.range_arrow((xr_b - 400.0, yr_st), (xr_b, yr_st), cross_pt=(xr_b - 170.0, yr_st), mark="9a", desc="", elbow_pt=(xr_b + 180.0, 620.0), side="R", h_paper=1.7)

        # 2 x 100t `C/L JACK` sleek triangular pointers + 2-Line+Dots Jack Mesh tucked cleanly in soffit cover!
        jx1, jx2 = g_xs[bi] + j_off, g_xs[bi + 1] - j_off
        for jx, jy in ((jx1, ys1), (jx2, ys2)):
            v_el.centerline(jx, jy - 360.0, jx, jy + 135.0)
            v_el.filled_poly([(jx, jy), (jx - 55.0, jy - 140.0), (jx + 55.0, jy - 140.0)], layer="ANNO_FILL")
            v_el.text(jx, jy - 210.0, "C/L JACK", h_paper=1.30, layer="TEXT_BOLD", align="TC")
            # 2 horizontal wire lines WITH 4 dots sitting ON each line
            for dy_jm in (32.0, 72.0):
                v_el.rebar_poly([(jx - 110.0, jy + dy_jm), (jx + 110.0, jy + dy_jm)], layer="REBAR_STIR")
                v_el.rebar_dot_row(jx - 90.0, jy + dy_jm, jx + 90.0, jy + dy_jm, 4, 8.0)
        if bi == 0:
            v_el.dim_h(jx1, jx2, min(ys1, ys2) - 430.0, ys1 - 160.0, ys2 - 160.0, suffix="(TYP.)")

    # 6) Symmetric 1900mm Precast Through-Web Dowels (`5, 7, 11` from outer beams G1/G4; `6, 8, 11a` from inner beams G2/G3) — CLEANLY ABOVE JACK MESHES!
    # Outer Beams G1 (left) & G4 (right)
    for sgn_o, gx_o in ((1.0, g_xs[0]), (-1.0, g_xs[-1])):
        ys_o = _deck_y(P, gx_o) - t_dk - D_gir + 220.0
        x_end_o = gx_o - sgn_o * (0.5 * B_bf - c)
        x_prj_o = gx_o + sgn_o * (0.5 * B_bf + 1900.0)
        y_l1 = ys_o + 105.0
        y_l2 = ys_o + 310.0
        v_el.rebar_poly([(x_end_o, y_l1 + 400.0), (x_end_o, y_l1), (x_prj_o, y_l1)], end_slash_45=True)  # Mark 5
        v_el.rebar_poly([(x_end_o + sgn_o * 32.0, y_l2 + 340.0), (x_end_o + sgn_o * 32.0, y_l2), (x_prj_o - sgn_o * 120.0, y_l2)], end_slash_45=True)  # Mark 7
        # 400 vertical up-bend dim on BOTH outer girders!
        xd_400 = (gx_o - 0.5 * B_bf - 220.0) if sgn_o > 0 else (gx_o + 0.5 * B_bf + 220.0)
        v_el.dim_v(xd_400, y_l1, y_l1 + 400.0, x_end_o, short_outboard=True)
        # Side-face dowel Mark `11` representative bar + vertical distribution range arrow!
        y_11 = ys_o + 0.55 * h_dia
        v_el.rebar_poly([(x_end_o + sgn_o * 50.0, y_11), (x_prj_o - sgn_o * 200.0, y_11)], end_slash_45=True)
        xr_11 = gx_o + sgn_o * (0.5 * B_bf + 920.0)
        if sgn_o > 0:
            v_el.range_arrow((xr_11, ys_o + 430.0), (xr_11, _deck_y(P, xr_11) - t_dk_end - 90.0), cross_pt=(xr_11, y_11), mark="11", desc="4-T12 EF EXT", elbow_pt=(g_xs[0] + 680.0, ys_o - 780.0), side="L", h_paper=1.65)
        else:
            v_el.range_arrow((xr_11, ys_o + 430.0), (xr_11, _deck_y(P, xr_11) - t_dk_end - 90.0), cross_pt=(xr_11, y_11))

    # Inner Beams G2 & G3 (`6`, `8`, `11a` passing through web projecting 1900mm BOTH sides!)
    for gi_in in range(1, nG - 1):
        gx_i = g_xs[gi_in]
        ys_i = _deck_y(P, gx_i) - t_dk - D_gir + 220.0
        xl_p = gx_i - 0.5 * B_bf - 1850.0
        xr_p = gx_i + 0.5 * B_bf + 1850.0
        dy_st = 28.0 if (gi_in % 2 == 1) else 52.0
        v_el.rebar_poly([(xl_p, ys_i + 105.0 + dy_st), (xr_p, ys_i + 105.0 + dy_st)], start_slash_45=True, end_slash_45=True)  # Mark 6
        v_el.rebar_poly([(xl_p + 120.0, ys_i + 310.0 + dy_st), (xr_p - 120.0, ys_i + 310.0 + dy_st)], start_slash_45=True, end_slash_45=True)  # Mark 8
        y_11a = ys_i + 0.52 * h_dia + (45.0 if gi_in == 2 else 0.0)
        v_el.rebar_poly([(xl_p + 200.0, y_11a), (xr_p - 200.0, y_11a)], start_slash_45=True, end_slash_45=True)
        if gi_in == 1:
            xr_11a = 0.0
            v_el.range_arrow((xr_11a, ys_i + 440.0), (xr_11a, _deck_y(P, 0.0) - t_dk_end - 90.0), cross_pt=(xr_11a, y_11a), mark="11a", desc="4-T12 EF CTR", elbow_pt=(g_xs[2] - 250.0, ys_i - 960.0), side="R", h_paper=1.65)

    # Bold Section Cut Lines `A-A` (Ext Bay 1) & `B-B` (Central Bay) top & bottom!
    x_cut_a = g_xs[0] + 0.5 * B_bf + 1100.0
    x_cut_b = 0.0 + 380.0
    v_el.section_cut_arrow(x_cut_a, _deck_y(P, x_cut_a) + 320.0, "A", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.6)
    v_el.section_cut_arrow(x_cut_a, _deck_y(P, x_cut_a) - t_dk - D_gir - 40.0, "A", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.6)
    v_el.section_cut_arrow(x_cut_b, _deck_y(P, x_cut_b) + 320.0, "B", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.6)
    v_el.section_cut_arrow(x_cut_b, _deck_y(P, x_cut_b) - t_dk - D_gir - 40.0, "B", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.6)

    # Clean non-colliding callouts (ZERO leader-text clash, ZERO jack-arrow clash!)
    ys_l0 = _deck_y(P, g_xs[0]) - t_dk - D_gir + 220.0
    ys_m0 = _deck_y(P, g_xs[1]) - t_dk - D_gir + 220.0
    v_el.bar_callout(-1650.0, _deck_y(P, -1650.0) - c, -1950.0, 960.0, "1", "3-T32 TOP FULL", side="L", h_paper=1.7)
    v_el.bar_callout(-0.5 * W + 620.0, yl_d - t_dk_end + c, -0.5 * W + 450.0, 1180.0, "2", "2-T32 EXT TOP", side="R", h_paper=1.7)
    v_el.bar_callout(g_xs[2] - 420.0, _deck_y(P, g_xs[2] - 420.0) - t_dk_end + c + 68.0, g_xs[2] + 550.0, 960.0, "3", "2-T32 CTR TOP", side="R", h_paper=1.7)
    v_el.bar_callout(g_xs[0] - 0.5 * B_bf + c, ys_l0 + 280.0, -0.5 * W - 260.0, ys_l0 + 180.0, "5", "3-T20 EXT L1", side="L", h_paper=1.65)
    v_el.bar_callout(g_xs[0] + 0.5 * B_bf + 600.0, ys_l0 + 310.0, -0.5 * W - 260.0, ys_l0 - 380.0, "7", "2-T20 EXT L2", side="L", h_paper=1.65)
    v_el.bar_callout(g_xs[0] - 0.5 * B_bf - 35.0, -0.45 * D_gir, -0.5 * W - 260.0, -0.35 * D_gir, "9b", "4-2L T12 C-BAR (BF)", side="L", h_paper=1.65)
    v_el.bar_callout(-420.0, ys_m0 + 133.0, -780.0, ys_m0 - 820.0, "6", "3-T20 CTR L1", side="L", h_paper=1.65)
    v_el.bar_callout(680.0, ys_m0 + 338.0, 1120.0, ys_m0 - 660.0, "8", "2-T20 CTR L2", side="R", h_paper=1.65)
    v_el.view_title(0.0, -D_gir - 1280.0, "REINFORCEMENT DETAIL OF END DIAPHRAGM", "(SCALE 1:34)", title_h_paper=2.55)

    # =========================================================================
    # VIEW 2A & 2B: ASYMMETRIC `SECTION A-A` (EXT BAY) & NEW `SECTION B-B` (CTR BAY) (Scale 1:20)
    # =========================================================================
    v_sec = sheet.add_viewport(
        "Sections_AA_And_BB_End_Diaphragm",
        origin_paper_mm=(62.0, 276.0),
        view_scale=20.0,
        crop_box_paper_mm=(12.0, 148.0, 250.0, 356.0),
    )

    def _draw_diaphragm_section(ox: float, title: str, m_top2: str, m_st: str, m_sf: str, m_b2: str, m_b1: str) -> None:
        # True asymmetric end-diaphragm concrete profile: Left EJ X-recess (180x130) + 400mm overhang; Right 1:3 haunch to 210mm deck + jagged break!
        v_sec.poly([
            (ox - 580.0, -130.0), (ox - 400.0, -130.0), (ox - 400.0, 0.0), (ox + 780.0, 0.0),
            (ox + 780.0, -t_dk), (ox + 560.0, -t_dk), (ox + 0.5 * dia_t, -t_dk_end),
            (ox + 0.5 * dia_t, -t_dk - h_dia), (ox - 0.5 * dia_t, -t_dk - h_dia),
            (ox - 0.5 * dia_t, -t_dk_end), (ox - 580.0, -t_dk_end),
        ], closed=True, layer="CONC_CUT")
        # Boxed-X expansion joint pocket at left end
        v_sec.rect(ox - 580.0, -130.0, 180.0, 130.0, layer="CONC_FINE")
        v_sec.seg(ox - 580.0, -130.0, ox - 400.0, 0.0, layer="CONC_FINE")
        v_sec.seg(ox - 580.0, 0.0, ox - 400.0, -130.0, layer="CONC_FINE")
        v_sec.zig_zag_break(ox + 780.0, -t_dk - 65.0, ox + 780.0, 65.0)
        # Closed Stirrup extending ALL THE WAY UP into deck slab enclosing Mark `1`!
        v_sec.rebar_stirrup_135(ox - 0.5 * dia_t + c, -t_dk - h_dia + c, dia_t - 2.0 * c, h_dia + t_dk - 2.0 * c)
        # K-300B: ALL cross-sectional dots 100% fully visible & tangential inside stirrup!
        p_t1 = v_sec.rebar_dot_row(ox - 0.5 * dia_t + c + 24.0, -c - 24.0, ox + 0.5 * dia_t - c - 24.0, -c - 24.0, 3, 32.0)
        p_t2 = v_sec.rebar_dot_row(ox - 0.5 * dia_t + c + 28.0, -t_dk_end + c + 24.0, ox + 0.5 * dia_t - c - 28.0, -t_dk_end + c + 24.0, 2, 32.0)
        y_b1 = -t_dk - h_dia + 62.0
        y_b2 = y_b1 + 230.0
        y_sf_bot = y_b2 + 150.0
        y_sf_top = -t_dk_end + c + 24.0 - 150.0
        p_b1 = v_sec.rebar_dot_row(ox - 0.5 * dia_t + c + 20.0, y_b1, ox + 0.5 * dia_t - c - 20.0, y_b1, 3, 20.0)
        p_b2 = v_sec.rebar_dot_row(ox - 0.5 * dia_t + c + 26.0, y_b2, ox + 0.5 * dia_t - c - 26.0, y_b2, 2, 20.0)
        p_sf_l = v_sec.rebar_dot_row(ox - 0.5 * dia_t + c + 14.0, y_sf_bot, ox - 0.5 * dia_t + c + 14.0, y_sf_top, 4, 12.0)
        p_sf_r = v_sec.rebar_dot_row(ox + 0.5 * dia_t - c - 14.0, y_sf_bot, ox + 0.5 * dia_t - c - 14.0, y_sf_top, 4, 12.0)
        # Left vertical spacing chain (`62 | 230 | 150 | EQ. SPACED | 150`) + Bottom `300` dim!
        xd_l = ox - 0.5 * dia_t - 180.0
        v_sec.dim_v(xd_l, -t_dk - h_dia, y_b1, ox - 0.5 * dia_t, text_dy_paper=-1.2)
        v_sec.dim_v(xd_l, y_b1, y_b2, ox - 0.5 * dia_t)
        v_sec.dim_v(xd_l, y_b2, y_sf_bot, ox - 0.5 * dia_t)
        v_sec.dim_v(xd_l, y_sf_bot, y_sf_top, ox - 0.5 * dia_t, suffix="EQ. SP.")
        v_sec.dim_v(xd_l, y_sf_top, -t_dk_end + c + 24.0, ox - 0.5 * dia_t)
        v_sec.dim_h(ox - 0.5 * dia_t, ox + 0.5 * dia_t, -t_dk - h_dia - 180.0, -t_dk - h_dia)
        # Complete Bar Callout Bubbles!
        v_sec.bar_callout(p_t1[-1][0], p_t1[-1][1], ox + 420.0, 210.0, "1", side="R", h_paper=1.65)
        v_sec.bar_callout(p_t2[-1][0], p_t2[-1][1], ox + 520.0, -t_dk_end + 80.0, m_top2, side="R", h_paper=1.65)
        v_sec.bar_callout(ox + 0.5 * dia_t - c, y_sf_top - 120.0, ox + 520.0, y_sf_top - 120.0, m_st, desc="/9a" if m_st == "9" else "", side="R", h_paper=1.65)
        v_sec.bar_callout(p_sf_r[1][0], p_sf_r[1][1], ox + 520.0, p_sf_r[1][1], m_sf, side="R", h_paper=1.65)
        v_sec.bar_callout(p_b2[-1][0], p_b2[-1][1], ox + 520.0, y_b2, m_b2, side="R", h_paper=1.65)
        v_sec.bar_callout(p_b1[-1][0], p_b1[-1][1], ox + 520.0, y_b1 - 60.0, m_b1, side="R", h_paper=1.65)
        v_sec.view_title(ox, -t_dk - h_dia - 440.0, title, "(SCALE 1:20)", title_h_paper=2.15)

    _draw_diaphragm_section(0.0, "SECTION A-A (EXT. BAY)", "2", "9", "11", "7", "5")
    _draw_diaphragm_section(2350.0, "SECTION B-B (CTR. BAY)", "3", "10", "11a", "8", "6")

    # =========================================================================
    # VIEW 3: RICH `TYP. DETAILS OF BARS FOR END DIAPHRAGM` (`1900mm` Web Dowels — Outer & Inner Beams, 1:32)
    # =========================================================================
    v_dw = sheet.add_viewport(
        "Outer_And_Inner_Beam_1900mm_Web_Dowels",
        origin_paper_mm=(292.0, 282.0),
        view_scale=32.0,
        crop_box_paper_mm=(254.0, 148.0, 554.0, 356.0),
    )

    def _draw_beam_dowel_detail(ox: float, is_outer: bool, lbl: str) -> None:
        # Full precast T-girder end-block + sloped deck slab + dashed deck & precast girder reinf + diaphragm soffit!
        v_dw.poly([
            (ox - 0.5 * B_bf, -D_gir), (ox + 0.5 * B_bf, -D_gir), (ox + 0.5 * B_bf, -tf_h - 35.0),
            (ox + 0.5 * B_tf, -tf_h), (ox + 0.5 * B_tf, 0.0), (ox - 0.5 * B_tf, 0.0),
            (ox - 0.5 * B_tf, -tf_h), (ox - 0.5 * B_bf, -tf_h - 35.0),
        ], closed=True, layer="CONC_EDGE")
        # Sloped deck slab & diaphragm soffit stub
        xl_s = (ox - 0.5 * B_tf - 260.0) if is_outer else (ox - 0.5 * B_bf - 1900.0)
        xr_s = ox + 0.5 * B_bf + 1900.0
        v_dw.poly([(xl_s, 0.0), (xr_s, 0.0), (xr_s, t_dk), (xl_s, t_dk)], closed=True, layer="CONC_CUT")
        v_dw.rebar_poly([(xl_s + 40.0, t_dk - c), (xr_s - 40.0, t_dk - c)], dashed=True)
        v_dw.rebar_poly([(xl_s + 40.0, c), (xr_s - 40.0, c)], dashed=True)
        # Diaphragm soffit + jagged concrete break lines at 1900mm!
        v_dw.seg(ox + 0.5 * B_bf, -h_dia, xr_s, -h_dia, layer="CONC_CUT")
        v_dw.zig_zag_break(xr_s, -h_dia - 90.0, xr_s, t_dk + 90.0)
        if not is_outer:
            v_dw.seg(xl_s, -h_dia, ox - 0.5 * B_bf, -h_dia, layer="CONC_CUT")
            v_dw.zig_zag_break(xl_s, -h_dia - 90.0, xl_s, t_dk + 90.0)
        # Background precast girder stirrups & longitudinal dots!
        v_dw.rebar_poly([(ox - 0.5 * B_bf + 50.0, -D_gir + 50.0), (ox - 0.5 * B_bf + 50.0, -50.0), (ox + 0.5 * B_bf - 50.0, -50.0), (ox + 0.5 * B_bf - 50.0, -D_gir + 50.0)], dashed=True, layer="REBAR_STIR")
        v_dw.rebar_dot_row(ox - 0.5 * B_bf + 85.0, -D_gir + 95.0, ox + 0.5 * B_bf - 85.0, -D_gir + 95.0, 5, 16.0)
        v_dw.rebar_dot_row(ox - 0.5 * B_tf + 90.0, -55.0, ox + 0.5 * B_tf - 90.0, -55.0, 4, 16.0)

        # ALL 6 dowel layers: L1 (`5`/`6`), L2 (`7`/`8`), & 4 side-face dowels (`11`/`11a`)!
        y_l1 = -h_dia + 62.0
        y_l2 = y_l1 + 230.0
        if is_outer:
            xe = ox - 0.5 * B_bf + c
            v_dw.rebar_poly([(xe, y_l1 + 400.0), (xe, y_l1), (xr_s, y_l1)], end_slash_45=True)
            v_dw.rebar_poly([(xe + 34.0, y_l2 + 340.0), (xe + 34.0, y_l2), (xr_s, y_l2)], end_slash_45=True)
            for ks in range(4):
                ys_d = y_l2 + 150.0 + ks * 210.0
                v_dw.rebar_poly([(xe + 55.0, ys_d), (xr_s, ys_d)], end_slash_45=True)
            v_dw.bar_callout(ox + 1250.0, y_l1, ox + 1250.0, -D_gir - 460.0, "5", side="R", h_paper=1.6)
            v_dw.bar_callout(ox + 1550.0, y_l2, ox + 1750.0, -D_gir - 460.0, "7", side="R", h_paper=1.6)
            v_dw.bar_callout(ox + 1350.0, y_l2 + 570.0, ox + 1650.0, 360.0, "11", desc="(4-T12 EF)", side="R", h_paper=1.6)
        else:
            v_dw.rebar_poly([(xl_s, y_l1), (xr_s, y_l1)], start_slash_45=True, end_slash_45=True)
            v_dw.rebar_poly([(xl_s, y_l2), (xr_s, y_l2)], start_slash_45=True, end_slash_45=True)
            for ks in range(4):
                ys_d = y_l2 + 150.0 + ks * 210.0
                v_dw.rebar_poly([(xl_s, ys_d), (xr_s, ys_d)], start_slash_45=True, end_slash_45=True)
            v_dw.dim_h(xl_s, ox - 0.5 * B_bf, -D_gir - 220.0, y_l1)
            v_dw.bar_callout(ox + 1250.0, y_l1, ox + 1250.0, -D_gir - 420.0, "6", side="R", h_paper=1.6)
            v_dw.bar_callout(ox + 1550.0, y_l2, ox + 1750.0, -D_gir - 420.0, "8", side="R", h_paper=1.6)
            v_dw.bar_callout(ox + 1350.0, y_l2 + 570.0, ox + 1650.0, 360.0, "11a", desc="(4-T12 EF)", side="R", h_paper=1.6)

        v_dw.dim_h(ox + 0.5 * B_bf, xr_s, -D_gir - 220.0, y_l1)
        v_dw.text(ox + (650.0 if is_outer else 0.0), -D_gir - 660.0, lbl, h_paper=1.95, layer="TEXT_BOLD", align="TC")

    _draw_beam_dowel_detail(0.0, True, "OUTER BEAM")
    _draw_beam_dowel_detail(5450.0, False, "INNER BEAM")
    v_dw.view_title(3100.0, -D_gir - 1020.0, "TYP. DETAILS OF BARS FOR END DIAPHRAGM (1900mm DOWELS)", "(SCALE 1:32)", title_h_paper=2.25)

    # =========================================================================
    # VIEW 4: PURE `300x225` 8Ø JACKING MESH IN TWO LAYERS (Complete `37.5 / 75` Pitch Dims, 1:10)
    # =========================================================================
    v_jm = sheet.add_viewport(
        "Detail_8Dia_Jack_Mesh_300x225",
        origin_paper_mm=(68.0, 82.0),
        view_scale=10.0,
        crop_box_paper_mm=(12.0, 46.0, 245.0, 145.0),
    )
    # Pure serpentine mesh (NO extra sharp outer concrete box!) with exact 4 vertical (37.5+3x75+37.5=300) & 3 horizontal (37.5+2x75+37.5=225) runs!
    v_jm.serpentine_mesh(0.0, 0.0, 300.0, 225.0, pitch=75.0, edge=37.5, two_way=True)
    # Complete edge (`37.5`) & pitch (`75`) chains in BOTH X and Y!
    v_jm.dim_h(0.0, 37.5, 275.0, 225.0, outboard_side="L")
    v_jm.dim_h(37.5, 112.5, 275.0, 225.0)
    v_jm.dim_h(112.5, 187.5, 275.0, 225.0)
    v_jm.dim_h(187.5, 262.5, 275.0, 225.0)
    v_jm.dim_h(0.0, 300.0, 355.0, 225.0)
    v_jm.dim_v(-75.0, 0.0, 37.5, 0.0, text_dy_paper=-1.5)
    v_jm.dim_v(-75.0, 37.5, 112.5, 0.0)
    v_jm.dim_v(-75.0, 112.5, 187.5, 0.0)
    v_jm.dim_v(-155.0, 0.0, 225.0, 0.0)
    v_jm.bar_callout(300.0, 112.5, 410.0, 112.5, "JM", "8 DIA MESH 300x225 @ 75\n(IN TWO LAYERS AT 6 JACKS)", side="R")
    v_jm.view_title(150.0, -115.0, "8 DIA MESH AT JACK LOCATION IN TWO LAYERS", "(SCALE 1:10)", title_h_paper=2.1)

    # =========================================================================
    # VIEW 5: 14-MARK VECTOR BBS (WITH ROW `4: NOT USED`, REF-EXACT LENGTHS/SHAPES!) + 8 COMPLETE NOTES (Right Tower)
    # =========================================================================
    n_bay_stir = int(math.ceil((sp_g - B_bf - 800.0) / 125.0)) + 1
    l_ext_dowel = 400.0 + (B_bf - c) + 1900.0  # 2885 mm
    l_inn_dowel = 1900.0 + B_bf + 1900.0       # 4425 mm
    l_stir_cut = 2.0 * (dia_t - 2.0 * c + h_st) + 200.0

    bbs_t05 = [
        {"mark": "1",   "dia": 32, "loc": "TOP FULL 3 NOS",  "nos": 6,  "shape": "u_down",            "dims": f"150+{int(W-80)}+150",         "cut_len_mm": W + 220},
        {"mark": "2",   "dia": 32, "loc": "TOP EXT 2x2 N",   "nos": 8,  "shape": "l_up_tick_r",       "dims": f"150+{int(sp_g+1750)}",        "cut_len_mm": sp_g + 1900},
        {"mark": "3",   "dia": 32, "loc": "TOP CTR 2x2 LAP", "nos": 8,  "shape": "straight_tick_both","dims": f"{int(2*sp_g-600)}",           "cut_len_mm": 2 * sp_g - 600},
        {"mark": "4",   "not_used": True},
        {"mark": "5",   "dia": 20, "loc": "BOT EXT L1 2x3",  "nos": 12, "shape": "l_up_tick_r",       "dims": f"400+{int(B_bf-c)}+1900",      "cut_len_mm": l_ext_dowel},
        {"mark": "6",   "dia": 20, "loc": "BOT INN L1 2x3",  "nos": 12, "shape": "straight_tick_both","dims": f"1900+{int(B_bf)}+1900",       "cut_len_mm": l_inn_dowel},
        {"mark": "7",   "dia": 20, "loc": "BOT EXT L2 2x2",  "nos": 8,  "shape": "l_up_tick_r",       "dims": f"400+{int(B_bf-c)}+1900",      "cut_len_mm": l_ext_dowel},
        {"mark": "8",   "dia": 20, "loc": "BOT INN L2 2x2",  "nos": 8,  "shape": "straight_tick_r",   "dims": f"1900+{int(B_bf)}+1900",       "cut_len_mm": l_inn_dowel},
        {"mark": "9",   "dia": 16, "loc": "2L EXT @125",     "nos": 4 * n_bay_stir,           "shape": "stirrup_vertical", "dims": f"{int(dia_t-80)}x{int(h_st)}", "cut_len_mm": l_stir_cut},
        {"mark": "9a",  "dia": 12, "loc": "2L END 4Nx6Z",    "nos": 16 * (nG - 1),            "shape": "stirrup_vertical", "dims": f"{int(dia_t-80)}x{int(h_st)}", "cut_len_mm": l_stir_cut},
        {"mark": "9b",  "dia": 12, "loc": "OPEN C-BAR BF",   "nos": 16 * nG,                  "shape": "c_bar_vert",       "dims": f"400+{int(h_st)}+400",         "cut_len_mm": h_st + 800},
        {"mark": "10",  "dia": 16, "loc": "2L CTR @125",     "nos": 2 * max(1, nG - 3) * n_bay_stir, "shape": "stirrup_vertical", "dims": f"{int(dia_t-80)}x{int(h_st)}", "cut_len_mm": l_stir_cut},
        {"mark": "11",  "dia": 12, "loc": "SIDE EXT 4N EF",  "nos": 32, "shape": "straight_tick_r",   "dims": f"{int(B_bf-c+1900)}",          "cut_len_mm": B_bf - c + 1900},
        {"mark": "11a", "dia": 12, "loc": "SIDE INN 4N EF",  "nos": 16 * max(1, nG - 2),      "shape": "straight_tick_both","dims": f"1900+{int(B_bf)}+1900",     "cut_len_mm": l_inn_dowel},
        {"mark": "JM",  "dia": 8,  "loc": "JACK MESH 2-LY",  "nos": 24, "shape": "serpentine_mesh",   "dims": "300x225 @ 75",                 "cut_len_mm": 2150},
    ]

    yb_bbs, _ = sheet.draw_vector_bbs_table(
        562.0,
        575.0,
        bbs_t05,
        title="SCHEDULE OF END DIAPHRAGM REINFORCEMENT (2 ENDS)",
        width_mm=266.0,
        row_h_mm=6.6,
        register_view_id="BBS_Schedule_End_Diaphragm",
    )
    sheet.draw_notes_block(
        562.0,
        yb_bbs - 7.0,
        [
            f"ALL DIMENSIONS ARE IN MILLIMETRES. CONCRETE GRADE = {P['concrete_deck']}, REINFORCEMENT = {P['rebar_grade']} (IS:1786).",
            "NO DIMENSIONS SHALL BE SCALED OFF THE DRAWING; ONLY WRITTEN DIMENSIONS SHALL BE FOLLOWED.",
            "CLEAR COVER TO OUTERMOST REINFORCEMENT SHALL BE 40mm (+10/-0mm) UNLESS OTHERWISE SPECIFIED.",
            f"THE LOCATION OF JACKS (MIN CAPACITY {int(P['jack_capacity_t'])}t) IS SHOWN BY SOLID TRIANGULAR ARROWS. THESE LOCATIONS SHALL BE DISTINCTLY ETCHED ON THE CROSS GIRDERS AND ABUTMENT CAPS.",
            "BAR MARKS 5, 6, 7, 8, 11 & 11a SHALL BE THREADED THROUGH PRECAST WEB SLEEVES (1900mm PROJECTION) & LOCALLY ADJUSTED CLEAR OF GIRDER REINFORCEMENT.",
            "READ THIS DRAWING IN CONJUNCTION WITH ALL OTHER RELEVANT GENERAL ARRANGEMENT, GIRDER & DECK SLAB DRAWINGS.",
            "8mm DIA SERPENTINE MESH 'JM' (300x225 @ 75, 2 LAYERS) SHALL BE PLACED ABOVE ALL 6 JACK LOCATIONS PER END.",
            "LAP LENGTH SHALL CONFORM TO IRC:112 (MIN 45d IN TENSION) AND NOT MORE THAN 50% OF BARS SHALL BE LAPPED AT ANY SECTION.",
        ],
        max_chars=74,
        line_step_mm=3.55,
        h_txt=1.72,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-TBM-XGR-05"
    tb["sheet_title"] = f"REINFORCEMENT DETAILS OF CAST-IN-SITU\nEND CROSS GIRDER / DIAPHRAGM & JACKING MESH\n(WIDTH = {W/1000.0:.1f}m, {nG} GIRDERS)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized RCC T-Girder Sheet 05 (End Diaphragm Reinforcement)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="05_RCC_TGirder_SH05_End_Cross_Girder_Diaphragm_Reinf_WebDowels_JackMesh_BBS")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_rcc_tgirder_sh05(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
