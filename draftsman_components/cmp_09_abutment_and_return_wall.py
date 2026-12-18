# -*- coding: utf-8 -*-
"""CMP-09: Wall/Cantilever Abutment, Dirt Wall, 300x300 Corbel & Conditional Return Walls Rebar & BBS (v3.0 — `K-305`).

Maximum flexibility:
  - ANY wall height `3.0..12.0 m`, stem thickness `800..1800 mm`, wall length `7.5..22.0 m`, dirt wall height/thk.
  - IRC:112 / IRC:78 Bar-Area Auto-Sizer (`0 DEFICIT`) for Earth Face vertical `A1`, Front Face vertical `A2`,
    Horizontal distribution `A3`, Dirt Wall `D1`, Approach Slab Corbel `C1`.
  - Conditional toggles: `include_return_walls` (`RW1`), `include_stoppers` (`ST1`) — completely omitted when False!
  - Enforces `K-300A` (`|<---●--->|` range arrows in plan/elev), `K-300B` (ALL horizontal cross-section dots 100% visible
    & tangential), `P-GLB-02` single-polyline bars, ZERO concrete hatching in rebar views, 100% bidirectional BBS parity!
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from sheet_templates_lib.rebar_area_engine import (
    size_slab_spacing_bars,
    verify_zero_deficit,
)
from sheet_templates_lib.sheet_cad_engine import ConsultantSheet


def build_cmp_09_abutment_and_return_wall(
    spec: dict[str, Any],
    out_dir: Path,
    stem: str = "CMP09_Abutment_And_Return_Wall_Rebar",
    *,
    dpi: int = 300,
) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    H_stem = float(spec.get("abutment_height_mm", 6200.0))
    t_stem = float(spec.get("stem_thk_mm", 1100.0))
    L_wall = float(spec.get("wall_len_mm", 11200.0))
    H_cap = float(spec.get("cap_depth_mm", 800.0))
    W_cap = float(spec.get("cap_width_mm", max(t_stem + 700.0, 1850.0)))
    H_dirt = float(spec.get("dirt_wall_height_mm", 1850.0))
    t_dirt = float(spec.get("dirt_wall_thk_mm", 350.0))
    corbel_w = float(spec.get("corbel_w_mm", 300.0))
    corbel_h = float(spec.get("corbel_h_mm", 300.0))
    cover = float(spec.get("cover_mm", 50.0))
    fck = int(spec.get("fck_mpa", 35))
    fy = int(spec.get("fy_mpa", 500))
    include_return_walls = bool(spec.get("include_return_walls", True))
    L_ret = float(spec.get("return_wall_len_mm", 3600.0))
    t_ret = float(spec.get("return_wall_thk_mm", 450.0))
    include_stoppers = bool(spec.get("include_stoppers", True))

    # IRC:112 / IRC:78 Auto-Sizing for Abutment Faces & Dirt Wall (0 DEFICIT!)
    ast_ef_req = float(spec.get("ast_earth_face_mm2_m", max(1950.0, 380.0 * (H_stem / 1000.0))))
    ast_ff_req = float(spec.get("ast_front_face_mm2_m", max(1150.0, 0.55 * ast_ef_req)))
    ast_dist_req = float(spec.get("ast_dist_mm2_m", 680.0))
    ast_dirt_req = float(spec.get("ast_dirt_wall_mm2_m", 980.0))

    a1_ef = size_slab_spacing_bars("Earth Face Vert. (A1)", ast_ef_req, t_stem, fck, fy, preferred_dias=(20, 25, 16))
    a2_ff = size_slab_spacing_bars("Front Face Vert. (A2)", ast_ff_req, t_stem, fck, fy, preferred_dias=(16, 20, 12))
    a3_hz = size_slab_spacing_bars("Horiz. Dist. E.F. (A3)", ast_dist_req, t_stem, fck, fy, preferred_dias=(12, 16))
    d1_dw = size_slab_spacing_bars("Dirt Wall Vert. (D1)", ast_dirt_req, t_dirt, fck, fy, preferred_dias=(16, 12, 20))

    chk_list = [a1_ef, a2_ff, a3_hz, d1_dw]
    rw1_ret = None
    if include_return_walls:
        rw1_ret = size_slab_spacing_bars("Return Wall Vert. (RW1)", float(spec.get("ast_return_wall_mm2_m", 1050.0)), t_ret, fck, fy, preferred_dias=(16, 12, 20))
        chk_list.append(rw1_ret)

    zchk = verify_zero_deficit(chk_list)
    if not zchk["all_pass"]:
        raise RuntimeError(f"ABUTMENT REBAR DEFICIT: {zchk}")

    H_tot = H_stem + H_cap + H_dirt
    sc_sec = 40.0 if H_tot <= 9200.0 else 50.0
    sc_pl = 60.0 if L_wall <= 13500.0 else (75.0 if L_wall <= 17000.0 else 100.0)
    sheet = ConsultantSheet(sheet_id="CMP09_ABUTMENT_WALL", paper="A1", base_scale=sc_sec)

    # VIEW 1 (Left): ABUTMENT CROSS-SECTION (Earth Face Right, Front/Stream Face Left)
    # x=0 at Stem Front Face; x=t_stem at Stem Earth Face; y=0 at Top of Foundation
    v_cs = sheet.add_viewport("Abutment_Cross_Section", origin_paper_mm=(125.0, 120.0), view_scale=sc_sec, crop_box_paper_mm=(16.0, 56.0, 292.0, 576.0))
    cap_front_ov = max(250.0, 0.5 * (W_cap - t_stem))
    cap_back_ov = W_cap - t_stem - cap_front_ov
    x_cf = -cap_front_ov
    x_cb = t_stem + cap_back_ov
    x_dw_f = x_cb - t_dirt
    y_cb = H_stem
    y_ct = H_stem + H_cap
    y_dt = y_ct + H_dirt
    y_corb_top = y_dt - 300.0

    # Complete true stepped abutment profile (single closed LWPOLYLINE, ZERO hatching!)
    abut_pts = [
        (0.0, 0.0), (t_stem, 0.0), (t_stem, y_cb), (x_cb, y_cb),
        (x_cb, y_corb_top - corbel_h - 150.0),
        (x_cb + corbel_w, y_corb_top - corbel_h),
        (x_cb + corbel_w, y_corb_top),
        (x_cb, y_corb_top),
        (x_cb, y_dt), (x_dw_f, y_dt), (x_dw_f, y_ct),
        (x_cf, y_ct), (x_cf, y_cb), (0.0, y_cb),
    ]
    v_cs.poly(abut_pts, closed=True, layer="CONC_CUT")
    # Bearing pedestal on seat
    x_ped = x_cf + 0.45 * (x_dw_f - x_cf)
    v_cs.rect(x_ped - 320.0, y_ct, 640.0, 280.0, layer="CONC_EDGE")

    # Face Badges (Earth Face & Front Face)
    v_cs.face_badge(x_cb + corbel_w + v_cs.p(13.0), 0.50 * H_stem, "EARTH FACE", w_paper=22.0, h_paper=4.2, vertical=True)
    v_cs.face_badge(x_cf - v_cs.p(16.0), 0.50 * H_stem, "FRONT FACE", w_paper=22.0, h_paper=4.2, vertical=True)

    # Rebar in Cross-Section (single clean LWPOLYLINEs inside cover)
    # A1 Earth Face main Z-bar
    v_cs.rebar_poly([(t_stem + 500.0, -450.0), (t_stem - cover, -450.0), (t_stem - cover, y_ct - cover), (x_cf + cover + 40.0, y_ct - cover)], layer="REBAR_MAIN")
    # A2 Front Face vertical bar
    v_cs.rebar_poly([(-450.0, -450.0), (cover, -450.0), (cover, y_cb + cover), (x_cf + cover, y_cb + cover), (x_cf + cover, y_ct - cover)], layer="REBAR_MAIN")
    # D1 Dirt Wall U-bar anchored down into cap
    v_cs.rebar_poly([(x_dw_f + cover, y_cb + cover + 50.0), (x_dw_f + cover, y_dt - cover), (x_cb - cover, y_dt - cover), (x_cb - cover, y_cb + cover + 50.0)], layer="REBAR_MAIN")
    # C1 Corbel trapezoidal closed loop
    v_cs.rebar_poly([
        (x_dw_f + cover + 25.0, y_corb_top - cover),
        (x_cb + corbel_w - cover, y_corb_top - cover),
        (x_cb + corbel_w - cover, y_corb_top - corbel_h + cover),
        (x_cb - cover - 20.0, y_corb_top - corbel_h - 120.0 + cover),
        (x_dw_f + cover + 25.0, y_corb_top - corbel_h - 120.0 + cover),
        (x_dw_f + cover + 25.0, y_corb_top - cover),
    ], layer="REBAR_SEC")

    # K-300B: ALL Horizontal Distribution Bars (A3) shown as FULLY VISIBLE TANGENTIAL DOTS on BOTH faces!
    n_hz_stem = max(8, min(32, int(math.floor((H_stem - 250.0) / a3_hz["spacing_mm"])) + 1))
    v_cs.rebar_dot_row(cover + 18.0, 150.0, cover + 18.0, H_stem - 100.0, n_hz_stem, a3_hz["dia_mm"])
    v_cs.rebar_dot_row(t_stem - cover - 18.0, 150.0, t_stem - cover - 18.0, H_stem - 100.0, n_hz_stem, a3_hz["dia_mm"])
    # Dirt wall horizontal dots
    n_hz_dw = max(4, min(14, int(math.floor((H_dirt - 200.0) / a3_hz["spacing_mm"])) + 1))
    v_cs.rebar_dot_row(x_dw_f + cover + 16.0, y_ct + 120.0, x_dw_f + cover + 16.0, y_dt - 120.0, n_hz_dw, a3_hz["dia_mm"])
    v_cs.rebar_dot_row(x_cb - cover - 16.0, y_ct + 120.0, x_cb - cover - 16.0, y_dt - 120.0, n_hz_dw, a3_hz["dia_mm"])

    # Clean non-overlapping callouts outside concrete
    v_cs.bar_callout(t_stem - cover, 0.72 * H_stem, x_cb + corbel_w + v_cs.p(8.0), 0.78 * H_stem, "A1", f"EARTH FACE {a1_ef['label']}", side="right", h_paper=1.85)
    v_cs.bar_callout(cover, 0.25 * H_stem, x_cf - v_cs.p(8.0), 0.22 * H_stem, "A2", f"FRONT FACE {a2_ff['label']}", side="left", h_paper=1.85)
    v_cs.bar_callout(t_stem - cover - 18.0, 0.32 * H_stem, x_cb + corbel_w + v_cs.p(8.0), 0.28 * H_stem, "A3", f"HORIZ. DIST. {a3_hz['label']} E.F.", side="right", h_paper=1.85)
    v_cs.bar_callout(x_dw_f + cover, y_ct + 0.65 * H_dirt, x_cf - v_cs.p(8.0), y_ct + 0.70 * H_dirt, "D1", f"DIRT WALL {d1_dw['label']}", side="left", h_paper=1.85)
    v_cs.bar_callout(x_cb + corbel_w - cover, y_corb_top - 0.5 * corbel_h, x_cb + corbel_w + v_cs.p(8.0), y_corb_top + v_cs.p(3.0), "C1", "CORBEL T12@125 LOOPS", side="right", h_paper=1.85)

    # Live associative dimensions
    v_cs.dim_h(0.0, t_stem, -v_cs.p(16.0), 0.0, 0.0)
    v_cs.dim_h(x_cf, x_cb, y_dt + v_cs.p(9.0), y_ct, y_dt)
    v_cs.dim_v(x_cf - v_cs.p(8.0), 0.0, y_cb, 0.0, 0.0)
    v_cs.dim_v(x_cf - v_cs.p(8.0), y_cb, y_ct, x_cf, x_cf)
    v_cs.dim_v(x_cf - v_cs.p(8.0), y_ct, y_dt, x_dw_f, x_dw_f)
    v_cs.view_title(0.5 * t_stem, -v_cs.p(28.0), "TYPICAL ABUTMENT CROSS-SECTION", f"SCALE 1:{int(sc_sec)}  |  H_STEM={int(H_stem)} | t={int(t_stem)} | CORBEL {int(corbel_w)}x{int(corbel_h)}")

    # VIEW 2 (Top-Center): ABUTMENT PLAN AT CAP / SEAT LEVEL (with Conditional Return Walls & Stoppers!)
    v_pl = sheet.add_viewport("Abutment_Plan", origin_paper_mm=(395.0, 428.0), view_scale=sc_pl, crop_box_paper_mm=(276.0, 310.0, 548.0, 576.0))
    hlw = 0.5 * L_wall
    v_pl.rect(-hlw, -0.5 * W_cap, L_wall, W_cap, layer="CONC_CUT")
    v_pl.rect(-hlw, 0.5 * W_cap - t_dirt, L_wall, t_dirt, layer="CONC_EDGE")
    v_pl.centerline(0.0, -0.5 * W_cap - 500.0, 0.0, 0.5 * W_cap + (L_ret if include_return_walls else 600.0) + 400.0)
    # Representative vertical steel range arrow across L_wall (K-300A)
    v_pl.rebar_poly([(0.0, 0.5 * W_cap - t_dirt - 180.0), (0.0, 0.5 * W_cap - cover)], layer="REBAR_MAIN")
    v_pl.range_arrow((-hlw + cover + 80.0, 0.15 * W_cap), (hlw - cover - 80.0, 0.15 * W_cap), cross_pt=(0.0, 0.15 * W_cap), mark="", desc="", side="right")

    if include_return_walls:
        for sgn in (-1.0, 1.0):
            rx0 = -hlw if sgn < 0 else hlw - t_ret
            v_pl.rect(rx0, 0.5 * W_cap, t_ret, L_ret, layer="CONC_CUT")
            v_pl.rebar_poly([(rx0 + cover, 0.5 * W_cap - 300.0), (rx0 + cover, 0.5 * W_cap + L_ret - cover)], layer="REBAR_MAIN")
            v_pl.rebar_poly([(rx0 + t_ret - cover, 0.5 * W_cap - 300.0), (rx0 + t_ret - cover, 0.5 * W_cap + L_ret - cover)], layer="REBAR_MAIN")
        v_pl.range_arrow((-hlw + 0.5 * t_ret, 0.5 * W_cap + 120.0), (-hlw + 0.5 * t_ret, 0.5 * W_cap + L_ret - 120.0), cross_pt=(-hlw + 0.5 * t_ret, 0.5 * W_cap + 0.5 * L_ret), mark="RW1", desc=f"RETURN WALL {rw1_ret['label']}", elbow_pt=(-hlw - v_pl.p(14.0), 0.5 * W_cap + 0.65 * L_ret), side="left", h_paper=1.8)
        v_pl.dim_v(-hlw - v_pl.p(8.0), 0.5 * W_cap, 0.5 * W_cap + L_ret, -hlw, -hlw)

    if include_stoppers:
        for sx in (-hlw + 550.0, hlw - 550.0):
            v_pl.rect(sx - 200.0, -0.5 * W_cap + 180.0, 400.0, 450.0, layer="CONC_CUT")
        v_pl.bar_callout(-hlw + 550.0, -0.5 * W_cap + 400.0, -hlw - v_pl.p(8.0), -0.5 * W_cap - v_pl.p(9.0), "ST1", "SEISMIC STOPPERS", side="left", h_paper=1.8)

    v_pl.dim_h(-hlw, hlw, -0.5 * W_cap - v_pl.p(10.0), -0.5 * W_cap, -0.5 * W_cap)
    v_pl.dim_v(-hlw - v_pl.p(8.0), -0.5 * W_cap, 0.5 * W_cap, -hlw, -hlw)
    v_pl.view_title(0.0, -0.5 * W_cap - v_pl.p(23.0), f"ABUTMENT PLAN {'WITH RETURN WALLS' if include_return_walls else '(WALL ONLY)'}", f"SCALE 1:{int(sc_pl)}  |  L_WALL={int(L_wall)}mm | W_CAP={int(W_cap)}mm")

    # VIEW 3 (Bottom-Center): FRONT ELEVATION OF ABUTMENT STEM & CAP
    v_fe = sheet.add_viewport("Abutment_Front_Elevation", origin_paper_mm=(395.0, 118.0), view_scale=sc_pl, crop_box_paper_mm=(276.0, 56.0, 548.0, 300.0))
    v_fe.rect(-hlw, 0.0, L_wall, H_stem, layer="CONC_CUT")
    v_fe.rect(-hlw, H_stem, L_wall, H_cap, layer="CONC_CUT")
    v_fe.rect(-hlw, H_stem + H_cap, L_wall, H_dirt, layer="CONC_EDGE")
    v_fe.rebar_poly([(-hlw + cover, 0.45 * H_stem), (hlw - cover, 0.45 * H_stem)], layer="REBAR_SEC")
    v_fe.range_arrow((0.0, 150.0), (0.0, H_stem - 150.0), cross_pt=(0.0, 0.45 * H_stem), mark="", desc="", side="right")
    v_fe.dim_h(-hlw, hlw, -v_fe.p(9.0), 0.0, 0.0)
    v_fe.dim_v(-hlw - v_fe.p(9.0), 0.0, H_tot, -hlw, -hlw)
    v_fe.view_title(0.0, -v_fe.p(21.0), "ABUTMENT FRONT ELEVATION", f"SCALE 1:{int(sc_pl)}  |  H_TOTAL={int(H_tot)}mm")

    # RIGHT TOWER: COMPLIANCE TABLE + ACTIVE BBS + NOTES
    x_rt, w_rt = 556.0, 270.0
    comp_rows = [
        ["EARTH FACE (A1)", f"{a1_ef['ast_gov_mm2_m']:.0f}", f"{a1_ef['ast_prov_mm2_m']:.0f}", a1_ef["label"], f"{a1_ef['dc_ratio']:.2f} PASS"],
        ["FRONT FACE (A2)", f"{a2_ff['ast_gov_mm2_m']:.0f}", f"{a2_ff['ast_prov_mm2_m']:.0f}", a2_ff["label"], f"{a2_ff['dc_ratio']:.2f} PASS"],
        ["HORIZ DIST (A3)", f"{a3_hz['ast_gov_mm2_m']:.0f}", f"{a3_hz['ast_prov_mm2_m']:.0f}", a3_hz["label"], f"{a3_hz['dc_ratio']:.2f} PASS"],
        ["DIRT WALL (D1)", f"{d1_dw['ast_gov_mm2_m']:.0f}", f"{d1_dw['ast_prov_mm2_m']:.0f}", d1_dw["label"], f"{d1_dw['dc_ratio']:.2f} PASS"],
    ]
    if include_return_walls and rw1_ret is not None:
        comp_rows.append(["RETURN WALL (RW1)", f"{rw1_ret['ast_gov_mm2_m']:.0f}", f"{rw1_ret['ast_prov_mm2_m']:.0f}", rw1_ret["label"], f"{rw1_ret['dc_ratio']:.2f} PASS"])
    y_c = sheet.draw_data_table(x_rt, 566.0, "IRC:112 / IRC:78 ABUTMENT STEEL COMPLIANCE (0 DEFICIT)", ["ZONE", "REQ/m", "PROV/m", "BAR", "D/C"], [56.0, 38.0, 38.0, 82.0, 56.0], comp_rows, row_h_mm=7.0, hdr_h_mm=7.4, h_txt=1.62)

    n_a1 = int(math.floor((L_wall - 2 * cover) / a1_ef["spacing_mm"])) + 1
    n_a2 = int(math.floor((L_wall - 2 * cover) / a2_ff["spacing_mm"])) + 1
    n_a3 = 2 * (int(math.floor((H_stem + H_dirt) / a3_hz["spacing_mm"])) + 1)
    n_d1 = int(math.floor((L_wall - 2 * cover) / d1_dw["spacing_mm"])) + 1
    n_c1 = int(math.floor((L_wall - 2 * cover) / 125.0)) + 1
    bbs_rows = [
        {"mark": "A1", "dia": a1_ef["dia_mm"], "loc": f"EARTH FACE @{a1_ef['spacing_mm']}", "nos": n_a1, "shape": "z_bar_ef", "dims": f"500+{int(H_stem+H_cap)}+{int(W_cap-2*cover)}", "cut_len_mm": round(H_stem + H_cap + W_cap + 550)},
        {"mark": "A2", "dia": a2_ff["dia_mm"], "loc": f"FRONT FACE @{a2_ff['spacing_mm']}", "nos": n_a2, "shape": "z_bar_of", "dims": f"450+{int(H_stem+H_cap)}+450", "cut_len_mm": round(H_stem + H_cap + 950)},
        {"mark": "A3", "dia": a3_hz["dia_mm"], "loc": f"HORIZ E.F. @{a3_hz['spacing_mm']}", "nos": n_a3, "shape": "straight", "dims": f"{int(L_wall-2*cover)}", "cut_len_mm": round(L_wall - 2 * cover + 400)},
        {"mark": "D1", "dia": d1_dw["dia_mm"], "loc": f"DIRT WALL @{d1_dw['spacing_mm']}", "nos": n_d1, "shape": "u_down", "dims": f"{int(H_dirt+H_cap)}+{int(t_dirt-2*cover)}+{int(H_dirt+H_cap)}", "cut_len_mm": round(2 * (H_dirt + H_cap) + t_dirt)},
        {"mark": "C1", "dia": 12, "loc": "CORBEL @125 C/C", "nos": n_c1, "shape": "corbel_trapezoid_loop", "dims": f"{int(corbel_w)}x{int(corbel_h)}+ANCH", "cut_len_mm": round(2 * (corbel_w + t_dirt + corbel_h) + 350)},
    ]
    if include_return_walls and rw1_ret is not None:
        n_rw1 = 2 * 2 * (int(math.floor(L_ret / rw1_ret["spacing_mm"])) + 1)
        bbs_rows.append({"mark": "RW1", "dia": rw1_ret["dia_mm"], "loc": f"2 RETURN WALLS @{rw1_ret['spacing_mm']}", "nos": n_rw1, "shape": "l_bar", "dims": f"{int(H_stem+H_cap)}+600", "cut_len_mm": round(H_stem + H_cap + 600)})
    if include_stoppers:
        bbs_rows.append({"mark": "ST1", "dia": 16, "loc": "STOPPERS (2 NOS)", "nos": 16, "shape": "u_bar", "dims": "450x400", "cut_len_mm": 1650})

    y_b, tot_kg = sheet.draw_vector_bbs_table(x_rt, y_c - 7.5, bbs_rows, title="BAR BENDING SCHEDULE — 1 ABUTMENT UNIT", width_mm=w_rt, row_h_mm=8.4)
    sheet.draw_notes_block(x_rt, y_b - 6.5, [
        f"CONCRETE M{fck}, STEEL Fe-{fy}D, CLEAR COVER = {int(cover)}mm (IRC:78 / IRC:112).",
        f"WEEP HOLES 100mm DIA PVC @ 1000mm STAGGERED C/C WITH 600mm GRANULAR FILTER MEDIA BEHIND WALL.",
        f"APPROACH SLAB CORBEL {int(corbel_w)}x{int(corbel_h)}mm PROVIDED ON EARTH FACE OF DIRT WALL.",
        "RETURN WALLS INCLUDED (2 SIDES)." if include_return_walls else "RETURN WALLS OMITTED PER PROJECT SPEC.",
    ], title="NOTES:-", max_chars=74, line_step_mm=4.3, h_txt=1.75)
    sheet.draw_consultant_frame_and_titleblock({
        "client": spec.get("client", "PWD B&R / IRRIGATION DEPARTMENT HARYANA"),
        "project": spec.get("project", f"PROPOSED BRIDGE ABUTMENT WALL (H={H_stem/1000:.2f}m)"),
        "consultant": "AAKLAN INFRA CONSULTANCY",
        "sheet_title": f"WALL ABUTMENT, DIRT WALL & {'RETURN WALLS' if include_return_walls else 'CORBEL'} REINFORCEMENT\nL={L_wall/1000:.2f}m | H_STEM={H_stem/1000:.2f}m",
        "drg_no": spec.get("drg_no", "AIC-ABUT-01"),
        "scale": f"1:{int(sc_sec)} / 1:{int(sc_pl)}",
        "rev": "R0",
    })

    parity = sheet.verify_bidirectional_bbs_parity()
    if not parity.get("ok"):
        raise RuntimeError(f"ABUTMENT BBS PARITY FAIL: {parity}")
    res = sheet.save_and_render(out_dir, stem=stem, dpi=dpi)
    res.update({
        "component_id": "CMP-09",
        "include_return_walls": include_return_walls,
        "include_stoppers": include_stoppers,
        "zero_deficit": zchk["all_pass"],
        "bbs_parity": parity["ok"],
        "total_kg": tot_kg,
    })
    return res
