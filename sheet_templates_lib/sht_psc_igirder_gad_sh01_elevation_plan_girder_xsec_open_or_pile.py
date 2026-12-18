# -*- coding: utf-8 -*-
"""Standardized Sheet Template: PSC I-Girder Bridge — GAD Sheet 01 (`K-293`).

Filename Purpose (Self-Descriptive):
  `sht_psc_igirder_gad_sh01_elevation_plan_girder_xsec_open_or_pile.py`
  - Bridge Type : Precast Post-Tensioned PSC I-Girder Bridge (`PSCI`)
  - Sheet Role  : General Arrangement Drawing — Sheet 01 of 02 (`GAD SH-01`)
  - Views Drawn :
      1. Longitudinal Elevation of Proposed Bridge (`SCALE 1:200` default, auto-scales for long multi-span)
      2. Plan — Half Top Plan & Half Bottom Plan (`SCALE 1:200`, orthographically X-aligned with Elevation)
      3. Cross Section of PSC Girder — At Support & At Mid-Span (`SCALE 1:50` inset with live AutoCAD `DIMLFAC`)
      4. Standard Abbreviations `LEGEND:-`
      5. Full-Width Bottom Consultant Titleblock (`ISO A1 841x594 mm`)
  - Dynamic Structural Adaptations (100% Variable-Driven):
      * `foundation_type`: `"open_raft"` (tapered open/raft footing) <-> `"bored_pile"` (IRC:78 pile cap + bored piles)
      * `spans_exp_mm`   : 1-Span (`[45000]`) <-> Multi-Span (`[30000, 30000]`, `[25000, 45000, 25000]` -> auto-inserts Piers `P1..Pn-1` + twin spherical bearings)
      * `show_stone_pitching`: `True` (1.5:1 stone-pitched spill slope & quadrant cones) <-> `False` (clean canal/dry crossing without stone pitching)
  - Outputs     : True `1:1 mm` native AutoCAD `.dxf` + native AutoLISP `.lsp` + `350 DPI` monochrome PDF/PNG + `.ai_guide.json`.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[1]
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from sheet_templates_lib.sheet_cad_engine import ConsultantSheet, SheetViewport

DEFAULT_PARAMS: dict[str, Any] = {
    # Span & Superstructure Variables (mm)
    "spans_exp_mm": [45000.0],
    "e_brg_abut_mm": 750.0,
    "e_brg_pier_mm": 650.0,
    "ej_gap_mm": 40.0,
    "deck_width_mm": 8400.0,
    "carriageway_mm": 7500.0,
    "crash_barrier_w_mm": 450.0,
    "crash_barrier_h_mm": 950.0,
    "retaining_edge_w_mm": 300.0,
    "n_girders": 3,
    "girder_spacing_mm": 3000.0,
    "d_girder_mm": 2800.0,
    "deck_slab_mm": 220.0,
    "wearing_coat_mm": 65.0,
    "camber_pct": 2.5,
    "spout_spacing_mm": 5000.0,
    # Precast PSC I-Girder Section Variables (mm)
    "girder_profile": {
        "top_fl_w": 1000.0,
        "top_fl_h": 150.0,
        "top_haunch_h": 100.0,
        "top_lip_drop": 29.0,
        "web_w": 300.0,
        "bot_haunch_h": 200.0,
        "bot_fl_h": 250.0,
        "bot_fl_w": 900.0,
        "end_block_w": 900.0,
        "end_block_len": 1500.0,
        "flare_len": 1600.0,
        "end_cross_girder_w_mm": 400.0,
        "end_cross_girder_recess_mm": 380.0,
        "inter_diaphragm_w_mm": 300.0,
    },
    # Vertical Levels (Meters RL)
    "frl_m": 1552.568,
    "cap_top_m": 1549.046,
    "gl_m": 1546.803,
    "founding_m": 1542.803,
    "hfl_m": None,
    # Abutment, Pier & Approach Variables (mm)
    "t_shaft_mm": 1000.0,
    "h_cap_mm": 600.0,
    "cap_front_proj_mm": 100.0,
    "cap_rear_haunch_mm": 600.0,
    "t_dirt_wall_mm": 300.0,
    "corbel_proj_mm": 300.0,
    "corbel_depth_mm": 300.0,
    "approach_len_mm": 3500.0,
    "approach_thk_mm": 300.0,
    "approach_pcc_mm": 150.0,
    "return_wall_top_t_mm": 450.0,
    "return_wall_bot_t_mm": 850.0,
    "ped_plan_l_mm": 900.0,
    "ped_plan_w_mm": 900.0,
    "bearing_h_mm": 135.0,
    "pier_col_dia_mm": 1500.0,
    "pier_cap_h_mm": 1200.0,
    # Dynamic Foundation Switch: "open_raft" OR "bored_pile"
    "foundation_type": "open_raft",
    # Open / Raft Foundation Variables (mm)
    "open_footing": {
        "toe_mm": 2500.0,
        "heel_mm": 9000.0,
        "h_edge_mm": 1000.0,
        "h_total_mm": 2000.0,
        "pcc_thk_mm": 100.0,
        "pcc_proj_mm": 150.0,
    },
    # Bored Pile Foundation Variables (mm / m) — activated when foundation_type == "bored_pile"
    "bored_pile": {
        "pile_dia_mm": 1200.0,
        "pile_pitch_mm": 3600.0,
        "n_piles_long_abut": 2,
        "n_piles_trans_abut": 3,
        "n_piles_long_pier": 2,
        "n_piles_trans_pier": 3,
        "cap_h_mm": 1800.0,
        "pcc_thk_mm": 150.0,
        "pile_length_m": 16.0,
    },
    # Embankment & Stone Pitching Switch
    "show_stone_pitching": True,
    # Titleblock Metadata (Neutral Consultancy Default)
    "titleblock": {
        "client": "EXECUTIVE ENGINEER\nHIGHWAY / BRIDGE DIVISION",
        "project": "CONSTRUCTION OF 45.0m SPAN PRECAST\nPSC I-GIRDER TWO-LANE BRIDGE",
        "consultant": "AAKLAN INFRA CONSULTANCY",
        "consultant_sub": "CIVIL & STRUCTURAL BRIDGE CONSULTANTS\nHISAR, HARYANA | aakalaninfra.com",
        "status": "GOOD FOR CONSTRUCTION",
        "sheet_title": "",
        "drg_no": "AIC-PSC-GAD-01",
        "rev": "R0",
        "date": "DECEMBER 2026",
        "drawn_by": "CAD",
        "designed_by": "ENG",
        "checked_by": "SR. ENG",
        "approved_by": "PRINCIPAL",
    },
}


def _deep_merge(base: dict[str, Any], override: dict[str, Any] | None) -> dict[str, Any]:
    out = copy.deepcopy(base)
    if not override:
        return out
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def _choose_standard_scale(total_bridge_len_mm: float, heel_mm: float) -> float:
    total_draw_w_mm = total_bridge_len_mm + 2.0 * (heel_mm + 8500.0)
    # Available left drawing corridor on ISO A1 (841 mm wide) is ~535 mm paper -> 1:150 fills A1 lushly for 45m span!
    raw = total_draw_w_mm / 535.0
    for sc in (100.0, 125.0, 150.0, 175.0, 200.0, 250.0, 300.0, 400.0, 500.0):
        if sc >= raw * 0.96:
            return sc
    return 500.0


def _draw_psc_girder_span_elevation(
    vp: SheetViewport,
    x_span0: float,
    L_exp: float,
    e_L: float,
    e_R: float,
    ej_gap: float,
    y_frl: float,
    wc: float,
    ds: float,
    d_gir: float,
    cb_h: float,
    gp: dict[str, Any],
    *,
    label_girder: bool = True,
) -> None:
    half_ej = 0.5 * ej_gap
    xg0 = x_span0 + half_ej
    xg1 = x_span0 + L_exp - half_ej
    y_deck_top = y_frl - wc
    y_soff = y_deck_top - ds - d_gir
    y_gir_top = y_deck_top - ds

    # ---- Girder / diaphragm section variables ---------------------------
    eb_len = min(float(gp["end_block_len"]), 0.14 * (xg1 - xg0))
    fl_len = min(float(gp["flare_len"]), 0.14 * (xg1 - xg0))
    tf_h = float(gp["top_fl_h"])
    th_h = float(gp["top_haunch_h"])
    bf_h = float(gp["bot_fl_h"])
    bh_h = float(gp["bot_haunch_h"])
    end_rib_w = float(gp.get("end_cross_girder_w_mm", 400.0))
    end_rib_recess = float(gp.get("end_cross_girder_recess_mm", 380.0))
    inter_w = float(gp.get("inter_diaphragm_w_mm", 300.0))

    # End cross-girder (U-rib) bands centred on the bearing C/L, and the
    # intermediate cross-girder band at mid-span. Flange / haunch lines are
    # broken across these bands (reference GAD style) instead of running through.
    xb_ribs = (
        xg0 + max(180.0, e_L - 0.5 * ej_gap),
        xg1 - max(180.0, e_R - 0.5 * ej_gap),
    )
    rib_bands = [(xb - 0.5 * end_rib_w, xb + 0.5 * end_rib_w) for xb in xb_ribs]
    xm = 0.5 * (xg0 + xg1)
    inter_band = [(xm - 0.5 * inter_w, xm + 0.5 * inter_w)]

    def _seg_with_gaps(
        x0: float,
        x1: float,
        y: float,
        gaps: list[tuple[float, float]],
        layer: str = "CONC_FINE",
    ) -> None:
        """Draw a horizontal line x0..x1, leaving the supplied x-gaps blank."""
        if x1 <= x0:
            return
        cuts = sorted(
            (max(x0, a), min(x1, b))
            for a, b in gaps
            if min(x1, b) > max(x0, a)
        )
        cur = x0
        for a, b in cuts:
            if a > cur + 1e-6:
                vp.seg(cur, y, a, y, layer=layer)
            cur = max(cur, b)
        if cur < x1 - 1e-6:
            vp.seg(cur, y, x1, y, layer=layer)

    # Wearing course + Deck slab (NO continuous crash-barrier parapet across main 45m span per Ref GAD SH-1!)
    vp.rect(xg0, y_deck_top, xg1 - xg0, wc, layer="CONC_FINE")
    # Deck-slab soffit / girder top: interrupted at both end cross-girders.
    _seg_with_gaps(xg0, xg1, y_gir_top, rib_bands, layer="CONC_CUT")
    # Deck-slab end faces (the wearing-course rect supplies the deck-top line).
    vp.seg(xg0, y_gir_top, xg0, y_deck_top, layer="CONC_CUT")
    vp.seg(xg1, y_gir_top, xg1, y_deck_top, layer="CONC_CUT")

    # ---- Precast PSC girder outline ------------------------------------
    # Both ends and the soffit are continuous; the top line is the broken
    # deck-soffit / girder-top line drawn above.
    vp.poly(
        [(xg0, y_gir_top), (xg0, y_soff), (xg1, y_soff), (xg1, y_gir_top)],
        closed=False,
        layer="CONC_CUT",
    )

    # End cross-girder U-ribs: open at the deck soffit, closed at the bottom
    # (recessed above the girder soffit).
    rib_bot = y_soff + end_rib_recess
    for xb in xb_ribs:
        vp.poly(
            [
                (xb - 0.5 * end_rib_w, y_gir_top),
                (xb - 0.5 * end_rib_w, rib_bot),
                (xb + 0.5 * end_rib_w, rib_bot),
                (xb + 0.5 * end_rib_w, y_gir_top),
            ],
            closed=False,
            layer="CONC_EDGE",
        )

    xl_eb = xg0 + e_L + eb_len
    xl_fl = xl_eb + fl_len
    xr_eb = xg1 - e_R - eb_len
    xr_fl = xr_eb - fl_len

    if xr_fl > xl_fl + 600.0:
        # Top-flange soffit line runs between the inside faces of the two end
        # cross-girders and is broken at the intermediate cross-girder.
        x_tf0 = max(min(rib_bands[0][1], xg1), xg0)
        x_tf1 = min(max(rib_bands[1][0], xg0), xg1)
        if x_tf1 > x_tf0:
            _seg_with_gaps(x_tf0, x_tf1, y_gir_top - tf_h, inter_band, layer="CONC_FINE")

        # Haunch / bulb internal lines (web zone only), broken at the
        # intermediate cross-girder.
        _seg_with_gaps(xl_fl, xr_fl, y_gir_top - tf_h - th_h, inter_band, layer="CONC_FINE")
        _seg_with_gaps(xl_fl, xr_fl, y_soff + bf_h + bh_h, inter_band, layer="CONC_FINE")
        # Bottom-flange top line spans between the two flare starts.
        _seg_with_gaps(min(xl_eb, xr_eb), max(xl_eb, xr_eb), y_soff + bf_h, inter_band, layer="CONC_FINE")

        # ---- Tapered end-block flares (reference GAD style) ----
        # 9 heavy vertical transition lines, spaced closer toward the narrow
        # web end; bounded by the top-haunch and bottom-haunch lines.
        flare_pos = (0.2493, 0.3868, 0.5129, 0.6246, 0.7250, 0.8138, 0.8883, 0.9369, 0.9742)
        for side_eb, side_fl in ((xl_eb, xl_fl), (xr_eb, xr_fl)):
            # thin end boundaries
            vp.seg(side_eb, y_soff + bf_h, side_eb, y_gir_top - tf_h, layer="CONC_FINE")
            vp.seg(side_fl, y_soff + bf_h + bh_h, side_fl, y_gir_top - tf_h - th_h, layer="CONC_FINE")
            # top and bottom taper edges
            vp.seg(side_eb, y_gir_top - tf_h, side_fl, y_gir_top - tf_h - th_h, layer="CONC_FINE")
            vp.seg(side_eb, y_soff + bf_h, side_fl, y_soff + bf_h + bh_h, layer="CONC_FINE")
            # heavy vertical taper lines
            for f in flare_pos:
                xf = side_eb + f * (side_fl - side_eb)
                yt_f = (y_gir_top - tf_h) - f * th_h
                yb_f = (y_soff + bf_h) + f * bh_h
                vp.seg(xf, yb_f, xf, yt_f, layer="CONC_CUT")

        # ---- Intermediate cross-girder at mid-span ----
        # Two vertical edges only (top-flange soffit to bottom-flange top),
        # with the flange / haunch lines broken across the band.
        vp.seg(xm - 0.5 * inter_w, y_soff + bf_h, xm - 0.5 * inter_w, y_gir_top - tf_h, layer="CONC_EDGE")
        vp.seg(xm + 0.5 * inter_w, y_soff + bf_h, xm + 0.5 * inter_w, y_gir_top - tf_h, layer="CONC_EDGE")

    if label_girder:
        vp.text(x_span0 + 0.30 * L_exp, y_soff + 0.55 * d_gir, "PRECAST PSC GIRDER", h_paper=2.15, layer="TEXT_STD", align="MC")

def build_psc_igirder_gad_sh01(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "01_PSC_IGirder_GAD_SH01_Elevation_Plan_GirderXSec",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized PSC I-Girder GAD Sheet 01 (`.dxf` + `.lsp` + `350 DPI` plots) from `params`."""
    P = _deep_merge(DEFAULT_PARAMS, params)
    spans = [float(s) for s in (P.get("spans_exp_mm") or [45000.0])]
    n_spans = len(spans)
    tot_L = sum(spans)
    e_ab = float(P["e_brg_abut_mm"])
    e_pr = float(P["e_brg_pier_mm"])
    ej_gap = float(P["ej_gap_mm"])
    W = float(P["deck_width_mm"])
    CW = float(P["carriageway_mm"])
    cb_w = float(P["crash_barrier_w_mm"])
    cb_h = float(P["crash_barrier_h_mm"])
    ret_edge_w = float(P["retaining_edge_w_mm"])
    nG = max(2, int(P["n_girders"]))
    sp_g = float(P["girder_spacing_mm"])
    d_gir = float(P["d_girder_mm"])
    ds = float(P["deck_slab_mm"])
    wc = float(P["wearing_coat_mm"])
    spout_sp = float(P["spout_spacing_mm"])
    gp = P["girder_profile"]

    frl_m = float(P["frl_m"])
    cap_top_m = float(P["cap_top_m"])
    gl_m = float(P["gl_m"])
    fdn_m = float(P["founding_m"])
    hfl_m = P.get("hfl_m")

    t_shaft = float(P["t_shaft_mm"])
    h_cap = float(P["h_cap_mm"])
    cap_front = float(P["cap_front_proj_mm"])
    cap_rear = float(P["cap_rear_haunch_mm"])
    t_dw = float(P["t_dirt_wall_mm"])
    corb_w = float(P["corbel_proj_mm"])
    corb_h = float(P["corbel_depth_mm"])
    ap_L = float(P["approach_len_mm"])
    ap_t = float(P["approach_thk_mm"])
    ap_pcc = float(P["approach_pcc_mm"])
    ped_l = float(P["ped_plan_l_mm"])
    ped_w = float(P["ped_plan_w_mm"])
    brg_h = float(P["bearing_h_mm"])

    is_pile = str(P.get("foundation_type", "open_raft")).lower().startswith(("pile", "bored"))
    show_pitch = bool(P.get("show_stone_pitching", True))
    of = P["open_footing"]
    bp = P["bored_pile"]

    heel_ext = float(of["heel_mm"]) if not is_pile else max(4500.0, ap_L + 1000.0)
    base_sc = _choose_standard_scale(tot_L, heel_ext)

    sheet = ConsultantSheet(sheet_id="PSC_IGIRDER_GAD_SH01", paper="A1", base_scale=base_sc)

    # Local Y datum: y = 0 at Founding Level (`fdn_m`) for open_raft, or Pile Cap Bottom for bored_pile
    def _y(rl_val: float) -> float:
        return (float(rl_val) - fdn_m) * 1000.0

    y_frl = _y(frl_m)
    y_cap_top = _y(cap_top_m)
    y_gl = _y(gl_m)
    y_fdn = 0.0
    y_soff = y_frl - wc - ds - d_gir

    # Compute horizontal paper origin so A1..An center nicely in the left 610 mm of the 841 mm A1 sheet
    # Left approach margin needed in real mm: ~17,500 mm
    x0_paper = max(110.0, min(168.0, 318.0 - 0.5 * (tot_L / base_sc)))

    # =========================================================================
    # VIEW 1: LONGITUDINAL ELEVATION OF PROPOSED BRIDGE (Top-Left, 1:base_sc)
    # =========================================================================
    y_elev_origin_paper = 382.0 if not is_pile else 408.0
    v_el = sheet.add_viewport(
        "Longitudinal_Elevation_of_Proposed_Bridge",
        origin_paper_mm=(x0_paper, y_elev_origin_paper),
        view_scale=base_sc,
        crop_box_paper_mm=(12.0, 326.0, 682.0, 582.0),
    )

    # Support X stations (0 = A1 Exp. Joint, ..., tot_L = A2 Exp. Joint)
    sup_xs: list[tuple[float, str]] = [(0.0, "A1")]
    xc_acc = 0.0
    for i, Ls in enumerate(spans):
        xc_acc += Ls
        sup_xs.append((xc_acc, "A2" if i == n_spans - 1 else f"P{i + 1}"))

    # Ground Level line + Crisp Earth symbols (mid-span + right bank only) + Outer Embankment Breaks
    x_bank_L = -(heel_ext + 7800.0)
    x_bank_R = tot_L + heel_ext + 7800.0
    v_el.seg(x_bank_L, y_gl, x_bank_R, y_gl, layer="CONC_FINE")
    for x_es in (0.5 * tot_L, x_bank_R - 2200.0):
        v_el.earth_ground_symbol(x_es, y_gl)
    v_el.zig_zag_break(x_bank_L, y_gl - 450.0, x_bank_L, y_frl + 350.0)
    v_el.zig_zag_break(x_bank_R, y_gl - 450.0, x_bank_R, y_frl + 350.0)

    if hfl_m is not None:
        y_hfl = _y(float(hfl_m))
        v_el.seg(-1500.0, y_hfl, tot_L + 1500.0, y_hfl, layer="CENTER_AXIS")
        v_el.text(0.5 * tot_L, y_hfl + v_el.p(0.9), f"H.F.L. = {float(hfl_m):.3f}M", h_paper=2.0, layer="TEXT_STD", align="BC")

    # Draw Every Span Superstructure
    x_sp = 0.0
    for idx, Ls in enumerate(spans):
        eL_i = e_ab if idx == 0 else e_pr
        eR_i = e_ab if idx == n_spans - 1 else e_pr
        _draw_psc_girder_span_elevation(
            v_el, x_sp, Ls, eL_i, eR_i, ej_gap, y_frl, wc, ds, d_gir, cb_h, gp, label_girder=(idx == 0)
        )
        x_sp += Ls

    # Top Dimension Tiers & Grid Bubbles
    y_ptr_brg = y_frl + cb_h + v_el.p(8.5)
    y_dim_brg = y_frl + cb_h + v_el.p(13.4)
    y_dim_exp = y_frl + cb_h + v_el.p(18.6)
    y_ptr_ej  = y_frl + cb_h + v_el.p(23.2)
    y_bub_top = y_frl + cb_h + v_el.p(28.5)

    if n_spans == 1:
        v_el.dim_h(0.0, tot_L, y_dim_exp, y_frl + cb_h, suffix="C/C OF EXP. GAP")
        v_el.dim_h(0.0, e_ab, y_dim_brg, y_frl + cb_h, outboard_side="L")
        v_el.dim_h(e_ab, tot_L - e_ab, y_dim_brg, y_frl + cb_h, suffix="C/C OF BRG.")
        v_el.dim_h(tot_L - e_ab, tot_L, y_dim_brg, y_frl + cb_h, outboard_side="R")
    else:
        v_el.dim_h(0.0, tot_L, y_dim_exp, y_frl + cb_h, suffix="TOTAL LENGTH (EXP. TO EXP.)")
        xc_d = 0.0
        for Ls in spans:
            v_el.dim_h(xc_d, xc_d + Ls, y_dim_brg, y_frl + cb_h, suffix="C/C SPAN")
            xc_d += Ls

    # Draw Abutments A1, A2 & Any Interior Piers P1..Pn-1
    y_lowest_elem = y_fdn
    for s_idx, (sx, s_lbl) in enumerate(sup_xs):
        is_abut = s_idx in (0, len(sup_xs) - 1)
        v_el.oval_grid_bubble(sx, y_bub_top, s_lbl)

        if is_abut:
            dir_out = -1.0 if s_idx == 0 else 1.0  # -1 toward left approach (A1), +1 toward right approach (A2)
            dir_in = -dir_out
            x_brg = sx + dir_in * e_ab

            # Vertical centerlines of Exp. Joint & Bearing
            v_el.centerline(sx, y_cap_top - h_cap - 600.0, sx, y_bub_top - v_el.p(3.5))
            v_el.centerline(x_brg, y_fdn + 500.0, x_brg, y_dim_brg + v_el.p(2.0))

            # Strip-seal boxes & pointers with crisp non-overlapping vector C/L ligatures + horizontal opposing-arrow 40mm EXP. JOINT!
            v_el.strip_seal_joint_boxes(sx, y_frl, ej_gap=ej_gap, box_sz=95.0)
            side_ej = "L" if s_idx == 0 else "R"
            side_brg = "R" if s_idx == 0 else "L"
            v_el.axis_pointer(sx, y_ptr_ej, "OF EXP. JOINT" if side_ej == "L" else "    OF EXP. JOINT", side=side_ej, len_paper=7.5)
            v_el.cl_symbol(sx + (-v_el.p(28.5) if side_ej == "L" else v_el.p(10.0)), y_ptr_ej, h_paper=2.1)
            v_el.axis_pointer(x_brg, y_ptr_brg, "    OF BRG." if side_brg == "R" else "OF BRG.", side=side_brg, len_paper=6.5)
            v_el.cl_symbol(x_brg + (v_el.p(9.0) if side_brg == "R" else -v_el.p(20.5)), y_ptr_brg, h_paper=2.1)
            # Horizontal opposing-arrow expansion gap indicator strictly clear of C/L OF BRG. and [X][X]
            y_ej_ar = y_frl + cb_h + v_el.p(2.5)
            aw_ej = v_el.p(2.0)
            ah_ej = v_el.p(0.60)
            v_el.seg(sx - 0.5 * ej_gap - v_el.p(3.6), y_ej_ar, sx - 0.5 * ej_gap, y_ej_ar, layer="DIM_ANNO")
            v_el.filled_poly([(sx - 0.5 * ej_gap, y_ej_ar), (sx - 0.5 * ej_gap - aw_ej, y_ej_ar + ah_ej), (sx - 0.5 * ej_gap - aw_ej, y_ej_ar - ah_ej)], layer="ANNO_FILL")
            v_el.seg(sx + 0.5 * ej_gap, y_ej_ar, sx + 0.5 * ej_gap + v_el.p(3.6), y_ej_ar, layer="DIM_ANNO")
            v_el.filled_poly([(sx + 0.5 * ej_gap, y_ej_ar), (sx + 0.5 * ej_gap + aw_ej, y_ej_ar + ah_ej), (sx + 0.5 * ej_gap + aw_ej, y_ej_ar - ah_ej)], layer="ANNO_FILL")
            v_el.text(
                sx + dir_in * v_el.p(5.8),
                y_ej_ar,
                f"{int(round(ej_gap))}mm EXP. JOINT",
                h_paper=1.9,
                align="ML" if dir_in > 0 else "MR",
            )

            # Pedestal + Spherical Bearing seated flush between y_cap_top and y_soff
            ped_h = max(180.0, (y_soff - y_cap_top) - brg_h)
            v_el.rect(x_brg - 0.5 * ped_l, y_cap_top, ped_l, ped_h, layer="CONC_CUT")
            v_el.spherical_bearing_icon(x_brg, y_cap_top + ped_h, brg_h, w_brg=min(680.0, 0.76 * ped_l))

            # Monolithic Abutment Cap (with 45-deg rear haunch) + Dirt Wall + 300x300 45-deg Approach Corbel
            x_sh_front = x_brg + dir_in * 0.5 * t_shaft
            x_sh_rear = x_brg + dir_out * 0.5 * t_shaft
            x_cap_front = x_sh_front + dir_in * cap_front
            x_dw_front = sx + dir_out * (0.5 * ej_gap)
            x_dw_rear = x_dw_front + dir_out * t_dw
            x_corb_tip = x_dw_rear + dir_out * corb_w
            y_cap_bot = y_cap_top - h_cap
            y_corb_top = y_frl - ap_t

            cap_dw_poly = [
                (x_cap_front, y_cap_bot),
                (x_cap_front, y_cap_top),
                (x_dw_front, y_cap_top),
                (x_dw_front, y_frl - 95.0),
                (x_dw_front + dir_out * 95.0, y_frl - 95.0),
                (x_dw_front + dir_out * 95.0, y_frl),
                (x_dw_rear, y_frl),
                (x_dw_rear, y_corb_top),
                (x_corb_tip, y_corb_top),
                (x_corb_tip, y_corb_top - corb_h),
                (x_dw_rear, y_corb_top - corb_h - corb_w),
                (x_dw_rear, y_cap_top),
                (x_sh_rear + dir_out * cap_rear, y_cap_top),
                (x_sh_rear, y_cap_bot),
            ]
            # Clean outer monolithic cap + dirt wall + corbel outline (continuous vertical rear line x_dw_rear -> 45-deg cap haunch!):
            cap_outer = [
                (x_cap_front, y_cap_bot),
                (x_cap_front, y_cap_top),
                (x_dw_front, y_cap_top),
                (x_dw_front, y_frl - 95.0),
                (x_dw_front + dir_out * 95.0, y_frl - 95.0),
                (x_dw_front + dir_out * 95.0, y_frl),
                (x_dw_rear, y_frl),
                (x_dw_rear, y_corb_top),
                (x_corb_tip, y_corb_top),
                (x_corb_tip, y_corb_top - corb_h),
                (x_dw_rear, y_corb_top - corb_h - corb_w),
                (x_dw_rear, y_cap_top - 140.0),
                (x_sh_rear, y_cap_bot),
            ]
            v_el.poly(cap_outer, closed=True, layer="CONC_CUT")

            # Approach Slab + Sand-Stippled PCC + Approach Crash Barrier terminating in INWARD zig-zag break!
            x_ap0 = x_dw_rear + dir_out * 10.0
            x_ap1 = x_ap0 + dir_out * ap_L
            v_el.rect(min(x_ap0, x_ap1), y_corb_top, ap_L, ap_t, layer="CONC_CUT")
            v_el.sand_stipple_rect(min(x_ap0, x_ap1) - (150.0 if dir_out < 0 else 0.0), y_corb_top - ap_pcc, ap_L + 150.0, ap_pcc)
            x_par_out = x_ap1
            x_par_in = sx + dir_in * 1400.0
            v_el.poly(
                [(x_par_out, y_frl), (x_par_out, y_frl + cb_h), (x_par_in, y_frl + cb_h), (x_par_in, y_frl)],
                closed=False,
                layer="CONC_EDGE",
            )
            v_el.seg(x_par_out, y_frl + 0.34 * cb_h, x_par_in, y_frl + 0.34 * cb_h, layer="CONC_FINE")
            v_el.zig_zag_break(x_par_in, y_frl - 80.0, x_par_in, y_frl + cb_h + 220.0)
            if s_idx == 0:
                # Orthogonal 90-deg horizontal-then-down leader to approach crash barrier
                x_cb_tip = 0.5 * (x_par_out + x_dw_front)
                y_cb_elb = y_frl + cb_h + v_el.p(5.2)
                v_el.leader(x_cb_tip, y_frl + cb_h, x_cb_tip, y_cb_elb, ["RCC CRASH", "BARRIER (TYP.)"], side="L", shoulder_paper=4.5)

            # ---- FOUNDATION BRANCH ("open_raft" vs "bored_pile") ----
            if not is_pile:
                toe_L = float(of["toe_mm"])
                heel_L = float(of["heel_mm"])
                h_ed = float(of["h_edge_mm"])
                h_ft = float(of["h_total_mm"])
                pcc_t = float(of["pcc_thk_mm"])
                pcc_p = float(of["pcc_proj_mm"])
                y_sh_bot = y_fdn + h_ft

                # Abutment Shaft + 1:20 Weep Holes strictly ABOVE y_gl (zero overlap with below-GL boulder pocket!)
                v_el.rect(min(x_sh_front, x_sh_rear), y_sh_bot, t_shaft, max(400.0, y_cap_bot - y_sh_bot), layer="CONC_CUT")
                for wy in (y_gl + 450.0, y_gl + 1250.0):
                    if wy < y_cap_bot - 220.0:
                        v_el.seg(x_sh_rear, wy + 25.0, x_sh_front, wy - 25.0, layer="CONC_FINE")
                        v_el.seg(x_sh_rear, wy - 75.0, x_sh_front, wy - 125.0, layer="CONC_FINE")

                # Tapered Open Footing with 400mm flat horizontal top shelf at shaft faces + 100mm PCC Levelling Course
                x_toe_tip = x_sh_front + dir_in * toe_L
                x_heel_tip = x_sh_rear + dir_out * heel_L
                shelf = 400.0
                ft_poly = [
                    (x_toe_tip, y_fdn),
                    (x_heel_tip, y_fdn),
                    (x_heel_tip, y_fdn + h_ed),
                    (x_sh_rear + dir_out * shelf, y_sh_bot),
                    (x_sh_front + dir_in * shelf, y_sh_bot),
                    (x_toe_tip, y_fdn + h_ed),
                ]
                v_el.poly(ft_poly, closed=True, layer="CONC_CUT")
                x_ft_min, x_ft_max = min(x_toe_tip, x_heel_tip), max(x_toe_tip, x_heel_tip)
                v_el.rect(x_ft_min - pcc_p, y_fdn - pcc_t, (x_ft_max - x_ft_min) + 2.0 * pcc_p, pcc_t, layer="CONC_FINE")

                # Return Wall rear vertical outline & embankment lines
                v_el.seg(x_heel_tip, y_fdn + h_ed, x_heel_tip, y_frl, layer="CONC_EDGE")
                v_el.seg(x_dw_rear, y_frl, x_bank_L if s_idx == 0 else x_bank_R, y_frl, layer="CONC_EDGE")

                # 1.5 : 1 Stone-Pitched Spill Slope clipped FLUSH at FRL top & flush into shaft toe pocket!
                if show_pitch:
                    y_meet = y_gl - 450.0
                    # Start pitching top FLUSH with FRL (downward normal moves into embankment, zero overhang above FRL!)
                    p_top_sp = (x_heel_tip, y_frl)
                    p_bot_sp = (x_sh_rear, y_meet)
                    dx_sp = p_bot_sp[0] - p_top_sp[0]
                    dy_sp = p_bot_sp[1] - p_top_sp[1]
                    L_sp = max(1.0, math.hypot(dx_sp, dy_sp))
                    # Inward-downward normal perpendicular to slope (into embankment/below slope line)
                    nx_in = (-dir_in) * abs(dy_sp) / L_sp
                    ny_in = -abs(dx_sp) / L_sp
                    # Extend top slightly along slope downward so top bevel sits flush under y_frl, and connect bottom flush to x_sh_rear
                    t_top_clip = (300.0 + 150.0) * abs(nx_in) / max(1e-3, abs(dx_sp / L_sp)) if abs(dx_sp) > 1 else 0.0
                    p_top_clip = (p_top_sp[0] + dir_in * min(350.0, t_top_clip * 0.4), y_frl)
                    v_el.stone_pitching_band(
                        p_top_clip,
                        p_bot_sp,
                        nx_down=nx_in,
                        ny_down=ny_in,
                        pitch_thk=300.0,
                        bed_thk=150.0,
                    )
                    # Cut stone pocket on abutment shaft around GL (connects flush to stone pitching toe)
                    pkt = [
                        (x_sh_rear, y_gl),
                        (x_sh_front, y_gl),
                        (x_sh_front, y_gl - 420.0),
                        (x_brg, y_gl - 920.0),
                        (x_sh_rear, y_gl - 920.0),
                    ]
                    v_el.poly(pkt, closed=True, layer="CONC_EDGE")
                    v_el.honeycomb_filter_hatch(pkt, hex_r_mm=140.0)
                    # 1.5 : 1 slope triangle anchored DIRECTLY ON top slope line!
                    u_tri = 0.48
                    xm_s = p_top_clip[0] + u_tri * (p_bot_sp[0] - p_top_clip[0])
                    ym_s = p_top_clip[1] + u_tri * (p_bot_sp[1] - p_top_clip[1])
                    dx_s = dir_out * 1140.0
                    dy_s = 760.0
                    v_el.poly([(xm_s, ym_s), (xm_s, ym_s + dy_s), (xm_s + dx_s, ym_s + dy_s)], closed=False, layer="CONC_FINE")
                    v_el.text(xm_s + 0.5 * dx_s, ym_s + dy_s + 130.0, "1.5", h_paper=1.95, align="BC")
                    v_el.text(xm_s - dir_out * 170.0, ym_s + 0.5 * dy_s, "1", h_paper=1.95, align="MR" if dir_out > 0 else "ML")

                # Denser alternating 50%/90% vertical approach embankment hachures outboard of return wall
                for k_emb in range(1, 13):
                    xe_i = x_heel_tip + dir_out * (k_emb * 580.0)
                    if (s_idx == 0 and xe_i <= x_bank_L + 150.0) or (s_idx != 0 and xe_i >= x_bank_R - 150.0):
                        break
                    frac_e = 0.90 if k_emb % 2 == 1 else 0.50
                    y_bot_e = y_frl - frac_e * (y_frl - y_gl)
                    v_el.seg(xe_i, y_frl, xe_i, y_bot_e, layer="HATCH_FINE")

                if s_idx == 0:
                    v_el.leader(
                        x_toe_tip - 1200.0,
                        y_fdn - pcc_t,
                        x_toe_tip + 600.0,
                        y_fdn - v_el.p(5.2),
                        [f"{int(round(pcc_t))}mm THK. LEVELLING", "COURSE (TYP.)"],
                        side="R",
                    )
                else:
                    # Complete Closing Dimensions on A2 Footing (rotated 90-deg 1000 shaft dim, outboard 2500 toe, staggered 1000/1000!)
                    v_el.dim_v(x_toe_tip - v_el.p(4.5), y_fdn, y_fdn + h_ed, x_toe_tip, short_outboard=True, text_dy_paper=-1.2)
                    v_el.dim_v(x_toe_tip - v_el.p(4.5), y_fdn + h_ed, y_sh_bot, x_sh_front, short_outboard=True, text_dy_paper=1.2)
                    v_el.dim_h(x_toe_tip, x_sh_front, y_fdn - v_el.p(4.5), y_fdn, outboard_side="L")
                    v_el.dim_h(x_sh_front, x_sh_rear, y_fdn - v_el.p(4.5), y_fdn, vertical_text=True, text_dy_paper=-0.6)
                    v_el.dim_h(x_sh_rear, x_heel_tip, y_fdn - v_el.p(4.5), y_fdn)
                    v_el.dim_h(x_toe_tip, x_heel_tip, y_fdn - v_el.p(9.6), y_fdn)
            else:
                # ---- DYNAMIC ADAPTATION: BORED PILE FOUNDATION! ----
                dp = float(bp["pile_dia_mm"])
                pt_p = float(bp["pile_pitch_mm"])
                nl_p = max(2, int(bp["n_piles_long_abut"]))
                cap_h_p = float(bp["cap_h_mm"])
                pcc_p = float(bp["pcc_thk_mm"])
                edge_m = 150.0 + 0.5 * dp
                cap_w_p = (nl_p - 1) * pt_p + 2.0 * edge_m
                y_pcap_top = y_fdn + cap_h_p
                y_pile_toe = y_fdn - min(float(bp["pile_length_m"]) * 1000.0, 5600.0)
                y_lowest_elem = min(y_lowest_elem, y_pile_toe)

                # Shaft down to Pile Cap Top + Return wall outline
                v_el.rect(min(x_sh_front, x_sh_rear), y_pcap_top, t_shaft, max(400.0, y_cap_bot - y_pcap_top), layer="CONC_CUT")
                x_rw_end = x_dw_rear + dir_out * ap_L
                v_el.poly([(x_dw_rear, y_frl), (x_rw_end, y_frl), (x_rw_end, y_pcap_top), (x_sh_rear, y_pcap_top)], closed=False, layer="CONC_HIDDEN")
                v_el.seg(x_dw_rear, y_frl, x_bank_L if s_idx == 0 else x_bank_R, y_frl, layer="CONC_EDGE")

                # Pile Cap + 150mm PCC + Bored Piles with 75mm dashed embedment & zig-zag break at toe
                v_el.rect(x_brg - 0.5 * cap_w_p, y_fdn, cap_w_p, cap_h_p, layer="CONC_CUT")
                v_el.sand_stipple_rect(x_brg - 0.5 * cap_w_p - 150.0, y_fdn - pcc_p, cap_w_p + 300.0, pcc_p)
                px_list = [x_brg - 0.5 * (nl_p - 1) * pt_p + k * pt_p for k in range(nl_p)]
                for px in px_list:
                    v_el.rect(px - 0.5 * dp, y_pile_toe, dp, y_fdn - y_pile_toe, layer="CONC_CUT")
                    v_el.seg(px - 0.5 * dp, y_fdn + 75.0, px + 0.5 * dp, y_fdn + 75.0, layer="CONC_HIDDEN")
                    v_el.centerline(px, y_pile_toe - 400.0, px, y_pcap_top + 250.0)
                    v_el.zig_zag_break(px - 0.6 * dp, y_pile_toe, px + 0.6 * dp, y_pile_toe)

                if s_idx == 0:
                    v_el.leader(
                        px_list[0] - 0.5 * dp,
                        0.5 * (y_fdn + y_pile_toe),
                        x_brg - 0.5 * cap_w_p - v_el.p(3.0),
                        0.5 * (y_fdn + y_pile_toe),
                        [f"BORED CAST-IN-SITU PILES", f"DIA {int(round(dp))}mm (L={float(bp['pile_length_m']):.1f}m)"],
                        side="L",
                    )
                else:
                    v_el.dim_v(x_brg + 0.5 * cap_w_p + v_el.p(4.5), y_fdn, y_pcap_top, x_brg + 0.5 * cap_w_p)
                    v_el.dim_h(x_brg - 0.5 * cap_w_p, px_list[0], y_pile_toe - v_el.p(4.2), y_fdn)
                    if len(px_list) >= 2:
                        v_el.dim_h(px_list[0], px_list[1], y_pile_toe - v_el.p(7.5), y_fdn)
                    v_el.dim_h(x_brg - 0.5 * cap_w_p, x_brg + 0.5 * cap_w_p, y_pile_toe - v_el.p(11.2), y_fdn)

            # Detail 'A' Expanded Rounded Callout Window enclosing entire approach slab & girder flare!
            if s_idx == 0:
                xl_fl_a1 = 0.5 * ej_gap + e_ab + float(gp["end_block_len"]) + float(gp["flare_len"])
                bx_l, bx_r = x_ap1 - 450.0, xl_fl_a1 + 350.0
                by_b, by_t = y_cap_top - h_cap - 550.0, y_frl + cb_h + 350.0
                rc = 450.0
                box_pts: list[tuple[float, float]] = []
                corners = [
                    (bx_r - rc, by_t - rc, 0, 90),
                    (bx_l + rc, by_t - rc, 90, 180),
                    (bx_l + rc, by_b + rc, 180, 270),
                    (bx_r - rc, by_b + rc, 270, 360),
                ]
                for cx_c, cy_c, a0, a1 in corners:
                    for ki in range(7):
                        ang = math.radians(a0 + (a1 - a0) * ki / 6.0)
                        box_pts.append((cx_c + rc * math.cos(ang), cy_c + rc * math.sin(ang)))
                v_el.poly(box_pts, closed=True, layer="DIM_ANNO")
                v_el.poly([(bx_r, by_b + 300.0), (bx_r + v_el.p(5.5), by_b - v_el.p(2.0))], closed=False, layer="DIM_ANNO")
                v_el.text(bx_r + v_el.p(6.0), by_b - v_el.p(2.2), "'A'", h_paper=3.4, layer="TEXT_BOLD", align="ML")

        else:
            # ---- INTERIOR PIER P1..Pn-1 (Activated automatically for multi-span!) ----
            col_d = float(P["pier_col_dia_mm"])
            pcap_h = float(P["pier_cap_h_mm"])
            pcap_w = 2.0 * (e_pr + 0.5 * ped_l + 200.0)
            ped_h = max(180.0, (y_soff - y_cap_top) - brg_h)
            v_el.centerline(sx, y_fdn - 600.0, sx, y_bub_top - v_el.p(3.5))
            for sgn in (-1.0, 1.0):
                xb_p = sx + sgn * e_pr
                v_el.rect(xb_p - 0.5 * ped_l, y_cap_top, ped_l, ped_h, layer="CONC_CUT")
                v_el.spherical_bearing_icon(xb_p, y_cap_top + ped_h, brg_h, w_brg=min(680.0, 0.76 * ped_l))
            v_el.rect(sx - 0.5 * pcap_w, y_cap_top - pcap_h, pcap_w, pcap_h, layer="CONC_CUT")
            y_f_top_p = (y_fdn + float(bp["cap_h_mm"])) if is_pile else (y_fdn + float(of["h_total_mm"]))
            v_el.rect(sx - 0.5 * col_d, y_f_top_p, col_d, max(600.0, (y_cap_top - pcap_h) - y_f_top_p), layer="CONC_CUT")
            if not is_pile:
                v_el.rect(sx - 3200.0, y_fdn, 6400.0, float(of["h_total_mm"]), layer="CONC_CUT")
                v_el.rect(sx - 3350.0, y_fdn - 100.0, 6700.0, 100.0, layer="CONC_FINE")
            else:
                dp = float(bp["pile_dia_mm"])
                pt_p = float(bp["pile_pitch_mm"])
                nl_p = max(2, int(bp["n_piles_long_pier"]))
                cw_pf = (nl_p - 1) * pt_p + 2.0 * (150.0 + 0.5 * dp)
                y_ptoe = y_fdn - min(float(bp["pile_length_m"]) * 1000.0, 9500.0)
                v_el.rect(sx - 0.5 * cw_pf, y_fdn, cw_pf, float(bp["cap_h_mm"]), layer="CONC_CUT")
                for k in range(nl_p):
                    px = sx - 0.5 * (nl_p - 1) * pt_p + k * pt_p
                    v_el.rect(px - 0.5 * dp, y_ptoe, dp, y_fdn - y_ptoe, layer="CONC_CUT")
                    v_el.centerline(px, y_ptoe - 350.0, px, y_f_top_p + 200.0)
                    v_el.zig_zag_break(px - 0.6 * dp, y_ptoe, px + 0.6 * dp, y_ptoe)

    # Right-Side Solid Inverted Level Flags (`▼`, clean white gap x_datum_from=None, bold 3.0mm text)
    x_flag_el = x_bank_R + v_el.p(9.0)
    v_el.level_flag(None, x_flag_el, y_frl, f"F.R.L={frl_m:.3f}M", h_paper=2.85)
    v_el.level_flag(None, x_flag_el, y_cap_top, "CAP TOP", f"LVL.={cap_top_m:.3f}M", h_paper=2.75)
    v_el.level_flag(None, x_flag_el, y_gl, f"G.L.={gl_m:.3f}M", h_paper=2.85)
    if is_pile:
        pile_toe_rl = fdn_m - float(bp["pile_length_m"])
        v_el.level_flag(None, x_flag_el, y_fdn, f"PILE CAP BOT={fdn_m:.3f}M", h_paper=2.75)
        v_el.level_flag(None, x_flag_el, y_lowest_elem, f"PILE TOE={pile_toe_rl:.3f}M", h_paper=2.75)
    else:
        v_el.level_flag(None, x_flag_el, y_fdn, f"FDN={fdn_m:.3f}M", h_paper=2.85)

    # Elevation Title
    v_el.view_title(
        0.5 * tot_L,
        y_lowest_elem - v_el.p(15.5),
        "LONGITUDINAL ELEVATION OF PROPOSED BRIDGE",
        f"(SCALE 1:{int(round(base_sc))})",
    )

    # =========================================================================
    # VIEW 2: PLAN — HALF TOP PLAN & HALF BOTTOM PLAN (Orthographically X-Aligned!)
    # =========================================================================
    v_pl = sheet.add_viewport(
        "Plan_Half_Top_and_Half_Bottom",
        origin_paper_mm=(x0_paper, 174.0),
        view_scale=base_sc,
        crop_box_paper_mm=(12.0, 44.0, 655.0, 322.0),
    )

    x_split = 0.5 * tot_L
    # Quadrant cone sized so inner arc hits C/L EXP. JOINT (x=0) & outer arc hits C/L BRG. (x=e_ab) — zero protrusion deep into span!
    cx_cone = -(ap_L + 1650.0)
    r_in_cone = abs(cx_cone)  # inner arc passes right at x = 0 (C/L EXP. JOINT)!
    r_cone = abs(cx_cone) + e_ab  # outer arc passes right at x = e_ab (C/L BRG.)!
    x_road_L = cx_cone - 7600.0

    # Top Grid Bubbles A1, (P1..), A2 & Axis Pointers (clamp A2 vertical CLs at -0.5*W so ZERO slicing through 2000 dim!)
    y_pl_bub = 0.5 * W + r_cone + v_pl.p(14.0) if show_pitch else 0.5 * W + v_pl.p(24.0)
    y_pl_exp_dim = y_pl_bub - v_pl.p(7.5)
    y_pl_ptr_ej = y_pl_bub - v_pl.p(4.8)
    y_pl_ptr_brg = y_pl_bub - v_pl.p(11.5)

    for s_idx, (sx, s_lbl) in enumerate(sup_xs):
        v_pl.oval_grid_bubble(sx, y_pl_bub, s_lbl)
        y_cl_bot = (-0.5 * W) if s_idx == len(sup_xs) - 1 else (-0.5 * W - v_pl.p(4.0))
        v_pl.centerline(sx, y_cl_bot, sx, y_pl_bub - v_pl.p(3.5))
        if s_idx in (0, len(sup_xs) - 1):
            dir_in = 1.0 if s_idx == 0 else -1.0
            xb = sx + dir_in * e_ab
            v_pl.centerline(xb, y_cl_bot, xb, y_pl_ptr_brg + v_pl.p(1.8))
            side_p = "R" if s_idx == 0 else "L"
            v_pl.axis_pointer(sx, y_pl_ptr_ej, "    OF EXP. JOINT" if side_p == "R" else "OF EXP. JOINT", side=side_p, len_paper=6.5)
            v_pl.cl_symbol(sx + (v_pl.p(9.0) if side_p == "R" else -v_pl.p(27.5)), y_pl_ptr_ej, h_paper=2.05)
            v_pl.axis_pointer(xb, y_pl_ptr_brg, "    OF BRG." if side_p == "R" else "OF BRG.", side=side_p, len_paper=6.5)
            v_pl.cl_symbol(xb + (v_pl.p(9.0) if side_p == "R" else -v_pl.p(20.0)), y_pl_ptr_brg, h_paper=2.05)

    v_pl.dim_h(0.0, tot_L, y_pl_exp_dim, 0.5 * W, suffix="\\XEXP. JOINT TO EXP. JOINT")

    # ---- LEFT HALF (`x <= x_split`): HALF TOP PLAN ----
    v_pl.poly([(x_road_L, 0.5 * W), (x_split, 0.5 * W)], closed=False, layer="CONC_CUT")
    v_pl.poly([(x_road_L, -0.5 * W), (x_split, -0.5 * W)], closed=False, layer="CONC_CUT")
    for sgn in (-1.0, 1.0):
        v_pl.seg(x_road_L, sgn * (0.5 * W - ret_edge_w), -ap_L, sgn * (0.5 * W - ret_edge_w), layer="CONC_EDGE")
        v_pl.seg(-ap_L, sgn * (0.5 * W - cb_w), x_split, sgn * (0.5 * W - cb_w), layer="CONC_EDGE")
        v_pl.seg(0.0, sgn * (0.5 * W - cb_w + 150.0), x_split, sgn * (0.5 * W - cb_w + 150.0), layer="CONC_FINE")
    # Vertical left roadway & upper/lower embankment edge break zig-zags
    v_pl.zig_zag_break(x_road_L, -0.5 * W - r_cone * (1.02 if show_pitch else 0.15), x_road_L, 0.5 * W + r_cone * (1.02 if show_pitch else 0.15))

    # Full 8400 Deck-Width Approach Slab (`-ap_L .. -ej_gap/2`) + A1 Cap/Dirt-Wall/End-Diaphragm Plan Lines!
    v_pl.rect(-ap_L, -0.5 * W, ap_L - 0.5 * ej_gap, W, layer="CONC_CUT")
    v_pl.text(-0.56 * ap_L, 0.0, "RCC APPROACH", h_paper=2.1, align="MC", rot=90.0)
    v_pl.text(-0.30 * ap_L, 0.0, "SLAB", h_paper=2.1, align="MC", rot=90.0)
    v_pl.seg(-0.5 * ej_gap, -0.5 * W, -0.5 * ej_gap, 0.5 * W, layer="CONC_EDGE")
    v_pl.seg(0.5 * ej_gap, -0.5 * W, 0.5 * ej_gap, 0.5 * W, layer="CONC_EDGE")
    # Solid dirt-wall back face, solid A1 cap front face, hidden end diaphragm (`e_ab +/- 150`) & mid-span diaphragm!
    v_pl.seg(-0.5 * ej_gap - t_dw, -0.5 * W, -0.5 * ej_gap - t_dw, 0.5 * W, layer="CONC_FINE")
    v_pl.seg(e_ab + 0.5 * t_shaft + cap_front, -0.5 * W, e_ab + 0.5 * t_shaft + cap_front, 0.5 * W, layer="CONC_EDGE")
    v_pl.seg(e_ab - 150.0, -0.5 * W, e_ab - 150.0, 0.5 * W, layer="CONC_HIDDEN")
    v_pl.seg(e_ab + 150.0, -0.5 * W, e_ab + 150.0, 0.5 * W, layer="CONC_HIDDEN")
    v_pl.seg(x_split - 150.0, -0.5 * W, x_split - 150.0, 0.5 * W, layer="CONC_HIDDEN")

    # Stacked `8400\nDECK WIDTH` & `7500\nCARRIAGEWAY` (clean ext lines!) + vertical `450` & `300` on approach top/bottom!
    xd_w = x_road_L + 0.30 * (cx_cone - x_road_L)
    xd_cw = x_road_L + 0.68 * (cx_cone - x_road_L)
    v_pl.dim_v(xd_w, -0.5 * W, 0.5 * W, xd_w + 150.0, suffix="\\XDECK WIDTH", short_outboard=False)
    v_pl.dim_v(xd_cw, -0.5 * CW, 0.5 * CW, xd_cw + 150.0, suffix="\\XCARRIAGEWAY", short_outboard=False)
    for sgn_d in (1.0, -1.0):
        y_in_rt = min(sgn_d * (0.5 * W - ret_edge_w), sgn_d * 0.5 * W)
        y_out_rt = max(sgn_d * (0.5 * W - ret_edge_w), sgn_d * 0.5 * W)
        v_pl.dim_v(cx_cone - 650.0, y_in_rt, y_out_rt, cx_cone, text_dy_paper=0.0)
        y_in_cb = min(sgn_d * 0.5 * CW, sgn_d * 0.5 * W)
        y_out_cb = max(sgn_d * 0.5 * CW, sgn_d * 0.5 * W)
        v_pl.dim_v(-0.5 * ap_L, y_in_cb, y_out_cb, -ap_L, text_dy_paper=0.0)

    # Quadrant Spill-Through Cones (`1:1.5`) & Straight Embankment (`1:2`) — ZERO fake inner line, full 90-deg radial fan!
    if show_pitch:
        for sgn in (1.0, -1.0):
            cy_cone = sgn * (0.5 * W)
            a_start = 0.0 if sgn > 0 else 270.0
            a_end = 90.0 if sgn > 0 else 360.0
            v_pl.arc_poly(cx_cone, cy_cone, r_cone, a_start, a_end, n=36, layer="CONC_EDGE")
            v_pl.arc_poly(cx_cone, cy_cone, r_in_cone, a_start, a_end, n=36, layer="CONC_FINE")
            # Solid vertical dividing line between straight 1:2 slope & radial 1:1.5 cone!
            v_pl.seg(cx_cone, cy_cone, cx_cone, cy_cone + sgn * r_cone, layer="CONC_EDGE")
            # Irregular multi-size boulder cobble polygons inside curved retaining band
            n_cb = 26
            for kc in range(n_cb):
                th0 = math.radians(a_start + (a_end - a_start) * (kc + 0.08 + 0.05 * (kc % 2)) / n_cb)
                th1 = math.radians(a_start + (a_end - a_start) * (kc + 0.90 - 0.04 * ((kc + 1) % 2)) / n_cb)
                rm1 = r_in_cone + 85.0 + 35.0 * (kc % 2)
                rm2 = r_cone - 85.0 - 30.0 * ((kc + 1) % 2)
                rm_mid = 0.5 * (rm1 + rm2)
                v_pl.poly([
                    (cx_cone + rm_mid * math.cos(th0), cy_cone + rm_mid * math.sin(th0)),
                    (cx_cone + rm1 * math.cos(0.65 * th0 + 0.35 * th1), cy_cone + rm1 * math.sin(0.65 * th0 + 0.35 * th1)),
                    (cx_cone + rm1 * math.cos(0.35 * th0 + 0.65 * th1), cy_cone + rm1 * math.sin(0.35 * th0 + 0.65 * th1)),
                    (cx_cone + rm_mid * math.cos(th1), cy_cone + rm_mid * math.sin(th1)),
                    (cx_cone + rm2 * math.cos(0.30 * th0 + 0.70 * th1), cy_cone + rm2 * math.sin(0.30 * th0 + 0.70 * th1)),
                    (cx_cone + rm2 * math.cos(0.70 * th0 + 0.30 * th1), cy_cone + rm2 * math.sin(0.70 * th0 + 0.30 * th1)),
                ], closed=True, layer="HATCH_FINE")
            # Full 90-deg radial fan (~20 alternating rays 4 deg .. 88 deg, ZERO bald wedge!)
            for kr in range(1, 21):
                ang_deg = a_start + 4.0 + (84.0) * (kr - 1) / 19.0
                thr = math.radians(ang_deg)
                r_ray = r_in_cone * (0.94 if kr % 2 == 0 else 0.62)
                v_pl.seg(cx_cone, cy_cone, cx_cone + r_ray * math.cos(thr), cy_cone + r_ray * math.sin(thr), layer="HATCH_FINE")
            # Straight 1:2 embankment outer edge ONLY (NO fake inner parallel line!) clamped cleanly at x_road_L
            v_pl.seg(x_road_L, cy_cone + sgn * r_cone, cx_cone, cy_cone + sgn * r_cone, layer="CONC_EDGE")
            n_emb = max(8, int((cx_cone - x_road_L) / 680.0))
            for ke in range(1, n_emb):
                xe = x_road_L + ke * (cx_cone - x_road_L) / n_emb
                ye_end = cy_cone + sgn * (r_cone * (0.92 if ke % 2 == 1 else 0.56))
                v_pl.seg(xe, cy_cone, xe, ye_end, layer="HATCH_FINE")
            # Directional slope arrows `1:2` (vertical) & `1:1.5` (horizontal, strictly left of x = -200!)
            xs_ar = 0.5 * (x_road_L + cx_cone)
            ya0_s = cy_cone + sgn * 0.22 * r_cone
            ya1_s = cy_cone + sgn * 0.78 * r_cone
            v_pl.seg(xs_ar, ya0_s, xs_ar, ya1_s, layer="DIM_ANNO")
            v_pl.filled_poly([(xs_ar, ya1_s), (xs_ar - 140.0, ya1_s - sgn * 480.0), (xs_ar + 140.0, ya1_s - sgn * 480.0)])
            v_pl.text(xs_ar - 220.0, cy_cone + sgn * 0.48 * r_cone, "1:2", h_paper=1.95, align="MR")

            xh0_s = cx_cone + 0.16 * r_in_cone
            xh1_s = min(-300.0, cx_cone + 0.80 * r_in_cone)
            yh_s = cy_cone + sgn * 980.0
            v_pl.seg(xh0_s, yh_s, xh1_s, yh_s, layer="DIM_ANNO")
            v_pl.filled_poly([(xh1_s, yh_s), (xh1_s - 460.0, yh_s + 140.0), (xh1_s - 460.0, yh_s - 140.0)])
            v_pl.text(0.5 * (xh0_s + xh1_s), yh_s + sgn * 340.0, "1:1.5", h_paper=1.95, align="MC")

        v_pl.leader(
            cx_cone + 0.72 * r_cone,
            -0.5 * W - 0.68 * r_cone,
            cx_cone + r_cone + v_pl.p(4.0),
            -0.5 * W - 0.85 * r_cone,
            ["RCC RETAINING WALL", "(TYP.)"],
            side="R",
        )

    # Double-Box Bearings under Crosshairs + Double-Dashed 1000/900 Girder Flanges + Flared Catch-Basin Spouts!
    g_ys = [-0.5 * (nG - 1) * sp_g + i * sp_g for i in range(nG)]
    tf_w = float(gp["top_fl_w"])
    bf_w_p = float(gp["bot_fl_w"])
    web_w = float(gp["web_w"])
    eb_w = float(gp["end_block_w"])
    eb_l = float(gp["end_block_len"])
    fl_l = float(gp["flare_len"])

    for gy in g_ys:
        # Pedestal + double-box spherical bearing under crisp crosshair at A1 (`x = e_ab`)
        v_pl.rect(e_ab - 0.5 * ped_l, gy - 0.5 * ped_w, ped_l, ped_w, layer="CONC_FINE")
        v_pl.rect(e_ab - 310.0, gy - 310.0, 620.0, 620.0, layer="BEARING_STEEL")
        v_pl.rect(e_ab - 200.0, gy - 200.0, 400.0, 400.0, layer="CONC_FINE")
        v_pl.seg(e_ab - 360.0, gy, e_ab + 360.0, gy, layer="CONC_EDGE")
        v_pl.seg(e_ab, gy - 360.0, e_ab, gy + 360.0, layer="CONC_EDGE")
        # Girder top flange (1000), bottom flange (900) & hidden web/end-block flare lines up to x_split
        v_pl.centerline(0.5 * ej_gap, gy, x_split, gy)
        for sgn in (-1.0, 1.0):
            v_pl.seg(0.5 * ej_gap + 120.0, gy + sgn * 0.5 * tf_w, x_split, gy + sgn * 0.5 * tf_w, layer="CONC_HIDDEN")
            v_pl.seg(0.5 * ej_gap + 120.0, gy + sgn * 0.5 * bf_w_p, x_split, gy + sgn * 0.5 * bf_w_p, layer="CONC_HIDDEN")
            x_eb_p = e_ab + eb_l
            x_fl_p = min(x_split, x_eb_p + fl_l)
            v_pl.seg(x_eb_p, gy + sgn * 0.5 * eb_w, x_fl_p, gy + sgn * 0.5 * web_w, layer="CONC_HIDDEN")
            if x_split > x_fl_p:
                v_pl.seg(x_fl_p, gy + sgn * 0.5 * web_w, x_split, gy + sgn * 0.5 * web_w, layer="CONC_HIDDEN")

    # Girder c/c spacing vertical dims right at x_split
    for i in range(len(g_ys) - 1):
        v_pl.dim_v(x_split + v_pl.p(4.2), g_ys[i], g_ys[i + 1], x_split)

    # Flared Catch-Basin Drainage Spouts with Dark Kerb Grate @ `5000 (TYP.)` (dim INSIDE deck!)
    spout_xs: list[float] = []
    xs_cur = 3500.0
    while xs_cur <= x_split - 1200.0:
        spout_xs.append(xs_cur)
        xs_cur += spout_sp
    for sx_sp in spout_xs:
        for sgn in (-1.0, 1.0):
            yk_s = sgn * (0.5 * CW)
            # Flared catch-basin hopper opening into carriageway + dark kerb grate
            v_pl.poly([
                (sx_sp - 260.0, yk_s),
                (sx_sp + 260.0, yk_s),
                (sx_sp + 170.0, yk_s - sgn * 320.0),
                (sx_sp - 170.0, yk_s - sgn * 320.0),
            ], closed=True, layer="CONC_FINE")
            v_pl.filled_poly([
                (sx_sp - 180.0, yk_s),
                (sx_sp + 180.0, yk_s),
                (sx_sp + 180.0, yk_s - sgn * 90.0),
                (sx_sp - 180.0, yk_s - sgn * 90.0),
            ], layer="ANNO_FILL")
            v_pl.seg(sx_sp, yk_s - sgn * 90.0, sx_sp, yk_s - sgn * 320.0, layer="HATCH_FINE")
    if len(spout_xs) >= 2:
        v_pl.dim_h(spout_xs[0], spout_xs[1], -0.5 * CW + 1150.0, -0.5 * CW + 320.0, suffix="\\X(TYP.)")

    v_pl.leader(2600.0, 0.5 * W - 0.5 * cb_w, 3400.0, 0.5 * W + v_pl.p(5.2), "CRASH BARRIER", side="R")
    v_pl.leader(2600.0, -0.5 * W + 0.5 * cb_w, 3400.0, -0.5 * W - v_pl.p(6.8), "CRASH BARRIER", side="R")

    # ---- RIGHT HALF (`x > x_split`): HALF BOTTOM PLAN (Foundation & Return Walls at A2!) ----
    x_a2 = tot_L
    xb_a2 = x_a2 - e_ab
    if not is_pile:
        toe_L = float(of["toe_mm"])
        heel_L = float(of["heel_mm"])
        x_sh_f2 = xb_a2 - 0.5 * t_shaft
        x_sh_r2 = xb_a2 + 0.5 * t_shaft
        x_ft0 = x_sh_f2 - toe_L
        x_ft1 = x_sh_r2 + heel_L
        # Outer Footing Rectangle (`8400 x 12500`)
        v_pl.rect(x_ft0, -0.5 * W, x_ft1 - x_ft0, W, layer="CONC_CUT")
        # Cap / Shaft step lines (`2000 | 2000 | 8500 = 12500`) + solid shaft front line at x_sh_f2!
        x_c0 = x_ft0 + 2000.0
        x_c1 = min(x_ft1 - 1000.0, x_c0 + 2000.0)
        v_pl.seg(x_c0, -0.5 * W, x_c0, 0.5 * W, layer="CONC_EDGE")
        v_pl.seg(x_sh_f2, -0.5 * W, x_sh_f2, 0.5 * W, layer="CONC_FINE")
        v_pl.seg(x_c1, -0.5 * W, x_c1, 0.5 * W, layer="CONC_EDGE")
        # Return walls (`850 mm` inner line) with 45-deg inner corner chamfers LEFT of x_c1 inside wall zone (zero orphan line!)
        rw_b = float(P["return_wall_bot_t_mm"])
        hn = 300.0
        v_pl.poly([
            (x_sh_r2, 0.5 * W - rw_b - hn),
            (x_sh_r2 + hn, 0.5 * W - rw_b),
            (x_ft1, 0.5 * W - rw_b),
        ], closed=False, layer="CONC_EDGE")
        v_pl.poly([
            (x_sh_r2, -0.5 * W + rw_b + hn),
            (x_sh_r2 + hn, -0.5 * W + rw_b),
            (x_ft1, -0.5 * W + rw_b),
        ], closed=False, layer="CONC_EDGE")

        # Bottom & Left Dimensions on A2 Half-Bottom Plan (first 2000 dim outboard-left — ZERO overlap!)
        v_pl.dim_v(x_ft0 - v_pl.p(4.5), -0.5 * W, 0.5 * W, x_ft0)
        v_pl.dim_h(x_ft0, x_c0, -0.5 * W - v_pl.p(4.5), -0.5 * W, outboard_side="L")
        v_pl.dim_h(x_c0, x_c1, -0.5 * W - v_pl.p(4.5), -0.5 * W)
        v_pl.dim_h(x_c1, x_ft1, -0.5 * W - v_pl.p(4.5), -0.5 * W)
        v_pl.dim_h(x_ft0, x_ft1, -0.5 * W - v_pl.p(9.5), -0.5 * W)
        v_pl.leader(0.5 * (x_c1 + x_ft1), 0.5 * W, 0.5 * (x_c1 + x_ft1), 0.5 * W + v_pl.p(9.5), ["RCC SOLID RETURN WALL", "(TYP.)"], side="R")
    else:
        # Dynamic Adaptation: A2 Pile Cap + Bored Pile Grid + Return Walls in Half Bottom Plan!
        dp = float(bp["pile_dia_mm"])
        pt_p = float(bp["pile_pitch_mm"])
        nl_p = max(2, int(bp["n_piles_long_abut"]))
        nt_p = max(2, int(bp["n_piles_trans_abut"]))
        edge_m = 150.0 + 0.5 * dp
        cw_p = (nl_p - 1) * pt_p + 2.0 * edge_m
        cl_p = max(W, (nt_p - 1) * pt_p + 2.0 * edge_m)
        x_pc0 = xb_a2 - 0.5 * cw_p
        v_pl.rect(x_pc0, -0.5 * cl_p, cw_p, cl_p, layer="CONC_CUT")
        v_pl.rect(xb_a2 - 0.5 * t_shaft, -0.5 * W, t_shaft, W, layer="CONC_EDGE")
        rw_t = float(P["return_wall_top_t_mm"])
        v_pl.rect(x_a2, 0.5 * W - rw_t, ap_L, rw_t, layer="CONC_EDGE")
        v_pl.rect(x_a2, -0.5 * W, ap_L, rw_t, layer="CONC_EDGE")
        for il in range(nl_p):
            px = xb_a2 - 0.5 * (nl_p - 1) * pt_p + il * pt_p
            for jt in range(nt_p):
                py = -0.5 * (nt_p - 1) * pt_p + jt * pt_p
                v_pl.circle(px, py, 0.5 * dp, layer="CONC_HIDDEN")
                v_pl.centerline(px - 0.6 * dp, py, px + 0.6 * dp, py)
                v_pl.centerline(px, py - 0.6 * dp, px, py + 0.6 * dp)
        v_pl.dim_v(x_pc0 - v_pl.p(4.5), -0.5 * cl_p, 0.5 * cl_p, x_pc0)
        v_pl.dim_h(x_pc0, x_pc0 + cw_p, -0.5 * cl_p - v_pl.p(5.0), -0.5 * cl_p)
        v_pl.leader(x_pc0, 0.5 * cl_p, x_pc0 - v_pl.p(3.5), 0.5 * cl_p + v_pl.p(6.5), [f"ABUTMENT PILE CAP ({nl_p}x{nt_p} PILES", f"DIA {int(round(dp))}mm @ {int(round(pt_p))} C/C)"], side="L")

    # Section `1-1` Bold Enlarged Arrows (`► 1`, 1.55x) in Middle Gap of Half Bottom Plan
    x_sec1 = x_split + 0.34 * (tot_L - x_split)
    v_pl.section_cut_arrow(x_sec1, 0.5 * W + v_pl.p(9.0), "1", dir_dx=1.0, dir_dy=0.0, tail_len_paper=6.2, scale_mult=1.55)
    v_pl.section_cut_arrow(x_sec1, -0.5 * W - v_pl.p(9.0), "1", dir_dx=1.0, dir_dy=0.0, tail_len_paper=6.2, scale_mult=1.55)

    # Center Split Axis + Tandem Double Arrows `◄◄—— HALF TOP PLAN   ●   HALF BOTTOM PLAN ——►►`
    y_split_bot = -0.5 * W - (r_cone + v_pl.p(5.5) if show_pitch else v_pl.p(16.0))
    v_pl.centerline(x_split, y_split_bot, x_split, 0.5 * W + v_pl.p(11.0))
    r_dot = v_pl.p(1.25)
    v_pl.filled_poly([(x_split + r_dot * math.cos(2 * math.pi * i / 20), y_split_bot + r_dot * math.sin(2 * math.pi * i / 20)) for i in range(20)])
    ar_len = v_pl.p(58.0)
    aw = v_pl.p(2.8)
    ah = v_pl.p(0.95)
    for sgn in (-1.0, 1.0):
        v_pl.seg(x_split, y_split_bot, x_split + sgn * ar_len, y_split_bot, layer="CONC_EDGE")
        for k_ar in (0, 1):
            xt = x_split + sgn * (ar_len - k_ar * aw * 0.95)
            xb_a = xt - sgn * aw
            v_pl.filled_poly([(xt, y_split_bot), (xb_a, y_split_bot + ah), (xb_a, y_split_bot - ah)])
    v_pl.text(x_split - 0.52 * ar_len, y_split_bot + v_pl.p(2.2), "HALF TOP PLAN", h_paper=3.6, layer="TEXT_BOLD", align="BC")
    v_pl.text(x_split + 0.52 * ar_len, y_split_bot + v_pl.p(2.2), "HALF BOTTOM PLAN", h_paper=3.6, layer="TEXT_BOLD", align="BC")

    v_pl.view_title(x_split, y_split_bot - v_pl.p(7.5), "PLAN", f"(SCALE 1:{int(round(base_sc))})")

    # =========================================================================
    # VIEW 3: CROSS SECTION OF PSC GIRDER — AT SUPPORT & AT MID SPAN (Standard 1:50 Live DIMLFAC!)
    # =========================================================================
    v_gx = sheet.add_viewport(
        "Cross_Section_of_PSC_Girder",
        origin_paper_mm=(680.0, 198.0),
        view_scale=50.0,
        crop_box_paper_mm=(640.0, 132.0, 828.0, 345.0),
    )

    tf_w = float(gp["top_fl_w"])
    tf_h = float(gp["top_fl_h"])
    th_h = float(gp["top_haunch_h"])
    lip = float(gp["top_lip_drop"])
    web_w = float(gp["web_w"])
    bh_h = float(gp["bot_haunch_h"])
    bf_h = float(gp["bot_fl_h"])
    bf_w = float(gp["bot_fl_w"])
    eb_w = float(gp["end_block_w"])
    web_h = d_gir - tf_h - th_h - bh_h - bf_h

    # 3A. AT SUPPORT (`x_center = 0`)
    sup_poly = [
        (-0.5 * eb_w, 0.0),
        (0.5 * eb_w, 0.0),
        (0.5 * eb_w, d_gir - tf_h - lip),
        (0.5 * tf_w, d_gir - tf_h),
        (0.5 * tf_w, d_gir),
        (-0.5 * tf_w, d_gir),
        (-0.5 * tf_w, d_gir - tf_h),
        (-0.5 * eb_w, d_gir - tf_h - lip),
    ]
    v_gx.poly(sup_poly, closed=True, layer="CONC_CUT")
    v_gx.dim_h(-0.5 * tf_w, 0.5 * tf_w, d_gir + 280.0, d_gir)
    v_gx.dim_h(-0.5 * eb_w, 0.5 * eb_w, -280.0, 0.0)
    xs_d1 = 0.5 * tf_w + 260.0
    xs_d2 = 0.5 * tf_w + 1040.0
    v_gx.dim_v(xs_d1, d_gir - tf_h, d_gir, 0.5 * tf_w, text_dy_paper=0.65)
    v_gx.dim_v(0.5 * tf_w + 120.0, d_gir - tf_h - lip, d_gir - tf_h, 0.5 * eb_w, 0.5 * tf_w, text_dy_paper=-2.4)
    v_gx.dim_v(xs_d2, 0.0, d_gir, xs_d1 + 140.0, xs_d1 + 140.0)
    v_gx.view_title(0.0, -600.0, "AT SUPPORT", "", title_h_paper=2.8)

    # 3B. AT MID SPAN (`x_center = 3050 mm` at 1:50 -> 61 mm right on paper)
    dx_m = 3050.0
    mid_poly = [
        (dx_m - 0.5 * bf_w, 0.0),
        (dx_m + 0.5 * bf_w, 0.0),
        (dx_m + 0.5 * bf_w, bf_h),
        (dx_m + 0.5 * web_w, bf_h + bh_h),
        (dx_m + 0.5 * web_w, bf_h + bh_h + web_h),
        (dx_m + 0.5 * tf_w, d_gir - tf_h),
        (dx_m + 0.5 * tf_w, d_gir),
        (dx_m - 0.5 * tf_w, d_gir),
        (dx_m - 0.5 * tf_w, d_gir - tf_h),
        (dx_m - 0.5 * web_w, bf_h + bh_h + web_h),
        (dx_m - 0.5 * web_w, bf_h + bh_h),
        (dx_m - 0.5 * bf_w, bf_h),
    ]
    v_gx.poly(mid_poly, closed=True, layer="CONC_CUT")
    v_gx.dim_h(dx_m - 0.5 * tf_w, dx_m + 0.5 * tf_w, d_gir + 280.0, d_gir)
    v_gx.dim_h(dx_m - 0.5 * bf_w, dx_m + 0.5 * bf_w, -280.0, 0.0)
    v_gx.dim_h(dx_m - 0.5 * web_w, dx_m + 0.5 * web_w, 0.5 * d_gir, 0.5 * d_gir, vertical_text=True)
    # Single laser-straight vertical sub-chain (`250 + 200 + 2100 + 100 + 150 = 2800`) + clear outer 2800 ext lines!
    xr_d1 = dx_m + 0.5 * tf_w + 260.0
    xr_d2 = dx_m + 0.5 * tf_w + 1060.0
    v_gx.dim_v(xr_d1, 0.0, bf_h, dx_m + 0.5 * bf_w, text_dy_paper=-0.6)
    v_gx.dim_v(xr_d1, bf_h, bf_h + bh_h, dx_m + 0.5 * bf_w, dx_m + 0.5 * web_w, text_dy_paper=0.6)
    v_gx.dim_v(xr_d1, bf_h + bh_h, bf_h + bh_h + web_h, dx_m + 0.5 * web_w)
    v_gx.dim_v(xr_d1, bf_h + bh_h + web_h, d_gir - tf_h, dx_m + 0.5 * web_w, dx_m + 0.5 * tf_w, text_dy_paper=-0.6)
    v_gx.dim_v(xr_d1, d_gir - tf_h, d_gir, dx_m + 0.5 * tf_w, text_dy_paper=0.9)
    v_gx.dim_v(xr_d2, 0.0, d_gir, xr_d1 + 140.0, xr_d1 + 140.0)
    v_gx.view_title(dx_m, -600.0, "AT MID SPAN", "", title_h_paper=2.8)

    # Combined Girder Section Master Title (standard 1:50 + live span from `spans[0]`!)
    span_m_lbl = max(spans) / 1000.0
    v_gx.view_title(
        0.5 * dx_m,
        -1020.0,
        "CROSS SECTION OF PSC GIRDER",
        "(SCALE 1:50)",
        extra_subtitle=f"(FOR {span_m_lbl:.1f}m. SPAN)",
        title_h_paper=3.3,
        sub_h_paper=2.2,
    )

    # =========================================================================
    # VIEW 4: STANDARD ABBREVIATIONS LEGEND (Top-Right — Enlarged Authority + True Vector C/L!)
    # =========================================================================
    sheet.add_viewport("Legend", origin_paper_mm=(696.0, 385.0), view_scale=base_sc, crop_box_paper_mm=(690.0, 368.0, 828.0, 568.0))
    lx0, ly_top = 698.0, 558.0
    sheet.paper_text(lx0, ly_top, "LEGEND:-", h_mm=4.3, layer="TEXT_BOLD", align="BL")
    sheet.paper_poly([(lx0, ly_top - 1.1), (lx0 + 28.0, ly_top - 1.1)], closed=False, layer="CONC_CUT")
    legend_rows = [
        ("F.R.L", "FINISHED ROAD LEVEL"),
        ("H.F.L", "HIGH FLOOD LEVEL"),
        ("__CL__", "CENTER LINE"),
        ("LVL.", "LEVEL"),
        ("TYP.", "TYPICAL"),
        ("THK.", "THICKNESS"),
        ("C/C", "CENTER TO CENTER"),
        ("G.L", "GROUND LEVEL"),
        ("LBL.", "LOWEST BED LEVEL"),
        ("M.S.L", "MAXIMUM SCOUR LEVEL"),
        ("MIN.", "MINIMUM"),
        ("FDN.", "FOUNDING LEVEL"),
        ("EXP.", "EXPANSION"),
        ("BRG.", "BEARING"),
        ("FX", "FIX BEARING"),
        ("FR", "FREE BEARING"),
        ("LHS", "LEFT HAND SIDE"),
        ("RHS", "RIGHT HAND SIDE"),
        ("D/S", "DOWNSTREAM"),
        ("U/S", "UPSTREAM"),
    ]
    for idx, (k_s, v_s) in enumerate(legend_rows):
        yr = ly_top - 7.5 - idx * 5.6
        if k_s == "__CL__":
            sheet.paper_cl_symbol(lx0 + 3.0, yr, h_mm=2.55)
        else:
            sheet.paper_text(lx0, yr, k_s, h_mm=2.55, align="ML")
        sheet.paper_text(lx0 + 21.0, yr, ":", h_mm=2.55, align="MC")
        sheet.paper_text(lx0 + 26.5, yr, v_s, h_mm=2.55, align="ML")

    # =========================================================================
    # VIEW 5: FULL-WIDTH CONSULTANT TITLEBLOCK
    # =========================================================================
    tb = dict(P.get("titleblock") or {})
    if not tb.get("sheet_title"):
        sp_tag = f"{n_spans}x{spans[0]/1000.0:.1f}m" if len(set(spans)) == 1 else "+".join(f"{s/1000.0:.1f}" for s in spans) + "m"
        fnd_tag = "PILE FDN." if is_pile else "OPEN FDN."
        tb["sheet_title"] = f"GENERAL ARRANGEMENT DRAWING (SH-1 OF 2)\nFOR PSC I-GIRDER BRIDGE ({fnd_tag})\n(SPAN {sp_tag})"
    sheet.draw_consultant_frame_and_titleblock(tb)

    res = sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)
    res["foundation_type"] = "bored_pile" if is_pile else "open_raft"
    res["spans_exp_mm"] = spans
    res["base_scale"] = base_sc
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized PSC I-Girder GAD Sheet 01 Generator (.dxf + .lsp + 350 DPI PDF/PNG)")
    ap.add_argument("--out-dir", required=True, help="Output directory for generated sheet files")
    ap.add_argument("--params-json", default="", help="Optional JSON file overriding DEFAULT_PARAMS")
    ap.add_argument("--foundation", default="", choices=["", "open_raft", "bored_pile"], help="Dynamic foundation override")
    ap.add_argument("--no-stone-pitching", action="store_true", help="Disable stone pitching & quadrant spill cones")
    ap.add_argument("--stem", default="01_PSC_IGirder_GAD_SH01_Elevation_Plan_GirderXSec")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()

    ov: dict[str, Any] = {}
    if args.params_json.strip():
        ov = json.loads(Path(args.params_json).read_text(encoding="utf-8"))
    if args.foundation:
        ov["foundation_type"] = args.foundation
    if args.no_stone_pitching:
        ov["show_stone_pitching"] = False

    res = build_psc_igirder_gad_sh01(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
