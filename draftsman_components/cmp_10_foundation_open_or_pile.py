# -*- coding: utf-8 -*-
"""CMP-10: Dynamic Foundation Builder — Open/Raft Footing OR Bored Pile & Pile Cap Rebar & BBS (v3.0 — `K-305`).

Ultra-flexible foundation builder:
  - `foundation_type='open_raft'`: ANY `L_ftg x B_ftg x D_ftg` + 150mm M15 PCC + IRC:112 auto-sized bottom/top mats (`F1..F4`).
  - `foundation_type='bored_pile'`: ANY `n_rows x n_cols` pile grid (`2x2..3x5`), ANY `pile_dia_mm` (`800..1500mm`),
    `pile_len_mm` (`12..35m`), `pile_spacing_mm`, `cap_depth_mm`, inward `90-deg` pile vertical hooks anchored into cap,
    double S-wave `pile_wave_break`, `1:25` Sec C-C with ALL vertical dots 100% visible & tangential (`K-300B`),
    4-face cap side binders (`PC4`), and 100% bidirectional Vector BBS (`0 DEFICIT`)!
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from sheet_templates_lib.rebar_area_engine import (
    size_circular_column_bars,
    size_slab_spacing_bars,
    verify_zero_deficit,
)
from sheet_templates_lib.sheet_cad_engine import ConsultantSheet


def build_cmp_10_foundation_open_or_pile(
    spec: dict[str, Any],
    out_dir: Path,
    stem: str = "CMP10_Foundation_Rebar",
    *,
    dpi: int = 300,
) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    fnd_type = str(spec.get("foundation_type", "bored_pile")).lower()
    is_pile = "pile" in fnd_type
    cover_cap = float(spec.get("cover_mm", 75.0))
    cover_pile = float(spec.get("pile_cover_mm", 75.0))
    pcc_thk = float(spec.get("pcc_thk_mm", 150.0))
    fck = int(spec.get("fck_mpa", 35))
    fy = int(spec.get("fy_mpa", 500))
    unit_name = str(spec.get("unit_name", "PIER P1" if is_pile else "ABUTMENT A1"))

    if is_pile:
        pile_dia = float(spec.get("pile_dia_mm", 1200.0))
        pile_len = float(spec.get("pile_len_mm", 22000.0))
        n_rows = max(1, min(4, int(spec.get("n_pile_rows", 2))))      # along bridge longitudinal (Y in plan / X in elev)
        n_cols = max(2, min(6, int(spec.get("n_pile_cols", 3))))      # along bridge transverse (X in plan)
        pile_sp_x = float(spec.get("pile_spacing_x_mm", max(3.0 * pile_dia, 3600.0)))
        pile_sp_y = float(spec.get("pile_spacing_y_mm", max(3.0 * pile_dia, 3600.0)))
        ovh = float(spec.get("cap_overhang_mm", max(0.5 * pile_dia + 250.0, 850.0)))
        L_cap = float(spec.get("cap_len_mm", (n_cols - 1) * pile_sp_x + 2.0 * ovh))
        B_cap = float(spec.get("cap_width_mm", (n_rows - 1) * pile_sp_y + 2.0 * ovh))
        D_cap = float(spec.get("cap_depth_mm", max(1.5 * pile_dia, 1800.0)))
        n_piles = n_rows * n_cols

        # IRC:112 / IRC:78 Auto-Sizing (0 DEFICIT!)
        pc1 = size_slab_spacing_bars("Cap Bot Main X (PC1)", float(spec.get("ast_cap_bot_x_mm2_m", 3200.0)), D_cap, fck, fy, preferred_dias=(25, 28, 20))
        pc2 = size_slab_spacing_bars("Cap Bot Dist Y (PC2)", float(spec.get("ast_cap_bot_y_mm2_m", 2400.0)), D_cap, fck, fy, preferred_dias=(20, 25, 16))
        pc3 = size_slab_spacing_bars("Cap Top Mat Both (PC3)", float(spec.get("ast_cap_top_mm2_m", 1250.0)), D_cap, fck, fy, preferred_dias=(16, 20))
        pl1 = size_circular_column_bars("Bored Pile Vert (PL1)", float(spec.get("ast_pile_vert_mm2", 7200.0)), pile_dia, cover_pile, min_pct=0.004)
        zchk = verify_zero_deficit([pc1, pc2, pc3, pl1])
        if not zchk["all_pass"]:
            raise RuntimeError(f"PILE FOUNDATION REBAR DEFICIT: {zchk}")

        sc_pl = 50.0 if max(L_cap, B_cap) <= 10500.0 else (75.0 if max(L_cap, B_cap) <= 15500.0 else 100.0)
        sc_sec = 25.0
        sheet = ConsultantSheet(sheet_id="CMP10_BORED_PILE_FOUNDATION", paper="A1", base_scale=sc_pl)

        # VIEW 1 (Top-Left): PILE CAP PLAN WITH DYNAMIC NxM PILE GRID
        v_pl = sheet.add_viewport("Pile_Cap_Plan", origin_paper_mm=(276.0, 444.0), view_scale=sc_pl, crop_box_paper_mm=(16.0, 316.0, 548.0, 576.0))
        hl, hb = 0.5 * L_cap, 0.5 * B_cap
        v_pl.rect(-hl, -hb, L_cap, B_cap, layer="CONC_CUT")
        v_pl.centerline(-hl - 500.0, 0.0, hl + 500.0, 0.0)
        v_pl.centerline(0.0, -hb - 500.0, 0.0, hb + 500.0)
        pxs = [-(n_cols - 1) * 0.5 * pile_sp_x + i * pile_sp_x for i in range(n_cols)]
        pys = [-(n_rows - 1) * 0.5 * pile_sp_y + j * pile_sp_y for j in range(n_rows)]
        for px in pxs:
            for py in pys:
                v_pl.circle(px, py, 0.5 * pile_dia, layer="HIDDEN")
                v_pl.centerline(px - 0.65 * pile_dia, py, px + 0.65 * pile_dia, py)
                v_pl.centerline(px, py - 0.65 * pile_dia, px, py + 0.65 * pile_dia)

        # K-300A Representative Bars & Range Arrows in Plan
        v_pl.rebar_poly([(-hl + cover_cap, 0.12 * hb), (hl - cover_cap, 0.12 * hb)], layer="REBAR_MAIN")
        v_pl.range_arrow((-0.30 * hl, -hb + cover_cap + 60.0), (-0.30 * hl, hb - cover_cap - 60.0), cross_pt=(-0.30 * hl, 0.12 * hb), mark="PC1", desc=f"BOT MAIN X {pc1['label']}", elbow_pt=(-hl - v_pl.p(16.0), 0.35 * hb), side="left", h_paper=1.85)
        v_pl.rebar_poly([(0.22 * hl, -hb + cover_cap), (0.22 * hl, hb - cover_cap)], layer="REBAR_SEC")
        v_pl.range_arrow((-hl + cover_cap + 60.0, -0.25 * hb), (hl - cover_cap - 60.0, -0.25 * hb), cross_pt=(0.22 * hl, -0.25 * hb), mark="PC2", desc=f"BOT DIST Y {pc2['label']}", elbow_pt=(hl + v_pl.p(5.0), -0.35 * hb), side="right", h_paper=1.85)

        # Live associative dimension chains
        v_pl.dim_h(-hl, hl, hb + v_pl.p(15.0), hb, hb)
        for i in range(len(pxs) - 1):
            v_pl.dim_h(pxs[i], pxs[i + 1], hb + v_pl.p(7.5), hb, hb)
        v_pl.dim_v(-hl - v_pl.p(9.0), -hb, hb, -hl, -hl)
        v_pl.view_title(0.0, -hb - v_pl.p(16.0), f"PILE CAP PLAN — {n_rows}x{n_cols} GRID ({n_piles} PILES Ø{int(pile_dia)})", f"SCALE 1:{int(sc_pl)}  |  CAP {int(L_cap)}x{int(B_cap)}x{int(D_cap)}mm")

        # VIEW 2 (Bottom-Left): PILE CAP & BORED PILE ELEVATION
        v_el = sheet.add_viewport("Pile_Cap_Elevation", origin_paper_mm=(196.0, 178.0), view_scale=sc_pl, crop_box_paper_mm=(16.0, 56.0, 380.0, 304.0))
        v_el.rect(-hl, 0.0, L_cap, D_cap, layer="CONC_CUT")
        v_el.rect(-hl - 100.0, -pcc_thk, L_cap + 200.0, pcc_thk, layer="CONC_FINE")
        h_pile_show = min(2400.0, max(1600.0, 1.4 * pile_dia))
        for px in pxs:
            v_el.rect(px - 0.5 * pile_dia, -h_pile_show, pile_dia, h_pile_show + 100.0, layer="CONC_CUT")
            v_el.pile_wave_break(px, -0.55 * h_pile_show, pile_dia)
            # Inward 90-deg bent PL1 pile longitudinal bars anchored cleanly into pile cap (K-280!)
            h_anch = D_cap - cover_cap - 120.0
            v_el.rebar_poly([(px - 0.5 * pile_dia + cover_pile, -h_pile_show + 120.0), (px - 0.5 * pile_dia + cover_pile, h_anch), (px - 0.5 * pile_dia + cover_pile + 420.0, h_anch)], layer="REBAR_MAIN")
            v_el.rebar_poly([(px + 0.5 * pile_dia - cover_pile, -h_pile_show + 120.0), (px + 0.5 * pile_dia - cover_pile, h_anch), (px + 0.5 * pile_dia - cover_pile - 420.0, h_anch)], layer="REBAR_MAIN")
        # Cap bottom U-bar PC1, Top mat PC3 & 4-face side binders PC4
        v_el.rebar_poly([(-hl + cover_cap, D_cap - cover_cap - 150.0), (-hl + cover_cap, cover_cap), (hl - cover_cap, cover_cap), (hl - cover_cap, D_cap - cover_cap - 150.0)], layer="REBAR_MAIN")
        v_el.rebar_poly([(-hl + cover_cap + 30.0, cover_cap + 180.0), (-hl + cover_cap + 30.0, D_cap - cover_cap), (hl - cover_cap - 30.0, D_cap - cover_cap), (hl - cover_cap - 30.0, cover_cap + 180.0)], layer="REBAR_SEC")
        n_sb = max(3, int(math.floor((D_cap - 350.0) / 250.0)))
        for k in range(n_sb):
            ysb = cover_cap + 250.0 + k * ((D_cap - 2 * cover_cap - 450.0) / max(1, n_sb - 1))
            v_el.rebar_poly([(-hl + cover_cap + 15.0, ysb), (hl - cover_cap - 15.0, ysb)], layer="REBAR_SEC")
        v_el.bar_callout(0.25 * hl, D_cap - cover_cap, 0.45 * hl, D_cap + v_el.p(10.0), "PC3", f"CAP TOP MAT {pc3['label']}", side="right", h_paper=1.8)
        v_el.bar_callout(hl - cover_cap - 15.0, 0.5 * D_cap, hl + v_el.p(6.0), 0.55 * D_cap, "PC4", "SIDE BINDERS T16@200 (4 FACES)", side="right", h_paper=1.8)
        v_el.dim_v(-hl - v_el.p(9.0), 0.0, D_cap, -hl, -hl)
        v_el.dim_h(-hl, hl, D_cap + v_el.p(17.0), D_cap, D_cap)
        v_el.view_title(0.0, -h_pile_show - v_el.p(13.0), "PILE CAP & PILE ELEVATION", f"SCALE 1:{int(sc_pl)}  |  L_PILE={pile_len/1000:.1f}m | 150mm M15 PCC")

        # VIEW 3 (Bottom-Center, 1:25): ENLARGED BORED PILE SECTION C-C (ALL DOTS 100% VISIBLE!)
        v_ps = sheet.add_viewport("Bored_Pile_Section_CC", origin_paper_mm=(462.0, 175.0), view_scale=sc_sec, crop_box_paper_mm=(384.0, 56.0, 548.0, 304.0))
        Rp = 0.5 * pile_dia
        v_ps.circle(0.0, 0.0, Rp, layer="CONC_CUT")
        v_ps.circle(0.0, 0.0, Rp - cover_pile, layer="REBAR_SEC")
        Rr = pl1["ring_radius_mm"]
        for k in range(pl1["nos_total"]):
            a = 2.0 * math.pi * k / float(pl1["nos_total"])
            v_ps.rebar_dot(Rr * math.cos(a), Rr * math.sin(a), pl1["dia_mm"])
        v_ps.bar_callout(Rr * math.cos(math.radians(35)), Rr * math.sin(math.radians(35)), Rp + v_ps.p(6.0), 0.55 * Rp, "PL1", f"{pl1['nos_total']}-T{pl1['dia_mm']} VERT", side="right", h_paper=1.75)
        v_ps.bar_callout(0.0, -(Rp - cover_pile), 0.25 * Rp, -Rp - v_ps.p(9.0), "PL2", "T10@100 HELICAL/RINGS", side="right", h_paper=1.75)
        v_ps.dim_h(-Rp, Rp, Rp + v_ps.p(8.0), 0.0, 0.0)
        v_ps.view_title(0.0, -Rp - v_ps.p(23.0), "SECTION C-C (BORED PILE)", f"SCALE 1:{int(sc_sec)}  (Ø{int(pile_dia)} | {pl1['nos_total']} DOTS)")

        # RIGHT TOWER: COMPLIANCE + VECTOR BBS
        x_rt, w_rt = 556.0, 270.0
        comp_rows = [
            ["CAP BOT X (PC1)", f"{pc1['ast_gov_mm2_m']:.0f}", f"{pc1['ast_prov_mm2_m']:.0f}", pc1["label"], f"{pc1['dc_ratio']:.2f} PASS"],
            ["CAP BOT Y (PC2)", f"{pc2['ast_gov_mm2_m']:.0f}", f"{pc2['ast_prov_mm2_m']:.0f}", pc2["label"], f"{pc2['dc_ratio']:.2f} PASS"],
            ["CAP TOP (PC3)", f"{pc3['ast_gov_mm2_m']:.0f}", f"{pc3['ast_prov_mm2_m']:.0f}", pc3["label"], f"{pc3['dc_ratio']:.2f} PASS"],
            ["PILE VERT (PL1)", f"{pl1['ast_gov_mm2']:.0f}", f"{pl1['ast_prov_mm2']:.0f}", pl1["label"], f"{pl1['dc_ratio']:.2f} PASS"],
        ]
        y_c = sheet.draw_data_table(x_rt, 566.0, "IRC:112 / IRC:78 PILE & CAP COMPLIANCE (0 DEFICIT)", ["ZONE", "REQ", "PROV", "BAR", "D/C"], [52.0, 40.0, 40.0, 82.0, 56.0], comp_rows, row_h_mm=7.2, hdr_h_mm=7.4, h_txt=1.62)

        n_pc1 = int(math.floor((B_cap - 2 * cover_cap) / pc1["spacing_mm"])) + 1
        n_pc2 = int(math.floor((L_cap - 2 * cover_cap) / pc2["spacing_mm"])) + 1
        n_pc3 = int(math.floor((B_cap - 2 * cover_cap) / pc3["spacing_mm"])) + int(math.floor((L_cap - 2 * cover_cap) / pc3["spacing_mm"])) + 2
        n_pc4 = 2 * max(3, int(math.floor((D_cap - 300.0) / 200.0)))
        n_pl2 = n_piles * (int(math.floor(pile_len / 100.0)) + 1)
        bbs_rows = [
            {"mark": "PC1", "dia": pc1["dia_mm"], "loc": f"CAP BOT X @{pc1['spacing_mm']}", "nos": n_pc1, "shape": "u_bar", "dims": f"{int(D_cap-200)}+{int(L_cap-2*cover_cap)}+{int(D_cap-200)}", "cut_len_mm": round(L_cap + 2 * D_cap - 500)},
            {"mark": "PC2", "dia": pc2["dia_mm"], "loc": f"CAP BOT Y @{pc2['spacing_mm']}", "nos": n_pc2, "shape": "u_bar", "dims": f"{int(D_cap-200)}+{int(B_cap-2*cover_cap)}+{int(D_cap-200)}", "cut_len_mm": round(B_cap + 2 * D_cap - 500)},
            {"mark": "PC3", "dia": pc3["dia_mm"], "loc": f"CAP TOP @{pc3['spacing_mm']}", "nos": n_pc3, "shape": "u_down", "dims": f"600+{int(0.5*(L_cap+B_cap))}+600", "cut_len_mm": round(0.5 * (L_cap + B_cap) + 1200)},
            {"mark": "PC4", "dia": 16, "loc": "SIDE BINDERS @200", "nos": n_pc4, "shape": "straight", "dims": f"PERIM {int(L_cap+B_cap)}", "cut_len_mm": round(L_cap + B_cap + 800)},
            {"mark": "PL1", "dia": pl1["dia_mm"], "loc": f"VERT ({n_piles} PILES)", "nos": n_piles * pl1["nos_total"], "shape": "l_bar", "dims": f"{int(pile_len+D_cap-200)}+420", "cut_len_mm": round(pile_len + D_cap + 250)},
            {"mark": "PL2", "dia": 10, "loc": f"HELICAL/RINGS @100", "nos": n_pl2, "shape": "circle_ring", "dims": f"Ø{int(pile_dia-2*cover_pile)}+LAP", "cut_len_mm": round(math.pi * (pile_dia - 2 * cover_pile) + 450)},
        ]
        y_b, tot_kg = sheet.draw_vector_bbs_table(x_rt, y_c - 8.0, bbs_rows, title=f"BBS — 1 CAP + {n_piles} BORED PILES", width_mm=w_rt, row_h_mm=8.5)
        sheet.draw_notes_block(x_rt, y_b - 6.5, [
            f"CONCRETE M{fck} (TREMIE POUR FOR PILES), STEEL Fe-{fy}D, CLEAR COVER = {int(cover_cap)}mm (IRC:78).",
            f"PILE GRID: {n_rows}x{n_cols} = {n_piles} NOS Ø{int(pile_dia)}mm BORED CAST-IN-SITU PILES, L={pile_len/1000:.1f}m.",
            "PILE LONGITUDINAL BARS (PL1) SHALL BEND 90-DEG INWARD INTO PILE CAP WITH FULL ANCHORAGE.",
        ], title="NOTES:-", max_chars=74, line_step_mm=4.3, h_txt=1.75)
        sheet.draw_consultant_frame_and_titleblock({
            "client": spec.get("client", "PWD B&R / IRRIGATION DEPARTMENT HARYANA"),
            "project": spec.get("project", f"PROPOSED {unit_name} BORED PILE & PILE CAP FOUNDATION"),
            "consultant": "AAKLAN INFRA CONSULTANCY",
            "sheet_title": f"{unit_name} — {n_rows}x{n_cols} BORED PILE & PILE CAP REINFORCEMENT\nØ{int(pile_dia)} PILES | CAP {L_cap/1000:.2f}x{B_cap/1000:.2f}x{D_cap/1000:.2f}m",
            "drg_no": spec.get("drg_no", "AIC-FND-PILE-01"),
            "scale": f"1:{int(sc_pl)} / 1:{int(sc_sec)}",
            "rev": "R0",
        })
    else:
        # OPEN / RAFT ISOLATED FOOTING MODE
        L_ftg = float(spec.get("ftg_len_mm", 11800.0))
        B_ftg = float(spec.get("ftg_width_mm", 5400.0))
        D_ftg = float(spec.get("ftg_depth_mm", 1200.0))
        t_wall_f = float(spec.get("stem_thk_mm", 1100.0))

        f1 = size_slab_spacing_bars("Ftg Bot Main Y (F1)", float(spec.get("ast_ftg_bot_y_mm2_m", 2400.0)), D_ftg, fck, fy, preferred_dias=(20, 25, 16))
        f2 = size_slab_spacing_bars("Ftg Bot Dist X (F2)", float(spec.get("ast_ftg_bot_x_mm2_m", 1600.0)), D_ftg, fck, fy, preferred_dias=(16, 20))
        f3 = size_slab_spacing_bars("Ftg Top Mat Both (F3)", float(spec.get("ast_ftg_top_mm2_m", 1150.0)), D_ftg, fck, fy, preferred_dias=(16, 12, 20))
        zchk = verify_zero_deficit([f1, f2, f3])
        if not zchk["all_pass"]:
            raise RuntimeError(f"OPEN FOOTING REBAR DEFICIT: {zchk}")

        sc_pl = 50.0 if L_ftg <= 11500.0 else (75.0 if L_ftg <= 16500.0 else 100.0)
        sc_sec = 40.0 if B_ftg <= 6500.0 else 50.0
        sheet = ConsultantSheet(sheet_id="CMP10_OPEN_RAFT_FOUNDATION", paper="A1", base_scale=sc_pl)

        v_pl = sheet.add_viewport("Open_Footing_Plan", origin_paper_mm=(276.0, 444.0), view_scale=sc_pl, crop_box_paper_mm=(16.0, 316.0, 548.0, 576.0))
        hl, hb = 0.5 * L_ftg, 0.5 * B_ftg
        v_pl.rect(-hl, -hb, L_ftg, B_ftg, layer="CONC_CUT")
        v_pl.rect(-hl + 400.0, -0.5 * t_wall_f, L_ftg - 800.0, t_wall_f, layer="CONC_EDGE")
        v_pl.rebar_poly([(0.10 * hl, -hb + cover_cap), (0.10 * hl, hb - cover_cap)], layer="REBAR_MAIN")
        v_pl.range_arrow((-hl + cover_cap + 60.0, -0.35 * hb), (hl - cover_cap - 60.0, -0.35 * hb), cross_pt=(0.10 * hl, -0.35 * hb), mark="F1", desc=f"BOT MAIN Y {f1['label']}", elbow_pt=(hl + v_pl.p(5.0), -0.40 * hb), side="right", h_paper=1.85)
        v_pl.rebar_poly([(-hl + cover_cap, 0.30 * hb), (hl - cover_cap, 0.30 * hb)], layer="REBAR_SEC")
        v_pl.range_arrow((-0.35 * hl, -hb + cover_cap + 60.0), (-0.35 * hl, hb - cover_cap - 60.0), cross_pt=(-0.35 * hl, 0.30 * hb), mark="F2", desc=f"BOT DIST X {f2['label']}", elbow_pt=(-hl - v_pl.p(5.0), 0.35 * hb), side="left", h_paper=1.85)
        v_pl.dim_h(-hl, hl, hb + v_pl.p(10.0), hb, hb)
        v_pl.dim_v(-hl - v_pl.p(9.0), -hb, hb, -hl, -hl)
        v_pl.view_title(0.0, -hb - v_pl.p(16.0), f"{unit_name} — OPEN / RAFT FOOTING PLAN", f"SCALE 1:{int(sc_pl)}  |  {int(L_ftg)}x{int(B_ftg)}x{int(D_ftg)}mm")

        v_cs = sheet.add_viewport("Open_Footing_Section", origin_paper_mm=(276.0, 145.0), view_scale=sc_sec, crop_box_paper_mm=(16.0, 56.0, 548.0, 304.0))
        v_cs.rect(-hb, 0.0, B_ftg, D_ftg, layer="CONC_CUT")
        v_cs.rect(-hb - 150.0, -pcc_thk, B_ftg + 300.0, pcc_thk, layer="CONC_FINE")
        v_cs.rect(-0.5 * t_wall_f, D_ftg, t_wall_f, 1100.0, layer="CONC_EDGE")
        v_cs.rebar_poly([(-hb + cover_cap, D_ftg - cover_cap - 120.0), (-hb + cover_cap, cover_cap), (hb - cover_cap, cover_cap), (hb - cover_cap, D_ftg - cover_cap - 120.0)], layer="REBAR_MAIN")
        v_cs.rebar_poly([(-hb + cover_cap + 25.0, cover_cap + 120.0), (-hb + cover_cap + 25.0, D_ftg - cover_cap), (hb - cover_cap - 25.0, D_ftg - cover_cap), (hb - cover_cap - 25.0, cover_cap + 120.0)], layer="REBAR_SEC")
        # ALL visible cross-section dots along B_ftg (K-300B!)
        n_d_b = max(10, min(32, int(math.floor((B_ftg - 2 * cover_cap) / f2["spacing_mm"])) + 1))
        v_cs.rebar_dot_row(-hb + cover_cap + 40.0, cover_cap + 22.0, hb - cover_cap - 40.0, cover_cap + 22.0, n_d_b, f2["dia_mm"])
        v_cs.rebar_dot_row(-hb + cover_cap + 40.0, D_ftg - cover_cap - 22.0, hb - cover_cap - 40.0, D_ftg - cover_cap - 22.0, n_d_b, f3["dia_mm"])
        v_cs.bar_callout(0.25 * hb, D_ftg - cover_cap, 0.45 * hb, D_ftg + v_cs.p(12.0), "F3", f"TOP MAT {f3['label']} BOTH WAYS", side="right", h_paper=1.85)
        v_cs.bar_callout(-0.30 * hb, 0.5 * D_ftg, -hb - v_cs.p(8.0), 0.5 * D_ftg, "F4", "CHAIRS T16@1000 C/C", side="left", h_paper=1.85)
        v_cs.dim_h(-hb, hb, -pcc_thk - v_cs.p(9.0), 0.0, 0.0)
        v_cs.dim_v(-hb - v_cs.p(9.0), 0.0, D_ftg, -hb, -hb)
        v_cs.view_title(0.0, -pcc_thk - v_cs.p(21.0), "OPEN / RAFT FOOTING CROSS-SECTION", f"SCALE 1:{int(sc_sec)}  |  D={int(D_ftg)}mm + {int(pcc_thk)}mm M15 PCC")

        x_rt, w_rt = 556.0, 270.0
        comp_rows = [
            ["BOT MAIN Y (F1)", f"{f1['ast_gov_mm2_m']:.0f}", f"{f1['ast_prov_mm2_m']:.0f}", f1["label"], f"{f1['dc_ratio']:.2f} PASS"],
            ["BOT DIST X (F2)", f"{f2['ast_gov_mm2_m']:.0f}", f"{f2['ast_prov_mm2_m']:.0f}", f2["label"], f"{f2['dc_ratio']:.2f} PASS"],
            ["TOP MAT (F3)", f"{f3['ast_gov_mm2_m']:.0f}", f"{f3['ast_prov_mm2_m']:.0f}", f3["label"], f"{f3['dc_ratio']:.2f} PASS"],
        ]
        y_c = sheet.draw_data_table(x_rt, 566.0, "IRC:112 / IRC:78 OPEN FOOTING COMPLIANCE (0 DEFICIT)", ["ZONE", "REQ/m", "PROV/m", "BAR", "D/C"], [54.0, 38.0, 38.0, 84.0, 56.0], comp_rows, row_h_mm=7.4, hdr_h_mm=7.4, h_txt=1.65)

        n_f1 = int(math.floor((L_ftg - 2 * cover_cap) / f1["spacing_mm"])) + 1
        n_f2 = int(math.floor((B_ftg - 2 * cover_cap) / f2["spacing_mm"])) + 1
        n_f3 = int(math.floor((L_ftg - 2 * cover_cap) / f3["spacing_mm"])) + int(math.floor((B_ftg - 2 * cover_cap) / f3["spacing_mm"])) + 2
        n_f4 = max(12, int(round((L_ftg / 1000.0) * (B_ftg / 1000.0))))
        bbs_rows = [
            {"mark": "F1", "dia": f1["dia_mm"], "loc": f"BOT MAIN Y @{f1['spacing_mm']}", "nos": n_f1, "shape": "u_bar", "dims": f"{int(D_ftg-200)}+{int(B_ftg-2*cover_cap)}+{int(D_ftg-200)}", "cut_len_mm": round(B_ftg + 2 * D_ftg - 500)},
            {"mark": "F2", "dia": f2["dia_mm"], "loc": f"BOT DIST X @{f2['spacing_mm']}", "nos": n_f2, "shape": "u_bar", "dims": f"{int(D_ftg-200)}+{int(L_ftg-2*cover_cap)}+{int(D_ftg-200)}", "cut_len_mm": round(L_ftg + 2 * D_ftg - 500)},
            {"mark": "F3", "dia": f3["dia_mm"], "loc": f"TOP MAT @{f3['spacing_mm']}", "nos": n_f3, "shape": "u_down", "dims": f"400+{int(0.5*(L_ftg+B_ftg))}+400", "cut_len_mm": round(0.5 * (L_ftg + B_ftg) + 800)},
            {"mark": "F4", "dia": 16, "loc": "CHAIRS @1000x1000", "nos": n_f4, "shape": "z_bar", "dims": f"H={int(D_ftg-2*cover_cap-80)}", "cut_len_mm": round(2 * D_ftg + 600)},
        ]
        y_b, tot_kg = sheet.draw_vector_bbs_table(x_rt, y_c - 8.0, bbs_rows, title=f"BAR BENDING SCHEDULE — {unit_name} FOOTING", width_mm=w_rt, row_h_mm=8.8)
        sheet.draw_notes_block(x_rt, y_b - 7.0, [
            f"CONCRETE M{fck}, STEEL Fe-{fy}D, CLEAR COVER = {int(cover_cap)}mm (IRC:78).",
            f"PROVIDE {int(pcc_thk)}mm THICK M15 PCC LEVELLING COURSE EXTENDING 150mm ALL AROUND.",
            "VERIFY SAFE BEARING CAPACITY (SBC) AT FOUNDING LEVEL BEFORE POURING PCC.",
        ], title="NOTES:-", max_chars=74, line_step_mm=4.4, h_txt=1.78)
        sheet.draw_consultant_frame_and_titleblock({
            "client": spec.get("client", "PWD B&R / IRRIGATION DEPARTMENT HARYANA"),
            "project": spec.get("project", f"PROPOSED {unit_name} OPEN / RAFT FOUNDATION"),
            "consultant": "AAKLAN INFRA CONSULTANCY",
            "sheet_title": f"{unit_name} — OPEN / RAFT FOOTING REINFORCEMENT\n{L_ftg/1000:.2f}m x {B_ftg/1000:.2f}m x {D_ftg/1000:.2f}m",
            "drg_no": spec.get("drg_no", "AIC-FND-OPEN-01"),
            "scale": f"1:{int(sc_pl)} / 1:{int(sc_sec)}",
            "rev": "R0",
        })

    parity = sheet.verify_bidirectional_bbs_parity()
    if not parity.get("ok"):
        raise RuntimeError(f"FOUNDATION BBS PARITY FAIL: {parity}")
    res = sheet.save_and_render(out_dir, stem=stem, dpi=dpi)
    res.update({
        "component_id": "CMP-10",
        "foundation_type": "bored_pile" if is_pile else "open_raft",
        "zero_deficit": zchk["all_pass"],
        "bbs_parity": parity["ok"],
        "total_kg": tot_kg,
    })
    return res
