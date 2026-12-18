# -*- coding: utf-8 -*-
"""PILOT PROOF (`K-305`): Draftsman Step-by-Step Component Builder (Variable-Wired + IRC:112 Ast/Asv Auto-Sizer + Dual .DXF/.LSP).

Demonstrates TRUE template-free flexibility by running the EXACT SAME step-by-step component drafting logic
on TWO completely different random non-reference spans & load demands:
  - Case A: Random 21.50 m Heavy 4-Girder Span (Ast_bot=8400 mm², Asv/s=1.95, Curtailment ON, 4L Stirrups, Skin Bars ON, Lifting Lugs OFF)
  - Case B: Random 13.20 m Compact 3-Girder Span (Ast_bot=3900 mm², Asv/s=1.15, Curtailment OFF, 2L Stirrups, Skin Bars SKIPPED, Lifting Lugs ON)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

from PIL import Image

SKILL_ROOT = Path(__file__).resolve().parents[1]
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from sheet_templates_lib.rebar_area_engine import (
    compute_layer_dot_coordinates,
    ld_mm,
    size_flexural_bars,
    size_shear_stirrups,
    size_side_face_skin_bars,
    verify_zero_deficit,
)
from sheet_templates_lib.sheet_cad_engine import ConsultantSheet


def _choose_elev_scale(L_gir_mm: float, avail_paper_w_mm: float = 470.0) -> float:
    for sc in (50.0, 60.0, 75.0, 100.0, 125.0, 150.0):
        if (L_gir_mm / sc) <= avail_paper_w_mm:
            return sc
    return 200.0


def build_draftsman_tgirder_component_sheet(
    spec: dict[str, Any],
    out_dir: Path,
    stem: str,
    *,
    dpi: int = 350,
) -> dict[str, Any]:
    """Build complete A1 RCC T-Girder Reinforcement Sheet following Draftsman Step-by-Step SOP #02."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # =========================================================================
    # STEP 1: READ VARIABLES & RUN IRC:112 BAR-AREA AUTO-SIZER (ZERO HARDCODING!)
    # =========================================================================
    L_cc = float(spec["L_cc_mm"])
    ej_gap = float(spec.get("ej_gap_mm", 40.0))
    L_gir = L_cc - ej_gap
    e_brg = float(spec.get("e_brg_mm", max(350.0, round(0.022 * L_cc / 25.0) * 25.0)))
    L_eff = L_gir - 2.0 * e_brg
    D_gir = float(spec.get("D_girder_mm", max(950.0, round((L_eff / 11.5) / 50.0) * 50.0)))
    t_deck = float(spec.get("t_deck_mm", 220.0))
    D_tot = D_gir + t_deck
    b_web = float(spec.get("b_web_mm", 325.0))
    b_end = float(spec.get("b_end_mm", max(b_web + 200.0, 525.0)))
    b_bulb = float(spec.get("b_bulb_mm", b_end))
    h_bulb = float(spec.get("h_bulb_mm", max(220.0, round(0.16 * D_gir / 10.0) * 10.0)))
    h_splay = float(spec.get("h_splay_mm", 150.0))
    B_tf = float(spec.get("B_tf_mm", 900.0))
    h_tf = float(spec.get("h_tf_mm", 120.0))
    cover = float(spec.get("cover_mm", 40.0))
    fck = int(spec.get("fck_mpa", 35))
    fy = int(spec.get("fy_mpa", 500))
    n_girders = int(spec.get("n_girders", 3))
    include_lugs = bool(spec.get("include_lifting_lugs", False))

    L_end_zone = round(max(1200.0, 0.14 * L_eff) / 50.0) * 50.0
    d_eff = D_tot - cover - 75.0
    d_web_clear = D_gir - h_bulb - h_splay - h_tf

    # Dynamic IRC:112 Rebar Area Sizing (EXACT nos, dia, layers, legs, pitch!)
    end_stir = size_shear_stirrups(
        "End-Zone Stirrups (S1)",
        float(spec["asv_s_end_req"]),
        b_end,
        d_eff,
        fck,
        fy,
        max_legs=4,
    )
    mid_stir = size_shear_stirrups(
        "Mid-Span Stirrups (S2)",
        float(spec["asv_s_mid_req"]),
        b_web,
        d_eff,
        fck,
        fy,
        max_legs=4,
    )
    bot_main = size_flexural_bars(
        "Bottom Tension Main (B1/B1A)",
        float(spec["ast_bot_mid_req_mm2"]),
        b_bulb,
        d_eff,
        cover_mm=cover,
        stirrup_dia_mm=max(end_stir["dia_mm"], mid_stir["dia_mm"]),
        fck_mpa=fck,
        fy_mpa=fy,
        allow_curtailment=True,
        ast_support_mm2=float(spec.get("ast_bot_sup_req_mm2", 0.0)),
    )
    top_main = size_flexural_bars(
        "Top Flange Main (B2)",
        float(spec["ast_top_req_mm2"]),
        b_web + 140.0,
        d_eff,
        cover_mm=cover,
        stirrup_dia_mm=mid_stir["dia_mm"],
        fck_mpa=fck,
        fy_mpa=fy,
        preferred_dias=(20, 25, 16),
        min_nos=4,
        allow_curtailment=False,
    )
    skin_bars = size_side_face_skin_bars(d_web_clear, b_web, D_gir)

    compliance_rows = [bot_main, top_main, end_stir, mid_stir, skin_bars]
    zero_def_check = verify_zero_deficit(compliance_rows)
    if not zero_def_check["all_pass"]:
        raise RuntimeError(f"STRUCTURAL REBAR AREA DEFICIT DETECTED: {zero_def_check}")

    # =========================================================================
    # STEP 2: AUTO-SCALE & AUTO-FIT VIEWPORTS ON ISO A1 (RANDOM-SPAN PROOF!)
    # =========================================================================
    elev_sc = _choose_elev_scale(L_gir, avail_paper_w_mm=465.0)
    sec_sc = 20.0 if D_tot <= 2100.0 else 25.0

    sheet = ConsultantSheet(sheet_id=f"DRAFTSMAN_TBEAM_{int(L_cc)}", paper="A1", base_scale=elev_sc)

    # Center Elevation in Left Zone [22 .. 522 mm] with right margin safety before Right Tower (556 mm)
    el_w_paper = L_gir / elev_sc
    el_x0_paper = max(24.0, 22.0 + 0.5 * (490.0 - el_w_paper))
    el_y0_paper = 428.0

    v_el = sheet.add_viewport(
        "Longitudinal_Elevation_Rebar",
        origin_paper_mm=(el_x0_paper, el_y0_paper),
        view_scale=elev_sc,
        crop_box_paper_mm=(14.0, 322.0, 542.0, 576.0),
    )

    # =========================================================================
    # STEP 3: ELEVATION CONCRETE OUTLINE (ZERO HATCHING IN REBAR VIEW — K-300!)
    # =========================================================================
    v_el.poly([(0.0, 0.0), (L_gir, 0.0), (L_gir, D_gir), (0.0, D_gir)], closed=True, layer="CONC_CUT")
    # Integral cast-in-situ deck slab band above girder top (dashed construction outline)
    v_el.poly([(0.0, D_gir), (L_gir, D_gir), (L_gir, D_tot), (0.0, D_tot)], closed=True, layer="CONC_HIDDEN")
    # Dashed bulb & flange transition lines along elevation
    v_el.seg(L_end_zone, h_bulb, L_gir - L_end_zone, h_bulb, layer="CONC_HIDDEN")
    v_el.seg(L_end_zone, h_bulb + h_splay, L_gir - L_end_zone, h_bulb + h_splay, layer="CONC_HIDDEN")
    v_el.seg(L_end_zone, 0.0, L_end_zone, D_gir, layer="CONC_HIDDEN")
    v_el.seg(L_gir - L_end_zone, 0.0, L_gir - L_end_zone, D_gir, layer="CONC_HIDDEN")

    # Bearing & Mid-Span Centerlines
    for xc, lbl in ((e_brg, "C/L BRG"), (0.5 * L_gir, "MID-SPAN"), (L_gir - e_brg, "C/L BRG")):
        v_el.centerline(xc, -v_el.p(9.0), xc, D_tot + v_el.p(10.0))
        v_el.text(xc, D_tot + v_el.p(11.5), lbl, h_paper=1.9, layer="TEXT_STD", align="BC")

    # Section Cut Arrows A-A (Mid-Span) & B-B (Near Support)
    x_cut_a = 0.5 * L_gir
    x_cut_b = e_brg + 0.45 * L_end_zone
    v_el.section_cut_arrow(x_cut_a, D_tot + v_el.p(4.0), "A", dir_dx=1.0, dir_dy=0.0, tail_len_paper=7.0)
    v_el.section_cut_arrow(x_cut_a, -v_el.p(4.5), "A", dir_dx=1.0, dir_dy=0.0, tail_len_paper=7.0)
    v_el.section_cut_arrow(x_cut_b, D_tot + v_el.p(4.0), "B", dir_dx=1.0, dir_dy=0.0, tail_len_paper=7.0)
    v_el.section_cut_arrow(x_cut_b, -v_el.p(4.5), "B", dir_dx=1.0, dir_dy=0.0, tail_len_paper=7.0)

    # =========================================================================
    # STEP 4 & 5: ELEVATION ACTIVE REBARS (K-300A: 1 REP BAR + |<---o--->| RANGE)
    # =========================================================================
    d_bot = bot_main["dia_mm"]
    d_top = top_main["dia_mm"]
    d_st_max = max(end_stir["dia_mm"], mid_stir["dia_mm"])
    y_bot1 = cover + d_st_max + 0.5 * d_bot
    y_bot2 = y_bot1 + max(d_bot + 40.0, 2.0 * d_bot)
    y_top1 = D_gir - cover - d_st_max - 0.5 * d_top
    hook_end = min(350.0, max(12.0 * d_bot, 220.0))

    # B1: Full-length bottom main bar (clean single LWPOLYLINE with 90-deg inward hooks strictly inside concrete!)
    b1_pts = [
        (cover + d_st_max, y_bot1 + hook_end),
        (cover + d_st_max, y_bot1),
        (L_gir - cover - d_st_max, y_bot1),
        (L_gir - cover - d_st_max, y_bot1 + hook_end),
    ]
    v_el.rebar_poly(b1_pts, layer="REBAR_MAIN")
    v_el.bar_callout(
        0.38 * L_gir, y_bot1,
        0.25 * L_gir, -v_el.p(28.0),
        "B1", f"{bot_main['nos_full']}-T{d_bot} FULL BOT MAIN",
        side="right", h_paper=2.0,
    )

    # B1A: CONDITIONAL Curtailed Bottom Bar — DRAWN ONLY IF STRUCTURALLY REQUIRED!
    curt_x1 = round(0.14 * L_gir / 50.0) * 50.0
    curt_x2 = L_gir - curt_x1
    curt_len = curt_x2 - curt_x1
    if bot_main["has_curtailment"]:
        v_el.rebar_poly(
            [(curt_x1, y_bot2), (curt_x2, y_bot2)],
            layer="REBAR_MAIN",
            start_slash_45=True,
            end_slash_45=True,
        )
        v_el.bar_callout(
            0.66 * L_gir, y_bot2,
            0.70 * L_gir, -v_el.p(28.0),
            "B1A", f"{bot_main['nos_curtailed']}-T{d_bot} CURTAILED (L={int(curt_len)})",
            side="right", h_paper=2.0,
        )

    # B2: Top longitudinal bars
    b2_pts = [
        (cover + d_st_max, y_top1 - 180.0),
        (cover + d_st_max, y_top1),
        (L_gir - cover - d_st_max, y_top1),
        (L_gir - cover - d_st_max, y_top1 - 180.0),
    ]
    v_el.rebar_poly(b2_pts, layer="REBAR_MAIN")
    v_el.bar_callout(
        0.58 * L_gir, y_top1,
        0.62 * L_gir, D_tot + v_el.p(21.0),
        "B2", f"{top_main['nos_total']}-T{d_top} TOP MAIN",
        side="right", h_paper=2.0,
    )

    # B3: CONDITIONAL Side-Face Skin Bars — DRAWN ONLY IF D_web_clear > 750 mm!
    if skin_bars["required"]:
        y_sk_bot = h_bulb + h_splay + 120.0
        y_sk_top = D_gir - h_tf - 120.0
        y_sk_mid = 0.5 * (y_sk_bot + y_sk_top)
        # K-300A: 1 representative horizontal skin bar + vertical range arrow inside web!
        v_el.rebar_poly([(cover + 25.0, y_sk_mid), (L_gir - cover - 25.0, y_sk_mid)], layer="REBAR_SEC")
        x_sk_rng = 0.78 * L_gir
        v_el.range_arrow(
            (x_sk_rng, y_sk_bot),
            (x_sk_rng, y_sk_top),
            cross_pt=(x_sk_rng, y_sk_mid),
            mark="B3",
            desc=f"{skin_bars['pairs']}x2-T{skin_bars['dia_mm']}@{skin_bars['spacing_mm']} SKIN",
            elbow_pt=(0.79 * L_gir, D_tot + v_el.p(14.5)),
            side="right",
            h_paper=1.90,
        )

    # S1 (End Zone) & S2 (Mid Zone) Stirrups — K-300A: 1 Representative Stirrup + |<---o--->| Range Arrow INSIDE concrete!
    x_s1_rep = 0.5 * (e_brg + L_end_zone)
    x_s2_rep = 0.5 * L_gir - 0.10 * L_gir
    y_st_bot = cover + 0.5 * end_stir["dia_mm"]
    y_st_top = D_gir + t_deck - cover - 15.0  # Projects cleanly into integral deck slab!
    y_rng_st = 0.42 * D_gir

    # Representative S1 stirrup at left & right end zones
    v_el.rebar_poly([(x_s1_rep, y_st_bot), (x_s1_rep, y_st_top)], layer="REBAR_SEC")
    v_el.rebar_poly([(L_gir - x_s1_rep, y_st_bot), (L_gir - x_s1_rep, y_st_top)], layer="REBAR_SEC")
    # Representative S2 stirrup in mid-span
    v_el.rebar_poly([(x_s2_rep, y_st_bot), (x_s2_rep, y_st_top)], layer="REBAR_SEC")

    v_el.range_arrow(
        (cover + 50.0, y_rng_st),
        (L_end_zone, y_rng_st),
        cross_pt=(x_s1_rep, y_rng_st),
        mark="S1",
        desc=f"END STIRRUPS {end_stir['label']}",
        elbow_pt=(0.06 * L_gir, -v_el.p(19.5)),
        side="right",
        h_paper=1.95,
    )
    v_el.range_arrow(
        (L_end_zone, y_rng_st),
        (L_gir - L_end_zone, y_rng_st),
        cross_pt=(x_s2_rep, y_rng_st),
        mark="S2",
        desc=f"MID STIRRUPS {mid_stir['label']}",
        elbow_pt=(0.54 * L_gir, -v_el.p(19.5)),
        side="right",
        h_paper=1.95,
    )
    # Right end-zone range arrow (matching S1)
    v_el.range_arrow(
        (L_gir - L_end_zone, y_rng_st),
        (L_gir - cover - 50.0, y_rng_st),
        cross_pt=(L_gir - x_s1_rep, y_rng_st),
        mark="S1",
        desc="",
        elbow_pt=(L_gir - 0.08 * L_gir, D_tot + v_el.p(21.0)),
        side="left",
        h_paper=1.9,
    )

    # STEP 6: CONDITIONAL LIFTING LUGS (L1) — DRAWN ONLY IF include_lifting_lugs=True!
    lug_x1 = round(0.15 * L_gir / 50.0) * 50.0
    lug_x2 = L_gir - lug_x1
    if include_lugs:
        for lx in (lug_x1, lug_x2):
            v_el.rebar_poly(
                [(lx - 180.0, D_gir - 420.0), (lx - 70.0, D_gir + 180.0), (lx + 70.0, D_gir + 180.0), (lx + 180.0, D_gir - 420.0)],
                layer="REBAR_MAIN",
            )
        v_el.bar_callout(
            lug_x1, D_gir + 180.0,
            lug_x1 - 0.04 * L_gir, D_tot + v_el.p(21.0),
            "L1", "4-12.7mm STRAND LIFTING LUG (2 LOC.)",
            side="right", h_paper=1.95,
        )

    # Live <> Dimension Chains on Elevation (clear of cut-flags A-A & B-B!)
    v_el.dim_h(0.0, L_gir, D_tot + v_el.p(35.0), D_tot, D_tot)
    v_el.dim_h(e_brg, L_gir - e_brg, D_tot + v_el.p(28.5), D_tot, D_tot)
    v_el.dim_h(0.0, L_end_zone, -v_el.p(11.5), 0.0, 0.0)
    v_el.dim_h(L_end_zone, L_gir - L_end_zone, -v_el.p(11.5), 0.0, 0.0)
    v_el.dim_h(L_gir - L_end_zone, L_gir, -v_el.p(11.5), 0.0, 0.0)
    v_el.dim_v(-v_el.p(10.0), 0.0, D_gir, 0.0, 0.0)
    v_el.dim_v(-v_el.p(10.0), D_gir, D_tot, 0.0, 0.0)
    v_el.dim_v(-v_el.p(18.0), 0.0, D_tot, 0.0, 0.0)

    v_el.view_title(
        0.5 * L_gir,
        -v_el.p(38.0),
        "LONGITUDINAL ELEVATION & REINFORCEMENT OF MAIN T-GIRDER",
        f"SCALE 1:{int(elev_sc)}  (SPAN C/C = {L_cc/1000.0:.2f}m | L_GIR = {int(L_gir)}mm | D = {int(D_gir)}+{int(t_deck)}mm)",
    )

    # =========================================================================
    # VIEW 2 (MID-SPAN SEC A-A) & VIEW 3 (SUPPORT SEC B-B) AT 1:20 — ALL DOTS 100% VISIBLE (K-300B)!
    # =========================================================================
    def _draw_section(view_id: str, ox_paper: float, title: str, is_end: bool) -> dict[str, Any]:
        vp = sheet.add_viewport(
            view_id,
            origin_paper_mm=(ox_paper, 128.0),
            view_scale=sec_sc,
            crop_box_paper_mm=(ox_paper - 92.0, 56.0, ox_paper + 125.0, 312.0),
        )
        st_cfg = end_stir if is_end else mid_stir
        d_st = st_cfg["dia_mm"]
        n_legs = st_cfg["legs"]
        w_st_zone = b_end if is_end else b_web

        # Concrete Section Outline (ZERO concrete hatching — K-300!)
        if is_end:
            pts = [
                (-0.5 * b_end, 0.0), (0.5 * b_end, 0.0),
                (0.5 * b_end, D_gir - h_tf), (0.5 * B_tf, D_gir - h_tf), (0.5 * B_tf, D_gir),
                (-0.5 * B_tf, D_gir), (-0.5 * B_tf, D_gir - h_tf), (-0.5 * b_end, D_gir - h_tf),
            ]
        else:
            pts = [
                (-0.5 * b_bulb, 0.0), (0.5 * b_bulb, 0.0), (0.5 * b_bulb, h_bulb),
                (0.5 * b_web, h_bulb + h_splay), (0.5 * b_web, D_gir - h_tf),
                (0.5 * B_tf, D_gir - h_tf), (0.5 * B_tf, D_gir),
                (-0.5 * B_tf, D_gir), (-0.5 * B_tf, D_gir - h_tf),
                (-0.5 * b_web, D_gir - h_tf), (-0.5 * b_web, h_bulb + h_splay), (-0.5 * b_bulb, h_bulb),
            ]
        vp.poly(pts, closed=True, layer="CONC_CUT")
        # Integral deck slab dashed band on top
        vp.poly([(-0.5 * B_tf, D_gir), (0.5 * B_tf, D_gir), (0.5 * B_tf, D_tot), (-0.5 * B_tf, D_tot)], closed=True, layer="CONC_HIDDEN")
        vp.centerline(0.0, -vp.p(8.0), 0.0, D_tot + vp.p(8.0))

        # Outer closed stirrup (strictly cover-locked inside concrete!)
        w_outer_st = w_st_zone - 2.0 * cover
        h_outer_st = (D_tot - cover - 15.0) - cover
        vp.rebar_stirrup_135(-0.5 * w_outer_st, cover, w_outer_st, h_outer_st, hook_corner="TL", layer="REBAR_SEC")

        # Inner closed stirrup loop ONLY IF 4-legged stirrups are required by Asv/s_req!
        if n_legs >= 4:
            w_inner_st = max(110.0, 0.44 * w_outer_st)
            vp.rebar_stirrup_135(-0.5 * w_inner_st, cover + d_st + 2.0, w_inner_st, h_outer_st - 2.0 * d_st - 4.0, hook_corner="TR", layer="REBAR_SEC")

        # Bulb confining link in mid-span when bulb wider than web
        if (not is_end) and (b_bulb > b_web + 60.0):
            w_blb_st = b_bulb - 2.0 * cover
            vp.rebar_stirrup_135(-0.5 * w_blb_st, cover, w_blb_st, h_bulb + 0.5 * h_splay - cover, hook_corner="TR", layer="REBAR_SEC")

        # K-300B: ALL Bottom Longitudinal Bar Dots 100% FULLY VISIBLE & TANGENTIAL Inside Stirrup!
        n_bot_here = bot_main["nos_total"] if (not is_end) else bot_main["nos_full"]
        w_bot_avail = (b_end if is_end else b_bulb) - 2.0 * (cover + d_st) - d_bot
        x_bl = -0.5 * w_bot_avail
        x_br = +0.5 * w_bot_avail
        y_b_start = cover + d_st + 0.5 * d_bot
        dy_b = max(d_bot + 40.0, 2.0 * d_bot)
        bot_layers = compute_layer_dot_coordinates(n_bot_here, d_bot, x_bl, x_br, y_b_start, dy_b, direction_up=True)
        for ly in bot_layers:
            for bx in ly["xs"]:
                vp.rebar_dot(bx, ly["y"], d_bot)

        # K-300B: ALL Top Longitudinal Bar Dots 100% FULLY VISIBLE & TANGENTIAL!
        w_top_avail = w_outer_st - 2.0 * d_st - d_top
        top_layers = compute_layer_dot_coordinates(
            top_main["nos_total"], d_top,
            -0.5 * w_top_avail, +0.5 * w_top_avail,
            D_gir - cover - d_st - 0.5 * d_top,
            max(d_top + 40.0, 2.0 * d_top),
            direction_up=False,
        )
        for ly in top_layers:
            for tx in ly["xs"]:
                vp.rebar_dot(tx, ly["y"], d_top)

        # K-300B: ALL Side-Face Skin Bar Dots (ONLY if skin_bars required!)
        if skin_bars["required"]:
            x_sk_face = 0.5 * w_outer_st - d_st - 0.5 * skin_bars["dia_mm"]
            y_s0 = h_bulb + h_splay + 100.0
            y_s1 = D_gir - h_tf - 100.0
            n_pr = skin_bars["pairs"]
            for i in range(n_pr):
                ys = y_s0 + (i + 0.5) * (y_s1 - y_s0) / float(n_pr)
                vp.rebar_dot(-x_sk_face, ys, skin_bars["dia_mm"])
                vp.rebar_dot(+x_sk_face, ys, skin_bars["dia_mm"])

        # Clean Non-Overlapping Section Callouts (strictly right side outside concrete!)
        x_elb = 0.5 * B_tf + vp.p(11.0)
        vp.bar_callout(
            top_layers[0]["xs"][-1], top_layers[0]["y"],
            x_elb, D_gir - 60.0,
            "B2", f"{top_main['nos_total']}-T{d_top}",
            side="right", h_paper=1.9,
        )
        vp.bar_callout(
            0.5 * w_outer_st, 0.56 * D_gir,
            x_elb, 0.56 * D_gir,
            "S1" if is_end else "S2", st_cfg["label"],
            side="right", h_paper=1.9,
        )
        if skin_bars["required"]:
            vp.bar_callout(
                0.5 * w_outer_st - d_st - 6.0, 0.38 * D_gir,
                x_elb, 0.38 * D_gir,
                "B3", f"{skin_bars['pairs']}x2-T{skin_bars['dia_mm']}",
                side="right", h_paper=1.9,
            )
        bot_mark = "B1" if (is_end or not bot_main["has_curtailment"]) else "B1+B1A"
        if not is_end and bot_main["has_curtailment"]:
            # Callout both marks individually for clean 100% parity
            vp.bar_callout(
                bot_layers[0]["xs"][-1], bot_layers[0]["y"],
                x_elb, bot_layers[0]["y"] + 30.0,
                "B1", f"{bot_main['nos_full']}-T{d_bot} (L1)",
                side="right", h_paper=1.9,
            )
            vp.bar_callout(
                bot_layers[-1]["xs"][-1], bot_layers[-1]["y"],
                x_elb, bot_layers[-1]["y"] + 160.0,
                "B1A", f"{bot_main['nos_curtailed']}-T{d_bot} (CURT.)",
                side="right", h_paper=1.9,
            )
        else:
            vp.bar_callout(
                bot_layers[0]["xs"][-1], bot_layers[0]["y"],
                x_elb, bot_layers[0]["y"] + 40.0,
                "B1", f"{n_bot_here}-T{d_bot} ({len(bot_layers)}L)",
                side="right", h_paper=1.9,
            )

        # Clean External Dimension Chains (left & top/bottom)
        vp.dim_h(-0.5 * B_tf, 0.5 * B_tf, D_tot + vp.p(10.0), D_tot, D_tot)
        vp.dim_h(-0.5 * (b_end if is_end else b_bulb), 0.5 * (b_end if is_end else b_bulb), -vp.p(9.0), 0.0, 0.0)
        vp.dim_v(-0.5 * B_tf - vp.p(9.0), 0.0, D_gir, -0.5 * B_tf, -0.5 * B_tf)
        vp.dim_v(-0.5 * B_tf - vp.p(9.0), D_gir, D_tot, -0.5 * B_tf, -0.5 * B_tf)
        vp.dim_v(-0.5 * B_tf - vp.p(17.0), 0.0, D_tot, -0.5 * B_tf, -0.5 * B_tf)

        vp.view_title(
            0.0,
            -vp.p(24.0),
            title,
            f"SCALE 1:{int(sec_sc)}  ({n_bot_here} BOT DOTS | {n_legs}L STIRRUPS)",
        )
        return {"n_bot_dots": n_bot_here, "bot_layers": bot_layers, "n_top_dots": top_main["nos_total"]}

    sec_a_info = _draw_section("Section_AA_MidSpan", 142.0, "SECTION A-A (AT MID-SPAN)", is_end=False)
    sec_b_info = _draw_section("Section_BB_Support", 386.0, "SECTION B-B (AT END ZONE)", is_end=True)

    # =========================================================================
    # STEP 7: RIGHT TOWER — IRC:112 STEEL AREA COMPLIANCE TABLE + ACTIVE-ONLY BBS + NOTES
    # =========================================================================
    x_rt = 556.0
    w_rt = 270.0

    # Table 1: LIVE IRC:112 / IS:1786 BAR-AREA VERIFICATION TABLE (PROVES Ast_prov >= Ast_req!)
    comp_table_rows: list[list[str]] = []
    comp_table_rows.append([
        "BOT MAIN (B1/B1A)",
        f"{bot_main['ast_gov_mm2']:.0f} mm2",
        f"{bot_main['ast_prov_mm2']:.0f} mm2",
        bot_main["label_total"],
        f"{bot_main['dc_ratio']:.2f} {bot_main['status']}",
    ])
    comp_table_rows.append([
        "TOP MAIN (B2)",
        f"{top_main['ast_gov_mm2']:.0f} mm2",
        f"{top_main['ast_prov_mm2']:.0f} mm2",
        top_main["label_total"],
        f"{top_main['dc_ratio']:.2f} {top_main['status']}",
    ])
    comp_table_rows.append([
        "END SHEAR (S1)",
        f"{end_stir['asv_s_gov']:.2f} mm2/mm",
        f"{end_stir['asv_s_prov']:.2f} mm2/mm",
        end_stir["label"],
        f"{end_stir['dc_ratio']:.2f} {end_stir['status']}",
    ])
    comp_table_rows.append([
        "MID SHEAR (S2)",
        f"{mid_stir['asv_s_gov']:.2f} mm2/mm",
        f"{mid_stir['asv_s_prov']:.2f} mm2/mm",
        mid_stir["label"],
        f"{mid_stir['dc_ratio']:.2f} {mid_stir['status']}",
    ])
    comp_table_rows.append([
        "SKIN WEB (B3)",
        f"{skin_bars['ast_req_mm2']:.0f} mm2" if skin_bars["required"] else "D_web<=750",
        f"{skin_bars['ast_prov_mm2']:.0f} mm2" if skin_bars["required"] else "SKIPPED",
        skin_bars["label"],
        "PASS" if skin_bars["required"] else "OMITTED",
    ])

    y_after_comp = sheet.draw_data_table(
        x_rt,
        566.0,
        "IRC:112 / IS:1786 BAR-AREA COMPLIANCE CHECK (0 DEFICIT)",
        ["STRUCTURAL ZONE", "REQ (GOV)", "PROVIDED", "SELECTED BAR", "D/C STATUS"],
        [52.0, 44.0, 46.0, 74.0, 54.0],
        comp_table_rows,
        row_h_mm=7.4,
        hdr_h_mm=7.5,
        h_txt=1.65,
        register_view_id="Steel_Area_Compliance_Table",
    )

    # Table 2: ACTIVE-ONLY VECTOR IS:2502 BBS (ONLY DRAWN BARS APPEAR — 100% BIDIRECTIONAL PARITY!)
    n_s1_each_end = int(math.floor((L_end_zone - cover - 50.0) / end_stir["spacing_mm"])) + 1
    n_s1_tot = 2 * n_s1_each_end
    n_s2_tot = int(math.floor((L_gir - 2.0 * L_end_zone) / mid_stir["spacing_mm"])) + 1

    # Stirrup cut length (outer closed + inner closed if 4L)
    s1_perim = 2.0 * ((b_end - 2 * cover) + (D_tot - 2 * cover - 15.0)) + 24.0 * end_stir["dia_mm"]
    if end_stir["legs"] >= 4:
        s1_perim += 2.0 * (0.44 * (b_end - 2 * cover) + (D_tot - 2 * cover - 35.0)) + 24.0 * end_stir["dia_mm"]
    s2_perim = 2.0 * ((b_web - 2 * cover) + (D_tot - 2 * cover - 15.0)) + 24.0 * mid_stir["dia_mm"]
    if mid_stir["legs"] >= 4:
        s2_perim += 2.0 * (0.44 * (b_web - 2 * cover) + (D_tot - 2 * cover - 35.0)) + 24.0 * mid_stir["dia_mm"]

    # Account for <= 12m stock lap (IRC:112) on long longitudinal bars
    lap_b1 = ld_mm(d_bot, fck, fy)
    laps_b1 = max(0, int(math.ceil(L_gir / 11500.0)) - 1)
    cut_b1 = (L_gir - 2.0 * cover) + 2.0 * hook_end + laps_b1 * lap_b1

    lap_b2 = ld_mm(d_top, fck, fy)
    laps_b2 = max(0, int(math.ceil(L_gir / 11500.0)) - 1)
    cut_b2 = (L_gir - 2.0 * cover) + 360.0 + laps_b2 * lap_b2

    bbs_rows: list[dict[str, Any]] = [
        {
            "mark": "B1",
            "dia": d_bot,
            "loc": f"BOT FULL ({bot_main['layers_count']}L)",
            "nos": bot_main["nos_full"],
            "shape": "u_bar",
            "dims": f"{int(hook_end)}+{int(L_gir-2*cover)}+{int(hook_end)}",
            "cut_len_mm": round(cut_b1),
        }
    ]
    if bot_main["has_curtailment"]:
        bbs_rows.append({
            "mark": "B1A",
            "dia": d_bot,
            "loc": "BOT CURTAILED",
            "nos": bot_main["nos_curtailed"],
            "shape": "straight",
            "dims": f"{int(curt_len)}",
            "cut_len_mm": round(curt_len),
        })
    bbs_rows.append({
        "mark": "B2",
        "dia": d_top,
        "loc": "TOP FLANGE",
        "nos": top_main["nos_total"],
        "shape": "u_bar",
        "dims": f"180+{int(L_gir-2*cover)}+180",
        "cut_len_mm": round(cut_b2),
    })
    if skin_bars["required"]:
        cut_b3 = (L_gir - 2.0 * cover) + max(0, int(math.ceil(L_gir / 11500.0)) - 1) * ld_mm(skin_bars["dia_mm"], fck, fy)
        bbs_rows.append({
            "mark": "B3",
            "dia": skin_bars["dia_mm"],
            "loc": f"SKIN @{skin_bars['spacing_mm']} E.F.",
            "nos": skin_bars["nos_total"],
            "shape": "straight",
            "dims": f"{int(L_gir-2*cover)}",
            "cut_len_mm": round(cut_b3),
        })
    bbs_rows.append({
        "mark": "S1",
        "dia": end_stir["dia_mm"],
        "loc": f"END {end_stir['legs']}L@{end_stir['spacing_mm']}",
        "nos": n_s1_tot,
        "shape": "stirrup",
        "dims": f"{int(b_end-2*cover)}x{int(D_tot-2*cover-15)}",
        "cut_len_mm": round(s1_perim),
    })
    bbs_rows.append({
        "mark": "S2",
        "dia": mid_stir["dia_mm"],
        "loc": f"MID {mid_stir['legs']}L@{mid_stir['spacing_mm']}",
        "nos": n_s2_tot,
        "shape": "stirrup",
        "dims": f"{int(b_web-2*cover)}x{int(D_tot-2*cover-15)}",
        "cut_len_mm": round(s2_perim),
    })
    if include_lugs:
        bbs_rows.append({
            "mark": "L1",
            "dia": 13,
            "loc": "LIFTING LUGS",
            "nos": 8,
            "shape": "u_bar",
            "dims": "STRAND LOOP 1950",
            "cut_len_mm": 1950,
        })

    pre_tot_kg = sum(
        round(int(r["nos"]) * (float(r["cut_len_mm"]) / 1000.0) * round((int(r["dia"]) ** 2) / 162.2, 3), 1)
        for r in bbs_rows
    )
    y_after_bbs, total_kg = sheet.draw_vector_bbs_table(
        x_rt,
        y_after_comp - 8.0,
        bbs_rows,
        title=f"BAR BENDING SCHEDULE — PER 1 GIRDER (TOTAL x{n_girders}G = {pre_tot_kg*n_girders/1000.0:.2f} MT)",
        width_mm=w_rt,
        row_h_mm=9.2,
    )

    notes_items = [
        f"ALL DIMENSIONS ARE IN MILLIMETRES UNLESS OTHERWISE SPECIFIED. CONCRETE GRADE M{fck}, STEEL Fe-{fy}D (IS:1786).",
        f"CLEAR COVER TO OUTERMOST REINFORCEMENT = {int(cover)} mm (IRC:112-2020 TABLE 14.2).",
        f"ALL REBAR SIZES, COUNTS & PITCHES AUTO-VERIFIED AGAINST HANDOVER Ast_req & Asv/s_req WITH ZERO DEFICIT (D/C <= 1.00).",
        f"LAPPING OF LONGITUDINAL BARS (>12m STOCK) SHALL BE STAGGERED (MAX 50% AT ONE SECTION), Ld = {lap_b1} mm FOR T{d_bot}.",
        f"ACTIVE COMPONENTS: CURTAILMENT={'INCLUDED' if bot_main['has_curtailment'] else 'NOT REQUIRED (SKIPPED)'} | SKIN BARS={'INCLUDED' if skin_bars['required'] else 'SKIPPED (D_web<=750)'} | LIFTING LUGS={'INCLUDED' if include_lugs else 'SKIPPED (CAST-IN-SITU)'}.",
    ]
    sheet.draw_notes_block(
        x_rt,
        y_after_bbs - 8.0,
        notes_items,
        title="GENERAL ENGINEERING & DETAILING NOTES:-",
        max_chars=74,
        line_step_mm=4.4,
        h_txt=1.80,
    )

    # Full-width Consultant Titleblock
    sheet.draw_consultant_frame_and_titleblock({
        "client": spec.get("client", "PWD B&R / IRRIGATION DEPARTMENT HARYANA"),
        "project": spec.get("project", f"PROPOSED {L_cc/1000.0:.2f}m SPAN RCC T-GIRDER BRIDGE ({n_girders}-GIRDER)"),
        "consultant": "AAKLAN INFRA CONSULTANCY",
        "sheet_title": f"MAIN RCC T-GIRDER REINFORCEMENT (DRAFTSMAN STEP-BY-STEP SOP)\nSPAN C/C = {L_cc/1000.0:.2f}m | D = {int(D_gir)}+{int(t_deck)}mm | Ast/Asv AUTO-VERIFIED",
        "drg_no": spec.get("drg_no", f"AIC-TBM-PILOT-{int(L_cc)}"),
        "scale": f"1:{int(elev_sc)} / 1:{int(sec_sc)}",
        "rev": "R0",
    })

    parity = sheet.verify_bidirectional_bbs_parity()
    if not parity.get("ok"):
        raise RuntimeError(f"BBS PARITY FAILED: {parity}")

    res = sheet.save_and_render(out_dir, stem=stem, dpi=dpi)

    # Generate zoomed high-DPI verification crops (Mid-Span Sec A-A, Support Sec B-B, Elevation Left/Mid, Compliance + BBS)
    white_png = out_dir / f"{stem}_WHITE.png"
    crops_dir = out_dir / f"{stem}_zoom_crops"
    crops_dir.mkdir(exist_ok=True)
    zoom_paths: list[str] = []
    if white_png.is_file():
        with Image.open(white_png) as im:
            W, H = im.size
            crop_boxes = {
                "01_elevation": (int(0.01 * W), int(0.02 * H), int(0.65 * W), int(0.47 * H)),
                "02_sections_AA_BB": (int(0.02 * W), int(0.46 * H), int(0.65 * W), int(0.92 * H)),
                "03_compliance_and_bbs": (int(0.65 * W), int(0.02 * H), int(0.99 * W), int(0.92 * H)),
            }
            for cname, box in crop_boxes.items():
                cp = crops_dir / f"{cname}.png"
                im.crop(box).save(str(cp))
                zoom_paths.append(str(cp))

    res.update({
        "span_cc_m": round(L_cc / 1000.0, 2),
        "elev_scale": int(elev_sc),
        "sec_scale": int(sec_sc),
        "bot_main": bot_main,
        "top_main": top_main,
        "end_stirrup": end_stir,
        "mid_stirrup": mid_stir,
        "skin_bars": skin_bars,
        "include_lifting_lugs": include_lugs,
        "zero_deficit_check": zero_def_check,
        "bbs_parity": parity,
        "total_kg_per_girder": total_kg,
        "sec_a_dots": sec_a_info["n_bot_dots"],
        "sec_b_dots": sec_b_info["n_bot_dots"],
        "zoom_crops": zoom_paths,
    })
    return res


def main() -> None:
    out_root = Path(r"C:\Users\LAPTOP PC\Downloads\Draftsman_Component_SOP_Pilot_Proof_2026-12-16")
    out_root.mkdir(parents=True, exist_ok=True)

    # CASE A: Random 21.50m Heavy 4-Girder Span (Curtailment ON, 4L Stirrups, Skin Bars ON, Lifting Lugs OFF)
    case_a = {
        "L_cc_mm": 21500.0,
        "D_girder_mm": 1750.0,
        "t_deck_mm": 220.0,
        "b_web_mm": 350.0,
        "b_end_mm": 550.0,
        "b_bulb_mm": 550.0,
        "n_girders": 4,
        "fck_mpa": 35,
        "fy_mpa": 500,
        "cover_mm": 40.0,
        "ast_bot_mid_req_mm2": 8400.0,
        "ast_bot_sup_req_mm2": 3600.0,
        "ast_top_req_mm2": 1800.0,
        "asv_s_end_req": 1.95,
        "asv_s_mid_req": 0.85,
        "include_lifting_lugs": False,
        "drg_no": "AIC-PILOT-21P5M-HEAVY",
    }

    # CASE B: Random 13.20m Compact 3-Girder Span (Curtailment OFF/SKIPPED, 2L Stirrups, Skin Bars SKIPPED, Lifting Lugs ON)
    case_b = {
        "L_cc_mm": 13200.0,
        "D_girder_mm": 1100.0,
        "t_deck_mm": 200.0,
        "b_web_mm": 300.0,
        "b_end_mm": 480.0,
        "b_bulb_mm": 480.0,
        "n_girders": 3,
        "fck_mpa": 35,
        "fy_mpa": 500,
        "cover_mm": 40.0,
        "ast_bot_mid_req_mm2": 3900.0,
        "ast_bot_sup_req_mm2": 3200.0,
        "ast_top_req_mm2": 1100.0,
        "asv_s_end_req": 1.15,
        "asv_s_mid_req": 0.55,
        "include_lifting_lugs": True,
        "drg_no": "AIC-PILOT-13P2M-COMPACT",
    }

    res_a = build_draftsman_tgirder_component_sheet(case_a, out_root, "CaseA_21p5m_Heavy_4G_Curtail_4L_NoLugs", dpi=300)
    res_b = build_draftsman_tgirder_component_sheet(case_b, out_root, "CaseB_13p2m_Compact_3G_NoCurtail_2L_WithLugs", dpi=300)

    summary = {"case_a": res_a, "case_b": res_b}
    (out_root / "PILOT_VERIFICATION_SUMMARY.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({
        "case_a": {
            "span_m": res_a["span_cc_m"],
            "elev_scale": res_a["elev_scale"],
            "bot_main": res_a["bot_main"]["label_total"],
            "curtailment": res_a["bot_main"]["label_curtailed"],
            "end_stirrup": res_a["end_stirrup"]["label"],
            "mid_stirrup": res_a["mid_stirrup"]["label"],
            "skin_bars": res_a["skin_bars"]["label"],
            "lugs": res_a["include_lifting_lugs"],
            "sec_a_dots": res_a["sec_a_dots"],
            "sec_b_dots": res_a["sec_b_dots"],
            "zero_deficit": res_a["zero_deficit_check"]["all_pass"],
            "bbs_parity": res_a["bbs_parity"]["ok"],
            "total_kg_per_girder": res_a["total_kg_per_girder"],
        },
        "case_b": {
            "span_m": res_b["span_cc_m"],
            "elev_scale": res_b["elev_scale"],
            "bot_main": res_b["bot_main"]["label_total"],
            "curtailment": res_b["bot_main"]["label_curtailed"],
            "end_stirrup": res_b["end_stirrup"]["label"],
            "mid_stirrup": res_b["mid_stirrup"]["label"],
            "skin_bars": res_b["skin_bars"]["label"],
            "lugs": res_b["include_lifting_lugs"],
            "sec_a_dots": res_b["sec_a_dots"],
            "sec_b_dots": res_b["sec_b_dots"],
            "zero_deficit": res_b["zero_deficit_check"]["all_pass"],
            "bbs_parity": res_b["bbs_parity"]["ok"],
            "total_kg_per_girder": res_b["total_kg_per_girder"],
        },
    }, indent=2))


if __name__ == "__main__":
    main()
