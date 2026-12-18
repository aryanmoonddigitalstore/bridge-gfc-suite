# -*- coding: utf-8 -*-
"""Standardized Sheet Template: PSC I-Girder Bridge — Superstructure Sheet 10 (`K-293` / `K-295` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_psc_igirder_sup_sh10_precast_lgirder_reinf_4zone_sections_mesh_m1_bbs.py`
  - Bridge Type : Precast Post-Tensioned PSC I-Girder Bridge (`PSCI`)
  - Sheet Role  : Superstructure Sheet 10 of 10 — Precast Post-Tensioned Longitudinal Girder Untensioned Reinforcement (Pentagonal House-Shaped Bulb Stirrups `j1..j3` Strictly Inside Concrete, Full-Top-Flange-Width Crossed-Leg Shear Loops `e1..e3`, Closed Top-Flange Haunch Cap Ties `d1..d3`, Sloped Haunch End-Block Sec A-A, Clean Right-Side `k1a` Callout, True 10x10 2-Way `675x675` Mesh `m1` @ 1:10 w/ `14000mm` Cut Length, Complete Half-Elevation w/ All Marks + Cuts `A-A..D-D`, Complete Web & Bottom-Flange Plans & 20-Mark Vector BBS)
  - Reference   : `10_RF_DETAILS_OF_L-GIRDER` (`73/73` HD sub-crops audited, `K-299` 1-to-1 upgraded!)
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


def _draw_lgirder_reinf_xsec(
    vp,
    ox: float,
    oy: float,
    *,
    sec_label: str,
    zone_kind: str,  # "end_block" | "taper" | "int_shear" | "midspan"
    gp: dict[str, Any],
    d_gir: float,
) -> None:
    """Draws Precast PSC I-Girder Cross-Section `A-A..D-D` with exact pentagonal `j1..j3` bulb stirrup, full-width crossed `e1..e3` shear loop, closed haunch `d1..d3` cap tie & exact bar counts!"""
    bw = float(gp["web_w"])
    eb_w = float(gp["end_block_w"])
    tf_w, tf_h = float(gp["top_fl_w"]), float(gp["top_fl_h"])
    tf_sp = float(gp.get("top_splay_h", gp["top_haunch_h"]))
    bulb_w, bulb_h = float(gp.get("bulb_w", gp["bot_fl_w"])), float(gp.get("bulb_h", gp["bot_fl_h"]))
    b_sp = float(gp.get("splay_h", gp["bot_haunch_h"]))
    lip = round(0.5 * (tf_w - eb_w) * (tf_sp / max(1.0, 0.5 * (tf_w - bw))), 1)
    c = 40.0
    h_proj = 165.0

    # 1) Exact concrete profile (incl. sloped top haunch lip on End Block Sec A-A so c1 never stacks!)
    if zone_kind == "end_block":
        w_cur = eb_w
        pts = [
            (ox - 0.5 * eb_w, oy), (ox + 0.5 * eb_w, oy),
            (ox + 0.5 * eb_w, oy + d_gir - tf_h - lip), (ox + 0.5 * tf_w, oy + d_gir - tf_h),
            (ox + 0.5 * tf_w, oy + d_gir), (ox - 0.5 * tf_w, oy + d_gir),
            (ox - 0.5 * tf_w, oy + d_gir - tf_h), (ox - 0.5 * eb_w, oy + d_gir - tf_h - lip),
        ]
    else:
        w_cur = 0.5 * (eb_w + bw) if zone_kind == "taper" else bw
        bw_use = min(bulb_w, w_cur)
        pts = [
            (ox - 0.5 * bulb_w, oy), (ox + 0.5 * bulb_w, oy), (ox + 0.5 * bulb_w, oy + bulb_h),
            (ox + 0.5 * bw_use, oy + bulb_h + b_sp), (ox + 0.5 * bw_use, oy + d_gir - tf_h - tf_sp),
            (ox + 0.5 * tf_w, oy + d_gir - tf_h), (ox + 0.5 * tf_w, oy + d_gir),
            (ox - 0.5 * tf_w, oy + d_gir), (ox - 0.5 * tf_w, oy + d_gir - tf_h),
            (ox - 0.5 * bw_use, oy + d_gir - tf_h - tf_sp), (ox - 0.5 * bw_use, oy + bulb_h + b_sp),
            (ox - 0.5 * bulb_w, oy + bulb_h),
        ]
    vp.poly(pts, closed=True, layer="CONC_CUT")

    # Crisp 3mm micro-serrated roughened top flange
    n_wv = 28
    wv_pts = [(ox - 0.5 * tf_w + (k / n_wv) * tf_w, oy + d_gir + (3.5 if k % 2 else 0.0)) for k in range(n_wv + 1)]
    vp.poly(wv_pts, closed=False, layer="CONC_FINE")

    # 2) Main web stirrup (`a3` 4-leg in end_block/taper, `a2` in int_shear, `a1` in midspan) projecting `h_proj` into deck
    w_st = w_cur - 2.0 * c
    vp.rebar_stirrup_135(ox - 0.5 * w_st, oy + c, w_st, d_gir + h_proj - c)
    if zone_kind in ("end_block", "taper"):
        vp.rebar_stirrup_135(ox - 0.22 * w_st, oy + c, 0.44 * w_st, d_gir + h_proj - c)

    # 3) FULL-TOP-FLANGE-WIDTH (`tf_w - 2c`) closed pentagonal crossed-leg shear loop (`e1/e2/e3`) enclosing `c1` + 150mm downward web legs!
    x_e = 0.5 * tf_w - c - 12.0
    x_ew = min(0.5 * w_st - 12.0, 95.0)
    y_e_top = oy + d_gir + h_proj + 25.0
    y_e_fl = oy + d_gir - tf_h + c
    y_e_cr = oy + d_gir - tf_h - tf_sp - 10.0
    vp.rebar_poly([
        (ox - x_ew, y_e_cr - 150.0), (ox - x_ew, y_e_cr), (ox + x_e, y_e_fl),
        (ox + x_e, y_e_top), (ox - x_e, y_e_top), (ox - x_e, y_e_fl),
        (ox + x_ew, y_e_cr), (ox + x_ew, y_e_cr - 150.0),
    ], layer="REBAR_STIR")

    # 4) CLOSED top-flange haunch cap tie (`d1/d2/d3`) following top + sides + sloped underside haunches + inward web hooks!
    y_d_top = oy + d_gir - c
    y_d_side = oy + d_gir - tf_h + c - 8.0
    y_d_web = oy + d_gir - tf_h - tf_sp + c
    vp.rebar_poly([
        (ox - x_ew + 25.0, y_d_web - 40.0), (ox - x_ew, y_d_web),
        (ox - 0.5 * tf_w + c, y_d_side), (ox - 0.5 * tf_w + c, y_d_top),
        (ox + 0.5 * tf_w - c, y_d_top), (ox + 0.5 * tf_w - c, y_d_side),
        (ox + x_ew, y_d_web), (ox + x_ew - 25.0, y_d_web - 40.0),
    ], layer="REBAR_STIR")

    # Exact bar counts: `b1 = 10` top dots, `c1 = 2x5` haunch dots (cleanly below flange & inside `e` loop!)
    b1_pts = vp.rebar_dot_row(ox - 0.5 * tf_w + c + 24.0, oy + d_gir - c - 18.0, ox + 0.5 * tf_w - c - 24.0, oy + d_gir - c - 18.0, 10, 12.0)
    if zone_kind == "end_block":
        c1_l = vp.rebar_dot_row(ox - 0.5 * eb_w + c + 20.0, oy + d_gir - tf_h - 45.0, ox - 0.25 * eb_w, oy + d_gir - tf_h - 45.0, 5, 10.0)
        c1_r = vp.rebar_dot_row(ox + 0.25 * eb_w, oy + d_gir - tf_h - 45.0, ox + 0.5 * eb_w - c - 20.0, oy + d_gir - tf_h - 45.0, 5, 10.0)
    else:
        c1_l = vp.rebar_dot_row(ox - 0.5 * tf_w + c + 36.0, oy + d_gir - tf_h + c + 12.0, ox - 0.5 * w_st - 14.0, oy + d_gir - tf_h - 0.72 * tf_sp, 5, 10.0)
        c1_r = vp.rebar_dot_row(ox + 0.5 * w_st + 14.0, oy + d_gir - tf_h - 0.72 * tf_sp, ox + 0.5 * tf_w - c - 36.0, oy + d_gir - tf_h + c + 12.0, 5, 10.0)

    # 5) CRITICAL FIX: PENTAGONAL HOUSE-SHAPED CLOSED BULB CONFINING STIRRUP (`j1/j2/j3`) — ZERO PROTRUSION OUTSIDE CONCRETE!
    if zone_kind != "end_block":
        x_b_out = 0.5 * bulb_w - c
        x_b_w = min(0.5 * w_st - 12.0, 95.0)
        y_b_top = oy + bulb_h - 14.0
        y_b_cr = oy + bulb_h + b_sp + 15.0
        vp.rebar_poly([
            (ox - x_b_w, y_b_cr + 150.0), (ox - x_b_w, y_b_cr),
            (ox + x_b_out, y_b_top), (ox + x_b_out, oy + c),
            (ox - x_b_out, oy + c), (ox - x_b_out, y_b_top),
            (ox + x_b_w, y_b_cr), (ox + x_b_w, y_b_cr + 150.0),
        ], layer="REBAR_STIR")

    # 6) Exact bottom bar counts: `g1 = 6` soffit dots, `k1a/k1 = 6/face` (along vertical bulb + sloped haunch strictly INSIDE `j` stirrup!)
    bw_bot = eb_w if zone_kind == "end_block" else bulb_w
    g1_pts = vp.rebar_dot_row(ox - 0.5 * bw_bot + c + 26.0, oy + c + 20.0, ox + 0.5 * bw_bot - c - 26.0, oy + c + 20.0, 6, 16.0)
    k_r_pts: list[tuple[float, float]] = []
    for sgn_k in (-1.0, 1.0):
        # 3 dots on vertical bulb face + 3 dots stepping inward along sloped bulb haunch (6/face!)
        for yk in (oy + 95.0, oy + 155.0, oy + 215.0):
            px_k = ox + sgn_k * (0.5 * bw_bot - c - 18.0)
            vp.rebar_dot(px_k, yk, 10.0)
            if sgn_k > 0:
                k_r_pts.append((px_k, yk))
        for f_k in (0.25, 0.55, 0.85):
            px_k = ox + sgn_k * ((0.5 * bw_bot - c - 18.0) * (1.0 - f_k) + (0.5 * w_st - 18.0) * f_k)
            py_k = oy + bulb_h + f_k * (b_sp - 20.0)
            vp.rebar_dot(px_k, py_k, 10.0)
            if sgn_k > 0:
                k_r_pts.append((px_k, py_k))

    # 7) Exact web skin bars: `h1/i1 = 12/face` (4 columns in end_block & taper, 2 columns in int_shear & midspan!) + PT ducts
    vp.rebar_dot_row(ox - 0.5 * w_st + 18.0, oy + bulb_h + b_sp + 70.0, ox - 0.5 * w_st + 18.0, oy + d_gir - tf_h - tf_sp - 70.0, 12, 12.0)
    i_r = vp.rebar_dot_row(ox + 0.5 * w_st - 18.0, oy + bulb_h + b_sp + 70.0, ox + 0.5 * w_st - 18.0, oy + d_gir - tf_h - tf_sp - 70.0, 12, 12.0)
    if zone_kind in ("end_block", "taper"):
        vp.rebar_dot_row(ox - 0.22 * w_st + 16.0, oy + bulb_h + b_sp + 90.0, ox - 0.22 * w_st + 16.0, oy + d_gir - tf_h - tf_sp - 90.0, 12, 10.0)
        vp.rebar_dot_row(ox + 0.22 * w_st - 16.0, oy + bulb_h + b_sp + 90.0, ox + 0.22 * w_st - 16.0, oy + d_gir - tf_h - tf_sp - 90.0, 12, 10.0)
    if zone_kind == "end_block":
        for cy_d in (250.0, 1050.0, 1400.0, 1750.0, 2100.0):
            if cy_d < d_gir - 220.0:
                if cy_d == 250.0:
                    vp.circle(ox - 200.0, oy + cy_d, 45.0, layer="PT_CABLE")
                    vp.circle(ox + 200.0, oy + cy_d, 45.0, layer="PT_CABLE")
                else:
                    vp.circle(ox, oy + cy_d, 45.0, layer="PT_CABLE")
    else:
        vp.circle(ox - 200.0, oy + 140.0, 42.0, layer="PT_CABLE")
        vp.circle(ox + 200.0, oy + 140.0, 42.0, layer="PT_CABLE")
        for cy_d in (140.0, 340.0, 540.0, 740.0):
            vp.circle(ox, oy + cy_d, 42.0, layer="PT_CABLE")

    # 8) Clean Callouts (ALL marks incl. stirrups `a3/a2/a1` & right-side `k1a` — ZERO crossing slashes!)
    if zone_kind == "end_block":
        vp.bar_callout(b1_pts[-1][0], b1_pts[-1][1], ox + 0.5 * tf_w + 220.0, oy + d_gir + 120.0, "b1", "10-12 TOP", side="R", h_paper=1.68)
        vp.bar_callout(ox - x_e, y_e_top, ox - 0.5 * tf_w - 220.0, oy + d_gir + 230.0, "e3", "12@100 LOOP", side="L", h_paper=1.68)
        vp.bar_callout(ox - 0.5 * tf_w + c, y_d_side, ox - 0.5 * tf_w - 220.0, oy + d_gir - 120.0, "d3", "10@100 TIE", side="L", h_paper=1.68)
        vp.bar_callout(ox - 0.5 * w_st, oy + 0.65 * d_gir, ox - 0.5 * eb_w - 240.0, oy + 0.65 * d_gir, "a3", "4L-12@100", side="L", h_paper=1.68)
        vp.bar_callout(i_r[5][0], i_r[5][1], ox + 0.5 * eb_w + 240.0, oy + 0.55 * d_gir, "h1", "2x12-12 SKIN", side="R", h_paper=1.68)
    elif zone_kind == "taper":
        vp.bar_callout(c1_r[2][0], c1_r[2][1], ox + 0.5 * tf_w + 220.0, oy + d_gir - 200.0, "c1", "2x5-10 HAUNCH", side="R", h_paper=1.68)
        vp.bar_callout(ox - 0.5 * w_st, oy + 0.55 * d_gir, ox - 0.5 * bulb_w - 230.0, oy + 0.55 * d_gir, "a3", "4L-12@100", side="L", h_paper=1.68)
        vp.bar_callout(ox + 0.5 * bulb_w - c, oy + 0.72 * bulb_h, ox + 0.5 * bulb_w + 230.0, oy + 0.72 * bulb_h + 180.0, "j3", "10@100 BULB", side="R", h_paper=1.68)
        # FIXED: `k1a` cleanly on RIGHT side targeting `k_r_pts[1]` (ZERO slash across ducts/stirrups!)
        vp.bar_callout(k_r_pts[1][0], k_r_pts[1][1], ox + 0.5 * bulb_w + 230.0, oy + 140.0, "k1a", "2x6-10 B/F", side="R", h_paper=1.68)
    elif zone_kind == "int_shear":
        vp.bar_callout(ox + x_e, y_e_top, ox + 0.5 * tf_w + 200.0, oy + d_gir + 220.0, "e2", "12@150 LOOP", side="R", h_paper=1.68)
        vp.bar_callout(ox - 0.5 * tf_w + c, y_d_side, ox - 0.5 * tf_w - 220.0, oy + d_gir - 120.0, "d2", "10@150 TIE", side="L", h_paper=1.68)
        vp.bar_callout(ox - 0.5 * w_st, oy + 0.55 * d_gir, ox - 0.5 * bulb_w - 230.0, oy + 0.55 * d_gir, "a2", "2L-12@100", side="L", h_paper=1.68)
        vp.bar_callout(ox + 0.5 * bulb_w - c, oy + 0.72 * bulb_h, ox + 0.5 * bulb_w + 230.0, oy + 0.72 * bulb_h, "j2", "10@150 BULB", side="R", h_paper=1.68)
    elif zone_kind == "midspan":
        vp.bar_callout(ox + x_e, y_e_top, ox + 0.5 * tf_w + 200.0, oy + d_gir + 220.0, "e1", "12@200 LOOP", side="R", h_paper=1.68)
        vp.bar_callout(ox - 0.5 * tf_w + c, y_d_side, ox - 0.5 * tf_w - 220.0, oy + d_gir - 120.0, "d1", "10@200 TIE", side="L", h_paper=1.68)
        vp.bar_callout(ox - 0.5 * w_st, oy + 0.55 * d_gir, ox - 0.5 * bulb_w - 230.0, oy + 0.55 * d_gir, "a1", "2L-12@150", side="L", h_paper=1.68)
        vp.bar_callout(i_r[5][0], i_r[5][1], ox + 0.5 * bw + 360.0, oy + 0.52 * d_gir, "i1", "2x12-10 WEB", side="R", h_paper=1.68)
        vp.bar_callout(ox + 0.5 * bulb_w - c, oy + 0.72 * bulb_h, ox + 0.5 * bulb_w + 230.0, oy + 0.72 * bulb_h + 150.0, "j1", "10@200 BULB", side="R", h_paper=1.68)
        vp.bar_callout(g1_pts[2][0], g1_pts[2][1], ox - 0.5 * bulb_w - 220.0, oy - 160.0, "g1", "6-16 SOFFIT", side="L", h_paper=1.68)
        vp.bar_callout(k_r_pts[1][0], k_r_pts[1][1], ox + 0.5 * bulb_w + 230.0, oy - 140.0, "k1", "2x6-10 MID", side="R", h_paper=1.68)

    vp.view_title(ox, oy - 480.0, sec_label, "(SCALE 1:28)", title_h_paper=2.20)


def build_psc_igirder_sup_sh10(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "10_PSC_IGirder_SUP_SH10_Precast_LGirder_Reinf_4Zone_Sections_MeshM1_BBS",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized PSC I-Girder Superstructure Sheet 10 (Precast Longitudinal Girder 20-Mark Reinforcement)."""
    P = _deep_merge(DEFAULT_PARAMS, params)
    spans = [float(s) for s in (P.get("spans_exp_mm") or [45000.0])]
    L_exp = spans[0]
    ej_gap = float(P.get("ej_gap_mm", 40.0))
    L_gir = L_exp - ej_gap - 500.0  # 44500 mm precast girder length (250mm setback each end)
    L_half = 0.5 * L_gir
    nG = max(2, int(P["n_girders"]))
    d_gir = float(P["d_girder_mm"])
    ds = float(P["deck_slab_mm"])
    gp = P["girder_profile"]
    L_eb = float(gp["end_block_len"])
    L_tp = float(gp["flare_len"])
    L_is = 1000.0
    L_md = max(2000.0, L_half - L_eb - L_tp - L_is)
    bw = float(gp["web_w"])
    eb_w = float(gp["end_block_w"])
    bulb_w, bulb_h = float(gp.get("bulb_w", gp["bot_fl_w"])), float(gp.get("bulb_h", gp["bot_fl_h"]))
    tf_w, tf_h = float(gp["top_fl_w"]), float(gp["top_fl_h"])
    e_brg = 500.0  # from girder end face!
    c = 40.0
    h_proj = 165.0

    sheet = ConsultantSheet(sheet_id="PSC_IGIRDER_SUP_SH10", paper="A1", base_scale=75.0)

    # =========================================================================
    # VIEW 1: HALF ELEVATION (ALL Marks, Cuts A-A..D-D, Deck + [X] EJ, Cross-Girder Dowels, Mesh 'm1', CL Sym Twin-Flag!)
    # =========================================================================
    sc_el = max(72.0, L_half / 286.0)
    v_el = sheet.add_viewport(
        "Half_Elevation_Precast_LGirder_Reinforcement",
        origin_paper_mm=(42.0, 488.0),
        view_scale=sc_el,
        crop_box_paper_mm=(12.0, 396.0, 552.0, 582.0),
    )
    # Girder + Deck Slab + [X] EJ block + End & Int Cross-Girder dowel boxes + Taper splay diagonals!
    v_el.poly([(0.0, 0.0), (L_half, 0.0), (L_half, d_gir), (0.0, d_gir)], closed=False, layer="CONC_CUT")
    v_el.seg(0.0, 0.0, 0.0, d_gir, layer="CONC_CUT")
    v_el.rect(-230.0, d_gir, L_half + 230.0, ds, layer="CONC_HIDDEN")
    v_el.rect(-230.0, d_gir + ds - 200.0, 200.0, 200.0, layer="CONC_EDGE")
    v_el.seg(-230.0, d_gir + ds - 200.0, -30.0, d_gir + ds, layer="CONC_FINE")
    v_el.seg(-230.0, d_gir + ds, -30.0, d_gir + ds - 200.0, layer="CONC_FINE")
    v_el.rect(e_brg - 200.0, bulb_h, 400.0, d_gir - bulb_h, layer="CONC_HIDDEN")
    v_el.rect(L_half - 150.0, bulb_h, 150.0, d_gir - bulb_h, layer="CONC_HIDDEN")
    v_el.seg(L_eb, 0.0, L_eb, d_gir - tf_h, layer="CONC_EDGE")
    v_el.seg(L_eb, d_gir - tf_h, L_eb + L_tp, d_gir - tf_h - 100.0, layer="CONC_FINE")
    v_el.seg(L_eb, bulb_h, L_eb + L_tp, bulb_h + 200.0, layer="CONC_FINE")
    v_el.seg(L_eb + L_tp, bulb_h, L_eb + L_tp, d_gir - tf_h, layer="CONC_EDGE")
    v_el.seg(0.0, d_gir - tf_h, L_half, d_gir - tf_h, layer="CONC_FINE")
    v_el.seg(L_eb, bulb_h, L_half, bulb_h, layer="CONC_FINE")
    # 2-Layer bearing mesh `m1` directly above bearing!
    v_el.rect(e_brg - 337.5, 45.0, 675.0, 120.0, layer="REBAR_STIR")
    v_el.leader(e_brg, 110.0, e_brg + 1650.0, -520.0, ["MESH 'm1' (2-LYR)"], side="R")

    # Centerlines (CL BRG strictly clear of bottom `1500`/zone dims!) + CL OF SYMMETRY twin-flag
    v_el.centerline(e_brg, -180.0, e_brg, d_gir + 720.0)
    v_el.text(e_brg, d_gir + 780.0, "CL BRG", h_paper=1.65, align="BC")
    v_el.centerline(L_half, -550.0, L_half, d_gir + 950.0)
    v_el.seg(L_half - 180.0, d_gir + 840.0, L_half + 180.0, d_gir + 840.0, layer="CONC_CUT")
    v_el.seg(L_half - 180.0, d_gir + 700.0, L_half + 180.0, d_gir + 700.0, layer="CONC_CUT")
    v_el.text(L_half, d_gir + 1020.0, "CL OF SYMMETRY", h_paper=1.75, layer="TEXT_BOLD", align="BC")

    # Longitudinal bars + 3 Stirrup/Shear-Loop/Bulb-Stirrup Zone Range Arrows + 4 Section Cut Arrows A-A..D-D!
    v_el.rebar_poly([(c, d_gir - c), (L_half, d_gir - c)])  # b1
    v_el.rebar_poly([(c, d_gir - tf_h - 45.0), (L_half, d_gir - tf_h - 45.0)], dashed=True)  # c1
    v_el.rebar_poly([(c, c + 40.0), (L_half, c + 40.0)])  # g1
    v_el.rebar_poly([(c, 0.62 * d_gir), (L_eb + L_tp + 600.0, 0.62 * d_gir)], end_slash_45=True)  # h1
    v_el.rebar_poly([(c, 0.48 * d_gir), (L_half, 0.48 * d_gir)], dashed=True)  # i1
    v_el.rebar_poly([(c, 165.0), (L_eb + L_tp + 600.0, 165.0)], end_slash_45=True)  # k1a
    v_el.rebar_poly([(L_eb + L_tp - 600.0, 225.0), (L_half, 225.0)], start_slash_45=True)  # k1

    z1_x1, z1_x2 = 80.0, L_eb + L_tp
    z2_x1, z2_x2 = z1_x2, z1_x2 + L_is
    z3_x1, z3_x2 = z2_x2, L_half
    for xm in (0.5 * (z1_x1 + z1_x2), 0.5 * (z2_x1 + z2_x2), 0.5 * (z3_x1 + z3_x2)):
        v_el.rebar_poly([(xm, c), (xm, d_gir + h_proj)], layer="REBAR_STIR")

    v_el.range_arrow((z1_x1, 0.30 * d_gir), (z1_x2, 0.30 * d_gir), cross_pt=(0.5 * (z1_x1 + z1_x2), 0.30 * d_gir), mark="a3", desc="(a3)+(d3)+(e3)", elbow_pt=(0.5 * (z1_x1 + z1_x2), d_gir + 1150.0), side="R")
    v_el.range_arrow((z2_x1, 0.30 * d_gir), (z2_x2, 0.30 * d_gir), cross_pt=(0.5 * (z2_x1 + z2_x2), 0.30 * d_gir), mark="a2", desc="(a2)+(d2)+(e2)", elbow_pt=(z2_x2 + 650.0, d_gir + 1550.0), side="R")
    v_el.range_arrow((z3_x1, 0.30 * d_gir), (z3_x2, 0.30 * d_gir), cross_pt=(0.5 * (z3_x1 + z3_x2), 0.30 * d_gir), mark="a1", desc="(a1)+(d1)+(e1)", elbow_pt=(0.5 * (z3_x1 + z3_x2), d_gir + 720.0), side="R")
    # Bulb stirrup zone range arrows (`j3` taper-only, `j2`, `j1`) along bottom bulb
    v_el.range_arrow((L_eb, 115.0), (L_eb + L_tp, 115.0), cross_pt=(L_eb + 0.5 * L_tp, 115.0), mark="j3", elbow_pt=(L_eb + 0.5 * L_tp, -450.0), side="L")
    v_el.range_arrow((z2_x1, 115.0), (z2_x2, 115.0), cross_pt=(0.5 * (z2_x1 + z2_x2), 115.0), mark="j2", elbow_pt=(z2_x2 + 200.0, -450.0), side="R")
    v_el.range_arrow((z3_x1, 115.0), (z3_x2, 115.0), cross_pt=(0.5 * (z3_x1 + z3_x2), 115.0), mark="j1", elbow_pt=(0.65 * L_half, -450.0), side="R")
    # Section cut flags A-A..D-D
    for xc_s, lbl_s in ((1250.0, "A"), (L_eb + 0.5 * L_tp, "B"), (L_eb + L_tp + 0.5 * L_is, "C"), (0.76 * L_half, "D")):
        v_el.section_cut_arrow(xc_s, d_gir + 520.0, lbl_s, dir_dx=1.0, dir_dy=0.0)
        v_el.section_cut_arrow(xc_s, -260.0, lbl_s, dir_dx=1.0, dir_dy=0.0)

    v_el.dim_h(0.0, L_eb, -880.0, 0.0)
    v_el.dim_h(L_eb, L_eb + L_tp, -880.0, 0.0)
    v_el.dim_h(L_eb + L_tp, L_eb + L_tp + L_is, -880.0, 0.0)
    v_el.dim_h(L_eb + L_tp + L_is, L_half, -880.0, 0.0)
    v_el.dim_h(0.0, L_half, -1350.0, 0.0)
    v_el.view_title(0.5 * L_half, -1920.0, "HALF ELEVATION OF PRECAST L-GIRDER REINFORCEMENT", f"(SCALE 1:{int(round(sc_el))})", title_h_paper=2.40)

    # =========================================================================
    # VIEW 2: COMPLETE HALF WEB PLAN (Both Faces `h1/i1` + XG Stubs) & BOTTOM FLANGE PLAN (Both Faces `k1a/k1`, `g1`, `j1..j3`)
    # =========================================================================
    v_pl = sheet.add_viewport(
        "Half_Web_And_Bottom_Flange_Plans",
        origin_paper_mm=(42.0, 344.0),
        view_scale=sc_el,
        crop_box_paper_mm=(12.0, 228.0, 552.0, 392.0),
    )
    # 2A. HALF WEB PLAN
    web_pl = [
        (0.0, -0.5 * eb_w), (L_eb, -0.5 * eb_w), (L_eb + L_tp, -0.5 * bw), (L_half, -0.5 * bw),
        (L_half, 0.5 * bw), (L_eb + L_tp, 0.5 * bw), (L_eb, 0.5 * eb_w), (0.0, 0.5 * eb_w),
    ]
    v_pl.poly(web_pl, closed=True, layer="CONC_CUT")
    # End & Int Cross-Girder plan stubs + CL of Symmetry twin-flag
    for sgn in (-1.0, 1.0):
        v_pl.rect(e_brg - 200.0, sgn * 0.5 * eb_w if sgn > 0 else -0.5 * eb_w - 350.0, 400.0, 350.0, layer="CONC_HIDDEN")
        v_pl.rect(L_half - 150.0, sgn * 0.5 * bw if sgn > 0 else -0.5 * bw - 350.0, 150.0, 350.0, layer="CONC_HIDDEN")
        # h1 w/ 90-deg left hook + 45-deg right cranked tail + BOTH symmetric faces of i1!
        v_pl.rebar_poly([(c + 120.0, sgn * (0.5 * eb_w - c - 100.0)), (c, sgn * (0.5 * eb_w - c)), (L_eb, sgn * (0.5 * eb_w - c)), (L_eb + L_tp, sgn * (0.5 * bw - c)), (L_eb + L_tp + 600.0, sgn * (0.5 * bw - c))], end_slash_45=True)
        v_pl.rebar_poly([(c, sgn * (0.5 * bw - c - 26.0)), (L_half, sgn * (0.5 * bw - c - 26.0))], dashed=True)
    v_pl.centerline(L_half, -0.5 * eb_w - 420.0, L_half, 0.5 * eb_w + 550.0)
    v_pl.bar_callout(L_eb + 400.0, 0.5 * eb_w - c - 80.0, L_eb + 850.0, 0.5 * eb_w + 460.0, "h1", "END SKIN", side="R", h_paper=1.6)
    v_pl.bar_callout(0.65 * L_half, 0.5 * bw - c - 26.0, 0.68 * L_half, 0.5 * eb_w + 460.0, "i1", "WEB SKIN (B/F)", side="R", h_paper=1.6)
    v_pl.dim_h(0.0, L_eb, -0.5 * eb_w - 360.0, -0.5 * eb_w)
    v_pl.dim_h(L_eb, L_eb + L_tp, -0.5 * eb_w - 360.0, -0.5 * eb_w)
    v_pl.dim_h(L_eb + L_tp, L_eb + L_tp + 600.0, -0.5 * eb_w - 360.0, -0.5 * bw)
    v_pl.view_title(0.5 * L_half, -0.5 * eb_w - 920.0, "HALF PLAN OF WEB REINFORCEMENT", f"(SCALE 1:{int(round(sc_el))} - DOWELS REFER AIC-PSC-SUP-08 & 09)", title_h_paper=2.0)

    # 2B. HALF BOTTOM FLANGE PLAN (BOTH `+y` & `-y` faces of `k1a/k1`, center `g1`, `600|600` overlap, hidden web taper, mandatory subtitle!)
    dy_bf = -2780.0
    bf_pl = [
        (0.0, dy_bf - 0.5 * eb_w), (L_eb, dy_bf - 0.5 * eb_w), (L_eb + L_tp, dy_bf - 0.5 * bulb_w), (L_half, dy_bf - 0.5 * bulb_w),
        (L_half, dy_bf + 0.5 * bulb_w), (L_eb + L_tp, dy_bf + 0.5 * bulb_w), (L_eb, dy_bf + 0.5 * eb_w), (0.0, dy_bf + 0.5 * eb_w),
    ]
    v_pl.poly(bf_pl, closed=True, layer="CONC_CUT")
    for sgn in (-1.0, 1.0):
        v_pl.poly([(L_eb, dy_bf + sgn * 0.5 * eb_w), (L_eb + L_tp, dy_bf + sgn * 0.5 * bw), (L_half, dy_bf + sgn * 0.5 * bw)], closed=False, layer="CONC_HIDDEN")
        v_pl.rebar_poly([(c, dy_bf + sgn * (0.5 * eb_w - c)), (L_eb + L_tp + 600.0, dy_bf + sgn * (0.5 * bulb_w - c))], end_slash_45=True)
        v_pl.rebar_poly([(L_eb + L_tp - 600.0, dy_bf + sgn * (0.5 * bulb_w - c - 36.0)), (L_half, dy_bf + sgn * (0.5 * bulb_w - c - 36.0))], start_slash_45=True)
    v_pl.rebar_poly([(c, dy_bf), (L_half, dy_bf)])  # center g1 soffit bars
    v_pl.dim_h(L_eb + L_tp - 600.0, L_eb + L_tp, dy_bf + 0.5 * eb_w + 350.0, dy_bf + 0.5 * bulb_w)
    v_pl.dim_h(L_eb + L_tp, L_eb + L_tp + 600.0, dy_bf + 0.5 * eb_w + 350.0, dy_bf + 0.5 * bulb_w)
    v_pl.rect(e_brg - 337.5, dy_bf - 337.5, 675.0, 675.0, layer="REBAR_STIR")
    v_pl.bar_callout(L_eb + 400.0, dy_bf + 0.5 * eb_w - c, L_eb - 200.0, dy_bf + 0.5 * eb_w + 560.0, "k1a", "END BULB", side="L", h_paper=1.6)
    v_pl.bar_callout(0.65 * L_half, dy_bf + 0.5 * bulb_w - c - 36.0, 0.68 * L_half, dy_bf + 0.5 * eb_w + 520.0, "k1", "MID BULB", side="R", h_paper=1.6)
    v_pl.bar_callout(0.50 * L_half, dy_bf, 0.52 * L_half, dy_bf - 0.5 * eb_w - 420.0, "g1", "6-16 SOFFIT", side="R", h_paper=1.6)
    v_pl.view_title(0.5 * L_half, dy_bf - 0.5 * eb_w - 920.0, "HALF PLAN OF BOTTOM FLANGE REINFORCEMENT", "(BAR MARK (a1), (a2) & (a3) NOT SHOWN FOR CLARITY)", title_h_paper=2.0)

    # =========================================================================
    # VIEW 3: 4 CROSS-SECTIONS `A-A..D-D` (1:28) + TRUE `10x10` 2-WAY MESH `'m1'` (675x675 @ 75, 1:10!)
    # =========================================================================
    v_sc = sheet.add_viewport(
        "Sections_AA_BB_CC_DD",
        origin_paper_mm=(52.0, 82.0),
        view_scale=28.0,
        crop_box_paper_mm=(12.0, 45.0, 452.0, 226.0),
    )
    _draw_lgirder_reinf_xsec(v_sc, 550.0, 0.0, sec_label="SEC A-A (END BLOCK)", zone_kind="end_block", gp=gp, d_gir=d_gir)
    _draw_lgirder_reinf_xsec(v_sc, 3550.0, 0.0, sec_label="SEC B-B (TAPER)", zone_kind="taper", gp=gp, d_gir=d_gir)
    _draw_lgirder_reinf_xsec(v_sc, 6550.0, 0.0, sec_label="SEC C-C (INT SHEAR)", zone_kind="int_shear", gp=gp, d_gir=d_gir)
    _draw_lgirder_reinf_xsec(v_sc, 9550.0, 0.0, sec_label="SEC D-D (MID-SPAN)", zone_kind="midspan", gp=gp, d_gir=d_gir)

    # TRUE `10x10` Serpentine Wires (`9x9` cells @ `75 c/c` = `675x675` OUTER-TO-OUTER, NO fake box, `SCALE 1:10`!)
    v_m1 = sheet.add_viewport(
        "Enlarged_Bearing_Serpentine_Mesh_m1",
        origin_paper_mm=(472.0, 108.0),
        view_scale=10.0,
        crop_box_paper_mm=(454.0, 45.0, 558.0, 226.0),
    )
    v_m1.serpentine_mesh(0.0, 0.0, 675.0, 675.0, pitch=75.0, edge=0.0, two_way=True)
    v_m1.dim_h(0.0, 75.0, 760.0, 675.0, suffix="(TYP.)")
    v_m1.dim_h(0.0, 675.0, 860.0, 675.0)
    v_m1.dim_v(-95.0, 0.0, 75.0, 0.0)
    v_m1.dim_v(-175.0, 0.0, 675.0, 0.0)
    v_m1.bar_callout(675.0, 337.5, 745.0, 580.0, "m1", "8@75 (2-LY)", side="R", h_paper=1.65)
    v_m1.view_title(337.5, -185.0, "DETAIL OF 8 DIA MESH 'm1'", "(OVER BEARING - 2 LAYERS - SCALE 1:10)", title_h_paper=1.95)

    # =========================================================================
    # VIEW 4: COMPLETE 20-MARK VECTOR BBS (True Shapes + `m1 = 14000mm` 2-Way!) + FULL IRC:112 NOTES (Right Tower)
    # =========================================================================
    n_a3 = 2 * int(math.ceil((L_eb + L_tp) / 100.0))
    n_a2 = 2 * int(math.ceil(L_is / 100.0))
    n_a1 = 2 * int(math.ceil(L_md / 150.0))
    n_j3 = 2 * int(math.ceil(L_tp / 100.0))

    bbs_sup10 = [
        {"mark": "a1",  "dia": 12, "loc": "2L MID @150",   "nos": n_a1, "shape": "closed_stirrup_135", "dims": f"{int(bw-80)}x{int(d_gir+h_proj-40)}", "cut_len_mm": 2 * (bw + d_gir + h_proj) - 100},
        {"mark": "a2",  "dia": 12, "loc": "2L INT @100",   "nos": n_a2, "shape": "closed_stirrup_135", "dims": f"{int(bw-80)}x{int(d_gir+h_proj-40)}", "cut_len_mm": 2 * (bw + d_gir + h_proj) - 100},
        {"mark": "a3",  "dia": 12, "loc": "4L END @100",   "nos": n_a3, "shape": "stirrup_4leg",       "dims": f"VARYx{int(d_gir+h_proj-40)}", "cut_len_mm": 4 * (d_gir + h_proj) + 3 * eb_w},
        {"mark": "b1",  "dia": 12, "loc": "TOP FLG 10N",   "nos": 10,   "shape": "straight",           "dims": f"{int(L_gir-80)} (LAPPED)", "cut_len_mm": L_gir + 1200},
        {"mark": "c1",  "dia": 10, "loc": "HAUNCH 2x5N",   "nos": 10,   "shape": "straight",           "dims": f"{int(L_gir-80)} (LAPPED)", "cut_len_mm": L_gir + 1000},
        {"mark": "d1",  "dia": 10, "loc": "CAP TIE @200",  "nos": int(2 * L_md / 200), "shape": "haunch_cap_tie", "dims": f"CLOSED HAUNCH {int(tf_w-80)}", "cut_len_mm": tf_w + 760},
        {"mark": "d2",  "dia": 10, "loc": "CAP TIE @150",  "nos": int(2 * L_is / 150) + 2, "shape": "haunch_cap_tie", "dims": f"CLOSED HAUNCH {int(tf_w-80)}", "cut_len_mm": tf_w + 760},
        {"mark": "d3",  "dia": 10, "loc": "CAP TIE @100",  "nos": n_a3, "shape": "haunch_cap_tie",     "dims": f"CLOSED HAUNCH {int(tf_w-80)}", "cut_len_mm": tf_w + 760},
        {"mark": "e1",  "dia": 12, "loc": "SHEAR LP @200", "nos": int(2 * L_md / 200), "shape": "crossed_shear_loop", "dims": f"FULL-W {int(tf_w-80)} X-LEG", "cut_len_mm": 2250},
        {"mark": "e2",  "dia": 12, "loc": "SHEAR LP @150", "nos": int(2 * L_is / 150) + 2, "shape": "crossed_shear_loop", "dims": f"FULL-W {int(tf_w-80)} X-LEG", "cut_len_mm": 2250},
        {"mark": "e3",  "dia": 12, "loc": "SHEAR LP @100", "nos": n_a3, "shape": "crossed_shear_loop", "dims": f"FULL-W {int(tf_w-80)} X-LEG", "cut_len_mm": 2250},
        {"mark": "g1",  "dia": 16, "loc": "SOFFIT 6 NOS",  "nos": 6,    "shape": "straight",           "dims": f"{int(L_gir-80)} (LAPPED)", "cut_len_mm": L_gir + 1600},
        {"mark": "h1",  "dia": 12, "loc": "END SKIN 2x12", "nos": 48,   "shape": "cranked",            "dims": f"120+{int(L_eb+L_tp+600)}", "cut_len_mm": L_eb + L_tp + 740},
        {"mark": "i1",  "dia": 10, "loc": "WEB SKIN 2x12", "nos": 24,   "shape": "straight",           "dims": f"{int(L_gir-80)} (LAPPED)", "cut_len_mm": L_gir + 1200},
        {"mark": "j1",  "dia": 10, "loc": "BULB ALT a1",   "nos": int(2 * L_md / 200), "shape": "pentagonal_bulb_stirrup", "dims": f"HOUSE {int(bulb_w-80)} X-LEG", "cut_len_mm": 2180},
        {"mark": "j2",  "dia": 10, "loc": "BULB ALT a2",   "nos": int(2 * L_is / 150) + 2, "shape": "pentagonal_bulb_stirrup", "dims": f"HOUSE {int(bulb_w-80)} X-LEG", "cut_len_mm": 2180},
        {"mark": "j3",  "dia": 10, "loc": "BULB ALT a3",   "nos": n_j3, "shape": "pentagonal_bulb_stirrup", "dims": f"HOUSE {int(bulb_w-80)} X-LEG", "cut_len_mm": 2180},
        {"mark": "k1",  "dia": 10, "loc": "BULB MID 2x6",  "nos": 12,   "shape": "straight",           "dims": f"{int(2*(L_md+L_is+600))}", "cut_len_mm": 2 * (L_md + L_is + 600)},
        {"mark": "k1a", "dia": 10, "loc": "BULB END 2x6",  "nos": 24,   "shape": "cranked",            "dims": f"{int(L_eb+L_tp+600)}", "cut_len_mm": L_eb + L_tp + 620},
        {"mark": "m1",  "dia": 8,  "loc": "BRG MESH 2-LY", "nos": 4,    "shape": "serpentine_mesh",    "dims": "675x675 @ 75 (10x10 2W)", "cut_len_mm": 14000},
    ]

    yb_bbs, _ = sheet.draw_vector_bbs_table(
        564.0,
        575.0,
        bbs_sup10,
        title=f"SCHEDULE OF PRECAST L-GIRDER REINF. (PER 1 OF {nG} GIRDERS)",
        width_mm=263.0,
        row_h_mm=6.15,
        register_view_id="BBS_Schedule_Precast_LGirder",
    )

    sheet.draw_notes_block(
        564.0,
        yb_bbs - 7.0,
        [
            "ALL DIMENSIONS ARE IN mm. CONCRETE IN PRECAST PSC GIRDER = M50; DECK & CROSS GIRDERS = M40; CLEAR COVER = 40mm.",
            f"TRUE PRECAST GIRDER LENGTH = {int(L_gir)}mm (HALF-SPAN = {int(L_half)}mm); SYMMETRICAL ABOUT CL OF SYMMETRY.",
            "TOP SURFACE OF PRECAST FLANGE SHALL BE ROUGHENED (~6mm) WITH STIRRUPS a1..a3 & LOOPS e1..e3 PROJECTING INTO DECK.",
            "BULB STIRRUPS j1, j2, j3 SHALL BE PLACED WITH ALTERNATE STIRRUPS a1, a2, a3 RESPECTIVELY.",
            "LAP LENGTH >= 56*DIA (FAV.) / 60*DIA (UNFAV.); <= 50% LAPPED AT ANY SECTION; ANCHORAGE >= 35*DIA (IRC:112).",
            "8mm DIA 2-WAY SERPENTINE MESH 'm1' (675x675 @ 75, 10x10 WIRES, 2 LAYERS) SHALL BE PLACED OVER EACH BEARING.",
            "READ IN CONJUNCTION WITH AIC-PSC-SUP-02, SUP-03 (END BLOCK), SUP-04, SUP-08 & SUP-09.",
        ],
        max_chars=78,
        line_step_mm=3.25,
        h_txt=1.55,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-PSC-SUP-10"
    tb["sheet_title"] = f"REINFORCEMENT DETAILS OF PRECAST\nPOST-TENSIONED LONGITUDINAL GIRDER\n(SPAN 1x{L_exp/1000.0:.1f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized PSC I-Girder Superstructure Sheet 10 (Precast L-Girder 20-Mark Reinf)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="10_PSC_IGirder_SUP_SH10_Precast_LGirder_Reinf_4Zone_Sections_MeshM1_BBS")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_psc_igirder_sup_sh10(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
