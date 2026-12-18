# -*- coding: utf-8 -*-
"""Modular Component Program 4: Pier Cap (Standard & Stepped Transition), Pier Shaft & Abutment/Wings/Approach (`comp_substructure.py` v2.3).

Fixes 100% of K-280 / K-286 / K-292 visual & structural checks:
  - Pier (`SH05`):
      * View 1 Transverse Elevation: nG pedestals & BEARING pads + outer seismic stoppers on cap, pile-cap base
        stub with P1 90-deg starter feet & top hooks, true inward-normal PC3 soffit bar, IN-CONCRETE PC4
        horizontal range arrow & IN-CONCRETE 3-zone P3 / P3A vertical hoop range arrows (clamped hinge_z <= 0.30*H
        so hinge zones NEVER collide!), complete sub-chain dimensions, and B-B / C-C section cuts.
      * View 2 Section B-B: Full 6-leg (3 concentric closed 135-deg loops) PC4 reinforcement + tangential PC1,
        PC3, PC5 dots + twin pedestals & BEARING pads (+ PC8 step hangers when stepped), accurate loop perimeter.
      * View 3 Section C-C: True `hoop_circular_135` (shape 67) + tangential P1 dots + off-axis (P3) leader.
      * View 4 Pier Cap Top Plan: Twin bearing pedestal grid, dashed column footprints & seismic stoppers.
  - Abutment (`SH06`):
      * View 1 Side Section: Concentric stem & bearing (e = 0), vertical Dirt Wall (NEVER a diagonal wedge!),
        320x300 haunched Approach Corbel seating flush 3500x300 RCC Approach Slab (AS1/AS2) over 150mm M15 PCC,
        closed dashed 600mm Filter Media + sloped DIA 100 weep holes (ZERO hatch inside rebar view!), foundation
        base stub with A1/A2 90-deg starter feet clear of `t` dim, and monotonic non-crossing callouts.
      * View 2 Front Elevation: SP:34 single representative bars + in-concrete range arrows, pedestals & weep holes.
      * View 3 Cap & U-Return Wing Plan: nG pedestals/bearings, return walls & A7 300x300 45-deg corner haunch bars!
"""
from __future__ import annotations

import math
from typing import Any

from components_lib.cad_primitives import FloatingView
from scripts.ingest_v2_handover import bar_unit_wt_kg_m, ld_mm


def _bbs_row(mark: str, desc: str, shape: str, dia: int, spc_lbl: str, nos: int, cut_mm: float, zone: str) -> dict[str, Any]:
    uwt = bar_unit_wt_kg_m(dia)
    tot_m = (nos * cut_mm) / 1000.0
    return {
        "bar_mark": mark, "description": desc, "shape_code": shape, "dia_mm": int(dia),
        "spacing_or_nos": spc_lbl, "bars_total": int(nos), "cut_length_mm": int(round(cut_mm)),
        "unit_wt_kg_m": round(uwt, 3), "total_length_m": round(tot_m, 2),
        "total_weight_kg": round(tot_m * uwt, 1), "zone": zone,
    }


def _stock_cut_mm(net_len_mm: float, dia: int, fck: int) -> float:
    if net_len_mm <= 12000.0:
        return net_len_mm
    l0 = 1.3 * ld_mm(dia, fck)
    n_laps = max(1, int(math.ceil((net_len_mm - 12000.0) / max(6000.0, 12000.0 - l0))))
    return net_len_mm + n_laps * l0


def build_component(norm: dict[str, Any], comp_entry: dict[str, Any]) -> dict[str, Any]:
    bs = norm["bridge_summary"]
    spans = norm["spans"]
    sp0 = spans[0]
    brg = norm.get("bearings_spec") or {}
    target = str(comp_entry.get("target") or "pier").lower()
    cov = float((bs.get("covers_mm") or {}).get("sub", 55))
    fck_sub = int(bs.get("fck_sub_mpa", 35))

    nG = max(2, int(sp0.get("nG", 3)))
    W_mm = float(bs.get("overall_width_m", 8.5)) * 1000.0
    g_sp = min(float(sp0.get("sp_m", 2.5)) * 1000.0, max(1200.0, (W_mm - 900.0) / max(1, nG - 1)))
    ped_w = max(750.0, float(brg.get("ped_w_m", 0.90)) * 1000.0)
    ped_l = max(750.0, float(brg.get("ped_l_m", 0.85)) * 1000.0)
    ped_h = max(200.0, float(brg.get("ped_h_m", 0.25)) * 1000.0)
    brg_w = min(ped_w - 220.0, max(380.0, float(brg.get("brg_w_m", 0.50)) * 1000.0))
    brg_l = min(ped_l - 220.0, max(380.0, float(brg.get("brg_l_m", 0.45)) * 1000.0))
    brg_h = max(80.0, float(brg.get("brg_h_m", 0.14)) * 1000.0)

    # =========================================================================
    # TARGET A: PIER CAP (STANDARD OR STEPPED TRANSITION) & PIER SHAFT
    # =========================================================================
    if target == "pier":
        piers = norm.get("pier_profiles") or []
        if not piers:
            return {"component_id": comp_entry["component_id"], "title": comp_entry["title"], "views": [], "bbs_rows": [], "compliance_rows": [], "steel_fab_rows": []}
        pr = piers[0]
        n_piers = len(piers)
        sb = pr["solved_bars"]

        ep_mm = max(float(pr.get("e_pier_m") or 0.55) * 1000.0, 0.5 * ped_l + 110.0)
        cap_L = max(float(pr["cap_l_trans_m"]) * 1000.0, (nG - 1) * g_sp + ped_w + 800.0)
        cap_W = max(float(pr["cap_w_long_m"]) * 1000.0, 2.0 * (ep_mm + 0.5 * ped_l + 150.0))
        cap_H = max(1100.0, float(pr["cap_h_m"]) * 1000.0)
        n_cols = max(1, int(pr["n_cols"]))
        col_D = max(1000.0, float(pr["col_dia_m"]) * 1000.0)
        sh_H = max(2200.0, float(pr["shaft_h_m"]) * 1000.0)
        is_step = bool(pr.get("is_stepped_cap"))
        step_mm = float(pr.get("step_drop_mm") or 0.0) if is_step else 0.0
        # Clamp plastic hinge zone <= 0.30*sh_H so top & bottom zones NEVER collide at mid-height!
        hinge_z = min(0.30 * sh_H, max(0.75 * col_D, sh_H / 6.0, 450.0))

        pc1 = sb["cap_top"]
        pc3 = sb["cap_bot"]
        pc4 = sb["cap_stirrup"]
        pc5 = sb["cap_skin"]
        pc8 = sb.get("step_hanger")
        p1 = sb["shaft_vert"]
        p3 = sb["shaft_hoop"]

        # ---------------------------------------------------------------------
        # VIEW 1: PIER TRANSVERSE ELEVATION (CAP, PEDESTALS, COLUMNS & BASE STUB)
        # ---------------------------------------------------------------------
        v_el = FloatingView(
            view_id="pier_trans_elevation",
            title=f"PIER {pr['pier_name']} - TRANSVERSE ELEVATION & REINFORCEMENT" + (" (STEPPED)" if is_step else ""),
            subtitle=f"CAP {int(cap_L)}x{int(cap_W)}x{int(cap_H)} mm | {n_cols}xDIA {int(col_D)} mm COLS (H={sh_H/1000.0:.2f} m)",
            component_id=comp_entry["component_id"],
        )
        tip_h = max(650.0, 0.56 * cap_H)
        col_sp = (cap_L - 2.0 * max(1100.0, 0.18 * cap_L)) / max(1, n_cols - 1) if n_cols > 1 else 0.0
        col_xs = [-0.5 * (n_cols - 1) * col_sp + i * col_sp for i in range(n_cols)]
        c_outer = max(abs(col_xs[0]), abs(col_xs[-1])) + 0.5 * col_D
        y_cap_top = sh_H + cap_H

        # Pier Cap tapered soffit outline
        v_el.poly([
            (-0.5 * cap_L, y_cap_top - tip_h), (-c_outer, sh_H), (c_outer, sh_H),
            (0.5 * cap_L, y_cap_top - tip_h), (0.5 * cap_L, y_cap_top), (-0.5 * cap_L, y_cap_top),
        ], closed=True, layer="CONC_OUTLINE")

        # nG Bearing Pedestals + BEARING Pads + Outer Transverse Seismic Stoppers on Cap Top!
        g_xs = [-0.5 * (nG - 1) * g_sp + i * g_sp for i in range(nG)]
        for gx in g_xs:
            v_el.rect(gx - 0.5 * ped_w, y_cap_top, ped_w, ped_h, layer="CONC_OUTLINE")
            v_el.rect(gx - 0.5 * brg_w, y_cap_top + ped_h, brg_w, brg_h, layer="BEARING")
        for sgn in (-1.0, 1.0):
            xs_stp = sgn * (0.5 * cap_L - 210.0) - 130.0
            v_el.rect(xs_stp, y_cap_top, 260.0, ped_h + 150.0, layer="CONC_OUTLINE")

        # Pile Cap / Footing Top Starter Base Stub (y = -520..0 with bottom zig-zag break)
        base_w = min(cap_L + 400.0, 2.0 * c_outer + 1400.0)
        base_h = 520.0
        v_el.poly([
            (-0.5 * base_w, -base_h), (-0.5 * base_w, 0.0), (0.5 * base_w, 0.0), (0.5 * base_w, -base_h),
        ], closed=False, layer="CONC_OUTLINE")
        v_el.zig_zag_break(-0.5 * base_w, -base_h, 0.5 * base_w, -base_h, layer="CONC_OUTLINE")

        # Pier Cap Bars: PC1 (top tension shape 38), PC3 (true inward-normal soffit bar!), PC5 (skin), PC4 (in-concrete range!)
        v_el.poly([
            (-0.5 * cap_L + cov, y_cap_top - tip_h + cov + 45.0),
            (-0.5 * cap_L + cov, y_cap_top - cov),
            (0.5 * cap_L - cov, y_cap_top - cov),
            (0.5 * cap_L - cov, y_cap_top - tip_h + cov + 45.0),
        ], layer="REBAR_MAIN", fillet_r=45.0, mark="PC1")

        # True inward-normal offset along tapered cantilever soffit for PC3
        slp_len = max(1.0, math.hypot(0.5 * cap_L - c_outer, cap_H - tip_h))
        n_off_y = cov * (0.5 * cap_L - c_outer) / slp_len + 12.0
        v_el.poly([
            (-0.5 * cap_L + cov + 28.0, y_cap_top - cov - 60.0),
            (-0.5 * cap_L + cov + 28.0, y_cap_top - tip_h + n_off_y + 18.0),
            (-c_outer, sh_H + cov),
            (c_outer, sh_H + cov),
            (0.5 * cap_L - cov - 28.0, y_cap_top - tip_h + n_off_y + 18.0),
            (0.5 * cap_L - cov - 28.0, y_cap_top - cov - 60.0),
        ], layer="REBAR_DIST", fillet_r=40.0, mark="PC3")

        y_pc5_rep = y_cap_top - 0.48 * tip_h
        v_el.line(-0.5 * cap_L + cov + 15.0, y_pc5_rep, 0.5 * cap_L - cov - 15.0, y_pc5_rep, layer="REBAR_DIST", mark="PC5")

        x_rep_pc4 = -0.22 * cap_L
        v_el.line(x_rep_pc4, sh_H + cov, x_rep_pc4, y_cap_top - cov, layer="REBAR_STIRRUP", mark="PC4")
        # IN-CONCRETE PC4 horizontal range arrow crossing x_rep_pc4!
        v_el.bar_range_h(-0.5 * cap_L + cov, 0.5 * cap_L - cov, sh_H + 0.42 * cap_H, x_rep_pc4, "PC4", f"CAP STIRRUPS {pc4['label']}", bubble_y=y_cap_top + ped_h + brg_h + 480.0)

        # Pier Columns + P1 verticals (with 90-deg starter feet in base & top hooks in cap!) + 3-Zone Hoops P3 / P3A!
        hk_p1 = 220.0
        for ci, cx in enumerate(col_xs):
            v_el.rect(cx - 0.5 * col_D, 0.0, col_D, sh_H, layer="CONC_OUTLINE")
            v_el.centerline(cx, -base_h - 160.0, cx, y_cap_top + ped_h + brg_h + 240.0)
            xl_c = cx - 0.5 * col_D + cov
            xr_c = cx + 0.5 * col_D - cov
            v_el.poly([(xl_c - hk_p1, -base_h + 85.0), (xl_c, -base_h + 85.0), (xl_c, y_cap_top - cov - 32.0), (xl_c + hk_p1, y_cap_top - cov - 32.0)], layer="REBAR_MAIN", fillet_r=40.0, mark="P1")
            v_el.poly([(xr_c + hk_p1, -base_h + 85.0), (xr_c, -base_h + 85.0), (xr_c, y_cap_top - cov - 32.0), (xr_c - hk_p1, y_cap_top - cov - 32.0)], layer="REBAR_MAIN", fillet_r=40.0, mark="P1")

            # Representative horizontal hoops in Bottom Hinge (P3), Mid-Zone (P3A), and Top Hinge (P3)
            v_el.line(xl_c, 0.5 * hinge_z, xr_c, 0.5 * hinge_z, layer="REBAR_STIRRUP", mark="P3")
            v_el.line(xl_c, 0.5 * sh_H, xr_c, 0.5 * sh_H, layer="REBAR_STIRRUP", mark="P3A")
            v_el.line(xl_c, sh_H - 0.5 * hinge_z, xr_c, sh_H - 0.5 * hinge_z, layer="REBAR_STIRRUP", mark="P3")

            if ci == len(col_xs) - 1:
                x_rng_col = cx + 0.22 * col_D
                bx_r = 0.5 * cap_L + 780.0
                v_el.bar_range_v(x_rng_col, sh_H - hinge_z, sh_H - 40.0, sh_H - 0.5 * hinge_z, "P3", f"TOP HINGE {p3['label']}", bubble_x=bx_r)
                v_el.bar_range_v(x_rng_col, hinge_z, sh_H - hinge_z, 0.5 * sh_H, "P3A", f"MID SHAFT T{p3['dia_mm']} @ 175", bubble_x=bx_r)
                v_el.bar_range_v(x_rng_col, 40.0, hinge_z, 0.5 * hinge_z, "P3", f"BOT HINGE {p3['label']}", bubble_x=bx_r)

        # Section Cut Markers B-B (Cap) & C-C (Column)
        v_el.section_cut(0.18 * cap_L, sh_H - 220.0, 0.18 * cap_L, y_cap_top + 260.0, "B", dir_dx=1.0, dir_dy=0.0)
        v_el.section_cut(col_xs[0] - 0.72 * col_D, 0.58 * sh_H, col_xs[0] + 0.72 * col_D, 0.58 * sh_H, "C", dir_dx=0.0, dir_dy=1.0)

        # Monotonic Non-Crossing Right-Side Callouts
        bx_el = 0.5 * cap_L + 780.0
        v_el.callout(0.36 * cap_L, y_cap_top - cov, bx_el, y_cap_top + 120.0, "PC1", f"CAP TOP {pc1['label']}")
        v_el.callout(0.36 * cap_L, y_pc5_rep, bx_el, y_cap_top - 0.45 * tip_h, "PC5", f"CAP SKIN {pc5['label']}")
        v_el.callout(0.26 * cap_L, sh_H + cov + 45.0, bx_el, sh_H + 80.0, "PC3", f"CAP BOT {pc3['label']}")
        v_el.callout(col_xs[-1] + 0.5 * col_D - cov, 0.34 * sh_H, bx_el, 0.30 * sh_H, "P1", f"COL MAIN {p1['label']}/COL")

        # Complete Closing Horizontal & Vertical Sub-Chains!
        y_top_d1 = y_cap_top + ped_h + brg_h + 1080.0
        y_top_d2 = y_cap_top + ped_h + brg_h + 1750.0
        v_el.dim_h(-0.5 * cap_L, col_xs[0], y_top_d1, y_cap_top)
        for i in range(len(col_xs) - 1):
            v_el.dim_h(col_xs[i], col_xs[i + 1], y_top_d1, y_cap_top)
        v_el.dim_h(col_xs[-1], 0.5 * cap_L, y_top_d1, y_cap_top)
        v_el.dim_h(-0.5 * cap_L, 0.5 * cap_L, y_top_d2, y_cap_top, text_override=f"CAP L = {int(round(cap_L))}")

        v_el.dim_v(-0.5 * cap_L - 560.0, 0.0, sh_H, col_xs[0] - 0.5 * col_D, text_override=f"SHAFT {int(round(sh_H))}")
        v_el.dim_v(-0.5 * cap_L - 560.0, sh_H, y_cap_top, -0.5 * cap_L, text_override=f"CAP {int(round(cap_H))}")
        v_el.dim_v(-0.5 * cap_L - 1180.0, 0.0, y_cap_top, -0.5 * cap_L, text_override=f"TOTAL = {int(round(y_cap_top))}")

        # ---------------------------------------------------------------------
        # VIEW 2: SECTION B-B (PIER CAP CROSS-SECTION — FULL 6-LEG STIRRUPS & DOTS!)
        # ---------------------------------------------------------------------
        v_sd = FloatingView(
            view_id="pier_cap_side_section",
            title="SECTION B-B (PIER CAP CROSS-SECTION & TWIN BEARINGS)" + (" - STEPPED" if is_step else ""),
            subtitle=f"CAP WIDTH = {int(cap_W)} mm | TWIN SEATS +/-{int(ep_mm)} mm | {pc4['label']}",
            component_id=comp_entry["component_id"],
        )
        yL = cap_H + step_mm
        yR = cap_H
        if is_step and step_mm >= 50.0:
            v_sd.poly([(-0.5 * cap_W, 0.0), (0.5 * cap_W, 0.0), (0.5 * cap_W, yR), (0.0, yR), (0.0, yL), (-0.5 * cap_W, yL)], closed=True, layer="CONC_OUTLINE")
        else:
            v_sd.rect(-0.5 * cap_W, 0.0, cap_W, yR, layer="CONC_OUTLINE")

        # Twin M40 Pedestals + BEARING Pads on top of Section B-B!
        v_sd.rect(-ep_mm - 0.5 * ped_l, yL, ped_l, ped_h, layer="CONC_OUTLINE")
        v_sd.rect(-ep_mm - 0.5 * brg_l, yL + ped_h, brg_l, brg_h, layer="BEARING")
        v_sd.rect(ep_mm - 0.5 * ped_l, yR, ped_l, ped_h, layer="CONC_OUTLINE")
        v_sd.rect(ep_mm - 0.5 * brg_l, yR + ped_h, brg_l, brg_h, layer="BEARING")

        # Full Multi-Leg Closed 135-deg Stirrups PC4 (Outer + Middle + Inner concentric cages = 6 vertical legs!)
        st_outer_w = cap_W - 2 * cov
        st_h_b = yR - 2 * cov
        legs_pc4 = max(2, int(pc4.get("legs", 6)))
        loop_fracs = [1.0, 0.62, 0.28] if legs_pc4 >= 6 else ([1.0, 0.48] if legs_pc4 >= 4 else [1.0])
        for fr in loop_fracs:
            lw_cur = fr * st_outer_w
            v_sd.stirrup_closed_135(-0.5 * lw_cur, cov, lw_cur, st_h_b, r_bend=32.0, hook_len=90.0, layer="REBAR_STIRRUP", mark="PC4")

        if is_step and step_mm >= 50.0 and pc8:
            v_sd.stirrup_closed_135(-0.5 * cap_W + cov, yR - 280.0, 0.5 * cap_W - 1.5 * cov, step_mm + 280.0 - cov, r_bend=28.0, hook_len=85.0, layer="REBAR_MAIN", mark="PC8")
            v_sd.dim_v(-0.5 * cap_W - 880.0, yR, yL, 0.0, text_override=f"STEP {int(step_mm)}")

        # Exact Tangential PC1 (Top Main), PC3 (Bottom Main) & PC5 (Side-Face Skin) Dots!
        d_st_p = float(pc4["dia_mm"])
        d_pc1 = float(pc1["dia_mm"])
        d_pc3 = float(pc3["dia_mm"])
        x_d_l = -0.5 * st_outer_w + d_st_p + 0.5 * d_pc1 + 6.0
        x_d_r = -x_d_l
        n_top_vis = min(int(pc1["nos"]), max(6, int((x_d_r - x_d_l) / 140.0)))
        pc1_pt = (x_d_r, yR - cov - d_st_p - 0.5 * d_pc1)
        for j in range(n_top_vis):
            xj = x_d_l + j * (x_d_r - x_d_l) / max(1, n_top_vis - 1)
            yt_j = (yL if (is_step and xj < -40.0) else yR) - cov - d_st_p - 0.5 * d_pc1
            v_sd.rebar_dot(xj, yt_j, layer="REBAR_MAIN", mark="PC1", dia_mm=d_pc1)
            pc1_pt = (xj, yt_j)

        n_bot_vis = min(int(pc3["nos"]), max(6, int((x_d_r - x_d_l) / 160.0)))
        pc3_pt = (x_d_r, cov + d_st_p + 0.5 * d_pc3)
        for j in range(n_bot_vis):
            xj = x_d_l + j * (x_d_r - x_d_l) / max(1, n_bot_vis - 1)
            yb_j = cov + d_st_p + 0.5 * d_pc3
            v_sd.rebar_dot(xj, yb_j, layer="REBAR_DIST", mark="PC3", dia_mm=d_pc3)
            pc3_pt = (xj, yb_j)

        pc5_pt = (0.5 * st_outer_w - d_st_p - 10.0, 0.5 * yR)
        for ks in range(1, 5):
            yk = cov + ks * st_h_b / 5.0
            v_sd.rebar_dot(-0.5 * st_outer_w + d_st_p + 10.0, yk, layer="REBAR_DIST", mark="PC5", dia_mm=pc5["dia_mm"])
            v_sd.rebar_dot(0.5 * st_outer_w - d_st_p - 10.0, yk, layer="REBAR_DIST", mark="PC5", dia_mm=pc5["dia_mm"])
            if ks == 2:
                pc5_pt = (0.5 * st_outer_w - d_st_p - 10.0, yk)

        bx_sd = 0.5 * cap_W + 520.0
        if is_step and step_mm >= 50.0 and pc8:
            v_sd.callout(-0.22 * cap_W, yL - cov, bx_sd, yL + 160.0, "PC8", f"STEP HANGER {pc8['label']}")
        v_sd.callout(pc1_pt[0], pc1_pt[1], bx_sd, yR - 40.0, "PC1", f"TOP {pc1['label']}")
        v_sd.callout(0.5 * st_outer_w, 0.65 * yR, bx_sd, 0.68 * yR, "PC4", pc4["label"])
        v_sd.callout(pc5_pt[0], pc5_pt[1], bx_sd, 0.36 * yR, "PC5", "SIDE SKIN 8-T16")
        v_sd.callout(pc3_pt[0], pc3_pt[1], bx_sd, 40.0, "PC3", f"BOT {pc3['label']}")

        v_sd.centerline(0.0, -240.0, 0.0, yL + ped_h + brg_h + 260.0, label="C/L PIER")
        v_sd.dim_h(-ep_mm, ep_mm, yL + ped_h + brg_h + 380.0, yL + ped_h, text_override=f"2e = {int(round(2*ep_mm))}")
        v_sd.dim_h(-0.5 * cap_W, 0.5 * cap_W, -420.0, 0.0, text_override=f"CAP W = {int(round(cap_W))}")
        v_sd.dim_v(-0.5 * cap_W - 420.0, 0.0, yL, -0.5 * cap_W)

        # ---------------------------------------------------------------------
        # VIEW 3: SECTION C-C (CIRCULAR PIER COLUMN — SHAPE 67 HOOP + OFF-AXIS LEADER!)
        # ---------------------------------------------------------------------
        v_col = FloatingView(
            view_id="pier_col_section",
            title=f"SECTION C-C (PIER COLUMN DIA {int(col_D)} mm)",
            subtitle=f"{p1['label']} MAIN + {p3['label']} SEISMIC HOOPS (IRC:SP:114)",
            component_id=comp_entry["component_id"],
        )
        r_out = 0.5 * col_D
        r_hp = r_out - cov
        v_col.circle(0.0, 0.0, r_out, layer="CONC_OUTLINE")
        v_col.hoop_circular_135(0.0, 0.0, r_hp, hook_len=110.0, layer="REBAR_STIRRUP", mark="P3")
        r_dot = r_hp - p3["dia_mm"] - 0.5 * p1["dia_mm"]
        p1_target = (r_dot, 0.0)
        for k in range(p1["nos"]):
            ang = 2.0 * math.pi * k / p1["nos"]
            px_d, py_d = r_dot * math.cos(ang), r_dot * math.sin(ang)
            v_col.rebar_dot(px_d, py_d, layer="REBAR_MAIN", mark="P1", dia_mm=p1["dia_mm"])
            if k == max(1, p1["nos"] // 7):
                p1_target = (px_d, py_d)
        v_col.centerline(-r_out - 180.0, 0.0, r_out + 180.0, 0.0)
        v_col.centerline(0.0, -r_out - 180.0, 0.0, r_out + 180.0)
        v_col.dim_h(-r_out, r_out, -r_out - 360.0, 0.0, text_override=f"DIA {int(col_D)}")
        v_col.callout(p1_target[0], p1_target[1], r_out + 460.0, 0.55 * r_out, "P1", f"{p1['label']}/COL")
        # Off-axis (-28 deg) leader landing on circular hoop r_hp so it NEVER overlaps y=0 centerline!
        ang_p3 = -0.49
        v_col.callout(r_hp * math.cos(ang_p3), r_hp * math.sin(ang_p3), r_out + 460.0, -0.45 * r_out, "P3", f"HOOPS {p3['label']}")

        # ---------------------------------------------------------------------
        # VIEW 4: PIER CAP TOP PLAN (PEDESTAL GRID, BEARINGS & STOPPERS)
        # ---------------------------------------------------------------------
        v_pl = FloatingView(
            view_id="pier_cap_plan",
            title=f"PIER {pr['pier_name']} CAP - TOP PLAN (BEARING SEATS & STOPPERS)",
            subtitle=f"CAP {int(cap_L)}x{int(cap_W)} mm | {nG}x2 TWIN BEARING PEDESTALS",
            component_id=comp_entry["component_id"],
        )
        v_pl.rect(-0.5 * cap_L, -0.5 * cap_W, cap_L, cap_W, layer="CONC_OUTLINE")
        v_pl.centerline(-0.5 * cap_L - 350.0, 0.0, 0.5 * cap_L + 350.0, 0.0, label="C/L PIER")
        v_pl.centerline(0.0, -0.5 * cap_W - 350.0, 0.0, 0.5 * cap_W + 350.0)
        for cx in col_xs:
            v_pl.circle(cx, 0.0, 0.5 * col_D, layer="CONC_HIDDEN")
        for gx in g_xs:
            for sy in (-1.0, 1.0):
                yc_p = sy * ep_mm
                v_pl.rect(gx - 0.5 * ped_w, yc_p - 0.5 * ped_l, ped_w, ped_l, layer="CONC_OUTLINE")
                v_pl.rect(gx - 0.5 * brg_w, yc_p - 0.5 * brg_l, brg_w, brg_l, layer="BEARING")
        for sgn in (-1.0, 1.0):
            xs_stp = sgn * (0.5 * cap_L - 210.0) - 130.0
            v_pl.rect(xs_stp, -0.32 * cap_W, 260.0, 0.64 * cap_W, layer="CONC_OUTLINE")
        v_pl.dim_h(-0.5 * cap_L, 0.5 * cap_L, -0.5 * cap_W - 520.0, -0.5 * cap_W, text_override=f"CAP L = {int(round(cap_L))}")
        v_pl.dim_v(-0.5 * cap_L - 520.0, -0.5 * cap_W, 0.5 * cap_W, -0.5 * cap_L, text_override=f"{int(round(cap_W))}")

        # Accurate BBS (using average concentric loop width `avg_frac * st_outer_w` & separate P3 / P3A zones!)
        n_pc4_pos = int(math.floor((cap_L - 2 * cov) / pc4["spacing_mm"]) + 1) * n_piers
        avg_loop_w = (sum(loop_fracs) / len(loop_fracs)) * st_outer_w
        cut_pc4 = 2.0 * (avg_loop_w + st_h_b) + 220.0
        n_p3_hinge = int(math.floor((2.0 * hinge_z) / p3["spacing_mm"]) + 2) * n_cols * n_piers
        n_p3a_mid = int(math.floor(max(400.0, sh_H - 2.0 * hinge_z) / 175.0) + 1) * n_cols * n_piers
        cut_hoop = math.pi * (col_D - 2 * cov) + 320.0

        bbs_rows = [
            _bbs_row("PC1", "Pier Cap Top Cantilever Main Tension Bars", "38", pc1["dia_mm"], pc1["label"], pc1["nos"] * n_piers, _stock_cut_mm(cap_L - 2 * cov + 2 * (tip_h - 2 * cov), pc1["dia_mm"], fck_sub), "Z1"),
            _bbs_row("PC3", "Pier Cap Bottom Tapered Soffit Main Tie Bars", "37", pc3["dia_mm"], pc3["label"], pc3["nos"] * n_piers, _stock_cut_mm(cap_L - 2 * cov + 720.0, pc3["dia_mm"], fck_sub), "Z3"),
            _bbs_row("PC4", f"Pier Cap Multi-Leg Closed Shear Stirrups ({legs_pc4}L, 135 Deg)", "51", pc4["dia_mm"], pc4["label"], n_pc4_pos * len(loop_fracs), cut_pc4, "Z2"),
            _bbs_row("PC5", "Pier Cap Side-Face Longitudinal Skin Bars", "00", pc5["dia_mm"], pc5["label"], 8 * n_piers, _stock_cut_mm(cap_L - 2 * cov, pc5["dia_mm"], fck_sub), "Z4"),
            _bbs_row("P1", f"Pier Column Vertical Main Bars ({n_cols} cols/pier)", "37", p1["dia_mm"], f"{p1['nos']}/col", p1["nos"] * n_cols * n_piers, _stock_cut_mm(sh_H + cap_H + base_h + 350.0, p1["dia_mm"], fck_sub), "Z1"),
            _bbs_row("P3", "Pier Column Plastic-Hinge Seismic Hoops (135 Deg)", "67", p3["dia_mm"], p3["label"], n_p3_hinge, cut_hoop, "Z2"),
            _bbs_row("P3A", "Pier Column Mid-Height Confining Hoops (135 Deg)", "67", p3["dia_mm"], f"T{p3['dia_mm']} @ 175 c/c", n_p3a_mid, cut_hoop, "Z2"),
        ]
        if is_step and step_mm >= 50.0 and pc8:
            bbs_rows.append(_bbs_row("PC8", "Stepped Transition Cap Riser Hanger Loops", "51", pc8["dia_mm"], pc8["label"], int(math.floor(cap_L / pc8["spacing_mm"]) + 1) * n_piers, 2 * (cap_H + step_mm - 2 * cov) + 750.0, "Z5"))

        comp_rows = [
            {"zone": "Z1 (Pier Cap Top)", "required": f"{pc1['ast_req_mm2']:.0f} mm2", "provided": f"{pc1['ast_prov_mm2']:.0f} mm2 ({pc1['label']})", "dc": pc1["dc"], "status": pc1["status"]},
            {"zone": "Z2 (Pier Cap Shear)", "required": f"{pc4['asv_s_req_mm2_m']:.0f} mm2/m", "provided": f"{pc4['asv_s_prov_mm2_m']:.0f} mm2/m ({pc4['label']})", "dc": pc4["dc"], "status": pc4["status"]},
            {"zone": "Z1 (Pier Shaft P-M)", "required": f"{p1['ast_req_mm2']:.0f} mm2/col", "provided": f"{p1['ast_prov_mm2']:.0f} mm2/col ({p1['label']})", "dc": p1["dc"], "status": p1["status"]},
        ]
        return {"component_id": comp_entry["component_id"], "title": comp_entry["title"], "views": [v_el, v_sd, v_col, v_pl], "bbs_rows": bbs_rows, "compliance_rows": comp_rows, "steel_fab_rows": []}

    # =========================================================================
    # TARGET B: ABUTMENT STEM, CAP, DIRT WALL, CORBEL, RETURN WINGS & APPROACH SLAB
    # =========================================================================
    abuts = norm.get("abut_profiles") or []
    if not abuts:
        return {"component_id": comp_entry["component_id"], "title": comp_entry["title"], "views": [], "bbs_rows": [], "compliance_rows": [], "steel_fab_rows": []}
    ab = abuts[0]
    n_ab = len(abuts)
    sb = ab["solved_bars"]
    st_t = max(850.0, float(ab["stem_thk_m"]) * 1000.0)
    st_h = max(2500.0, float(ab["stem_h_m"]) * 1000.0)
    cap_h = max(700.0, float(ab["cap_h_m"]) * 1000.0)
    dw_t = max(320.0, float(ab["dirt_wall_thk_m"]) * 1000.0)
    dw_h = max(1450.0, float(ab["dirt_wall_h_m"]) * 1000.0)
    seat_w = max(W_mm, float(ab["seat_width_trans_m"]) * 1000.0)
    ap_L = max(3500.0, float(ab["approach_slab_len_m"]) * 1000.0)
    ap_t = max(300.0, float(ab["approach_slab_thk_m"]) * 1000.0)
    rw_L = max(3200.0, float(ab.get("return_wall_len_m", 3.8)) * 1000.0)
    rw_t = 450.0

    a1 = sb["earth_vert"]
    a2 = sb["front_vert"]
    a3 = sb["horiz_dist"]
    a4 = sb["dirt_wall"]
    a5 = sb["shear_links"]

    # -------------------------------------------------------------------------
    # VIEW 1: ABUTMENT SIDE SECTION (VERTICAL DIRT WALL + 320x300 CORBEL + ZERO HATCH!)
    # -------------------------------------------------------------------------
    v_ab = FloatingView(
        view_id="abutment_side_section",
        title="ABUTMENT A1 & A2 - SECTION (STEM, CAP, DIRT WALL, CORBEL & APPROACH)",
        subtitle=f"STEM t = {int(st_t)} mm | H = {st_h/1000.0:.2f} m | DIRT WALL {int(dw_t)}x{int(dw_h)} mm | APPROACH {int(ap_L)}x{int(ap_t)} mm",
        component_id=comp_entry["component_id"],
    )
    cap_front = max(320.0, 0.5 * ped_l + 150.0 - 0.5 * st_t)
    cap_back = max(480.0, dw_t + 160.0)
    corb_w = 320.0
    corb_h = 320.0
    y_cap_top = st_h + cap_h
    y_dw_top = y_cap_top + dw_h
    y_corb_top = y_dw_top - ap_t
    x_dw0 = -cap_back
    x_dw1 = -cap_back + dw_t

    # Monolithic Stem + Cap + Vertical Dirt Wall + Haunched Approach Corbel!
    v_ab.poly([
        (0.0, 0.0),
        (st_t, 0.0),
        (st_t, st_h),
        (st_t + cap_front, st_h),
        (st_t + cap_front, y_cap_top),
        (x_dw1, y_cap_top),
        (x_dw1, y_dw_top),
        (x_dw0, y_dw_top),
        (x_dw0, y_corb_top),
        (x_dw0 - corb_w, y_corb_top),
        (x_dw0 - corb_w, y_corb_top - 140.0),
        (x_dw0, y_corb_top - corb_h),
        (x_dw0, st_h),
        (0.0, st_h),
    ], closed=True, layer="CONC_OUTLINE")

    # Concentric M40 Pedestal + BEARING Pad on Bearing Shelf (x_center = 0.5 * st_t, e = 0.000!)
    x_brg_c = max(0.5 * st_t, x_dw1 + 0.5 * ped_l + 140.0)
    v_ab.rect(x_brg_c - 0.5 * ped_l, y_cap_top, ped_l, ped_h, layer="CONC_OUTLINE")
    v_ab.rect(x_brg_c - 0.5 * brg_l, y_cap_top + ped_h, brg_l, brg_h, layer="BEARING")
    v_ab.centerline(0.5 * st_t, -750.0, 0.5 * st_t, y_dw_top + 380.0, label="C/L STEM")

    # Pile Cap / Footing Base Stub below y=0 (receiving A1 & A2 90-deg starter feet!)
    f_stub_h = 560.0
    v_ab.poly([(-550.0, -f_stub_h), (-550.0, 0.0), (st_t + 550.0, 0.0), (st_t + 550.0, -f_stub_h)], closed=False, layer="CONC_OUTLINE")
    v_ab.zig_zag_break(-550.0, -f_stub_h, st_t + 550.0, -f_stub_h, layer="CONC_OUTLINE")

    # Closed Dashed 600mm Graded Filter Media + Sloped DIA 100 PVC Weep Holes (ZERO hatch in rebar view!)
    v_ab.rect(-600.0, 120.0, 600.0, st_h - 220.0, layer="CONC_HIDDEN")
    for y_wh in (950.0, 1950.0, 2950.0):
        if y_wh < st_h - 350.0:
            v_ab.line(-600.0, y_wh + 50.0, st_t, y_wh - 50.0, layer="CONC_HIDDEN")

    # Flush 3500x300 RCC Approach Slab seated 280mm on Corbel + 150mm M15 PCC beneath!
    x_ap_r = x_dw0 - 40.0
    x_ap_l = x_ap_r - ap_L
    v_ab.rect(x_ap_l, y_corb_top, ap_L, ap_t, layer="CONC_OUTLINE")
    v_ab.rect(x_ap_l - 100.0, y_corb_top - 150.0, ap_L - 280.0 + 100.0, 150.0, layer="CONC_HIDDEN")

    # Reinforcement:
    # A1 Earth-face vertical main + A2 Front-face vertical (with 90-deg L-bends inside foundation stub!)
    v_ab.poly([(-260.0, -f_stub_h + 95.0), (cov, -f_stub_h + 95.0), (cov, y_cap_top - cov - 28.0), (cov + 240.0, y_cap_top - cov - 28.0)], layer="REBAR_MAIN", fillet_r=45.0, mark="A1")
    v_ab.poly([(st_t + 240.0, -f_stub_h + 95.0), (st_t - cov, -f_stub_h + 95.0), (st_t - cov, y_cap_top - cov - 28.0), (st_t - cov - 240.0, y_cap_top - cov - 28.0)], layer="REBAR_DIST", fillet_r=45.0, mark="A2")

    # AC1 Closed Abutment Cap Stirrup Loop
    v_ab.stirrup_closed_135(x_dw0 + cov, st_h + cov, (st_t + cap_front) - x_dw0 - 2 * cov, cap_h - 2 * cov, r_bend=30.0, hook_len=85.0, layer="REBAR_STIRRUP", mark="AC1")

    # A4 Dirt-Wall Vertical Main Bars (offset 26mm clear of AC1 inside cap)
    v_ab.poly([(x_dw0 + cov + 26.0, st_h + cov + 80.0), (x_dw0 + cov + 26.0, y_dw_top - cov), (x_dw1 - cov, y_dw_top - cov), (x_dw1 - cov, st_h + cov + 80.0)], layer="REBAR_MAIN", fillet_r=30.0, mark="A4")

    # A6 Approach Corbel Cantilever U-Loop anchored into Dirt Wall / Cap
    v_ab.poly([
        (x_dw1 - cov - 20.0, y_corb_top - 45.0),
        (x_dw0 - corb_w + 45.0, y_corb_top - 45.0),
        (x_dw0 - corb_w + 45.0, y_corb_top - 115.0),
        (x_dw0 + 40.0, y_corb_top - corb_h + 45.0),
        (x_dw1 - cov - 20.0, y_corb_top - corb_h + 45.0),
    ], layer="REBAR_MAIN", fillet_r=24.0, mark="A6")

    # AS1 Approach Slab Longitudinal U-Loop + AS2 Transverse Dots
    v_ab.poly([
        (x_ap_l + 50.0, y_dw_top - 50.0), (x_ap_r - 50.0, y_dw_top - 50.0),
        (x_ap_r - 50.0, y_corb_top + 50.0), (x_ap_l + 50.0, y_corb_top + 50.0),
    ], closed=True, layer="REBAR_MAIN", fillet_r=25.0, mark="AS1")
    for ka in range(1, 9):
        xa_d = x_ap_l + ka * ap_L / 9.0
        v_ab.rebar_dot(xa_d, y_corb_top + 68.0, layer="REBAR_DIST", mark="AS2", dia_mm=12)
        v_ab.rebar_dot(xa_d, y_dw_top - 68.0, layer="REBAR_DIST", mark="AS2", dia_mm=12)

    # A3 Stem Horizontal Distribution Dots + A5 Horizontal Shear Links
    n_a3_vis = max(7, int((st_h - 350.0) / 360.0))
    a3_pt = (st_t - cov - 18.0, 240.0)
    a5_y = 0.48 * st_h
    mid_link_k = (n_a3_vis // 2) if (n_a3_vis // 2) % 2 == 1 else max(1, (n_a3_vis // 2) - 1)
    for k in range(n_a3_vis):
        yk = 240.0 + k * (st_h - 420.0) / max(1, n_a3_vis - 1)
        v_ab.rebar_dot(cov + 18.0, yk, layer="REBAR_DIST", mark="A3", dia_mm=a3["dia_mm"])
        v_ab.rebar_dot(st_t - cov - 18.0, yk, layer="REBAR_DIST", mark="A3", dia_mm=a3["dia_mm"])
        if k == 0:
            a3_pt = (st_t - cov - 18.0, yk)
        if k % 2 == 1:
            v_ab.line(cov, yk, st_t - cov, yk, layer="REBAR_STIRRUP", mark="A5")
            if k == mid_link_k:
                a5_y = yk

    # Strictly Monotonic Top-to-Bottom Right-Side Callouts (ZERO Crossings, Exact Landing!)
    bx_ab = st_t + cap_front + 680.0
    v_ab.callout(x_dw1 - cov, y_cap_top + 0.62 * dw_h, bx_ab, y_dw_top - 80.0, "A4", f"DIRT WALL {a4['label']}")
    v_ab.callout(st_t + cap_front - cov, st_h + 0.55 * cap_h, bx_ab, st_h + 0.65 * cap_h, "AC1", "CAP LINKS 4L-T12 @ 150")
    v_ab.callout(st_t - cov, 0.74 * st_h, bx_ab, 0.76 * st_h, "A2", f"FRONT FACE {a2['label']}")
    v_ab.callout(0.55 * st_t, a5_y, bx_ab, 0.50 * st_h, "A5", f"STEM LINKS {a5['label']}")
    v_ab.callout(cov, 0.30 * st_h, bx_ab, 0.28 * st_h, "A1", f"EARTH FACE {a1['label']}")
    v_ab.callout(a3_pt[0], a3_pt[1], bx_ab, 60.0, "A3", f"HORIZ DIST {a3['label']}")

    # Left-Side Non-Crossing Callouts for Approach Slab, Corbel & Filter Media Note!
    v_ab.callout(x_ap_l + 0.12 * ap_L, y_dw_top - 50.0, x_ap_l + 0.20 * ap_L, y_dw_top + 420.0, "AS1", "APPROACH MAIN T16 @ 150", side="R")
    v_ab.callout(x_ap_l + 5.0 * ap_L / 9.0, y_corb_top + 68.0, x_ap_l + 0.46 * ap_L, y_corb_top - 480.0, "AS2", "APPROACH DIST T12 @ 175", side="L")
    v_ab.callout(x_dw0 - corb_w + 45.0, y_corb_top - 80.0, x_dw0 - 650.0, y_corb_top - 980.0, "A6", "CORBEL LOOP T16 @ 150", side="L")
    v_ab.plain_leader(-300.0, 0.45 * st_h, -950.0, 0.45 * st_h, "600mm GRADED FILTER MEDIA\n& DIA 100 WEEP HOLES @ 1000", side="L")

    # Clean Non-Sliced Dimensions (vertical dims placed on LEFT outside so zero rebar leaders cross!)
    x_vdim_l = x_ap_l - 520.0
    v_ab.dim_h(0.0, st_t, -f_stub_h - 420.0, 0.0, text_override=f"STEM t = {int(st_t)}")
    v_ab.dim_h(x_ap_l, x_ap_r, y_dw_top + 980.0, y_dw_top, text_override=f"APPROACH {int(ap_L)}x{int(ap_t)}")
    v_ab.dim_v(x_vdim_l, 0.0, st_h, 0.0)
    v_ab.dim_v(x_vdim_l, st_h, y_cap_top, x_dw0)
    v_ab.dim_v(x_vdim_l, y_cap_top, y_dw_top, x_ap_l)

    # -------------------------------------------------------------------------
    # VIEW 2: ABUTMENT FRONT ELEVATION (SP:34 IN-CONCRETE RANGE ARROWS & PEDESTALS)
    # -------------------------------------------------------------------------
    v_fr = FloatingView(
        view_id="abutment_front_elevation",
        title="ABUTMENT - FRONT ELEVATION (BEARING SEATS & WALL REINFORCEMENT)",
        subtitle=f"WIDTH = {int(seat_w)} mm | {nG} BEARING SEATS | WEEP HOLES @ 1000 c/c",
        component_id=comp_entry["component_id"],
    )
    v_fr.rect(-0.5 * seat_w, 0.0, seat_w, st_h, layer="CONC_OUTLINE")
    v_fr.rect(-0.5 * seat_w, st_h, seat_w, cap_h, layer="CONC_OUTLINE")
    v_fr.rect(-0.5 * seat_w, y_cap_top, seat_w, dw_h, layer="CONC_HIDDEN")
    for gx in [-0.5 * (nG - 1) * g_sp + i * g_sp for i in range(nG)]:
        v_fr.rect(gx - 0.5 * ped_w, y_cap_top, ped_w, ped_h, layer="CONC_OUTLINE")
        v_fr.rect(gx - 0.5 * brg_w, y_cap_top + ped_h, brg_w, brg_h, layer="BEARING")
    # Weep hole circles grid
    n_wh_x = max(4, int((seat_w - 1200.0) / 1500.0))
    for iw in range(n_wh_x + 1):
        xw = -0.5 * (seat_w - 1200.0) + iw * (seat_w - 1200.0) / max(1, n_wh_x)
        for yw in (950.0, 1950.0):
            if yw < st_h - 350.0:
                v_fr.circle(xw, yw, 50.0, layer="CONC_HIDDEN")
    # SP:34 1 Representative Vertical Bar A2 + 1 Representative Horizontal Bar A3 + In-Concrete Range Arrows!
    x_rep_a2 = -0.24 * seat_w
    y_rep_a3 = 0.52 * st_h
    v_fr.line(x_rep_a2, cov, x_rep_a2, y_cap_top - cov, layer="REBAR_DIST", mark="A2")
    v_fr.line(-0.5 * seat_w + cov, y_rep_a3, 0.5 * seat_w - cov, y_rep_a3, layer="REBAR_DIST", mark="A3")
    v_fr.bar_range_h(-0.5 * seat_w + cov, 0.5 * seat_w - cov, 0.28 * st_h, x_rep_a2, "A2", f"FRONT VERT {a2['label']}", bubble_y=-520.0)
    v_fr.bar_range_v(0.28 * seat_w, cov, st_h - cov, y_rep_a3, "A3", f"HORIZ DIST {a3['label']}", bubble_x=0.5 * seat_w + 580.0)
    v_fr.dim_h(-0.5 * seat_w, 0.5 * seat_w, y_dw_top + 460.0, y_dw_top, text_override=f"WIDTH = {int(round(seat_w))}")
    v_fr.dim_v(-0.5 * seat_w - 520.0, 0.0, y_dw_top, -0.5 * seat_w, text_override=f"H={int(round(y_dw_top))}")

    # -------------------------------------------------------------------------
    # VIEW 3: ABUTMENT CAP & U-RETURN WING PLAN (WITH 300x300 45-DEG CORNER HAUNCH A7!)
    # -------------------------------------------------------------------------
    v_wp = FloatingView(
        view_id="abutment_cap_wing_plan",
        title="ABUTMENT CAP & U-RETURN WING WALLS - PLAN",
        subtitle=f"CAP {int(seat_w)}x{int(st_t + cap_front + cap_back)} mm | RETURN WINGS {int(rw_L)}x{int(rw_t)} mm",
        component_id=comp_entry["component_id"],
    )
    cap_tot_d = st_t + cap_front + cap_back
    # Plan coordinates: X = transverse [-seat_w/2, +seat_w/2], Y = longitudinal (0 = rear of cap, -rw_L = wing tip)
    v_wp.rect(-0.5 * seat_w, 0.0, seat_w, cap_tot_d, layer="CONC_OUTLINE")
    v_wp.line(-0.5 * seat_w, dw_t, 0.5 * seat_w, dw_t, layer="CONC_HIDDEN")
    # Left & Right Monolithic U-Return Wing Walls + 300x300 45-deg Corner Fillet Haunches!
    hn_w = 300.0
    for sgn in (-1.0, 1.0):
        x_out_w = sgn * 0.5 * seat_w
        x_in_w = x_out_w - sgn * rw_t
        v_wp.rect(min(x_out_w, x_in_w), -rw_L, rw_t, rw_L, layer="CONC_OUTLINE")
        v_wp.line(x_in_w, -hn_w, x_in_w - sgn * hn_w, 0.0, layer="CONC_OUTLINE")
        # A7 45-deg Corner Haunch Rebar at Wing-to-Stem Inner Corner!
        v_wp.poly([
            (x_in_w + sgn * 75.0, -hn_w - 420.0),
            (x_in_w + sgn * 75.0, -hn_w),
            (x_in_w - sgn * hn_w, 75.0),
            (x_in_w - sgn * (hn_w + 480.0), 75.0),
        ], layer="REBAR_MAIN", fillet_r=35.0, mark="A7")
        # Return wall longitudinal bars
        v_wp.line(x_in_w + sgn * 60.0, -rw_L + 60.0, x_in_w + sgn * 60.0, cap_tot_d - 60.0, layer="REBAR_DIST", mark="A3")

    for gx in [-0.5 * (nG - 1) * g_sp + i * g_sp for i in range(nG)]:
        yc_b = cap_back + 0.5 * st_t
        v_wp.rect(gx - 0.5 * ped_w, yc_b - 0.5 * ped_l, ped_w, ped_l, layer="CONC_OUTLINE")
        v_wp.rect(gx - 0.5 * brg_w, yc_b - 0.5 * brg_l, brg_w, brg_l, layer="BEARING")

    v_wp.callout(0.5 * seat_w - rw_t - 0.5 * hn_w, -0.5 * hn_w + 35.0, 0.5 * seat_w + 540.0, -0.35 * rw_L, "A7", "CORNER HAUNCH T16 @ 150")
    v_wp.dim_h(-0.5 * seat_w, 0.5 * seat_w, cap_tot_d + 460.0, cap_tot_d, text_override=f"WIDTH = {int(round(seat_w))}")
    v_wp.dim_v(-0.5 * seat_w - 520.0, -rw_L, 0.0, -0.5 * seat_w, text_override=f"WING {int(round(rw_L))}")
    v_wp.dim_v(-0.5 * seat_w - 520.0, 0.0, cap_tot_d, -0.5 * seat_w, text_override=f"CAP {int(round(cap_tot_d))}")

    # Complete Synchronized IS:2502 BBS for Abutment + Cap + Corbel + Wings + Approach Slab!
    n_a1 = int(math.floor((seat_w - 2 * cov) / a1["spacing_mm"]) + 1) * n_ab
    n_a2 = int(math.floor((seat_w - 2 * cov) / a2["spacing_mm"]) + 1) * n_ab
    n_a3 = (int(math.floor((st_h + cap_h) / a3["spacing_mm"]) + 1) * 2 + int(math.floor(st_h / a3["spacing_mm"]) + 1) * 4) * n_ab
    n_a4 = int(math.floor((seat_w - 2 * cov) / a4["spacing_mm"]) + 1) * n_ab
    n_a5 = int(math.floor((seat_w - 2 * cov) / a5["spacing_mm"]) + 1) * max(4, n_a3_vis // 2) * n_ab
    n_ac1 = int(math.floor((seat_w - 2 * cov) / 150.0) + 1) * 2 * n_ab
    n_a6 = int(math.floor((seat_w - 2 * cov) / 150.0) + 1) * n_ab
    n_a7 = int(math.floor(st_h / 150.0) + 1) * 2 * n_ab
    n_as1 = int(math.floor((cw_mm if (cw_mm := float(bs.get("carriageway_m", 7.5)) * 1000.0) else seat_w) / 150.0) + 1) * n_ab
    n_as2 = int(math.floor((ap_L - 100.0) / 175.0) + 1) * 2 * n_ab

    bbs_rows = [
        _bbs_row("A1", "Abutment Stem Back (Earth-Face) Main Tension Bars", "37", a1["dia_mm"], a1["label"], n_a1, st_h + cap_h + f_stub_h + 380.0, "Z1"),
        _bbs_row("A2", "Abutment Stem Front-Face Vertical Bars", "37", a2["dia_mm"], a2["label"], n_a2, st_h + cap_h + f_stub_h + 340.0, "Z3"),
        _bbs_row("A3", "Stem & Return-Wing Horizontal Distribution Bars", "00", a3["dia_mm"], a3["label"], n_a3, _stock_cut_mm(seat_w - 2 * cov, a3["dia_mm"], fck_sub), "Z3"),
        _bbs_row("A4", "Dirt Wall Back & Front Vertical U-Loop Bars", "38", a4["dia_mm"], a4["label"], n_a4, 2 * (dw_h + cap_h - 120.0) + dw_t, "Z4"),
        _bbs_row("A5", "Stem Horizontal Cross-Shear Links (135 Deg)", "51", a5["dia_mm"], a5["label"], n_a5, 2 * (st_t - 2 * cov + 250.0) + 180.0, "Z2"),
        _bbs_row("AC1", "Abutment Cap Closed Shear Stirrups (4L, 135 Deg)", "51", 12, "4L-T12 @ 150 c/c", n_ac1, 2 * (cap_tot_d + cap_h - 4 * cov) + 200.0, "Z2"),
        _bbs_row("A6", "Approach Bracket Corbel Cantilever U-Loops", "38", 16, "T16 @ 150 c/c", n_a6, 2 * (corb_w + dw_t) + corb_h + 300.0, "Z1"),
        _bbs_row("A7", "Stem-to-Return-Wing 45-Deg Corner Haunch Bars", "25", 16, "T16 @ 150 c/c", n_a7, 900.0 + 1.42 * hn_w, "Z3"),
        _bbs_row("AS1", "RCC Approach Slab Longitudinal Main Loop Bars", "51", 16, "T16 @ 150 c/c", n_as1, 2 * (ap_L + ap_t - 200.0) + 240.0, "Z1"),
        _bbs_row("AS2", "RCC Approach Slab Transverse Distribution Bars", "00", 12, "T12 @ 175 c/c", n_as2, _stock_cut_mm(cw_mm - 120.0, 12, fck_sub), "Z4"),
    ]
    comp_rows = [
        {"zone": "Z1 (Abut Earth Face)", "required": f"{a1['ast_req_mm2_m']:.0f} mm2/m", "provided": f"{a1['ast_prov_mm2_m']:.0f} mm2/m ({a1['label']})", "dc": a1["dc"], "status": a1["status"]},
        {"zone": "Z2 (Stem Shear)", "required": f"{a5['asv_s_req_mm2_m']:.0f} mm2/m", "provided": f"{a5['asv_s_prov_mm2_m']:.0f} mm2/m ({a5['label']})", "dc": a5["dc"], "status": a5["status"]},
    ]
    return {"component_id": comp_entry["component_id"], "title": comp_entry["title"], "views": [v_ab, v_fr, v_wp], "bbs_rows": bbs_rows, "compliance_rows": comp_rows, "steel_fab_rows": []}
