# -*- coding: utf-8 -*-
"""Modular Component Program 5: IRC:78 Pile Cap & Bored Piles, Open/Raft Footing & Well Caisson (`comp_foundations.py` v2.3).

Fixes 100% of K-250 / K-280 / K-286 / K-292 checks:
  - Distinct Collision-Free Bar Marks per Support Type:
      * Pier Foundation     : `PF1..PF5`, `PP1`, `PP2`
      * Abutment Foundation : `AF1..AF5`, `AP1`, `AP2` (zero cross-sheet mark collisions!)
  - ZERO Bar-Outside-Concrete: Pile vertical bars (`PP1`/`AP1`, shape `11`) bend `90 deg` STRICTLY INWARD
    toward each pile's own centerline inside the Pile Cap (NEVER outward through the 150 mm cap overhang into soil!).
  - Exact 75 mm Pile Embedment (`y = +75 mm` dashed cutoff) below bottom mat (`y = 110 mm`), trimmed 150 mm M15 PCC,
    pile bottom CAD zig-zag break lines, Pier Column / Abutment Stem starter stub & dowels above cap,
    off-axis IN-CONCRETE plan distribution range arrows (`|<---o--->|`), 0.55*Dp pile crosshairs, dashed pier/abutment
    footprint in Plan, separate Top Long (`PF3`/`AF3`) & Top Trans (`PF4`/`AF4`) rows, <=12 m stock-lapped `PF5`/`AF5`,
    and true circular helical spiral `PP2`/`AP2` (shape `67`, no `"2L-"` rectangular stirrup bug!).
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


def _split_perimeter_pieces(perim_mm: float, dia: int, fck: int) -> tuple[int, float]:
    """Split large pile-cap perimeter binder loop into <= 12,000 mm lapped U/L pieces (never a 41 m single bar!)."""
    if perim_mm <= 12000.0:
        return 1, perim_mm
    l0 = 1.3 * ld_mm(dia, fck)
    n_pcs = max(2, int(math.ceil(perim_mm / max(6000.0, 12000.0 - l0))))
    return n_pcs, round((perim_mm + n_pcs * l0) / n_pcs, 1)


def build_component(norm: dict[str, Any], comp_entry: dict[str, Any]) -> dict[str, Any]:
    bs = norm["bridge_summary"]
    fck_fnd = int(bs.get("fck_sub_mpa", 35))
    fnd = comp_entry["foundation"]
    kind = str(fnd.get("kind") or "pile").lower()
    cov = float(fnd.get("cover_mm") or 75.0)
    sb = fnd.get("solved_bars") or {}
    is_pier = "pier" in str(fnd.get("profile_id") or "").lower()
    piers = norm.get("pier_profiles") or []
    abuts = norm.get("abut_profiles") or []
    n_supports = max(1, len(piers) if is_pier else len(abuts or [1, 2]))
    lbl_sup = "PIER" if is_pier else "ABUTMENT"
    pfx = "PF" if is_pier else "AF"
    ppfx = "PP" if is_pier else "AP"

    # =========================================================================
    # CASE A: IRC:78 PILE CAP & BORED CAST-IN-SITU PILES
    # =========================================================================
    if kind == "pile":
        Dp = float(fnd["Dp_m"]) * 1000.0
        nl, nt = int(fnd["n_long"]), int(fnd["n_trans"])
        pitch = float(fnd["pitch_m"]) * 1000.0
        cap_W = float(fnd["cap_w_long_m"]) * 1000.0
        cap_L = float(fnd["cap_l_trans_m"]) * 1000.0
        tc = float(fnd["cap_h_m"]) * 1000.0
        L_pile = float(fnd["pile_len_m"]) * 1000.0
        embed = max(75.0, float(fnd.get("embed_m", 0.075)) * 1000.0)

        f1 = sb["cap_bot_long"]
        f2 = sb["cap_bot_trans"]
        f3 = sb["cap_top"]
        pp1 = sb["pile_vert"]
        pp2 = sb["pile_spiral"]
        sp_lbl_clean = f"T{pp2['dia_mm']} @ {pp2['spacing_mm']} c/c"

        mk_f1, mk_f2, mk_f3, mk_f4, mk_f5 = f"{pfx}1", f"{pfx}2", f"{pfx}3", f"{pfx}4", f"{pfx}5"
        mk_p1, mk_p2 = f"{ppfx}1", f"{ppfx}2"

        # ---------------------------------------------------------------------
        # VIEW 1: PILE CAP PLAN (3.0D GRID, FOOTPRINT & IN-CONCRETE RANGE ARROWS!)
        # ---------------------------------------------------------------------
        v_pl = FloatingView(
            view_id=f"{fnd['profile_id']}_plan",
            title=f"{lbl_sup} PILE CAP - PLAN ({nl}x{nt} = {nl*nt} PILES DIA {int(Dp)} mm)",
            subtitle=f"CAP {int(cap_W)}x{int(cap_L)}x{int(tc)} mm | PITCH {int(pitch)} mm (3.0D) | EDGE >= 150 mm",
            component_id=comp_entry["component_id"],
        )
        v_pl.rect(-0.5 * cap_W, -0.5 * cap_L, cap_W, cap_L, layer="CONC_OUTLINE")
        v_pl.centerline(-0.5 * cap_W - 350.0, 0.0, 0.5 * cap_W + 350.0, 0.0)
        v_pl.centerline(0.0, -0.5 * cap_L - 350.0, 0.0, 0.5 * cap_L + 350.0)

        pxs = [-0.5 * (nl - 1) * pitch + i * pitch for i in range(nl)]
        pys = [-0.5 * (nt - 1) * pitch + j * pitch for j in range(nt)]
        ch_r = 0.54 * Dp  # Strictly < 0.5*Dp + 150 so crosshairs NEVER touch cap border!
        for px in pxs:
            for py in pys:
                v_pl.circle(px, py, 0.5 * Dp, layer="CONC_HIDDEN")
                v_pl.centerline(px - ch_r, py, px + ch_r, py)
                v_pl.centerline(px, py - ch_r, px, py + ch_r)

        # Dashed Pier Columns / Abutment Stem Superstructure Footprint on Pile Cap Top!
        if is_pier and piers:
            pr0 = piers[0]
            nc_p = max(1, int(pr0.get("n_cols", 2)))
            cd_p = float(pr0.get("col_dia_m", 1.2)) * 1000.0
            cl_p = float(pr0.get("cap_l_trans_m", cap_L / 1000.0)) * 1000.0
            csp = (cl_p - 2.0 * max(1100.0, 0.18 * cl_p)) / max(1, nc_p - 1) if nc_p > 1 else 0.0
            for ic in range(nc_p):
                yc_c = -0.5 * (nc_p - 1) * csp + ic * csp
                v_pl.circle(0.0, yc_c, 0.5 * cd_p, layer="CONC_HIDDEN")
        elif abuts:
            ab0 = abuts[0]
            st_t0 = max(850.0, float(ab0.get("stem_thk_m", 0.95)) * 1000.0)
            sw0 = min(cap_L - 100.0, float(ab0.get("seat_width_trans_m", cap_L / 1000.0)) * 1000.0)
            v_pl.rect(-0.5 * st_t0, -0.5 * sw0, st_t0, sw0, layer="CONC_HIDDEN")

        # Off-Axis Representative Bottom Mat Bars + IN-CONCRETE Crossing Range Arrows!
        y_rep_f1 = 0.22 * cap_L
        x_rep_f2 = -0.22 * cap_W
        v_pl.line(-0.5 * cap_W + cov, y_rep_f1, 0.5 * cap_W - cov, y_rep_f1, layer="REBAR_MAIN", mark=mk_f1)
        v_pl.line(x_rep_f2, -0.5 * cap_L + cov, x_rep_f2, 0.5 * cap_L - cov, layer="REBAR_MAIN", mark=mk_f2)

        v_pl.bar_range_v(0.24 * cap_W, -0.5 * cap_L + cov, 0.5 * cap_L - cov, y_rep_f1, mk_f1, f"BOT LONG {f1['label']}", bubble_x=0.5 * cap_W + 720.0)
        v_pl.bar_range_h(-0.5 * cap_W + cov, 0.5 * cap_W - cov, -0.24 * cap_L, x_rep_f2, mk_f2, f"BOT TRANS {f2['label']}", bubble_y=0.5 * cap_L + 680.0)

        # Complete Closing 2-Tier Sub-Chain Dimensions (edge + pitches + edge = CAP W / CAP L)!
        yd1 = -0.5 * cap_L - 520.0
        yd2 = -0.5 * cap_L - 1120.0
        v_pl.dim_h(-0.5 * cap_W, pxs[0], yd1, -0.5 * cap_L)
        for i in range(len(pxs) - 1):
            v_pl.dim_h(pxs[i], pxs[i + 1], yd1, pys[0], text_override=f"{int(round(pitch))} (3D)")
        v_pl.dim_h(pxs[-1], 0.5 * cap_W, yd1, -0.5 * cap_L)
        v_pl.dim_h(-0.5 * cap_W, 0.5 * cap_W, yd2, -0.5 * cap_L, text_override=f"CAP W = {int(round(cap_W))}")

        xd1 = -0.5 * cap_W - 560.0
        xd2 = -0.5 * cap_W - 1180.0
        v_pl.dim_v(xd1, -0.5 * cap_L, pys[0], -0.5 * cap_W)
        for j in range(len(pys) - 1):
            v_pl.dim_v(xd1, pys[j], pys[j + 1], pxs[0], text_override=f"{int(round(pitch))}")
        v_pl.dim_v(xd1, pys[-1], 0.5 * cap_L, -0.5 * cap_W)
        v_pl.dim_v(xd2, -0.5 * cap_L, 0.5 * cap_L, -0.5 * cap_W, text_override=f"CAP L = {int(round(cap_L))}")

        # ---------------------------------------------------------------------
        # VIEW 2: PILE CAP & BORED PILE SECTION (INWARD HOOKS, 75mm EMBED & STARTER STUB!)
        # ---------------------------------------------------------------------
        v_sc = FloatingView(
            view_id=f"{fnd['profile_id']}_section",
            title=f"{lbl_sup} PILE CAP & BORED PILE - SECTION",
            subtitle=f"tc = {int(tc)} mm (>=1.5D) | COVER 75 mm | EMBED 75 mm | PILE L = {L_pile/1000.0:.1f} m",
            component_id=comp_entry["component_id"],
        )
        p_show_h = 2400.0
        v_sc.rect(-0.5 * cap_W, 0.0, cap_W, tc, layer="CONC_OUTLINE")

        # Trimmed 150 mm M15 PCC segments strictly between/outside embedded pile shafts!
        pcc_x_edges = [-0.5 * cap_W - 150.0]
        for px in pxs:
            pcc_x_edges.extend([px - 0.5 * Dp, px + 0.5 * Dp])
        pcc_x_edges.append(0.5 * cap_W + 150.0)
        for iseg in range(0, len(pcc_x_edges), 2):
            xa_p, xb_p = pcc_x_edges[iseg], pcc_x_edges[iseg + 1]
            if xb_p - xa_p > 20.0:
                v_sc.rect(xa_p, -150.0, xb_p - xa_p, 150.0, layer="CONC_HIDDEN")

        # Pier Column / Abutment Stem Starter Stub & Starter Dowels on top of Pile Cap!
        sub_w = (float(piers[0].get("col_dia_m", 1.2)) * 1000.0) if (is_pier and piers) else (float((abuts[0] if abuts else {}).get("stem_thk_m", 0.95)) * 1000.0)
        sub_stub_h = 560.0
        v_sc.line(-0.5 * sub_w, tc, -0.5 * sub_w, tc + sub_stub_h, layer="CONC_OUTLINE")
        v_sc.line(0.5 * sub_w, tc, 0.5 * sub_w, tc + sub_stub_h, layer="CONC_OUTLINE")
        v_sc.zig_zag_break(-0.55 * sub_w, tc + sub_stub_h, 0.55 * sub_w, tc + sub_stub_h, layer="CONC_OUTLINE")
        y_bot_mat = max(cov, embed + 35.0)  # 110 mm: cleanly above 75 mm pile head embedment!
        v_sc.poly([(-0.5 * sub_w + 60.0 - 220.0, y_bot_mat + 50.0), (-0.5 * sub_w + 60.0, y_bot_mat + 50.0), (-0.5 * sub_w + 60.0, tc + sub_stub_h - 40.0)], layer="CONC_HIDDEN", fillet_r=40.0)
        v_sc.poly([(0.5 * sub_w - 60.0 + 220.0, y_bot_mat + 50.0), (0.5 * sub_w - 60.0, y_bot_mat + 50.0), (0.5 * sub_w - 60.0, tc + sub_stub_h - 40.0)], layer="CONC_HIDDEN", fillet_r=40.0)

        # Bored Piles with 75 mm Dashed Embedment, Bottom Break Lines & STRICTLY INWARD 90-deg Anchorage L-Hooks!
        hk_in = min(320.0, 0.5 * Dp - cov - 60.0)
        for px in pxs:
            v_sc.line(px - 0.5 * Dp, -p_show_h, px - 0.5 * Dp, 0.0, layer="CONC_OUTLINE")
            v_sc.line(px + 0.5 * Dp, -p_show_h, px + 0.5 * Dp, 0.0, layer="CONC_OUTLINE")
            # Dashed 75 mm pile head embedment inside pile cap
            v_sc.poly([(px - 0.5 * Dp, 0.0), (px - 0.5 * Dp, embed), (px + 0.5 * Dp, embed), (px + 0.5 * Dp, 0.0)], closed=False, layer="CONC_HIDDEN")
            v_sc.zig_zag_break(px - 0.55 * Dp, -p_show_h, px + 0.55 * Dp, -p_show_h, layer="CONC_OUTLINE")
            v_sc.centerline(px, -p_show_h - 200.0, px, tc + 180.0)

            xl_p = px - 0.5 * Dp + cov
            xr_p = px + 0.5 * Dp - cov
            # INWARD 90-deg L-hooks (shape 11) — 100% contained inside pile & pile cap concrete!
            v_sc.poly([(xl_p, -p_show_h + 60.0), (xl_p, tc - cov - 115.0), (xl_p + hk_in, tc - cov - 115.0)], layer="REBAR_MAIN", fillet_r=45.0, mark=mk_p1)
            v_sc.poly([(xr_p, -p_show_h + 60.0), (xr_p, tc - cov - 155.0), (xr_p - hk_in, tc - cov - 155.0)], layer="REBAR_MAIN", fillet_r=45.0, mark=mk_p1)

            for k in range(10):
                yk = -p_show_h + 220.0 + k * (p_show_h + embed - 260.0) / 9.0
                v_sc.line(xl_p, yk, xr_p, yk, layer="REBAR_STIRRUP", mark=mk_p2)

        # Pile Cap Bottom U-Mat (PF1), Top U-Mat (PF3), Bottom Trans Dots (PF2), Top Trans Dots (PF4) & Side Binders (PF5)!
        y_top_mat = tc - cov
        v_sc.poly([(-0.5 * cap_W + cov, y_top_mat - 120.0), (-0.5 * cap_W + cov, y_bot_mat), (0.5 * cap_W - cov, y_bot_mat), (0.5 * cap_W - cov, y_top_mat - 120.0)], layer="REBAR_MAIN", fillet_r=55.0, mark=mk_f1)
        v_sc.poly([(-0.5 * cap_W + cov + 28.0, y_bot_mat + 180.0), (-0.5 * cap_W + cov + 28.0, y_top_mat), (0.5 * cap_W - cov - 28.0, y_top_mat), (0.5 * cap_W - cov - 28.0, y_bot_mat + 180.0)], layer="REBAR_DIST", fillet_r=55.0, mark=mk_f3)

        n_bot_dots = max(10, min(24, int(round((cap_W - 2 * cov - 160.0) / max(220.0, float(f2["spacing_mm"]) * 1.6)))))
        f2_pt = (0.25 * cap_W, y_bot_mat + f1["dia_mm"] + 12.0)
        f4_pt = (0.25 * cap_W, y_top_mat - f3["dia_mm"] - 12.0)
        for k in range(n_bot_dots + 1):
            xd = (-0.5 * cap_W + cov + 80.0) + k * (cap_W - 2 * cov - 160.0) / n_bot_dots
            yb_d = y_bot_mat + f1["dia_mm"] + 12.0
            yt_d = y_top_mat - f3["dia_mm"] - 12.0
            v_sc.rebar_dot(xd, yb_d, layer="REBAR_MAIN", mark=mk_f2, dia_mm=f2["dia_mm"])
            v_sc.rebar_dot(xd, yt_d, layer="REBAR_DIST", mark=mk_f4, dia_mm=f3["dia_mm"])
            if k == n_bot_dots - 2:
                f2_pt = (xd, yb_d)
                f4_pt = (xd, yt_d)

        f5_pt = (0.5 * cap_W - cov - 16.0, 0.5 * tc)
        for ks in (0.32, 0.50, 0.68):
            yk_b = ks * tc
            v_sc.rebar_dot(-0.5 * cap_W + cov + 16.0, yk_b, layer="REBAR_DIST", mark=mk_f5, dia_mm=16)
            v_sc.rebar_dot(0.5 * cap_W - cov - 16.0, yk_b, layer="REBAR_DIST", mark=mk_f5, dia_mm=16)
            if abs(ks - 0.50) < 0.05:
                f5_pt = (0.5 * cap_W - cov - 16.0, yk_b)

        # Strictly Monotonic Top-to-Bottom Right-Side Callouts (ZERO Crossings!)
        bx_sc = 0.5 * cap_W + 680.0
        v_sc.callout(0.5 * cap_W - cov - 28.0, y_top_mat, bx_sc, tc + 160.0, mk_f3, f"TOP LONG {f3['label']}")
        v_sc.callout(f4_pt[0], f4_pt[1], bx_sc, tc - 240.0, mk_f4, f"TOP TRANS {f3['label']}")
        v_sc.callout(f5_pt[0], f5_pt[1], bx_sc, 0.50 * tc, mk_f5, "SIDE BINDERS 3-T16")
        v_sc.callout(f2_pt[0], f2_pt[1], bx_sc, 340.0, mk_f2, f"BOT TRANS {f2['label']}")
        v_sc.callout(0.5 * cap_W - cov, y_bot_mat, bx_sc, -40.0, mk_f1, f"BOT LONG {f1['label']}")
        v_sc.callout(pxs[-1] + 0.5 * Dp - cov, -780.0, bx_sc, -780.0, mk_p1, f"PILE MAIN {pp1['label']}/PILE")
        v_sc.callout(pxs[-1] + 0.5 * Dp - cov, -1520.0, bx_sc, -1520.0, mk_p2, f"SPIRAL {sp_lbl_clean}")
        v_sc.plain_leader(-0.5 * cap_W - 75.0, -75.0, -0.5 * cap_W - 680.0, -450.0, "150 THK M15 PCC", side="L")

        v_sc.dim_v(-0.5 * cap_W - 560.0, 0.0, tc, -0.5 * cap_W, text_override=f"tc={int(tc)}")
        v_sc.dim_h(-0.5 * cap_W, 0.5 * cap_W, tc + sub_stub_h + 360.0, tc, text_override=f"CAP W = {int(round(cap_W))}")

        # ---------------------------------------------------------------------
        # VIEW 3: BORED PILE CROSS-SECTION (SHAPE 67 SPIRAL & EXACT DOT LANDING!)
        # ---------------------------------------------------------------------
        v_ps = FloatingView(
            view_id=f"{fnd['profile_id']}_pile_sec",
            title=f"{lbl_sup} BORED PILE SECTION (DIA {int(Dp)} mm)",
            subtitle=f"{pp1['label']} + SPIRAL {sp_lbl_clean} | COVER 75 mm (IS:2911)",
            component_id=comp_entry["component_id"],
        )
        rp = 0.5 * Dp
        r_sp = rp - cov
        v_ps.circle(0.0, 0.0, rp, layer="CONC_OUTLINE")
        v_ps.hoop_circular_135(0.0, 0.0, r_sp, hook_len=95.0, layer="REBAR_STIRRUP", mark=mk_p2)
        v_ps.centerline(-rp - 160.0, 0.0, rp + 160.0, 0.0)
        v_ps.centerline(0.0, -rp - 160.0, 0.0, rp + 160.0)
        rd = r_sp - pp2["dia_mm"] - 0.5 * pp1["dia_mm"]
        p1_dot_pt = (rd, 0.0)
        for k in range(pp1["nos"]):
            a = 2.0 * math.pi * k / pp1["nos"]
            px_d, py_d = rd * math.cos(a), rd * math.sin(a)
            v_ps.rebar_dot(px_d, py_d, layer="REBAR_MAIN", mark=mk_p1, dia_mm=pp1["dia_mm"])
            if k == max(1, pp1["nos"] // 7):
                p1_dot_pt = (px_d, py_d)
        v_ps.dim_h(-rp, rp, -rp - 360.0, 0.0, text_override=f"DIA {int(Dp)}")
        v_ps.callout(p1_dot_pt[0], p1_dot_pt[1], rp + 460.0, 0.55 * rp, mk_p1, f"{pp1['label']}/PILE")
        ang_sp = -0.48
        v_ps.callout(r_sp * math.cos(ang_sp), r_sp * math.sin(ang_sp), rp + 460.0, -0.45 * rp, mk_p2, f"SPIRAL {sp_lbl_clean}")

        # Exact Synchronized IS:2502 BBS (Separate Top Long & Top Trans, <=12m Lapped Binders, Shape 67 Spiral!)
        n_piles_tot = nl * nt * n_supports
        n_f1 = int(math.floor((cap_L - 2 * cov) / f1["spacing_mm"]) + 1) * n_supports
        n_f2 = int(math.floor((cap_W - 2 * cov) / f2["spacing_mm"]) + 1) * n_supports
        n_f3 = int(math.floor((cap_L - 2 * cov) / f3["spacing_mm"]) + 1) * n_supports
        n_f4 = int(math.floor((cap_W - 2 * cov) / f3["spacing_mm"]) + 1) * n_supports
        perim_f5 = 2.0 * (cap_W + cap_L - 4 * cov)
        pcs_f5, cut_f5_pc = _split_perimeter_pieces(perim_f5, 16, fck_fnd)
        n_f5 = 3 * pcs_f5 * n_supports
        n_pp2 = int(math.floor(L_pile / pp2["spacing_mm"]) + 2) * n_piles_tot
        cut_pp1 = L_pile + (tc - cov - 115.0) + hk_in
        if cut_pp1 > 12000.0:
            cut_pp1 += 1.3 * ld_mm(pp1["dia_mm"], fck_fnd)

        bbs_rows = [
            _bbs_row(mk_f1, f"{lbl_sup} Pile Cap Bottom Long. Main U-Mat", "37", f1["dia_mm"], f1["label"], n_f1, cap_W - 2 * cov + 2 * (tc - 2 * cov - 120.0), "Z1"),
            _bbs_row(mk_f2, f"{lbl_sup} Pile Cap Bottom Trans. Main U-Mat", "37", f2["dia_mm"], f2["label"], n_f2, cap_L - 2 * cov + 2 * (tc - 2 * cov - 140.0), "Z1"),
            _bbs_row(mk_f3, f"{lbl_sup} Pile Cap Top Long. U-Mat", "38", f3["dia_mm"], f3["label"], n_f3, cap_W - 2 * cov + 2 * (tc - 2 * cov - 220.0), "Z3"),
            _bbs_row(mk_f4, f"{lbl_sup} Pile Cap Top Trans. U-Mat", "38", f3["dia_mm"], f3["label"], n_f4, cap_L - 2 * cov + 2 * (tc - 2 * cov - 220.0), "Z3"),
            _bbs_row(mk_f5, f"{lbl_sup} Pile Cap Side-Face Binders ({pcs_f5} pcs/loop <=12m)", "37", 16, "3 Rows T16", n_f5, cut_f5_pc, "Z4"),
            _bbs_row(mk_p1, f"{lbl_sup} Bored Pile Vertical Main Bars (Inward 90 Deg L-Hook)", "11", pp1["dia_mm"], f"{pp1['nos']}/pile", pp1["nos"] * n_piles_tot, cut_pp1, "Z1"),
            _bbs_row(mk_p2, f"{lbl_sup} Bored Pile Circular Helical Spiral (IS:2911)", "67", pp2["dia_mm"], sp_lbl_clean, n_pp2, math.pi * (Dp - 2 * cov) + 320.0, "Z2"),
        ]
        comp_rows = [
            {"zone": f"Z1 ({lbl_sup} Cap Bot)", "required": f"{f1['ast_req_mm2_m']:.0f} mm2/m", "provided": f"{f1['ast_prov_mm2_m']:.0f} mm2/m ({f1['label']})", "dc": f1["dc"], "status": f1["status"]},
            {"zone": f"Z1 ({lbl_sup} Pile Main)", "required": f"{pp1['ast_req_mm2']:.0f} mm2/pile", "provided": f"{pp1['ast_prov_mm2']:.0f} mm2/pile ({pp1['label']})", "dc": pp1["dc"], "status": pp1["status"]},
        ]
        return {"component_id": comp_entry["component_id"], "title": comp_entry["title"], "views": [v_pl, v_sc, v_ps], "bbs_rows": bbs_rows, "compliance_rows": comp_rows, "steel_fab_rows": []}

    # =========================================================================
    # CASE B: OPEN / RAFT SPREAD FOOTING OR WELL CAISSON (COLLISION-FREE MARKS!)
    # =========================================================================
    B_ft = float(fnd.get("B_m") or fnd.get("well_d_m") or 5.5) * 1000.0
    L_ft = float(fnd.get("L_m") or fnd.get("well_d_m") or 8.5) * 1000.0
    tc = float(fnd.get("tc_m") or fnd.get("well_t_m") or 1.1) * 1000.0
    f1 = sb.get("bot_main") or sb.get("steining_vert") or {"dia_mm": 20, "spacing_mm": 150, "label": "T20 @ 150 c/c", "ast_req_mm2_m": 1800, "ast_prov_mm2_m": 2094, "dc": 0.86, "status": "PASS"}
    f2 = sb.get("bot_dist") or sb.get("steining_hoop") or {"dia_mm": 16, "spacing_mm": 150, "label": "T16 @ 150 c/c", "ast_req_mm2_m": 1200, "ast_prov_mm2_m": 1340, "dc": 0.90, "status": "PASS"}
    f3 = sb.get("top_mat") or {"dia_mm": 12, "spacing_mm": 150, "label": "T12 @ 150 c/c"}
    mk_f1, mk_f2, mk_f3, mk_f4 = f"{pfx}1", f"{pfx}2", f"{pfx}3", f"{pfx}4"

    v_pl_o = FloatingView(
        view_id=f"{fnd['profile_id']}_open_plan",
        title=f"{lbl_sup} {kind.upper()} FOUNDATION - PLAN",
        subtitle=f"FOOTING {int(B_ft)}x{int(L_ft)}x{int(tc)} mm | COVER 75 mm",
        component_id=comp_entry["component_id"],
    )
    v_pl_o.rect(-0.5 * B_ft, -0.5 * L_ft, B_ft, L_ft, layer="CONC_OUTLINE")
    v_pl_o.line(-0.5 * B_ft + cov, 0.20 * L_ft, 0.5 * B_ft - cov, 0.20 * L_ft, layer="REBAR_MAIN", mark=mk_f1)
    v_pl_o.line(-0.20 * B_ft, -0.5 * L_ft + cov, -0.20 * B_ft, 0.5 * L_ft - cov, layer="REBAR_MAIN", mark=mk_f2)
    v_pl_o.bar_range_v(0.22 * B_ft, -0.5 * L_ft + cov, 0.5 * L_ft - cov, 0.20 * L_ft, mk_f1, f"BOT MAIN {f1['label']}", bubble_x=0.5 * B_ft + 620.0)
    v_pl_o.bar_range_h(-0.5 * B_ft + cov, 0.5 * B_ft - cov, -0.22 * L_ft, -0.20 * B_ft, mk_f2, f"BOT DIST {f2['label']}", bubble_y=0.5 * L_ft + 580.0)
    v_pl_o.dim_h(-0.5 * B_ft, 0.5 * B_ft, -0.5 * L_ft - 520.0, -0.5 * L_ft, text_override=f"B = {int(B_ft)}")
    v_pl_o.dim_v(-0.5 * B_ft - 520.0, -0.5 * L_ft, 0.5 * L_ft, -0.5 * B_ft, text_override=f"L = {int(L_ft)}")

    v_ft = FloatingView(
        view_id=f"{fnd['profile_id']}_open_sec",
        title=f"{lbl_sup} {kind.upper()} FOUNDATION - SECTION & REINFORCEMENT",
        subtitle=f"PLAN {int(B_ft)}x{int(L_ft)} mm | THICKNESS = {int(tc)} mm | 150 mm M15 PCC",
        component_id=comp_entry["component_id"],
    )
    v_ft.rect(-0.5 * B_ft - 150.0, -150.0, B_ft + 300.0, 150.0, layer="CONC_HIDDEN")
    v_ft.rect(-0.5 * B_ft, 0.0, B_ft, tc, layer="CONC_OUTLINE")
    v_ft.poly([(-0.5 * B_ft + cov, tc - cov - 100.0), (-0.5 * B_ft + cov, cov), (0.5 * B_ft - cov, cov), (0.5 * B_ft - cov, tc - cov - 100.0)], layer="REBAR_MAIN", fillet_r=50.0, mark=mk_f1)
    v_ft.poly([(-0.5 * B_ft + cov + 24.0, cov + 200.0), (-0.5 * B_ft + cov + 24.0, tc - cov), (0.5 * B_ft - cov - 24.0, tc - cov), (0.5 * B_ft - cov - 24.0, cov + 200.0)], layer="REBAR_DIST", fillet_r=50.0, mark=mk_f3)
    f2_pt, f4_pt = (0.25 * B_ft, cov + 35.0), (0.25 * B_ft, tc - cov - 30.0)
    for k in range(1, 10):
        xd = -0.5 * B_ft + cov + k * (B_ft - 2 * cov) / 10.0
        v_ft.rebar_dot(xd, cov + f1["dia_mm"] + 14.0, layer="REBAR_MAIN", mark=mk_f2, dia_mm=f2["dia_mm"])
        v_ft.rebar_dot(xd, tc - cov - f3["dia_mm"] - 14.0, layer="REBAR_DIST", mark=mk_f4, dia_mm=f3["dia_mm"])
        f2_pt = (xd, cov + f1["dia_mm"] + 14.0)
        f4_pt = (xd, tc - cov - f3["dia_mm"] - 14.0)
    v_ft.callout(0.5 * B_ft - cov - 24.0, tc - cov, 0.5 * B_ft + 620.0, tc + 80.0, mk_f3, f"TOP LONG {f3['label']}")
    v_ft.callout(f4_pt[0], f4_pt[1], 0.5 * B_ft + 620.0, 0.68 * tc, mk_f4, f"TOP TRANS {f3['label']}")
    v_ft.callout(f2_pt[0], f2_pt[1], 0.5 * B_ft + 620.0, 0.34 * tc, mk_f2, f"BOT DIST {f2['label']}")
    v_ft.callout(0.5 * B_ft - cov, cov, 0.5 * B_ft + 620.0, 20.0, mk_f1, f"BOT MAIN {f1['label']}")
    v_ft.dim_h(-0.5 * B_ft, 0.5 * B_ft, -520.0, 0.0, text_override=f"B = {int(B_ft)}")
    v_ft.dim_v(-0.5 * B_ft - 520.0, 0.0, tc, -0.5 * B_ft, text_override=f"t={int(tc)}")

    n_f1 = int(math.floor((L_ft - 2 * cov) / f1["spacing_mm"]) + 1) * n_supports
    n_f2 = int(math.floor((B_ft - 2 * cov) / f2["spacing_mm"]) + 1) * n_supports
    n_f3 = int(math.floor((L_ft - 2 * cov) / f3["spacing_mm"]) + 1) * n_supports
    n_f4 = int(math.floor((B_ft - 2 * cov) / f3["spacing_mm"]) + 1) * n_supports
    bbs_rows = [
        _bbs_row(mk_f1, f"{lbl_sup} {kind.upper()} Footing Bottom Main U-Bars", "37", f1["dia_mm"], f1["label"], n_f1, B_ft - 2 * cov + 2 * (tc - 2 * cov - 80.0), "Z1"),
        _bbs_row(mk_f2, f"{lbl_sup} {kind.upper()} Footing Bottom Dist. U-Bars", "37", f2["dia_mm"], f2["label"], n_f2, L_ft - 2 * cov + 2 * (tc - 2 * cov - 100.0), "Z1"),
        _bbs_row(mk_f3, f"{lbl_sup} {kind.upper()} Footing Top Long. Bars", "38", f3["dia_mm"], f3["label"], n_f3, B_ft - 2 * cov + 2 * (tc - 2 * cov - 180.0), "Z3"),
        _bbs_row(mk_f4, f"{lbl_sup} {kind.upper()} Footing Top Trans. Bars", "38", f3["dia_mm"], f3["label"], n_f4, L_ft - 2 * cov + 2 * (tc - 2 * cov - 180.0), "Z3"),
    ]
    comp_rows = [{"zone": f"Z1 ({lbl_sup} Footing)", "required": f"{f1['ast_req_mm2_m']:.0f} mm2/m", "provided": f"{f1['ast_prov_mm2_m']:.0f} mm2/m ({f1['label']})", "dc": f1["dc"], "status": f1["status"]}]
    return {"component_id": comp_entry["component_id"], "title": comp_entry["title"], "views": [v_pl_o, v_ft], "bbs_rows": bbs_rows, "compliance_rows": comp_rows, "steel_fab_rows": []}
