# -*- coding: utf-8 -*-
"""CMP-01: Universal Submission-Grade Any-Span Bridge GAD (Draftsman Step-by-Step v3.0 — `K-305`).

NHAI / PWD Consultant-Grade GAD Engine supporting:
  - ANY random span arrangement (`1..12` spans via `spans_m` or `spans_mm`)
  - ANY standard superstructure (`SLAB`, `BOXB`, `TBEAM`, `PSCI`, `SPLATE`)
  - `open_raft` (tapered footing + 150mm M15 PCC) OR `bored_pile` (pile cap + wave-broken piles)
  - `circular_columns` OR `wall_stadium` intermediate piers with true tapered hammerhead pier caps
  - Abutments with dirt wall, 300x300 corbel, 3500mm approach slabs, 600mm honeycomb filter media & return walls
  - Full Split Plan (Half Top Plan w/ crash barriers, lane arrow, spouts + Half Foundation & Girder Framing Plan)
  - Enlarged Transverse Section `1-1` w/ true flared T-Beam girders, 2.5% crossfall, M40 NJ barriers, bearings & pier cap
  - Optional `show_stone_pitching` (STRICTLY OPT-IN, default False!)
  - 100% native `LWPOLYLINE` + `DIMENSION` + `LEADER`, ZERO loose `LINE`s, ZERO `ACI 2`, `$LWDISPLAY=0`, synchronous `.DXF` + `.LSP`!
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from sheet_templates_lib.sheet_cad_engine import ConsultantSheet


def _choose_gad_scale(total_bridge_len_mm: float, avail_w_mm: float = 440.0) -> float:
    for sc in (75.0, 100.0, 125.0, 150.0, 200.0, 250.0, 300.0, 400.0, 500.0):
        if (total_bridge_len_mm / sc) <= avail_w_mm:
            return sc
    return 600.0


def _draw_north_arrow(vp, cx: float, cy: float, r_paper: float = 5.5) -> None:
    """Draws a crisp vector North Arrow monogram inside viewport `vp`."""
    r = vp.p(r_paper)
    vp.circle(cx, cy, r, layer="CONC_EDGE")
    vp.filled_poly([(cx, cy + r), (cx - 0.36 * r, cy - 0.25 * r), (cx, cy)], layer="ANNO_FILL")
    vp.poly([(cx, cy + r), (cx + 0.36 * r, cy - 0.25 * r), (cx, cy), (cx, cy + r)], closed=True, layer="CONC_CUT")
    vp.seg(cx, cy - r, cx, cy, layer="CONC_EDGE")
    vp.text(cx, cy + r + vp.p(1.4), "N", h_paper=2.8, layer="TEXT_BOLD", align="BC")


def _draw_water_ripples(vp, cx: float, y_hfl: float) -> None:
    """Draws classic Indian hydraulic H.F.L. inverted triangle + 3 decreasing water ripple lines."""
    tw = vp.p(2.4)
    th = vp.p(2.0)
    vp.poly([(cx, y_hfl), (cx - 0.5 * tw, y_hfl + th), (cx + 0.5 * tw, y_hfl + th)], closed=True, layer="CONC_EDGE")
    for k, frac in enumerate((1.0, 0.68, 0.38), start=1):
        yw = y_hfl - k * vp.p(0.85)
        hw = 0.72 * tw * frac
        vp.seg(cx - hw, yw, cx + hw, yw, layer="CONC_FINE")


def build_cmp_01_gad_bridge(
    spec: dict[str, Any],
    out_dir: Path,
    stem: str = "CMP01_Bridge_GAD",
    *,
    dpi: int = 300,
) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    bt = str(spec.get("bridge_type", "TBEAM")).upper()
    if spec.get("spans_mm"):
        spans_mm = [float(s) for s in spec["spans_mm"]]
    elif spec.get("spans_m"):
        spans_mm = [float(s) * 1000.0 for s in spec["spans_m"]]
    else:
        spans_mm = [18000.0, 18000.0]
    n_spans = len(spans_mm)
    tot_L = sum(spans_mm)
    W_deck = float(spec.get("overall_width_mm", spec.get("deck_width_mm", 12000.0)))
    W_cw = float(spec.get("carriageway_mm", max(5500.0, W_deck - 1000.0)))
    side_w = max(450.0, 0.5 * (W_deck - W_cw))
    cb_w = min(500.0, side_w)
    fp_w = max(0.0, side_w - cb_w)   # Raised pedestrian footpath width if side_w > 500mm!
    cb_h = float(spec.get("crash_barrier_h_mm", 950.0))
    t_wc = float(spec.get("wearing_coat_mm", 65.0))
    t_deck = float(spec.get("deck_slab_mm", 220.0 if bt != "SLAB" else max(450.0, round(spans_mm[0] / 15.0 / 25.0) * 25.0)))
    d_gir = float(spec.get("d_girder_mm", 0.0 if bt in ("SLAB", "BOXB") else max(950.0, round(max(spans_mm) / 12.0 / 50.0) * 50.0)))
    n_girders = int(spec.get("n_girders", 0 if bt in ("SLAB", "BOXB") else max(3, min(6, int(round(W_deck / 2650.0))))))
    b_web = float(spec.get("b_web_mm", 350.0))
    b_bulb = float(spec.get("b_bulb_mm", 550.0 if bt in ("TBEAM", "PSCI") else 450.0))
    is_pile = str(spec.get("foundation_type", "open_raft")).lower().startswith(("pile", "bored"))
    pier_style = str(spec.get("pier_style", "circular_columns")).lower()
    is_circ_pier = "circ" in pier_style or "col" in pier_style
    show_pitch = bool(spec.get("show_stone_pitching", False))
    skew_deg = float(spec.get("skew_deg", 0.0))
    fck = int(spec.get("fck_mpa", 35))
    fy = int(spec.get("fy_mpa", 500))
    seismic_zone = str(spec.get("seismic_zone", "ZONE III (IRC:6-2017)"))

    # Vertical RL Matrix (m)
    frl = float(spec.get("frl_m", 108.500))
    hfl = spec.get("hfl_m", 104.200)
    gl = float(spec.get("gl_m", 102.200))
    bed = float(spec.get("bed_m", 100.500))
    scour = spec.get("scour_m", 97.500 if hfl is not None else None)
    fdn_top = float(spec.get("fdn_top_m", bed - (1.8 if is_pile else 2.2)))
    cap_thk = float(spec.get("fdn_thk_mm", 1500.0 if is_pile else 1100.0))
    fdn_bot = fdn_top - cap_thk / 1000.0
    pile_dia = float(spec.get("pile_dia_mm", 1000.0))
    pile_len = float(spec.get("pile_len_mm", 16000.0))

    def _y(rl_m: float) -> float:
        return (float(rl_m) - fdn_bot) * 1000.0

    y_frl = _y(frl)
    y_deck_bot = y_frl - t_wc - t_deck
    y_soff = y_deck_bot - d_gir
    soff_m = frl - (t_wc + t_deck + d_gir) / 1000.0
    y_gl = _y(gl)
    y_bed = _y(bed)
    y_fdn_top = _y(fdn_top)
    y_fdn_bot = 0.0
    brg_h = 260.0 if bt not in ("SLAB", "BOXB") else 50.0
    ped_h = 240.0 if bt not in ("SLAB", "BOXB") else 0.0
    y_cap_top = y_soff - brg_h - ped_h
    cap_h = 900.0 if bt != "BOXB" else 0.0
    cap_tip_h = 520.0
    abut_w = 1100.0
    pier_w = 1200.0
    foot_l = 5200.0 if is_pile else 6200.0
    ap_L = 3500.0
    ret_L = 3500.0
    filter_w = 600.0

    # Auto-Scale based on total bridge length + approaches + left RL margin
    overall_span_for_scale = tot_L + 2.0 * (foot_l + ap_L + 2400.0)
    sc_main = _choose_gad_scale(overall_span_for_scale, avail_w_mm=435.0)
    sc_sec = 50.0 if W_deck <= 10800.0 else (60.0 if W_deck <= 13500.0 else 75.0)

    sheet = ConsultantSheet(sheet_id=f"CMP01_GAD_{bt}_{n_spans}S", paper="A1", base_scale=sc_main)

    # Align Elevation & Plan vertically along X inside Left Zone [20 .. 548 mm]
    x_origin_paper = 285.0 - 0.5 * (tot_L / sc_main)
    x_origin_paper = max(92.0, min(195.0, x_origin_paper))

    # =========================================================================
    # VIEW 1: LONGITUDINAL ELEVATION (Top-Left, Auto-Scaled 1:sc_main)
    # =========================================================================
    y_el_paper = 408.0 if is_pile else 388.0
    v_el = sheet.add_viewport(
        "GAD_Longitudinal_Elevation",
        origin_paper_mm=(x_origin_paper, y_el_paper),
        view_scale=sc_main,
        crop_box_paper_mm=(12.0, 316.0, 548.0, 578.0),
    )

    sup_xs: list[tuple[float, str]] = [(0.0, "A1")]
    acc = 0.0
    for i, Ls in enumerate(spans_mm):
        acc += Ls
        sup_xs.append((acc, "A2" if i == n_spans - 1 else f"P{i+1}"))

    # Ground / Embankment / River Bed Profile
    x_L_end = -(foot_l * 0.5 + ap_L + 2200.0)
    x_R_end = tot_L + (foot_l * 0.5 + ap_L + 2200.0)
    x_toe_L = min(0.22 * spans_mm[0], 3200.0)
    x_toe_R = tot_L - min(0.22 * spans_mm[-1], 3200.0)
    bed_pts = [
        (x_L_end, y_gl),
        (-0.5 * abut_w - 400.0, y_gl),
        (x_toe_L, y_bed),
        (x_toe_R, y_bed),
        (tot_L + 0.5 * abut_w + 400.0, y_gl),
        (x_R_end, y_gl),
    ]
    v_el.poly(bed_pts, closed=False, layer="CONC_EDGE")
    v_el.earth_ground_symbol(0.5 * tot_L, y_bed)
    v_el.earth_ground_symbol(x_L_end + 1400.0, y_gl)
    v_el.earth_ground_symbol(x_R_end - 1400.0, y_gl)
    v_el.zig_zag_break(x_L_end, y_fdn_bot - 800.0, x_L_end, y_frl + cb_h + 700.0)
    v_el.zig_zag_break(x_R_end, y_fdn_bot - 800.0, x_R_end, y_frl + cb_h + 700.0)

    # Hydraulic Lines: HFL + Water Ripples + Scour Level
    if hfl is not None:
        y_hfl = _y(float(hfl))
        v_el.centerline(0.0, y_hfl, tot_L, y_hfl)
        hx_lbl = 0.5 * spans_mm[0] if n_spans >= 2 else 0.5 * tot_L
        _draw_water_ripples(v_el, hx_lbl - v_el.p(13.0), y_hfl)
        v_el.text(hx_lbl + v_el.p(1.5), y_hfl + v_el.p(1.0), f"H.F.L. = {float(hfl):.3f} m", h_paper=1.85, layer="TEXT_BOLD", align="BC")
    if scour is not None:
        y_sc = _y(float(scour))
        v_el.seg(0.04 * tot_L, y_sc, 0.96 * tot_L, y_sc, layer="CONC_HIDDEN")
        sx_lbl = 0.5 * spans_mm[0] if n_spans >= 2 else 0.5 * tot_L
        y_sc_txt = y_sc + v_el.p(1.2) if y_sc <= y_fdn_bot + 500.0 else (y_sc - v_el.p(1.3))
        v_el.text(sx_lbl, y_sc_txt, f"MAX. SCOUR LVL. = {float(scour):.3f} m", h_paper=1.70, align="BC" if y_sc <= y_fdn_bot + 500.0 else "TC")

    # Draw Superstructure Spans (Crash Barrier + Wearing Coat + Deck + T-Girder Web + Diaphragms + Bearings + Exp Joints)
    x_sp = 0.0
    for idx, Ls in enumerate(spans_mm):
        # M40 Crash barrier elevation (with double horizontal ridge lines)
        v_el.rect(x_sp + 20.0, y_frl, Ls - 40.0, cb_h, layer="CONC_EDGE")
        v_el.seg(x_sp + 20.0, y_frl + 250.0, x_sp + Ls - 20.0, y_frl + 250.0, layer="CONC_FINE")
        v_el.seg(x_sp + 20.0, y_frl + cb_h - 140.0, x_sp + Ls - 20.0, y_frl + cb_h - 140.0, layer="CONC_FINE")
        # Wearing coat + Deck slab
        v_el.rect(x_sp + 20.0, y_frl - t_wc, Ls - 40.0, t_wc, layer="CONC_FINE")
        v_el.rect(x_sp + 20.0, y_deck_bot, Ls - 40.0, t_deck, layer="CONC_CUT")
        # Longitudinal girder + end/intermediate cross-girder diaphragms
        if d_gir > 0.0:
            v_el.rect(x_sp + 35.0, y_soff, Ls - 70.0, d_gir, layer="CONC_CUT")
            # Bottom bulb flange line on TBEAM / PSCI
            if bt in ("TBEAM", "PSCI"):
                v_el.seg(x_sp + 35.0, y_soff + 240.0, x_sp + Ls - 35.0, y_soff + 240.0, layer="CONC_FINE")
            # End diaphragms & intermediate diaphragms (dashed hidden rectangles inside girder)
            e_b = max(450.0, min(650.0, 0.03 * Ls))
            for xd in (x_sp + e_b, x_sp + Ls - e_b):
                v_el.rect(xd - 175.0, y_soff + 150.0, 350.0, d_gir - 150.0, layer="CONC_HIDDEN")
            n_int_d = 1 if Ls <= 20000.0 else 2
            for k in range(1, n_int_d + 1):
                xm = x_sp + Ls * k / (n_int_d + 1.0)
                v_el.rect(xm - 150.0, y_soff + 200.0, 300.0, d_gir - 200.0, layer="CONC_HIDDEN")
            # Pedestals + Authentic Spherical / Elastomeric Bearings
            for xb in (x_sp + e_b, x_sp + Ls - e_b):
                v_el.rect(xb - 360.0, y_cap_top, 720.0, ped_h, layer="CONC_EDGE")
                v_el.spherical_bearing_icon(xb, y_cap_top + ped_h, brg_h, w_brg=520.0)
        # Expansion joint strip-seal boxes at span start & end
        v_el.strip_seal_joint_boxes(x_sp, y_frl, 40.0, 160.0)
        if idx == n_spans - 1:
            v_el.strip_seal_joint_boxes(x_sp + Ls, y_frl, 40.0, 160.0)
        x_sp += Ls

    # Approach Slabs (3500 x 300mm) + Approach Embankment Road Line
    x_ap_L0 = -(0.5 * abut_w + 350.0 + 300.0) - ap_L
    x_ap_R0 = tot_L + (0.5 * abut_w + 350.0 + 300.0)
    v_el.rect(x_ap_L0, y_frl - 300.0, ap_L, 300.0, layer="CONC_CUT")
    v_el.rect(x_ap_R0, y_frl - 300.0, ap_L, 300.0, layer="CONC_CUT")
    v_el.seg(x_L_end, y_frl, x_ap_L0, y_frl, layer="CONC_EDGE")
    v_el.seg(x_ap_R0 + ap_L, y_frl, x_R_end, y_frl, layer="CONC_EDGE")

    # Optional Stone Pitching (STRICTLY OPT-IN!)
    if show_pitch:
        v_el.stone_pitching_band((-0.5 * abut_w - 400.0, y_gl), (x_toe_L, y_bed), nx_down=0.0, ny_down=-1.0, pitch_thk=300.0, bed_thk=150.0)
        v_el.stone_pitching_band((x_toe_R, y_bed), (tot_L + 0.5 * abut_w + 400.0, y_gl), nx_down=0.0, ny_down=-1.0, pitch_thk=300.0, bed_thk=150.0)

    # Draw Every Support (Abutments A1/A2 w/ Corbel + Filter Media + Return Walls, Intermediate Tapered Piers P1..Pn-1)
    for sx, tag in sup_xs:
        is_abut = tag in ("A1", "A2")
        w_st = abut_w if is_abut else pier_w
        dir_back = -1.0 if tag == "A1" else (1.0 if tag == "A2" else 0.0)
        p_vis = min(pile_len * 0.36, 4200.0)
        v_el.centerline(sx, y_fdn_bot - (p_vis + 450.0 if is_pile else 1100.0), sx, y_frl + cb_h + v_el.p(9.5))
        v_el.oval_grid_bubble(sx, y_frl + cb_h + v_el.p(13.5), tag)

        if is_abut:
            # Abutment Stem + Cap + Dirt Wall + 300x300 Corbel + Return Wall + 600mm Honeycomb Filter Media
            v_el.rect(sx - 0.5 * w_st, y_fdn_top, w_st, y_cap_top - cap_h - y_fdn_top, layer="CONC_CUT")
            cap_w_el = w_st + 700.0
            v_el.rect(sx - 0.5 * cap_w_el, y_cap_top - cap_h, cap_w_el, cap_h, layer="CONC_CUT")
            x_back_face = sx + dir_back * (0.5 * cap_w_el)
            dw_x = x_back_face if dir_back < 0 else (x_back_face - 320.0)
            v_el.rect(dw_x, y_cap_top, 320.0, y_frl - y_cap_top, layer="CONC_CUT")
            # 300x300 Corbel on earth face of dirt wall supporting approach slab
            cx0 = x_back_face + dir_back * 300.0
            v_el.poly([
                (x_back_face, y_frl - 300.0), (cx0, y_frl - 300.0),
                (cx0, y_frl - 600.0), (x_back_face, y_frl - 750.0),
            ], closed=True, layer="CONC_CUT")
            # Return wall (cantilever profile behind abutment)
            rw_x_end = x_back_face + dir_back * ret_L
            v_el.poly([
                (x_back_face, y_frl), (rw_x_end, y_frl),
                (rw_x_end, y_gl - 400.0), (x_back_face, y_fdn_top + 400.0),
            ], closed=True, layer="CONC_EDGE")
            # 600mm Granular Filter Media behind abutment wall
            fx_in = sx + dir_back * (0.5 * w_st)
            fx_out = fx_in + dir_back * filter_w
            f_poly = [(fx_in, y_fdn_top), (fx_out, y_fdn_top), (fx_out, y_cap_top - cap_h), (fx_in, y_cap_top - cap_h)]
            v_el.poly(f_poly, closed=True, layer="CONC_FINE")
            v_el.honeycomb_filter_hatch(f_poly, hex_r_mm=160.0)
        else:
            # Intermediate Pier Shaft + Authentic Tapered Hammerhead Pier Cap!
            v_el.rect(sx - 0.5 * w_st, y_fdn_top, w_st, y_cap_top - cap_h - y_fdn_top, layer="CONC_CUT")
            cap_w_el = w_st + 1250.0
            v_el.poly([
                (sx - 0.5 * w_st, y_cap_top - cap_h), (sx + 0.5 * w_st, y_cap_top - cap_h),
                (sx + 0.5 * cap_w_el, y_cap_top - cap_tip_h), (sx + 0.5 * cap_w_el, y_cap_top),
                (sx - 0.5 * cap_w_el, y_cap_top), (sx - 0.5 * cap_w_el, y_cap_top - cap_tip_h),
            ], closed=True, layer="CONC_CUT")

        # Foundation: Bored Pile Cap + Piles OR Tapered Open/Raft Footing + 150mm M15 PCC
        f_w = foot_l if is_abut else (foot_l - 700.0)
        if is_pile:
            v_el.rect(sx - 0.5 * f_w, y_fdn_bot, f_w, cap_thk, layer="CONC_CUT")
            v_el.sand_stipple_rect(sx - 0.5 * f_w - 150.0, y_fdn_bot - 150.0, f_w + 300.0, 150.0)
            n_p_rows = 3 if is_abut else 2
            p_span = f_w - 2.0 * (0.5 * pile_dia + 250.0)
            for ri in range(n_p_rows):
                px = sx - 0.5 * p_span + (ri * p_span / max(1, n_p_rows - 1))
                v_el.rect(px - 0.5 * pile_dia, y_fdn_bot - p_vis, pile_dia, p_vis, layer="CONC_CUT")
                v_el.pile_wave_break(px, y_fdn_bot - 0.55 * p_vis, pile_dia)
        else:
            # Tapered open footing (stepped base + sloped top haunch to shaft!)
            h_toe = 0.55 * cap_thk
            v_el.poly([
                (sx - 0.5 * f_w, y_fdn_bot), (sx + 0.5 * f_w, y_fdn_bot),
                (sx + 0.5 * f_w, y_fdn_bot + h_toe), (sx + 0.5 * w_st + 250.0, y_fdn_top),
                (sx - 0.5 * w_st - 250.0, y_fdn_top), (sx - 0.5 * f_w, y_fdn_bot + h_toe),
            ], closed=True, layer="CONC_CUT")
            v_el.sand_stipple_rect(sx - 0.5 * f_w - 150.0, y_fdn_bot - 150.0, f_w + 300.0, 150.0)

    # Section Cut Line 1-1 on Elevation (through Span 1 at 0.35 * span 1)
    x_sec1 = 0.36 * spans_mm[0]
    v_el.centerline(x_sec1, y_soff - 950.0, x_sec1, y_frl + cb_h + 1150.0)
    v_el.section_cut_arrow(x_sec1, y_frl + cb_h + 950.0, "1", dir_dx=1.0, dir_dy=0.0, tail_len_paper=5.0, scale_mult=0.82)
    v_el.section_cut_arrow(x_sec1, y_soff - 750.0, "1", dir_dx=1.0, dir_dy=0.0, tail_len_paper=5.0, scale_mult=0.82)

    # Clean Plain Leaders on Elevation (no circular mark bubbles on GAD per K-285!)
    v_el.leader(x_ap_L0 + 0.5 * ap_L, y_frl - 150.0, x_ap_L0 - v_el.p(1.5), y_frl + cb_h + v_el.p(9.5), "APPROACH SLAB 3500x300", side="L", h_paper=1.75)
    v_el.leader(tot_L - 0.34 * spans_mm[-1], y_frl + cb_h, tot_L - 0.42 * spans_mm[-1], y_frl + cb_h + v_el.p(8.5), "M40 NJ CRASH BARRIER", side="L", h_paper=1.75)
    v_el.leader(tot_L + 0.5 * abut_w + 300.0, y_fdn_top + 1200.0, x_R_end + v_el.p(2.0), y_fdn_top + 1800.0, "600mm FILTER MEDIA", side="R", h_paper=1.75)
    v_el.leader(tot_L + 0.5 * foot_l, y_fdn_bot - 75.0, x_R_end + v_el.p(2.0), y_fdn_bot - 600.0, "150mm M15 PCC BED", side="R", h_paper=1.75)

    # Elevation Dimension Chains (Top spans + Overall) & Left Datum RL Flags
    x_sp = 0.0
    for Ls in spans_mm:
        v_el.dim_h(x_sp, x_sp + Ls, y_frl + cb_h + v_el.p(21.0), y_frl + cb_h, y_frl + cb_h)
        x_sp += Ls
    v_el.dim_h(0.0, tot_L, y_frl + cb_h + v_el.p(29.0), y_frl + cb_h, y_frl + cb_h)
    x_rl_col = x_L_end - v_el.p(13.0)
    v_el.level_flag(x_L_end, x_rl_col, y_frl, "F.R.L.", f"{frl:.3f}m", h_paper=2.0)
    v_el.level_flag(x_L_end, x_rl_col, y_soff, "SOFFIT", f"{soff_m:.3f}m", h_paper=2.0)
    v_el.level_flag(x_L_end, x_rl_col, y_gl, "G.L.", f"{gl:.3f}m", h_paper=2.0)
    v_el.level_flag(x_L_end, x_rl_col, y_fdn_bot, "FDN.LVL.", f"{fdn_bot:.3f}m", h_paper=2.0)

    v_el.view_title(
        0.5 * tot_L,
        y_fdn_bot - (min(pile_len * 0.36, 4200.0) + 1200.0 if is_pile else 1600.0) - v_el.p(8.5),
        f"LONGITUDINAL ELEVATION OF PROPOSED {bt} BRIDGE ({'BORED PILE' if is_pile else 'OPEN/RAFT'} FDN.)",
        f"SCALE 1:{int(sc_main)}  |  SPANS: {' + '.join(f'{s/1000:.2f}m' for s in spans_mm)}  |  TOTAL LENGTH = {tot_L/1000:.2f}m",
    )

    # =========================================================================
    # VIEW 2: SPLIT HALF-TOP / HALF-FOUNDATION & FRAMING PLAN (Bottom-Left)
    # =========================================================================
    v_pl = sheet.add_viewport(
        "GAD_Split_Plan",
        origin_paper_mm=(x_origin_paper, 176.0),
        view_scale=sc_main,
        crop_box_paper_mm=(12.0, 56.0, 548.0, 308.0),
    )
    half_W = 0.5 * W_deck
    half_CW = 0.5 * W_cw
    v_pl.centerline(x_L_end, 0.0, x_R_end, 0.0)

    # --- UPPER HALF: HALF TOP PLAN (CARRIAGEWAY, CRASH BARRIER, SPOUTS, EXP JOINTS, APPROACH SLABS) ---
    v_pl.poly([(0.0, 0.0), (tot_L, 0.0), (tot_L, half_W), (0.0, half_W)], closed=True, layer="CONC_CUT")
    v_pl.seg(0.0, half_CW, tot_L, half_CW, layer="CONC_CUT")
    if fp_w > 50.0:
        v_pl.seg(0.0, half_W - cb_w, tot_L, half_W - cb_w, layer="CONC_EDGE")
    # Crash barrier hatched strip along outer edge (strictly cb_w = 500mm!)
    v_pl.ansi31_hatch_poly([(0.0, half_W - cb_w), (tot_L, half_W - cb_w), (tot_L, half_W), (0.0, half_W)], pitch_paper=2.4)
    # Traffic lane centerline & clear span-centered plan title (never touching Pier P1!)
    v_pl.centerline(1200.0, 0.5 * half_CW, tot_L - 1200.0, 0.5 * half_CW)
    x_pl_lbl = (tot_L - 0.5 * spans_mm[-1]) if (n_spans % 2 == 0) else (0.5 * tot_L)
    v_pl.text(x_pl_lbl, 0.72 * half_CW, "HALF TOP PLAN (CARRIAGEWAY & M40 CRASH BARRIER)", h_paper=1.80, layer="TEXT_BOLD", align="MC")
    # Drainage spouts @ ~4500 c/c along kerb
    x_dr = 2500.0
    while x_dr <= tot_L - 2000.0:
        v_pl.circle(x_dr, half_CW - 180.0, 120.0, layer="CONC_EDGE")
        x_dr += 4500.0
    # Expansion joint lines across top plan at all supports
    for sx, _ in sup_xs:
        v_pl.seg(sx - 20.0, 0.0, sx - 20.0, half_W, layer="CONC_EDGE")
        v_pl.seg(sx + 20.0, 0.0, sx + 20.0, half_W, layer="CONC_EDGE")
    # Approach slabs in Top Plan (upper half) + Return wall outlines
    v_pl.rect(-ap_L - 400.0, 0.0, ap_L, half_CW, layer="CONC_CUT")
    v_pl.rect(tot_L + 400.0, 0.0, ap_L, half_CW, layer="CONC_CUT")
    v_pl.rect(-ret_L - 400.0, half_CW, ret_L, 450.0, layer="CONC_CUT")
    v_pl.rect(tot_L + 400.0, half_CW, ret_L, 450.0, layer="CONC_CUT")

    # --- LOWER HALF: HALF FOUNDATION & GIRDER FRAMING PLAN ---
    v_pl.poly([(0.0, 0.0), (tot_L, 0.0), (tot_L, -half_W), (0.0, -half_W)], closed=True, layer="CONC_HIDDEN")
    # Longitudinal T-Girder dashed webs & cross-girder diaphragms in lower half!
    if n_girders >= 2 and d_gir > 0.0:
        g_span_w = W_deck - 2.0 * max(1100.0, cb_w + 650.0)
        g_ys = [-0.5 * g_span_w + gi * (g_span_w / max(1, n_girders - 1)) for gi in range(n_girders)]
        for gy in g_ys:
            if gy < -50.0:
                v_pl.seg(0.0, gy - 0.5 * b_web, tot_L, gy - 0.5 * b_web, layer="CONC_HIDDEN")
                v_pl.seg(0.0, gy + 0.5 * b_web, tot_L, gy + 0.5 * b_web, layer="CONC_HIDDEN")
        x_sp = 0.0
        for Ls in spans_mm:
            e_b = max(450.0, min(650.0, 0.03 * Ls))
            n_int_d = 1 if Ls <= 20000.0 else 2
            d_xs = [x_sp + e_b, x_sp + Ls - e_b] + [x_sp + Ls * k / (n_int_d + 1.0) for k in range(1, n_int_d + 1)]
            for xd in d_xs:
                v_pl.rect(xd - 150.0, -half_W + 400.0, 300.0, half_W - 400.0, layer="CONC_HIDDEN")
            x_sp += Ls

    # Footings / Pile Caps + Pier/Abutment Shafts + Return Walls in lower half
    for sx, tag in sup_xs:
        is_abut = tag in ("A1", "A2")
        f_w = foot_l if is_abut else (foot_l - 700.0)
        f_b = W_deck + 1400.0
        v_pl.rect(sx - 0.5 * f_w, -0.5 * f_b, f_w, 0.5 * f_b, layer="CONC_CUT")
        if is_abut:
            v_pl.rect(sx - 0.5 * abut_w, -half_W, abut_w, half_W, layer="CONC_EDGE")
            dir_b = -1.0 if tag == "A1" else 1.0
            rx0 = sx - 0.5 * abut_w - ret_L if dir_b < 0 else sx + 0.5 * abut_w
            v_pl.rect(rx0, -half_W, ret_L, 450.0, layer="CONC_EDGE")
        else:
            if is_circ_pier:
                # Circular column footprint(s) in lower half
                v_pl.circle(sx, -0.32 * half_W, 0.5 * pier_w, layer="CONC_EDGE")
            else:
                v_pl.rect(sx - 0.5 * pier_w, -0.85 * half_W, pier_w, 0.85 * half_W, layer="CONC_EDGE")
        if is_pile:
            n_pr = 3 if is_abut else 2
            n_pc = max(2, int(round(0.5 * f_b / (2.8 * pile_dia))))
            p_sx = f_w - 2.0 * (0.5 * pile_dia + 250.0)
            p_sy = 0.5 * f_b - (0.5 * pile_dia + 400.0)
            for ri in range(n_pr):
                px = sx - 0.5 * p_sx + (ri * p_sx / max(1, n_pr - 1))
                for ci in range(n_pc):
                    py = -450.0 - ci * (p_sy / max(1, n_pc - 1))
                    v_pl.circle(px, py, 0.5 * pile_dia, layer="CONC_EDGE")

    v_pl.text(x_pl_lbl, -0.68 * half_CW, f"HALF FOUNDATION & {bt} FRAMING PLAN", h_paper=1.80, layer="TEXT_BOLD", align="MC")

    # Section Cut 1-1 across Plan + North Arrow + Right Width Dimensions (cleanly OUTSIDE right approach slab!)
    v_pl.centerline(x_sec1, -half_W - 1400.0, x_sec1, half_W + 1400.0)
    v_pl.section_cut_arrow(x_sec1, half_W + 1100.0, "1", dir_dx=1.0, dir_dy=0.0, tail_len_paper=5.0, scale_mult=0.82)
    v_pl.section_cut_arrow(x_sec1, -half_W - 1100.0, "1", dir_dx=1.0, dir_dy=0.0, tail_len_paper=5.0, scale_mult=0.82)
    _draw_north_arrow(v_pl, x_L_end + v_pl.p(9.0), half_W - v_pl.p(2.0), r_paper=5.2)

    x_pl_dim_base = tot_L + ap_L + 400.0
    v_pl.dim_v(x_pl_dim_base + v_pl.p(13.0), -half_W, half_W, tot_L, tot_L)
    v_pl.dim_v(x_pl_dim_base + v_pl.p(6.5), -half_CW, half_CW, tot_L, tot_L)
    v_pl.view_title(0.5 * tot_L, -half_W - v_pl.p(20.0), "PLAN (HALF TOP PLAN / HALF FOUNDATION & FRAMING PLAN)", f"SCALE 1:{int(sc_main)}  |  OVERALL WIDTH = {W_deck/1000:.2f}m | CARRIAGEWAY = {W_cw/1000:.2f}m | SKEW = {skew_deg:.1f} DEG")

    # =========================================================================
    # VIEW 3 (Right Upper): TYPICAL TRANSVERSE CROSS-SECTION 1-1 (Enlarged 1:sc_sec)
    # =========================================================================
    v_xs = sheet.add_viewport(
        "GAD_Transverse_Section",
        origin_paper_mm=(692.0, 412.0),
        view_scale=sc_sec,
        crop_box_paper_mm=(554.0, 326.0, 830.0, 578.0),
    )
    cam_dy = 0.025 * half_CW
    y_dk_b = d_gir
    y_dk_t = d_gir + t_deck
    # Deck slab with 2.5% two-way crossfall + Wearing Coat 65mm band
    deck_pts = [
        (-half_W, y_dk_b), (-half_W, y_dk_t), (-half_CW, y_dk_t),
        (0.0, y_dk_t + cam_dy), (half_CW, y_dk_t),
        (half_W, y_dk_t), (half_W, y_dk_b),
    ]
    v_xs.poly(deck_pts, closed=True, layer="CONC_CUT")
    v_xs.ansi31_hatch_poly(deck_pts, pitch_paper=2.4)
    # Wearing coat strip across carriageway
    wc_pts = [(-half_CW, y_dk_t), (0.0, y_dk_t + cam_dy), (half_CW, y_dk_t), (half_CW, y_dk_t + t_wc), (0.0, y_dk_t + cam_dy + t_wc), (-half_CW, y_dk_t + t_wc)]
    v_xs.poly(wc_pts, closed=True, layer="CONC_EDGE")
    v_xs.text(-0.45 * half_CW, y_dk_t + cam_dy + t_wc + v_xs.p(2.2), "2.5% CAMBER", h_paper=1.65, align="BC")
    v_xs.text(0.45 * half_CW, y_dk_t + cam_dy + t_wc + v_xs.p(2.2), "2.5% CAMBER", h_paper=1.65, align="BC")

    # Authentic M40 NJ Double-Slope Crash Barriers (STRICT 500mm width! Plus optional raised footpath if fp_w > 50mm!)
    for side in (-1.0, 1.0):
        x_out = side * half_W
        x_cw_edge = side * half_CW
        if fp_w > 50.0:
            # Raised Pedestrian Footpath (+225mm kerb) + Outer 500mm Crash Barrier / Parapet
            x_cb_in = x_out - side * cb_w
            fp_pts = [(x_cw_edge, y_dk_t), (x_cb_in, y_dk_t), (x_cb_in, y_dk_t + 225.0), (x_cw_edge, y_dk_t + 225.0)]
            v_xs.poly(fp_pts, closed=True, layer="CONC_CUT")
            v_xs.ansi31_hatch_poly(fp_pts, pitch_paper=2.4)
            x_in = x_cb_in
            y_base_cb = y_dk_t
        else:
            x_in = x_cw_edge
            y_base_cb = y_dk_t
        w_cb = abs(x_out - x_in)
        cb_pts = [
            (x_out, y_base_cb),
            (x_in, y_base_cb),
            (x_in, y_base_cb + 100.0),
            (x_in + side * 0.34 * w_cb, y_base_cb + 325.0),
            (x_out - side * 175.0, y_base_cb + cb_h),
            (x_out, y_base_cb + cb_h),
        ]
        v_xs.poly(cb_pts, closed=True, layer="CONC_CUT")
        v_xs.ansi31_hatch_poly(cb_pts, pitch_paper=1.9)

    # True Flared RCC T-Beam / PSC Girders + Intermediate Diaphragm + Bearings + Tapered Pier Cap Preview!
    g_xs: list[float] = []
    if n_girders >= 2 and d_gir > 0.0:
        ovh_g = float(spec.get("overhang_mm", max(1200.0, min(1600.0, round(0.125 * W_deck / 50.0) * 50.0))))
        g_span_w = W_deck - 2.0 * ovh_g
        g_xs = [-0.5 * g_span_w + gi * (g_span_w / max(1, n_girders - 1)) for gi in range(n_girders)]
        # Dashed cross-girder diaphragm spanning between outer girders
        v_xs.rect(g_xs[0] + 0.5 * b_web, 220.0, g_xs[-1] - g_xs[0] - b_web, d_gir - 220.0, layer="CONC_HIDDEN")
        h_blb = min(240.0, 0.18 * d_gir)
        h_spl = 140.0
        for gx in g_xs:
            if bt in ("TBEAM", "PSCI"):
                hw_w = 0.5 * b_web
                hw_b = 0.5 * b_bulb
                hw_t = hw_w + 150.0
                g_poly = [
                    (gx - hw_b, 0.0), (gx + hw_b, 0.0), (gx + hw_b, h_blb),
                    (gx + hw_w, h_blb + h_spl), (gx + hw_w, d_gir - 150.0),
                    (gx + hw_t, d_gir), (gx - hw_t, d_gir),
                    (gx - hw_w, d_gir - 150.0), (gx - hw_w, h_blb + h_spl), (gx - hw_b, h_blb),
                ]
                v_xs.poly(g_poly, closed=True, layer="CONC_CUT")
                v_xs.ansi31_hatch_poly(g_poly, pitch_paper=2.2)
            else:
                v_xs.rect(gx - 0.5 * b_web, 0.0, b_web, d_gir, layer="CONC_CUT")
            v_xs.centerline(gx, -brg_h - ped_h - 350.0, gx, y_dk_t + 350.0)
            # Bearing + Pedestal under every girder
            v_xs.spherical_bearing_icon(gx, -brg_h, brg_h, w_brg=440.0)
            v_xs.rect(gx - 320.0, -brg_h - ped_h, 640.0, ped_h, layer="CONC_EDGE")

        # Tapered Pier Cap Preview below Pedestals (shows complete load path!)
        y_pc_t = -brg_h - ped_h
        y_pc_b = y_pc_t - 950.0
        y_pc_tip = y_pc_t - 520.0
        cap_hl = 0.5 * g_span_w + 750.0
        sh_hl = 0.5 * g_span_w - 250.0
        v_xs.poly([
            (-cap_hl, y_pc_t), (cap_hl, y_pc_t), (cap_hl, y_pc_tip),
            (sh_hl, y_pc_b), (-sh_hl, y_pc_b), (-cap_hl, y_pc_tip),
        ], closed=True, layer="CONC_EDGE")
        if is_circ_pier:
            for px_c in (-0.55 * sh_hl, 0.55 * sh_hl):
                v_xs.rect(px_c - 480.0, y_pc_b - 950.0, 960.0, 950.0, layer="CONC_EDGE")
        else:
            v_xs.rect(-0.78 * sh_hl, y_pc_b - 950.0, 1.56 * sh_hl, 950.0, layer="CONC_EDGE")
        y_xs_bot = y_pc_b - 950.0
    else:
        y_xs_bot = 0.0

    # Complete Multi-Tier Closed Associative Dimensions on Cross-Section 1-1!
    v_xs.dim_h(-half_W, half_W, y_dk_t + cb_h + v_xs.p(15.5), y_dk_t + cb_h, y_dk_t + cb_h)
    v_xs.dim_h(-half_W, -half_CW, y_dk_t + cb_h + v_xs.p(8.5), y_dk_t + cb_h, y_dk_t + cb_h)
    v_xs.dim_h(-half_CW, half_CW, y_dk_t + cb_h + v_xs.p(8.5), y_dk_t + cb_h, y_dk_t + cb_h)
    v_xs.dim_h(half_CW, half_W, y_dk_t + cb_h + v_xs.p(8.5), y_dk_t + cb_h, y_dk_t + cb_h)
    if len(g_xs) >= 2:
        y_gd = y_xs_bot - v_xs.p(7.5)
        v_xs.dim_h(-half_W, g_xs[0], y_gd, y_dk_b, y_xs_bot)
        for i in range(len(g_xs) - 1):
            v_xs.dim_h(g_xs[i], g_xs[i + 1], y_gd, y_xs_bot, y_xs_bot)
        v_xs.dim_h(g_xs[-1], half_W, y_gd, y_xs_bot, y_dk_b)
    v_xs.dim_v(-half_W - v_xs.p(9.0), 0.0, y_dk_t, -half_W, -half_W)
    v_xs.dim_v(-half_W - v_xs.p(9.0), y_dk_t, y_dk_t + cb_h, -half_W, -half_W)
    v_xs.view_title(0.0, y_xs_bot - v_xs.p(18.5), "TYPICAL TRANSVERSE SECTION 1-1", f"SCALE 1:{int(sc_sec)}  |  {n_girders} {bt} GIRDERS | 2.5% CROSSFALL" if n_girders else f"SCALE 1:{int(sc_sec)}  (2.5% CROSSFALL)")

    # =========================================================================
    # VIEW 4 (Right Lower): DESIGN & HYDRAULIC DATA TABLE + FILTERED IRC NOTES
    # =========================================================================
    g_sp_str = f"{n_girders} NOS @ {(g_xs[1]-g_xs[0])/1000:.2f}m C/C (D={int(d_gir)}+{int(t_deck)}mm)" if len(g_xs) >= 2 else f"SOLID SLAB t={int(t_deck)}mm"
    edge_desc = f"2x{int(cb_w)}mm NJ BARRIER + 2x{int(fp_w)}mm FOOTPATH" if fp_w > 50.0 else f"2x{int(cb_w)}mm NJ BARRIER"
    sum_rows = [
        ["BRIDGE TYPE / SPANS", f"{bt} | {n_spans} SPAN(S): {'+'.join(f'{s/1000:.2f}' for s in spans_mm)} m (TOT {tot_L/1000:.2f}m)"],
        ["OVERALL / CARRIAGEWAY", f"{W_deck/1000:.2f} m / {W_cw/1000:.2f} m + {edge_desc} (SKEW {skew_deg:.1f} DEG)"],
        ["SUPERSTRUCTURE", g_sp_str],
        ["SUBSTRUCTURE / PIER", f"{'CIRCULAR MULTI-COL PIER' if is_circ_pier else 'STADIUM WALL PIER'} + WALL ABUTMENTS & RETURN WALLS"],
        ["FOUNDATION TYPE", f"{'BORED PILE Ø'+str(int(pile_dia))+'mm (L='+f'{pile_len/1000:.1f}m)' if is_pile else 'TAPERED OPEN / RAFT FOOTING'} | FDN LVL {fdn_bot:.3f}m"],
        ["KEY HYDRAULIC RLs", f"FRL {frl:.3f}m | SOFFIT {soff_m:.3f}m | HFL {float(hfl):.3f}m | BED {bed:.3f}m" if hfl is not None else f"FRL {frl:.3f}m | SOFFIT {soff_m:.3f}m | GL {gl:.3f}m"],
        ["DESIGN CODES / LOAD", f"M{fck} / Fe-{fy}D | IRC:6-2017 CLASS 70R / 2-LANE CLASS A | {seismic_zone}"],
        ["STONE PITCHING", "PROVIDED (1.5:1 SLOPE)" if show_pitch else "NOT PROVIDED (OMITTED PER PROJECT BRIEF)"],
    ]
    y_after_tbl = sheet.draw_data_table(
        556.0, 316.0,
        "SALIENT BRIDGE & HYDRAULIC PARAMETERS (VARIABLE-DRIVEN)",
        ["PARAMETER", "DESIGN SPECIFICATION"],
        [74.0, 196.0],
        sum_rows,
        row_h_mm=6.6, hdr_h_mm=6.8, h_txt=1.58,
    )
    notes = [
        f"ALL DIMENSIONS ARE IN MM AND LEVELS IN METRES. CONCRETE M{fck} (M40 FOR CRASH BARRIERS), STEEL Fe-{fy}D (IS:1786).",
        f"DESIGN CONFORMS TO IRC:5, IRC:6-2017, IRC:78-2014, IRC:83 & IRC:112-2020 ({'2 LANES CLASS A OR 1 LANE 70R' if W_cw >= 7000 else 'SINGLE LANE CLASS A'}).",
        f"FOUNDATION: {'BORED CAST-IN-SITU PILES TERMINATED AT SAFE FOUNDING STRATUM PER IRC:78 ON 150mm M15 PCC.' if is_pile else 'TAPERED OPEN/RAFT FOOTING ON 150mm M15 PCC LEVELLING COURSE AFTER SBC VERIFICATION.'}",
        "PROVIDE 600mm THICK GRANULAR FILTER MEDIA & 100mm DIA PVC WEEP HOLES @ 1000mm STAGGERED C/C BEHIND ABUTMENTS.",
        "EXPANSION JOINTS SHALL BE 40mm STRIP-SEAL TYPE (IRC:SP:69); PROVIDE 3500x300mm RCC APPROACH SLABS ON 300x300 CORBELS.",
        "PROVIDE 65mm THICK BITUMINOUS CONCRETE WEARING COAT WITH 2.5% TWO-WAY CROSSFALL & Ø100mm DRAINAGE SPOUTS @ 4.5m C/C.",
    ]
    sheet.draw_notes_block(556.0, y_after_tbl - 6.0, notes, title="GENERAL NOTES:-", max_chars=78, line_step_mm=4.1, h_txt=1.68)

    sheet.draw_consultant_frame_and_titleblock({
        "client": spec.get("client", "PWD B&R / IRRIGATION DEPARTMENT HARYANA"),
        "project": spec.get("project", f"PROPOSED {tot_L/1000:.2f}m RCC {bt} BRIDGE ({'BORED PILE' if is_pile else 'OPEN FDN.'})"),
        "consultant": spec.get("consultant", "AAKLAN INFRA CONSULTANCY"),
        "sheet_title": f"GENERAL ARRANGEMENT DRAWING (GAD)\nRCC {bt} BRIDGE — {' + '.join(f'{s/1000:.2f}m' for s in spans_mm)} ({'BORED PILE' if is_pile else 'OPEN/RAFT'} FDN.)",
        "drg_no": spec.get("drg_no", f"AIC-GAD-{bt}-{n_spans}S-01"),
        "scale": f"1:{int(sc_main)} / 1:{int(sc_sec)}",
        "rev": "R0",
    })
    res = sheet.save_and_render(out_dir, stem=stem, dpi=dpi)
    res.update({
        "component_id": "CMP-01",
        "bridge_type": bt,
        "spans_mm": spans_mm,
        "foundation_type": "bored_pile" if is_pile else "open_raft",
        "scale_main": int(sc_main),
    })
    return res
