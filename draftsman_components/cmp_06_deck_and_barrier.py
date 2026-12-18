# -*- coding: utf-8 -*-
"""CMP-06: Bridge Deck Slab & True Inward-Normal M40 NJ Crash Barrier Reinforcement & BBS (v3.0 — `K-305`).

Handles ANY deck width (7.5-22m), girder spacing, overhang cantilever, 2.5% crossfall camber,
IRC:112 auto-sized transverse & longitudinal mats (0 DEFICIT), conditional NJ Crash Barrier (`CB1/CB2`),
and 100% Bidirectional Vector BBS!
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from sheet_templates_lib.rebar_area_engine import size_slab_spacing_bars, verify_zero_deficit
from sheet_templates_lib.sheet_cad_engine import ConsultantSheet


def build_cmp_06_deck_and_barrier(
    spec: dict[str, Any],
    out_dir: Path,
    stem: str = "CMP06_Deck_Slab_And_NJ_Barrier_Rebar",
    *,
    dpi: int = 300,
) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    W_deck = float(spec.get("overall_width_mm", spec.get("deck_width_mm", 10500.0)))
    W_cw = float(spec.get("carriageway_mm", max(6500.0, W_deck - 1000.0)))
    L_span = float(spec.get("L_cc_mm", 21500.0))
    t_deck = float(spec.get("deck_slab_mm", 220.0))
    n_girders = max(2, int(spec.get("n_girders", 4)))
    cover = float(spec.get("cover_mm", 40.0))
    fck = int(spec.get("fck_mpa", 35))
    fy = int(spec.get("fy_mpa", 500))
    include_cb = bool(spec.get("include_crash_barrier", True))

    # IRC:112 Deck Slab Auto-Sizing (0 DEFICIT)
    d1_tt = size_slab_spacing_bars("Deck Trans. Top Cantilever (D1)", float(spec.get("ast_deck_trans_top_mm2_m", 1550.0)), t_deck, fck, fy, preferred_dias=(16, 20, 12))
    d2_tb = size_slab_spacing_bars("Deck Trans. Bot Sagging (D2)", float(spec.get("ast_deck_trans_bot_mm2_m", 1350.0)), t_deck, fck, fy, preferred_dias=(16, 12, 20))
    d3_lt = size_slab_spacing_bars("Deck Long. Top Dist. (D3)", float(spec.get("ast_deck_long_top_mm2_m", 780.0)), t_deck, fck, fy, preferred_dias=(12, 10, 16))
    d4_lb = size_slab_spacing_bars("Deck Long. Bot Dist. (D4)", float(spec.get("ast_deck_long_bot_mm2_m", 780.0)), t_deck, fck, fy, preferred_dias=(12, 10, 16))
    zchk = verify_zero_deficit([d1_tt, d2_tb, d3_lt, d4_lb])
    if not zchk["all_pass"]:
        raise RuntimeError(f"DECK SLAB REBAR DEFICIT: {zchk}")

    sc_xs = 25.0 if W_deck <= 11500.0 else (35.0 if W_deck <= 16000.0 else 50.0)
    sheet = ConsultantSheet(sheet_id=f"CMP06_DECK_{int(W_deck)}", paper="A1", base_scale=sc_xs)

    # VIEW 1: TRANSVERSE DECK SECTION (Top-Left, 1:sc_xs)
    v_xs = sheet.add_viewport("Deck_Transverse_Section", origin_paper_mm=(282.0, 442.0), view_scale=sc_xs, crop_box_paper_mm=(14.0, 355.0, 548.0, 575.0))
    hw = 0.5 * W_deck
    cam = 0.025 * 0.5 * W_cw
    pts_d = [(-hw, 0.0), (hw, 0.0), (hw, t_deck), (0.0, t_deck + cam), (-hw, t_deck)]
    v_xs.poly(pts_d, closed=True, layer="CONC_CUT")
    # Girder support stub markers under deck
    g_span = W_deck - 2200.0
    for gi in range(n_girders):
        gx = -0.5 * g_span + gi * (g_span / max(1, n_girders - 1))
        v_xs.poly([(gx - 220.0, -350.0), (gx - 220.0, 0.0), (gx + 220.0, 0.0), (gx + 220.0, -350.0)], closed=False, layer="CONC_HIDDEN")

    # D1 Top Transverse & D2 Bottom Transverse following true 2.5% deck camber!
    v_xs.rebar_poly([(-hw + cover, t_deck - cover), (0.0, t_deck + cam - cover), (hw - cover, t_deck - cover)], layer="REBAR_MAIN")
    v_xs.rebar_poly([(-hw + cover, cover), (hw - cover, cover)], layer="REBAR_MAIN")
    # K-300B: ALL D3 & D4 Longitudinal Dots 100% VISIBLE & TANGENTIAL across deck width!
    n_d3 = int(math.floor((W_deck - 2.0 * cover) / d3_lt["spacing_mm"])) + 1
    n_d4 = int(math.floor((W_deck - 2.0 * cover) / d4_lb["spacing_mm"])) + 1
    for i in range(n_d3):
        xd = -hw + cover + 40.0 + i * ((W_deck - 2.0 * cover - 80.0) / max(1, n_d3 - 1))
        yc_top = t_deck + cam * (1.0 - abs(xd) / hw) - cover - 16.0
        v_xs.rebar_dot(xd, yc_top, d3_lt["dia_mm"])
    v_xs.rebar_dot_row(-hw + cover + 40.0, cover + 16.0, hw - cover - 40.0, cover + 16.0, n_d4, d4_lb["dia_mm"])

    v_xs.bar_callout(-0.28 * hw, t_deck + cam * 0.7 - cover, -0.34 * hw, t_deck + cam + v_xs.p(15.0), "D1", f"TRANS TOP {d1_tt['label']}", side="right", h_paper=1.9)
    v_xs.bar_callout(0.28 * hw, cover, 0.24 * hw, -v_xs.p(18.0), "D2", f"TRANS BOT {d2_tb['label']}", side="right", h_paper=1.9)
    v_xs.bar_callout(0.45 * hw, t_deck + cam * 0.5 - cover - 16.0, 0.40 * hw, t_deck + cam + v_xs.p(15.0), "D3", f"LONG TOP {d3_lt['label']}", side="right", h_paper=1.9)
    v_xs.bar_callout(-0.42 * hw, cover + 16.0, -0.58 * hw, -v_xs.p(18.0), "D4", f"LONG BOT {d4_lb['label']}", side="right", h_paper=1.9)
    v_xs.dim_h(-hw, hw, t_deck + cam + v_xs.p(25.0), t_deck, t_deck)
    v_xs.dim_v(-hw - v_xs.p(9.0), 0.0, t_deck, -hw, -hw)
    v_xs.view_title(0.0, -v_xs.p(28.0), "TRANSVERSE SECTION OF CAST-IN-SITU DECK SLAB", f"SCALE 1:{int(sc_xs)}  |  W = {int(W_deck)}mm | t = {int(t_deck)}mm | 2.5% CAMBER")

    # VIEW 2 (Bottom-Left): ENLARGED 1:15 M40 NJ CRASH BARRIER (CONDITIONAL — DRAWN ONLY IF include_crash_barrier=True!)
    if include_cb:
        v_cb = sheet.add_viewport("NJ_Crash_Barrier_Detail", origin_paper_mm=(160.0, 128.0), view_scale=15.0, crop_box_paper_mm=(45.0, 56.0, 420.0, 325.0))
        # True IRC:5 New Jersey Crash Barrier profile (base 450, height 950, top 175) sitting on deck slab
        cb_pts = [(0.0, 0.0), (450.0, 0.0), (450.0, 250.0), (260.0, 460.0), (175.0, 950.0), (0.0, 950.0)]
        v_cb.poly(cb_pts, closed=True, layer="CONC_CUT")
        v_cb.poly([(0.0, -t_deck), (780.0, -t_deck), (780.0, 0.0), (0.0, 0.0)], closed=True, layer="CONC_HIDDEN")
        # True INWARD-NORMAL closed/anchored loop CB1 strictly inside sloped concrete cover (40mm)!
        c_cb = 40.0
        cb1_pts = [
            (c_cb, -t_deck + c_cb), (c_cb, 950.0 - c_cb), (175.0 - c_cb, 950.0 - c_cb),
            (260.0 - c_cb, 460.0 - 15.0), (450.0 - c_cb, 250.0 - 15.0), (450.0 - c_cb, -t_deck + c_cb + 20.0),
            (620.0, -t_deck + c_cb + 20.0),
        ]
        v_cb.rebar_poly(cb1_pts, layer="REBAR_MAIN")
        # Longitudinal distribution dots CB2 strictly inside CB1 loop!
        for bx, by in ((c_cb + 14, 150), (c_cb + 14, 380), (c_cb + 14, 620), (c_cb + 14, 870), (175 - c_cb - 14, 870), (205, 620), (245, 420), (450 - c_cb - 14, 200)):
            v_cb.rebar_dot(bx, by, 12.0)
        v_cb.bar_callout(220.0, 470.0, 560.0, 620.0, "CB1", "T12@150 c/c NJ BARRIER LOOP", side="right", h_paper=1.95)
        v_cb.bar_callout(175 - c_cb - 14, 870.0, 560.0, 840.0, "CB2", "8-T12 LONG. DISTRIBUTION", side="right", h_paper=1.95)
        v_cb.dim_h(0.0, 450.0, -t_deck - v_cb.p(9.0), -t_deck, -t_deck)
        v_cb.dim_v(-v_cb.p(9.0), 0.0, 950.0, 0.0, 0.0)
        v_cb.view_title(240.0, -t_deck - v_cb.p(20.0), "ENLARGED DETAIL OF M40 NJ CRASH BARRIER (INWARD-NORMAL)", "SCALE 1:15  (ZERO PROTRUSION COVER-LOCKED)")

    # RIGHT TOWER: COMPLIANCE + ACTIVE BBS + NOTES
    x_rt, w_rt = 556.0, 270.0
    comp_rows = [
        ["TRANS TOP (D1)", f"{d1_tt['ast_gov_mm2_m']:.0f}", f"{d1_tt['ast_prov_mm2_m']:.0f}", d1_tt["label"], f"{d1_tt['dc_ratio']:.2f} PASS"],
        ["TRANS BOT (D2)", f"{d2_tb['ast_gov_mm2_m']:.0f}", f"{d2_tb['ast_prov_mm2_m']:.0f}", d2_tb["label"], f"{d2_tb['dc_ratio']:.2f} PASS"],
        ["LONG TOP (D3)", f"{d3_lt['ast_gov_mm2_m']:.0f}", f"{d3_lt['ast_prov_mm2_m']:.0f}", d3_lt["label"], f"{d3_lt['dc_ratio']:.2f} PASS"],
        ["LONG BOT (D4)", f"{d4_lb['ast_gov_mm2_m']:.0f}", f"{d4_lb['ast_prov_mm2_m']:.0f}", d4_lb["label"], f"{d4_lb['dc_ratio']:.2f} PASS"],
    ]
    y_c = sheet.draw_data_table(x_rt, 566.0, "IRC:112 DECK SLAB BAR-AREA COMPLIANCE (0 DEFICIT)", ["ZONE", "REQ/m", "PROV/m", "BAR", "D/C"], [52.0, 42.0, 42.0, 78.0, 56.0], comp_rows, row_h_mm=7.2, hdr_h_mm=7.4, h_txt=1.65)

    n_d1 = int(math.floor(L_span / d1_tt["spacing_mm"])) + 1
    n_d2 = int(math.floor(L_span / d2_tb["spacing_mm"])) + 1
    bbs_rows = [
        {"mark": "D1", "dia": d1_tt["dia_mm"], "loc": f"TRANS TOP @{d1_tt['spacing_mm']}", "nos": n_d1, "shape": "straight", "dims": f"{int(W_deck-2*cover)}", "cut_len_mm": round(W_deck - 2 * cover)},
        {"mark": "D2", "dia": d2_tb["dia_mm"], "loc": f"TRANS BOT @{d2_tb['spacing_mm']}", "nos": n_d2, "shape": "straight", "dims": f"{int(W_deck-2*cover)}", "cut_len_mm": round(W_deck - 2 * cover)},
        {"mark": "D3", "dia": d3_lt["dia_mm"], "loc": f"LONG TOP @{d3_lt['spacing_mm']}", "nos": n_d3, "shape": "straight", "dims": f"{int(L_span-2*cover)}", "cut_len_mm": round(L_span - 2 * cover + 800)},
        {"mark": "D4", "dia": d4_lb["dia_mm"], "loc": f"LONG BOT @{d4_lb['spacing_mm']}", "nos": n_d4, "shape": "straight", "dims": f"{int(L_span-2*cover)}", "cut_len_mm": round(L_span - 2 * cover + 800)},
    ]
    if include_cb:
        n_cb1 = 2 * (int(math.floor(L_span / 150.0)) + 1)
        bbs_rows.append({"mark": "CB1", "dia": 12, "loc": "NJ BARRIER @150", "nos": n_cb1, "shape": "u_bar", "dims": "SLOPED LOOP 2650", "cut_len_mm": 2650})
        bbs_rows.append({"mark": "CB2", "dia": 12, "loc": "NJ LONG. (2 SIDES)", "nos": 16, "shape": "straight", "dims": f"{int(L_span-2*cover)}", "cut_len_mm": round(L_span - 2 * cover + 600)})

    y_b, tot_kg = sheet.draw_vector_bbs_table(x_rt, y_c - 8.0, bbs_rows, title="BAR BENDING SCHEDULE — DECK & BARRIER (1 SPAN)", width_mm=w_rt, row_h_mm=8.8)
    sheet.draw_notes_block(x_rt, y_b - 7.0, [f"DECK SLAB CONCRETE M{fck}, CRASH BARRIER M40, STEEL Fe-{fy}D, COVER = {int(cover)}mm.", "ALL LONGITUDINAL LAPS >12m SHALL BE STAGGERED (MAX 50% AT ONE SECTION)."], title="NOTES:-", max_chars=74, line_step_mm=4.4, h_txt=1.78)
    sheet.draw_consultant_frame_and_titleblock({
        "client": spec.get("client", "PWD B&R / IRRIGATION DEPARTMENT HARYANA"),
        "project": spec.get("project", f"PROPOSED {L_span/1000:.2f}m SPAN BRIDGE (W={W_deck/1000:.2f}m)"),
        "consultant": "AAKLAN INFRA CONSULTANCY",
        "sheet_title": f"DECK SLAB & {'M40 NJ CRASH BARRIER ' if include_cb else ''}REINFORCEMENT\nW = {W_deck/1000:.2f}m | t = {int(t_deck)}mm | L = {L_span/1000:.2f}m",
        "drg_no": spec.get("drg_no", f"AIC-DECK-{int(W_deck)}"),
        "scale": f"1:{int(sc_xs)} / 1:15",
        "rev": "R0",
    })
    parity = sheet.verify_bidirectional_bbs_parity()
    if not parity.get("ok"):
        raise RuntimeError(f"DECK BBS PARITY FAIL: {parity}")
    res = sheet.save_and_render(out_dir, stem=stem, dpi=dpi)
    res.update({"component_id": "CMP-06", "zero_deficit": zchk["all_pass"], "bbs_parity": parity["ok"], "total_kg": tot_kg})
    return res
