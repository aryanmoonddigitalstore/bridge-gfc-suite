# -*- coding: utf-8 -*-
"""Full-Sheet GAD Longitudinal Elevation-Only Generator with Complete IRC Dimensions (`v2.1`).

Built for `bridge-gfc-suite` v2.1 — ingests ANY `design-line-smart-bridge-v2` Handover ZIP or JSON
and outputs a clean, zero-overlap, museum-grade **Longitudinal Elevation-Only** sheet:
  - **TRUE 1:1 mm Real-World Model Space** (`30000 mm` = literally `30000.0` units in AutoCAD!
    `DIST`, `DIMLINEAR`, `STRETCH` always measure real-world mm — NEVER scaled-down spoiled numbers!)
  - **Live `<>` Associative Dimensions (`DL_DIM_<sc>`)** with `DIMSCALE = sc_den`, `DIMLFAC = 1.0`,
    `DIMTMOVE = 2` (dragging/moving/editing ANY dimension line in AutoCAD stays crisp & auto-updates!)
  - **1-Click ISO A1 Paper Space Layout (`A1_1TO<sc>`)** with locked Viewport PLUS 1:1×sc Model Space A1 frame.
  - **100% 3D <-> 2D Component Shape Parity** reading `geometry_3d.component_shapes` (curved/chamfered
    Pier & Abutment Caps, 45-deg Approach Corbel Bracket, Sloped Return Wing Walls, Pier Column Collar,
    Chamfered Pedestals, Seismic Stoppers, PSC 3-Zone End-Block Transitions).
  - **Exact 40 mm IRC Expansion Joint** between Deck Slab/Girder end and Dirt Wall front face (auto-enforced
    even on older ZIPs where stem thickness pushed dirt wall back!).
  - **Explicit IRC:78 Cl. 709.5.3 `150 + D/2` Pile Cap Edge Margin** (`650 mm` for Dia 1000) verified & dimensioned!
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[1]
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

import ezdxf
from ezdxf.enums import TextEntityAlignment

from components_lib.cad_primitives import (
    FloatingView,
    add_paperspace_sheet_layout,
    dxf_clean_txt,
    emit_view_to_dxf_and_lsp,
    ensure_scale_dimstyle,
    init_dxf_doc,
    lsp_esc,
    lsp_footer,
    lsp_header,
    render_dxf_dark_and_white,
)
from scripts.ingest_v2_handover import load_handover_input

PAPER_MM = {"A0": (1189.0, 841.0), "A1": (841.0, 594.0), "A2": (594.0, 420.0), "A3": (420.0, 297.0)}
STD_SCALES = [25.0, 50.0, 75.0, 100.0, 125.0, 150.0, 200.0, 250.0, 300.0, 400.0, 500.0]


def _f(v: Any, d: float = 0.0) -> float:
    try:
        if v is None or v == "":
            return d
        return float(v)
    except Exception:
        return d


def _snap_scale(raw: float) -> float:
    for s in STD_SCALES:
        if s >= raw:
            return s
    return math.ceil(raw / 50.0) * 50.0


def _dline(msp: Any, lsp: list[str], x1: float, y1: float, x2: float, y2: float, lay: str) -> None:
    msp.add_lwpolyline([(x1, y1), (x2, y2)], close=False, dxfattribs={"layer": lay})
    lsp.append(f'(dl-line "{lay}" {x1:.2f} {y1:.2f} {x2:.2f} {y2:.2f})')


def _drect(msp: Any, lsp: list[str], x: float, y: float, w: float, h: float, lay: str) -> None:
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": lay})
    v_str = " ".join(f"(list {p[0]:.2f} {p[1]:.2f} 0.0)" for p in pts)
    lsp.append(f'(dl-bpoly "{lay}" (list {v_str}) 1)')


def _dtext(msp: Any, lsp: list[str], x: float, y: float, txt: str, h: float, lay: str, align: str = "ML") -> None:
    ct = dxf_clean_txt(txt)
    mp = {"ML": TextEntityAlignment.MIDDLE_LEFT, "MC": TextEntityAlignment.MIDDLE_CENTER, "MR": TextEntityAlignment.MIDDLE_RIGHT}
    msp.add_text(ct, dxfattribs={"layer": lay, "height": h}).set_placement((x, y), align=mp.get(align, TextEntityAlignment.MIDDLE_LEFT))
    lsp.append(f'(dl-text "{lay}" {x:.2f} {y:.2f} {h:.2f} 0.0 "{lsp_esc(ct)}")')


def _curved_pier_cap_pts(x_p: float, cw_p: float, col_d: float, z_cap_bot: float, z_seat_L: float, z_seat_R: float, profile: str) -> list[tuple[float, float]]:
    """Build exact 2D (x, z) Pier Cap polygon matching 3D `pier_cap_profile` (`curved`, `chamfered`, `flat`)."""
    ch_L = z_seat_L - z_cap_bot
    ch_R = z_seat_R - z_cap_bot
    is_step = abs(z_seat_L - z_seat_R) >= 50.0
    if profile == "flat" or (cw_p - col_d) < 300.0:
        if is_step:
            return [
                (x_p - 0.5 * cw_p, z_cap_bot), (x_p + 0.5 * cw_p, z_cap_bot),
                (x_p + 0.5 * cw_p, z_seat_R), (x_p, z_seat_R), (x_p, z_seat_L),
                (x_p - 0.5 * cw_p, z_seat_L),
            ]
        return [
            (x_p - 0.5 * cw_p, z_cap_bot), (x_p + 0.5 * cw_p, z_cap_bot),
            (x_p + 0.5 * cw_p, z_seat_R), (x_p - 0.5 * cw_p, z_seat_L),
        ]

    half_col = min(0.5 * col_d + 80.0, 0.5 * cw_p - 150.0)
    nose_L = min(ch_L * 0.52, max(450.0, ch_L * 0.45))
    nose_R = min(ch_R * 0.52, max(450.0, ch_R * 0.45))
    z_nose_L = z_seat_L - nose_L
    z_nose_R = z_seat_R - nose_R

    pts: list[tuple[float, float]] = [(x_p - half_col, z_cap_bot), (x_p + half_col, z_cap_bot)]
    if profile == "curved":
        for k in range(1, 7):
            t = k / 6.0
            px = x_p + half_col + (0.5 * cw_p - half_col) * (1.0 - math.cos(t * math.pi * 0.5))
            pz = z_cap_bot + (z_nose_R - z_cap_bot) * math.sin(t * math.pi * 0.5)
            pts.append((px, pz))
    else:
        pts.append((x_p + 0.5 * cw_p, z_nose_R))

    if is_step:
        pts.extend([(x_p + 0.5 * cw_p, z_seat_R), (x_p, z_seat_R), (x_p, z_seat_L), (x_p - 0.5 * cw_p, z_seat_L)])
    else:
        pts.extend([(x_p + 0.5 * cw_p, z_seat_R), (x_p - 0.5 * cw_p, z_seat_L)])

    if profile == "curved":
        for k in range(0, 6):
            t = 1.0 - k / 6.0
            px = x_p - half_col - (0.5 * cw_p - half_col) * (1.0 - math.cos(t * math.pi * 0.5))
            pz = z_cap_bot + (z_nose_L - z_cap_bot) * math.sin(t * math.pi * 0.5)
            pts.append((px, pz))
    else:
        pts.append((x_p - 0.5 * cw_p, z_nose_L))
    return pts


def _curved_abut_cap_pts(
    ax: float, sgn: float, st_t: float, fp_pr: float, bp_pr: float, z_cap_b: float, z_seat: float, profile: str
) -> list[tuple[float, float]]:
    """Build exact 2D (x, z) Abutment Cap polygon matching 3D `abut_cap_profile` (`curved`, `chamfered`, `flat`)."""
    x_sf = ax - sgn * (0.5 * st_t)
    x_sb = ax + sgn * (0.5 * st_t)
    x_cf = ax - sgn * fp_pr
    x_cb = ax + sgn * bp_pr
    cap_h = z_seat - z_cap_b
    if profile == "flat":
        return [(min(x_cf, x_cb), z_cap_b), (max(x_cf, x_cb), z_cap_b), (max(x_cf, x_cb), z_seat), (min(x_cf, x_cb), z_seat)]

    nose_h = min(cap_h * 0.50, max(320.0, cap_h * 0.44))
    z_nb = z_seat - nose_h
    pts: list[tuple[float, float]] = [(x_sf, z_cap_b)]
    # Front underside concave curve or chamfer
    if profile == "curved" and abs(x_cf - x_sf) > 50.0:
        for k in range(1, 6):
            t = k / 5.0
            px = x_sf + (x_cf - x_sf) * (1.0 - math.cos(t * math.pi * 0.5))
            pz = z_cap_b + (z_nb - z_cap_b) * math.sin(t * math.pi * 0.5)
            pts.append((px, pz))
    else:
        pts.append((x_cf, z_nb))
    pts.extend([(x_cf, z_seat), (x_cb, z_seat)])
    # Back underside concave curve or chamfer
    if profile == "curved" and abs(x_cb - x_sb) > 50.0:
        for k in range(0, 6):
            t = 1.0 - k / 5.0
            px = x_sb + (x_cb - x_sb) * (1.0 - math.cos(t * math.pi * 0.5))
            pz = z_cap_b + (z_nb - z_cap_b) * math.sin(t * math.pi * 0.5)
            pts.append((px, pz))
    else:
        pts.append((x_cb, z_nb))
    pts.append((x_sb, z_cap_b))
    return pts


def build_gad_elevation_floating_view(raw: dict[str, Any]) -> tuple[FloatingView, dict[str, Any]]:
    """Build 1:1 mm FloatingView of Complete Longitudinal Elevation with 100% 3D Shape Parity & IRC Dimensions."""
    rep = dict(raw.get("steel_requirement_report") or raw)
    g3d = dict(raw.get("geometry_3d") or {})
    shp_cfg = dict(g3d.get("component_shapes") or {})
    bs = dict(rep.get("bridge_summary") or {})
    deck_g = dict(g3d.get("deck") or {})
    hyd_g = dict(g3d.get("hydraulics_site") or {})
    brg_g = dict(g3d.get("bearings") or {})
    lvls = list(rep.get("vertical_levels_matrix") or [])

    g_spans = list(g3d.get("spans") or [])
    g_piers = list(g3d.get("piers") or [])
    g_abuts = list(g3d.get("abutments") or [])

    span_lens_m = [float(x) for x in (bs.get("span_lengths_m") or [s.get("L_c2c_m", 30.0) for s in g_spans] or [30.0])]
    span_types = [str(x).upper() for x in (bs.get("span_types") or [s.get("type", "PSCI") for s in g_spans] or ["PSCI"] * len(span_lens_m))]
    n_spans = len(span_lens_m)
    tot_L = sum(span_lens_m) * 1000.0

    # Active 3D component shape settings (100% 3D <-> 2D parity!)
    pier_cap_prof = str(shp_cfg.get("pier_cap_profile") or "curved").lower()
    abut_cap_prof = str(shp_cfg.get("abut_cap_profile") or "curved").lower()
    use_corbel = bool(shp_cfg.get("abut_approach_corbel", True))
    use_col_collar = bool(shp_cfg.get("pier_col_collar", True))
    use_stoppers = bool(shp_cfg.get("abut_seismic_stoppers", True))
    use_ped_chamfer = bool(shp_cfg.get("pedestal_chamfer", True))
    wing_top_prof = str(shp_cfg.get("wing_top_profile") or "sloped").lower()
    rw_bot_prof = str(shp_cfg.get("return_wall_bottom") or "sloped").lower()
    psc_3zone = str(shp_cfg.get("psc_girder_profile") or "3zone").lower() == "3zone"
    ovh_min_mm = max(150.0, _f(shp_cfg.get("pile_edge_overhang_mm"), 150.0))

    W_mm = _f(deck_g.get("overall_width_m"), _f(bs.get("overall_width_m"), 8.5)) * 1000.0
    cb_h = _f(deck_g.get("crash_barrier_h_m"), 0.95) * 1000.0
    wc_mm = _f(deck_g.get("wearing_coat_m"), 0.065) * 1000.0
    ds_mm = _f(deck_g.get("slab_thk_m"), 0.22) * 1000.0
    ej_gap = max(40.0, min(60.0, _f(brg_g.get("ej_gap_m"), 0.04) * 1000.0))

    # Datum RLs (mm)
    frl_m = _f(hyd_g.get("frl_m"), _f((lvls[0] if lvls else {}).get("frl_m"), 109.5))
    gl_m = _f(hyd_g.get("gl_m"), _f((lvls[0] if lvls else {}).get("gl_m"), 101.5))
    hfl_raw = hyd_g.get("hfl_m") if hyd_g.get("hfl_m") is not None else (lvls[0] if lvls else {}).get("hfl_rl_m")
    hfl_m = _f(hfl_raw, -1e9) if hfl_raw not in (None, "", "—", "N/A") else None
    if hfl_m is not None and hfl_m < -1e6:
        hfl_m = None
    scour_p_raw = hyd_g.get("scour_pier_m") or (g_piers[0].get("scour_rl_m") if g_piers else None)
    scour_p_m = _f(scour_p_raw, -1e9) if scour_p_raw not in (None, "", "—", "N/A") else None
    if scour_p_m is not None and scour_p_m < -1e6:
        scour_p_m = None

    y_frl = frl_m * 1000.0
    y_cb_top = y_frl + cb_h
    y_gl = gl_m * 1000.0
    y_hfl = hfl_m * 1000.0 if hfl_m is not None else None
    y_sc_p = scour_p_m * 1000.0 if scour_p_m is not None else None

    v = FloatingView(
        view_id="gad_elevation_only",
        title="GENERAL ARRANGEMENT DRAWING (GAD) - LONGITUDINAL ELEVATION",
        subtitle=f"{bs.get('bridge_type', 'BRIDGE')} | {n_spans} SPANS ({' + '.join(f'{L:.1f}m' for L in span_lens_m)}) | TOTAL L = {tot_L/1000.0:.2f} m | W = {W_mm/1000.0:.2f} m | 3D SHAPES SYNCED",
        component_id="gad_elevation_only",
    )

    min_y_struct = y_gl - 10000.0
    x_left_ext = 0.0
    x_right_ext = tot_L

    # 1. DRAW ALL SUPERSTRUCTURE SPANS (Exact girder bounds, 3-zone end block, deck slab, wearing coat, diaphragms, crash barrier!)
    x_cur = 0.0
    span_soffits: list[float] = []
    span_depths: list[float] = []
    span_x_bounds: list[tuple[float, float]] = []
    for idx in range(n_spans):
        gs = dict(g_spans[idx]) if idx < len(g_spans) else {}
        bt = str(gs.get("type") or span_types[idx]).upper()
        Ls = _f(gs.get("L_c2c_m"), span_lens_m[idx]) * 1000.0
        Ds = _f(gs.get("D_total_m"), 2.05) * 1000.0
        ds_s = _f(gs.get("ds_m"), ds_mm / 1000.0) * 1000.0
        bulb_h = _f(gs.get("bulb_h_m"), 0.32 if bt == "PSCI" else 0.0) * 1000.0
        splay_h = _f(gs.get("bulb_splay_h_m"), 0.135 if bt == "PSCI" else 0.0) * 1000.0
        nG = int(_f(gs.get("nG"), 4))
        n_int_d = int(_f(gs.get("n_int_diaph"), 3))
        L_eff = _f(gs.get("L_eff_brg_m"), (Ls - 900.0) / 1000.0) * 1000.0
        x_g0 = _f(gs.get("x_girder_start_m"), (x_cur + 0.5 * ej_gap) / 1000.0) * 1000.0
        x_g1 = _f(gs.get("x_girder_end_m"), (x_cur + Ls - 0.5 * ej_gap) / 1000.0) * 1000.0
        L_gir = x_g1 - x_g0
        y_sof = y_frl - Ds
        span_soffits.append(y_sof)
        span_depths.append(Ds)
        span_x_bounds.append((x_g0, x_g1))
        is_steel = bt in ("SPLATE", "SBOX", "TRUSS", "ARCH", "SUSP")
        lay_g = "STEEL_MAIN" if is_steel else "CONC_OUTLINE"

        # Crash Barrier + Deck Slab + Wearing Coat
        v.rect(x_g0, y_frl, L_gir, cb_h, layer="CONC_OUTLINE")
        v.line(x_g0, y_frl + 0.30 * cb_h, x_g1, y_frl + 0.30 * cb_h, layer="CONC_HIDDEN")
        v.rect(x_g0, y_frl - wc_mm - ds_s, L_gir, ds_s + wc_mm, layer="CONC_OUTLINE")
        v.line(x_g0, y_frl - wc_mm, x_g1, y_frl - wc_mm, layer="CONC_HIDDEN")

        # Main Girder Web & Bottom Bulb / Steel Flange
        v.rect(x_g0, y_sof, L_gir, max(200.0, Ds - wc_mm - ds_s), layer=lay_g)
        if bulb_h > 20.0:
            v.line(x_g0, y_sof + bulb_h, x_g1, y_sof + bulb_h, layer=lay_g)
            if splay_h > 10.0:
                v.line(x_g0, y_sof + bulb_h + splay_h, x_g1, y_sof + bulb_h + splay_h, layer="CONC_HIDDEN")
        # 3-Zone PSC End-Block Transition Markers (matching 3D psc_girder_profile = "3zone")
        if bt == "PSCI" and psc_3zone and L_gir > 6000.0:
            eb_len = 1500.0
            for x_eb in (x_g0 + eb_len, x_g1 - eb_len):
                v.line(x_eb, y_sof, x_eb, y_frl - wc_mm - ds_s, layer="CONC_HIDDEN")
        if is_steel:
            v.line(x_g0, y_sof + 30.0, x_g1, y_sof + 30.0, layer="STEEL_MAIN")
            v.line(x_g0, y_frl - wc_mm - ds_s - 25.0, x_g1, y_frl - wc_mm - ds_s - 25.0, layer="STEEL_MAIN")

        # End & Intermediate Cross-Diaphragms
        for di in range(n_int_d + 2):
            xd = x_g0 + 350.0 + di * (L_gir - 700.0) / max(1, n_int_d + 1)
            v.rect(xd - 150.0, y_sof + 260.0, 300.0, max(150.0, Ds - wc_mm - ds_s - 260.0), layer="CONC_HIDDEN")

        xm = x_cur + 0.5 * Ls
        v.text(xm, y_cb_top + 1150.0, f"SPAN {idx+1}: {bt} ({nG} GIRDERS, L_EFF={int(round(L_eff))} mm, D={int(round(Ds))} mm)", paper_h=2.0, layer="TEXT_TITLE", align="MC")
        v.dim_h(x_cur, x_cur + Ls, y_cb_top + 2800.0, y_cb_top, text_override=f"{int(round(Ls))} (C/C SPAN {idx+1})")
        x_cur += Ls

    # 2. DRAW INTERIOR PIERS (P1..Pn) — Curved/Chamfered Cap, Column Collar, Chamfered Pedestals, Pile Cap (150+D/2 verified!)
    x_p = 0.0
    pier_info_list: list[dict[str, Any]] = []
    for pi in range(n_spans - 1):
        x_p += span_lens_m[pi] * 1000.0
        gp = dict(g_piers[pi]) if pi < len(g_piers) else {}
        pname = str(gp.get("name") or f"P{pi+1}")
        cw_p = _f(gp.get("cap_w_long_m"), 2.3) * 1000.0
        ch_p = _f(gp.get("cap_h_m"), 1.5) * 1000.0
        col_d = _f(gp.get("col_dia_m"), 1.2) * 1000.0
        z_seat_L = _f(gp.get("z_cap_top_left_m") or gp.get("z_cap_top_m"), (span_soffits[pi] - 550.0) / 1000.0) * 1000.0
        z_seat_R = _f(gp.get("z_cap_top_right_m") or gp.get("z_cap_top_m"), (span_soffits[min(pi + 1, len(span_soffits) - 1)] - 550.0) / 1000.0) * 1000.0
        z_cap_bot = _f(gp.get("z_cap_bot_m"), (min(z_seat_L, z_seat_R) - ch_p) / 1000.0) * 1000.0
        sh_h = _f(gp.get("shaft_h_m"), (z_cap_bot - y_gl) / 1000.0) * 1000.0
        z_fnd_top = z_cap_bot - sh_h
        ep = _f(gp.get("pier_twin_offset_m"), 0.45) * 1000.0
        brg_h = _f(gp.get("brg_h_left_m"), 0.14) * 1000.0
        ped_h_L = max(150.0, span_soffits[pi] - brg_h - z_seat_L)
        ped_h_R = max(150.0, span_soffits[min(pi + 1, len(span_soffits) - 1)] - brg_h - z_seat_R)

        # Pier Cap matching exact 3D profile (curved / chamfered / flat!)
        pc_pts = _curved_pier_cap_pts(x_p, cw_p, col_d, z_cap_bot, z_seat_L, z_seat_R, pier_cap_prof)
        v.poly(pc_pts, closed=True, layer="CONC_OUTLINE")

        # Twin Pedestals (chamfered top when pedestal_chamfer=True) + Bearings
        for bx_o, z_st, p_h in [(-ep, z_seat_L, ped_h_L), (ep, z_seat_R, ped_h_R)]:
            if use_ped_chamfer and p_h >= 120.0:
                chm = 50.0
                v.poly([
                    (x_p + bx_o - 450.0, z_st), (x_p + bx_o + 450.0, z_st),
                    (x_p + bx_o + 450.0, z_st + p_h - chm), (x_p + bx_o + 450.0 - chm, z_st + p_h),
                    (x_p + bx_o - 450.0 + chm, z_st + p_h), (x_p + bx_o - 450.0, z_st + p_h - chm),
                ], closed=True, layer="CONC_OUTLINE")
            else:
                v.rect(x_p + bx_o - 450.0, z_st, 900.0, p_h, layer="CONC_OUTLINE")
            v.rect(x_p + bx_o - 300.0, z_st + p_h, 600.0, brg_h, layer="STEEL_MAIN")

        # Seismic Arrestor Block at Pier Cap Centerline (dashed, matching 3D)
        if use_stoppers:
            v.rect(x_p - 180.0, min(z_seat_L, z_seat_R), 360.0, min(ped_h_L, ped_h_R) + brg_h + 160.0, layer="CONC_HIDDEN")

        # Pier Shaft + Column Base Collar (matching 3D pier_col_collar=True!)
        v.rect(x_p - 0.5 * col_d, z_fnd_top, col_d, sh_h, layer="CONC_OUTLINE")
        if use_col_collar:
            v.rect(x_p - 0.5 * col_d - 90.0, z_fnd_top, col_d + 180.0, 250.0, layer="CONC_OUTLINE")

        # Pier Foundation (Pile Cap with IRC:78 150+D/2 rule verified + Bored Piles!)
        pf = dict(gp.get("foundation") or {})
        fk = str(pf.get("kind") or "pile").lower()
        z_toe_p = z_fnd_top - 1500.0
        if "pile" in fk:
            dp = _f(pf.get("Dp"), 1.0) * 1000.0
            nl = max(1, int(_f(pf.get("n_long"), 3)))
            nt = max(2, int(_f(pf.get("n_trans"), 4)))
            pitch_l = _f(pf.get("pitch_long_m"), 3.0 * dp / 1000.0) * 1000.0
            edge_req = max(0.5 * dp + ovh_min_mm, 0.625 * dp)
            cap_w = max(_f(pf.get("cap_w_long_m"), 0.0) * 1000.0, (nl - 1) * pitch_l + 2.0 * edge_req)
            cap_h = _f(pf.get("cap_h_m"), 1.7) * 1000.0
            p_len = _f(pf.get("pile_len_m"), 17.3) * 1000.0
            z_cap_b = z_fnd_top - cap_h
            z_toe_p = z_cap_b - p_len
            v.rect(x_p - 0.5 * cap_w, z_cap_b, cap_w, cap_h, layer="CONC_OUTLINE")
            v.rect(x_p - 0.5 * cap_w - 150.0, z_cap_b - 150.0, cap_w + 300.0, 150.0, layer="CONC_HIDDEN")
            px_list = [x_p + (il - 0.5 * (nl - 1)) * pitch_l for il in range(nl)]
            for px in px_list:
                v.rect(px - 0.5 * dp, z_toe_p, dp, p_len, layer="CONC_OUTLINE")
                v.line(px - 0.5 * dp, z_cap_b + 75.0, px + 0.5 * dp, z_cap_b + 75.0, layer="CONC_HIDDEN")
                v.centerline(px, z_toe_p - 800.0, px, z_cap_b + 400.0)
            # Bottom horizontal dims for Pier Pile Cap, Pitch AND Edge Margin (D/2 + 150)!
            v.dim_h(x_p - 0.5 * cap_w, x_p + 0.5 * cap_w, z_toe_p - 2800.0, z_toe_p, text_override=f"{pname} CAP={int(round(cap_w))}")
            if len(px_list) >= 2:
                v.dim_h(px_list[0], px_list[1], z_toe_p - 1400.0, z_toe_p, text_override=f"{int(round(pitch_l))} (3D)")
                if len(px_list) >= 3:
                    v.dim_h(px_list[1], px_list[2], z_toe_p - 1400.0, z_toe_p, text_override=f"{int(round(pitch_l))} (3D)")
            # Explicit IRC:78 Edge Margin (Outer Pile CL to Pile Cap Face = D/2 + 150 = 650 mm!) inline at bottom open space!
            edge_actual = int(round(px_list[0] - (x_p - 0.5 * cap_w)))
            v.dim_h(x_p - 0.5 * cap_w, px_list[0], z_toe_p - 1400.0, z_toe_p, text_override=f"{edge_actual}")
            v.dim_h(px_list[-1], x_p + 0.5 * cap_w, z_toe_p - 1400.0, z_toe_p, text_override=f"{edge_actual}")
            v.text(x_p, z_toe_p - 4300.0, f"{pname}: {nl*nt} NOS BORED PILES DIA {int(round(dp))} (L={int(round(p_len))}, EDGE={edge_actual}=D/2+{int(round(edge_actual-0.5*dp))}, TOE RL {z_toe_p/1000.0:.3f})", paper_h=1.75, layer="TEXT_NOTE", align="MC")

            # Vertical dims along right side of P1
            xr_p = x_p + 0.5 * cap_w
            v.dim_v(xr_p + 1500.0, z_cap_b, z_fnd_top, xr_p, text_override=f"{int(round(cap_h))}")
            v.dim_v(xr_p + 1500.0, z_toe_p, z_cap_b, xr_p, text_override=f"L={int(round(p_len))}")
            v.dim_v(x_p + 0.5 * cw_p + 1400.0, z_fnd_top, z_cap_bot, x_p + 0.5 * col_d, text_override=f"SHAFT {int(round(sh_h))}")
            v.dim_v(x_p + 0.5 * cw_p + 1400.0, z_cap_bot, z_seat_L, x_p + 0.5 * cw_p, text_override=f"{int(round(ch_p))}")

            # Clean left-side callouts in open Span 1 space (zero overlap with Pier shaft or HFL!)
            y_cap_mid = 0.5 * (z_cap_bot + z_seat_L)
            v.line(x_p - 0.5 * cw_p, y_cap_mid, x_p - 0.5 * cw_p - 1200.0, y_cap_mid, layer="DIMENSIONS")
            v.text(x_p - 0.5 * cw_p - 1400.0, y_cap_mid, f"PIER CAP {int(round(cw_p))}x{int(round(ch_p))} ({pier_cap_prof.upper()})", paper_h=1.75, layer="TEXT_NOTE", align="MR")
            y_sh_mid = z_fnd_top + 0.42 * sh_h
            v.line(x_p - 0.5 * col_d, y_sh_mid, x_p - 0.5 * col_d - 1600.0, y_sh_mid, layer="DIMENSIONS")
            v.text(x_p - 0.5 * col_d - 1800.0, y_sh_mid, f"PIER SHAFT DIA {int(round(col_d))}", paper_h=1.75, layer="TEXT_NOTE", align="MR")
        else:
            B_ft = _f(pf.get("B_m"), 5.5) * 1000.0
            tc = _f(pf.get("tc_m"), 1.2) * 1000.0
            z_toe_p = z_fnd_top - tc
            v.rect(x_p - 0.5 * B_ft, z_toe_p, B_ft, tc, layer="CONC_OUTLINE")
            v.dim_h(x_p - 0.5 * B_ft, x_p + 0.5 * B_ft, z_toe_p - 1500.0, z_toe_p)

        min_y_struct = min(min_y_struct, z_toe_p)
        v.centerline(x_p, z_toe_p - 1000.0, x_p, y_cb_top + 7300.0)
        v.circle(x_p, y_cb_top + 7950.0, 650.0, layer="TEXT_TITLE")
        v.text(x_p, y_cb_top + 7950.0, pname, paper_h=2.2, layer="TEXT_TITLE", align="MC")
        pier_info_list.append({"name": pname, "x": x_p, "z_toe": z_toe_p, "z_cap_b": z_fnd_top - _f(pf.get("cap_h_m"), 1.7) * 1000.0})

    # 3. DRAW ABUTMENTS A1 & A2 — Curved Cap, EXACT 40 mm Expansion Joint, 45-deg Approach Corbel, Sloped Wing Wall, Piles!
    abut_toes: list[float] = []
    abut_cap_bs: list[float] = []
    for ai, (aname, ax, sgn, y_sof_a) in enumerate([("A1", 0.0, -1.0, span_soffits[0]), ("A2", tot_L, 1.0, span_soffits[-1])]):
        ga = dict(g_abuts[ai]) if ai < len(g_abuts) else (dict(g_abuts[0]) if g_abuts else {})
        st_t = _f(ga.get("stem_thk_m"), 1.218) * 1000.0
        st_h = _f(ga.get("stem_h_m"), 4.455) * 1000.0
        cap_h = _f(ga.get("cap_h_m"), 0.88) * 1000.0
        fp_pr = _f(ga.get("cap_front_proj_m"), 0.5 * st_t / 1000.0 + 0.20) * 1000.0
        dw_t = _f(ga.get("dirt_wall_thk_m"), 0.35) * 1000.0
        rw_l = _f(ga.get("return_wall_len_m"), 4.8) * 1000.0
        ap_l = _f(ga.get("approach_slab_len_m"), 3.5) * 1000.0
        ap_t = _f(ga.get("approach_slab_thk_m"), 0.30) * 1000.0
        brg_h = _f(ga.get("brg_h_m"), 0.14) * 1000.0

        # CRITICAL IRC:78 / MoRTH FIX: Lock Dirt Wall Front Face strictly at 40..60 mm Expansion Joint from Deck Slab / Girder End!
        x_deck_end = span_x_bounds[0][0] if ai == 0 else span_x_bounds[-1][1]
        ej_ab = max(40.0, min(60.0, _f(ga.get("ej_gap_abut_m"), ej_gap / 1000.0) * 1000.0))
        x_dw_in = x_deck_end + sgn * ej_ab
        x_dw_back = x_dw_in + sgn * dw_t
        bp_pr_eff = max(abs(x_dw_back - ax), 0.5 * st_t + 200.0)
        x_cap_back = ax + sgn * bp_pr_eff

        z_seat = _f(ga.get("z_cap_top_m"), (y_sof_a - 550.0) / 1000.0) * 1000.0
        z_cap_b = z_seat - cap_h
        z_fnd_t = z_cap_b - st_h
        ped_h = max(150.0, y_sof_a - brg_h - z_seat)

        # Abutment Stem + Profiled Abutment Cap (Curved / Chamfered / Flat matching 3D!)
        v.rect(ax - 0.5 * st_t, z_fnd_t, st_t, st_h, layer="CONC_OUTLINE")
        ac_pts = _curved_abut_cap_pts(ax, sgn, st_t, fp_pr, bp_pr_eff, z_cap_b, z_seat, abut_cap_prof)
        v.poly(ac_pts, closed=True, layer="CONC_OUTLINE")

        # Bearing & Chamfered Pedestal + Seismic Stopper on Abutment Seat
        if use_ped_chamfer and ped_h >= 120.0:
            chm = 50.0
            v.poly([
                (ax - 450.0, z_seat), (ax + 450.0, z_seat),
                (ax + 450.0, z_seat + ped_h - chm), (ax + 450.0 - chm, z_seat + ped_h),
                (ax - 450.0 + chm, z_seat + ped_h), (ax - 450.0, z_seat + ped_h - chm),
            ], closed=True, layer="CONC_OUTLINE")
        else:
            v.rect(ax - 450.0, z_seat, 900.0, ped_h, layer="CONC_OUTLINE")
        v.rect(ax - 300.0, z_seat + ped_h, 600.0, brg_h, layer="STEEL_MAIN")
        if use_stoppers:
            v.rect(ax - 220.0, z_seat, 440.0, ped_h + brg_h + 160.0, layer="CONC_HIDDEN")

        # Integral Dirt Wall (top flush under Road Wearing Coat, EXACT 40 mm Expansion Joint from Deck Slab!)
        z_dw_top = y_frl - wc_mm
        v.rect(min(x_dw_in, x_dw_back), z_seat, dw_t, z_dw_top - z_seat, layer="CONC_OUTLINE")
        # 45-deg Chamfered 320x300 Approach Corbel Bracket on Backfill Face of Dirt Wall (matching 3D!)
        if use_corbel:
            z_ap_bot = y_frl - ap_t
            corb_pts = [
                (x_dw_back, z_ap_bot - 620.0),
                (x_dw_back + sgn * 320.0, z_ap_bot - 300.0),
                (x_dw_back + sgn * 320.0, z_ap_bot),
                (x_dw_back, z_ap_bot),
            ]
            v.poly(corb_pts, closed=True, layer="CONC_OUTLINE")

        # Return Wing Wall matching 3D `wing_top_profile` & `return_wall_bottom` (`sloped` vs `full_depth`)!
        x_rw_end = x_dw_back + sgn * rw_l
        z_w_top_end = (y_frl + 150.0) if wing_top_prof == "sloped" else y_cb_top
        z_w_bot_end = (z_cap_b - 1200.0) if rw_bot_prof == "sloped" else z_fnd_t
        v.poly([
            (x_dw_back, z_fnd_t), (x_dw_back, y_cb_top),
            (x_rw_end, z_w_top_end), (x_rw_end, z_w_bot_end),
            (x_dw_back + sgn * (0.45 * rw_l if rw_bot_prof == "sloped" else rw_l), z_fnd_t),
        ], closed=True, layer="CONC_OUTLINE")

        # Approach Slab resting cleanly on Dirt Wall Corbel Bracket (top flush with FRL, 150 mm PCC below!)
        x_ap_end = x_dw_back + sgn * ap_l
        v.rect(min(x_dw_back, x_ap_end), y_frl - ap_t, ap_l, ap_t, layer="CONC_OUTLINE")
        v.rect(min(x_dw_back, x_ap_end), y_frl - ap_t - 150.0, ap_l, 150.0, layer="CONC_HIDDEN")

        if ai == 0:
            x_left_ext = min(x_rw_end, x_ap_end)
            v.dim_h(x_ap_end, x_dw_back, y_cb_top + 2800.0, y_frl, text_override=f"APPR {int(round(ap_l))}")
            v.dim_h(x_rw_end, x_dw_back, y_cb_top + 4600.0, y_cb_top, text_override=f"WING {int(round(rw_l))}")
            # Explicit Expansion Joint Callout at A1 (cleanly clear of APPR/WING extension lines!)
            x_ej_mid = 0.5 * (x_dw_in + x_deck_end)
            v.line(x_ej_mid, y_cb_top + 100.0, x_ej_mid, y_cb_top + 1150.0, layer="DIMENSIONS")
            v.line(x_ej_mid, y_cb_top + 1150.0, x_ej_mid - 1100.0, y_cb_top + 1150.0, layer="DIMENSIONS")
            v.text(x_ej_mid - 1250.0, y_cb_top + 1150.0, f"EJ={int(round(ej_ab))}mm", paper_h=1.7, layer="TEXT_NOTE", align="MR")
        else:
            x_right_ext = max(x_rw_end, x_ap_end)
            v.dim_h(x_dw_back, x_ap_end, y_cb_top + 2800.0, y_frl, text_override=f"APPR {int(round(ap_l))}")
            v.dim_h(x_dw_back, x_rw_end, y_cb_top + 4600.0, y_cb_top, text_override=f"WING {int(round(rw_l))}")

        # Abutment Foundation (Pile Cap with IRC:78 150+D/2 verified + Bored Piles!)
        af = dict(ga.get("foundation") or {})
        fk = str(af.get("kind") or "pile").lower()
        z_toe_a = z_fnd_t - 1500.0
        if "pile" in fk:
            dp = _f(af.get("Dp"), 1.0) * 1000.0
            nl = max(1, int(_f(af.get("n_long"), 3)))
            nt = max(2, int(_f(af.get("n_trans"), 5)))
            pitch_l = _f(af.get("pitch_long_m"), 3.0 * dp / 1000.0) * 1000.0
            edge_req = max(0.5 * dp + ovh_min_mm, 0.625 * dp)
            cap_w = max(_f(af.get("cap_w_long_m"), 0.0) * 1000.0, (nl - 1) * pitch_l + 2.0 * edge_req)
            cap_h_f = _f(af.get("cap_h_m"), 2.3) * 1000.0
            p_len = _f(af.get("pile_len_m"), 25.0) * 1000.0
            z_cap_bf = z_fnd_t - cap_h_f
            z_toe_a = z_cap_bf - p_len
            v.rect(ax - 0.5 * cap_w, z_cap_bf, cap_w, cap_h_f, layer="CONC_OUTLINE")
            v.rect(ax - 0.5 * cap_w - 150.0, z_cap_bf - 150.0, cap_w + 300.0, 150.0, layer="CONC_HIDDEN")
            px_list = [ax + (il - 0.5 * (nl - 1)) * pitch_l for il in range(nl)]
            for px in px_list:
                v.rect(px - 0.5 * dp, z_toe_a, dp, p_len, layer="CONC_OUTLINE")
                v.line(px - 0.5 * dp, z_cap_bf + 75.0, px + 0.5 * dp, z_cap_bf + 75.0, layer="CONC_HIDDEN")
                v.centerline(px, z_toe_a - 800.0, px, z_cap_bf + 400.0)
            v.dim_h(ax - 0.5 * cap_w, ax + 0.5 * cap_w, z_toe_a - 2800.0, z_toe_a, text_override=f"{aname} CAP={int(round(cap_w))}")
            if len(px_list) >= 2:
                v.dim_h(px_list[0], px_list[1], z_toe_a - 1400.0, z_toe_a, text_override=f"{int(round(pitch_l))} (3D)")
                if len(px_list) >= 3:
                    v.dim_h(px_list[1], px_list[2], z_toe_a - 1400.0, z_toe_a, text_override=f"{int(round(pitch_l))} (3D)")
            edge_a = int(round(px_list[0] - (ax - 0.5 * cap_w)))
            v.text(ax, z_toe_a - 4300.0, f"{aname}: {nl*nt} NOS BORED PILES DIA {int(round(dp))} (L={int(round(p_len))}, EDGE={edge_a}, TOE RL {z_toe_a/1000.0:.3f})", paper_h=1.75, layer="TEXT_NOTE", align="MC")
            abut_cap_bs.append(z_cap_bf)
            if ai == 1:
                xr_v1 = max(x_right_ext, ax + 0.5 * cap_w) + 2200.0
                xr_v2 = xr_v1 + 2700.0
                v.dim_v(xr_v2, y_frl, y_cb_top, x_right_ext, text_override=f"{int(round(cb_h))}")
                v.dim_v(xr_v1, y_sof_a, y_frl, ax, text_override=f"D={int(round(span_depths[-1]))}")
                v.dim_v(xr_v1, z_cap_b, z_seat, x_cap_back, text_override=f"{int(round(cap_h))}")
                v.dim_v(xr_v1, z_fnd_t, z_cap_b, ax + 0.5 * st_t, text_override=f"STEM {int(round(st_h))}")
                v.dim_v(xr_v1, z_cap_bf, z_fnd_t, ax + 0.5 * cap_w, text_override=f"CAP {int(round(cap_h_f))}")
                v.dim_v(xr_v1, z_toe_a, z_cap_bf, ax + 0.5 * cap_w, text_override=f"PILE L={int(round(p_len))}")
                v.dim_v(xr_v2, z_toe_a, y_frl, ax + 0.5 * cap_w, text_override=f"TOTAL H={int(round(y_frl - z_toe_a))}")
        else:
            B_ft = _f(af.get("B_m"), 5.5) * 1000.0
            tc = _f(af.get("tc_m"), 1.2) * 1000.0
            z_toe_a = z_fnd_t - tc
            v.rect(ax - 0.5 * B_ft, z_toe_a, B_ft, tc, layer="CONC_OUTLINE")
            v.dim_h(ax - 0.5 * B_ft, ax + 0.5 * B_ft, z_toe_a - 1500.0, z_toe_a)
            abut_cap_bs.append(z_toe_a)

        abut_toes.append(z_toe_a)
        min_y_struct = min(min_y_struct, z_toe_a)
        v.centerline(ax, z_toe_a - 1000.0, ax, y_cb_top + 7300.0)
        v.circle(ax, y_cb_top + 7950.0, 650.0, layer="TEXT_TITLE")
        v.text(ax, y_cb_top + 7950.0, aname, paper_h=2.2, layer="TEXT_TITLE", align="MC")

    # 4. TOP TIER-2 & TIER-3 OVERALL HORIZONTAL DIMENSIONS
    v.dim_h(0.0, tot_L, y_cb_top + 4600.0, y_cb_top, text_override=f"TOTAL BRIDGE LENGTH = {int(round(tot_L))} (C/C A1-A2)")
    v.dim_h(x_left_ext, x_right_ext, y_cb_top + 6400.0, y_cb_top, text_override=f"OVERALL LENGTH INCL. WINGS = {int(round(x_right_ext - x_left_ext))}")

    # 5. HYDRAULICS LINES (GL/BED, DESIGN HFL, SCOUR MSL) + VERTICAL CLEARANCE (V.C.) DIMENSION
    x_line_l = x_left_ext - 3500.0
    x_line_r = x_right_ext + 1400.0
    v.line(x_line_l, y_gl, x_line_r, y_gl, layer="CONC_HIDDEN")
    if y_hfl is not None:
        v.line(x_line_l, y_hfl, x_line_r, y_hfl, layer="WATER_LEVEL")
        x_vc = 0.35 * (span_lens_m[0] * 1000.0)
        vc_mm = int(round(span_soffits[0] - y_hfl))
        v.dim_v(x_vc, y_hfl, span_soffits[0], x_vc, text_override=f"V.C.={vc_mm}")
        v.text(0.60 * (span_lens_m[0] * 1000.0), y_hfl + 450.0, f"DESIGN HFL RL {hfl_m:.3f} m", paper_h=1.75, layer="WATER_LEVEL", align="MC")
    if y_sc_p is not None:
        v.line(x_line_l, y_sc_p, x_line_r, y_sc_p, layer="WATER_LEVEL")
        v.text(0.60 * (span_lens_m[0] * 1000.0), y_sc_p - 650.0, f"PIER SCOUR MSL RL {scour_p_m:.3f} m", paper_h=1.7, layer="WATER_LEVEL", align="MC")

    # 6. LEFT IRC:5 INVERTED-TRIANGLE RL DATUM RAIL (FRL is ALWAYS mandatory!)
    x_rl = x_left_ext - 2200.0
    rl_entries: list[tuple[float, str]] = [
        (y_frl, "FRL / DECK TOP"),
        (span_soffits[0], "SOFFIT RL"),
    ]
    if y_hfl is not None:
        rl_entries.append((y_hfl, "DESIGN HFL"))
    rl_entries.append((y_gl, "GL / BED / CAP TOP"))
    if y_sc_p is not None:
        rl_entries.append((y_sc_p, "PIER SCOUR MSL"))
    if abut_cap_bs:
        rl_entries.append((abut_cap_bs[0], "A1/A2 CAP BOT"))
    if pier_info_list:
        rl_entries.append((pier_info_list[0]["z_toe"], "P1 PILE TOE RL"))
    if abut_toes:
        rl_entries.append((abut_toes[0], "A1/A2 PILE TOE"))

    rl_entries.sort(key=lambda it: it[0], reverse=True)
    last_y = 1e18
    for ry, rlbl in rl_entries:
        if last_y - ry < 1350.0:
            continue
        v.rl_tick(x_rl, ry, rlbl, f"{ry/1000.0:.3f}m", side="L")
        last_y = ry

    v._acc(x_rl - 8200.0, min_y_struct - 4800.0)
    v._acc(x_right_ext + 7800.0, y_cb_top + 8800.0)

    meta = {
        "project_name": str(rep.get("project_name") or "Bridge Project"),
        "bridge_type": str(bs.get("bridge_type") or "BRIDGE"),
        "spans_str": f"{n_spans}x{span_lens_m[0]:.1f}m (L={tot_L/1000.0:.1f}m)" if len(set(span_lens_m)) == 1 else f"{'+'.join(f'{L:.0f}m' for L in span_lens_m)} (L={tot_L/1000.0:.1f}m)",
        "grades_str": f"{bs.get('concrete_grades', 'M40/M35/M35')} | {bs.get('rebar_grade', 'Fe500D')} | {bs.get('structural_steel_grade', 'E350')}",
        "engine_str": "BUILT-IN 3D FEA" if rep.get("engine_mode") != "live_midas_civil_nx" else "LIVE MIDAS NX",
        "width_str": f"W={W_mm/1000.0:.2f}m | SKEW {int(round(_f(bs.get('skew_deg'))))} DEG",
        "shapes_applied": {
            "pier_cap_profile": pier_cap_prof,
            "abut_cap_profile": abut_cap_prof,
            "abut_approach_corbel": use_corbel,
            "pier_col_collar": use_col_collar,
            "wing_top_profile": wing_top_prof,
            "return_wall_bottom": rw_bot_prof,
            "ej_gap_mm": round(ej_gap, 1),
            "pile_edge_overhang_mm": round(ovh_min_mm, 1),
        },
    }
    return v, meta


def generate_gad_elevation_sheet(
    input_path: Path,
    out_dir: Path,
    *,
    paper: str = "A1",
    client_name: str = "PUBLIC WORKS DEPARTMENT / CLIENT",
    consultant_name: str = "AAKLAN INFRA CONSULTANCY",
    drg_no: str = "AIC-GAD-01",
    dpi: int = 220,
) -> dict[str, Any]:
    """Generate TRUE 1:1 mm Model Space DXF + Live <> Dimensions + ISO A1 Paper Space Viewport + LSP + PNG/PDF."""
    out_dir.mkdir(parents=True, exist_ok=True)
    raw, pack_meta = load_handover_input(input_path, extract_dir=out_dir / "_source_pack")
    view, meta = build_gad_elevation_floating_view(raw)

    pw, ph = PAPER_MM.get(paper.upper(), PAPER_MM["A1"])
    k = pw / 841.0
    m_out, m_in = 10.0 * k, 14.0 * k
    tb_h = 46.0 * k

    # Paper-space viewport geometry (mm) -> multiplied by sc_den so Model Space is TRUE 1:1 mm!
    vx0_p, vy0_p = m_in, m_in + tb_h
    vw_p, vh_p = pw - 2 * m_in, ph - 2 * m_in - tb_h

    bx0, by0, bx1, by1 = view.bbox()
    dx, dy = max(1000.0, bx1 - bx0), max(1000.0, by1 - by0)
    raw_sc = max(dx / (vw_p - 26.0 * k), dy / (vh_p - 34.0 * k))
    sc_den = _snap_scale(raw_sc)

    # Model-space ISO A1 sheet coordinates (TRUE 1:1 mm! Bridge stays at 1:1 real mm; sheet border is pw*sc_den x ph*sc_den)
    pw_m, ph_m = pw * sc_den, ph * sc_den
    mo_m, mi_m, tbh_m = m_out * sc_den, m_in * sc_den, tb_h * sc_den
    vx0_m, vy0_m = vx0_p * sc_den, vy0_p * sc_den
    vw_m, vh_m = vw_p * sc_den, vh_p * sc_den
    ox_m = vx0_m + 0.5 * (vw_m - dx)
    oy_m = vy0_m + 18.0 * k * sc_den + 0.5 * (vh_m - 24.0 * k * sc_den - dy)

    doc = init_dxf_doc(meta["project_name"], "GAD_ELEVATION_ONLY", meta["spans_str"])
    ds_name = ensure_scale_dimstyle(doc, sc_den, is_model_1to1=True, set_active=True)
    msp = doc.modelspace()
    cmd = "DL_GAD_ELEVATION"
    lsp = lsp_header(cmd, scale_denom=sc_den, is_model_1to1=True)

    # ISO Borders & Sleek Bottom Titleblock in 1:1*sc_den Model Space (standard PWD/NHAI AutoCAD convention!)
    _drect(msp, lsp, 0.0, 0.0, pw_m, ph_m, "CONC_HIDDEN")
    _drect(msp, lsp, mo_m, mo_m, pw_m - 2 * mo_m, ph_m - 2 * mo_m, "TITLEBLOCK")
    _drect(msp, lsp, mi_m, mi_m, pw_m - 2 * mi_m, ph_m - 2 * mi_m, "TITLEBLOCK")
    _dline(msp, lsp, mi_m, mi_m + tbh_m, pw_m - mi_m, mi_m + tbh_m, "TITLEBLOCK")

    iw_m = pw_m - 2 * mi_m
    cols = [0.22, 0.24, 0.22, 0.12, 0.10, 0.10]
    cx = mi_m
    cxs = [cx]
    for f in cols:
        cx += iw_m * f
        cxs.append(cx)
    for xdiv in cxs[1:-1]:
        _dline(msp, lsp, xdiv, mi_m, xdiv, mi_m + tbh_m, "TITLEBLOCK")
    _dline(msp, lsp, mi_m, mi_m + 0.5 * tbh_m, pw_m - mi_m, mi_m + 0.5 * tbh_m, "TITLEBLOCK")

    today = dt.date.today().strftime("%Y-%m-%d")
    cells = [
        (0, "CLIENT:", client_name[:38], "PROJECT:", meta["project_name"][:42]),
        (1, "CONSULTANT:", consultant_name[:38], "SPECIFICATIONS:", meta["grades_str"][:46]),
        (2, "DRAWING TITLE:", "GAD - LONGITUDINAL ELEVATION ONLY", "CONFIGURATION:", f"{meta['spans_str']} | {meta['width_str']}"[:46]),
        (3, "DRAWING NO.:", drg_no, "ANALYSIS:", meta["engine_str"][:22]),
        (4, "SCALE:", f"1:{int(round(sc_den))} (1:1 MODEL)", "UNITS:", "TRUE mm / RL m"),
        (5, "DATE:", today, "REV / PAPER:", f"R1  |  ISO {paper.upper()}"),
    ]
    for ci, k1, v1, k2, v2 in cells:
        _dtext(msp, lsp, cxs[ci] + 3 * k * sc_den, mi_m + tbh_m * 0.82, k1, 1.9 * k * sc_den, "TEXT_NOTE")
        _dtext(msp, lsp, cxs[ci] + 3 * k * sc_den, mi_m + tbh_m * 0.62, v1, 2.35 * k * sc_den, "TEXT_TITLE")
        _dtext(msp, lsp, cxs[ci] + 3 * k * sc_den, mi_m + tbh_m * 0.34, k2, 1.9 * k * sc_den, "TEXT_NOTE")
        _dtext(msp, lsp, cxs[ci] + 3 * k * sc_den, mi_m + tbh_m * 0.14, v2, 2.1 * k * sc_den, "TEXT_NOTE")

    # Emit Elevation View at TRUE 1:1 mm Model Space!
    vmap = emit_view_to_dxf_and_lsp(msp, lsp, view, ox_m, oy_m, sc_den, is_model_1to1=True)
    lsp.extend(lsp_footer(cmd))

    # Add genuine 1-click AutoCAD Paper Space Layout (`A1_1TO125`) with locked 1:sc_den Viewport!
    layout_name = f"{paper.upper()}_1TO{int(round(sc_den))}"
    add_paperspace_sheet_layout(doc, layout_name, pw, ph, (0.5 * pw_m, 0.5 * ph_m), sc_den)

    stem = f"01_GAD_ELEVATION_{meta['bridge_type'].replace(' ', '_')}"
    dxf_p = out_dir / f"{stem}.dxf"
    lsp_p = out_dir / f"{stem}.lsp"
    dark_png = out_dir / f"{stem}_DARK.png"
    white_png = out_dir / f"{stem}_WHITE.png"
    white_pdf = out_dir / f"{stem}_WHITE.pdf"
    guide_p = out_dir / f"{stem}.ai_guide.json"

    doc.saveas(str(dxf_p))
    lsp_p.write_text("\n".join(lsp) + "\n", encoding="utf-8")
    ren = render_dxf_dark_and_white(dxf_p, dark_png, white_png, white_pdf=white_pdf, dpi=dpi)

    out_info = {
        "ok": ren["dxf_errors"] == 0,
        "input_kind": pack_meta["input_kind"],
        "model_space_units": "TRUE 1:1 mm (DIMLFAC=1.0, live <> associative dims)",
        "dimstyle": ds_name,
        "paperspace_layout": layout_name,
        "scale": f"1:{int(round(sc_den))}",
        "paper": paper.upper(),
        "dxf_errors": ren["dxf_errors"],
        "shapes_applied": meta["shapes_applied"],
        "dxf": str(dxf_p),
        "lsp": str(lsp_p),
        "dark_png": str(dark_png),
        "white_png": str(white_png),
        "white_pdf": str(white_pdf),
        "view_map": vmap,
    }
    guide_p.write_text(json.dumps(out_info, indent=2, ensure_ascii=False), encoding="utf-8")
    return out_info


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate TRUE 1:1 mm Full-Sheet GAD Longitudinal Elevation-Only with Live IRC Dimensions")
    ap.add_argument("input_path", help="Path to Bridge_Skill_Handover_Pack.zip OR Handover JSON")
    ap.add_argument("out_dir", help="Output folder")
    ap.add_argument("--paper", default="A1", choices=["A0", "A1", "A2", "A3"])
    ap.add_argument("--client", default="PUBLIC WORKS DEPARTMENT / CLIENT")
    ap.add_argument("--consultant", default="AAKLAN INFRA CONSULTANCY")
    ap.add_argument("--drg-no", default="AIC-GAD-01")
    ap.add_argument("--dpi", type=int, default=220)
    args = ap.parse_args()
    res = generate_gad_elevation_sheet(
        Path(args.input_path), Path(args.out_dir),
        paper=args.paper, client_name=args.client, consultant_name=args.consultant, drg_no=args.drg_no, dpi=args.dpi,
    )
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
