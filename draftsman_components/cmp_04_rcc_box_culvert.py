# -*- coding: utf-8 -*-
"""CMP-04: RCC Multi-Cell Box Culvert Barrel Reinforcement & BBS (Draftsman Step-by-Step v3.0 — `K-305`).

Handles ANY 1, 2, 3, or 4-Cell RCC Box Culvert (clear span 2-10m, clear height 1.5-6m):
  - True closed concrete box barrel with 300x300 corner haunches, outer & inner frame bars auto-sized via IRC:112
    `Ast_req`, haunch diagonal bars (`BH1`), longitudinal distribution dots (`BD1`), optional cut-off walls,
    100% single-polyline bars, Compliance Table (0 DEFICIT) & Bidirectional Vector BBS!
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from sheet_templates_lib.rebar_area_engine import (
    ld_mm,
    size_slab_spacing_bars,
    verify_zero_deficit,
)
from sheet_templates_lib.sheet_cad_engine import ConsultantSheet


def build_cmp_04_rcc_box_culvert(
    spec: dict[str, Any],
    out_dir: Path,
    stem: str = "CMP04_RCC_Box_Culvert_Rebar",
    *,
    dpi: int = 300,
) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    n_cells = max(1, min(4, int(spec.get("n_cells", 2))))
    S_clr = float(spec.get("clear_span_mm", 4000.0))
    H_clr = float(spec.get("clear_height_mm", 3000.0))
    t_top = float(spec.get("t_top_mm", max(300.0, round(S_clr / 11.0 / 25.0) * 25.0)))
    t_bot = float(spec.get("t_bot_mm", t_top + 50.0))
    t_wall = float(spec.get("t_wall_mm", t_top))
    h_haunch = float(spec.get("haunch_mm", 300.0))
    L_barrel = float(spec.get("barrel_len_mm", spec.get("barrel_length_mm", 12000.0)))
    cover = float(spec.get("cover_mm", 50.0))
    fck = int(spec.get("fck_mpa", 35))
    fy = int(spec.get("fy_mpa", 500))

    W_tot = n_cells * S_clr + (n_cells + 1) * t_wall
    H_tot = H_clr + t_top + t_bot

    # IRC:112 Auto-Sizing for every Box Culvert structural face!
    b_outer = size_slab_spacing_bars("Outer Frame Tension (BF1)", float(spec.get("ast_outer_mm2_m", 1650.0)), t_top, fck, fy, preferred_dias=(16, 20, 12))
    b_inner = size_slab_spacing_bars("Inner Frame Mid-Span (BF2)", float(spec.get("ast_inner_mm2_m", 1950.0)), t_bot, fck, fy, preferred_dias=(16, 20, 25))
    b_haunch = size_slab_spacing_bars("45-Deg Corner Haunch (BH1)", float(spec.get("ast_haunch_mm2_m", 1100.0)), t_top, fck, fy, preferred_dias=(16, 12, 20))
    b_dist = size_slab_spacing_bars("Longitudinal Dist. (BD1)", float(spec.get("ast_dist_mm2_m", 650.0)), t_wall, fck, fy, preferred_dias=(12, 10, 16))
    compliance = [b_outer, b_inner, b_haunch, b_dist]
    zchk = verify_zero_deficit(compliance)
    if not zchk["all_pass"]:
        raise RuntimeError(f"BOX CULVERT REBAR DEFICIT: {zchk}")

    sc_sec = 25.0 if W_tot <= 10500.0 else (35.0 if W_tot <= 15000.0 else 50.0)
    sc_long = 60.0 if L_barrel <= 16000.0 else 75.0
    sheet = ConsultantSheet(sheet_id=f"CMP04_BOX_{n_cells}C_{int(S_clr)}", paper="A1", base_scale=sc_sec)

    # VIEW 1: TRANSVERSE CROSS-SECTION OF MULTI-CELL BOX BARREL (Top-Left, 1:sc_sec)
    ox_paper = 282.0 - 0.5 * (W_tot / sc_sec)
    v_s = sheet.add_viewport("Box_Transverse_Section", origin_paper_mm=(max(34.0, ox_paper), 385.0), view_scale=sc_sec, crop_box_paper_mm=(14.0, 315.0, 548.0, 576.0))

    # Outer Concrete Box + 150mm PCC
    v_s.poly([(0.0, 0.0), (W_tot, 0.0), (W_tot, H_tot), (0.0, H_tot)], closed=True, layer="CONC_CUT")
    v_s.sand_stipple_rect(-150.0, -150.0, W_tot + 300.0, 150.0)
    # Inner Cell Voids with 300x300 45-deg Corner Haunches
    for ci in range(n_cells):
        x0c = t_wall + ci * (S_clr + t_wall)
        x1c = x0c + S_clr
        y0c, y1c = t_bot, t_bot + H_clr
        cell_pts = [
            (x0c + h_haunch, y0c), (x1c - h_haunch, y0c), (x1c, y0c + h_haunch),
            (x1c, y1c - h_haunch), (x1c - h_haunch, y1c), (x0c + h_haunch, y1c),
            (x0c, y1c - h_haunch), (x0c, y0c + h_haunch),
        ]
        v_s.poly(cell_pts, closed=True, layer="CONC_CUT")

    # Outer Closed Frame Bars (BF1) — Single Clean Continuous Polylines strictly inside cover!
    v_s.rebar_poly([(cover, cover), (W_tot - cover, cover), (W_tot - cover, H_tot - cover), (cover, H_tot - cover)], closed=True, layer="REBAR_MAIN")
    # Inner Face Frame Bars (BF2) around each cell
    for ci in range(n_cells):
        x0c = t_wall + ci * (S_clr + t_wall)
        x1c = x0c + S_clr
        y0c, y1c = t_bot, t_bot + H_clr
        v_s.rebar_poly([(x0c - cover, y0c - cover), (x1c + cover, y0c - cover), (x1c + cover, y1c + cover), (x0c - cover, y1c + cover)], closed=True, layer="REBAR_MAIN")
        # 45-deg Haunch Bars (BH1) at all 4 corners of every cell
        hc_off = h_haunch + 220.0
        for pts_h in (
            [(x0c - cover, y0c + hc_off), (x0c + hc_off, y0c - cover)],
            [(x1c + cover, y0c + hc_off), (x1c - hc_off, y0c - cover)],
            [(x0c - cover, y1c - hc_off), (x0c + hc_off, y1c + cover)],
            [(x1c + cover, y1c - hc_off), (x1c - hc_off, y1c + cover)],
        ):
            v_s.rebar_poly(pts_h, layer="REBAR_SEC")

    # K-300B: ALL Longitudinal Distribution Dots (BD1) along top & bottom slabs (100% visible tangential!)
    n_bd_top = int(math.floor((W_tot - 2.0 * cover) / b_dist["spacing_mm"])) + 1
    v_s.rebar_dot_row(cover + 40.0, H_tot - cover - 18.0, W_tot - cover - 40.0, H_tot - cover - 18.0, n_bd_top, b_dist["dia_mm"])
    v_s.rebar_dot_row(cover + 40.0, cover + 18.0, W_tot - cover - 40.0, cover + 18.0, n_bd_top, b_dist["dia_mm"])

    # Clean Callouts & Live <> Dimension Chains
    v_s.bar_callout(0.22 * W_tot, H_tot - cover, 0.14 * W_tot, H_tot + v_s.p(12.0), "BF1", f"OUTER FRAME {b_outer['label']}", side="right", h_paper=1.9)
    v_s.bar_callout(t_wall + 0.5 * S_clr, t_bot - cover, 0.16 * W_tot, -v_s.p(15.0), "BF2", f"INNER FRAME {b_inner['label']}", side="right", h_paper=1.9)
    v_s.bar_callout(t_wall + 0.35 * h_haunch, t_bot + H_clr - 0.35 * h_haunch, 0.65 * W_tot, H_tot + v_s.p(12.0), "BH1", f"HAUNCH {b_haunch['label']}", side="right", h_paper=1.9)
    v_s.bar_callout(0.75 * W_tot, cover + 18.0, 0.68 * W_tot, -v_s.p(15.0), "BD1", f"LONG. DIST {b_dist['label']}", side="right", h_paper=1.9)

    v_s.dim_h(0.0, W_tot, H_tot + v_s.p(23.0), H_tot, H_tot)
    for ci in range(n_cells):
        x0c = t_wall + ci * (S_clr + t_wall)
        v_s.dim_h(x0c, x0c + S_clr, H_tot + v_s.p(18.0), H_tot, H_tot)
    v_s.dim_v(-v_s.p(9.0), 0.0, t_bot, 0.0, 0.0)
    v_s.dim_v(-v_s.p(9.0), t_bot, t_bot + H_clr, 0.0, 0.0)
    v_s.dim_v(-v_s.p(9.0), t_bot + H_clr, H_tot, 0.0, 0.0)
    v_s.dim_v(-v_s.p(17.0), 0.0, H_tot, 0.0, 0.0)
    v_s.view_title(0.5 * W_tot, -v_s.p(25.0), f"TRANSVERSE SECTION — {n_cells}-CELL RCC BOX CULVERT", f"SCALE 1:{int(sc_sec)}  |  {n_cells} x ({S_clr/1000:.2f}m x {H_clr/1000:.2f}m) | HAUNCH {int(h_haunch)}x{int(h_haunch)}")

    # VIEW 2: LONGITUDINAL SECTION OF BARREL (Bottom-Left, 1:sc_long — K-300A Two-Line Range Arrows!)
    lx0 = max(34.0, 282.0 - 0.5 * (L_barrel / sc_long))
    v_l = sheet.add_viewport("Box_Longitudinal_Section", origin_paper_mm=(lx0, 128.0), view_scale=sc_long, crop_box_paper_mm=(14.0, 56.0, 548.0, 295.0))
    v_l.poly([(0.0, 0.0), (L_barrel, 0.0), (L_barrel, H_tot), (0.0, H_tot)], closed=True, layer="CONC_CUT")
    v_l.seg(0.0, t_bot, L_barrel, t_bot, layer="CONC_EDGE")
    v_l.seg(0.0, t_bot + H_clr, L_barrel, t_bot + H_clr, layer="CONC_EDGE")
    v_l.rebar_poly([(cover, H_tot - cover), (L_barrel - cover, H_tot - cover)], layer="REBAR_MAIN")
    v_l.rebar_poly([(cover, cover), (L_barrel - cover, cover)], layer="REBAR_MAIN")
    v_l.range_arrow((cover, 0.55 * H_tot), (L_barrel - cover, 0.55 * H_tot), cross_pt=(0.45 * L_barrel, 0.55 * H_tot), mark="BF1", desc=f"TRANSVERSE FRAMES {b_outer['label']}", elbow_pt=(0.48 * L_barrel, H_tot + v_l.p(12.0)), side="right", h_paper=1.9)
    v_l.dim_h(0.0, L_barrel, -v_l.p(9.0), 0.0, 0.0)
    v_l.view_title(0.5 * L_barrel, -v_l.p(20.0), "LONGITUDINAL SECTION ALONG BARREL LENGTH", f"SCALE 1:{int(sc_long)}  |  BARREL L = {int(L_barrel)}mm")

    # RIGHT TOWER: COMPLIANCE TABLE + ACTIVE BBS + NOTES
    x_rt, w_rt = 556.0, 270.0
    comp_rows = [
        ["OUTER FRAME (BF1)", f"{b_outer['ast_gov_mm2_m']:.0f} mm2/m", f"{b_outer['ast_prov_mm2_m']:.0f} mm2/m", b_outer["label"], f"{b_outer['dc_ratio']:.2f} PASS"],
        ["INNER FRAME (BF2)", f"{b_inner['ast_gov_mm2_m']:.0f} mm2/m", f"{b_inner['ast_prov_mm2_m']:.0f} mm2/m", b_inner["label"], f"{b_inner['dc_ratio']:.2f} PASS"],
        ["HAUNCH (BH1)", f"{b_haunch['ast_gov_mm2_m']:.0f} mm2/m", f"{b_haunch['ast_prov_mm2_m']:.0f} mm2/m", b_haunch["label"], f"{b_haunch['dc_ratio']:.2f} PASS"],
        ["LONG. DIST (BD1)", f"{b_dist['ast_gov_mm2_m']:.0f} mm2/m", f"{b_dist['ast_prov_mm2_m']:.0f} mm2/m", b_dist["label"], f"{b_dist['dc_ratio']:.2f} PASS"],
    ]
    y_c = sheet.draw_data_table(x_rt, 566.0, "IRC:112 BOX CULVERT BAR-AREA COMPLIANCE (0 DEFICIT)", ["ZONE", "REQ (GOV)", "PROVIDED", "BAR", "D/C"], [52.0, 46.0, 48.0, 68.0, 56.0], comp_rows, row_h_mm=7.4, hdr_h_mm=7.4, h_txt=1.65)

    n_bf1 = int(math.floor((L_barrel - 2.0 * cover) / b_outer["spacing_mm"])) + 1
    n_bf2 = (int(math.floor((L_barrel - 2.0 * cover) / b_inner["spacing_mm"])) + 1) * n_cells
    n_bh1 = (int(math.floor((L_barrel - 2.0 * cover) / b_haunch["spacing_mm"])) + 1) * (4 * n_cells)
    n_bd1 = 2 * n_bd_top + 2 * (n_cells + 1) * (int(math.floor(H_clr / b_dist["spacing_mm"])) + 1)
    cut_bf1 = 2.0 * (W_tot - 2 * cover + H_tot - 2 * cover) + ld_mm(b_outer["dia_mm"], fck, fy)
    cut_bf2 = 2.0 * (S_clr + 2 * cover + H_clr + 2 * cover) + ld_mm(b_inner["dia_mm"], fck, fy)
    cut_bh1 = round(math.hypot(h_haunch + 220.0, h_haunch + 220.0) + 2.0 * 300.0)
    cut_bd1 = round(L_barrel - 2.0 * cover)

    bbs_rows = [
        {"mark": "BF1", "dia": b_outer["dia_mm"], "loc": f"OUTER @{b_outer['spacing_mm']}", "nos": n_bf1, "shape": "stirrup", "dims": f"{int(W_tot-2*cover)}x{int(H_tot-2*cover)}", "cut_len_mm": round(cut_bf1)},
        {"mark": "BF2", "dia": b_inner["dia_mm"], "loc": f"INNER @{b_inner['spacing_mm']}", "nos": n_bf2, "shape": "stirrup", "dims": f"{int(S_clr+2*cover)}x{int(H_clr+2*cover)}", "cut_len_mm": round(cut_bf2)},
        {"mark": "BH1", "dia": b_haunch["dia_mm"], "loc": f"HAUNCH @{b_haunch['spacing_mm']}", "nos": n_bh1, "shape": "straight", "dims": f"{cut_bh1}", "cut_len_mm": cut_bh1},
        {"mark": "BD1", "dia": b_dist["dia_mm"], "loc": f"LONG @{b_dist['spacing_mm']}", "nos": n_bd1, "shape": "straight", "dims": f"{cut_bd1}", "cut_len_mm": cut_bd1},
    ]
    y_b, tot_kg = sheet.draw_vector_bbs_table(x_rt, y_c - 8.0, bbs_rows, title=f"BAR BENDING SCHEDULE — {n_cells}-CELL BOX BARREL", width_mm=w_rt, row_h_mm=9.2)
    notes = [
        f"CONCRETE GRADE M{fck}, STEEL Fe-{fy}D (IS:1786), CLEAR COVER = {int(cover)} mm (IRC:112 SEVERE EXPOSURE).",
        f"BASE RESTS ON 150mm THK M15 PCC LEVELLING COURSE OVER COMPACTED SUBGRADE.",
        "STAGGER ALL LAP SPLICES (MAX 50% BARS AT ANY CROSS-SECTION) WITH MINIMUM LAP = Ld.",
    ]
    sheet.draw_notes_block(x_rt, y_b - 8.0, notes, title="GENERAL NOTES:-", max_chars=74, line_step_mm=4.4, h_txt=1.8)
    sheet.draw_consultant_frame_and_titleblock({
        "client": spec.get("client", "PWD B&R / IRRIGATION DEPARTMENT HARYANA"),
        "project": spec.get("project", f"PROPOSED {n_cells}-CELL ({S_clr/1000:.1f}m x {H_clr/1000:.1f}m) RCC BOX CULVERT"),
        "consultant": "AAKLAN INFRA CONSULTANCY",
        "sheet_title": f"RCC {n_cells}-CELL BOX CULVERT BARREL REINFORCEMENT & BBS\nVENT = {n_cells}x({S_clr/1000:.2f}x{H_clr/1000:.2f}m) | L = {L_barrel/1000:.2f}m",
        "drg_no": spec.get("drg_no", f"AIC-BOX-{n_cells}C-{int(S_clr)}"),
        "scale": f"1:{int(sc_sec)} / 1:{int(sc_long)}",
        "rev": "R0",
    })
    parity = sheet.verify_bidirectional_bbs_parity()
    if not parity.get("ok"):
        raise RuntimeError(f"BOX CULVERT BBS PARITY FAIL: {parity}")
    res = sheet.save_and_render(out_dir, stem=stem, dpi=dpi)
    res.update({"component_id": "CMP-04", "n_cells": n_cells, "zero_deficit": zchk["all_pass"], "bbs_parity": parity["ok"], "total_kg": tot_kg})
    return res
