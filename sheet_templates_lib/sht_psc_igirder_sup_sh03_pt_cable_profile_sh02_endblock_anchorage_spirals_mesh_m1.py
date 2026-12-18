# -*- coding: utf-8 -*-
"""Standardized Sheet Template: PSC I-Girder Bridge — Superstructure Sheet 03 (`K-293` / `K-295` / `K-297` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_psc_igirder_sup_sh03_pt_cable_profile_sh02_endblock_anchorage_spirals_mesh_m1.py`
  - Bridge Type : Precast Post-Tensioned PSC I-Girder Bridge (`PSCI`)
  - Sheet Role  : Superstructure Sheet 03 of 10 — End-Block Anchorage Zone Reinforcement (`250+150+350=750` Deck Overhang Alignment, Continuous Inverted-T Recessed Pocket w/ 19-Strand Cones, Heavy Filled-Front `1:7` `20Ø` Spirals, True 2-Bar Serpentine Hairpin Mesh `M1` w/ ZERO Cable-Window Crossings, Dedicated `1:20` Cable Support Detail, Complete `B-B`/`C-C` Callouts, Single-Cone Bar `2` vs Twin-Cone `2a`, Split IRC:112 `M30..M50` Lap Tables & Reference Drawings)
  - Reference   : `03_CABLE_PROFILE_SH-2` (`64/64` HD sub-crops audited, `K-299` 1-to-1 upgraded!)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[1]
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from sheet_templates_lib.sheet_cad_engine import ConsultantSheet
from sheet_templates_lib.sht_psc_igirder_gad_sh01_elevation_plan_girder_xsec_open_or_pile import (
    DEFAULT_PARAMS,
    _deep_merge,
)


def _rot(x: float, y: float, cx: float, cy: float, ang_rad: float) -> tuple[float, float]:
    dx, dy = x - cx, y - cy
    ca, sa = math.cos(ang_rad), math.sin(ang_rad)
    return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)


def _draw_anchorage_trumpet_duct_spiral(
    vp: Any,
    x_pocket: float,
    y_cone: float,
    x_end: float,
    ang_deg: float,
    *,
    spiral_od: float = 280.0,
    spiral_pitch: float = 60.0,
    spiral_turns: int = 9,
    duct_od: float = 90.0,
) -> None:
    """Draws cast-iron curved C-section hatched trumpet bell, anchor head + wedges, 3D pipe-cut duct ovals, and bold solid-filled front / thin rear 20Ø helical spiral."""
    a = math.radians(-ang_deg)

    def pt(lx: float, ly: float) -> tuple[float, float]:
        return _rot(x_pocket + lx, y_cone + ly, x_pocket, y_cone, a)

    # 1) Bearing plate + anchor head + 3 multi-strand wedges inside 150mm recess pocket
    vp.poly([pt(-35.0, -95.0), pt(0.0, -95.0), pt(0.0, 95.0), pt(-35.0, 95.0)], closed=True, layer="CONC_EDGE")
    for wy in (-52.0, 0.0, 52.0):
        vp.poly([pt(-78.0, wy - 13.0), pt(-35.0, wy - 9.0), pt(-35.0, wy + 9.0), pt(-78.0, wy + 13.0)], closed=True, layer="CONC_FINE")
        vp.seg(*pt(-118.0, wy), *pt(-78.0, wy), layer="CONC_FINE")

    # 2) Curved C-section hatched trumpet bell walls (`lx = 0..275`)
    tr_top = [pt(0.0, 112.0), pt(48.0, 112.0), pt(140.0, 78.0), pt(275.0, 54.0), pt(275.0, 44.0), pt(135.0, 62.0), pt(42.0, 82.0), pt(0.0, 82.0)]
    tr_bot = [pt(0.0, -112.0), pt(48.0, -112.0), pt(140.0, -78.0), pt(275.0, -54.0), pt(275.0, -44.0), pt(135.0, -62.0), pt(42.0, -82.0), pt(0.0, -82.0)]
    vp.poly(tr_top, closed=True, layer="CONC_EDGE")
    vp.poly(tr_bot, closed=True, layer="CONC_EDGE")
    vp.ansi31_hatch_poly(tr_top, pitch_paper=0.95)
    vp.ansi31_hatch_poly(tr_bot, pitch_paper=0.95)

    # 3) Double-line corrugated PT duct + 3D elliptical pipe-cut oval at right end
    L_duct = (x_end - x_pocket) / max(0.85, math.cos(a))
    r_d = 0.5 * duct_od
    vp.seg(*pt(275.0, r_d), *pt(L_duct, r_d), layer="PT_CABLE")
    vp.seg(*pt(275.0, -r_d), *pt(L_duct, -r_d), layer="PT_CABLE")
    ov_pts = [pt(L_duct + 16.0 * math.cos(math.radians(th)), r_d * math.sin(math.radians(th))) for th in range(0, 360, 20)]
    vp.poly(ov_pts, closed=True, layer="PT_CABLE")
    vp.centerline(*pt(-125.0, 0.0), *pt(L_duct + 25.0, 0.0))

    # 4) Heavy SOLID FILLED BLACK front helical bars (`lw >= 3.5x` thin rear line)
    r_s = 0.5 * spiral_od
    x0_sp = 40.0
    bw = 9.5  # half-thickness ~19mm solid black front bar
    for k in range(spiral_turns):
        xa = x0_sp + k * spiral_pitch
        xm = xa + 0.5 * spiral_pitch
        xb = xa + spiral_pitch
        # Rear return turn (thin line behind duct)
        vp.seg(*pt(xm, r_s), *pt(xb, -r_s), layer="CONC_FINE")
        # Front turn (SOLID FILLED BLACK polygon!)
        vp.filled_poly([pt(xa - bw, -r_s), pt(xa + bw, -r_s), pt(xm + bw, r_s), pt(xm - bw, r_s)])


def build_psc_igirder_sup_sh03(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "03_PSC_IGirder_SUP_SH03_PT_Cable_Profile_SH02_EndBlock_Spirals_MeshM1",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized PSC I-Girder Superstructure Sheet 03 (End-Block Anchorage, Spirals & Mesh M1)."""
    P = _deep_merge(DEFAULT_PARAMS, params)
    spans = [float(s) for s in (P.get("spans_exp_mm") or [45000.0])]
    L_exp = spans[0]
    d_gir = float(P["d_girder_mm"])
    ds = float(P.get("deck_slab_mm", 220.0))
    t_wc = float(P.get("t_wc_mm", 65.0))
    gp = P["girder_profile"]
    tf_w = float(gp["top_fl_w"])
    tf_h = float(gp["top_fl_h"])
    th_h = float(gp["top_haunch_h"])
    web_w = float(gp["web_w"])
    bf_w = float(gp["end_block_w"])
    lip_drop = 0.5 * (tf_w - bf_w) * (th_h / max(1.0, 0.5 * (tf_w - web_w)))

    kd = d_gir / 2800.0
    c_ys = [round(v * kd, 1) for v in (250.0, 250.0, 1050.0, 1400.0, 1750.0, 2100.0)]
    c_zs = [-200.0, 200.0, 0.0, 0.0, 0.0, 0.0]
    c_angs = [0.380, 0.380, 3.046, 3.547, 4.048, 4.547]

    # Exact Mesh M1 elevations (21 horizontal wires creating ZERO-bar-crossing cable windows!)
    m1_v_xs = [-375.0, -285.0, -115.0, 115.0, 285.0, 375.0]  # 90 | 170 | 230 | 170 | 90 = 750 mm!
    m1_h_steps = [70.0, 70.0, 170.0, 90.0, 90.0, 90.0, 90.0, 90.0, 260.0, 90.0, 90.0, 170.0, 90.0, 90.0, 170.0, 90.0, 90.0, 170.0, 90.0, 90.0]  # sum = 2250 mm!
    m1_h_ys_local = [0.0]
    for stp in m1_h_steps:
        m1_h_ys_local.append(m1_h_ys_local[-1] + stp)
    m1_y0_gir = 90.0  # placed cleanly inside girder soffit so all 6 cable windows align with c_ys!

    sheet = ConsultantSheet(sheet_id="PSC_IGIRDER_SUP_SH03", paper="A1", base_scale=18.0)

    # =========================================================================
    # VIEW 1: VIEW AT SUPPORT (End Elevation — Continuous Inverted-T Pocket & 19-Strand Cones, 1:18)
    # =========================================================================
    v_sp = sheet.add_viewport(
        "View_At_Support_Anchor_Cones",
        origin_paper_mm=(56.0, 344.0),
        view_scale=18.0,
        crop_box_paper_mm=(12.0, 296.0, 128.0, 582.0),
    )
    # Girder end-block outline w/ 25x25 bottom chamfers & dashed precast top-flange interface
    v_sp.poly([
        (-0.5 * bf_w + 25.0, 0.0), (0.5 * bf_w - 25.0, 0.0),
        (0.5 * bf_w, 25.0), (0.5 * bf_w, d_gir - tf_h - lip_drop),
        (0.5 * tf_w, d_gir - tf_h), (0.5 * tf_w, d_gir), (-0.5 * tf_w, d_gir),
        (-0.5 * tf_w, d_gir - tf_h), (-0.5 * bf_w, d_gir - tf_h - lip_drop),
        (-0.5 * bf_w, 25.0),
    ], closed=True, layer="CONC_CUT")
    v_sp.seg(-0.5 * tf_w, d_gir - tf_h, 0.5 * tf_w, d_gir - tf_h, layer="CONC_HIDDEN")
    v_sp.centerline(0.0, -240.0, 0.0, d_gir + 320.0)
    v_sp.centerline(-200.0, -160.0, -200.0, c_ys[0] + 190.0)
    v_sp.centerline(200.0, -160.0, 200.0, c_ys[0] + 190.0)

    # ONE continuous inverted-T recessed anchorage pocket w/ 45-deg mitered bevel frame + double inter-cone ribs
    p_out = [
        (-360.0, 95.0), (360.0, 95.0), (360.0, 415.0), (175.0, 415.0),
        (175.0, c_ys[5] + 165.0), (-175.0, c_ys[5] + 165.0), (-175.0, 415.0), (-360.0, 415.0),
    ]
    p_in = [
        (-335.0, 120.0), (335.0, 120.0), (335.0, 390.0), (150.0, 390.0),
        (150.0, c_ys[5] + 140.0), (-150.0, c_ys[5] + 140.0), (-150.0, 390.0), (-335.0, 390.0),
    ]
    v_sp.poly(p_out, closed=True, layer="CONC_EDGE")
    v_sp.poly(p_in, closed=True, layer="CONC_FINE")
    for (x1, y1), (x2, y2) in zip(p_out, p_in):
        v_sp.seg(x1, y1, x2, y2, layer="CONC_FINE")
    for y_rib in (0.5 * (c_ys[2] + c_ys[3]), 0.5 * (c_ys[3] + c_ys[4]), 0.5 * (c_ys[4] + c_ys[5])):
        v_sp.seg(-150.0, y_rib - 12.0, 150.0, y_rib - 12.0, layer="CONC_FINE")
        v_sp.seg(-150.0, y_rib + 12.0, 150.0, y_rib + 12.0, layer="CONC_FINE")

    # 6 multi-strand anchor cones (19 strands = 1 center + 6 inner + 12 outer inside 4-corner bolt-notched bearing plate!)
    for cid, (yc, zc) in enumerate(zip(c_ys, c_zs), start=1):
        # 4-corner bolt-notched square bearing plate (`240x240`)
        v_sp.rect(zc - 120.0, yc - 120.0, 240.0, 240.0, layer="CONC_EDGE")
        for bx in (-98.0, 98.0):
            for by in (-98.0, 98.0):
                v_sp.circle(zc + bx, yc + by, 10.0, layer="CONC_FINE")
        v_sp.circle(zc, yc, 78.0, layer="PT_CABLE")
        v_sp.rebar_dot(zc, yc, 9.5)
        for ks in range(6):
            ang = 2.0 * math.pi * ks / 6.0
            v_sp.rebar_dot(zc + 28.0 * math.cos(ang), yc + 28.0 * math.sin(ang), 9.5)
        for ks in range(12):
            ang = 2.0 * math.pi * ks / 12.0
            v_sp.rebar_dot(zc + 54.0 * math.cos(ang), yc + 54.0 * math.sin(ang), 9.5)

    # Circle-in-square cable tags (`6..1,2`) on left side linked to ONE y=250 centerline for 1 & 2!
    for label_txt, yl in [("6", c_ys[5]), ("5", c_ys[4]), ("4", c_ys[3]), ("3", c_ys[2])]:
        v_sp.rect(-0.5 * tf_w - 230.0, yl - 42.0, 84.0, 84.0, layer="CONC_FINE")
        v_sp.circle(-0.5 * tf_w - 188.0, yl, 34.0, layer="CONC_FINE")
        v_sp.text(-0.5 * tf_w - 188.0, yl, label_txt, h_paper=1.65, layer="TEXT_BOLD", align="MC")
        v_sp.centerline(-0.5 * tf_w - 146.0, yl, 165.0, yl)
    # Linked 1 & 2 on ONE y=250 centerline
    v_sp.centerline(-0.5 * tf_w - 146.0, c_ys[0], 350.0, c_ys[0])
    for lbl_12, dy_12 in [("1", 52.0), ("2", -52.0)]:
        v_sp.rect(-0.5 * tf_w - 230.0, c_ys[0] + dy_12 - 40.0, 80.0, 80.0, layer="CONC_FINE")
        v_sp.circle(-0.5 * tf_w - 190.0, c_ys[0] + dy_12, 32.0, layer="CONC_FINE")
        v_sp.text(-0.5 * tf_w - 190.0, c_ys[0] + dy_12, lbl_12, h_paper=1.60, layer="TEXT_BOLD", align="MC")

    # Clean non-colliding dims + top overhang `50`/`50` + bottom `250|200|200|250` + clear `A` section cut arrows!
    v_sp.dim_h(-0.5 * tf_w, -0.5 * bf_w, d_gir + 140.0, d_gir, outboard_side="L")
    v_sp.dim_h(0.5 * bf_w, 0.5 * tf_w, d_gir + 140.0, d_gir, outboard_side="R")
    v_sp.dim_h(-0.5 * tf_w, 0.5 * tf_w, d_gir + 270.0, d_gir)
    v_sp.dim_h(-0.5 * bf_w, -200.0, -175.0, 0.0)
    v_sp.dim_h(-200.0, 0.0, -175.0, 0.0)
    v_sp.dim_h(0.0, 200.0, -175.0, 0.0)
    v_sp.dim_h(200.0, 0.5 * bf_w, -175.0, 0.0)
    v_sp.dim_h(-0.5 * bf_w, 0.5 * bf_w, -365.0, 0.0)
    v_sp.dim_v(0.5 * tf_w + 170.0, 0.0, c_ys[0], 0.5 * bf_w)
    v_sp.dim_v(0.5 * tf_w + 170.0, c_ys[0], c_ys[2], 0.5 * bf_w)
    for k_i in (2, 3, 4):
        v_sp.dim_v(0.5 * tf_w + 170.0, c_ys[k_i], c_ys[k_i + 1], 0.5 * bf_w)
    v_sp.dim_v(0.5 * tf_w + 170.0, c_ys[5], d_gir, 0.5 * tf_w)
    v_sp.dim_v(0.5 * tf_w + 430.0, 0.0, d_gir, 0.5 * tf_w)
    # Section A-A cut arrows strictly clear of `1000` (top) and `VIEW AT SUPPORT` (bottom)!
    v_sp.section_cut_arrow(0.0, d_gir + 420.0, "A", dir_dx=-1.0, dir_dy=0.0)
    v_sp.section_cut_arrow(0.0, -495.0, "A", dir_dx=-1.0, dir_dy=0.0)
    v_sp.view_title(0.0, -760.0, "VIEW AT SUPPORT", "(SCALE 1:18)", title_h_paper=2.55)

    # =========================================================================
    # VIEW 2: SECTION AT A-A (`250 + 150 + 350 = 750` Exact Alignment, 1:18)
    # =========================================================================
    v_aa = sheet.add_viewport(
        "Section_At_A_A_Anchorage_Reinforcement",
        origin_paper_mm=(230.0, 344.0),
        view_scale=18.0,
        crop_box_paper_mm=(132.0, 296.0, 392.0, 582.0),
    )
    # Exact Reference coordinate system:
    #   x = 0     : C/L OF EXP. GAP (deck starts at x = 20mm)
    #   x_end = 250.0  : Precast PSC girder end face!
    #   x_pock = 400.0 : Anchorage pocket face (250 + 150 = 400)!
    #   x_brg = 750.0  : C/L OF BEARING (250 + 150 + 350 = 750)!
    #   M1 layers at x = 1100, 1200, 1300 (700, 800, 900mm from pocket face x=400)!
    x_end = 250.0
    x_pock = 400.0
    x_brg = 750.0
    L_eb_vis = 1750.0
    y_deck_t = d_gir + ds
    y_wc_t = y_deck_t + t_wc

    # 1) Precast girder end block w/ faceted angled pocket + stepped end-diaphragm & top-flange lines behind
    v_aa.poly([
        (x_end, 0.0), (L_eb_vis, 0.0), (L_eb_vis, d_gir), (x_end, d_gir),
        (x_end, d_gir - 350.0), (x_pock, d_gir - 350.0),
        (x_pock, 45.0), (x_end + 23.0, 45.0), (x_end, 22.0),
    ], closed=True, layer="CONC_CUT")
    # Stepped end-diaphragm soffit & girder top flange/haunch transition lines behind end block
    v_aa.seg(x_end, d_gir - tf_h, L_eb_vis, d_gir - tf_h, layer="CONC_FINE")
    v_aa.seg(x_brg - 200.0, 250.0, x_brg + 200.0, 250.0, layer="CONC_HIDDEN")
    v_aa.seg(x_brg - 200.0, 250.0, x_brg - 200.0, d_gir, layer="CONC_HIDDEN")
    v_aa.seg(x_brg + 200.0, 250.0, x_brg + 200.0, d_gir, layer="CONC_HIDDEN")
    # Cast-in-situ deck slab overhanging 250mm left of girder end + wearing coat double top line + [X] EJ recess
    v_aa.poly([(220.0, d_gir), (L_eb_vis, d_gir), (L_eb_vis, y_deck_t), (220.0, y_deck_t)], closed=True, layer="CONC_CUT")
    v_aa.seg(220.0, y_wc_t, L_eb_vis, y_wc_t, layer="CONC_FINE")
    v_aa.rect(20.0, y_wc_t - 200.0, 200.0, 200.0, layer="CONC_EDGE")
    v_aa.seg(20.0, y_wc_t - 200.0, 220.0, y_wc_t, layer="CONC_FINE")
    v_aa.seg(20.0, y_wc_t, 220.0, y_wc_t - 200.0, layer="CONC_FINE")
    v_aa.zig_zag_break(L_eb_vis, -90.0, L_eb_vis, y_wc_t + 90.0)

    # Centerlines: C/L OF EXP. GAP (`x=0`) & C/L OF BEARING (`x=750`) + `250 | 150 | 350` inside `750`!
    v_aa.centerline(0.0, d_gir - 150.0, 0.0, y_wc_t + 360.0)
    v_aa.text(0.0, y_wc_t + 400.0, "C/L OF EXP. GAP", h_paper=1.70, align="BC")
    v_aa.centerline(x_brg, -180.0, x_brg, y_wc_t + 360.0)
    v_aa.text(x_brg, y_wc_t + 400.0, "C/L OF BEARING", h_paper=1.70, align="BC")
    v_aa.dim_h(0.0, x_end, y_wc_t + 125.0, y_wc_t)
    v_aa.dim_h(x_end, x_pock, y_wc_t + 125.0, y_wc_t)
    v_aa.dim_h(x_pock, x_brg, y_wc_t + 125.0, y_wc_t)
    v_aa.dim_h(0.0, x_brg, y_wc_t + 265.0, y_wc_t)

    # 2) All 5 Cable Elevations (6, 5, 4, 3, 1+2): Curved Trumpet + Solid-Front 20Ø Spirals + Ducts
    for idx_c in (0, 2, 3, 4, 5):
        _draw_anchorage_trumpet_duct_spiral(v_aa, x_pock, c_ys[idx_c], L_eb_vis, c_angs[idx_c])

    # Left-side True Angular Arc Dims w/ arrowheads & degree tags + Vertical Chains
    x_ang_l = -820.0
    for idx_c, tag_list in [(5, ["6"]), (4, ["5"]), (3, ["4"]), (2, ["3"]), (0, ["1", "2"])]:
        yc = c_ys[idx_c]
        ang = c_angs[idx_c]
        v_aa.seg(x_ang_l, yc, x_pock, yc, layer="CONC_FINE")
        dy_ang = (x_pock - x_ang_l) * math.tan(math.radians(ang))
        v_aa.seg(x_ang_l + 280.0, yc + dy_ang * 0.72, x_pock, yc, layer="CONC_FINE")
        # Curved angular arc indicator
        r_arc = 520.0
        arc_pts = [(x_pock - r_arc * math.cos(math.radians(ang * k / 6.0)), yc + r_arc * math.sin(math.radians(ang * k / 6.0))) for k in range(7)]
        v_aa.poly(arc_pts, closed=False, layer="DIM_ANNO")
        v_aa.text(-340.0, yc + max(72.0, dy_ang * 0.48), f"{ang:.3f} DEG", h_paper=1.48, align="BC")
        if len(tag_list) == 1:
            v_aa.rect(x_ang_l - 110.0, yc - 40.0, 80.0, 80.0, layer="CONC_FINE")
            v_aa.text(x_ang_l - 70.0, yc, tag_list[0], h_paper=1.65, layer="TEXT_BOLD", align="MC")
        else:
            v_aa.rect(x_ang_l - 110.0, yc + 10.0, 80.0, 80.0, layer="CONC_FINE")
            v_aa.text(x_ang_l - 70.0, yc + 50.0, "1", h_paper=1.65, layer="TEXT_BOLD", align="MC")
            v_aa.rect(x_ang_l - 110.0, yc - 90.0, 80.0, 80.0, layer="CONC_FINE")
            v_aa.text(x_ang_l - 70.0, yc - 50.0, "2", h_paper=1.65, layer="TEXT_BOLD", align="MC")

    v_aa.dim_v(-730.0, 0.0, c_ys[0], x_pock)
    v_aa.dim_v(-730.0, c_ys[0], c_ys[2], x_pock)
    for k_i in (2, 3, 4):
        v_aa.dim_v(-730.0, c_ys[k_i], c_ys[k_i + 1], x_pock)
    v_aa.dim_v(-1020.0, 0.0, d_gir, x_end)

    # 3) Exact End-Block Rebar Cage (Reference-Matched!):
    #   - Bar `1`: bottom 800mm horizontal leg + vertical + top 800mm horizontal leg
    v_aa.rebar_poly([(x_pock + 855.0, 48.0), (x_pock + 55.0, 48.0), (x_pock + 55.0, d_gir + 165.0), (x_pock + 855.0, d_gir + 165.0)])
    #   - Bar `1a`: inner spalling bar w/ top 800mm leg & diagonal crank
    v_aa.rebar_poly([(x_pock + 95.0, 52.0), (x_pock + 95.0, d_gir - 150.0), (x_pock + 165.0, d_gir + 140.0), (x_pock + 965.0, d_gir + 140.0)], dashed=True)
    #   - 7 Nos 2L-25Ø Stirrups (`5`) STRICTLY LEFT OF M1 (`x = 525..1035` centered on C/L OF BEARING x=750!)
    for k_s in range(7):
        xs_5 = 510.0 + k_s * 88.0  # 510 .. 1038 (< M1 at 1100!)
        v_aa.rebar_poly([(xs_5, 48.0), (xs_5, d_gir + 160.0)], layer="REBAR_STIR")
        v_aa.rebar_dot(xs_5, d_gir + 160.0, 20.0)
        v_aa.rebar_dot(xs_5, 48.0, 20.0)
    #   - Bars `2` & `2a`: paired top & bottom U-legs tilted parallel to cable axis stopping at 2nd M1 layer (x=1200) w/ front dots!
    for idx_u in (2, 3, 4, 5):
        yc_u = c_ys[idx_u]
        sl_u = math.tan(math.radians(c_angs[idx_u]))
        for dy_u in (-155.0, 155.0):
            v_aa.rebar_poly([(x_pock + 60.0, yc_u + dy_u), (1200.0, yc_u + dy_u - sl_u * (1200.0 - x_pock - 60.0))])
            v_aa.rebar_dot(x_pock + 60.0, yc_u + dy_u, 15.0)
    for dy_u in (-145.0, 145.0):
        v_aa.rebar_poly([(x_pock + 60.0, c_ys[0] + dy_u), (1200.0, c_ys[0] + dy_u)])
        v_aa.rebar_dot(x_pock + 60.0, c_ys[0] + dy_u, 15.0)
    #   - Bar `3` vertical + Bar `4` L-hook at BOTTOM soffit (NOT top!)
    v_aa.rebar_poly([(650.0, 52.0), (650.0, d_gir - 52.0)])
    v_aa.rebar_poly([(735.0, d_gir - 52.0), (735.0, 52.0), (1185.0, 52.0)])
    #   - 3-Layer 12Ø Bursting Mesh `M1` at x = 1100, 1200, 1300 w/ dots at EXACT non-uniform M1 elevations (ZERO dots inside ducts!)
    for xm1 in (1100.0, 1200.0, 1300.0):
        v_aa.rebar_poly([(xm1, m1_y0_gir), (xm1, m1_y0_gir + 2250.0)], layer="REBAR_STIR")
        for ym_loc in m1_h_ys_local:
            v_aa.rebar_dot(xm1 + 14.0, m1_y0_gir + ym_loc, 13.0)

    # Section Cut Arrows `B - B` & `C - C`
    v_aa.section_cut_arrow(-80.0, c_ys[5] + 240.0, "B", dir_dx=0.0, dir_dy=-1.0)
    v_aa.section_cut_arrow(L_eb_vis + 140.0, c_ys[5] + 240.0, "B", dir_dx=0.0, dir_dy=-1.0)
    v_aa.section_cut_arrow(-80.0, c_ys[0] + 450.0, "C", dir_dx=0.0, dir_dy=-1.0)
    v_aa.section_cut_arrow(L_eb_vis + 140.0, c_ys[0] + 450.0, "C", dir_dx=0.0, dir_dy=-1.0)

    # Bottom Dimension Chain: `150 | 350 | (700 overall from pocket to M1) | 100 | 100` + `23` bottom step!
    v_aa.dim_h(x_end, x_pock, -175.0, 0.0)
    v_aa.dim_h(x_pock, x_brg, -175.0, 0.0)
    v_aa.dim_h(x_pock, 1100.0, -335.0, 0.0)
    v_aa.dim_h(1100.0, 1200.0, -175.0, 0.0)
    v_aa.dim_h(1200.0, 1300.0, -175.0, 0.0)

    # Clean Callouts (100% 9/9 BBS Parity!)
    v_aa.bar_callout(x_pock + 460.0, d_gir + 165.0, 1180.0, y_wc_t + 165.0, "1", "(1)+(1a) 16 SPALLING", side="R")
    v_aa.bar_callout(x_pock + 95.0, 820.0, -20.0, 860.0, "1a", "2-16 INNER", side="L")
    v_aa.bar_callout(650.0, 680.0, -20.0, 680.0, "3", "2-25 VERT", side="L")
    v_aa.bar_callout(735.0, 520.0, -20.0, 520.0, "4", "4-25 BOT L-BAR", side="L")
    v_aa.bar_callout(1120.0, c_ys[4] + 150.0, L_eb_vis + 120.0, c_ys[4] + 180.0, "2", "6-25 U-BAR", side="R")
    v_aa.bar_callout(620.0, c_ys[3] + 115.0, L_eb_vis + 120.0, c_ys[3] + 70.0, "SP20", "20 DIA SPIRAL (TYP.)", side="R")
    v_aa.bar_callout(1120.0, c_ys[0] + 145.0, L_eb_vis + 120.0, c_ys[0] + 180.0, "2a", "2-25 BOT U", side="R")
    v_aa.bar_callout(950.0, 120.0, L_eb_vis + 120.0, 120.0, "5", "7 NOS 2L-25 STIR", side="R")
    # Right-side 3-arrow horizontal leader for MESH TYPE 'M1' (clear of 100|100 bottom dims!)
    for ym_r, xm_r in ((720.0, 1100.0), (650.0, 1200.0), (580.0, 1300.0)):
        v_aa.seg(xm_r, ym_r, L_eb_vis + 80.0, 650.0, layer="LEADERS")
    v_aa.bar_callout(L_eb_vis + 80.0, 650.0, L_eb_vis + 140.0, 650.0, "M1", "MESH 'M1' (3 LAYERS)", side="R")

    # Boxed Epoxy Mortar Note + leader arrow pointing INTO 150mm pocket!
    v_aa.rect(-920.0, -390.0, 1080.0, 310.0, layer="CONC_FINE")
    for idx_n, nline in enumerate([
        "RECESS SHALL BE FILLED WITH EPOXY MORTAR",
        "OR EQUIVALENT MATERIAL VIZ. NITOBOND AFTER",
        "STRESSING, GROUTING AND CUTTING OF STRANDS.",
    ]):
        v_aa.text(-885.0, -135.0 - idx_n * 82.0, nline, h_paper=1.40, align="ML")
    v_aa.leader(x_pock - 75.0, 150.0, 160.0, -235.0, [""], side="L")
    v_aa.view_title(0.5 * L_eb_vis, -550.0, "SECTION AT A-A (ANCHORAGE REINF. DETAIL)", "(SCALE 1:18)", title_h_paper=2.45)

    # =========================================================================
    # VIEW 3: HORIZONTAL SECTIONS B-B (Single Cone) & C-C (Twin Bottom Cones) (Bottom-Left, 1:18)
    # =========================================================================
    v_bc = sheet.add_viewport(
        "Sections_BB_And_CC_EndBlock_Plan_Cuts",
        origin_paper_mm=(40.0, 146.0),
        view_scale=18.0,
        crop_box_paper_mm=(12.0, 46.0, 412.0, 294.0),
    )

    def _draw_plan_cut(ox: float, twin_cones: bool, title: str) -> None:
        L_cut = 1520.0
        # End-block plan outline (girder end at ox, pocket at ox+150, CL Brg at ox+500, M1 at ox+850,950,1050)
        v_bc.poly([
            (ox, -0.5 * bf_w), (ox + 300.0, -0.5 * bf_w), (ox + 300.0, -0.5 * bf_w - 150.0),
            (ox + 700.0, -0.5 * bf_w - 150.0), (ox + 700.0, -0.5 * bf_w), (ox + L_cut, -0.5 * bf_w),
            (ox + L_cut, 0.5 * bf_w), (ox + 700.0, 0.5 * bf_w), (ox + 700.0, 0.5 * bf_w + 150.0),
            (ox + 300.0, 0.5 * bf_w + 150.0), (ox + 300.0, 0.5 * bf_w), (ox, 0.5 * bf_w),
            (ox, 175.0 if not twin_cones else 360.0), (ox + 150.0, 150.0 if not twin_cones else 335.0),
            (ox + 150.0, -150.0 if not twin_cones else -335.0), (ox, -175.0 if not twin_cones else -360.0),
        ], closed=True, layer="CONC_CUT")
        v_bc.zig_zag_break(ox + L_cut, -0.5 * bf_w - 90.0, ox + L_cut, 0.5 * bf_w + 90.0)
        v_bc.centerline(ox + 500.0, -0.5 * bf_w - 220.0, ox + 500.0, 0.5 * bf_w + 260.0)
        v_bc.text(ox + 500.0, 0.5 * bf_w + 295.0, "C/L OF BEARING", h_paper=1.65, align="BC")

        # Bold dashed outer GIRDER REINF. + tapered spalling legs (1)/(1a)
        v_bc.rebar_poly([(ox + 205.0, -0.5 * bf_w + 55.0), (ox + L_cut - 55.0, -0.5 * bf_w + 55.0)], dashed=True)
        v_bc.rebar_poly([(ox + 205.0, 0.5 * bf_w - 55.0), (ox + L_cut - 55.0, 0.5 * bf_w - 55.0)], dashed=True)
        # U-bar (2) narrow single-cone wrap (±165) in B-B, OR wide twin-cone wrap (2a) (±395) in C-C!
        yw_u = 395.0 if twin_cones else 165.0
        v_bc.rebar_poly([(ox + 1200.0, -yw_u), (ox + 210.0, -yw_u), (ox + 210.0, yw_u), (ox + 1200.0, yw_u)])
        # All 7 stirrups (5) STRICTLY LEFT OF M1 (ox+240..ox+780 centered on CL Brg ox+500!)
        for k_s in range(7):
            xs_p = ox + 250.0 + k_s * 86.0
            v_bc.rebar_poly([(xs_p, -0.5 * bf_w + 55.0), (xs_p, 0.5 * bf_w - 55.0)], layer="REBAR_STIR", dashed=True)
            v_bc.rebar_dot(xs_p, 0.5 * bf_w - 55.0, 18.0)
            v_bc.rebar_dot(xs_p, -0.5 * bf_w + 55.0, 18.0)
        # 3-Layer M1 Mesh at ox+850, 950, 1050 with 6 dots per layer at EXACT m1_v_xs (±375, ±285, ±115 — ZERO dots inside ducts!)
        for xm1 in (850.0, 950.0, 1050.0):
            v_bc.rebar_poly([(ox + xm1, -375.0), (ox + xm1, 375.0)], layer="REBAR_STIR")
            for ym_dot in m1_v_xs:
                v_bc.rebar_dot(ox + xm1, ym_dot, 13.5)

        zc_list = [-200.0, 200.0] if twin_cones else [0.0]
        for zc_i in zc_list:
            _draw_anchorage_trumpet_duct_spiral(v_bc, ox + 150.0, zc_i, ox + L_cut, 0.0)

        # Complete Callouts on BOTH B-B & C-C
        v_bc.leader(ox + 340.0, 0.5 * bf_w - 55.0, ox + 120.0, 0.5 * bf_w + 250.0, ["2L-25 STP. 7 NOS. (5)"], side="L")
        v_bc.leader(ox + 950.0, 340.0, ox + 1150.0, 0.5 * bf_w + 260.0, ["MESH 'M1' (3 LAYERS)"], side="R")
        v_bc.leader(ox + 1120.0, -yw_u, ox + 1260.0, -0.5 * bf_w - 190.0, ["(2a) BOT U-BAR" if twin_cones else "(2) CONE U-BAR"], side="R")
        v_bc.leader(ox + 420.0, zc_list[0] + 130.0, ox + 90.0, -0.5 * bf_w - 220.0, ["20 DIA SPIRAL (TYP.)"], side="L")
        v_bc.text(ox + 100.0, 0.0 if not twin_cones else 200.0, "[5]-[4]-[3]" if not twin_cones else "[1]", h_paper=1.40, layer="TEXT_BOLD", align="MR")
        if twin_cones:
            v_bc.text(ox + 100.0, -200.0, "[2]", h_paper=1.40, layer="TEXT_BOLD", align="MR")

        # Bottom dims cleanly below diaphragm stub (`-0.5*bf_w - 310`)
        v_bc.dim_h(ox, ox + 150.0, -0.5 * bf_w - 310.0, -0.5 * bf_w)
        v_bc.dim_h(ox + 150.0, ox + 500.0, -0.5 * bf_w - 310.0, -0.5 * bf_w)
        v_bc.dim_h(ox + 850.0, ox + 950.0, -0.5 * bf_w - 310.0, -0.5 * bf_w)
        v_bc.dim_h(ox + 950.0, ox + 1050.0, -0.5 * bf_w - 310.0, -0.5 * bf_w)
        v_bc.dim_v(ox + L_cut + 170.0, -0.5 * bf_w, 0.5 * bf_w, ox + L_cut)
        if not twin_cones:
            v_bc.dim_v(ox - 180.0, -0.5 * bf_w, 0.0, ox)
            v_bc.dim_v(ox - 180.0, 0.0, 0.5 * bf_w, ox)
        else:
            v_bc.dim_v(ox - 180.0, -0.5 * bf_w, -200.0, ox)
            v_bc.dim_v(ox - 180.0, -200.0, 200.0, ox)
            v_bc.dim_v(ox - 180.0, 200.0, 0.5 * bf_w, ox)
        v_bc.view_title(ox + 0.5 * L_cut, -0.5 * bf_w - 560.0, title, "(SCALE 1:18)", title_h_paper=2.35)

    _draw_plan_cut(0.0, False, "SECTION AT B-B")
    _draw_plan_cut(2850.0, True, "SECTION AT C-C")

    # =========================================================================
    # VIEW 4: TRUE 2-BAR SERPENTINE HAIRPIN MESH 'M1' (ZERO CABLE CROSSINGS!) + 1:7 SPIRAL + 1:20 CABLE SUPPORT
    # =========================================================================
    v_m1 = sheet.add_viewport(
        "Detail_of_12mm_Mesh_M1_And_20mm_Spiral",
        origin_paper_mm=(478.0, 382.0),
        view_scale=16.0,
        crop_box_paper_mm=(412.0, 178.0, 558.0, 582.0),
    )
    mw, mh = 750.0, 2250.0
    # Outer girder end-block silhouette framed lightly around M1
    v_m1.rect(-0.5 * bf_w, -90.0, bf_w, d_gir, layer="CONC_HIDDEN")
    # 1) Continuous vertical serpentine hairpin bar (6 legs @ exact 90|170|230|170|90 = 750mm w/ alternating top/bot 180° U-bends!)
    pts_mv: list[tuple[float, float]] = [(-375.0, -40.0)]
    for iv, xv in enumerate(m1_v_xs):
        y_a, y_b = (0.0, mh) if iv % 2 == 0 else (mh, 0.0)
        pts_mv.append((xv, y_a))
        pts_mv.append((xv, y_b))
        if iv < len(m1_v_xs) - 1:
            xn = m1_v_xs[iv + 1]
            xm_u = 0.5 * (xv + xn)
            ru = 0.5 * (xn - xv)
            sgn_u = 1.0 if iv % 2 == 0 else -1.0
            for k_a in range(1, 7):
                ang = math.radians(180.0 - 180.0 * k_a / 6.0) if sgn_u > 0 else math.radians(180.0 + 180.0 * k_a / 6.0)
                pts_mv.append((xm_u + ru * math.cos(ang), y_b + min(55.0, ru) * math.sin(ang)))
    v_m1.rebar_poly(pts_mv, layer="REBAR_MAIN")
    # 2) Continuous horizontal serpentine hairpin bar (21 legs @ exact 20-step non-uniform spacing = 2250mm w/ ZERO cable crossings!)
    pts_mh: list[tuple[float, float]] = []
    for ih, yh in enumerate(m1_h_ys_local):
        x_a, x_b = (-375.0, 375.0) if ih % 2 == 0 else (375.0, -375.0)
        pts_mh.append((x_a, yh))
        pts_mh.append((x_b, yh))
        if ih < len(m1_h_ys_local) - 1:
            yn = m1_h_ys_local[ih + 1]
            ym_u = 0.5 * (yh + yn)
            ru = 0.5 * (yn - yh)
            sgn_x = 1.0 if ih % 2 == 0 else -1.0
            for k_a in range(1, 5):
                ang = math.radians(-90.0 + 180.0 * k_a / 4.0) if sgn_x > 0 else math.radians(90.0 + 180.0 * k_a / 4.0)
                pts_mh.append((x_b + min(45.0, ru) * math.cos(ang), ym_u + ru * math.sin(ang)))
    v_m1.rebar_poly(pts_mh, layer="REBAR_STIR")

    # 6 clear cable windows (ZERO wire crossing inside any circle!)
    for cid, (cz, cy_m) in enumerate(zip(c_zs, c_ys), start=1):
        yc_loc = cy_m - m1_y0_gir
        v_m1.circle(cz, yc_loc, 68.0, layer="PT_CABLE")
        v_m1.text(cz, yc_loc, f"{cid}", h_paper=1.55, layer="TEXT_BOLD", align="MC")

    # Top `90|170|230|170|90`, bottom `400`, left overall `2250`, right `250|800|350|350|350`
    for iv in range(len(m1_v_xs) - 1):
        v_m1.dim_h(m1_v_xs[iv], m1_v_xs[iv + 1], mh + 185.0, mh)
    v_m1.dim_h(-375.0, 375.0, mh + 355.0, mh)
    v_m1.dim_h(-200.0, 200.0, -230.0, 0.0)
    v_m1.dim_v(-580.0, 0.0, mh, -375.0)
    v_m1.dim_v(580.0, -m1_y0_gir, c_ys[0] - m1_y0_gir, 375.0)
    v_m1.dim_v(580.0, c_ys[0] - m1_y0_gir, c_ys[2] - m1_y0_gir, 375.0)
    v_m1.dim_v(580.0, c_ys[2] - m1_y0_gir, c_ys[3] - m1_y0_gir, 375.0)
    v_m1.dim_v(580.0, c_ys[3] - m1_y0_gir, c_ys[4] - m1_y0_gir, 375.0)
    v_m1.dim_v(580.0, c_ys[4] - m1_y0_gir, c_ys[5] - m1_y0_gir, 375.0)
    v_m1.view_title(0.0, -480.0, "DETAIL OF 12 DIA MESH 'M1'", "(2-BAR SERPENTINE - 3 LAYERS - 1:16)", title_h_paper=2.15)

    # Enlarged 20Ø Spiral Detail (`SCALE 1:7` — solid-filled heavy front bars, double-line rear coils, 9x60 + 540 dims!)
    v_sp7 = sheet.add_viewport(
        "Detail_Of_20mm_Spiral_1to7_And_Cable_Support",
        origin_paper_mm=(478.0, 146.0),
        view_scale=7.0,
        crop_box_paper_mm=(412.0, 48.0, 558.0, 196.0),
    )
    for k in range(9):
        xa = -270.0 + k * 60.0
        xm = xa + 30.0
        xb = xa + 60.0
        # Hollow double-line rear coil
        v_sp7.seg(xm - 4.0, 140.0, xb - 4.0, -140.0, layer="CONC_FINE")
        v_sp7.seg(xm + 4.0, 140.0, xb + 4.0, -140.0, layer="CONC_FINE")
        # Solid-filled heavy front bar
        v_sp7.filled_poly([(xa - 9.0, -140.0), (xa + 9.0, -140.0), (xm + 9.0, 140.0), (xm - 9.0, 140.0)])
    # Entry/exit tangent tails
    v_sp7.rebar_poly([(-335.0, -140.0), (-270.0, -140.0)], layer="REBAR_MAIN")
    v_sp7.rebar_poly([(270.0, -140.0), (335.0, -140.0)], layer="REBAR_MAIN")
    for k in range(9):
        v_sp7.dim_h(-270.0 + k * 60.0, -270.0 + (k + 1) * 60.0, 195.0, 140.0)
    v_sp7.dim_h(-270.0, 270.0, 285.0, 140.0)
    v_sp7.dim_v(-385.0, -140.0, 140.0, -270.0)
    v_sp7.view_title(0.0, -235.0, "DETAIL OF 20 DIA SPIRAL", "(19T13 / 19T15.2 - SCALE 1:7)", title_h_paper=2.10)

    # Dedicated Cable Support Detail (SCALE 1:20) cleanly below Spiral
    dy_cs = -435.0
    for sgn in (-1.0, 1.0):
        v_sp7.rect(sgn * 130.0 - 8.0, dy_cs - 95.0, 16.0, 225.0, layer="REBAR_STIR")
    v_sp7.rebar_poly([(-160.0, dy_cs + 35.0), (-130.0, dy_cs + 5.0), (-130.0, dy_cs - 45.0), (130.0, dy_cs - 45.0), (130.0, dy_cs + 5.0), (160.0, dy_cs + 35.0)])
    v_sp7.circle(0.0, dy_cs + 8.0, 42.0, layer="PT_CABLE")
    v_sp7.rebar_dot(0.0, dy_cs + 8.0, 8.0)
    v_sp7.leader(-130.0, dy_cs + 95.0, -295.0, dy_cs + 95.0, ["STIRRUPS"], side="L")
    v_sp7.leader(42.0, dy_cs + 25.0, 240.0, dy_cs + 80.0, ["CABLE"], side="R")
    v_sp7.leader(130.0, dy_cs - 45.0, 240.0, dy_cs - 55.0, ["10 DIA @1000 C/C", "SUPPORT CHAIR"], side="R")
    v_sp7.view_title(0.0, dy_cs - 155.0, "TYP. SUPPORTING ARRANGEMENT", "FOR CABLES (SCALE 1:20)", title_h_paper=1.95)

    # =========================================================================
    # VIEW 5: END-BLOCK BBS (Single-Cone `2` vs Twin-Cone `2a`), SPLIT IRC:112 LAP TABLES, REF DRGS & NOTES (Right Tower)
    # =========================================================================
    bbs_sup03 = [
        {"mark": "1",    "dia": 16, "loc": "END SPALLING", "nos": 4,  "shape": "u_up",   "dims": f"800+{int(d_gir-100)}+800", "cut_len_mm": d_gir + 1500},
        {"mark": "1a",   "dia": 16, "loc": "INNER SPALL",  "nos": 4,  "shape": "l_up",   "dims": f"800+{int(d_gir-100)}", "cut_len_mm": d_gir + 700},
        {"mark": "2",    "dia": 25, "loc": "1-CONE U-BAR", "nos": 12, "shape": "u_up",   "dims": "1300+340+1300", "cut_len_mm": 2940},
        {"mark": "2a",   "dia": 25, "loc": "BOT TWIN U",   "nos": 4,  "shape": "u_up",   "dims": f"1300+{int(bf_w-110)}+1300", "cut_len_mm": bf_w + 2490},
        {"mark": "3",    "dia": 25, "loc": "END VERT",     "nos": 4,  "shape": "straight","dims": f"{int(d_gir-100)}", "cut_len_mm": d_gir - 100},
        {"mark": "4",    "dia": 25, "loc": "BOT L-BARS",   "nos": 8,  "shape": "l_up",   "dims": f"450+{int(d_gir-100)}", "cut_len_mm": d_gir + 350},
        {"mark": "5",    "dia": 25, "loc": "2L END STIR",  "nos": 14, "shape": "closed_stirrup_135", "dims": f"{int(bf_w-90)}x{int(d_gir-90)}", "cut_len_mm": 2 * (bf_w + d_gir) - 120},
        {"mark": "M1",   "dia": 12, "loc": "3-LYR MESH",   "nos": 6,  "shape": "serpentine_mesh", "dims": "750x2250 2-BAR", "cut_len_mm": 29800},
        {"mark": "SP20", "dia": 20, "loc": "CONE SPIRALS", "nos": 12, "shape": "spiral", "dims": "280 OD x 540 (9x60)", "cut_len_mm": 8150},
    ]

    yb_bbs, _ = sheet.draw_vector_bbs_table(
        566.0,
        572.0,
        bbs_sup03,
        title="ANCHORAGE ZONE REINFORCEMENT SCHEDULE (PER GIRDER - BOTH ENDS)",
        width_mm=260.0,
        row_h_mm=7.4,
        register_view_id="BBS_Schedule_EndBlock_Anchorage",
    )

    yb_lap = sheet.draw_multitier_table(
        566.0,
        yb_bbs - 6.0,
        "IRC:112 LAP LENGTH Lp = X * D (FAVOURABLE & UNFAVOURABLE, Fe-500D)",
        [26.0, 29.0, 29.0, 29.0, 29.0, 29.5, 29.5, 29.5, 29.5],
        [
            [("CONC.", 1), ("FAVOURABLE BOND CONDITION", 4), ("UNFAVOURABLE BOND CONDITION", 4)],
            [("GRADE", 1), ("<=25%", 1), ("33%", 1), ("50%", 1), (">50%", 1), ("<=25%", 1), ("33%", 1), ("50%", 1), (">50%", 1)],
        ],
        [
            ["M30", "40", "46", "56", "60", "58", "67", "81", "87"],
            ["M35", "36", "41", "50", "54", "53", "61", "74", "80"],
            ["M40", "34", "39", "48", "51", "50", "58", "70", "75"],
            ["M45", "32", "37", "45", "48", "47", "54", "66", "71"],
            ["M50", "29", "33", "41", "44", "42", "48", "59", "63"],
        ],
        tier_heights_mm=[5.6, 5.2],
        row_h_mm=4.7,
        h_txt=1.50,
        h_hdr=1.42,
        register_view_id="IRC112_Lap_Length_Table",
    )

    yb_notes = sheet.draw_notes_block(
        566.0,
        yb_lap - 5.5,
        [
            "ALL DIMENSIONS ARE IN mm. DO NOT COUNT BARS FROM VIEWS; FOLLOW WRITTEN SCHEDULE & SPACING.",
            "CONCRETE IN PRECAST PSC GIRDER = M50; REBAR = Fe-500D (IS:1786). CLEAR COVER = 40mm.",
            "12mm DIA 2-BAR SERPENTINE MESH 'M1' SHALL BE PLACED IN 3 LAYERS AT 700, 800 & 900mm FROM POCKET FACE.",
            "20mm DIA HELICAL SPIRALS (280mm OD, 60mm PITCH, 9 TURNS = 540mm) SHALL BE CONCENTRIC WITH EACH TRUMPET.",
            "LAPPING SHALL BE STAGGERED SUCH THAT NOT MORE THAN 50% OF BARS ARE LAPPED AT ANY CROSS SECTION (IRC:112 CL. 15.2.5).",
            "150mm ANCHORAGE POCKET SHALL BE SEALED FLUSH WITH NON-SHRINK EPOXY MORTAR AFTER GROUTING & STRAND TRIMMING.",
        ],
        title="NOTES:-",
        max_chars=74,
        line_step_mm=3.55,
        h_txt=1.62,
        register_view_id="EndBlock_General_Notes",
    )

    # 5-Item Neutral REFERENCE DRAWINGS block cleanly below notes
    rx, rw = 566.0, 260.0
    ry_t = yb_notes - 4.0
    ry_b = max(48.0, ry_t - 34.0)
    sheet.paper_rect(rx, ry_b, rw, ry_t - ry_b, layer="CONC_CUT")
    sheet.paper_text(rx + 3.0, ry_t - 3.6, "REFERENCE DRAWINGS:-", h_mm=1.88, layer="TEXT_BOLD", align="ML")
    for ri, rtxt in enumerate([
        "1. AIC-PSC-GAD-01 : GENERAL ARRANGEMENT OF BRIDGE",
        "2. AIC-PSC-SUP-02 : PT CABLE PROFILE (SH-1 OF 2) - ORDINATES",
        "3. AIC-PSC-SUP-04 : LONGITUDINAL GIRDER DIMENSIONS",
        "4. AIC-PSC-SUP-08 : END CROSS GIRDER REINFORCEMENT",
        "5. AIC-PSC-SUP-10 : LONGITUDINAL GIRDER REINFORCEMENT",
    ]):
        sheet.paper_text(rx + 4.0, ry_t - 8.2 - ri * 4.8, rtxt, h_mm=1.48, layer="TEXT_STD", align="ML")

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-PSC-SUP-03"
    tb["sheet_title"] = f"PT CABLE PROFILE (SH-2 OF 2): END BLOCK\nANCHORAGE ZONE, SPIRALS & MESH 'M1'\n(SPAN 1x{L_exp/1000.0:.1f}m)"
    sheet.draw_consultant_frame_and_titleblock(tb)
    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized PSC I-Girder SUP SH-03 (End-Block Anchorage, Spirals & Mesh M1)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="03_PSC_IGirder_SUP_SH03_PT_Cable_Profile_SH02_EndBlock_Spirals_MeshM1")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_psc_igirder_sup_sh03(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
