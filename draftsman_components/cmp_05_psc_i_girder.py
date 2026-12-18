# -*- coding: utf-8 -*-
"""CMP-05: Post-Tensioned PSC I-Girder — Parabolic PT Cables, End-Block Spirals/Mesh & Untensioned Rebar (v3.0 — `K-305`).

Fully flexible across ANY random 22-52m PSC span, 3-6 PT cables (12T13/19T13/19T15), dynamic parabolic
cable ordinate table, end-block SP20 helical spirals & M1 bursting mesh, IRC:112 auto-sized untensioned
stirrups/longitudinal/skin bars (0 DEFICIT), single-polyline 135-deg hooks & 100% Bidirectional BBS!
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from sheet_templates_lib.rebar_area_engine import (
    compute_layer_dot_coordinates,
    size_flexural_bars,
    size_shear_stirrups,
    size_side_face_skin_bars,
    verify_zero_deficit,
)
from sheet_templates_lib.sheet_cad_engine import ConsultantSheet


def build_cmp_05_psc_i_girder(
    spec: dict[str, Any],
    out_dir: Path,
    stem: str = "CMP05_PSC_IGirder_PT_And_Rebar",
    *,
    dpi: int = 300,
) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    L_cc = float(spec.get("L_cc_mm", 34000.0))
    L_gir = L_cc - float(spec.get("ej_gap_mm", 40.0))
    e_brg = float(spec.get("e_brg_mm", 650.0))
    L_eff = L_gir - 2.0 * e_brg
    D_gir = float(spec.get("D_girder_mm", max(1600.0, round((L_eff / 16.5) / 50.0) * 50.0)))
    t_deck = float(spec.get("t_deck_mm", 220.0))
    b_web = float(spec.get("b_web_mm", 300.0))
    b_end = float(spec.get("b_end_mm", 650.0))
    b_bot = float(spec.get("b_bulb_mm", 650.0))
    b_top = float(spec.get("B_tf_mm", 1000.0))
    n_cables = max(2, min(6, int(spec.get("n_cables", 4 if L_cc >= 32000.0 else 3))))
    cable_type = str(spec.get("cable_type", "19T13" if L_cc >= 35000.0 else "12T13"))
    cover = float(spec.get("cover_mm", 40.0))
    fck = int(spec.get("fck_mpa", 45))
    fy = int(spec.get("fy_mpa", 500))
    L_eb = round(max(1800.0, 0.08 * L_gir) / 50.0) * 50.0
    d_eff = D_gir + t_deck - cover - 120.0

    # Parabolic Cable Profiles: y(x) = y_mid + (y_end - y_mid) * ((x - L/2) / (L/2))^2
    cable_profiles: list[dict[str, float]] = []
    for ci in range(n_cables):
        y_mid = 160.0 + ci * 130.0
        y_end = 0.22 * D_gir + ci * (0.56 * D_gir / max(1, n_cables - 1))
        cable_profiles.append({"id": ci + 1, "y_mid": round(y_mid), "y_end": round(y_end)})

    # IRC:112 Untensioned Rebar Sizing (0 DEFICIT)
    st_end = size_shear_stirrups("End-Block Stirrups (P1)", float(spec.get("asv_s_end_req", 2.40)), b_end, d_eff, fck, fy, max_legs=4)
    st_mid = size_shear_stirrups("Mid-Span Stirrups (P2)", float(spec.get("asv_s_mid_req", 1.15)), b_web, d_eff, fck, fy, max_legs=4)
    unt_bot = size_flexural_bars("Untensioned Bot Main (P3)", float(spec.get("ast_bot_req_mm2", 2600.0)), b_bot, d_eff, cover, st_mid["dia_mm"], fck, fy, preferred_dias=(20, 25, 16), min_nos=6)
    unt_top = size_flexural_bars("Untensioned Top Main (P4)", float(spec.get("ast_top_req_mm2", 1600.0)), b_top * 0.7, d_eff, cover, st_mid["dia_mm"], fck, fy, preferred_dias=(16, 20, 25), min_nos=4)
    skin = size_side_face_skin_bars(D_gir - 550.0, b_web, D_gir)
    zchk = verify_zero_deficit([st_end, st_mid, unt_bot, unt_top, skin])
    if not zchk["all_pass"]:
        raise RuntimeError(f"PSC GIRDER REBAR DEFICIT: {zchk}")

    # Half-Elevation Auto-Scale (Symmetric about Mid-Span!)
    half_L = 0.5 * L_gir
    sc_el = 40.0 if half_L <= 17000.0 else (50.0 if half_L <= 22000.0 else 60.0)
    sc_sec = 25.0 if D_gir <= 2400.0 else 30.0
    sheet = ConsultantSheet(sheet_id=f"CMP05_PSCI_{int(L_cc)}", paper="A1", base_scale=sc_el)

    # VIEW 1: SYMMETRIC HALF-ELEVATION — PARABOLIC PT CABLES & STIRRUP ZONES (Top-Left)
    ox_el = max(32.0, 275.0 - 0.5 * (half_L / sc_el))
    v_el = sheet.add_viewport("PSC_Half_Elevation_PT_And_Rebar", origin_paper_mm=(ox_el, 412.0), view_scale=sc_el, crop_box_paper_mm=(12.0, 326.0, 548.0, 578.0))
    v_el.poly([(0.0, 0.0), (half_L, 0.0), (half_L, D_gir), (0.0, D_gir)], closed=True, layer="CONC_CUT")
    v_el.seg(L_eb, 0.0, L_eb, D_gir, layer="CONC_HIDDEN")
    v_el.centerline(e_brg, -v_el.p(8.0), e_brg, D_gir + v_el.p(9.0))
    v_el.centerline(half_L, -v_el.p(8.0), half_L, D_gir + v_el.p(9.0))
    v_el.symmetry_flag(half_L, D_gir + v_el.p(6.0))
    v_el.text(e_brg, D_gir + v_el.p(10.5), "C/L BRG", h_paper=1.85, align="BC")
    v_el.text(half_L, D_gir + v_el.p(10.5), "MID-SPAN (SYMM.)", h_paper=1.85, align="BC")

    # Draw smooth parabolic PT cable trajectories + End-Block Anchorage Spirals (SP20)
    for cp in cable_profiles:
        pts_c = []
        for k in range(25):
            u = k / 24.0
            xk = u * half_L
            yk = cp["y_mid"] + (cp["y_end"] - cp["y_mid"]) * ((1.0 - u) ** 2)
            pts_c.append((xk, yk))
        v_el.rebar_poly(pts_c, layer="REBAR_MAIN")
        # End-block anchorage trumpet + spiral symbol
        v_el.rect(0.0, cp["y_end"] - 110.0, 480.0, 220.0, layer="REBAR_SEC")

    # Representative K-300A stirrup range arrows
    x_p1, x_p2 = 0.5 * L_eb, 0.55 * half_L
    v_el.rebar_poly([(x_p1, cover), (x_p1, D_gir - cover)], layer="REBAR_SEC")
    v_el.rebar_poly([(x_p2, cover), (x_p2, D_gir - cover)], layer="REBAR_SEC")
    v_el.range_arrow((cover, 0.12 * D_gir), (L_eb, 0.12 * D_gir), cross_pt=(x_p1, 0.12 * D_gir), mark="P1", desc=f"END {st_end['label']}", elbow_pt=(0.08 * half_L, -v_el.p(15.0)), side="right", h_paper=1.9)
    v_el.range_arrow((L_eb, 0.12 * D_gir), (half_L, 0.12 * D_gir), cross_pt=(x_p2, 0.12 * D_gir), mark="P2", desc=f"MID {st_mid['label']}", elbow_pt=(0.56 * half_L, -v_el.p(15.0)), side="right", h_paper=1.9)
    v_el.bar_callout(240.0, cable_profiles[-1]["y_end"], 0.16 * half_L, D_gir + v_el.p(14.0), "SP20", f"{n_cables}x2 END-BLOCK 20Ø SPIRALS + M1 MESH ({cable_type})", side="right", h_paper=1.9)

    v_el.dim_h(0.0, half_L, D_gir + v_el.p(24.0), D_gir, D_gir)
    v_el.dim_h(0.0, L_eb, -v_el.p(8.0), 0.0, 0.0)
    v_el.dim_h(L_eb, half_L, -v_el.p(8.0), 0.0, 0.0)
    v_el.dim_v(-v_el.p(9.0), 0.0, D_gir, 0.0, 0.0)
    v_el.view_title(0.5 * half_L, -v_el.p(25.0), f"HALF-ELEVATION — {n_cables}x{cable_type} PT CABLES & REBAR", f"SCALE 1:{int(sc_el)}  |  L_GIR = {int(L_gir)}mm | D = {int(D_gir)}mm")

    # VIEW 2 (MID-SPAN SEC) & VIEW 3 (END-BLOCK SEC) — ALL DOTS + DUCTS VISIBLE!
    def _draw_psc_sec(vid: str, ox_p: float, title: str, is_end: bool) -> None:
        vp = sheet.add_viewport(vid, origin_paper_mm=(ox_p, 118.0), view_scale=sc_sec, crop_box_paper_mm=(ox_p - 85.0, 56.0, ox_p + 125.0, 315.0))
        h_tf, h_bf, h_sp = 150.0, 260.0, 200.0
        if is_end:
            pts = [(-0.5 * b_end, 0.0), (0.5 * b_end, 0.0), (0.5 * b_end, D_gir - h_tf), (0.5 * b_top, D_gir - h_tf), (0.5 * b_top, D_gir), (-0.5 * b_top, D_gir), (-0.5 * b_top, D_gir - h_tf), (-0.5 * b_end, D_gir - h_tf)]
        else:
            pts = [(-0.5 * b_bot, 0.0), (0.5 * b_bot, 0.0), (0.5 * b_bot, h_bf), (0.5 * b_web, h_bf + h_sp), (0.5 * b_web, D_gir - h_tf - 120.0), (0.5 * b_top, D_gir - h_tf), (0.5 * b_top, D_gir), (-0.5 * b_top, D_gir), (-0.5 * b_top, D_gir - h_tf), (-0.5 * b_web, D_gir - h_tf - 120.0), (-0.5 * b_web, h_bf + h_sp), (-0.5 * b_bot, h_bf)]
        vp.poly(pts, closed=True, layer="CONC_CUT")
        vp.centerline(0.0, -vp.p(6.0), 0.0, D_gir + vp.p(6.0))
        w_st = (b_end if is_end else b_web) - 2.0 * cover
        vp.rebar_stirrup_135(-0.5 * w_st, cover, w_st, D_gir - 2.0 * cover, hook_corner="TL", layer="REBAR_SEC")
        # Draw PT Cable Ducts as crisp circles at exact y_end or y_mid
        for cp in cable_profiles:
            yc = cp["y_end"] if is_end else cp["y_mid"]
            vp.circle(0.0, yc, 42.0, layer="CONC_EDGE")
        # Draw untensioned P3 bottom & P4 top tangential dots + P5 skin dots
        ly_b = compute_layer_dot_coordinates(unt_bot["nos_total"], unt_bot["dia_mm"], -0.5 * (b_bot - 2 * cover - 30.0), 0.5 * (b_bot - 2 * cover - 30.0), cover + 22.0, 55.0)
        for ly in ly_b:
            for bx in ly["xs"]:
                vp.rebar_dot(bx, ly["y"], unt_bot["dia_mm"])
        ly_t = compute_layer_dot_coordinates(unt_top["nos_total"], unt_top["dia_mm"], -0.5 * (w_st - 30.0), 0.5 * (w_st - 30.0), D_gir - cover - 22.0, 55.0, direction_up=False)
        for ly in ly_t:
            for tx in ly["xs"]:
                vp.rebar_dot(tx, ly["y"], unt_top["dia_mm"])
        if skin["required"]:
            for i in range(skin["pairs"]):
                ys = 520.0 + (i + 0.5) * (D_gir - 820.0) / float(skin["pairs"])
                vp.rebar_dot(-0.5 * w_st + 18.0, ys, skin["dia_mm"])
                vp.rebar_dot(+0.5 * w_st - 18.0, ys, skin["dia_mm"])

        xe = 0.5 * b_top + vp.p(9.0)
        vp.bar_callout(ly_t[0]["xs"][-1], ly_t[0]["y"], xe, D_gir - 90.0, "P4", unt_top["label_total"], side="right", h_paper=1.85)
        if skin["required"]:
            vp.bar_callout(0.5 * w_st - 18.0, 0.52 * D_gir, xe, 0.52 * D_gir, "P5", skin["label"], side="right", h_paper=1.85)
        vp.bar_callout(ly_b[0]["xs"][-1], ly_b[0]["y"], xe, 120.0, "P3", unt_bot["label_total"], side="right", h_paper=1.85)
        vp.dim_h(-0.5 * b_top, 0.5 * b_top, D_gir + vp.p(8.0), D_gir, D_gir)
        vp.dim_h(-0.5 * (b_end if is_end else b_bot), 0.5 * (b_end if is_end else b_bot), -vp.p(8.0), 0.0, 0.0)
        vp.dim_v(-0.5 * b_top - vp.p(8.0), 0.0, D_gir, -0.5 * b_top, -0.5 * b_top)
        vp.view_title(0.0, -vp.p(21.0), title, f"SCALE 1:{int(sc_sec)}  ({n_cables} DUCTS | {unt_bot['nos_total']} BOT DOTS)")

    _draw_psc_sec("PSC_Sec_MidSpan", 142.0, "SECTION AT MID-SPAN", is_end=False)
    _draw_psc_sec("PSC_Sec_EndBlock", 384.0, "SECTION AT END-BLOCK", is_end=True)

    # RIGHT TOWER: PT CABLE ORDINATES + IRC:112 COMPLIANCE + VECTOR BBS
    x_rt, w_rt = 556.0, 270.0
    ord_rows = []
    for cp in cable_profiles:
        row = [f"C{cp['id']} ({cable_type})"]
        for u in (0.0, 0.25, 0.50, 0.75, 1.0):
            yk = cp["y_mid"] + (cp["y_end"] - cp["y_mid"]) * ((1.0 - u) ** 2)
            row.append(f"{int(round(yk))}")
        ord_rows.append(row)
    y_o = sheet.draw_data_table(x_rt, 566.0, "PARABOLIC PT CABLE ORDINATES Y (mm FROM SOFFIT)", ["CABLE", "x=0", "L/8", "L/4", "3L/8", "L/2"], [66.0, 40.0, 40.0, 40.0, 40.0, 44.0], ord_rows, row_h_mm=6.6, hdr_h_mm=7.0, h_txt=1.6)

    comp_rows = [
        ["END SHEAR (P1)", f"{st_end['asv_s_gov']:.2f}", f"{st_end['asv_s_prov']:.2f}", st_end["label"], f"{st_end['dc_ratio']:.2f} PASS"],
        ["MID SHEAR (P2)", f"{st_mid['asv_s_gov']:.2f}", f"{st_mid['asv_s_prov']:.2f}", st_mid["label"], f"{st_mid['dc_ratio']:.2f} PASS"],
        ["BOT MAIN (P3)", f"{unt_bot['ast_gov_mm2']:.0f}", f"{unt_bot['ast_prov_mm2']:.0f}", unt_bot["label_total"], f"{unt_bot['dc_ratio']:.2f} PASS"],
        ["TOP MAIN (P4)", f"{unt_top['ast_gov_mm2']:.0f}", f"{unt_top['ast_prov_mm2']:.0f}", unt_top["label_total"], f"{unt_top['dc_ratio']:.2f} PASS"],
    ]
    y_c = sheet.draw_data_table(x_rt, y_o - 6.0, "IRC:112 UNTENSIONED REBAR COMPLIANCE (0 DEFICIT)", ["ZONE", "REQ", "PROV", "BAR", "D/C"], [52.0, 38.0, 38.0, 86.0, 56.0], comp_rows, row_h_mm=6.8, hdr_h_mm=7.0, h_txt=1.6)

    n_p1 = 2 * (int(math.floor(L_eb / st_end["spacing_mm"])) + 1)
    n_p2 = int(math.floor((L_gir - 2.0 * L_eb) / st_mid["spacing_mm"])) + 1
    bbs_rows = [
        {"mark": "P1", "dia": st_end["dia_mm"], "loc": f"END {st_end['legs']}L@{st_end['spacing_mm']}", "nos": n_p1, "shape": "stirrup", "dims": f"{int(b_end-2*cover)}x{int(D_gir-2*cover)}", "cut_len_mm": round(2 * (b_end + D_gir - 4 * cover) + 300)},
        {"mark": "P2", "dia": st_mid["dia_mm"], "loc": f"MID {st_mid['legs']}L@{st_mid['spacing_mm']}", "nos": n_p2, "shape": "stirrup", "dims": f"{int(b_web-2*cover)}x{int(D_gir-2*cover)}", "cut_len_mm": round(2 * (b_web + D_gir - 4 * cover) + 280)},
        {"mark": "P3", "dia": unt_bot["dia_mm"], "loc": "BOT UNTENS.", "nos": unt_bot["nos_total"], "shape": "straight", "dims": f"{int(L_gir-2*cover)}", "cut_len_mm": round(L_gir - 2 * cover + 1200)},
        {"mark": "P4", "dia": unt_top["dia_mm"], "loc": "TOP UNTENS.", "nos": unt_top["nos_total"], "shape": "straight", "dims": f"{int(L_gir-2*cover)}", "cut_len_mm": round(L_gir - 2 * cover + 1000)},
        {"mark": "SP20", "dia": 20, "loc": "END SPIRALS", "nos": 2 * n_cables, "shape": "spiral", "dims": "280 OD x 540", "cut_len_mm": 6400},
    ]
    if skin["required"]:
        bbs_rows.append({"mark": "P5", "dia": skin["dia_mm"], "loc": f"SKIN @{skin['spacing_mm']}", "nos": skin["nos_total"], "shape": "straight", "dims": f"{int(L_gir-2*cover)}", "cut_len_mm": round(L_gir - 2 * cover + 800)})

    y_b, tot_kg = sheet.draw_vector_bbs_table(x_rt, y_c - 6.0, bbs_rows, title="BAR BENDING SCHEDULE — 1 PSC GIRDER", width_mm=w_rt, row_h_mm=8.4)
    sheet.draw_notes_block(x_rt, y_b - 6.0, [f"CONCRETE M{fck} (PRECAST GIRDER), HIGH-TENSILE STRANDS 1860 MPa ({n_cables}x{cable_type}), HYSD Fe-{fy}D.", f"CLEAR COVER = {int(cover)}mm. JACKING FROM BOTH ENDS PER IRC:112 CL. 7.9."], title="NOTES:-", max_chars=74, line_step_mm=4.2, h_txt=1.72)
    sheet.draw_consultant_frame_and_titleblock({
        "client": spec.get("client", "PWD B&R / IRRIGATION DEPARTMENT HARYANA"),
        "project": spec.get("project", f"PROPOSED {L_cc/1000:.2f}m SPAN PSC I-GIRDER BRIDGE"),
        "consultant": "AAKLAN INFRA CONSULTANCY",
        "sheet_title": f"PSC I-GIRDER PT CABLE PROFILE & REBAR BBS\nSPAN C/C = {L_cc/1000:.2f}m | D = {int(D_gir)}mm | {n_cables}x{cable_type}",
        "drg_no": spec.get("drg_no", f"AIC-PSCI-{int(L_cc)}"),
        "scale": f"1:{int(sc_el)} / 1:{int(sc_sec)}",
        "rev": "R0",
    })
    parity = sheet.verify_bidirectional_bbs_parity()
    if not parity.get("ok"):
        raise RuntimeError(f"PSC GIRDER BBS PARITY FAIL: {parity}")
    res = sheet.save_and_render(out_dir, stem=stem, dpi=dpi)
    res.update({"component_id": "CMP-05", "zero_deficit": zchk["all_pass"], "bbs_parity": parity["ok"], "total_kg": tot_kg})
    return res
