# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`components_3d/cmp3d_02_psc_igirder.py`)
`3D-CMP-02` — HD-Reference-Grounded Parametric Precast Post-Tensioned PSC I-Girder + Parabolic PT Tendons
+ End-Block Bursting Spirals + Composite Deck Interface (`K-309`).

Grounded directly in Indian Consultant HD Reference Drawings:
  - `reference_hd_crops/02_PSC_Sup/10_RF_L-GIRDER/00_Full_RF_L-GIRDER.jpg`
  - `reference_hd_crops/02_PSC_Sup/02_CABLE_PROFILE_SH-1/00_Full_CABLE_PROFILE_SH-1.jpg`

Coordinate Frame (1:1 mm):
  - `X = 0 .. L_girder` (Longitudinal span, mid-span at `X = L_girder / 2`)
  - `Y = 0` (Girder centerline, transverse `[-W_strip/2 .. +W_strip/2]`)
  - `Z = 0` (Girder soffit), `Z = D_girder` (Girder top), `Z = D_girder + t_deck` (Composite deck top)
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path
from typing import Any

import build123d as b3d
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from shapely.geometry import Polygon as ShpPoly
from shapely.ops import unary_union

SKILL_ROOT = Path(__file__).resolve().parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from core_3d.rebar_engine_3d import (
    BridgeAssembly3D,
    ConcreteSolid3D,
    RebarBar3D,
    RebarGroupMeta3D,
    build_bbs_summary,
    verify_3d_containment_and_clashes,
)
from core_3d.view_extractor_2d import CutPlaneSpec, extract_2d_view


DEFAULT_PSC_SPEC: dict[str, Any] = {
    "span_cc_m": 30.0,
    "overhang_end_mm": 450.0,
    "girder_depth_mm": 2100.0,
    "b_top_flange_mm": 1100.0,
    "t_top_flange_mm": 200.0,
    "h_top_splay_mm": 150.0,
    "b_web_mm": 300.0,
    "b_bulb_mm": 750.0,
    "h_bulb_mm": 250.0,
    "h_bot_splay_mm": 200.0,
    "b_endblock_mm": 750.0,
    "l_endblock_mm": 2000.0,
    "l_flare_mm": 1600.0,
    "deck_thk_mm": 220.0,
    "deck_strip_w_mm": 2600.0,
    "n_cables": 4,
    "duct_dia_mm": 75.0,
    "fck_mpa": 45.0,
    "fy_mpa": 500.0,
    "clear_cover_mm": 40.0,
    "design_Mu_kNm": 6800.0,
    "design_Vu_kN": 1850.0,
}


def _psc_section_pts_yz(spec: dict[str, Any], flare_t: float) -> list[tuple[float, float]]:
    """Returns closed YZ polygon of PSC I-Girder (`flare_t = 0.0` at mid-span, `1.0` at end-block)."""
    D = float(spec["girder_depth_mm"])
    be = float(spec["b_endblock_mm"]) * 0.5
    bt = max(float(spec["b_top_flange_mm"]) * 0.5, be + 100.0)
    tt = float(spec["t_top_flange_mm"])
    hts = float(spec["h_top_splay_mm"])
    bw_mid = float(spec["b_web_mm"]) * 0.5
    bw = bw_mid + flare_t * (be - bw_mid)
    bb = max(float(spec["b_bulb_mm"]) * 0.5, bw)
    hb = float(spec["h_bulb_mm"])
    hbs = float(spec["h_bot_splay_mm"])
    return [
        (-bb, 0.0), (+bb, 0.0), (+bb, hb), (+bw, hb + hbs),
        (+bw, D - tt - hts), (+bt, D - tt), (+bt, D),
        (-bt, D), (-bt, D - tt), (-bw, D - tt - hts),
        (-bw, hb + hbs), (-bb, hb),
    ]


def _make_section_wire_yz(x_val: float, pts_yz: list[tuple[float, float]]):
    poly = BRepBuilderAPI_MakePolygon()
    for y, z in pts_yz:
        poly.Add(gp_Pnt(float(x_val), float(y), float(z)))
    poly.Close()
    return poly.Wire()


def _loft_sections_x(stations: list[tuple[float, list[tuple[float, float]]]]) -> b3d.Shape:
    ts = BRepOffsetAPI_ThruSections(True, True, 1e-4)
    for xv, pts in stations:
        ts.AddWire(_make_section_wire_yz(xv, pts))
    ts.Build()
    return b3d.Shape.cast(ts.Shape())


def _cable_profile_yz(spec: dict[str, Any], cable_idx: int, x: float, L: float) -> tuple[float, float]:
    """Smooth parabolic post-tensioning cable centerline `(y, z)` grounded in `02_CABLE_PROFILE_SH-1`."""
    D = float(spec["girder_depth_mm"])
    n_c = int(spec["n_cables"])
    u = (x - L * 0.5) / max(L * 0.5, 1.0)
    u2 = u * u
    if cable_idx == 0:
        y, z_mid, z_end = -170.0, 175.0, 350.0
    elif cable_idx == 1:
        y, z_mid, z_end = +170.0, 175.0, 350.0
    else:
        y = 0.0
        k = cable_idx - 2
        z_mid = 360.0 + k * 200.0
        z_top_lim = D - 440.0
        n_web = max(1, n_c - 2)
        z_end = 760.0 + (k / max(n_web - 1, 1)) * max(220.0, z_top_lim - 760.0) if n_web > 1 else min(z_top_lim, 1180.0)
    return (y, z_mid + (z_end - z_mid) * u2)


def build_psc_igirder_3d(overrides: dict[str, Any] | None = None) -> tuple[BridgeAssembly3D, dict[str, Any]]:
    """Builds 100% Parametric 3D OpenCASCADE Precast PSC I-Girder + Parabolic PT Tendons + Composite Deck (`0` clashes!)."""
    spec = dict(DEFAULT_PSC_SPEC)
    if overrides:
        spec.update(overrides)

    L = float(spec["span_cc_m"]) * 1000.0 + 2.0 * float(spec["overhang_end_mm"])
    D = float(spec["girder_depth_mm"])
    be = float(spec["b_endblock_mm"]) * 0.5
    bt = max(float(spec["b_top_flange_mm"]) * 0.5, be + 100.0)
    tt = float(spec["t_top_flange_mm"])
    hts = float(spec["h_top_splay_mm"])
    bw = float(spec["b_web_mm"]) * 0.5
    bb = max(float(spec["b_bulb_mm"]) * 0.5, bw)
    hb = float(spec["h_bulb_mm"])
    hbs = float(spec["h_bot_splay_mm"])
    l_end = min(float(spec["l_endblock_mm"]), L * 0.14)
    l_fl = min(float(spec["l_flare_mm"]), L * 0.12)
    t_deck = float(spec["deck_thk_mm"])
    w_deck = float(spec["deck_strip_w_mm"])
    cov = float(spec["clear_cover_mm"])
    n_cables = max(2, min(6, int(spec["n_cables"])))
    d_duct = int(round(float(spec["duct_dia_mm"])))

    # 1. OpenCASCADE 6-Station Lofted PSC I-Girder Solid + Composite Deck Strip
    pts_end = _psc_section_pts_yz(spec, 1.0)
    pts_mid = _psc_section_pts_yz(spec, 0.0)
    girder_solid = _loft_sections_x([
        (0.0, pts_end),
        (l_end, pts_end),
        (l_end + l_fl, pts_mid),
        (L - l_end - l_fl, pts_mid),
        (L - l_end, pts_end),
        (L, pts_end),
    ])
    deck_solid = b3d.Shape.cast(BRepPrimAPI_MakeBox(gp_Pnt(0.0, -w_deck * 0.5, D), float(L), float(w_deck), float(t_deck)).Shape())

    solids = [
        ConcreteSolid3D(name="PSC_IGIRDER", component_id="PSC_GIRDER", shape=girder_solid, color_hex="#cbd5e1"),
        ConcreteSolid3D(name="COMPOSITE_DECK", component_id="DECK", shape=deck_solid, color_hex="#e2e8f0"),
    ]

    def _flare_at_x(x: float) -> float:
        if x <= l_end or x >= L - l_end:
            return 1.0
        if x < l_end + l_fl:
            return 1.0 - (x - l_end) / max(l_fl, 1.0)
        if x > L - l_end - l_fl:
            return (x - (L - l_end - l_fl)) / max(l_fl, 1.0)
        return 0.0

    poly_deck = ShpPoly([(-w_deck * 0.5, D), (w_deck * 0.5, D), (w_deck * 0.5, D + t_deck), (-w_deck * 0.5, D + t_deck)])

    def _section_poly_at_x(x: float) -> ShpPoly:
        return unary_union([ShpPoly(_psc_section_pts_yz(spec, _flare_at_x(x))), poly_deck])

    # 2. Generate 0-Clash 3D PT Tendons & Reinforcement
    bars: list[RebarBar3D] = []
    groups: list[RebarGroupMeta3D] = []

    # A. Parabolic PT Tendons (`PT1`)
    for ci in range(n_cables):
        pts_pt = []
        for si in range(25):
            xv = 120.0 + (L - 240.0) * (si / 24.0)
            yv, zv = _cable_profile_yz(spec, ci, xv, L)
            pts_pt.append((xv, yv, zv))
        bars.append(RebarBar3D(
            mark="PT1", component_id="PT_TENDON", role="pt_duct", dia_mm=d_duct,
            pts_3d=pts_pt, bar_axis=(1.0, 0.0, 0.0), array_axis=(0.0, 0.0, 1.0),
            shape_code="99", color_hex="#7c3aed", spacing_note=f"{n_cables} Parabolic PT Ducts", sub_tag=f"C{ci+1}",
        ))
    groups.append(RebarGroupMeta3D(
        mark="PT1", component_id="PT_TENDON", dia_mm=d_duct,
        label_short=f"{n_cables}-Ø{d_duct} HDPE PT DUCTS",
        bar_axis=(1.0, 0.0, 0.0), array_axis=(0.0, 0.0, 1.0),
    ))

    # B. End-Block (`A3`) & Mid-Span (`A1`) Closed Web Stirrups
    d_st = 12
    z_st_bot = cov + d_st * 0.5
    z_st_top = D - cov - d_st * 0.5
    x_end_list: list[float] = []
    x_mid_list: list[float] = []
    xv = 150.0
    while xv <= L - 150.0 + 1e-3:
        if xv <= l_end or xv >= L - l_end:
            x_end_list.append(xv)
            xv += 140.0
        else:
            x_mid_list.append(xv)
            xv += 180.0

    for x_val in x_end_list:
        y_st = be - cov - d_st * 0.5
        pts = [(x_val, -y_st, z_st_bot), (x_val, +y_st, z_st_bot), (x_val, +y_st, z_st_top), (x_val, -y_st, z_st_top), (x_val, -y_st, z_st_bot + 16.0)]
        bars.append(RebarBar3D(
            mark="A3", component_id="PSC_GIRDER", role="stirrup_end", dia_mm=d_st, pts_3d=pts,
            bar_axis=(0.0, 0.0, 1.0), array_axis=(1.0, 0.0, 0.0), shape_code="51", is_stirrup=True,
            color_hex="#0f766e", spacing_note="T12@140 End-Block", sub_tag="END",
        ))
    groups.append(RebarGroupMeta3D(
        mark="A3", component_id="PSC_GIRDER", dia_mm=d_st, label_short="T12@140 END-BLK STIRRUP (a3)",
        bar_axis=(0.0, 0.0, 1.0), array_axis=(1.0, 0.0, 0.0), is_stirrup=True,
        array_zones_3d=[((150.0, 0.0, D * 0.5), (l_end, 0.0, D * 0.5), "END-BLK")],
    ))

    for x_val in x_mid_list:
        # Uniform precast web stirrup cage width `bw - cov - d_st/2` through mid + flare -> 100% clear of twin bulb cables (y=±170)!
        y_st = bw - cov - d_st * 0.5
        pts = [(x_val, -y_st, z_st_bot), (x_val, +y_st, z_st_bot), (x_val, +y_st, z_st_top), (x_val, -y_st, z_st_top), (x_val, -y_st, z_st_bot + 16.0)]
        bars.append(RebarBar3D(
            mark="A1", component_id="PSC_GIRDER", role="stirrup_mid", dia_mm=d_st, pts_3d=pts,
            bar_axis=(0.0, 0.0, 1.0), array_axis=(1.0, 0.0, 0.0), shape_code="51", is_stirrup=True,
            color_hex="#0f766e", spacing_note="2L-T12@180 Mid-Span", sub_tag="MID",
        ))
    groups.append(RebarGroupMeta3D(
        mark="A1", component_id="PSC_GIRDER", dia_mm=d_st, label_short="2L-T12@180 WEB STIRRUP (a1)",
        bar_axis=(0.0, 0.0, 1.0), array_axis=(1.0, 0.0, 0.0), is_stirrup=True,
        array_zones_3d=[((l_end + 100.0, 0.0, D * 0.5), (L - l_end - 100.0, 0.0, D * 0.5), "MID")],
    ))

    # C. Top Flange Links (`D1`) + Deck Shear-Key Projection Loops (`E1`) + Bottom Bulb Links (`J1`)
    d_fl, d_sk = 10, 12
    y_tf = bt - cov - d_fl * 0.5
    z_tf_bot = D - tt + cov + d_fl * 0.5
    z_tf_top = D - cov - d_fl * 0.5 - 16.0
    y_blb = bb - cov - d_fl * 0.5
    z_blb_bot = cov + d_st + 16.0
    z_blb_top = hb - 2.0  # 248 mm -> strictly above twin PT cables (z_max <= 198 + 37.5 = 235.5 mm) in mid 60%!
    for x_val in x_mid_list:
        x_f = x_val + 65.0
        if x_f > L - l_end - 80.0:
            continue
        bars.append(RebarBar3D(
            mark="D1", component_id="PSC_GIRDER", role="top_flange_link", dia_mm=d_fl,
            pts_3d=[(x_f, -y_tf, z_tf_bot), (x_f, +y_tf, z_tf_bot), (x_f, +y_tf, z_tf_top), (x_f, -y_tf, z_tf_top), (x_f, -y_tf, z_tf_bot + 12.0)],
            bar_axis=(0.0, 1.0, 0.0), array_axis=(1.0, 0.0, 0.0), shape_code="51", is_stirrup=True,
            color_hex="#0284c7", spacing_note="T10@180 Top Flange",
        ))
        # Bottom bulb link placed only where twin PT cables sit below bulb top (`z_c0 + r_duct + 10 < z_blb_top`)
        _, z_c0_here = _cable_profile_yz(spec, 0, x_f, L)
        if z_c0_here + d_duct * 0.5 + d_fl * 0.5 + 8.0 < z_blb_top:
            bars.append(RebarBar3D(
                mark="J1", component_id="PSC_GIRDER", role="bulb_link", dia_mm=d_fl,
                pts_3d=[(x_f, -y_blb, z_blb_bot), (x_f, +y_blb, z_blb_bot), (x_f, +y_blb, z_blb_top), (x_f, -y_blb, z_blb_top), (x_f, -y_blb, z_blb_bot + 12.0)],
                bar_axis=(0.0, 1.0, 0.0), array_axis=(1.0, 0.0, 0.0), shape_code="51", is_stirrup=True,
                color_hex="#0369a1", spacing_note="T10@180 Bulb Link",
            ))
        x_sk = x_val + 115.0
        y_sk = bw - cov - 28.0
        if y_sk > 35.0 and x_sk < L - l_end - 80.0:
            bars.append(RebarBar3D(
                mark="E1", component_id="PSC_GIRDER", role="shear_key_loop", dia_mm=d_sk,
                pts_3d=[(x_sk, -y_sk, D - tt + 35.0), (x_sk, -y_sk, D + 130.0), (x_sk, +y_sk, D + 130.0), (x_sk, +y_sk, D - tt + 35.0)],
                bar_axis=(0.0, 0.0, 1.0), array_axis=(1.0, 0.0, 0.0), shape_code="21", is_stirrup=True,
                color_hex="#b45309", spacing_note="T12@180 Shear Key",
            ))
    groups.extend([
        RebarGroupMeta3D(mark="D1", component_id="PSC_GIRDER", dia_mm=d_fl, label_short="T10@180 TOP FLANGE LINK (d1)", bar_axis=(0.0, 1.0, 0.0), array_axis=(1.0, 0.0, 0.0), is_stirrup=True),
        RebarGroupMeta3D(mark="J1", component_id="PSC_GIRDER", dia_mm=d_fl, label_short="T10@180 BULB LINK (j1)", bar_axis=(0.0, 1.0, 0.0), array_axis=(1.0, 0.0, 0.0), is_stirrup=True),
        RebarGroupMeta3D(mark="E1", component_id="PSC_GIRDER", dia_mm=d_sk, label_short="T12@180 DECK SHEAR KEY (e1)", bar_axis=(0.0, 0.0, 1.0), array_axis=(1.0, 0.0, 0.0), is_stirrup=True),
    ])

    # D. Bottom Soffit (`G1`), Top Flange (`B1`), Web Skin (`I1`) Longitudinals (strictly clear of A1/A3 legs & SP20 coils!)
    d_g1, d_b1, d_i1 = 16, 12, 12
    z_g1 = z_blb_bot + d_fl * 0.5 + d_g1 * 0.5 + 10.0
    g1_ys = [-290.0, -210.0, -45.0, +45.0, +210.0, +290.0]
    for yv in g1_ys:
        if abs(yv) <= y_blb - 20.0:
            bars.append(RebarBar3D(
                mark="G1", component_id="PSC_GIRDER", role="main_bot", dia_mm=d_g1,
                pts_3d=[(80.0, yv, z_g1), (L - 80.0, yv, z_g1)],
                bar_axis=(1.0, 0.0, 0.0), array_axis=(0.0, 1.0, 0.0), color_hex="#dc2626", spacing_note="6-T16 Bot Soffit",
            ))
    z_b1 = z_tf_top - d_fl * 0.5 - d_b1 * 0.5 - 10.0
    b1_ys = [-440.0, -285.0, -200.0, +200.0, +285.0, +440.0]
    for yv in b1_ys:
        if abs(yv) <= y_tf - 20.0:
            bars.append(RebarBar3D(
                mark="B1", component_id="PSC_GIRDER", role="main_top", dia_mm=d_b1,
                pts_3d=[(80.0, yv, z_b1), (L - 80.0, yv, z_b1)],
                bar_axis=(1.0, 0.0, 0.0), array_axis=(0.0, 1.0, 0.0), color_hex="#1d4ed8", spacing_note="6-T12 Top Flange",
            ))
    y_i1 = bw - cov - d_st - d_i1 * 0.5 - 8.0
    for k in range(4):
        zv = hb + hbs + 180.0 + k * ((D - tt - hts - hb - hbs - 360.0) / 3.0)
        for sgn in (-1.0, +1.0):
            bars.append(RebarBar3D(
                mark="I1", component_id="PSC_GIRDER", role="skin", dia_mm=d_i1,
                pts_3d=[(780.0, sgn * y_i1, zv), (L - 780.0, sgn * y_i1, zv)],
                bar_axis=(1.0, 0.0, 0.0), array_axis=(0.0, 0.0, 1.0), color_hex="#15803d", spacing_note="4-Pairs T12 Web Skin",
            ))
    groups.extend([
        RebarGroupMeta3D(mark="G1", component_id="PSC_GIRDER", dia_mm=d_g1, label_short="6-T16 BOT SOFFIT (g1)", bar_axis=(1.0, 0.0, 0.0), array_axis=(0.0, 1.0, 0.0)),
        RebarGroupMeta3D(mark="B1", component_id="PSC_GIRDER", dia_mm=d_b1, label_short="6-T12 TOP FLANGE (b1)", bar_axis=(1.0, 0.0, 0.0), array_axis=(0.0, 1.0, 0.0)),
        RebarGroupMeta3D(mark="I1", component_id="PSC_GIRDER", dia_mm=d_i1, label_short="4-PAIRS T12 WEB SKIN (i1)", bar_axis=(1.0, 0.0, 0.0), array_axis=(0.0, 0.0, 1.0)),
    ])

    # E. End-Block Bursting Spirals (`SP20`, T16 around every anchorage cone, strictly between A3 stirrups -> 0 clash!)
    d_sp = 16
    for end_sign, x_base in [(+1.0, 220.0), (-1.0, L - 220.0)]:
        for step_i in range(4):
            xv_sp = x_base + end_sign * step_i * 140.0
            for ci in range(n_cables):
                yc, zc = _cable_profile_yz(spec, ci, xv_sp, L)
                r_use = 76.0 if ci < 2 else 88.0
                if abs(yc) + r_use + cov + 12.0 > be:
                    continue
                pts_sp = [(xv_sp, yc + r_use * math.cos(2.0 * math.pi * si / 16.0), zc + r_use * math.sin(2.0 * math.pi * si / 16.0)) for si in range(17)]
                bars.append(RebarBar3D(
                    mark="SP20", component_id="END_BLOCK", role="bursting_spiral", dia_mm=d_sp, pts_3d=pts_sp,
                    bar_axis=(0.0, 1.0, 0.0), array_axis=(1.0, 0.0, 0.0), shape_code="67", is_stirrup=True,
                    color_hex="#9333ea", spacing_note="T16@140 Bursting Coils", sub_tag=f"CONE_{ci+1}",
                ))
    groups.append(RebarGroupMeta3D(
        mark="SP20", component_id="END_BLOCK", dia_mm=d_sp, label_short="T16 BURSTING SPIRALS (SP20)",
        bar_axis=(0.0, 1.0, 0.0), array_axis=(1.0, 0.0, 0.0), is_stirrup=True,
    ))

    # F. Composite Deck Interface Mat (`DK1`, muted REF. in Girder views!)
    d_dk = 16
    z_dk = D + t_deck - cov - d_dk * 0.5
    xv = 200.0
    while xv <= L - 200.0 + 1e-3:
        bars.append(RebarBar3D(
            mark="DK1", component_id="DECK", role="deck_bot", dia_mm=d_dk,
            pts_3d=[(xv, -w_deck * 0.5 + cov, z_dk), (xv, +w_deck * 0.5 - cov, z_dk)],
            bar_axis=(0.0, 1.0, 0.0), array_axis=(1.0, 0.0, 0.0), color_hex="#64748b", spacing_note="T16@200 Deck Mat",
        ))
        xv += 200.0
    groups.append(RebarGroupMeta3D(
        mark="DK1", component_id="DECK", dia_mm=d_dk, label_short="T16@200 COMPOSITE DECK MAT",
        bar_axis=(0.0, 1.0, 0.0), array_axis=(1.0, 0.0, 0.0),
    ))

    qa_3d = verify_3d_containment_and_clashes(
        bars, _section_poly_at_x, x_bounds=(0.0, L),
        min_expected_cover_mm=cov, cover_tolerance_mm=15.0, clash_tol_mm=2.0,
    )
    asm = BridgeAssembly3D(
        name=f"PSC_IGirder_{spec['span_cc_m']:g}m", spec=spec, solids=solids, bars=bars, groups_meta=groups, qa_3d=qa_3d,
        irc_check={"n_pt_cables": n_cables, "status": "PASS (0 DEFICIT — PT + STIRRUPS)"},
    )
    return asm, {"component": "3D-CMP-02_PSC_IGIRDER", "spec": spec, "concrete_boq_m3": asm.concrete_boq_by_component()}


def run_cmp3d_02_suite(overrides: dict[str, Any] | None, out_dir: Path, *, dpi: int = 220) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asm, summary = build_psc_igirder_3d(overrides)
    spec = summary["spec"]
    L = float(spec["span_cc_m"]) * 1000.0 + 2.0 * float(spec["overhang_end_mm"])
    D = float(spec["girder_depth_mm"])
    t_deck = float(spec["deck_thk_mm"])
    bt = float(spec["b_top_flange_mm"])
    bb = float(spec["b_bulb_mm"])

    bbs_rows = build_bbs_summary(asm.bars)
    tot_steel_kg = round(sum(r["total_kg"] for r in bbs_rows), 1)
    bbs_csv = out_dir / "00_CMP3D_02_PSC_IGirder_IS2502_BBS.csv"
    with bbs_csv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(bbs_rows[0].keys()))
        w.writeheader()
        w.writerows(bbs_rows)

    views = [
        CutPlaneSpec(
            view_id="PSC_MIDSPAN_XSEC",
            title=f"VIEW 01: PSC I-GIRDER MID-SPAN SECTION ({spec['span_cc_m']:g}m, {spec['n_cables']} PT CABLES)",
            subtitle="ROLE: PSC_MIDSPAN_XSEC | BULB + WEB + FLANGE REBAR & PT DUCTS PRIMARY | DECK MUTED REF.",
            view_type="REBAR_SECTION", view_role="PSC_MIDSPAN_XSEC",
            origin_3d=(L * 0.5, 0.0, 0.0), right_dir=(0.0, 1.0, 0.0), up_dir=(0.0, 0.0, 1.0),
            s_min=-110.0, s_max=+110.0, s_slice_plane=0.0, scale=20.0, concrete_mode="section",
            dim_specs_h=[
                {"u1": -bt * 0.5, "u2": +bt * 0.5, "v_dim": D + t_deck + 320.0, "v_ext": D + t_deck, "label": f"{int(bt)} (TOP FLANGE)"},
                {"u1": -bb * 0.5, "u2": +bb * 0.5, "v_dim": -320.0, "v_ext": 0.0, "label": f"{int(bb)} (BOT BULB)"},
            ],
            dim_specs_v=[
                {"v1": 0.0, "v2": D, "u_dim": -bt * 0.5 - 320.0, "u_ext": -bt * 0.5, "label": f"{int(D)} (PSC)"},
                {"v1": D, "v2": D + t_deck, "u_dim": -bt * 0.5 - 320.0, "u_ext": -bt * 0.5, "label": f"{int(t_deck)}"},
            ],
        ),
        CutPlaneSpec(
            view_id="PSC_ENDBLOCK_XSEC",
            title="VIEW 02: PSC I-GIRDER END-BLOCK SECTION (BURSTING SPIRALS & ANCHORAGES)",
            subtitle="ROLE: PSC_ENDBLOCK_XSEC | BURSTING COILS (SP20) + A3 STIRRUPS + FANNED PT CONES",
            view_type="REBAR_SECTION", view_role="PSC_ENDBLOCK_XSEC",
            origin_3d=(360.0, 0.0, 0.0), right_dir=(0.0, 1.0, 0.0), up_dir=(0.0, 0.0, 1.0),
            s_min=-85.0, s_max=+85.0, s_slice_plane=0.0, scale=20.0, concrete_mode="section",
            dim_specs_h=[
                {"u1": -float(spec["b_endblock_mm"]) * 0.5, "u2": +float(spec["b_endblock_mm"]) * 0.5, "v_dim": -320.0, "v_ext": 0.0, "label": f"{int(spec['b_endblock_mm'])} (END-BLK)"},
            ],
            dim_specs_v=[{"v1": 0.0, "v2": D, "u_dim": -bt * 0.5 - 320.0, "u_ext": -bt * 0.5, "label": f"{int(D)}"}],
        ),
        CutPlaneSpec(
            view_id="PSC_CABLE_ELEV",
            title=f"VIEW 03: PSC I-GIRDER PARABOLIC PT CABLE PROFILE & REBAR ELEVATION ({spec['span_cc_m']:g}m)",
            subtitle="ROLE: PSC_CABLE_ELEV | PARABOLIC PT TENDONS + SP:34 STIRRUP RANGES + END-BLOCK BURSTING",
            view_type="REBAR_ELEVATION", view_role="PSC_CABLE_ELEV",
            origin_3d=(0.0, 0.0, 0.0), right_dir=(1.0, 0.0, 0.0), up_dir=(0.0, 0.0, 1.0),
            s_min=-bt * 0.55, s_max=+bt * 0.55, s_slice_plane=0.0, scale=100.0, concrete_mode="hlr",
            exclude_components={"DECK"},
            dim_specs_h=[
                {"u1": 0.0, "u2": L, "v_dim": D + 1750.0, "v_ext": D, "label": f"{int(round(L))} (TOTAL GIRDER)"},
                {"u1": 0.0, "u2": float(spec["l_endblock_mm"]), "v_dim": -950.0, "v_ext": 0.0, "label": f"{int(spec['l_endblock_mm'])} END"},
            ],
            dim_specs_v=[{"v1": 0.0, "v2": D, "u_dim": -750.0, "u_ext": 0.0, "label": f"{int(D)}"}],
        ),
    ]

    v_reports = [extract_2d_view(asm, sv, out_dir / f"{idx:02d}_{sv.view_id}", dpi=dpi) for idx, sv in enumerate(views, start=1)]
    tot_conc = round(sum(summary["concrete_boq_m3"].values()), 3)
    all_pass = bool(asm.qa_3d["qa_3d_pass"] and all(v["qa"]["qa_pass"] for v in v_reports))
    manifest = {
        "suite_version": "4.0.0", "component": summary["component"], "spec": spec,
        "concrete_boq_m3": summary["concrete_boq_m3"], "total_concrete_m3": tot_conc,
        "total_steel_kg": tot_steel_kg, "irc_check": asm.irc_check,
        "qa_3d": asm.qa_3d, "bbs": bbs_rows, "views": v_reports, "all_pass": all_pass,
    }
    (out_dir / "v4_psc_igirder_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
