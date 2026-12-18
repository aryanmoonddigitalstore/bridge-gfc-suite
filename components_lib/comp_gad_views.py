# -*- coding: utf-8 -*-
"""Modular Component Program 1: Universal Multi-Span & Mixed-Type Bridge GAD (`comp_gad_views.py` v2.3).

Generates floating 1:1 mm views (NOT fixed to a sheet — K-286 / K-292 verified):
  1. `gad_elevation`     : Full multi-span / mixed-type Elevation with per-support river-bed & 3D scour profile,
                           concentric abutments (e = 0) with dirt wall + 50mm expansion joint + 320x300 approach
                           corbel + flush 3500x300 approach slab + 150mm M15 PCC + closed 600mm filter media,
                           flush bearings (BEARING layer) & pedestals, non-overlapping pier shafts & caps,
                           per-support pile toes, A1/P1..Pn/A2 grid bubbles above top dim tier, and V.C. clearance.
  2. `gad_split_plan`    : True double-line Split Plan along Bridge C/L (Upper half = Top Carriageway, Crash Barriers,
                           2.5% Camber drainage, Expansion Joints, Approach Slab & Return Wing Walls; Lower half =
                           Sectional Plan with double-line girders, diaphragms, bearings, pier shafts/caps,
                           abutments & dashed foundation/pile footprints — zero text slicing!).
  3. `gad_detail_b_pier` : Submission-grade enlarged `DETAIL - 'B'` at Interior / Stepped Transition Pier Cap,
                           twin M40 pedestals (clear gap >= 200mm), twin bearings (BEARING layer), seismic stoppers,
                           girder ends + deck + expansion joint above, and shaft zig-zag break-line below.
"""
from __future__ import annotations

import math
from typing import Any

from components_lib.cad_primitives import FloatingView


def _f(v: Any, d: float = 0.0) -> float:
    try:
        if v is None or v == "" or str(v).strip() in ("—", "-", "N/A"):
            return d
        return float(v)
    except Exception:
        return d


def _has_num(v: Any) -> bool:
    try:
        if v is None or v == "" or str(v).strip() in ("—", "-", "N/A"):
            return False
        float(v)
        return True
    except Exception:
        return False


def build_component(norm: dict[str, Any], comp_entry: dict[str, Any]) -> dict[str, Any]:
    bs = norm["bridge_summary"]
    spans = norm["spans"]
    lvls = list(norm.get("vertical_levels_matrix") or [])
    piers = list(norm.get("pier_profiles") or [])
    abuts = list(norm.get("abut_profiles") or [])
    fnds = list(norm.get("foundations") or [])
    brg = dict(norm.get("bearings_spec") or {})

    W_mm = _f(bs.get("overall_width_m"), 8.5) * 1000.0
    cw_mm = _f(bs.get("carriageway_m"), 7.5) * 1000.0
    cb_w = _f(bs.get("crash_barrier_w_m"), 0.50) * 1000.0
    cb_h = _f(bs.get("crash_barrier_h_m"), 1.075) * 1000.0
    wc_mm = _f(bs.get("wearing_coat_m"), 0.065) * 1000.0
    ej_mm = max(40.0, _f(brg.get("ej_gap_m"), 0.05) * 1000.0)
    ped_l_def = max(750.0, _f(brg.get("ped_l_m"), 0.85) * 1000.0)
    ped_w_def = max(800.0, _f(brg.get("ped_w_m"), 0.90) * 1000.0)
    ped_h_def = max(200.0, _f(brg.get("ped_h_m"), 0.25) * 1000.0)
    brg_l_def = max(400.0, _f(brg.get("brg_l_m"), 0.45) * 1000.0)
    brg_w_def = max(450.0, _f(brg.get("brg_w_m"), 0.50) * 1000.0)
    tot_L_mm = sum(_f(s["L_c2c_m"], 20.0) * 1000.0 for s in spans)

    # Support X stations: [(x_mm, label), ...]
    sup_xs: list[tuple[float, str]] = [(0.0, "A1")]
    xc_tmp = 0.0
    for idx, sp in enumerate(spans):
        xc_tmp += _f(sp["L_c2c_m"], 20.0) * 1000.0
        sup_xs.append((xc_tmp, f"P{idx + 1}" if idx < len(spans) - 1 else "A2"))
    n_sup = len(sup_xs)

    # Per-support RL extraction (never flatten all supports to lvls[0]!)
    def _lvl_for(s_idx: int, s_lbl: str) -> dict[str, Any]:
        for r in lvls:
            st = str(r.get("support") or "").upper()
            if st.startswith(s_lbl.upper()):
                return r
        if s_idx < len(lvls):
            return lvls[s_idx]
        return lvls[-1] if lvls else {}

    sup_lvls = [_lvl_for(i, lbl) for i, (_, lbl) in enumerate(sup_xs)]
    frl_vals = [_f(r.get("frl_m"), 109.5) for r in sup_lvls] if sup_lvls else [109.5] * n_sup
    frl_m = frl_vals[0]

    hfl_candidates = [_f(r.get("hfl_rl_m")) for r in sup_lvls if _has_num(r.get("hfl_rl_m"))]
    scour_candidates = [_f(r.get("scour_rl_m")) for r in sup_lvls if _has_num(r.get("scour_rl_m"))]
    max_D_m = max((_f(s.get("D_total_m"), 1.5) for s in spans), default=1.5)

    gl_vals: list[float] = []
    for i, r in enumerate(sup_lvls):
        default_gl = (frl_m - max_D_m - 2.2) if i in (0, n_sup - 1) else (frl_m - max_D_m - 5.2)
        gl_vals.append(_f(r.get("gl_m"), default_gl))

    hfl_m: float | None = max(hfl_candidates) if hfl_candidates else None
    # Guard against flat bank GL burying HFL underground at interior piers
    if hfl_m is not None and n_sup >= 3:
        for i in range(1, n_sup - 1):
            if gl_vals[i] >= hfl_m - 0.40:
                gl_vals[i] = hfl_m - 2.40

    toe_vals: list[float] = []
    for i, r in enumerate(sup_lvls):
        is_ab = i in (0, n_sup - 1)
        f_match = next((f for f in fnds if f["profile_id"] == ("abutment_foundation" if is_ab else "pier_foundation")), None)
        d_fnd = (_f(f_match.get("pile_len_m"), 15.0) + _f(f_match.get("cap_h_m"), 1.8) + 1.2) if (f_match and f_match.get("kind") == "pile") else 3.2
        toe_vals.append(_f(r.get("founding_toe_rl_m"), gl_vals[i] - d_fnd))

    scour_m: float | None = min(scour_candidates) if scour_candidates else None
    if scour_m is not None and scour_m >= min(gl_vals) - 0.15:
        scour_m = min(gl_vals) - 1.80

    # Unified RL -> 1:1 mm Y coordinate helper (datum at min GL so river bed sits near y = 0)
    rl_datum_m = min(gl_vals)

    def _y_rl(rl_val_m: float) -> float:
        return (rl_val_m - rl_datum_m) * 1000.0

    y_frl = _y_rl(frl_m)
    y_hfl = _y_rl(hfl_m) if hfl_m is not None else None
    y_scour = _y_rl(scour_m) if scour_m is not None else None
    y_min_toe = min(_y_rl(t) for t in toe_vals)

    # =========================================================================
    # VIEW 1: LONGITUDINAL ELEVATION (1:1 mm)
    # =========================================================================
    v_el = FloatingView(
        view_id="gad_elevation",
        title="LONGITUDINAL ELEVATION",
        subtitle=f"{bs.get('bridge_type', 'BRIDGE')} | {len(spans)} SPAN(S) | TOTAL L = {tot_L_mm/1000.0:.2f} m",
        component_id=comp_entry["component_id"],
    )

    # 1A. True Multi-Point Natural Ground / River Bed Profile & 3D Scour Envelope (ZERO stone pitching!)
    y_bank_L = _y_rl(max(gl_vals[0], frl_m - 1.35))
    y_bank_R = _y_rl(max(gl_vals[-1], frl_m - 1.35))
    bed_pts: list[tuple[float, float]] = [(-5200.0, y_bank_L), (-1400.0, y_bank_L)]
    for i, (sx, _) in enumerate(sup_xs):
        bed_pts.append((sx, _y_rl(gl_vals[i])))
    bed_pts.extend([(tot_L_mm + 1400.0, y_bank_R), (tot_L_mm + 5200.0, y_bank_R)])
    v_el.poly(bed_pts, closed=False, layer="CONC_HIDDEN")

    # Left RL Datum Rail (placed well left of bank/approach & pile cap so flags never collide!)
    x_rl_rail = -9200.0
    min_soff_y = min(y_frl - _f(sp["D_total_m"], 1.5) * 1000.0 for sp in spans)
    rl_items: list[tuple[float, str, float]] = [
        (y_frl, "FRL", frl_m),
        (min_soff_y, "SOFFIT", rl_datum_m + min_soff_y / 1000.0),
    ]
    if y_hfl is not None and hfl_m is not None:
        x_hfl_l = 450.0 if y_hfl < y_bank_L else -3800.0
        x_hfl_r = (tot_L_mm - 450.0) if y_hfl < y_bank_R else (tot_L_mm + 3800.0)
        v_el.line(x_hfl_l, y_hfl, x_hfl_r, y_hfl, layer="WATER_LEVEL")
        v_el.text(0.5 * tot_L_mm, y_hfl + 220.0, f"H.F.L. RL {hfl_m:.3f} m", paper_h=1.9, layer="WATER_LEVEL", align="BC")
        rl_items.append((y_hfl, "HFL", hfl_m))
    rl_items.append((_y_rl(min(gl_vals)), "BED/GL", min(gl_vals)))
    if y_scour is not None and scour_m is not None:
        sc_pts = [
            (sup_xs[0][0] + 1200.0, _y_rl(gl_vals[0])),
            (sup_xs[1][0] if n_sup > 2 else 0.35 * tot_L_mm, y_scour),
            (sup_xs[-2][0] if n_sup > 2 else 0.65 * tot_L_mm, y_scour),
            (sup_xs[-1][0] - 1200.0, _y_rl(gl_vals[-1])),
        ]
        v_el.poly(sc_pts, closed=False, layer="WATER_LEVEL")
        v_el.text(0.5 * tot_L_mm, y_scour + 220.0, f"MAX SCOUR RL {scour_m:.3f} m", paper_h=1.8, layer="WATER_LEVEL", align="BC")
        rl_items.append((y_scour, "SCOUR", scour_m))
    rl_items.append((y_min_toe, "FND TOE", min(toe_vals)))

    last_rl_y = 1e18
    for ry, rlbl, rval in sorted(rl_items, key=lambda t: -t[0]):
        draw_y = min(ry, last_rl_y - 1050.0) if last_rl_y < 1e17 else ry
        v_el.rl_tick(x_rl_rail, draw_y, rlbl, f"{rval:.3f}", side="L")
        last_rl_y = draw_y

    # 1B. Draw Every Span Superstructure + Deck + Crash Barrier + Overhead Truss/Arch
    x_cur = 0.0
    for idx, sp in enumerate(spans):
        Ls = _f(sp["L_c2c_m"], 20.0) * 1000.0
        Ds = _f(sp["D_total_m"], 1.55) * 1000.0
        ds = _f(sp["ds_m"], 0.22) * 1000.0
        ej_half = 0.5 * ej_mm
        y_soff = y_frl - Ds

        # Crash barrier parapet + Deck slab + Girder web/box
        v_el.rect(x_cur + ej_half, y_frl, Ls - ej_mm, cb_h, layer="CONC_OUTLINE")
        v_el.line(x_cur + ej_half, y_frl + 0.35 * cb_h, x_cur + Ls - ej_half, y_frl + 0.35 * cb_h, layer="CONC_HIDDEN")
        v_el.rect(x_cur + ej_half, y_frl - ds, Ls - ej_mm, ds, layer="CONC_OUTLINE")
        lay_sup = "STEEL_MAIN" if sp.get("is_steel") else "CONC_OUTLINE"
        if sp["bridge_type"] != "BOXB":
            v_el.rect(x_cur + ej_half, y_soff, Ls - ej_mm, max(120.0, Ds - ds), layer=lay_sup)
            # Show end diaphragm / stiffener verticals & bottom flange line
            v_el.line(x_cur + 420.0, y_soff, x_cur + 420.0, y_frl - ds, layer="CONC_HIDDEN")
            v_el.line(x_cur + Ls - 420.0, y_soff, x_cur + Ls - 420.0, y_frl - ds, layer="CONC_HIDDEN")
            if sp.get("is_steel"):
                n_stf = max(6, int(round(Ls / 2200.0)))
                for ks in range(1, n_stf):
                    xst = x_cur + ks * Ls / n_stf
                    v_el.line(xst, y_soff, xst, y_frl - ds, layer="STEEL_MAIN")
            else:
                bh_mm = _f(sp.get("bulb_h_m"), 0.22) * 1000.0
                if Ds - ds > 550.0:
                    v_el.line(x_cur + ej_half, y_soff + bh_mm, x_cur + Ls - ej_half, y_soff + bh_mm, layer="CONC_HIDDEN")

        if sp["bridge_type"] == "TRUSS":
            h_tr = max(4500.0, Ls * 0.14)
            n_pan = 8
            dx_p = (Ls - 2 * ej_half) / n_pan
            pts_top = [(x_cur + ej_half + dx_p, y_frl + h_tr), (x_cur + Ls - ej_half - dx_p, y_frl + h_tr)]
            v_el.poly([(x_cur + ej_half, y_frl), pts_top[0], pts_top[1], (x_cur + Ls - ej_half, y_frl)], closed=False, layer="STEEL_MAIN")
            for k in range(1, n_pan):
                xk = x_cur + ej_half + k * dx_p
                v_el.line(xk, y_frl, xk, y_frl + h_tr, layer="STEEL_MAIN")
            for k in range(1, n_pan - 1):
                xa = x_cur + ej_half + k * dx_p
                xb = xa + dx_p
                v_el.line(xa, y_frl if k % 2 == 1 else y_frl + h_tr, xb, y_frl + h_tr if k % 2 == 1 else y_frl, layer="STEEL_MAIN")
        elif sp["bridge_type"] == "ARCH":
            rise = max(4500.0, Ls / 6.0)
            pts_a = [(x_cur + (k / 16.0) * Ls, y_frl + 4.0 * rise * (k / 16.0) * (1.0 - k / 16.0)) for k in range(17)]
            v_el.poly(pts_a, closed=False, layer="STEEL_MAIN")
            for k in range(2, 15, 2):
                v_el.line(pts_a[k][0], y_frl, pts_a[k][0], pts_a[k][1], layer="STEEL_MAIN")

        # Span label & Tier-1 Span C/C Dimension
        v_el.text(
            x_cur + 0.5 * Ls,
            y_frl + cb_h + 750.0,
            f"SPAN {idx + 1}: {sp['bridge_type']} (D={int(round(Ds))} mm)",
            paper_h=1.95,
            layer="TEXT_NOTE",
            align="MC",
        )
        v_el.dim_h(x_cur, x_cur + Ls, y_frl + cb_h + 1950.0, y_frl + cb_h, text_override=f"{int(round(Ls))} C/C")

        # Vertical Freeboard / Clearance dimension above HFL on middle/first water span (clear of centered HFL text!)
        if y_hfl is not None and idx == len(spans) // 2 and (y_soff - y_hfl) >= 350.0:
            v_el.dim_v(x_cur + 0.22 * Ls, y_hfl, y_soff, x_cur + 0.22 * Ls, text_override=f"V.C. {int(round(y_soff - y_hfl))}")

        x_cur += Ls

    # Tier-2 Overall Bridge Length + Grid Header Bubbles ABOVE Tier-2 (GAD-DIM-06: never sliced by dim lines!)
    y_tier2 = y_frl + cb_h + 3350.0
    y_grid_bub = y_frl + cb_h + 4850.0
    v_el.dim_h(0.0, tot_L_mm, y_tier2, y_frl + cb_h, text_override=f"TOTAL LENGTH = {int(round(tot_L_mm))}")

    # 1C. Draw All Supports (Concentric Abutments A1/A2 + Interior/Stepped Piers P1..Pn + Exact Foundations)
    for s_idx, (sx, s_lbl) in enumerate(sup_xs):
        is_abut = s_idx in (0, n_sup - 1)
        y_toe_i = _y_rl(toe_vals[s_idx])
        y_gl_i = _y_rl(gl_vals[s_idx])

        # Vertical support axis ending cleanly at grid bubble rim
        v_el.centerline(sx, y_toe_i - 900.0, sx, y_grid_bub - 480.0)
        v_el.grid_bubble(sx, y_grid_bub, s_lbl, r_paper=3.2)

        if is_abut:
            ab = abuts[0] if (s_idx == 0 and abuts) else (abuts[-1] if abuts else {})
            st_t = max(800.0, _f(ab.get("stem_thk_m"), 0.95) * 1000.0)
            ab_cap_h = max(650.0, _f(ab.get("cap_h_m"), 0.85) * 1000.0)
            dw_t = max(300.0, _f(ab.get("dirt_wall_thk_m"), 0.35) * 1000.0)
            ap_L = max(3000.0, _f(ab.get("approach_slab_len_m"), 3.50) * 1000.0)
            ap_t = max(250.0, _f(ab.get("approach_slab_thk_m"), 0.30) * 1000.0)
            rw_L = max(2800.0, _f(ab.get("return_wall_len_m"), 3.80) * 1000.0)
            dir_out = -1.0 if s_idx == 0 else 1.0  # -1 towards left approach (A1), +1 towards right approach (A2)
            dir_sp = -dir_out                      # +1 into Span 1 (A1), -1 into Last Span (A2)
            adj_sp = spans[0] if s_idx == 0 else spans[-1]

            Ds_adj = _f(adj_sp["D_total_m"], 1.55) * 1000.0
            brg_h_a = max(80.0, _f(adj_sp.get("brg_h_m"), _f(brg.get("brg_h_m"), 0.14)) * 1000.0)
            y_soff_a = y_frl - Ds_adj
            y_ped_top = y_soff_a - brg_h_a
            y_seat = y_ped_top - ped_h_def        # Top of Abutment Cap
            y_ab_cap_bot = y_seat - ab_cap_h

            # Foundation top level
            af = next((f for f in fnds if f["profile_id"] == "abutment_foundation"), None)
            y_fnd_top = min(y_gl_i - 1200.0, y_ab_cap_bot - 1800.0)

            # Flush Bearing (BEARING layer!) + Flush M40 Pedestal concentric at sx (e = 0.000!)
            v_el.rect(sx - 0.5 * brg_l_def, y_ped_top, brg_l_def, brg_h_a, layer="BEARING")
            v_el.rect(sx - 0.5 * ped_l_def, y_seat, ped_l_def, ped_h_def, layer="CONC_OUTLINE")

            # Abutment Cap + Dirt Wall (separated from girder/deck end by ej_mm!) + 320x300 Approach Corbel
            # Girder overhang beyond C/L bearing toward dirt wall:
            gir_ovh = max(350.0, 0.5 * (_f(adj_sp.get("L_girder_m"), adj_sp["L_c2c_m"]) - _f(adj_sp.get("L_eff_m"), adj_sp["L_c2c_m"] - 0.8)) * 1000.0)
            gir_ovh = min(gir_ovh, 480.0)
            x_dw_front = sx + dir_out * (gir_ovh + ej_mm)
            x_dw_back = x_dw_front + dir_out * dw_t
            x_cap_front = sx + dir_sp * max(0.5 * st_t + 200.0, 0.5 * ped_l_def + 150.0)
            x_corb_tip = x_dw_back + dir_out * 320.0
            y_corb_top = y_frl - ap_t
            y_corb_bot = y_corb_top - 320.0

            # Monolithic Cap + Dirt Wall + Haunched Approach Corbel polygon
            cap_dw_pts = [
                (x_cap_front, y_ab_cap_bot),
                (x_cap_front, y_seat),
                (x_dw_front, y_seat),
                (x_dw_front, y_frl),
                (x_dw_back, y_frl),
                (x_dw_back, y_corb_top),
                (x_corb_tip, y_corb_top),
                (x_corb_tip, y_corb_top - 140.0),
                (x_dw_back, y_corb_bot),
                (x_dw_back, y_ab_cap_bot),
            ]
            v_el.poly(cap_dw_pts, closed=True, layer="CONC_OUTLINE")

            # Concentric Abutment Stem (e = 0.000 at sx!) strictly from y_fnd_top to y_ab_cap_bot
            v_el.rect(sx - 0.5 * st_t, y_fnd_top, st_t, max(800.0, y_ab_cap_bot - y_fnd_top), layer="CONC_OUTLINE")

            # Flush 3500 x 300 RCC Approach Slab seated on Corbel + 150 mm M15 PCC beneath
            x_ap_start = x_dw_back + dir_out * 40.0
            x_ap_end = x_ap_start + dir_out * ap_L
            v_el.rect(min(x_ap_start, x_ap_end), y_frl - ap_t, ap_L, ap_t, layer="CONC_OUTLINE")
            v_el.rect(min(x_ap_start, x_ap_end) - 100.0, y_frl - ap_t - 150.0, ap_L + 200.0, 150.0, layer="CONC_HIDDEN")

            # Closed 600 mm Graded Filter Media envelope behind stem + Dashed U-Return Wing Wall outline
            x_st_back = sx + dir_out * 0.5 * st_t
            x_fm_out = x_st_back + dir_out * 600.0
            v_el.rect(min(x_st_back, x_fm_out), y_fnd_top + 150.0, 600.0, max(600.0, y_ab_cap_bot - y_fnd_top - 150.0), layer="CONC_HIDDEN")
            x_rw_end = x_dw_back + dir_out * rw_L
            v_el.poly([
                (x_dw_back, y_frl + cb_h),
                (x_rw_end, y_frl + cb_h),
                (x_rw_end, max(y_fnd_top + 600.0, y_frl - 3200.0)),
                (x_st_back, y_fnd_top + 300.0),
            ], closed=False, layer="CONC_HIDDEN")

            # Abutment Foundation (IRC:78 Pile Cap + 150 mm PCC + Bored Piles to true y_toe_i, OR Open Footing)
            if af and af["kind"] == "pile":
                cap_w = _f(af["cap_w_long_m"], 5.1) * 1000.0
                cap_h = _f(af["cap_h_m"], 1.8) * 1000.0
                dp = _f(af["Dp_m"], 1.2) * 1000.0
                y_fnd_bot = y_fnd_top - cap_h
                v_el.rect(sx - 0.5 * cap_w, y_fnd_bot, cap_w, cap_h, layer="CONC_OUTLINE")
                v_el.rect(sx - 0.5 * cap_w - 150.0, y_fnd_bot - 150.0, cap_w + 300.0, 150.0, layer="CONC_HIDDEN")
                for k in range(int(af["n_long"])):
                    px = sx - 0.5 * (af["n_long"] - 1) * af["pitch_m"] * 1000.0 + k * af["pitch_m"] * 1000.0
                    v_el.rect(px - 0.5 * dp, y_toe_i, dp, max(1200.0, y_fnd_bot - y_toe_i), layer="CONC_OUTLINE")
                    v_el.line(px - 0.5 * dp, y_fnd_bot + 75.0, px + 0.5 * dp, y_fnd_bot + 75.0, layer="CONC_HIDDEN")
                    v_el.centerline(px, y_toe_i - 350.0, px, y_fnd_top + 200.0)
                if s_idx == 0:
                    v_el.plain_leader(
                        x_ap_end + 900.0, y_frl, x_ap_end - 350.0, y_frl + cb_h + 750.0,
                        f"{int(ap_L)}x{int(ap_t)} APPROACH SLAB\nON 150 THK M15 PCC", side="L",
                    )
                elif s_idx == n_sup - 1:
                    v_el.plain_leader(
                        sx + 0.5 * cap_w, y_fnd_bot + 0.5 * cap_h, sx + 0.5 * cap_w + 1100.0, y_fnd_bot + 0.5 * cap_h,
                        f"ABUT PILE CAP {int(cap_w)}x{int(cap_h)}\nDIA {int(dp)} PILES", side="R",
                    )
            elif af:
                bw_f = _f(af.get("B_m"), 5.5) * 1000.0
                th_f = _f(af.get("tc_m"), 1.1) * 1000.0
                v_el.rect(sx - 0.5 * bw_f, y_fnd_top - th_f, bw_f, th_f, layer="CONC_OUTLINE")
                v_el.rect(sx - 0.5 * bw_f - 150.0, y_fnd_top - th_f - 150.0, bw_f + 300.0, 150.0, layer="CONC_HIDDEN")

        else:
            # Interior / Stepped Transition Pier P1..Pn
            pr = piers[s_idx - 1] if (s_idx - 1) < len(piers) else {}
            ep_raw = _f(pr.get("e_pier_m"), _f(brg.get("pier_twin_offset_m"), 0.55)) * 1000.0
            ep_mm = max(ep_raw, 0.5 * ped_l_def + 100.0)  # Guarantees >= 200 mm clear gap between twin pedestals!
            cap_w = max(_f(pr.get("cap_w_long_m"), 2.2) * 1000.0, 2.0 * (ep_mm + 0.5 * ped_l_def + 150.0))
            cap_h = max(1100.0, _f(pr.get("cap_h_m"), 1.4) * 1000.0)
            col_d = max(1000.0, _f(pr.get("col_dia_m"), 1.2) * 1000.0)

            spL, spR = spans[s_idx - 1], spans[s_idx]
            brg_h_L = max(80.0, _f(spL.get("brg_h_m"), 0.14) * 1000.0)
            brg_h_R = max(80.0, _f(spR.get("brg_h_m"), 0.14) * 1000.0)
            y_soff_L = y_frl - _f(spL["D_total_m"], 1.55) * 1000.0
            y_soff_R = y_frl - _f(spR["D_total_m"], 1.55) * 1000.0
            y_seat_L = y_soff_L - brg_h_L - ped_h_def
            y_seat_R = y_soff_R - brg_h_R - ped_h_def
            y_cap_bot = min(y_seat_L, y_seat_R) - cap_h

            # Flush Twin Bearings (BEARING layer!) + Flush Twin Pedestals (zero air gap!)
            v_el.rect(sx - ep_mm - 0.5 * ped_l_def, y_seat_L, ped_l_def, ped_h_def, layer="CONC_OUTLINE")
            v_el.rect(sx - ep_mm - 0.5 * brg_l_def, y_seat_L + ped_h_def, brg_l_def, brg_h_L, layer="BEARING")
            v_el.rect(sx + ep_mm - 0.5 * ped_l_def, y_seat_R, ped_l_def, ped_h_def, layer="CONC_OUTLINE")
            v_el.rect(sx + ep_mm - 0.5 * brg_l_def, y_seat_R + ped_h_def, brg_l_def, brg_h_R, layer="BEARING")

            # Pier Cap (Stepped Transition or Flat)
            if abs(y_seat_L - y_seat_R) >= 50.0:
                v_el.poly([
                    (sx - 0.5 * cap_w, y_cap_bot),
                    (sx + 0.5 * cap_w, y_cap_bot),
                    (sx + 0.5 * cap_w, y_seat_R),
                    (sx, y_seat_R),
                    (sx, y_seat_L),
                    (sx - 0.5 * cap_w, y_seat_L),
                ], closed=True, layer="CONC_OUTLINE")
            else:
                v_el.rect(sx - 0.5 * cap_w, y_cap_bot, cap_w, cap_h, layer="CONC_OUTLINE")

            # Pier Foundation top strictly below river bed / scour, Pier Shaft strictly y_fnd_top -> y_cap_bot!
            pf = next((f for f in fnds if f["profile_id"] == "pier_foundation"), None)
            y_ref_bed = min(y_gl_i - 900.0, (y_scour - 300.0) if y_scour is not None else (y_gl_i - 900.0))
            y_fnd_top = min(y_ref_bed, y_cap_bot - 1600.0)
            v_el.rect(sx - 0.5 * col_d, y_fnd_top, col_d, max(1000.0, y_cap_bot - y_fnd_top), layer="CONC_OUTLINE")

            if s_idx == 1:
                # Detail 'B' callout circle/note via plain_leader (K-285: no scheduled mark bubble!)
                v_el.plain_leader(
                    sx + 0.5 * cap_w, y_cap_bot + 0.5 * cap_h,
                    sx + 0.5 * cap_w + 1300.0, y_cap_bot - 600.0,
                    f"SEE DETAIL - 'B'\n({s_lbl} CAP & TWIN BEARINGS)", side="R",
                )

            if pf and pf["kind"] == "pile":
                fcw = _f(pf["cap_w_long_m"], 5.1) * 1000.0
                fch = _f(pf["cap_h_m"], 1.8) * 1000.0
                dp = _f(pf["Dp_m"], 1.2) * 1000.0
                y_fnd_bot = y_fnd_top - fch
                v_el.rect(sx - 0.5 * fcw, y_fnd_bot, fcw, fch, layer="CONC_OUTLINE")
                v_el.rect(sx - 0.5 * fcw - 150.0, y_fnd_bot - 150.0, fcw + 300.0, 150.0, layer="CONC_HIDDEN")
                nl_p = int(pf["n_long"])
                pitch_p = _f(pf["pitch_m"], 3.0 * dp / 1000.0) * 1000.0
                px_list = [sx - 0.5 * (nl_p - 1) * pitch_p + k * pitch_p for k in range(nl_p)]
                for px in px_list:
                    v_el.rect(px - 0.5 * dp, y_toe_i, dp, max(1200.0, y_fnd_bot - y_toe_i), layer="CONC_OUTLINE")
                    v_el.line(px - 0.5 * dp, y_fnd_bot + 75.0, px + 0.5 * dp, y_fnd_bot + 75.0, layer="CONC_HIDDEN")
                    v_el.centerline(px, y_toe_i - 350.0, px, y_fnd_top + 200.0)
                if s_idx == 1 and len(px_list) >= 2:
                    edge_c = int(round(px_list[0] - (sx - 0.5 * fcw)))
                    v_el.dim_h(sx - 0.5 * fcw, px_list[0], y_fnd_bot - 2050.0, y_fnd_bot, text_override=f"{edge_c}")
                    v_el.dim_h(px_list[0], px_list[1], y_fnd_bot - 1050.0, y_fnd_bot, text_override=f"{int(round(pitch_p))} (3D)")
            elif pf:
                bw_f = _f(pf.get("B_m"), 5.5) * 1000.0
                th_f = _f(pf.get("tc_m"), 1.1) * 1000.0
                v_el.rect(sx - 0.5 * bw_f, y_fnd_top - th_f, bw_f, th_f, layer="CONC_OUTLINE")
                v_el.rect(sx - 0.5 * bw_f - 150.0, y_fnd_top - th_f - 150.0, bw_f + 300.0, 150.0, layer="CONC_HIDDEN")

    # =========================================================================
    # VIEW 2: SPLIT PLAN (UPPER HALF = TOP DECK PLAN, LOWER HALF = SECTIONAL PLAN)
    # =========================================================================
    v_pl = FloatingView(
        view_id="gad_split_plan",
        title="HALF TOP PLAN & HALF SECTIONAL PLAN",
        subtitle=f"OVERALL WIDTH W = {W_mm/1000.0:.2f} m | CARRIAGEWAY = {cw_mm/1000.0:.2f} m | 2.5% CAMBER",
        component_id=comp_entry["component_id"],
    )
    v_pl.centerline(-4200.0, 0.0, tot_L_mm + 4200.0, 0.0, label="C/L OF BRIDGE")

    # Outer deck superstructure perimeter + Upper Half (Y > 0) Top Plan features
    v_pl.rect(0.0, -0.5 * W_mm, tot_L_mm, W_mm, layer="CONC_OUTLINE")
    v_pl.line(0.0, 0.5 * W_mm - cb_w, tot_L_mm, 0.5 * W_mm - cb_w, layer="CONC_OUTLINE")
    v_pl.line(0.0, 0.5 * W_mm - cb_w + 180.0, tot_L_mm, 0.5 * W_mm - cb_w + 180.0, layer="CONC_HIDDEN")

    # Upper Half: Approach Slabs & Double-Line U-Return Wing Walls at A1 & A2
    ap_L_pl = max(3000.0, _f((abuts[0] if abuts else {}).get("approach_slab_len_m"), 3.5) * 1000.0)
    rw_L_pl = max(2800.0, _f((abuts[0] if abuts else {}).get("return_wall_len_m"), 3.8) * 1000.0)
    rw_t_pl = 450.0
    # Left A1 Approach & Return Wing (Upper Half Y >= 0)
    v_pl.rect(-ap_L_pl, 0.0, ap_L_pl - ej_mm, 0.5 * W_mm - cb_w, layer="CONC_OUTLINE")
    v_pl.rect(-rw_L_pl, 0.5 * W_mm - rw_t_pl, rw_L_pl, rw_t_pl, layer="CONC_OUTLINE")
    # Right A2 Approach & Return Wing (Upper Half Y >= 0)
    v_pl.rect(tot_L_mm + ej_mm, 0.0, ap_L_pl - ej_mm, 0.5 * W_mm - cb_w, layer="CONC_OUTLINE")
    v_pl.rect(tot_L_mm, 0.5 * W_mm - rw_t_pl, rw_L_pl, rw_t_pl, layer="CONC_OUTLINE")

    # Camber drainage arrows in Upper Half (clear of supports)
    for sp_i, sp in enumerate(spans):
        xm = sum(_f(spans[j]["L_c2c_m"]) * 1000.0 for j in range(sp_i)) + 0.5 * _f(sp["L_c2c_m"]) * 1000.0
        v_pl.plain_leader(xm, 0.36 * W_mm, xm, 0.14 * W_mm, "2.5% CAMBER", side="R")

    # Lower Half (Y < 0): Foundations, Piles, Pier Caps/Cols, Abutments, Double-Line Girders, Diaphragms & Bearings!
    max_fnd_trans = W_mm
    for fp in fnds:
        if fp.get("kind") == "pile":
            max_fnd_trans = max(max_fnd_trans, _f(fp.get("cap_l_trans_m"), W_mm / 1000.0) * 1000.0)
        else:
            max_fnd_trans = max(max_fnd_trans, _f(fp.get("L_m"), W_mm / 1000.0) * 1000.0)
    y_bot_ext = min(-0.5 * W_mm, -0.5 * max_fnd_trans)

    for s_idx, (sx, s_lbl) in enumerate(sup_xs):
        is_abut = s_idx in (0, n_sup - 1)
        v_pl.centerline(sx, y_bot_ext - 700.0, sx, 0.5 * W_mm + 2100.0, label=s_lbl)
        # Expansion joint lines in Upper Half
        v_pl.line(sx - 0.5 * ej_mm, 0.0, sx - 0.5 * ej_mm, 0.5 * W_mm, layer="CONC_OUTLINE")
        v_pl.line(sx + 0.5 * ej_mm, 0.0, sx + 0.5 * ej_mm, 0.5 * W_mm, layer="CONC_OUTLINE")

        f_prof = next((f for f in fnds if f["profile_id"] == ("abutment_foundation" if is_abut else "pier_foundation")), None)
        if f_prof and f_prof["kind"] == "pile":
            fcw = _f(f_prof["cap_w_long_m"], 5.1) * 1000.0
            fcl = _f(f_prof["cap_l_trans_m"], W_mm / 1000.0) * 1000.0
            dp = _f(f_prof["Dp_m"], 1.2) * 1000.0
            pitch_f = _f(f_prof["pitch_m"], 3.6) * 1000.0
            nl_f, nt_f = int(f_prof["n_long"]), int(f_prof["n_trans"])
            v_pl.rect(sx - 0.5 * fcw, -0.5 * fcl, fcw, 0.5 * fcl, layer="CONC_HIDDEN")
            for il in range(nl_f):
                px = sx - 0.5 * (nl_f - 1) * pitch_f + il * pitch_f
                for jt in range(nt_f):
                    py = -0.5 * (nt_f - 1) * pitch_f + jt * pitch_f
                    if py <= 0.25 * dp:
                        v_pl.circle(px, min(py, -0.5 * dp), 0.5 * dp, layer="CONC_HIDDEN")
        elif f_prof:
            bw_f = _f(f_prof.get("B_m"), 5.5) * 1000.0
            bl_f = _f(f_prof.get("L_m"), W_mm / 1000.0 + 0.6) * 1000.0
            v_pl.rect(sx - 0.5 * bw_f, -0.5 * bl_f, bw_f, 0.5 * bl_f, layer="CONC_HIDDEN")

        if is_abut:
            ab = abuts[0] if (s_idx == 0 and abuts) else (abuts[-1] if abuts else {})
            st_t = max(800.0, _f(ab.get("stem_thk_m"), 0.95) * 1000.0)
            v_pl.rect(sx - 0.5 * st_t, -0.5 * W_mm, st_t, 0.5 * W_mm, layer="CONC_OUTLINE")
        else:
            pr = piers[s_idx - 1] if (s_idx - 1) < len(piers) else {}
            ep_p = max(_f(pr.get("e_pier_m"), 0.55) * 1000.0, 0.5 * ped_l_def + 100.0)
            cw_p = max(_f(pr.get("cap_w_long_m"), 2.2) * 1000.0, 2.0 * (ep_p + 0.5 * ped_l_def + 150.0))
            cl_p = max(_f(pr.get("cap_l_trans_m"), W_mm / 1000.0 - 0.6) * 1000.0, W_mm - 800.0)
            col_d = max(1000.0, _f(pr.get("col_dia_m"), 1.2) * 1000.0)
            n_cols = max(1, int(pr.get("n_cols", 2)))
            v_pl.rect(sx - 0.5 * cw_p, -0.5 * cl_p, cw_p, 0.5 * cl_p, layer="CONC_OUTLINE")
            col_sp = (cl_p - 2.0 * max(1000.0, 0.16 * cl_p)) / max(1, n_cols - 1) if n_cols > 1 else 0.0
            for ic in range(n_cols):
                yc = -0.5 * (n_cols - 1) * col_sp + ic * col_sp
                if yc <= 0.05 * col_d:
                    v_pl.circle(sx, yc, 0.5 * col_d, layer="CONC_HIDDEN")

    # Per-Span Double-Line Girder Webs, Diaphragms & Bearing Pads in Lower Half (Y < 0)
    x_c = 0.0
    for s_i, sp in enumerate(spans):
        Ls = _f(sp["L_c2c_m"], 20.0) * 1000.0
        nG = max(1, int(sp["nG"]))
        g_sp = _f(sp["sp_m"], 2.5) * 1000.0
        max_sp = max(1200.0, (W_mm - 900.0) / max(1, nG - 1)) if nG > 1 else W_mm
        g_sp = min(g_sp, max_sp)
        bw_g = max(240.0, _f(sp.get("bw_m"), 0.40) * 1000.0)
        lay_g = "STEEL_MAIN" if sp.get("is_steel") else "CONC_HIDDEN"

        pr_L = piers[s_i - 1] if (s_i > 0 and (s_i - 1) < len(piers)) else None
        pr_R = piers[s_i] if (s_i < len(spans) - 1 and s_i < len(piers)) else None
        xb_L = x_c + (max(_f(pr_L.get("e_pier_m"), 0.55) * 1000.0, 0.5 * ped_l_def + 100.0) if pr_L else 0.0)
        xb_R = (x_c + Ls) - (max(_f(pr_R.get("e_pier_m"), 0.55) * 1000.0, 0.5 * ped_l_def + 100.0) if pr_R else 0.0)

        if nG > 1:
            y0_g = -0.5 * (nG - 1) * g_sp
            for g in range(nG):
                yg = y0_g + g * g_sp
                if yg - 0.5 * bw_g < 0.0:
                    y_top_g = min(0.0, yg + 0.5 * bw_g)
                    y_bot_g = yg - 0.5 * bw_g
                    v_pl.rect(x_c + 120.0, y_bot_g, Ls - 240.0, max(60.0, y_top_g - y_bot_g), layer=lay_g)
                    # Bearing pads at both ends of girder in lower half
                    if yg <= 0.1 * brg_w_def:
                        yb0 = yg - 0.5 * brg_w_def
                        bh_clip = min(brg_w_def, max(80.0, -yb0))
                        v_pl.rect(xb_L - 0.5 * brg_l_def, yb0, brg_l_def, bh_clip, layer="BEARING")
                        v_pl.rect(xb_R - 0.5 * brg_l_def, yb0, brg_l_def, bh_clip, layer="BEARING")
        # Double-line End & Mid Diaphragms in Lower Half
        y_min_g = (-0.5 * (nG - 1) * g_sp) if nG > 1 else (-0.5 * W_mm + 400.0)
        for xd in (xb_L, x_c + 0.5 * Ls, xb_R):
            v_pl.rect(xd - 150.0, y_min_g, 300.0, abs(y_min_g), layer=lay_g)
        x_c += Ls

    # Clean non-sliced Split Plan Zone Labels OUTSIDE deck & foundation polygons!
    v_pl.text(0.5 * tot_L_mm, 0.5 * W_mm + 850.0, "UPPER HALF: TOP PLAN (CARRIAGEWAY, CRASH BARRIERS, EXPANSION JOINTS & APPROACHES)", paper_h=1.9, layer="TEXT_NOTE", align="MC")
    v_pl.text(0.5 * tot_L_mm, y_bot_ext - 1600.0, "LOWER HALF: SECTIONAL PLAN (GIRDERS, DIAPHRAGMS, BEARINGS, SUBSTRUCTURE & PILE CAPS)", paper_h=1.9, layer="TEXT_NOTE", align="MC")

    # Left & Right Multi-Tier Transverse Width Dimensions (zero digit overlap at 1:300!)
    x_d1 = -ap_L_pl - 1500.0
    x_d2 = -ap_L_pl - 3200.0
    x_dr = tot_L_mm + ap_L_pl + 1500.0
    v_pl.dim_v(x_d1, 0.0, 0.5 * W_mm - cb_w, 0.0, text_override=f"CW/2 = {int(round(0.5 * cw_mm))}")
    v_pl.dim_v(x_dr, 0.5 * W_mm - cb_w, 0.5 * W_mm, tot_L_mm, text_override=f"CB {int(round(cb_w))}")
    v_pl.dim_v(x_d2, -0.5 * W_mm, 0.5 * W_mm, 0.0, text_override=f"W = {int(round(W_mm))}")

    views = [v_el, v_pl]

    # =========================================================================
    # VIEW 3: ENLARGED DETAIL - 'B' AT PIER CAP, TWIN BEARINGS & SUPERSTRUCTURE SEAT
    # =========================================================================
    if piers:
        pr0 = piers[0]
        spL0 = spans[0]
        spR0 = spans[1] if len(spans) > 1 else spans[0]
        ds_d = _f(spL0.get("ds_m"), 0.22) * 1000.0
        Ds_L0 = _f(spL0.get("D_total_m"), 1.55) * 1000.0
        Ds_R0 = _f(spR0.get("D_total_m"), 1.55) * 1000.0
        brg_h_L0 = max(80.0, _f(spL0.get("brg_h_m"), _f(brg.get("brg_h_m"), 0.14)) * 1000.0)
        brg_h_R0 = max(80.0, _f(spR0.get("brg_h_m"), _f(brg.get("brg_h_m"), 0.14)) * 1000.0)
        ped_l = ped_l_def
        ped_h = ped_h_def
        brg_l = brg_l_def

        # Enforce physical clear gap >= 200 mm between twin pedestals!
        ep_mm = max(_f(pr0.get("e_pier_m"), 0.55) * 1000.0, 0.5 * ped_l + 110.0)
        cw_p = max(_f(pr0.get("cap_w_long_m"), 2.2) * 1000.0, 2.0 * (ep_mm + 0.5 * ped_l + 150.0))
        ch_p = max(1100.0, _f(pr0.get("cap_h_m"), 1.4) * 1000.0)
        col_d = max(1000.0, _f(pr0.get("col_dia_m"), 1.2) * 1000.0)

        # True relative seat drop between Left & Right spans so girder tops meet at identical FRL!
        y_top_deck = ch_p + max(Ds_L0 + brg_h_L0, Ds_R0 + brg_h_R0) + ped_h
        yL = y_top_deck - Ds_L0 - brg_h_L0 - ped_h
        yR = y_top_deck - Ds_R0 - brg_h_R0 - ped_h
        is_step_d = abs(yL - yR) >= 50.0

        v_db = FloatingView(
            view_id="gad_detail_b_pier",
            title=f"DETAIL - 'B' (AT {pr0['pier_name']} CAP, TWIN BEARINGS & EXP. JOINT)",
            subtitle="STEPPED TRANSITION PIER SEAT & SEISMIC STOPPERS" if is_step_d else "TWIN BEARING SEAT, STOPPERS & GIRDER ENDS",
            component_id=comp_entry["component_id"],
        )

        # Pier Cap outline
        if is_step_d:
            v_db.poly([(-0.5 * cw_p, 0.0), (0.5 * cw_p, 0.0), (0.5 * cw_p, yR), (0.0, yR), (0.0, yL), (-0.5 * cw_p, yL)], closed=True, layer="CONC_OUTLINE")
        else:
            v_db.rect(-0.5 * cw_p, 0.0, cw_p, yR, layer="CONC_OUTLINE")

        # Pier Column Top Stub below Pier Cap with CAD zig-zag break line
        sh_stub = 650.0
        v_db.line(-0.5 * col_d, 0.0, -0.5 * col_d, -sh_stub, layer="CONC_OUTLINE")
        v_db.line(0.5 * col_d, 0.0, 0.5 * col_d, -sh_stub, layer="CONC_OUTLINE")
        v_db.zig_zag_break(-0.55 * col_d, -sh_stub, 0.55 * col_d, -sh_stub, layer="CONC_OUTLINE")

        # Twin M40 Concrete Pedestals + Twin Bearings on BEARING layer + Longitudinal Stopper Lugs
        v_db.rect(-ep_mm - 0.5 * ped_l, yL, ped_l, ped_h, layer="CONC_OUTLINE")
        v_db.rect(-ep_mm - 0.5 * brg_l, yL + ped_h, brg_l, brg_h_L0, layer="BEARING")
        v_db.rect(ep_mm - 0.5 * ped_l, yR, ped_l, ped_h, layer="CONC_OUTLINE")
        v_db.rect(ep_mm - 0.5 * brg_l, yR + ped_h, brg_l, brg_h_R0, layer="BEARING")
        # Central Anti-Dislodgement / Seismic Stopper Block between twin pedestals (dashed transverse block)
        stp_w = min(220.0, max(120.0, 2.0 * ep_mm - ped_l - 60.0))
        v_db.rect(-0.5 * stp_w, min(yL, yR), stp_w, ped_h + 160.0, layer="CONC_HIDDEN")

        # Left & Right Superstructure Girder Ends + Deck Slab + Wearing Coat + 50mm Expansion Joint above bearings!
        x_cut_out = 0.5 * cw_p + 550.0
        ej_h = 0.5 * ej_mm
        # Left Girder End
        y_soff_L0 = yL + ped_h + brg_h_L0
        lay_gL = "STEEL_MAIN" if spL0.get("is_steel") else "CONC_OUTLINE"
        v_db.poly([(-x_cut_out, y_soff_L0), (-ej_h, y_soff_L0), (-ej_h, y_top_deck - ds_d), (-x_cut_out, y_top_deck - ds_d)], closed=False, layer=lay_gL)
        v_db.poly([(-x_cut_out, y_top_deck - ds_d), (-ej_h, y_top_deck - ds_d), (-ej_h, y_top_deck), (-x_cut_out, y_top_deck)], closed=False, layer="CONC_OUTLINE")
        v_db.line(-x_cut_out, y_top_deck + wc_mm, -ej_h, y_top_deck + wc_mm, layer="CONC_HIDDEN")
        v_db.zig_zag_break(-x_cut_out, y_soff_L0 - 80.0, -x_cut_out, y_top_deck + wc_mm + 80.0, layer="CONC_OUTLINE")

        # Right Girder End
        y_soff_R0 = yR + ped_h + brg_h_R0
        lay_gR = "STEEL_MAIN" if spR0.get("is_steel") else "CONC_OUTLINE"
        v_db.poly([(x_cut_out, y_soff_R0), (ej_h, y_soff_R0), (ej_h, y_top_deck - ds_d), (x_cut_out, y_top_deck - ds_d)], closed=False, layer=lay_gR)
        v_db.poly([(x_cut_out, y_top_deck - ds_d), (ej_h, y_top_deck - ds_d), (ej_h, y_top_deck), (x_cut_out, y_top_deck)], closed=False, layer="CONC_OUTLINE")
        v_db.line(ej_h, y_top_deck + wc_mm, x_cut_out, y_top_deck + wc_mm, layer="CONC_HIDDEN")
        v_db.zig_zag_break(x_cut_out, y_soff_R0 - 80.0, x_cut_out, y_top_deck + wc_mm + 80.0, layer="CONC_OUTLINE")

        # Centerlines of Pier & Twin Bearings
        v_db.centerline(0.0, -sh_stub - 220.0, 0.0, y_top_deck + 550.0, label=f"C/L {pr0['pier_name']}")
        v_db.centerline(-ep_mm, yL - 150.0, -ep_mm, y_soff_L0 + 250.0)
        v_db.centerline(ep_mm, yR - 150.0, ep_mm, y_soff_R0 + 250.0)

        # Complete Associative Dimensions + Plain Leaders (zero circular mark bubbles!)
        v_db.dim_h(-ep_mm, 0.0, y_top_deck + 420.0, y_top_deck, text_override=f"e={int(round(ep_mm))}")
        v_db.dim_h(0.0, ep_mm, y_top_deck + 420.0, y_top_deck, text_override=f"e={int(round(ep_mm))}")
        v_db.dim_h(-0.5 * cw_p, -ep_mm - 0.5 * ped_l, -sh_stub - 420.0, 0.0)
        v_db.dim_h(-ep_mm - 0.5 * ped_l, -ep_mm + 0.5 * ped_l, -sh_stub - 420.0, 0.0, text_override=f"PED {int(round(ped_l))}")
        v_db.dim_h(-ep_mm + 0.5 * ped_l, ep_mm - 0.5 * ped_l, -sh_stub - 420.0, 0.0)
        v_db.dim_h(ep_mm - 0.5 * ped_l, ep_mm + 0.5 * ped_l, -sh_stub - 420.0, 0.0, text_override=f"PED {int(round(ped_l))}")
        v_db.dim_h(ep_mm + 0.5 * ped_l, 0.5 * cw_p, -sh_stub - 420.0, 0.0)
        v_db.dim_h(-0.5 * cw_p, 0.5 * cw_p, -sh_stub - 850.0, 0.0, text_override=f"CAP W = {int(round(cw_p))}")
        v_db.dim_v(-x_cut_out - 380.0, 0.0, max(yL, yR), -0.5 * cw_p, text_override=f"CAP {int(round(max(yL, yR)))}")
        if is_step_d:
            v_db.dim_v(x_cut_out + 380.0, min(yL, yR), max(yL, yR), 0.5 * cw_p, text_override=f"STEP {int(round(abs(yL - yR)))}")

        v_db.plain_leader(ep_mm + 0.5 * brg_l, yR + ped_h + 0.5 * brg_h_R0, x_cut_out + 420.0, yR + ped_h + 220.0, f"IRC:83 BEARING ({int(brg_l)}x{int(brg_h_R0)})", side="R")
        v_db.plain_leader(-ep_mm - 0.5 * ped_l, yL + 0.5 * ped_h, -x_cut_out - 420.0, yL + ped_h + 220.0, f"M40 PEDESTAL ({int(ped_l)}x{int(ped_h)})", side="L")
        v_db.plain_leader(ej_h, y_top_deck, x_cut_out + 420.0, y_top_deck + 220.0, f"{int(ej_mm)}mm EXPANSION JOINT", side="R")
        views.append(v_db)

    return {
        "component_id": comp_entry["component_id"],
        "title": comp_entry["title"],
        "views": views,
        "bbs_rows": [],
        "compliance_rows": [],
        "steel_fab_rows": [],
    }
