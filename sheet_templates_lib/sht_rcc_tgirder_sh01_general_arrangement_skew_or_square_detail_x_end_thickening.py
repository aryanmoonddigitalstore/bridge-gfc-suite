# -*- coding: utf-8 -*-
"""Standardized Sheet Template: RCC T-Girder Bridge — Sheet 01 General Arrangement (`K-293` / `K-295` / `K-296` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_rcc_tgirder_sh01_general_arrangement_skew_or_square_detail_x_end_thickening.py`
  - Bridge Type : Precast / Cast-in-Situ Composite RCC T-Girder Bridge (`TBEAM`)
  - Sheet Role  : Sheet 01 — Superstructure General Arrangement (True `1:3` End Thickening `210->400mm` + Hatched EJ Pockets + Monolithic Skew End Diaphragms + Exact `y=bf_h` `1:6` Flare Elevation, Skew Plan w/ 4-Pair Hidden Girder Contours + All 5 Section Cuts `A-A..E-E` + `26 deg` Arc + Trapezoidal Spouts, Sloped-Seating Sections `B-B` & `C-C` w/ `R=12.5` Drip Groove & Authentic NJ Crash Barriers, Separate `DETAIL 'X'` w/ Arc Drip Groove, Separate `SECTION D-D` w/ Diaphragm & `SECTION E-E` w/o Diaphragm, and Full Construction Methodology Notes)
  - Reference   : `001 General Arrangements.dxf` (`80/80` HD sub-crops audited, `K-299` 1-to-1 upgraded!)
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


TBEAM_DEFAULT_PARAMS: dict[str, Any] = {
    "skew_deg": 26.0,
    "L_exp_sq_mm": 17600.0,
    "L_brg_sq_mm": 16200.0,
    "ej_gap_mm": 40.0,
    "girder_overhang_brg_mm": 500.0,
    "W_deck_mm": 12000.0,
    "W_cw_mm": 11100.0,
    "W_cb_mm": 450.0,
    "H_cb_mm": 950.0,
    "n_girders": 4,
    "sp_g_mm": 3000.0,
    "crossfall_pct": 2.5,
    "crossfall_mode": "one_way_right",  # "one_way_right" | "one_way_left" | "two_way"
    "t_deck_mm": 210.0,
    "t_deck_end_mm": 400.0,
    "wearing_coat_mm": 65.0,
    "D_girder_mm": 1590.0,
    "B_tf_mm": 800.0,
    "tf_cl_h_mm": 150.0,
    "h_th_mid_mm": 100.0,
    "b_w_mid_mm": 300.0,
    "B_bf_mm": 625.0,
    "bf_vert_h_mm": 250.0,
    "bf_splay_h_mm": 150.0,
    "L_end_block_from_brg_mm": 1278.0,
    "diaphragm_thk_mm": 300.0,
    "spout_spacing_mm": 5000.0,
    "jack_offset_from_girder_mm": 750.0,  # Yields exact 1500mm TYP. between jacks on 3000mm spacing!
    "jack_capacity_t": 100,
    "concrete_girder": "M35",
    "concrete_deck": "M35",
    "concrete_barrier": "M40",
    "rebar_grade": "Fe-500D",
    "pedestal_mm": [650.0, 800.0],
    "bearing_mm": [350.0, 500.0, 68.0],
    "titleblock": {
        "client": "EXECUTIVE ENGINEER\nPWD B&R / BRIDGE DIVISION",
        "project": "CONSTRUCTION OF COMPOSITE RCC T-GIRDER\nHIGHWAY BRIDGE",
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


def compute_tbeam_derived(P: dict[str, Any]) -> dict[str, float]:
    """Computes skew-consistent & parametric zero-kink T-girder geometry (`001`–`007` verified relations)."""
    sk_rad = math.radians(float(P["skew_deg"]))
    c_sk = max(0.35, math.cos(sk_rad))
    t_sk = math.tan(sk_rad)
    L_exp_sk = round(float(P["L_exp_sq_mm"]) / c_sk)
    L_brg_sk = round(float(P["L_brg_sq_mm"]) / c_sk)
    d_exp_brg_sk = round(0.5 * (L_exp_sk - L_brg_sk))
    ovh = float(P["girder_overhang_brg_mm"])
    L_gir = L_brg_sk + 2.0 * ovh
    L_eb = ovh + float(P["L_end_block_from_brg_mm"])  # 500 + 1278 = 1778
    B_tf = float(P["B_tf_mm"])
    bw = float(P["b_w_mid_mm"])
    B_bf = float(P["B_bf_mm"])
    L_flare = round(3.0 * (B_bf - bw))  # 3 * (625 - 300) = 975 (exact 1:6 each face!)
    L_mid = max(2000.0, L_gir - 2.0 * (L_eb + L_flare))
    h_th_mid = float(P["h_th_mid_mm"])
    h_th_end = round(h_th_mid * (B_tf - B_bf) / max(1.0, (B_tf - bw)), 1)  # 35.0 mm (zero kink!)
    t_dk = float(P["t_deck_mm"])
    t_dk_end = float(P["t_deck_end_mm"])
    L_dk_haunch = round(3.0 * (t_dk_end - t_dk))  # 570 mm (exact 1:3 slope!)
    return {
        "sk_rad": sk_rad,
        "cos_sk": c_sk,
        "tan_sk": t_sk,
        "L_exp_sk": L_exp_sk,
        "L_brg_sk": L_brg_sk,
        "d_exp_brg_sk": d_exp_brg_sk,
        "L_gir": L_gir,
        "L_eb": L_eb,
        "L_flare": L_flare,
        "L_mid": L_mid,
        "h_th_end": h_th_end,
        "L_dk_haunch": L_dk_haunch,
    }


def _deck_y(P: dict[str, Any], x_trans: float) -> float:
    s = float(P["crossfall_pct"]) / 100.0
    mode = str(P.get("crossfall_mode", "one_way_right")).lower()
    W = float(P["W_deck_mm"])
    if mode == "two_way":
        return -s * abs(x_trans)
    if mode == "one_way_left":
        return s * (x_trans - 0.5 * W)
    return -s * (x_trans + 0.5 * W)


def build_rcc_tgirder_sh01(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "01_RCC_TGirder_SH01_General_Arrangement_Skew_DetailX_EndThickening",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized RCC T-Girder Sheet 01 (Complete General Arrangement Drawing)."""
    P = _deep_merge(TBEAM_DEFAULT_PARAMS, params)
    G = compute_tbeam_derived(P)
    L_exp_sk, L_brg_sk, L_gir = G["L_exp_sk"], G["L_brg_sk"], G["L_gir"]
    d_eb_sk, L_eb, L_flare, L_mid = G["d_exp_brg_sk"], G["L_eb"], G["L_flare"], G["L_mid"]
    c_sk, t_sk = G["cos_sk"], G["tan_sk"]
    th_end = G["h_th_end"]
    L_hk = G["L_dk_haunch"]
    ovh = float(P["girder_overhang_brg_mm"])
    ej_half = 0.5 * float(P["ej_gap_mm"])
    W = float(P["W_deck_mm"])
    CW = float(P["W_cw_mm"])
    W_cb, H_cb = float(P["W_cb_mm"]), float(P["H_cb_mm"])
    nG = max(2, int(P["n_girders"]))
    sp_g = float(P["sp_g_mm"])
    t_dk, t_dk_end, wc, D_gir = float(P["t_deck_mm"]), float(P["t_deck_end_mm"]), float(P["wearing_coat_mm"]), float(P["D_girder_mm"])
    B_tf, bw, B_bf = float(P["B_tf_mm"]), float(P["b_w_mid_mm"]), float(P["B_bf_mm"])
    tf_h, bf_h, bf_sp = float(P["tf_cl_h_mm"]), float(P["bf_vert_h_mm"]), float(P["bf_splay_h_mm"])
    th_m = float(P["h_th_mid_mm"])
    dia_t = float(P["diaphragm_thk_mm"])
    dia_t_sk = round(dia_t / c_sk, 1)
    L_hk_sk = round(L_hk / c_sk, 1)
    sk_deg = float(P["skew_deg"])

    sheet = ConsultantSheet(sheet_id="RCC_TGIRDER_SH01_GAD", paper="A1", base_scale=75.0)

    # =========================================================================
    # VIEW 1: SECTIONAL ELEVATION A-A (True `1:3` End Thickening + Cut End Diaphragms + Hatched EJ Pockets + Exact `y=bf_h` Flare, 1:75)
    # =========================================================================
    v_el = sheet.add_viewport(
        "Sectional_Elevation_A_A",
        origin_paper_mm=(45.0, 488.0),
        view_scale=75.0,
        crop_box_paper_mm=(12.0, 428.0, 465.0, 582.0),
    )
    x_brg1 = d_eb_sk
    x_brg2 = d_eb_sk + L_brg_sk
    x_g0 = x_brg1 - ovh
    x_g1 = x_brg2 + ovh
    y_dk_t = D_gir + t_dk
    y_wc_t = y_dk_t + wc

    # Precast girder behind section (NO colliding bearing/pedestal rectangles below soffit!)
    v_el.poly([(x_g0, 0.0), (x_g1, 0.0), (x_g1, D_gir), (x_g0, D_gir)], closed=True, layer="CONC_CUT")
    # Deck slab with TRUE `1:3` end thickening (`210 -> 400mm` over end cantilever & diaphragm, sloping back over `L_hk_sk`!) + hatched `320x130` EJ pockets!
    x_tk1 = x_brg1 + 0.5 * dia_t_sk
    x_tk2 = x_brg2 - 0.5 * dia_t_sk
    v_el.poly([
        (ej_half, y_dk_t - t_dk_end), (x_tk1, y_dk_t - t_dk_end), (x_tk1 + L_hk_sk, D_gir),
        (x_tk2 - L_hk_sk, D_gir), (x_tk2, y_dk_t - t_dk_end), (L_exp_sk - ej_half, y_dk_t - t_dk_end),
        (L_exp_sk - ej_half, y_dk_t), (ej_half, y_dk_t),
    ], closed=True, layer="CONC_CUT")
    # Hatched `320x130` EJ recess pockets at BOTH ends + full-length wearing coat
    for x_pj in (ej_half, L_exp_sk - ej_half - 320.0):
        ej_p = [(x_pj, y_wc_t - 130.0), (x_pj + 320.0, y_wc_t - 130.0), (x_pj + 320.0, y_wc_t), (x_pj, y_wc_t)]
        v_el.poly(ej_p, closed=True, layer="CONC_EDGE")
        v_el.ansi31_hatch_poly(ej_p, pitch_paper=1.0)
    v_el.poly([(ej_half + 320.0, y_dk_t), (L_exp_sk - ej_half - 320.0, y_dk_t), (L_exp_sk - ej_half - 320.0, y_wc_t), (ej_half + 320.0, y_wc_t)], closed=True, layer="CONC_FINE")
    # Crash barrier w/ upper bevel line & vertical contraction joints `@~2000mm`!
    v_el.poly([(ej_half, y_dk_t), (L_exp_sk - ej_half, y_dk_t), (L_exp_sk - ej_half, y_dk_t + H_cb), (ej_half, y_dk_t + H_cb)], closed=True, layer="CONC_EDGE")
    v_el.seg(ej_half, y_dk_t + 330.0, L_exp_sk - ej_half, y_dk_t + 330.0, layer="CONC_FINE")
    xc_j = ej_half + 2000.0
    while xc_j < L_exp_sk - ej_half - 800.0:
        v_el.seg(xc_j, y_dk_t, xc_j, y_dk_t + H_cb, layer="CONC_FINE")
        xc_j += 2000.0

    # Cut monolithic End Diaphragms (`dia_t_sk`) dropping from thickened soffit to `y = bf_h` + Mid Cross Girder!
    for xb_d in (x_brg1, x_brg2):
        v_el.rect(xb_d - 0.5 * dia_t_sk, bf_h, dia_t_sk, (y_dk_t - t_dk_end) - bf_h, layer="CONC_CUT")
    xm_g = 0.5 * (x_g0 + x_g1)
    v_el.rect(xm_g - 150.0, bf_h, 300.0, D_gir - bf_h, layer="CONC_HIDDEN")

    # Exact trapezoidal `1:6` flare starting at `y = bf_h = 250` (NOT `y=0`!) up to `D_gir - tf_h - th_end` w/ 9 vertical flare lines + mid-span haunch shading!
    for sgn, xe_in in ((1.0, x_g0 + L_eb), (-1.0, x_g1 - L_eb)):
        xf_in = xe_in + sgn * L_flare
        v_el.seg(xe_in, bf_h, xe_in, D_gir - tf_h - th_end, layer="CONC_EDGE")
        v_el.seg(xe_in, bf_h, xf_in, bf_h + bf_sp, layer="CONC_EDGE")
        v_el.seg(xe_in, D_gir - tf_h - th_end, xf_in, D_gir - tf_h - th_m, layer="CONC_EDGE")
        v_el.seg(xf_in, bf_h + bf_sp, xf_in, D_gir - tf_h - th_m, layer="CONC_EDGE")
        for kf in range(1, 10):
            u = kf / 10.0
            xx = xe_in + sgn * u * L_flare
            v_el.seg(xx, bf_h + u * bf_sp, xx, D_gir - tf_h - (th_end + u * (th_m - th_end)), layer="CONC_FINE")
    v_el.seg(x_g0, bf_h, x_g1, bf_h, layer="CONC_FINE")
    v_el.seg(x_g0 + L_eb + L_flare, bf_h + bf_sp, x_g1 - L_eb - L_flare, bf_h + bf_sp, layer="CONC_FINE")
    v_el.seg(x_g0, D_gir - tf_h, x_g1, D_gir - tf_h, layer="CONC_FINE")
    v_el.seg(x_g0 + L_eb + L_flare, D_gir - tf_h - th_m, x_g1 - L_eb - L_flare, D_gir - tf_h - th_m, layer="CONC_FINE")
    # 3 horizontal bevel shading lines on mid-span bottom & top haunches
    for fh in (0.25, 0.50, 0.75):
        v_el.seg(x_g0 + L_eb + L_flare, bf_h + fh * bf_sp, x_g1 - L_eb - L_flare, bf_h + fh * bf_sp, layer="HATCH_FINE")
        v_el.seg(x_g0 + L_eb + L_flare, D_gir - tf_h - fh * th_m, x_g1 - L_eb - L_flare, D_gir - tf_h - fh * th_m, layer="HATCH_FINE")

    # Centerlines (`CL OF EXP. JOINT`, `CL OF BRG./DIAPH.`, midspan `CL`)
    for xb in (x_brg1, x_brg2):
        v_el.centerline(xb, -380.0, xb, y_dk_t + H_cb + 1020.0)
    v_el.centerline(0.0, -250.0, 0.0, y_dk_t + H_cb + 1680.0)
    v_el.centerline(L_exp_sk, -250.0, L_exp_sk, y_dk_t + H_cb + 1680.0)
    v_el.centerline(xm_g, -350.0, xm_g, y_dk_t + H_cb + 420.0)
    v_el.text(xm_g, y_dk_t + H_cb + 480.0, "CL OF SPAN", h_paper=1.65, align="BC")
    v_el.axis_pointer(0.0, y_dk_t + H_cb + 1540.0, "OF EXP. JOINT", side="R", len_paper=5.0, cl_symbol=True)
    v_el.axis_pointer(x_brg1, y_dk_t + H_cb + 980.0, "OF BRG./DIAPH.", side="R", len_paper=5.0, cl_symbol=True)

    sk_tag = "(SK.)" if abs(sk_deg) > 0.5 else ""
    v_el.dim_h(0.0, x_brg1, y_dk_t + H_cb + 680.0, y_dk_t + H_cb, outboard_side="L", suffix=sk_tag)
    v_el.dim_h(x_brg1, x_brg2, y_dk_t + H_cb + 680.0, y_dk_t + H_cb, suffix=f"C/C BRG {sk_tag}".strip())
    v_el.dim_h(x_brg2, L_exp_sk, y_dk_t + H_cb + 680.0, y_dk_t + H_cb, outboard_side="R", suffix=sk_tag)
    v_el.dim_h(0.0, L_exp_sk, y_dk_t + H_cb + 1280.0, y_dk_t + H_cb, suffix=f"C/C EXP. JOINT {sk_tag}".strip())
    v_el.dim_h(x_g0, x_brg1, -480.0, 0.0)
    v_el.dim_h(x_brg1, x_g0 + L_eb, -480.0, 0.0)
    v_el.dim_h(x_g0 + L_eb, x_g0 + L_eb + L_flare, -480.0, 0.0)
    v_el.dim_h(x_g0 + L_eb + L_flare, x_g1 - L_eb - L_flare, -480.0, 0.0)
    v_el.dim_h(x_g1 - L_eb - L_flare, x_g1 - L_eb, -480.0, 0.0)
    v_el.dim_h(x_g1 - L_eb, x_brg2, -480.0, 0.0)
    v_el.dim_h(x_brg2, x_g1, -480.0, 0.0)
    v_el.dim_h(x_g0, x_g1, -1020.0, 0.0, suffix="OVERALL GIRDER LENGTH")
    v_el.dim_v(xm_g + 1250.0, 0.0, D_gir, xm_g + 900.0)
    v_el.dim_v(xm_g + 1250.0, D_gir, y_dk_t, xm_g + 900.0)
    v_el.dim_v(xm_g + 1950.0, 0.0, y_dk_t, xm_g + 900.0)
    # Staggered collision-free callouts (`CRASH BARRIER`, `WEARING COAT`, `210 THK. DECK SLAB`)!
    v_el.leader(x_g0 + 3200.0, y_dk_t + 0.65 * H_cb, x_g0 + 2600.0, y_dk_t + H_cb + 340.0, "RCC CRASH BARRIER", side="L")
    v_el.leader(x_g0 + 6800.0, y_dk_t + 0.5 * wc, x_g0 + 7300.0, y_dk_t + H_cb + 340.0, f"{int(wc)}mm WEARING COAT", side="R")
    v_el.leader(x_g0 + 11500.0, D_gir + 0.5 * t_dk, x_g0 + 12200.0, y_dk_t + H_cb + 340.0, f"{int(t_dk)} THK. DECK SLAB", side="R")
    v_el.view_title(0.5 * L_exp_sk, -1720.0, "SECTIONAL ELEVATION A-A", "(SCALE 1:75)", title_h_paper=2.8)

    # =========================================================================
    # VIEW 2: SKEW / SQUARE TOP PLAN (4-Pair Hidden Girder Contours, All 5 Cuts A-A..E-E, 6-Seg Spout Chain, 1:75)
    # =========================================================================
    v_pl = sheet.add_viewport(
        "Skew_Or_Square_Top_Plan",
        origin_paper_mm=(78.0, 212.0),
        view_scale=75.0,
        crop_box_paper_mm=(12.0, 46.0, 465.0, 425.0),
    )
    def _x_sk(x_cl: float, y_tr: float) -> float:
        return x_cl - y_tr * t_sk

    deck_corners = [
        (_x_sk(ej_half, 0.5 * W), 0.5 * W), (_x_sk(L_exp_sk - ej_half, 0.5 * W), 0.5 * W),
        (_x_sk(L_exp_sk - ej_half, -0.5 * W), -0.5 * W), (_x_sk(ej_half, -0.5 * W), -0.5 * W),
    ]
    v_pl.poly(deck_corners, closed=True, layer="CONC_CUT")
    # 20mm exp joint centerlines + dashed skew end diaphragms + 6 parallel dashed `1:3` end-thickening transition lines!
    for x_ej_l in (0.0, L_exp_sk):
        v_pl.centerline(_x_sk(x_ej_l, 0.5 * W + 520.0), 0.5 * W + 520.0, _x_sk(x_ej_l, -0.5 * W - 520.0), -0.5 * W - 520.0)
    for xb_cl, sgn_in in ((d_eb_sk, 1.0), (d_eb_sk + L_brg_sk, -1.0)):
        v_pl.centerline(_x_sk(xb_cl, 0.5 * W + 450.0), 0.5 * W + 450.0, _x_sk(xb_cl, -0.5 * W - 450.0), -0.5 * W - 450.0)
        for off_d in (-0.5 * dia_t_sk, 0.5 * dia_t_sk, sgn_in * (0.5 * dia_t_sk + L_hk_sk)):
            v_pl.seg(_x_sk(xb_cl + off_d, 0.5 * W), 0.5 * W, _x_sk(xb_cl + off_d, -0.5 * W), -0.5 * W, layer="CONC_HIDDEN")
    for sgn in (-1.0, 1.0):
        yc_in = sgn * (0.5 * W - W_cb)
        v_pl.seg(_x_sk(ej_half, yc_in), yc_in, _x_sk(L_exp_sk - ej_half, yc_in), yc_in, layer="CONC_EDGE")

    # Complete 4-pair hidden girder contours (`±B_tf/2`, full-length `±B_bf/2`, flared `B_bf -> bw` web + square end-caps)!
    g_ys = [0.5 * (nG - 1) * sp_g - i * sp_g for i in range(nG)]
    for gi, gy in enumerate(g_ys):
        xg_l = _x_sk(d_eb_sk, gy) - ovh
        xg_r = _x_sk(d_eb_sk + L_brg_sk, gy) + ovh
        v_pl.centerline(xg_l - 380.0, gy, xg_r + 380.0, gy)
        v_pl.text(xg_l - 460.0, gy, f"CL G{gi+1}", h_paper=1.45, align="MR")
        for sgn_y in (-1.0, 1.0):
            v_pl.seg(xg_l, gy + sgn_y * 0.5 * B_tf, xg_r, gy + sgn_y * 0.5 * B_tf, layer="CONC_HIDDEN")
            v_pl.seg(xg_l, gy + sgn_y * 0.5 * B_bf, xg_r, gy + sgn_y * 0.5 * B_bf, layer="CONC_HIDDEN")
            v_pl.poly([
                (xg_l, gy + sgn_y * 0.5 * B_bf), (xg_l + L_eb, gy + sgn_y * 0.5 * B_bf),
                (xg_l + L_eb + L_flare, gy + sgn_y * 0.5 * bw), (xg_r - L_eb - L_flare, gy + sgn_y * 0.5 * bw),
                (xg_r - L_eb, gy + sgn_y * 0.5 * B_bf), (xg_r, gy + sgn_y * 0.5 * B_bf),
            ], closed=False, layer="CONC_HIDDEN")
        v_pl.seg(xg_l, gy - 0.5 * B_tf, xg_l, gy + 0.5 * B_tf, layer="CONC_HIDDEN")
        v_pl.seg(xg_r, gy - 0.5 * B_tf, xg_r, gy + 0.5 * B_tf, layer="CONC_HIDDEN")
    # Mid-span cross-girder centerline & CL of Deck
    v_pl.centerline(_x_sk(0.5 * L_exp_sk, 0.5 * W + 450.0), 0.5 * W + 450.0, _x_sk(0.5 * L_exp_sk, -0.5 * W - 450.0), -0.5 * W - 450.0)
    v_pl.centerline(_x_sk(0.0, 0.0) - 650.0, 0.0, _x_sk(L_exp_sk, 0.0) + 650.0, 0.0)

    # ALL 5 Section Cut Markers (`A-A`, `B-B`, `C-C`, `D-D`, `E-E`)!
    v_pl.section_cut_arrow(_x_sk(0.0, g_ys[1]) - 950.0, g_ys[1], "A", dir_dx=0.0, dir_dy=1.0)
    v_pl.section_cut_arrow(_x_sk(L_exp_sk, g_ys[1]) + 950.0, g_ys[1], "A", dir_dx=0.0, dir_dy=1.0)
    v_pl.section_cut_arrow(_x_sk(0.5 * L_exp_sk + 2200.0, 0.5 * W + 550.0), 0.5 * W + 550.0, "B", dir_dx=1.0, dir_dy=0.0)
    v_pl.section_cut_arrow(_x_sk(0.5 * L_exp_sk + 2200.0, -0.5 * W - 550.0), -0.5 * W - 550.0, "B", dir_dx=1.0, dir_dy=0.0)
    v_pl.section_cut_arrow(_x_sk(d_eb_sk, 0.5 * W + 550.0), 0.5 * W + 550.0, "C", dir_dx=1.0, dir_dy=0.0)
    v_pl.section_cut_arrow(_x_sk(d_eb_sk, -0.5 * W - 550.0), -0.5 * W - 550.0, "C", dir_dx=1.0, dir_dy=0.0)
    v_pl.section_cut_arrow(_x_sk(d_eb_sk + 700.0, 0.0), 0.0, "D", dir_dx=0.0, dir_dy=1.0)
    v_pl.section_cut_arrow(_x_sk(d_eb_sk + 700.0, 0.5 * W - 800.0), 0.5 * W - 800.0, "E", dir_dx=0.0, dir_dy=1.0)

    # Trapezoidal Drainage Spouts along low gutter + full 6-segment top dim chain!
    y_sp = 0.5 * W - W_cb - 220.0
    sp_xs_top = [_x_sk(0.0, 0.5 * W), _x_sk(d_eb_sk, 0.5 * W)]
    for dx_sp in (-5000.0, 0.0, 5000.0):
        x_sp = _x_sk(0.5 * L_exp_sk + dx_sp, y_sp)
        sp_xs_top.append(_x_sk(0.5 * L_exp_sk + dx_sp, 0.5 * W))
        v_pl.poly([(x_sp - 240.0, y_sp + 220.0), (x_sp + 240.0, y_sp + 220.0), (x_sp + 170.0, y_sp - 160.0), (x_sp - 170.0, y_sp - 160.0)], closed=True, layer="CONC_EDGE")
        v_pl.circle(x_sp, y_sp + 30.0, 75.0, layer="CONC_FINE")
    sp_xs_top += [_x_sk(d_eb_sk + L_brg_sk, 0.5 * W), _x_sk(L_exp_sk, 0.5 * W)]
    for i_s in range(len(sp_xs_top) - 1):
        v_pl.dim_h(sp_xs_top[i_s], sp_xs_top[i_s + 1], 0.5 * W + 1100.0, 0.5 * W)

    # Curved `26° SKEW` angular arc + `SLOPE` arrow toward low gutter!
    if abs(sk_deg) > 0.5:
        x_arc_c = _x_sk(0.5 * L_exp_sk, 0.0)
        v_pl.seg(x_arc_c, -1200.0, x_arc_c, 1200.0, layer="DIM_ANNO")
        arc_sk = [(x_arc_c - 1100.0 * math.sin(math.radians(sk_deg * k / 8.0)), 1100.0 * math.cos(math.radians(sk_deg * k / 8.0))) for k in range(9)]
        v_pl.poly(arc_sk, closed=False, layer="DIM_ANNO")
        v_pl.text(x_arc_c - 420.0, 1450.0, f"{sk_deg:.0f} DEG SKEW", h_paper=1.85, layer="TEXT_BOLD", align="BC")
    v_pl.text(0.5 * L_exp_sk, -1100.0, f"SLOPE {P['crossfall_pct']:.1f}% ->", h_paper=1.85, align="MC")

    xr_dim = max(p[0] for p in deck_corners) + 950.0
    v_pl.dim_v(xr_dim, g_ys[-1], -0.5 * W, _x_sk(L_exp_sk, g_ys[-1]), _x_sk(L_exp_sk, -0.5 * W))
    for i in range(len(g_ys) - 1):
        v_pl.dim_v(xr_dim, g_ys[i + 1], g_ys[i], _x_sk(L_exp_sk, g_ys[i + 1]), _x_sk(L_exp_sk, g_ys[i]))
    v_pl.dim_v(xr_dim, 0.5 * W, g_ys[0], _x_sk(L_exp_sk, 0.5 * W), _x_sk(L_exp_sk, g_ys[0]))
    v_pl.dim_v(xr_dim + 880.0, -0.5 * W, 0.5 * W, _x_sk(L_exp_sk, -0.5 * W), _x_sk(L_exp_sk, 0.5 * W))
    v_pl.dim_h(_x_sk(0.0, 0.5 * W), _x_sk(L_exp_sk, 0.5 * W), 0.5 * W + 1680.0, 0.5 * W, suffix=sk_tag)
    v_pl.view_title(0.5 * L_exp_sk, -0.5 * W - 1550.0, "TOP PLAN", "(SCALE 1:75)", title_h_paper=2.8)

    # =========================================================================
    # VIEW 3: TRANSVERSE SECTIONS B-B (Exact Sloped Girder Seating + NJ Profile + Drip Groove) & C-C (400mm Thickened Deck + Cheeks, 1:65)
    # =========================================================================
    def _draw_tbeam_transverse_sec(vp, oy: float, *, at_support: bool, label: str) -> None:
        t_cur_dk = t_dk_end if at_support else t_dk
        yl = _deck_y(P, -0.5 * W)
        yr = _deck_y(P, 0.5 * W)
        # Solid deck slab (`400mm` at C-C w/ dashed `210mm` hidden line; `210mm` at B-B w/ drip groove)
        vp.poly([(-0.5 * W, oy + yl - wc - t_cur_dk), (0.5 * W, oy + yr - wc - t_cur_dk), (0.5 * W, oy + yr - wc), (-0.5 * W, oy + yl - wc)], closed=True, layer="CONC_CUT")
        if at_support:
            vp.seg(-0.5 * W, oy + yl - wc - t_dk, 0.5 * W, oy + yr - wc - t_dk, layer="CONC_HIDDEN")
        # Closed hatched `65mm` wearing coat tapering `45 deg` into low-side drainage spout!
        wc_poly = [(-0.5 * CW, oy + _deck_y(P, -0.5 * CW) - wc), (0.5 * CW, oy + _deck_y(P, 0.5 * CW) - wc), (0.5 * CW, oy + _deck_y(P, 0.5 * CW)), (-0.5 * CW, oy + _deck_y(P, -0.5 * CW))]
        vp.poly(wc_poly, closed=True, layer="CONC_FINE")
        vp.ansi31_hatch_poly(wc_poly, pitch_paper=1.6)
        # Authentic IRC NJ Crash Barriers anchored directly on sloped deck top w/ construction joint + top pipe railing post!
        for sgn in (-1.0, 1.0):
            xo = sgn * 0.5 * W
            xi = xo - sgn * W_cb
            ybo = oy + _deck_y(P, xo) - wc
            ybi = oy + _deck_y(P, xi) - wc
            vp.poly([
                (xo, ybo), (xi, ybi), (xi, ybi + 75.0), (xi + sgn * 175.0, ybi + 330.0),
                (xo - sgn * 175.0, ybo + H_cb), (xo, ybo + H_cb),
            ], closed=True, layer="CONC_CUT")
            # Top pipe railing post
            vp.rect(xo - sgn * 110.0 if sgn > 0 else xo + 70.0, ybo + H_cb, 40.0, 220.0, layer="CONC_FINE")
        # Semicircular drip groove indicator + Detail circle 'X' on B-B + inclined drainage spout on low side
        if not at_support:
            vp.circle(-0.5 * W + 180.0, oy + yl - wc - t_dk, 260.0, layer="DIM_ANNO")
            vp.text(-0.5 * W - 260.0, oy + yl - wc - t_dk - 160.0, "DETAIL 'X'", h_paper=1.55, layer="TEXT_BOLD", align="MR")
        vp.poly([(0.5 * CW - 90.0, oy + yr), (0.5 * CW - 20.0, oy + yr), (0.5 * W - 180.0, oy + yr - wc - t_cur_dk - 320.0), (0.5 * W - 250.0, oy + yr - wc - t_cur_dk - 260.0)], closed=True, layer="CONC_FINE")

        # Exact Sloped Top-Flange Girder Seating (`yt_l = _deck_y(gx - B_tf/2) - wc - t_dk`, `yt_r = _deck_y(gx + B_tf/2) - wc - t_dk` -> ZERO gaps!)
        g_xs = [-0.5 * (nG - 1) * sp_g + i * sp_g for i in range(nG)]
        for gx in g_xs:
            yt_c = oy + _deck_y(P, gx) - wc - t_dk
            yt_l = oy + _deck_y(P, gx - 0.5 * B_tf) - wc - t_dk
            yt_r = oy + _deck_y(P, gx + 0.5 * B_tf) - wc - t_dk
            yb = yt_c - D_gir
            if at_support:
                vp.poly([
                    (gx - 0.5 * B_bf, yb), (gx + 0.5 * B_bf, yb),
                    (gx + 0.5 * B_bf, yt_c - tf_h - th_end), (gx + 0.5 * B_tf, yt_c - tf_h),
                    (gx + 0.5 * B_tf, yt_r), (gx - 0.5 * B_tf, yt_l),
                    (gx - 0.5 * B_tf, yt_c - tf_h), (gx - 0.5 * B_bf, yt_c - tf_h - th_end),
                ], closed=True, layer="CONC_CUT")
                # Vertical ±0.5*B_tf precast end cross-girder cheeks dropping to stepped diaphragm soffit!
                vp.seg(gx - 0.5 * B_tf, yt_c - tf_h, gx - 0.5 * B_tf, yb + 220.0, layer="CONC_FINE")
                vp.seg(gx + 0.5 * B_tf, yt_c - tf_h, gx + 0.5 * B_tf, yb + 220.0, layer="CONC_FINE")
            else:
                vp.poly([
                    (gx - 0.5 * B_bf, yb), (gx + 0.5 * B_bf, yb), (gx + 0.5 * B_bf, yb + bf_h),
                    (gx + 0.5 * bw, yb + bf_h + bf_sp), (gx + 0.5 * bw, yt_c - tf_h - th_m),
                    (gx + 0.5 * B_tf, yt_c - tf_h), (gx + 0.5 * B_tf, yt_r), (gx - 0.5 * B_tf, yt_l),
                    (gx - 0.5 * B_tf, yt_c - tf_h), (gx - 0.5 * bw, yt_c - tf_h - th_m),
                    (gx - 0.5 * bw, yb + bf_h + bf_sp), (gx - 0.5 * B_bf, yb + bf_h),
                ], closed=True, layer="CONC_CUT")
            vp.centerline(gx, yb - 420.0, gx, yt_c + 120.0)

        if at_support:
            j_off = float(P["jack_offset_from_girder_mm"])
            for bi in range(len(g_xs) - 1):
                y_s1 = oy + _deck_y(P, g_xs[bi]) - wc - t_dk - D_gir + 220.0
                y_s2 = oy + _deck_y(P, g_xs[bi + 1]) - wc - t_dk - D_gir + 220.0
                xm_b = 0.5 * (g_xs[bi] + g_xs[bi + 1])
                vp.poly([(g_xs[bi] + 0.5 * B_bf, y_s1), (xm_b, y_s1), (xm_b, y_s2), (g_xs[bi + 1] - 0.5 * B_bf, y_s2)], closed=False, layer="CONC_CUT")
                for jx, jy in ((g_xs[bi] + j_off, y_s1), (g_xs[bi + 1] - j_off, y_s2)):
                    vp.filled_poly([(jx, jy), (jx - 60.0, jy - 220.0), (jx - 22.0, jy - 220.0), (jx - 22.0, jy - 440.0), (jx + 22.0, jy - 440.0), (jx + 22.0, jy - 220.0), (jx + 60.0, jy - 220.0)])
                if bi == 0:
                    vp.dim_h(g_xs[0] + j_off, g_xs[1] - j_off, y_s1 - 420.0, y_s1, suffix="(TYP.)")

        yt_dim = oy + H_cb + 560.0
        vp.centerline(0.0, oy - wc - t_dk - D_gir - 420.0, 0.0, yt_dim + 120.0)
        vp.text(0.0, oy + _deck_y(P, 0.0) + 180.0, f"SLOPE {P['crossfall_pct']:.1f}% ->", h_paper=1.55, align="BC")
        vp.dim_h(-0.5 * W, -0.5 * CW, yt_dim, oy + H_cb)
        vp.dim_h(-0.5 * CW, 0.5 * CW, yt_dim, oy + H_cb, suffix="CARRIAGEWAY")
        vp.dim_h(0.5 * CW, 0.5 * W, yt_dim, oy + H_cb)
        vp.dim_h(-0.5 * W, 0.5 * W, yt_dim + 480.0, oy + H_cb)
        yb_dim = oy + _deck_y(P, 0.5 * W) - wc - t_dk - D_gir - 660.0
        vp.dim_h(-0.5 * W, g_xs[0], yb_dim, yb_dim + 300.0)
        for bi in range(len(g_xs) - 1):
            vp.dim_h(g_xs[bi], g_xs[bi + 1], yb_dim, yb_dim + 300.0)
        vp.dim_h(g_xs[-1], 0.5 * W, yb_dim, yb_dim + 300.0)
        vp.view_title(0.0, yb_dim - 450.0, label, "(SCALE 1:65)", title_h_paper=2.55)

    v_tr = sheet.add_viewport(
        "Transverse_Sections_BB_And_CC",
        origin_paper_mm=(575.0, 518.0),
        view_scale=65.0,
        crop_box_paper_mm=(470.0, 232.0, 685.0, 582.0),
    )
    _draw_tbeam_transverse_sec(v_tr, 0.0, at_support=False, label="SECTION B-B (MID-SPAN)")
    _draw_tbeam_transverse_sec(v_tr, -6400.0, at_support=True, label="SECTION C-C (AT END DIAPHRAGM)")

    # =========================================================================
    # VIEW 4: DETAIL 'X' (`R=12.5mm` Semicircular Arc Drip Groove) + SEPARATE `SECTION D-D` (w/ Diaphragm) & `SECTION E-E` (w/o Diaphragm) (Right Column, 1:30)
    # =========================================================================
    v_dt = sheet.add_viewport(
        "Detail_X_And_Sections_DD_EE_End_Thickening",
        origin_paper_mm=(706.0, 535.0),
        view_scale=30.0,
        crop_box_paper_mm=(688.0, 238.0, 826.0, 582.0),
    )
    # 4A. DETAIL 'X' — True Semicircular `R=12.5mm` Arc Drip Groove + `2.5%` Cross-Slope + Construction Joint + Zig-Zag Breaks!
    sl_x = float(P["crossfall_pct"]) / 100.0
    arc_drip = [(162.5 - 12.5 * math.cos(math.radians(180.0 * k / 12.0)), -245.0 + 12.5 * math.sin(math.radians(180.0 * k / 12.0))) for k in range(13)]
    det_x_pts = [(0.0, -245.0)] + arc_drip + [(325.0, -245.0), (325.0, -220.0), (950.0, -220.0 - 625.0 * sl_x), (950.0, -950.0 * sl_x), (450.0, -450.0 * sl_x), (450.0, 320.0), (0.0, 320.0)]
    v_dt.poly(det_x_pts, closed=True, layer="CONC_CUT")
    v_dt.seg(0.0, 0.0, 450.0, -450.0 * sl_x, layer="CONC_HIDDEN")  # construction joint line
    v_dt.zig_zag_break(950.0, -290.0, 950.0, 80.0)
    v_dt.zig_zag_break(-40.0, 320.0, 490.0, 320.0)
    v_dt.dim_h(0.0, 150.0, -410.0, -245.0)
    v_dt.dim_h(175.0, 325.0, -410.0, -245.0)
    v_dt.dim_v(420.0, -245.0, -220.0, 325.0)
    v_dt.dim_v(-170.0, -245.0, 0.0, 0.0)
    v_dt.leader(225.0, -225.0 * sl_x, 560.0, 140.0, ["CONST. JOINT"], side="R")
    v_dt.view_title(480.0, -640.0, "DETAIL 'X' (R=12.5 DRIP)", "(SCALE 1:30)", title_h_paper=2.05)

    # 4B. SEPARATE SECTION D-D (WITH Monolithic `300 (SQ.)` End Diaphragm: `530 (SQ.) | 300 (SQ.) | 570 (SQ.)` + Hatched EJ Pocket!)
    dy_dd = -1820.0
    v_dt.poly([
        (0.0, dy_dd - t_dk_end), (530.0, dy_dd - t_dk_end), (530.0, dy_dd - t_dk_end - 450.0),
        (830.0, dy_dd - t_dk_end - 450.0), (830.0, dy_dd - t_dk_end), (830.0 + L_hk, dy_dd - t_dk),
        (2050.0, dy_dd - t_dk), (2050.0, dy_dd), (180.0, dy_dd), (180.0, dy_dd - 130.0), (0.0, dy_dd - 130.0),
    ], closed=True, layer="CONC_CUT")
    ej_d = [(0.0, dy_dd - 130.0), (180.0, dy_dd - 130.0), (180.0, dy_dd), (0.0, dy_dd)]
    v_dt.poly(ej_d, closed=True, layer="CONC_EDGE")
    v_dt.ansi31_hatch_poly(ej_d, pitch_paper=0.95)
    v_dt.zig_zag_break(470.0, dy_dd - t_dk_end - 450.0, 890.0, dy_dd - t_dk_end - 450.0)
    v_dt.zig_zag_break(2050.0, dy_dd - t_dk - 90.0, 2050.0, dy_dd + 90.0)
    v_dt.centerline(680.0, dy_dd - t_dk_end - 520.0, 680.0, dy_dd + 240.0)
    v_dt.dim_h(0.0, 530.0, dy_dd + 220.0, dy_dd)
    v_dt.dim_h(530.0, 830.0, dy_dd + 220.0, dy_dd)
    v_dt.dim_h(830.0, 830.0 + L_hk, dy_dd + 220.0, dy_dd)
    v_dt.dim_v(-170.0, dy_dd - t_dk_end, dy_dd, 0.0)
    v_dt.leader(90.0, dy_dd - 65.0, 950.0, dy_dd + 440.0, ["POCKET FOR EXP. GAP", "(CONFIRM W/ MFR.)"], side="R")
    v_dt.view_title(1000.0, dy_dd - t_dk_end - 660.0, "SECTION D-D (WITH DIAPH.)", "(SCALE 1:30)", title_h_paper=2.05)

    # 4C. SEPARATE SECTION E-E (WITHOUT Diaphragm: `830 (SQ.) | 570 (SQ.)` + Hatched EJ Pocket!)
    dy_ee = -3780.0
    v_dt.poly([
        (0.0, dy_ee - t_dk_end), (830.0, dy_ee - t_dk_end), (830.0 + L_hk, dy_ee - t_dk),
        (2050.0, dy_ee - t_dk), (2050.0, dy_ee), (180.0, dy_ee), (180.0, dy_ee - 130.0), (0.0, dy_ee - 130.0),
    ], closed=True, layer="CONC_CUT")
    ej_e = [(0.0, dy_ee - 130.0), (180.0, dy_ee - 130.0), (180.0, dy_ee), (0.0, dy_ee)]
    v_dt.poly(ej_e, closed=True, layer="CONC_EDGE")
    v_dt.ansi31_hatch_poly(ej_e, pitch_paper=0.95)
    v_dt.zig_zag_break(2050.0, dy_ee - t_dk - 90.0, 2050.0, dy_ee + 90.0)
    v_dt.dim_h(0.0, 830.0, dy_ee - t_dk_end - 220.0, dy_ee - t_dk_end)
    v_dt.dim_h(830.0, 830.0 + L_hk, dy_ee - t_dk_end - 220.0, dy_ee - t_dk)
    v_dt.dim_v(-170.0, dy_ee - t_dk_end, dy_ee, 0.0)
    v_dt.dim_v(2220.0, dy_ee - t_dk, dy_ee, 2050.0)
    v_dt.view_title(1000.0, dy_ee - t_dk_end - 520.0, "SECTION E-E (AT CANTILEVER)", "(SCALE 1:30)", title_h_paper=2.05)

    # =========================================================================
    # VIEW 5: COMPLETE NOTES & CONSTRUCTION METHODOLOGY (Bottom-Right)
    # =========================================================================
    notes_t01 = [
        "ALL DIMENSIONS ARE IN MILLIMETERS UNLESS SHOWN OTHERWISE. WRITTEN DIMENSIONS SHALL GOVERN; DO NOT SCALE.",
        "THIS DRAWING SHALL BE READ IN CONJUNCTION WITH ALL RELEVANT REINFORCEMENT, BEARING & SUBSTRUCTURE DRAWINGS.",
        "RECESS FOR EXPANSION JOINT SHALL BE PROVIDED AS PER APPROVED EXPANSION JOINT MANUFACTURER SPECIFICATION.",
        f"LOCATION OF {int(P['jack_capacity_t'])}t HYDRAULIC JACKS (SHOWN THUS [UP-ARROW] AT {int(P['jack_offset_from_girder_mm'])}mm FROM GIRDER CL) SHALL BE DISTINCTLY ETCHED ON CROSS GIRDERS & ABUTMENT CAPS.",
        f"CONCRETE GRADES: a) PRECAST GIRDER = {P['concrete_girder']}; b) CAST-IN-SITU DECK & CROSS GIRDER = {P['concrete_deck']}; c) CRASH BARRIER = {P['concrete_barrier']}.",
        "CONSTRUCTION SEQUENCE: (1) CAST PRECAST GIRDER AT DAY 0; (2) PLACE ON PERMANENT BEARINGS AFTER 21 DAYS OR 35 MPa; (3) PROVIDE BOTTOM-BULB SUPPORT SHUTTERING & CAST DIAPHRAGMS & DECK SLAB.",
    ]
    sheet.draw_notes_block(475.0, 224.0, notes_t01, title="NOTES & CONSTRUCTION METHODOLOGY:-", max_chars=82, line_step_mm=3.55, h_txt=1.70)

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-TBM-GAD-01"
    sk_str = f"SKEW {sk_deg:.0f} DEG" if abs(sk_deg) > 0.5 else "SQUARE"
    tb["sheet_title"] = f"GENERAL ARRANGEMENT OF COMPOSITE\nRCC T-GIRDER SUPERSTRUCTURE ({sk_str})\n(SPAN {L_exp_sk/1000.0:.2f}m, WIDTH {W/1000.0:.1f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized RCC T-Girder Sheet 01 (General Arrangement)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="01_RCC_TGirder_SH01_General_Arrangement_Skew_DetailX_EndThickening")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_rcc_tgirder_sh01(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
