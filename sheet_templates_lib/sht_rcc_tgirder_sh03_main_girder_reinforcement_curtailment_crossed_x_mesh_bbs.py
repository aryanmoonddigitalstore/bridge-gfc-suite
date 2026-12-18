# -*- coding: utf-8 -*-
"""Standardized Sheet Template: RCC T-Girder Bridge — Sheet 03 Main Girder Reinforcement (`K-293` / `K-295` / `K-296` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_rcc_tgirder_sh03_main_girder_reinforcement_curtailment_crossed_x_mesh_bbs.py`
  - Bridge Type : Precast / Composite RCC T-Girder Bridge (`TBEAM`)
  - Sheet Role  : Sheet 03 — Main Girder Complete 20-Mark Reinforcement (Exact `2253/4506` Curtailments, Dashed Internal Profile & Skewed End Diaphragm, All 4 Cut Flags `A-A..D-D`, Web Plan `09` Crisp X-Crossover Across CL Inside Concrete, True Hourglass Crossed-X `05/5a` Enclosing Tier-1 & Tier-2 Strictly Inside Concrete + Inverted Crossed-X `12/12a` Projecting Into 2.5% Deck + Both `11` & `10a` in Sec C-C + Clean `7a/13a` in Sec D-D, Pure `1:10` Mesh `MA`, Exact BBS Shapes/Lengths & Complete 11-Point Notes)
  - Reference   : `003 Reinforcement Details.dxf` (`56/56` HD sub-crops audited, `K-299` 1-to-1 upgraded!)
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
    compute_tbeam_derived,
)


def _draw_tgirder_rebar_xsec(vp, ox: float, *, sec_tag: str, zone: str, P: dict[str, Any], G: dict[str, float]) -> None:
    """Draws 1:20 Main T-Girder Rebar Section (`A-A..D-D`) with 2.5% crossfall, true hourglass crossed-X `05/5a` & `12/12a`, and exact tangential dots!"""
    D_gir = float(P["D_girder_mm"])
    t_dk = float(P["t_deck_mm"])
    B_tf, tf_cl = float(P["B_tf_mm"]), float(P["tf_cl_h_mm"])
    bw, B_bf = float(P["b_w_mid_mm"]), float(P["B_bf_mm"])
    bf_h, bf_sp = float(P["bf_vert_h_mm"]), float(P["bf_splay_h_mm"])
    th_m, th_e = float(P["h_th_mid_mm"]), G["h_th_end"]
    dt_tf = 0.5 * B_tf * (float(P["crossfall_pct"]) / 100.0)  # 10mm -> 140 left, 160 right!
    yl_tf, yr_tf = D_gir - dt_tf, D_gir + dt_tf
    c = 40.0
    h_proj = 145.0

    if zone == "end":
        w_web = B_bf
        pts = [
            (ox - 0.5 * B_bf, 0.0), (ox + 0.5 * B_bf, 0.0), (ox + 0.5 * B_bf, D_gir - tf_cl - th_e),
            (ox + 0.5 * B_tf, D_gir - tf_cl), (ox + 0.5 * B_tf, yr_tf), (ox - 0.5 * B_tf, yl_tf),
            (ox - 0.5 * B_tf, D_gir - tf_cl), (ox - 0.5 * B_bf, D_gir - tf_cl - th_e),
        ]
    else:
        w_web = 0.5 * (B_bf + bw) if zone == "flare" else bw
        pts = [
            (ox - 0.5 * B_bf, 0.0), (ox + 0.5 * B_bf, 0.0), (ox + 0.5 * B_bf, bf_h),
            (ox + 0.5 * w_web, bf_h + bf_sp), (ox + 0.5 * w_web, D_gir - tf_cl - th_m),
            (ox + 0.5 * B_tf, D_gir - tf_cl), (ox + 0.5 * B_tf, yr_tf), (ox - 0.5 * B_tf, yl_tf),
            (ox - 0.5 * B_tf, D_gir - tf_cl), (ox - 0.5 * w_web, D_gir - tf_cl - th_m),
            (ox - 0.5 * w_web, bf_h + bf_sp), (ox - 0.5 * B_bf, bf_h),
        ]
    vp.poly(pts, closed=True, layer="CONC_CUT")
    # Sloped 2.5% cast-in-situ deck slab outline + dashed DECK SLAB REINFT.
    sl_c = float(P["crossfall_pct"]) / 100.0
    vp.poly([
        (ox - 540.0, D_gir - 540.0 * sl_c), (ox + 540.0, D_gir + 540.0 * sl_c),
        (ox + 540.0, D_gir + 540.0 * sl_c + t_dk), (ox - 540.0, D_gir - 540.0 * sl_c + t_dk),
    ], closed=True, layer="CONC_HIDDEN")
    vp.rebar_poly([(ox - 510.0, D_gir - 510.0 * sl_c + t_dk - 45.0), (ox + 510.0, D_gir + 510.0 * sl_c + t_dk - 45.0)], dashed=True)
    vp.rebar_poly([(ox - 510.0, D_gir - 510.0 * sl_c + 45.0), (ox + 510.0, D_gir + 510.0 * sl_c + 45.0)], dashed=True)

    # Closed 135-deg vertical shear stirrup (`10`, `11`; in FLARE `C-C` draw BOTH outer `11` AND inner `10a`!)
    vp.rebar_stirrup_135(ox - 0.5 * w_web + c, c, w_web - 2.0 * c, D_gir + h_proj - c)
    if zone == "flare":
        vp.rebar_stirrup_135(ox - 0.5 * bw + c, c + 6.0, bw - 2.0 * c, D_gir + h_proj - c - 12.0)

    # CRITICAL FIX: TRUE HOURGLASS CROSSED-X BOTTOM-BULB CONFINEMENT (`05`/`5a`) — ENCLOSING BOTH TIER-1 & TIER-2 STRICTLY INSIDE CONCRETE!
    if zone != "end":
        xb_o = 0.5 * B_bf - c
        xb_w = max(45.0, 0.5 * w_web - c - 10.0)
        y_b_sh = bf_h - 12.0  # stays strictly inside vertical bulb sides enclosing Tier-2 at y=136!
        y_b_cr = bf_h + bf_sp + 20.0
        vp.rebar_poly([
            (ox - xb_w + 35.0, y_b_cr + 125.0), (ox - xb_w, y_b_cr + 150.0), (ox - xb_w, y_b_cr),
            (ox + xb_o, y_b_sh), (ox + xb_o, c), (ox - xb_o, c), (ox - xb_o, y_b_sh),
            (ox + xb_w, y_b_cr), (ox + xb_w, y_b_cr + 150.0), (ox + xb_w - 35.0, y_b_cr + 125.0),
        ], layer="REBAR_STIR")

    # CRITICAL FIX: TRUE INVERTED HOURGLASS CROSSED-X TOP-FLANGE CONFINEMENT (`12`/`12a`) PROJECTING UP INTO 2.5% DECK SLAB!
    xt_o = 0.5 * B_tf - c
    xt_w = max(45.0, 0.5 * w_web - c - 12.0)
    y_t_fl = D_gir - tf_cl + c - 6.0
    y_t_cr = D_gir - tf_cl - th_m - 10.0
    vp.rebar_poly([
        (ox - xt_w + 35.0, y_t_cr - 225.0), (ox - xt_w, y_t_cr - 250.0), (ox - xt_w, y_t_cr),
        (ox + xt_o, y_t_fl), (ox + xt_o, yr_tf + h_proj), (ox - xt_o, yl_tf + h_proj),
        (ox - xt_o, y_t_fl), (ox + xt_w, y_t_cr), (ox + xt_w, y_t_cr - 250.0), (ox + xt_w - 35.0, y_t_cr - 225.0),
    ], layer="REBAR_STIR")

    # Double-180-deg top horizontal tie (`13`/`13a`)
    y13 = D_gir - c - 26.0
    vp.rebar_poly([
        (ox - xt_o + 55.0, y13 - 30.0), (ox - xt_o, y13 - 30.0), (ox - xt_o, y13),
        (ox + xt_o, y13), (ox + xt_o, y13 - 30.0), (ox + xt_o - 55.0, y13 - 30.0),
    ], layer="REBAR_STIR")

    # Non-uniform 6-bar bottom Tier 1 (`01`: `72 + 80 + 83 + 155 + 83 + 80 + 72 = 625mm`) + Hatched `32Ø` Horizontal Spacer + Tier 2!
    scale_bf = B_bf / 625.0
    xs_rel = [v * scale_bf for v in (-240.5, -160.5, -77.5, 77.5, 160.5, 240.5)]
    y_t1, y_t2 = 72.0, 136.0
    for xr in xs_rel:
        vp.rebar_dot(ox + xr, y_t1, 32.0)
    vp.rect(ox - 0.5 * B_bf + 56.0, 96.0, B_bf - 112.0, 16.0, layer="REBAR_STIR")  # Hatched 32 DIA SPACER BAR!
    t2_idxs = [0, 5] if zone in ("end", "flare") else ([0, 2, 3, 5] if zone == "qtr" else [0, 1, 2, 3, 4, 5])
    for idx_b in t2_idxs:
        vp.rebar_dot(ox + xs_rel[idx_b], y_t2, 32.0)

    # Top flange bars (`06/6a` = 6 nos) & clean haunch bars (`07/7a` = 4 nos strictly inside concrete & `13a` hooks!)
    t_top = vp.rebar_dot_row(ox - 0.5 * B_tf + 62.0, D_gir - c - 14.0, ox + 0.5 * B_tf - 62.0, D_gir - c - 14.0, 6, 12.0)
    if zone == "end":
        # Section D-D End Block: `7a` cleanly at `±(0.5*B_tf-62)` inside `13a` 180° hooks + inner pair inside `11` stirrup (ZERO splay clash!)
        t_hch = [
            (ox - 0.5 * B_tf + 62.0, D_gir - tf_cl + 45.0),
            (ox - 0.5 * B_bf + 85.0, D_gir - tf_cl - 28.0),
            (ox + 0.5 * B_bf - 85.0, D_gir - tf_cl - 28.0),
            (ox + 0.5 * B_tf - 62.0, D_gir - tf_cl + 45.0),
        ]
    else:
        t_hch = [
            (ox - 0.5 * B_tf + 68.0, D_gir - tf_cl + 46.0),
            (ox - 0.5 * w_web - 30.0, D_gir - tf_cl - 20.0),
            (ox + 0.5 * w_web + 30.0, D_gir - tf_cl - 20.0),
            (ox + 0.5 * B_tf - 68.0, D_gir - tf_cl + 46.0),
        ]
    for px, py in t_hch:
        vp.rebar_dot(px, py, 10.0)

    # Web skin bars (`08`/`09`; in FLARE `C-C` draw BOTH outer `09` AND inner `08` rows!)
    vp.rebar_dot_row(ox - 0.5 * w_web + c + 16.0, bf_h + bf_sp + 80.0, ox - 0.5 * w_web + c + 16.0, D_gir - tf_cl - th_m - 80.0, 5, 10.0)
    w_r = vp.rebar_dot_row(ox + 0.5 * w_web - c - 16.0, bf_h + bf_sp + 80.0, ox + 0.5 * w_web - c - 16.0, D_gir - tf_cl - th_m - 80.0, 5, 10.0)
    if zone == "flare":
        vp.rebar_dot_row(ox - 0.5 * bw + c + 16.0, bf_h + bf_sp + 95.0, ox - 0.5 * bw + c + 16.0, D_gir - tf_cl - th_m - 95.0, 5, 10.0)
        vp.rebar_dot_row(ox + 0.5 * bw - c - 16.0, bf_h + bf_sp + 95.0, ox + 0.5 * bw - c - 16.0, D_gir - tf_cl - th_m - 95.0, 5, 10.0)

    # Complete active mark callouts per section + left `72/64` & bottom `625` dims!
    if zone == "mid":
        vp.bar_callout(t_top[-1][0], t_top[-1][1], ox + 560.0, D_gir + 220.0, "06", "6-T10 TOP", side="R", h_paper=1.62)
        vp.bar_callout(t_hch[-1][0], t_hch[-1][1], ox + 560.0, D_gir - 150.0, "07", "4-T10 HAUNCH", side="R", h_paper=1.62)
        vp.bar_callout(ox - xt_o, y13, ox - 560.0, D_gir - 40.0, "13", "T10@200 LINK", side="L", h_paper=1.62)
        vp.bar_callout(ox - 0.5 * w_web + c, 0.62 * D_gir, ox - 560.0, 0.62 * D_gir, "10", "2L-T10@200", side="L", h_paper=1.62)
        vp.bar_callout(ox + xs_rel[4], y_t2, ox + 540.0, 210.0, "2b", "2-T32 T2 MID", side="R", h_paper=1.62)
        vp.bar_callout(ox + xt_o, yr_tf + h_proj, ox - 560.0, D_gir + 240.0, "12", "T10@200 X-TOP", side="L", h_paper=1.62)
        vp.bar_callout(ox + 0.5 * B_bf - c, c + 45.0, ox + 540.0, -40.0, "05", "T10@200 X-BULB", side="R", h_paper=1.62)
    elif zone == "qtr":
        vp.bar_callout(ox + xs_rel[3], y_t2, ox + 540.0, 190.0, "2a", "2-T32 T2 INR", side="R", h_paper=1.62)
        vp.bar_callout(w_r[2][0], w_r[2][1], ox + 500.0, 0.52 * D_gir, "08", "T10@200 EF", side="R", h_paper=1.62)
        vp.bar_callout(ox - 0.5 * w_web + c, 0.62 * D_gir, ox - 540.0, 0.62 * D_gir, "10", "2L-T10@200", side="L", h_paper=1.62)
        vp.leader(ox + 56.0, 104.0, ox - 540.0, 110.0, ["32 DIA SPACER", "@1000 C/C"], side="L", h_paper=1.45)
    elif zone == "flare":
        vp.bar_callout(ox - xt_o, y13, ox - 560.0, D_gir - 40.0, "13a", "T10@100 LINK", side="L", h_paper=1.62)
        vp.bar_callout(ox - 0.5 * w_web + c, 0.62 * D_gir, ox - 560.0, 0.62 * D_gir, "11", "(11)+(10a)", side="L", h_paper=1.62)
        vp.bar_callout(ox + 0.5 * bw - c, 0.48 * D_gir, ox + 540.0, 0.48 * D_gir, "10a", "2L-T16 INR", side="R", h_paper=1.62)
        vp.bar_callout(ox + xt_o, yr_tf + h_proj, ox + 560.0, D_gir + 220.0, "12a", "T10@100 X-TOP", side="R", h_paper=1.62)
        vp.bar_callout(ox + 0.5 * B_bf - c, c + 45.0, ox + 540.0, 180.0, "5a", "T10@100 X-BULB", side="R", h_paper=1.62)
    elif zone == "end":
        vp.bar_callout(t_top[-1][0], t_top[-1][1], ox + 560.0, D_gir + 220.0, "6a", "6-T12 END TOP", side="R", h_paper=1.62)
        vp.bar_callout(t_hch[-1][0], t_hch[-1][1], ox + 560.0, D_gir - 150.0, "7a", "4-T10 END HCH", side="R", h_paper=1.62)
        vp.bar_callout(w_r[2][0], w_r[2][1], ox + 540.0, 0.52 * D_gir, "09", "T10@200 END EF", side="R", h_paper=1.62)
        vp.bar_callout(ox + xs_rel[5], y_t2, ox + 540.0, 210.0, "02", "2-T32 T2 FULL", side="R", h_paper=1.62)
        vp.bar_callout(ox + xs_rel[5], y_t1, ox + 540.0, -40.0, "01", "6-T32 T1 FULL", side="R", h_paper=1.62)
        vp.dim_v(ox - 0.5 * B_bf - 180.0, 0.0, y_t1, ox - 0.5 * B_bf, short_outboard=True)
        vp.dim_v(ox - 0.5 * B_bf - 180.0, y_t1, y_t2, ox - 0.5 * B_bf, short_outboard=True)

    vp.dim_h(ox - 0.5 * B_bf, ox + 0.5 * B_bf, -195.0, 0.0)
    vp.view_title(ox, -440.0, sec_tag, "(SCALE 1:22)", title_h_paper=2.15)


def build_rcc_tgirder_sh03(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "03_RCC_TGirder_SH03_Main_Girder_Reinforcement_Curtailments_CrossedX_Mesh_BBS",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized RCC T-Girder Sheet 03 (Main Girder Complete 20-Mark Reinforcement & Vector BBS)."""
    P = _deep_merge(TBEAM_DEFAULT_PARAMS, params)
    G = compute_tbeam_derived(P)
    L_gir = G["L_gir"]
    L_half = 0.5 * L_gir
    L_eb, L_fl, L_mid = G["L_eb"], G["L_flare"], G["L_mid"]
    c_sk, t_sk = G["cos_sk"], G["tan_sk"]
    ovh = float(P["girder_overhang_brg_mm"])
    D_gir = float(P["D_girder_mm"])
    B_tf, bw, B_bf = float(P["B_tf_mm"]), float(P["b_w_mid_mm"]), float(P["B_bf_mm"])
    tf_h, bf_h, bf_sp = float(P["tf_cl_h_mm"]), float(P["bf_vert_h_mm"]), float(P["bf_splay_h_mm"])
    th_m, th_e = float(P["h_th_mid_mm"]), G["h_th_end"]
    dia_t = float(P["diaphragm_thk_mm"])
    dx_dia = 0.5 * dia_t / c_sk  # ~167 mm
    c = 40.0

    # EXACT Curtailment Math (`x_2a_0 = 2753`, `z_2a = 6759`, `z_2b = 4506`, `x_2b_0 = 5006` -> `2253` & `4506`!)
    x_2a_0 = L_eb + L_fl
    z_2a = round(L_half - x_2a_0)
    z_2b = round(L_mid / 3.0)
    x_2b_0 = L_half - z_2b

    sheet = ConsultantSheet(sheet_id="RCC_TGIRDER_SH03_REINF", paper="A1", base_scale=35.0)

    # =========================================================================
    # VIEW 1: HALF ELEVATION (Internal Dashed Profile, Skewed Diaphragm, All 4 Cuts D-D..A-A, Exact Curtailments!)
    # =========================================================================
    sc_el = max(35.0, L_half / 285.0)
    v_el = sheet.add_viewport(
        "Half_Elevation_Main_Girder_Reinforcement",
        origin_paper_mm=(34.0, 482.0),
        view_scale=sc_el,
        crop_box_paper_mm=(12.0, 382.0, 550.0, 582.0),
    )
    v_el.poly([(0.0, 0.0), (L_half, 0.0), (L_half, D_gir), (0.0, D_gir)], closed=False, layer="CONC_CUT")
    v_el.seg(0.0, 0.0, 0.0, D_gir, layer="CONC_CUT")
    # Dashed internal girder profile (top flange soffit, haunch, bottom bulb 250/400, dashed skewed End Diaphragm at ovh ± 167, flare dividers!)
    v_el.seg(0.0, D_gir - tf_h, L_half, D_gir - tf_h, layer="CONC_HIDDEN")
    v_el.seg(0.0, D_gir - tf_h - th_e, L_eb, D_gir - tf_h - th_e, layer="CONC_HIDDEN")
    v_el.seg(L_eb, D_gir - tf_h - th_e, L_eb + L_fl, D_gir - tf_h - th_m, layer="CONC_HIDDEN")
    v_el.seg(L_eb + L_fl, D_gir - tf_h - th_m, L_half, D_gir - tf_h - th_m, layer="CONC_HIDDEN")
    v_el.seg(0.0, bf_h, L_half, bf_h, layer="CONC_HIDDEN")
    v_el.seg(L_eb, bf_h, L_eb + L_fl, bf_h + bf_sp, layer="CONC_HIDDEN")
    v_el.seg(L_eb + L_fl, bf_h + bf_sp, L_half, bf_h + bf_sp, layer="CONC_HIDDEN")
    v_el.rect(ovh - dx_dia, bf_h, 2.0 * dx_dia, D_gir - bf_h, layer="CONC_HIDDEN")
    v_el.seg(L_eb, 0.0, L_eb, D_gir - tf_h, layer="CONC_HIDDEN")
    v_el.seg(L_eb + L_fl, bf_h, L_eb + L_fl, D_gir - tf_h, layer="CONC_HIDDEN")

    v_el.centerline(ovh, -380.0, ovh, D_gir + 640.0)
    v_el.text(ovh, D_gir + 690.0, "CL OF BEARING", h_paper=1.75, align="BC")
    v_el.centerline(L_half, -380.0, L_half, D_gir + 720.0)
    v_el.seg(L_half - 120.0, D_gir + 620.0, L_half + 120.0, D_gir + 620.0, layer="CONC_CUT")
    v_el.seg(L_half - 120.0, D_gir + 500.0, L_half + 120.0, D_gir + 500.0, layer="CONC_CUT")
    v_el.text(L_half, D_gir + 780.0, "CL OF SYMM.", h_paper=1.80, layer="TEXT_BOLD", align="BC")

    # ALL 4 bold section cut arrows (`D-D`, `C-C`, `B-B`, `A-A` looking LEFT top & bottom!)
    for xc_s, lbl_s in ((1050.0, "D"), (L_eb + 0.5 * L_fl, "C"), (x_2b_0 - 700.0, "B"), (L_half - 1100.0, "A")):
        v_el.section_cut_arrow(xc_s, D_gir + 360.0, lbl_s, dir_dx=-1.0, dir_dy=0.0)
        v_el.section_cut_arrow(xc_s, -220.0, lbl_s, dir_dx=-1.0, dir_dy=0.0)

    # Bottom Tier 1 `01`, Tier 2 `02` (w/ `400 TYP.` left U-return dim) + Splayed `1200mm` Curtailments `2a` & `2b`!
    v_el.rebar_poly([(c, 472.0), (c, 72.0), (L_half, 72.0)])
    v_el.rebar_poly([(c + 34.0, 536.0), (c + 34.0, 136.0), (L_half, 136.0)])
    v_el.rebar_poly([(x_2a_0 - 1200.0, 225.0), (x_2a_0, 136.0), (L_half, 136.0)], start_slash_45=True)
    v_el.rebar_poly([(x_2b_0 - 1200.0, 225.0), (x_2b_0, 136.0), (L_half, 136.0)], start_slash_45=True)
    v_el.dim_v(-220.0, 72.0, 472.0, c, suffix="(TYP.)")

    # 2 Horizontal Top Levels (`6a`/`06` AND `7a`/`07` w/ `1000mm` splayed laps!) + `08` starting at `L_eb` overlapping `09` across flare + `1500`!
    v_el.rebar_poly([(c, D_gir - 350.0), (c, D_gir - 54.0), (L_eb + L_fl + 800.0, D_gir - 54.0)], end_slash_45=True)       # 6a
    v_el.rebar_poly([(L_eb + L_fl - 200.0, D_gir - 80.0), (L_half, D_gir - 54.0)], start_slash_45=True)                  # 06
    v_el.rebar_poly([(c + 30.0, D_gir - 380.0), (c + 30.0, D_gir - 115.0), (L_eb + L_fl + 800.0, D_gir - 115.0)], end_slash_45=True)  # 7a
    v_el.rebar_poly([(L_eb + L_fl - 200.0, D_gir - 142.0), (L_half, D_gir - 115.0)], start_slash_45=True)                # 07
    v_el.rebar_poly([(c, 0.54 * D_gir), (L_eb + L_fl + 1500.0, 0.54 * D_gir)], end_slash_45=True)                        # 09
    v_el.rebar_poly([(L_eb, 0.59 * D_gir), (L_half, 0.59 * D_gir)], start_slash_45=True)                                 # 08

    # Stirrups & Crossed-X range arrows (`11`, `(11)+(10a)`, `10`, `12a`, `12`, `5a`, `05` — ZERO leader slashes!)
    xm1, xm2, xm3 = 0.5 * L_eb, L_eb + 0.5 * L_fl, 0.5 * (L_eb + L_fl + L_half)
    for xm_s in (xm1, xm2, xm3):
        v_el.rebar_poly([(xm_s, c), (xm_s, D_gir + 135.0)], layer="REBAR_STIR")
    v_el.range_arrow((80.0, 0.78 * D_gir), (L_eb, 0.78 * D_gir), cross_pt=(xm1, 0.78 * D_gir), mark="11", desc="2L-T16@100", elbow_pt=(xm1 + 120.0, D_gir + 820.0), side="R")
    v_el.range_arrow((L_eb, 0.78 * D_gir), (L_eb + L_fl, 0.78 * D_gir), cross_pt=(xm2, 0.78 * D_gir), mark="10a", desc="(11)+(10a)", elbow_pt=(xm2 + 120.0, D_gir + 1140.0), side="R")
    v_el.range_arrow((L_eb + L_fl, 0.78 * D_gir), (L_half, 0.78 * D_gir), cross_pt=(xm3, 0.78 * D_gir), mark="10", desc="2L-T10@200", elbow_pt=(xm3, D_gir + 640.0), side="R")
    v_el.range_arrow((80.0, D_gir - 185.0), (L_eb + L_fl, D_gir - 185.0), cross_pt=(xm1 + 350.0, D_gir - 185.0), mark="12a", desc="T10@100 X-TOP", elbow_pt=(xm1 - 450.0, D_gir + 560.0), side="L")
    v_el.range_arrow((L_eb + L_fl, D_gir - 185.0), (L_half, D_gir - 185.0), cross_pt=(xm3 + 1200.0, D_gir - 185.0), mark="12", desc="T10@200 X-TOP", elbow_pt=(xm3 + 1650.0, D_gir + 640.0), side="R")
    v_el.range_arrow((L_eb, 290.0), (L_eb + L_fl, 290.0), cross_pt=(xm2, 290.0), mark="5a", desc="T10@100", elbow_pt=(xm2 - 220.0, -520.0), side="L")
    v_el.range_arrow((L_eb + L_fl, 290.0), (L_half, 290.0), cross_pt=(xm3, 290.0), mark="05", desc="T10@200", elbow_pt=(xm3 + 450.0, -520.0), side="R")

    # 2-Layer Bearing Mesh Type-A (6 dots + leader under bearing!)
    for ym_a in (48.0, 92.0):
        v_el.rebar_poly([(ovh - 225.0, ym_a), (ovh + 225.0, ym_a)], layer="REBAR_STIR")
        v_el.rebar_dot_row(ovh - 190.0, ym_a, ovh + 190.0, ym_a, 6, 8.0)
    v_el.leader(ovh, 48.0, ovh + 180.0, -560.0, ["MESH REINF. TYPE-A", "IN TWO LAYERS"], side="R", h_paper=1.45)

    # Clean non-colliding dims (`1200` curtailments, `1000` top lap, `1500` web lap, `2253` & `4506` exact!)
    v_el.dim_h(x_2a_0 - 1200.0, x_2a_0, 440.0, 225.0)
    v_el.dim_h(x_2b_0 - 1200.0, x_2b_0, 440.0, 225.0)
    v_el.dim_h(L_eb + L_fl - 200.0, L_eb + L_fl + 800.0, D_gir + 185.0, D_gir)
    v_el.dim_h(L_eb + L_fl, L_eb + L_fl + 1500.0, 0.59 * D_gir + 180.0, 0.59 * D_gir)
    v_el.dim_h(x_2a_0, x_2b_0, -340.0, 0.0)
    v_el.dim_h(x_2b_0, L_half, -340.0, 0.0)
    v_el.view_title(0.5 * L_half, -920.0, "HALF ELEVATION OF LONGITUDINAL GIRDER REINFORCEMENT", f"(SCALE 1:{int(round(sc_el))})", title_h_paper=2.40)

    # =========================================================================
    # VIEW 2: BULB & WEB END REINFORCEMENT PLANS (26° Skewed End Diaphragm + `09` Crisp X-Crossover Across CL!, 1:35)
    # =========================================================================
    v_pl = sheet.add_viewport(
        "Bulb_And_Web_End_Reinforcement_Plans",
        origin_paper_mm=(34.0, 326.0),
        view_scale=35.0,
        crop_box_paper_mm=(12.0, 212.0, 345.0, 378.0),
    )
    L_end_vis = L_eb + L_fl + 2200.0
    # 2A. BULB PLAN (y = 0) w/ 26° skewed End Diaphragm, dashed web flare & transverse stirrup ranges!
    v_pl.rect(0.0, -0.5 * B_bf, L_end_vis, B_bf, layer="CONC_CUT")
    v_pl.poly([(ovh - dx_dia - 360.0 * t_sk, 360.0), (ovh + dx_dia - 360.0 * t_sk, 360.0), (ovh + dx_dia + 360.0 * t_sk, -360.0), (ovh - dx_dia + 360.0 * t_sk, -360.0)], closed=True, layer="CONC_HIDDEN")
    for sgn in (-1.0, 1.0):
        v_pl.poly([(L_eb, sgn * 0.5 * B_bf), (L_eb + L_fl, sgn * 0.5 * bw), (L_end_vis, sgn * 0.5 * bw)], closed=False, layer="CONC_HIDDEN")
    for yr in (-240.0, -160.0, -78.0, 78.0, 160.0, 240.0):
        v_pl.rebar_poly([(c, yr), (L_end_vis, yr)])
    v_pl.range_arrow((80.0, 0.5 * B_bf + 190.0), (L_eb, 0.5 * B_bf + 190.0), cross_pt=(0.5 * L_eb, 0.5 * B_bf + 190.0), mark="11", elbow_pt=(0.5 * L_eb, 0.5 * B_bf + 420.0), side="R")
    v_pl.range_arrow((L_eb, 0.5 * B_bf + 190.0), (L_eb + L_fl, 0.5 * B_bf + 190.0), cross_pt=(L_eb + 0.5 * L_fl, 0.5 * B_bf + 190.0), mark="5a", desc="(11)+(10a)+(5a)", elbow_pt=(L_eb + 0.5 * L_fl, 0.5 * B_bf + 420.0), side="R")
    v_pl.zig_zag_break(L_end_vis, -0.5 * B_bf - 80.0, L_end_vis, 0.5 * B_bf + 80.0)
    v_pl.text(0.5 * L_end_vis, -0.5 * B_bf - 260.0, "PLAN SHOWING BULB REINF. AT END (SCALE 1:35)", h_paper=1.88, layer="TEXT_BOLD", align="TC")

    # 2B. WEB TOP PLAN (dy = -1950): CRITICAL FIX — Bar `09` crosses in CRISP X across centerline inside concrete, `08` runs straight to `L_eb`!
    dy_wp = -1950.0
    v_pl.poly([(0.0, dy_wp - 0.5 * B_bf), (L_eb, dy_wp - 0.5 * B_bf), (L_eb + L_fl, dy_wp - 0.5 * bw), (L_end_vis, dy_wp - 0.5 * bw), (L_end_vis, dy_wp + 0.5 * bw), (L_eb + L_fl, dy_wp + 0.5 * bw), (L_eb, dy_wp + 0.5 * B_bf), (0.0, dy_wp + 0.5 * B_bf)], closed=True, layer="CONC_CUT")
    v_pl.poly([(ovh - dx_dia - 360.0 * t_sk, dy_wp + 360.0), (ovh + dx_dia - 360.0 * t_sk, dy_wp + 360.0), (ovh + dx_dia + 360.0 * t_sk, dy_wp - 360.0), (ovh - dx_dia + 360.0 * t_sk, dy_wp - 360.0)], closed=True, layer="CONC_HIDDEN")
    for sgn in (-1.0, 1.0):
        # Bar `09`: straight along end block -> follows exact `1:6` flare -> CROSSES IN CRISP X across centerline to OPPOSITE face at `L_eb+L_fl+1500`!
        v_pl.rebar_poly([
            (c, dy_wp + sgn * (0.5 * B_bf - c)), (L_eb, dy_wp + sgn * (0.5 * B_bf - c)),
            (L_eb + L_fl, dy_wp + sgn * (0.5 * bw - c)), (L_eb + L_fl + 1500.0, dy_wp - sgn * (0.5 * bw - c)),
        ], end_slash_45=True)
        # Bar `08`: runs straight through flare ALL THE WAY TO `L_eb`!
        v_pl.rebar_poly([(L_eb, dy_wp + sgn * (0.5 * bw - c - 24.0)), (L_end_vis, dy_wp + sgn * (0.5 * bw - c - 24.0))], start_slash_45=True)
    v_pl.dim_h(0.0, ovh, dy_wp - 0.5 * B_bf - 280.0, dy_wp - 0.5 * B_bf)
    v_pl.dim_h(ovh, L_eb, dy_wp - 0.5 * B_bf - 280.0, dy_wp - 0.5 * B_bf)
    v_pl.dim_h(L_eb, L_eb + L_fl, dy_wp - 0.5 * B_bf - 280.0, dy_wp - 0.5 * bw)
    v_pl.dim_h(L_eb + L_fl, L_eb + L_fl + 1500.0, dy_wp - 0.5 * B_bf - 280.0, dy_wp - 0.5 * bw)
    v_pl.text(0.5 * L_end_vis, dy_wp - 0.5 * B_bf - 720.0, "PLAN SHOWING WEB FLARE REINF. AT END (SCALE 1:35)", h_paper=1.88, layer="TEXT_BOLD", align="TC")

    # =========================================================================
    # VIEW 3: 4 CROSS-SECTIONS A-A..D-D (1:22) & PURE 1:10 MESH TYPE-A (`37.5|5@75=375|37.5` inside `450`, NO outer box!)
    # =========================================================================
    v_sc = sheet.add_viewport(
        "Cross_Sections_AA_BB_CC_DD",
        origin_paper_mm=(45.0, 82.0),
        view_scale=22.0,
        crop_box_paper_mm=(12.0, 45.0, 452.0, 210.0),
    )
    _draw_tgirder_rebar_xsec(v_sc, 440.0, sec_tag="SECTION A-A (MID)", zone="mid", P=P, G=G)
    _draw_tgirder_rebar_xsec(v_sc, 2750.0, sec_tag="SECTION B-B (QTR)", zone="qtr", P=P, G=G)
    _draw_tgirder_rebar_xsec(v_sc, 5060.0, sec_tag="SECTION C-C (FLARE)", zone="flare", P=P, G=G)
    _draw_tgirder_rebar_xsec(v_sc, 7380.0, sec_tag="SECTION D-D (END)", zone="end", P=P, G=G)

    v_ma = sheet.add_viewport(
        "Mesh_Type_A_450x450_Bearing_Mesh",
        origin_paper_mm=(478.0, 102.0),
        view_scale=10.0,
        crop_box_paper_mm=(454.0, 45.0, 558.0, 210.0),
    )
    v_ma.serpentine_mesh(0.0, 0.0, 450.0, 450.0, pitch=75.0, edge=37.5, two_way=True)
    v_ma.dim_h(0.0, 37.5, 495.0, 450.0, outboard_side="L")
    v_ma.dim_h(37.5, 412.5, 495.0, 450.0, suffix="5@75")
    v_ma.dim_h(412.5, 450.0, 495.0, 450.0, outboard_side="R")
    v_ma.dim_h(0.0, 450.0, 585.0, 450.0)
    v_ma.dim_v(-95.0, 0.0, 450.0, 0.0)
    v_ma.bar_callout(450.0, 225.0, 515.0, 410.0, "MA", "8 DIA MESH TYPE-A\n(450x450 @ 75, 2-LY)", side="R", h_paper=1.62)
    v_ma.view_title(225.0, -150.0, "8 DIA MESH TYPE-A", "(SCALE 1:10)", title_h_paper=2.05)

    # =========================================================================
    # VIEW 4: COMPLETE 20-MARK VECTOR BBS (Ref-Exact Shapes/Lengths!) + `row_h=5.55` + 11 COMPLETE NOTES (Right Tower)
    # =========================================================================
    n_mid_200 = int(math.ceil(L_mid / 200.0)) + 1
    n_fl_100 = 2 * int(math.ceil(L_fl / 100.0))
    n_eb_100 = 2 * int(math.ceil(L_eb / 100.0))

    bbs_t03 = [
        {"mark": "01",  "dia": 32, "loc": "BOT T1 6 NOS",   "nos": 6,         "shape": "u_up",            "dims": f"400+{int(L_gir-80)}+400", "cut_len_mm": L_gir + 720},
        {"mark": "02",  "dia": 32, "loc": "BOT T2 2 NOS",   "nos": 2,         "shape": "u_up",            "dims": f"400+{int(L_gir-148)}+400", "cut_len_mm": L_gir + 652},
        {"mark": "2a",  "dia": 32, "loc": "BOT T2 INR 2N",  "nos": 2,         "shape": "straight",        "dims": f"1200+{int(2*z_2a)}+1200", "cut_len_mm": 2 * z_2a + 2400},
        {"mark": "2b",  "dia": 32, "loc": "BOT T2 MID 2N",  "nos": 2,         "shape": "straight",        "dims": f"1200+{int(2*z_2b)}+1200", "cut_len_mm": 2 * z_2b + 2400},
        {"mark": "05",  "dia": 10, "loc": "X-BULB @200",    "nos": n_mid_200, "shape": "pentagonal_bulb_stirrup", "dims": f"X-HOUSE {int(B_bf-80)}", "cut_len_mm": 1950},
        {"mark": "5a",  "dia": 10, "loc": "X-BULB @100",    "nos": n_fl_100,  "shape": "pentagonal_bulb_stirrup", "dims": "X-HOUSE VARY", "cut_len_mm": 2050},
        {"mark": "06",  "dia": 10, "loc": "TOP MID 6 NOS",  "nos": 6,         "shape": "straight",        "dims": f"{int(L_mid+400)}", "cut_len_mm": L_mid + 400},
        {"mark": "6a",  "dia": 12, "loc": "TOP END 2x6N",   "nos": 12,        "shape": "l_down_left",     "dims": f"300+{int(L_eb+L_fl+800)}", "cut_len_mm": L_eb + L_fl + 1100},
        {"mark": "07",  "dia": 10, "loc": "HAUNCH MID 4N",  "nos": 4,         "shape": "straight",        "dims": f"{int(L_mid+400)}", "cut_len_mm": L_mid + 400},
        {"mark": "7a",  "dia": 10, "loc": "HAUNCH END 2x4", "nos": 8,         "shape": "l_down_left",     "dims": f"250+{int(L_eb+L_fl+800)}", "cut_len_mm": L_eb + L_fl + 1050},
        {"mark": "08",  "dia": 10, "loc": "WEB EF @200",    "nos": 10,        "shape": "straight",        "dims": f"{int(L_gir-2*L_eb)}", "cut_len_mm": L_gir - 2 * L_eb},
        {"mark": "09",  "dia": 10, "loc": "END EF @200",    "nos": 20,        "shape": "straight",        "dims": f"{int(L_eb+L_fl+1500)} (X-LAP)", "cut_len_mm": L_eb + L_fl + 1520},
        {"mark": "10",  "dia": 10, "loc": "2L STIR @200",   "nos": n_mid_200, "shape": "stirrup_vertical","dims": f"{int(bw-80)}x{int(D_gir+105)}", "cut_len_mm": 2 * (bw + D_gir) + 180},
        {"mark": "10a", "dia": 16, "loc": "2L INR FLARE",   "nos": n_fl_100,  "shape": "stirrup_vertical","dims": f"{int(bw-80)}x{int(D_gir+120)}", "cut_len_mm": 4060},
        {"mark": "11",  "dia": 16, "loc": "2L END+FL @100", "nos": n_eb_100 + n_fl_100, "shape": "stirrup_vertical", "dims": f"VARYx{int(D_gir+105)}", "cut_len_mm": 2 * (B_bf + D_gir) + 220},
        {"mark": "12",  "dia": 10, "loc": "X-TOP @200",     "nos": n_mid_200, "shape": "crossed_shear_loop", "dims": f"X-TOP {int(B_tf-80)}", "cut_len_mm": 2780},
        {"mark": "12a", "dia": 10, "loc": "X-TOP @100",     "nos": n_fl_100 + n_eb_100, "shape": "crossed_shear_loop", "dims": f"X-TOP {int(B_tf-80)}", "cut_len_mm": 2780},
        {"mark": "13",  "dia": 10, "loc": "LINK @200",      "nos": n_mid_200, "shape": "link_180_both",   "dims": f"120+{int(B_tf-80)}+120", "cut_len_mm": B_tf + 160},
        {"mark": "13a", "dia": 10, "loc": "LINK @100",      "nos": n_fl_100 + n_eb_100, "shape": "link_180_both", "dims": f"120+{int(B_tf-80)}+120", "cut_len_mm": B_tf + 160},
        {"mark": "MA",  "dia": 8,  "loc": "MESH TYPE-A 2L", "nos": 4,         "shape": "serpentine_mesh", "dims": "450x450 @ 75 (2-WAY)", "cut_len_mm": 5680},
    ]

    yb_bbs, _ = sheet.draw_vector_bbs_table(
        564.0,
        575.0,
        bbs_t03,
        title="SCHEDULE OF MAIN T-GIRDER REINFORCEMENT (PER 1 GIRDER)",
        width_mm=263.0,
        row_h_mm=5.55,
        register_view_id="BBS_Schedule_Main_TGirder",
    )
    sheet.paper_text(564.0, yb_bbs - 4.0, "NOTE: BAR MARKS 03 & 04 NOT USED. FOR LIFTING HOOKS REFER AIC-TBM-GIR-04.", h_mm=1.50, layer="TEXT_BOLD", align="ML")
    sheet.draw_notes_block(
        564.0,
        yb_bbs - 9.0,
        [
            "ALL DIMENSIONS ARE IN MILLIMETERS. DO NOT SCALE DRAWINGS; FOLLOW WRITTEN DIMENSIONS.",
            f"CONCRETE GRADE: PRECAST GIRDER = {P['concrete_girder']}; CAST-IN-SITU DECK & DIAPHRAGM = {P['concrete_deck']}.",
            f"REINFORCEMENT: HYSD TMT BARS GRADE {P['rebar_grade']} (IS:1786). CLEAR COVER = 40mm (+10/-0mm).",
            "32mm DIA HORIZONTAL SPACER BARS @ 1000mm C/C SHALL SEPARATE TIER-1 (01) & TIER-2 (02, 2a, 2b) MAIN BARS.",
            "8mm DIA 2-WAY SERPENTINE MESH TYPE-A (450x450 @ 75, 2 LAYERS) SHALL BE PLACED ABOVE EACH BEARING.",
            "LAP LENGTH = K x 40*DIA (MAX 50% BARS LAPPED AT ANY SECTION); ANCHORAGE LENGTH >= 36*DIA (IRC:112).",
            "TOP SURFACE OF PRECAST GIRDER SHALL BE ROUGHENED (6mm AMPLITUDE) FOR COMPOSITE ACTION WITH DECK.",
            "CROSS-GIRDER THROUGH-WEB DOWEL HOLES SHALL BE PROVIDED AS PER AIC-TBM-XGR-05 BEFORE CONCRETING.",
            "STRAND LIFTING LUGS & METAL SADDLES SHALL BE INSTALLED AT C/L OF BEARINGS AS PER AIC-TBM-GIR-04.",
            "READ THIS DRAWING IN CONJUNCTION WITH AIC-TBM-GAD-01, AIC-TBM-GIR-02, AIC-TBM-XGR-05 & AIC-TBM-DCK-06.",
            "CURING OF PRECAST GIRDERS SHALL BE CARRIED OUT CONTINUOUSLY FOR MIN. 14 DAYS PER MoRTH SECTION 1700.",
        ],
        max_chars=82,
        line_step_mm=3.20,
        h_txt=1.50,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-TBM-GIR-03"
    tb["sheet_title"] = f"REINFORCEMENT DETAILS OF PRECAST\nRCC LONGITUDINAL MAIN T-GIRDER\n(GIRDER LENGTH = {L_gir/1000.0:.3f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized RCC T-Girder Sheet 03 (Main Girder Reinforcement)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="03_RCC_TGirder_SH03_Main_Girder_Reinforcement_Curtailments_CrossedX_Mesh_BBS")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_rcc_tgirder_sh03(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
