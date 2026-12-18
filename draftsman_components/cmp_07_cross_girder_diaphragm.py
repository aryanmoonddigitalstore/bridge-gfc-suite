# -*- coding: utf-8 -*-
"""CMP-07: End & Intermediate Cross-Girder / Diaphragm Reinforcement & BBS (v3.0 — `K-305`).

Flexible for ANY girder count (`3..6`), ANY spacing, `diaphragm_role='end_jacking'` (draws jack zones +
conditional `JM` serpentine jacking mesh!) OR `diaphragm_role='intermediate'` (cleanly skips jacking mesh!).
IRC:112 `Ast_req / Asv_req` auto-sized (0 DEFICIT), single-polyline 135-deg stirrups, 100% BBS parity!
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from sheet_templates_lib.rebar_area_engine import (
    compute_layer_dot_coordinates,
    size_flexural_bars,
    size_shear_stirrups,
    verify_zero_deficit,
)
from sheet_templates_lib.sheet_cad_engine import ConsultantSheet


def build_cmp_07_cross_girder_diaphragm(
    spec: dict[str, Any],
    out_dir: Path,
    stem: str = "CMP07_Cross_Girder_Rebar",
    *,
    dpi: int = 300,
) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    role = str(spec.get("diaphragm_role", "end_jacking")).lower()
    is_end = "end" in role or "jack" in role
    n_girders = max(2, min(6, int(spec.get("n_girders", 4))))
    sp_g = float(spec.get("girder_spacing_mm", 2800.0))
    L_xg = (n_girders - 1) * sp_g + 400.0
    D_xg = float(spec.get("D_diaphragm_mm", 1350.0 if is_end else 1200.0))
    b_xg = float(spec.get("b_diaphragm_mm", 400.0 if is_end else 300.0))
    cover = float(spec.get("cover_mm", 40.0))
    fck = int(spec.get("fck_mpa", 35))
    fy = int(spec.get("fy_mpa", 500))
    d_eff = D_xg - cover - 60.0

    # IRC:112 Auto-Sizing (0 DEFICIT)
    xg_bot = size_flexural_bars("XG Bot Main (CG1)", float(spec.get("ast_bot_req_mm2", 2400.0 if is_end else 1500.0)), b_xg, d_eff, cover, 12, fck, fy, preferred_dias=(25, 20, 16), min_nos=4)
    xg_top = size_flexural_bars("XG Top Main (CG2)", float(spec.get("ast_top_req_mm2", 1800.0 if is_end else 1200.0)), b_xg, d_eff, cover, 12, fck, fy, preferred_dias=(20, 25, 16), min_nos=4)
    xg_st = size_shear_stirrups("XG Stirrups (CG3)", float(spec.get("asv_s_req", 1.35 if is_end else 0.85)), b_xg, d_eff, fck, fy, max_legs=4)
    zchk = verify_zero_deficit([xg_bot, xg_top, xg_st])
    if not zchk["all_pass"]:
        raise RuntimeError(f"CROSS-GIRDER REBAR DEFICIT: {zchk}")

    sc_el = 30.0 if L_xg <= 12500.0 else 40.0
    sheet = ConsultantSheet(sheet_id=f"CMP07_XG_{'END' if is_end else 'INT'}", paper="A1", base_scale=sc_el)

    # VIEW 1: TRANSVERSE ELEVATION OF CROSS-GIRDER (Top-Left)
    ox = max(34.0, 275.0 - 0.5 * (L_xg / sc_el))
    v_el = sheet.add_viewport("XG_Elevation", origin_paper_mm=(ox, 428.0), view_scale=sc_el, crop_box_paper_mm=(14.0, 335.0, 548.0, 575.0))
    v_el.poly([(0.0, 0.0), (L_xg, 0.0), (L_xg, D_xg), (0.0, D_xg)], closed=True, layer="CONC_CUT")
    for gi in range(n_girders):
        gx = 200.0 + gi * sp_g
        v_el.centerline(gx, -v_el.p(8.0), gx, D_xg + v_el.p(8.0))
        v_el.text(gx, D_xg + v_el.p(9.5), f"G{gi+1}", h_paper=1.9, align="BC")
        if is_end and gi < n_girders - 1:
            xj = gx + 0.5 * sp_g
            v_el.rect(xj - 220.0, -140.0, 440.0, 140.0, layer="CONC_FINE")
            v_el.text(xj, -240.0, "JACK", h_paper=1.55, align="TC")

    v_el.rebar_poly([(cover, cover + 22.0), (L_xg - cover, cover + 22.0)], layer="REBAR_MAIN")
    v_el.rebar_poly([(cover, D_xg - cover - 22.0), (L_xg - cover, D_xg - cover - 22.0)], layer="REBAR_MAIN")
    v_el.rebar_poly([(0.32 * L_xg, cover), (0.32 * L_xg, D_xg - cover)], layer="REBAR_SEC")
    v_el.range_arrow((cover + 40.0, 0.45 * D_xg), (L_xg - cover - 40.0, 0.45 * D_xg), cross_pt=(0.32 * L_xg, 0.45 * D_xg), mark="CG3", desc=f"STIRRUPS {xg_st['label']}", elbow_pt=(0.35 * L_xg, -v_el.p(16.0)), side="right", h_paper=1.9)
    v_el.bar_callout(0.68 * L_xg, cover + 22.0, 0.72 * L_xg, -v_el.p(16.0), "CG1", f"BOT {xg_bot['label_total']}", side="right", h_paper=1.9)
    v_el.bar_callout(0.62 * L_xg, D_xg - cover - 22.0, 0.66 * L_xg, D_xg + v_el.p(14.0), "CG2", f"TOP {xg_top['label_total']}", side="right", h_paper=1.9)
    v_el.dim_h(0.0, L_xg, D_xg + v_el.p(23.0), D_xg, D_xg)
    v_el.dim_v(-v_el.p(9.0), 0.0, D_xg, 0.0, 0.0)
    v_el.view_title(0.5 * L_xg, -v_el.p(27.0), f"{'END (JACKING)' if is_end else 'INTERMEDIATE'} CROSS-GIRDER ELEVATION", f"SCALE 1:{int(sc_el)}  |  {n_girders} GIRDERS @ {int(sp_g)}mm | {int(b_xg)}x{int(D_xg)}mm")

    # VIEW 2 (Bottom-Left): SECTION A-A AT 1:15 (Single-Polyline 135-deg Stirrup + ALL Visible Dots!)
    v_s = sheet.add_viewport("XG_Section_AA", origin_paper_mm=(160.0, 128.0), view_scale=15.0, crop_box_paper_mm=(45.0, 56.0, 320.0, 315.0))
    v_s.poly([(-0.5 * b_xg, 0.0), (0.5 * b_xg, 0.0), (0.5 * b_xg, D_xg), (-0.5 * b_xg, D_xg)], closed=True, layer="CONC_CUT")
    v_s.rebar_stirrup_135(-0.5 * b_xg + cover, cover, b_xg - 2 * cover, D_xg - 2 * cover, hook_corner="TL", layer="REBAR_SEC")
    if xg_st["legs"] >= 4:
        wi = max(110.0, 0.44 * (b_xg - 2 * cover))
        v_s.rebar_stirrup_135(-0.5 * wi, cover + 14.0, wi, D_xg - 2 * cover - 28.0, hook_corner="TR", layer="REBAR_SEC")
    ly_b = compute_layer_dot_coordinates(xg_bot["nos_total"], xg_bot["dia_mm"], -0.5 * b_xg + cover + 26.0, 0.5 * b_xg - cover - 26.0, cover + 26.0, 55.0)
    for ly in ly_b:
        for bx in ly["xs"]:
            v_s.rebar_dot(bx, ly["y"], xg_bot["dia_mm"])
    ly_t = compute_layer_dot_coordinates(xg_top["nos_total"], xg_top["dia_mm"], -0.5 * b_xg + cover + 26.0, 0.5 * b_xg - cover - 26.0, D_xg - cover - 26.0, 55.0, direction_up=False)
    for ly in ly_t:
        for tx in ly["xs"]:
            v_s.rebar_dot(tx, ly["y"], xg_top["dia_mm"])
    v_s.dim_h(-0.5 * b_xg, 0.5 * b_xg, -v_s.p(8.0), 0.0, 0.0)
    v_s.dim_v(-0.5 * b_xg - v_s.p(8.0), 0.0, D_xg, -0.5 * b_xg, -0.5 * b_xg)
    v_s.view_title(0.0, -v_s.p(20.0), "SECTION A-A", f"SCALE 1:15  ({xg_bot['nos_total']} BOT | {xg_st['legs']}L STIRRUPS)")

    # VIEW 3 (Conditional!): 1:10 SERPENTINE JACKING MESH (JM) — DRAWN ONLY FOR END JACKING DIAPHRAGM!
    if is_end:
        v_jm = sheet.add_viewport("XG_Jack_Mesh_Detail", origin_paper_mm=(368.0, 155.0), view_scale=10.0, crop_box_paper_mm=(322.0, 75.0, 542.0, 305.0))
        mw, mh = 325.0, 325.0
        v_jm.rect(0.0, 0.0, mw + 80.0, mh + 80.0, layer="CONC_CUT")
        v_jm.serpentine_mesh(40.0, 40.0, mw, mh, pitch=75.0, edge=37.5, two_way=True, layer="REBAR_MAIN")
        v_jm.bar_callout(mw, 0.5 * mh + 40.0, mw + 160.0, 0.5 * mh + 40.0, "JM", "3-LAYER T10@75 JACK MESH", side="right", h_paper=1.9)
        v_jm.dim_h(0.0, mw + 80.0, -v_jm.p(8.0), 0.0, 0.0)
        v_jm.view_title(0.5 * (mw + 80.0), -v_jm.p(20.0), "JACKING ZONE MESH (3 LAYERS)", "SCALE 1:10  (END DIAPHRAGM ONLY)")

    # RIGHT TOWER: COMPLIANCE + ACTIVE BBS
    x_rt, w_rt = 556.0, 270.0
    comp_rows = [
        ["BOT MAIN (CG1)", f"{xg_bot['ast_gov_mm2']:.0f}", f"{xg_bot['ast_prov_mm2']:.0f}", xg_bot["label_total"], f"{xg_bot['dc_ratio']:.2f} PASS"],
        ["TOP MAIN (CG2)", f"{xg_top['ast_gov_mm2']:.0f}", f"{xg_top['ast_prov_mm2']:.0f}", xg_top["label_total"], f"{xg_top['dc_ratio']:.2f} PASS"],
        ["STIRRUPS (CG3)", f"{xg_st['asv_s_gov']:.2f}", f"{xg_st['asv_s_prov']:.2f}", xg_st["label"], f"{xg_st['dc_ratio']:.2f} PASS"],
    ]
    y_c = sheet.draw_data_table(x_rt, 566.0, "IRC:112 CROSS-GIRDER COMPLIANCE (0 DEFICIT)", ["ZONE", "REQ", "PROV", "BAR", "D/C"], [52.0, 40.0, 40.0, 82.0, 56.0], comp_rows, row_h_mm=7.4, hdr_h_mm=7.4, h_txt=1.65)

    n_st = int(math.floor((L_xg - 2 * cover) / xg_st["spacing_mm"])) + 1
    bbs_rows = [
        {"mark": "CG1", "dia": xg_bot["dia_mm"], "loc": "BOT MAIN", "nos": xg_bot["nos_total"], "shape": "straight", "dims": f"{int(L_xg-2*cover)}", "cut_len_mm": round(L_xg - 2 * cover)},
        {"mark": "CG2", "dia": xg_top["dia_mm"], "loc": "TOP MAIN", "nos": xg_top["nos_total"], "shape": "straight", "dims": f"{int(L_xg-2*cover)}", "cut_len_mm": round(L_xg - 2 * cover)},
        {"mark": "CG3", "dia": xg_st["dia_mm"], "loc": f"{xg_st['legs']}L@{xg_st['spacing_mm']}", "nos": n_st, "shape": "stirrup", "dims": f"{int(b_xg-2*cover)}x{int(D_xg-2*cover)}", "cut_len_mm": round(2 * (b_xg + D_xg - 4 * cover) + 280)},
    ]
    if is_end:
        bbs_rows.append({"mark": "JM", "dia": 10, "loc": f"JACK MESH ({n_girders-1}x3L)", "nos": 3 * (n_girders - 1), "shape": "mesh", "dims": "325x325@75 2-WAY", "cut_len_mm": 3600})

    y_b, tot_kg = sheet.draw_vector_bbs_table(x_rt, y_c - 8.0, bbs_rows, title="BAR BENDING SCHEDULE — 1 CROSS-GIRDER", width_mm=w_rt, row_h_mm=9.0)
    sheet.draw_notes_block(x_rt, y_b - 8.0, [f"CONCRETE M{fck}, STEEL Fe-{fy}D, CLEAR COVER = {int(cover)}mm.", f"ROLE: {'END JACKING DIAPHRAGM (JACK MESH INCLUDED)' if is_end else 'INTERMEDIATE DIAPHRAGM (JACK MESH OMITTED)'}."], title="NOTES:-", max_chars=74, line_step_mm=4.4, h_txt=1.8)
    sheet.draw_consultant_frame_and_titleblock({
        "client": spec.get("client", "PWD B&R / IRRIGATION DEPARTMENT HARYANA"),
        "project": spec.get("project", f"PROPOSED {n_girders}-GIRDER BRIDGE DIAPHRAGM"),
        "consultant": "AAKLAN INFRA CONSULTANCY",
        "sheet_title": f"{'END (JACKING)' if is_end else 'INTERMEDIATE'} CROSS-GIRDER REINFORCEMENT & BBS\n{int(b_xg)}x{int(D_xg)}mm | L = {L_xg/1000:.2f}m",
        "drg_no": spec.get("drg_no", f"AIC-XG-{'END' if is_end else 'INT'}"),
        "scale": f"1:{int(sc_el)} / 1:15",
        "rev": "R0",
    })
    parity = sheet.verify_bidirectional_bbs_parity()
    if not parity.get("ok"):
        raise RuntimeError(f"CROSS-GIRDER BBS PARITY FAIL: {parity}")
    res = sheet.save_and_render(out_dir, stem=stem, dpi=dpi)
    res.update({"component_id": "CMP-07", "zero_deficit": zchk["all_pass"], "bbs_parity": parity["ok"], "total_kg": tot_kg})
    return res
