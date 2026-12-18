# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`components_3d/cmp3d_01_tbeam_slab.py`)
Standard 3D Component Template `3D-CMP-01`:
  RCC T-Beam Main Girders (3D-Lofted End-Block -> Flare -> Bulb) + Integral 2.5% Cambered RCC Deck Slab
  + End & Intermediate Diaphragms + Double-Sloped M40 New Jersey Crash Barriers + 0-Clash Cover-Cage 3D Rebar!

Every 3D solid & rebar carries strict `component_id` ownership (`GIRDER`, `DECK`, `DIAPHRAGM`, `BARRIER`,
`WEARING_COAT`) + exact `(bar_axis, array_axis)` vectors so `core_3d/view_extractor_2d.py` extracts ANY
2D view (Cross-Section, End-Block, Girder SP:34 Elevation, Z-Cut Top-Mat Plan, Z-Cut Bottom-Mat Plan, or
Component-Excluded View) purely from this single 3D truth!
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import build123d as b3d
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.gp import gp_Pnt, gp_Vec
from shapely.geometry import Polygon
from shapely.ops import unary_union

SKILL_ROOT = Path(__file__).resolve().parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from sheet_templates_lib.rebar_area_engine import (
    size_flexural_bars,
    size_shear_stirrups,
    verify_zero_deficit,
)
from core_3d.rebar_engine_3d import (
    BridgeAssembly3D,
    ConcreteSolid3D,
    RebarBar3D,
    RebarGroupMeta3D,
    build_bbs_summary,
    compute_zone_stations,
    make_cambered_deck_transverse_bar_yz,
    make_longitudinal_bar_x,
    make_nj_barrier_loop_yz,
    make_single_poly_rect_stirrup_135,
    verify_3d_containment_and_clashes,
)
from core_3d.view_extractor_2d import CutPlaneSpec, extract_2d_view


DEFAULT_CMP3D_01_SPEC: dict[str, Any] = {
    "project_name": "AAKLAN BRIDGE CIM v4.0 - 18.0m RCC T-BEAM & CAMBERED DECK SLAB",
    "span_cc_m": 18.0,
    "exp_gap_mm": 40.0,
    "bearing_inset_mm": 400.0,
    "overall_width_mm": 12000.0,
    "carriageway_mm": 11000.0,
    "n_girders": 4,
    "girder_spacing_mm": 2800.0,
    "depth_crown_mm": 1550.0,
    "deck_thk_mm": 220.0,
    "wearing_coat_mm": 65.0,
    "camber_pct": 2.5,
    "b_end_mm": 550.0,
    "b_web_mm": 350.0,
    "b_bulb_mm": 550.0,
    "h_bulb_mm": 240.0,
    "h_splay_mm": 120.0,
    "haunch_w_mm": 150.0,
    "haunch_h_mm": 120.0,
    "end_block_len_mm": 1400.0,
    "flare_len_mm": 1200.0,
    "end_diaph_thk_mm": 300.0,
    "end_diaph_bot_z_mm": 250.0,
    "mid_diaph_thk_mm": 250.0,
    "mid_diaph_bot_z_mm": 360.0,
    "n_mid_diaphragms": 2,
    "cb_base_mm": 500.0,
    "cb_top_mm": 200.0,
    "cb_height_mm": 1000.0,
    "clear_cover_mm": 40.0,
    "design_Mu_kNm": 3100.0,
    "design_Vu_kN": 1080.0,
}


def _make_face_yz(pts_yz: list[tuple[float, float]], x_const: float) -> Any:
    poly = BRepBuilderAPI_MakePolygon()
    for y, z in pts_yz:
        poly.Add(gp_Pnt(float(x_const), float(y), float(z)))
    poly.Close()
    return BRepBuilderAPI_MakeFace(poly.Wire(), True).Face()


def _extrude_x(pts_yz: list[tuple[float, float]], x0: float, x1: float) -> b3d.Shape:
    return b3d.Shape.cast(BRepPrimAPI_MakePrism(_make_face_yz(pts_yz, x0), gp_Vec(float(x1 - x0), 0.0, 0.0)).Shape())


def _loft_yz(sections: list[tuple[float, list[tuple[float, float]]]]) -> b3d.Shape:
    loft = BRepOffsetAPI_ThruSections(True, True)
    for x_pos, pts_yz in sections:
        poly = BRepBuilderAPI_MakePolygon()
        for y, z in pts_yz:
            poly.Add(gp_Pnt(float(x_pos), float(y), float(z)))
        poly.Close()
        loft.AddWire(poly.Wire())
    loft.Build()
    return b3d.Shape.cast(loft.Shape())


def _nudge_clear(val: float, forbidden: list[float], min_gap: float, lo: float, hi: float) -> float:
    for delta in (0.0, 18.0, -18.0, 32.0, -32.0, 46.0, -46.0, 62.0, -62.0, 78.0, -78.0):
        cand = val + delta
        if lo <= cand <= hi and all(abs(cand - f) >= min_gap for f in forbidden):
            return cand
    return val


class TBeamSlabGeom:
    def __init__(self, spec: dict[str, Any]) -> None:
        self.spec = spec
        self.L_cc = float(spec["span_cc_m"]) * 1000.0
        self.L_girder = self.L_cc - float(spec["exp_gap_mm"])
        self.x_brg_l = float(spec["bearing_inset_mm"])
        self.x_brg_r = self.L_girder - float(spec["bearing_inset_mm"])
        self.W = float(spec["overall_width_mm"])
        self.CW = float(spec["carriageway_mm"])
        self.half_W = 0.5 * self.W
        self.half_CW = 0.5 * self.CW
        self.n_g = int(spec["n_girders"])
        self.sp_g = float(spec["girder_spacing_mm"])
        self.girder_ys = [(-0.5 * (self.n_g - 1) + i) * self.sp_g for i in range(self.n_g)]

        self.D_crown = float(spec["depth_crown_mm"])
        self.t_deck = float(spec["deck_thk_mm"])
        self.t_wc = float(spec["wearing_coat_mm"])
        self.camber = float(spec["camber_pct"]) / 100.0

        self.b_end = float(spec["b_end_mm"])
        self.b_web = float(spec["b_web_mm"])
        self.b_bulb = float(spec["b_bulb_mm"])
        self.h_bulb = float(spec["h_bulb_mm"])
        self.h_splay = float(spec["h_splay_mm"])
        self.hw_top = float(spec["haunch_w_mm"])
        self.hh_top = float(spec["haunch_h_mm"])
        self.len_end = float(spec["end_block_len_mm"])
        self.len_flare = float(spec["flare_len_mm"])

        self.ed_thk = float(spec["end_diaph_thk_mm"])
        self.ed_bot_z = float(spec["end_diaph_bot_z_mm"])
        self.md_thk = float(spec["mid_diaph_thk_mm"])
        self.md_bot_z = float(spec["mid_diaph_bot_z_mm"])
        self.n_md = int(spec["n_mid_diaphragms"])
        self.end_diaph_xs = [self.x_brg_l, self.x_brg_r]
        self.mid_diaph_xs = [self.x_brg_l + (self.x_brg_r - self.x_brg_l) * (k + 1) / (self.n_md + 1) for k in range(self.n_md)]

        self.cb_base = float(spec["cb_base_mm"])
        self.cb_top = float(spec["cb_top_mm"])
        self.cb_h = float(spec["cb_height_mm"])
        self.cover = float(spec["clear_cover_mm"])

    def z_deck_top(self, y: float) -> float:
        return self.D_crown - self.camber * min(abs(float(y)), self.half_CW)

    def z_deck_soff(self, y: float) -> float:
        return self.z_deck_top(y) - self.t_deck

    def z_deck_mid(self, _x: float, y: float) -> float:
        """Exact 2.5% cambered deck slab mid-surface `Z(x, y)` for K-307 horizontal plane cutting (Top Mat vs Bottom Mat)!"""
        return self.z_deck_soff(y) + 0.5 * self.t_deck

    def web_width_at_x(self, x: float) -> float:
        d = min(float(x), self.L_girder - float(x))
        if d <= self.len_end:
            return self.b_end
        if d <= self.len_end + self.len_flare:
            return self.b_end + ((d - self.len_end) / self.len_flare) * (self.b_web - self.b_end)
        return self.b_web

    def deck_profile_yz(self) -> list[tuple[float, float]]:
        hw, hcw = self.half_W, self.half_CW
        return [
            (-hw, self.z_deck_soff(-hw)), (-hcw, self.z_deck_soff(-hcw)), (0.0, self.z_deck_soff(0.0)),
            (hcw, self.z_deck_soff(hcw)), (hw, self.z_deck_soff(hw)), (hw, self.z_deck_top(hw)),
            (hcw, self.z_deck_top(hcw)), (0.0, self.z_deck_top(0.0)), (-hcw, self.z_deck_top(-hcw)),
            (-hw, self.z_deck_top(-hw)),
        ]

    def wearing_coat_profile_yz(self) -> list[tuple[float, float]]:
        hcw, twc = self.half_CW, self.t_wc
        return [
            (-hcw, self.z_deck_top(-hcw)), (0.0, self.z_deck_top(0.0)), (hcw, self.z_deck_top(hcw)),
            (hcw, self.z_deck_top(hcw) + twc), (0.0, self.z_deck_top(0.0) + twc), (-hcw, self.z_deck_top(-hcw) + twc),
        ]

    def nj_barrier_profile_yz(self, side_sign: float) -> list[tuple[float, float]]:
        z0 = self.z_deck_top(self.half_W)
        y_out = side_sign * self.half_W
        y_in = side_sign * (self.half_W - self.cb_base)
        y_knee = y_in + side_sign * 175.0
        y_top_in = y_in + side_sign * (self.cb_base - self.cb_top)
        pts = [(y_out, z0), (y_in, z0), (y_in, z0 + 100.0), (y_knee, z0 + 350.0), (y_top_in, z0 + self.cb_h), (y_out, z0 + self.cb_h)]
        return list(reversed(pts)) if side_sign > 0 else pts

    def girder_profile_yz(self, yc: float, b_w: float) -> list[tuple[float, float]]:
        hb, hw = 0.5 * self.b_bulb, 0.5 * b_w
        ht = hw + (self.hw_top if b_w < self.b_end - 1.0 else 0.0)
        z1, z2 = self.h_bulb, self.h_bulb + self.h_splay
        zt_r, zt_l = self.z_deck_soff(yc + ht), self.z_deck_soff(yc - ht)
        return [
            (yc - hb, 0.0), (yc + hb, 0.0), (yc + hb, z1), (yc + hw, z2), (yc + hw, zt_r - self.hh_top),
            (yc + ht, zt_r), (yc - ht, zt_l), (yc - hw, zt_l - self.hh_top), (yc - hw, z2), (yc - hb, z1),
        ]

    def diaphragm_bay_profile_yz(self, y0: float, y1: float, z_bot: float) -> list[tuple[float, float]]:
        pts = [(y0, z_bot), (y1, z_bot), (y1, self.z_deck_soff(y1))]
        if y0 < 0.0 < y1:
            pts.append((0.0, self.z_deck_soff(0.0)))
        pts.append((y0, self.z_deck_soff(y0)))
        return pts

    def concrete_section_union_at_x(self, x: float) -> Polygon:
        polys = [Polygon(self.deck_profile_yz()), Polygon(self.nj_barrier_profile_yz(-1.0)), Polygon(self.nj_barrier_profile_yz(+1.0))]
        bw = self.web_width_at_x(x)
        for yc in self.girder_ys:
            polys.append(Polygon(self.girder_profile_yz(yc, bw)))
        for ex in self.end_diaph_xs:
            if abs(x - ex) <= 0.5 * self.ed_thk + 1.0:
                for i in range(self.n_g - 1):
                    polys.append(Polygon(self.diaphragm_bay_profile_yz(self.girder_ys[i], self.girder_ys[i + 1], self.ed_bot_z)))
        for mx in self.mid_diaph_xs:
            if abs(x - mx) <= 0.5 * self.md_thk + 1.0:
                for i in range(self.n_g - 1):
                    polys.append(Polygon(self.diaphragm_bay_profile_yz(self.girder_ys[i], self.girder_ys[i + 1], self.md_bot_z)))
        u = unary_union([p.buffer(0.1) for p in polys]).buffer(-0.1)
        return max(u.geoms, key=lambda p: p.area) if u.geom_type == "MultiPolygon" else u


def build_cmp3d_01_tbeam_slab(spec: dict[str, Any] | None = None, *, run_qa: bool = True) -> tuple[BridgeAssembly3D, TBeamSlabGeom]:
    """Builds Standard 3D Component Template `3D-CMP-01` with strict Component Ownership & 0-Clash 3D Rebar!"""
    cfg = dict(DEFAULT_CMP3D_01_SPEC)
    if spec:
        cfg.update(spec)
    g = TBeamSlabGeom(cfg)

    solids: list[ConcreteSolid3D] = [
        ConcreteSolid3D("Structural_Deck_Slab_M35", "DECK", _extrude_x(g.deck_profile_yz(), 0.0, g.L_girder), "#cbd5e1", True),
        ConcreteSolid3D("Wearing_Coat_65mm", "WEARING_COAT", _extrude_x(g.wearing_coat_profile_yz(), 0.0, g.L_girder), "#475569", False),
    ]
    x_sec_g = [
        (0.0, g.b_end), (g.len_end, g.b_end), (g.len_end + g.len_flare, g.b_web),
        (g.L_girder - g.len_end - g.len_flare, g.b_web), (g.L_girder - g.len_end, g.b_end), (g.L_girder, g.b_end),
    ]
    for gi, yc in enumerate(g.girder_ys):
        solids.append(ConcreteSolid3D(
            f"Main_TGirder_G{gi+1}", "GIRDER", _loft_yz([(xp, g.girder_profile_yz(yc, bw)) for xp, bw in x_sec_g]),
            "#94a3b8", True, sub_tag=f"G{gi+1}",
        ))
    for ei, ex in enumerate(g.end_diaph_xs):
        bw = g.web_width_at_x(ex)
        for bi in range(g.n_g - 1):
            solids.append(ConcreteSolid3D(
                f"End_Diaphragm_E{ei+1}_Bay{bi+1}", "DIAPHRAGM",
                _extrude_x(g.diaphragm_bay_profile_yz(g.girder_ys[bi] + 0.5 * bw, g.girder_ys[bi + 1] - 0.5 * bw, g.ed_bot_z), ex - 0.5 * g.ed_thk, ex + 0.5 * g.ed_thk),
                "#a8b8cc", True, sub_tag=f"E{ei+1}",
            ))
    for mi, mx in enumerate(g.mid_diaph_xs):
        bw = g.web_width_at_x(mx)
        for bi in range(g.n_g - 1):
            solids.append(ConcreteSolid3D(
                f"Mid_Diaphragm_M{mi+1}_Bay{bi+1}", "DIAPHRAGM",
                _extrude_x(g.diaphragm_bay_profile_yz(g.girder_ys[bi] + 0.5 * bw, g.girder_ys[bi + 1] - 0.5 * bw, g.md_bot_z), mx - 0.5 * g.md_thk, mx + 0.5 * g.md_thk),
                "#a8b8cc", True, sub_tag=f"M{mi+1}",
            ))
    for side_lbl, sgn in (("LEFT", -1.0), ("RIGHT", +1.0)):
        solids.append(ConcreteSolid3D(
            f"NJ_Crash_Barrier_{side_lbl}", "BARRIER", _extrude_x(g.nj_barrier_profile_yz(sgn), 0.0, g.L_girder),
            "#e2e8f0", True, sub_tag=side_lbl,
        ))

    # IRC:112 Zero-Deficit Sizing
    d_eff = g.z_deck_top(g.girder_ys[0]) - 95.0
    ast_mid_req = (float(cfg["design_Mu_kNm"]) * 1e6) / (0.87 * 500.0 * 0.90 * d_eff)
    asv_end_req = max(1.25, (float(cfg["design_Vu_kN"]) * 1e3 * 0.65) / (0.87 * 500.0 * 0.90 * d_eff))
    end_st = size_shear_stirrups("End-Zone Stirrups (S1)", asv_end_req, g.b_end, d_eff, 35, 500, max_legs=4)
    mid_st = size_shear_stirrups("Mid-Span Stirrups (S2)", max(0.75, 0.55 * asv_end_req), g.b_web, d_eff, 35, 500, max_legs=4)
    bot_main = size_flexural_bars("Bottom Main (G1/G1A)", ast_mid_req, g.b_bulb, d_eff, g.cover, 10, 35, 500, preferred_dias=(25,), allow_curtailment=True, ast_support_mm2=0.45 * ast_mid_req)
    top_main = size_flexural_bars("Top Flange (G2)", 1100.0, g.b_web + 140.0, d_eff, g.cover, 10, 35, 500, preferred_dias=(20,), min_nos=4)
    irc_check = verify_zero_deficit([bot_main, top_main, end_st, mid_st])
    if not irc_check["all_pass"]:
        raise RuntimeError(f"IRC:112 DEFICIT: {irc_check}")
    n_req_bot = max(12, int(bot_main["nos_total"]))
    if n_req_bot % 2 != 0:
        n_req_bot += 1

    # 3D Cover-Cage Rebar with Strict Component Ownership + (bar_axis, array_axis)
    bars: list[RebarBar3D] = []
    cov = g.cover
    d_stir, d_g1, d_g2, d_g3 = 10, 25, 20, 12
    d_d1, d_d2, d_d3, d_d4, d_d5 = 16, 12, 16, 12, 12
    d_cg1, d_cg2, d_cg3, d_cg4 = 20, 16, 10, 12
    d_cb1, d_cb2 = 12, 10

    diaph_bar_xs: list[float] = []
    for ex in g.end_diaph_xs:
        diaph_bar_xs.extend([ex - 85.0, ex, ex + 85.0])
    for mx in g.mid_diaph_xs:
        diaph_bar_xs.extend([mx - 60.0, mx + 60.0])

    x_end_blk = g.len_end
    x_flare_end = g.len_end + g.len_flare
    s1_xs = compute_zone_stations([(110.0, x_end_blk - 45.0, 150.0), (g.L_girder - x_end_blk + 45.0, g.L_girder - 110.0, 150.0)], avoid_xs=diaph_bar_xs, min_clear_mm=30.0)
    s2_xs = compute_zone_stations([(x_end_blk + 55.0, x_flare_end - 50.0, 150.0), (x_flare_end + 80.0, g.L_girder - x_flare_end - 80.0, 200.0), (g.L_girder - x_flare_end + 50.0, g.L_girder - x_end_blk - 55.0, 150.0)], avoid_xs=diaph_bar_xs, min_clear_mm=30.0)
    s2b_xs = [x + 35.0 for x in s2_xs if all(abs((x + 35.0) - dx) >= 28.0 for dx in diaph_bar_xs)]
    all_stirrup_xs = sorted(s1_xs + s2_xs)

    dys_6_l1 = [-185.0, -100.0, -34.0, +34.0, +100.0, +185.0]
    dys_6_l2 = [-168.0, -100.0, -34.0, +34.0, +100.0, +168.0]
    dys_4_in = [-100.0, -34.0, +34.0, +100.0]
    z_g1, z_g1a = cov + d_stir + 0.5 * d_g1 + 2.0, cov + d_stir + 1.5 * d_g1 + 37.0
    x_g_s, x_g_e = cov + 0.5 * d_g1 + 12.0, g.L_girder - (cov + 0.5 * d_g1 + 12.0)
    x_curt_l, x_curt_r = round(0.15 * g.L_girder, 1), round(0.85 * g.L_girder, 1)
    girder_stirrup_leg_ys: list[float] = []

    for gi, yc in enumerate(g.girder_ys):
        gtag = f"G{gi+1}"
        z_soff_g = min(g.z_deck_soff(yc - 0.5 * g.b_end), g.z_deck_soff(yc + 0.5 * g.b_end))
        z_stir_top = z_soff_g + 134.0
        z_g2 = z_stir_top - 0.5 * d_stir - 0.5 * d_g2 - 3.0
        # Exact Y positions where S1/S2 vertical legs or 135° hook tails cross z_D2 = z_soff + 64mm:
        for hy in (-230.0, -202.2, -131.5, -102.2, -31.5, +130.0, +230.0):
            girder_stirrup_leg_ys.append(yc + hy)

        for dy in dys_6_l1:
            pts = make_longitudinal_bar_x(x_g_s, x_g_e, lambda _x, yv=yc + dy: yv, lambda _x, zv=z_g1: zv, d_g1, hook_start_dz=220.0, hook_end_dz=220.0)
            bars.append(RebarBar3D("G1", "GIRDER", "main_bot", d_g1, pts, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "21", 2, color_hex="#dc2626", spacing_note="6-T25/girder", sub_tag=gtag))
        for dy in dys_6_l2:
            pts = make_longitudinal_bar_x(x_curt_l, x_curt_r, lambda _x, yv=yc + dy: yv, lambda _x, zv=z_g1a: zv, d_g1)
            bars.append(RebarBar3D("G1A", "GIRDER", "curt_bot", d_g1, pts, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "00", 2, is_curtailed=True, color_hex="#ea580c", spacing_note="6-T25 Curt.", sub_tag=gtag))
        if n_req_bot > 12:
            for dy in dys_4_in[: (n_req_bot - 12)]:
                pts = make_longitudinal_bar_x(x_curt_l + 900.0, x_curt_r - 900.0, lambda _x, yv=yc + dy: yv, lambda _x: 248.0, d_g1)
                bars.append(RebarBar3D("G1A", "GIRDER", "curt_bot", d_g1, pts, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "00", 2, is_curtailed=True, color_hex="#ea580c", spacing_note="L3 Curt.", sub_tag=gtag))
        for dy in (-98.0, -33.0, +33.0, +98.0):
            pts = make_longitudinal_bar_x(x_g_s + 15.0, x_g_e - 15.0, lambda _x, yv=yc + dy: yv, lambda _x, zv=z_g2: zv, d_g2)
            bars.append(RebarBar3D("G2", "GIRDER", "main_top", d_g2, pts, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "00", 2, color_hex="#2563eb", spacing_note="4-T20/girder", sub_tag=gtag))

        x_cr_l0, x_cr_l1 = x_end_blk - 25.0, x_end_blk + 35.0
        x_cr_r0, x_cr_r1 = g.L_girder - x_end_blk - 35.0, g.L_girder - x_end_blk + 25.0
        for sz in (360.0, 600.0, 840.0, 1070.0):
            for side_s in (-1.0, +1.0):
                ye = yc + side_s * (0.5 * g.b_end - cov - d_stir - 0.5 * d_g3 - 4.0)
                yw = yc + side_s * (0.5 * g.b_web - cov - d_stir - 0.5 * d_g3 - 4.0)
                def _ys(xv: float, a=ye, b=yw) -> float:
                    if xv <= x_cr_l0 or xv >= x_cr_r1:
                        return a
                    if x_cr_l1 <= xv <= x_cr_r0:
                        return b
                    return a + ((xv - x_cr_l0) / (x_cr_l1 - x_cr_l0)) * (b - a) if xv < x_cr_l1 else b + ((xv - x_cr_r0) / (x_cr_r1 - x_cr_r0)) * (a - b)
                pts = make_longitudinal_bar_x(x_g_s + 25.0, x_g_e - 25.0, _ys, lambda _x, zv=sz: zv, d_g3, x_breakpoints=[x_cr_l0, x_cr_l1, x_cr_r0, x_cr_r1])
                bars.append(RebarBar3D("G3", "GIRDER", "skin", d_g3, pts, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "00", 2, color_hex="#7c3aed", spacing_note="4-Pairs T12 Skin", sub_tag=gtag))

        w_s1, h_s1 = g.b_end - 2.0 * cov - d_stir, z_stir_top - (cov + 0.5 * d_stir)
        for sx in s1_xs:
            pts_yz = make_single_poly_rect_stirrup_135(yc - 0.5 * w_s1, cov + 0.5 * d_stir, w_s1, h_s1, d_stir, hook_corner="TL")
            bars.append(RebarBar3D("S1", "GIRDER", "stirrup_end", d_stir, [(sx, y, z) for y, z in pts_yz], (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), "51", 1, is_stirrup=True, color_hex="#0891b2", spacing_note="T10@150 End", sub_tag=gtag))
        w_s2 = g.b_web - 2.0 * cov - d_stir
        for sx in s2_xs:
            pts_yz = make_single_poly_rect_stirrup_135(yc - 0.5 * w_s2, cov + 0.5 * d_stir, w_s2, h_s1, d_stir, hook_corner="TL")
            bars.append(RebarBar3D("S2", "GIRDER", "stirrup_web", d_stir, [(sx, y, z) for y, z in pts_yz], (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), "51", 1, is_stirrup=True, color_hex="#0d9488", spacing_note="T10@200 Web", sub_tag=gtag))
        w_s2b = g.b_bulb - 2.0 * cov - d_stir
        for sx in s2b_xs:
            pts_yz = make_single_poly_rect_stirrup_135(yc - 0.5 * w_s2b, cov + 0.5 * d_stir, w_s2b, 177.0, d_stir, hook_corner="TR")
            bars.append(RebarBar3D("S2B", "GIRDER", "stirrup_bulb", d_stir, [(sx, y, z) for y, z in pts_yz], (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), "51", 1, is_stirrup=True, color_hex="#0284c7", spacing_note="T10@200 Bulb", sub_tag=gtag))

    # Diaphragms (`DIAPHRAGM`)
    y_cg_l, y_cg_r = g.girder_ys[0] - 0.5 * g.b_web + cov + 25.0, g.girder_ys[-1] + 0.5 * g.b_web - cov - 25.0
    for d_type, xs_list, thk, z_bot in (("End", g.end_diaph_xs, g.ed_thk, g.ed_bot_z), ("Mid", g.mid_diaph_xs, g.md_thk, g.md_bot_z)):
        bw_at = g.b_end if d_type == "End" else g.b_web
        bar_dxs = [-85.0, 0.0, +85.0] if d_type == "End" else [-60.0, +60.0]
        z_cg1 = z_bot + cov + d_cg3 + 0.5 * d_cg1 + 2.0
        for dxc in xs_list:
            for ox in bar_dxs:
                pts = [(dxc + ox, y_cg_l, z_cg1 + 150.0), (dxc + ox, y_cg_l, z_cg1), (dxc + ox, y_cg_r, z_cg1), (dxc + ox, y_cg_r, z_cg1 + 150.0)]
                bars.append(RebarBar3D("CG1", "DIAPHRAGM", "cg_bot", d_cg1, pts, (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "21", 4, color_hex="#b45309", spacing_note="T20 Diaph Bot"))
            for ox in (bar_dxs[0], bar_dxs[-1]):
                pts2 = [(dxc + ox, y_cg_l, g.z_deck_soff(y_cg_l) - 68.0), (dxc + ox, 0.0, g.z_deck_soff(0.0) - 68.0), (dxc + ox, y_cg_r, g.z_deck_soff(y_cg_r) - 68.0)]
                bars.append(RebarBar3D("CG2", "DIAPHRAGM", "cg_top", d_cg2, pts2, (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "00", 4, color_hex="#d97706", spacing_note="T16 Diaph Top"))
                bars.append(RebarBar3D("CG4", "DIAPHRAGM", "cg_side", d_cg4, [(dxc + ox, y_cg_l, 720.0), (dxc + ox, y_cg_r, 720.0)], (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "00", 4, color_hex="#f59e0b", spacing_note="T12 Diaph Side"))
            w_cg = thk - 2.0 * cov - d_cg3
            for bi in range(g.n_g - 1):
                yc_cur = g.girder_ys[bi] + 0.5 * bw_at + 90.0
                yb1 = g.girder_ys[bi + 1] - 0.5 * bw_at - 90.0
                while yc_cur <= yb1 + 1.0:
                    pts_xz = make_single_poly_rect_stirrup_135(dxc - 0.5 * w_cg, z_bot + cov + 0.5 * d_cg3, w_cg, (g.z_deck_soff(yc_cur) - 52.0) - (z_bot + cov + 0.5 * d_cg3), d_cg3, hook_corner="TL")
                    bars.append(RebarBar3D("CG3", "DIAPHRAGM", "cg_stirrup", d_cg3, [(x, yc_cur, z) for x, z in pts_xz], (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), "51", 1, is_stirrup=True, color_hex="#ca8a04", spacing_note="T10@200 Diaph Stir"))
                    yc_cur += 200.0

    # Deck Slab (`DECK`) — D1/D2 Bottom Mat & D3/D4 Top Mat
    dk_xs_raw = [_nudge_clear(x, all_stirrup_xs, 22.0, 65.0, g.L_girder - 65.0) for x in compute_zone_stations([(95.0, g.L_girder - 95.0, 150.0)])]
    dk_xs: list[float] = []
    for x in sorted(dk_xs_raw):
        if not dk_xs or (x - dk_xs[-1]) >= 28.0:
            dk_xs.append(x)

    d1_yz = make_cambered_deck_transverse_bar_yz(g.half_W, g.half_CW, lambda y: g.z_deck_soff(y) + 48.0, cov, d_d1)
    d3_yz = make_cambered_deck_transverse_bar_yz(g.half_W, g.half_CW, lambda y: g.z_deck_top(y) - 48.0, cov, d_d3)
    for dx in dk_xs:
        bars.append(RebarBar3D("D1", "DECK", "deck_bot_t", d_d1, [(dx, y, z) for y, z in d1_yz], (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "00", 1, color_hex="#16a34a", spacing_note="T16@150 Bot Trans", sub_tag="BOT_MAT"))
        bars.append(RebarBar3D("D3", "DECK", "deck_top_t", d_d3, [(dx, y, z) for y, z in d3_yz], (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "00", 1, color_hex="#15803d", spacing_note="T16@150 Top Trans", sub_tag="TOP_MAT"))

    # NJ Crash Barriers (`BARRIER`) — Shapely Cover-Cage Offset!
    z_deck_seat = g.z_deck_top(g.half_W)
    z_cb_foot = g.z_deck_soff(g.half_W) + 92.0
    cb_leg_ys: list[float] = []
    forbid_cb_x = sorted(dk_xs + all_stirrup_xs)
    cb_xs: list[float] = []
    for x in compute_zone_stations([(170.0, g.L_girder - 170.0, 150.0)]):
        xn = _nudge_clear(x, forbid_cb_x, 22.0, 75.0, g.L_girder - 75.0)
        if all(abs(xn - f) >= 20.0 for f in forbid_cb_x) and (not cb_xs or abs(xn - cb_xs[-1]) >= 28.0):
            cb_xs.append(xn)

    for side_lbl, sgn in (("LEFT", -1.0), ("RIGHT", +1.0)):
        cb1_yz, cb2_pts_yz = make_nj_barrier_loop_yz(g.nj_barrier_profile_yz(sgn), sgn, z_deck_seat, z_cb_foot, cov, d_cb1, 170.0)
        cb_leg_ys.extend([cb1_yz[1][0], cb1_yz[-2][0]])
        for cx in cb_xs:
            bars.append(RebarBar3D("CB1", "BARRIER", "cb_loop", d_cb1, [(cx, y, z) for y, z in cb1_yz], (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), "99", 1, is_stirrup=True, color_hex="#db2777", spacing_note="T12@150 NJ Loop", sub_tag=side_lbl))
        for ly, lz in cb2_pts_yz:
            bars.append(RebarBar3D("CB2", "BARRIER", "cb_long", d_cb2, [(cov + 20.0, ly, lz), (g.L_girder - cov - 20.0, ly, lz)], (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), "00", 2, color_hex="#be185d", spacing_note="T10 NJ Long", sub_tag=side_lbl))

    # Deck Longitudinal Mats (`D2` Bot Long dodges stirrup legs + CB1; `D4` Top Long sits ABOVE stirrups so ONLY dodges CB1!)
    forbid_d2_y = sorted(girder_stirrup_leg_ys + cb_leg_ys)
    forbid_d4_y = sorted(cb_leg_ys)
    dk_bot_ys: list[float] = []
    dk_top_ys: list[float] = []
    yv = -g.half_W + 90.0
    while yv <= g.half_W - 90.0 + 1.0:
        yn_bot = _nudge_clear(yv, forbid_d2_y, 15.0, -g.half_W + 65.0, g.half_W - 65.0)
        if all(abs(yn_bot - f) >= 14.5 for f in forbid_d2_y) and (not dk_bot_ys or abs(yn_bot - dk_bot_ys[-1]) >= 30.0):
            dk_bot_ys.append(yn_bot)
        yn_top = _nudge_clear(yv, forbid_d4_y, 15.0, -g.half_W + 65.0, g.half_W - 65.0)
        if all(abs(yn_top - f) >= 14.5 for f in forbid_d4_y) and (not dk_top_ys or abs(yn_top - dk_top_ys[-1]) >= 30.0):
            dk_top_ys.append(yn_top)
        yv += 200.0
    for y_pos in dk_bot_ys:
        bars.append(RebarBar3D("D2", "DECK", "deck_bot_l", d_d2, [(cov + 20.0, y_pos, g.z_deck_soff(y_pos) + 64.0), (g.L_girder - cov - 20.0, y_pos, g.z_deck_soff(y_pos) + 64.0)], (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "00", 2, color_hex="#22c55e", spacing_note="T12@200 Bot Long", sub_tag="BOT_MAT"))
    for y_pos in dk_top_ys:
        bars.append(RebarBar3D("D4", "DECK", "deck_top_l", d_d4, [(cov + 20.0, y_pos, g.z_deck_top(y_pos) - 64.0), (g.L_girder - cov - 20.0, y_pos, g.z_deck_top(y_pos) - 64.0)], (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "00", 2, color_hex="#4ade80", spacing_note="T12@200 Top Long", sub_tag="TOP_MAT"))

    forbid_d5_x = sorted(dk_xs + cb_xs)
    d5_xs: list[float] = []
    for x in compute_zone_stations([(130.0, g.L_girder - 130.0, 200.0)]):
        xn = _nudge_clear(x, forbid_d5_x, 20.0, 75.0, g.L_girder - 75.0)
        if all(abs(xn - f) >= 18.0 for f in forbid_d5_x) and (not d5_xs or abs(xn - d5_xs[-1]) >= 28.0):
            d5_xs.append(xn)
    for sgn in (-1.0, +1.0):
        y_ou, y_iu = sgn * (g.half_W - cov - 0.5 * d_d5), sgn * (g.half_W - 420.0)
        z_bu, z_tu = g.z_deck_soff(g.half_W) + 82.0, g.z_deck_soff(g.half_W) + 138.0
        for ux in d5_xs:
            bars.append(RebarBar3D("D5", "DECK", "deck_u", d_d5, [(ux, y_iu, z_bu), (ux, y_ou, z_bu), (ux, y_ou, z_tu), (ux, y_iu, z_tu)], (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "21", 3, color_hex="#10b981", spacing_note="T12@200 Edge U-Bar", sub_tag="TOP_MAT"))

    groups_meta = [
        RebarGroupMeta3D("G1", "GIRDER", d_g1, "6-T25 FULL BOT MAIN", (1, 0, 0), (0, 1, 0)),
        RebarGroupMeta3D("G1A", "GIRDER", d_g1, "6-T25 CURTAILED (0.15L-0.85L)", (1, 0, 0), (0, 1, 0), is_curtailed=True),
        RebarGroupMeta3D("G2", "GIRDER", d_g2, "4-T20 TOP HANGER", (1, 0, 0), (0, 1, 0)),
        RebarGroupMeta3D("G3", "GIRDER", d_g3, "4-PAIRS T12 SKIN", (1, 0, 0), (0, 1, 0)),
        RebarGroupMeta3D("S1", "GIRDER", d_stir, "T10@150 END STIRRUP", (0, 0, 1), (1, 0, 0), is_stirrup=True),
        RebarGroupMeta3D("S2", "GIRDER", d_stir, "T10@200 WEB STIRRUP", (0, 0, 1), (1, 0, 0), is_stirrup=True),
        RebarGroupMeta3D("S2B", "GIRDER", d_stir, "T10@200 BULB LINK", (0, 0, 1), (1, 0, 0), is_stirrup=True),
        RebarGroupMeta3D("D1", "DECK", d_d1, "T16@150 DECK BOT TRANS", (0, 1, 0), (1, 0, 0)),
        RebarGroupMeta3D("D2", "DECK", d_d2, "T12@200 DECK BOT LONG", (1, 0, 0), (0, 1, 0)),
        RebarGroupMeta3D("D3", "DECK", d_d3, "T16@150 DECK TOP TRANS", (0, 1, 0), (1, 0, 0)),
        RebarGroupMeta3D("D4", "DECK", d_d4, "T12@200 DECK TOP LONG", (1, 0, 0), (0, 1, 0)),
        RebarGroupMeta3D("D5", "DECK", d_d5, "T12@200 EDGE U-BAR", (0, 1, 0), (1, 0, 0)),
        RebarGroupMeta3D("CB1", "BARRIER", d_cb1, "T12@150 NJ LOOP (40mm COVER)", (0, 0, 1), (1, 0, 0), is_stirrup=True),
        RebarGroupMeta3D("CB2", "BARRIER", d_cb2, "T10 NJ LONG INSIDE CB1", (1, 0, 0), (0, 0, 1)),
        RebarGroupMeta3D("CG1", "DIAPHRAGM", d_cg1, "T20 DIAPH BOT", (0, 1, 0), (1, 0, 0)),
        RebarGroupMeta3D("CG2", "DIAPHRAGM", d_cg2, "T16 DIAPH TOP", (0, 1, 0), (1, 0, 0)),
        RebarGroupMeta3D("CG3", "DIAPHRAGM", d_cg3, "T10@200 DIAPH STIRRUP", (0, 0, 1), (0, 1, 0), is_stirrup=True),
        RebarGroupMeta3D("CG4", "DIAPHRAGM", d_cg4, "T12 DIAPH SIDE", (0, 1, 0), (1, 0, 0)),
    ]

    qa_3d: dict[str, Any] = {}
    if run_qa:
        _pc: dict[int, Polygon] = {}
        def _sec_p(xv: float) -> Polygon:
            k = int(round(xv / 5.0)) * 5
            if k not in _pc:
                _pc[k] = g.concrete_section_union_at_x(float(k))
            return _pc[k]
        qa_3d = verify_3d_containment_and_clashes(bars, _sec_p, (0.0, g.L_girder), min_expected_cover_mm=38.0, clash_tol_mm=0.5)

    asm = BridgeAssembly3D(
        name="3D-CMP-01_RCC_TBEAM_SLAB", spec=cfg, solids=solids, bars=bars,
        groups_meta=groups_meta, qa_3d=qa_3d, irc_check=irc_check,
    )
    return asm, g


def build_cmp3d_01_standard_views(g: TBeamSlabGeom) -> list[CutPlaneSpec]:
    """Defines all 6 Pure 1:1 mm ModelSpace Cut-Plane Views proving Laws 1–8 + K-307!"""
    x_mid = 0.5 * g.L_girder
    y_cb_top = g.z_deck_top(g.half_W) + g.cb_h

    # 1. Full Mid-Span Cross-Section A-A (X = 8.98m — Superstructure Assembly Coordination Cut)
    v1_sec_aa = CutPlaneSpec(
        view_id="SEC_AA_MIDSPAN",
        title="VIEW 01: SEC A-A — FULL 3D-SLICED MID-SPAN CROSS-SECTION (PURE 1:1 mm)",
        subtitle="ROLE: SUPER_ASSEMBLY_XSEC | ALL 4 GIRDERS + 2.5% CAMBERED DECK + NJ BARRIERS | BLOCK PER COMPONENT",
        view_type="REBAR_SECTION",
        view_role="SUPER_ASSEMBLY_XSEC",
        origin_3d=(x_mid, 0.0, 0.0),
        right_dir=(0.0, 1.0, 0.0),
        up_dir=(0.0, 0.0, 1.0),
        s_min=-170.0, s_max=+170.0, s_slice_plane=0.0,
        scale=30.0,
        concrete_mode="section",
        hidden_components={"WEARING_COAT"},
        dim_specs_h=[
            {"u1": -g.half_W, "u2": +g.half_W, "v_dim": y_cb_top + 1020.0, "v_ext": y_cb_top, "suffix": " (OVERALL)"},
            {"u1": -g.half_W, "u2": -g.half_CW, "v_dim": y_cb_top + 680.0, "v_ext": y_cb_top, "component_id": "BARRIER"},
            {"u1": -g.half_CW, "u2": +g.half_CW, "v_dim": y_cb_top + 680.0, "v_ext": y_cb_top, "suffix": " (CW 2.5% CAMBER)"},
            {"u1": +g.half_CW, "u2": +g.half_W, "v_dim": y_cb_top + 680.0, "v_ext": y_cb_top, "component_id": "BARRIER"},
            {"u1": g.girder_ys[0], "u2": g.girder_ys[1], "v_dim": -960.0, "v_ext": 0.0, "component_id": "GIRDER"},
            {"u1": g.girder_ys[1], "u2": g.girder_ys[2], "v_dim": -960.0, "v_ext": 0.0, "component_id": "GIRDER"},
            {"u1": g.girder_ys[2], "u2": g.girder_ys[3], "v_dim": -960.0, "v_ext": 0.0, "component_id": "GIRDER"},
        ],
        dim_specs_v=[
            {"v1": 0.0, "v2": g.D_crown, "u_dim": -g.half_W - 680.0, "u_ext": -g.half_W},
            {"v1": g.z_deck_top(g.half_W), "v2": y_cb_top, "u_dim": +g.half_W + 680.0, "u_ext": +g.half_W, "component_id": "BARRIER"},
        ],
        callout_overrides={
            "D3": {"edge": "TOP", "elbow_u": 1400.0, "elbow_v": g.D_crown + 760.0, "side": "right"},
            "D4": {"edge": "TOP", "elbow_u": -2200.0, "elbow_v": g.D_crown + 760.0, "side": "left"},
            "CB1": {"edge": "LEFT", "elbow_u": -g.half_W - 1020.0, "elbow_v": y_cb_top - 120.0},
            "CB2": {"edge": "LEFT", "elbow_u": -g.half_W - 1020.0, "elbow_v": y_cb_top - 480.0},
            "D5": {"edge": "LEFT", "elbow_u": -g.half_W - 1020.0, "elbow_v": g.z_deck_soff(g.half_W) - 180.0},
            "D1": {"edge": "BOTTOM", "elbow_u": -2800.0, "tier": 0, "side": "left"},
            "D2": {"edge": "BOTTOM", "elbow_u": -2800.0, "tier": 1, "side": "left"},
            "G1": {"edge": "BOTTOM", "elbow_u": 1700.0, "tier": 0, "side": "right"},
            "G1A": {"edge": "BOTTOM", "elbow_u": 1700.0, "tier": 1, "side": "right"},
            "G2": {"edge": "TOP", "elbow_u": 4100.0, "elbow_v": g.D_crown + 760.0, "side": "right"},
            "G3": {"edge": "RIGHT", "elbow_u": +g.half_W + 600.0, "elbow_v": 820.0},
            "S2": {"edge": "RIGHT", "elbow_u": +g.half_W + 600.0, "elbow_v": 460.0},
            "S2B": {"edge": "RIGHT", "elbow_u": +g.half_W + 600.0, "elbow_v": 100.0},
        },
    )

    # 2. Enlarged End-Block Section B-B (X = 0.75m, GIRDER PRIMARY + DECK MUTED INTERFACE REF!)
    yc2 = g.girder_ys[1]
    v2_sec_bb = CutPlaneSpec(
        view_id="SEC_BB_ENDBLOCK",
        title="VIEW 02: SEC B-B — 3D-SLICED END-BLOCK SECTION (X=0.75m, PURE 1:1 mm)",
        subtitle="ROLE: GIRDER_XSEC_END | GIRDER STEEL PRIMARY (G1A ABSENT) | DECK BARS MUTED INTERFACE REF. | SCALE 1:15",
        view_type="REBAR_SECTION",
        view_role="GIRDER_XSEC_END",
        origin_3d=(750.0, yc2, 0.0),
        right_dir=(0.0, 1.0, 0.0),
        up_dir=(0.0, 0.0, 1.0),
        s_min=-160.0, s_max=+160.0, s_slice_plane=0.0,
        scale=15.0,
        concrete_mode="section",
        exclude_components={"BARRIER", "DIAPHRAGM"},
        hidden_components={"WEARING_COAT"},
        u_crop=(-650.0, +650.0),
        dim_specs_h=[
            {"u1": -0.5 * g.b_end, "u2": +0.5 * g.b_end, "v_dim": -280.0, "v_ext": 0.0, "suffix": " (END-BLK)", "component_id": "GIRDER"},
        ],
        dim_specs_v=[
            {"v1": 0.0, "v2": g.z_deck_top(yc2), "u_dim": -760.0, "u_ext": -650.0},
            {"v1": g.z_deck_soff(yc2), "v2": g.z_deck_top(yc2), "u_dim": +740.0, "u_ext": +650.0, "component_id": "DECK"},
        ],
        callout_overrides={
            "REF_DECK": {"edge": "TOP", "elbow_u": -200.0, "tier": 0, "side": "left"},
            "G2": {"edge": "RIGHT", "elbow_u": +880.0, "elbow_v": g.z_deck_top(yc2) + 90.0},
            "S1": {"edge": "RIGHT", "elbow_u": +880.0, "elbow_v": 900.0},
            "G3": {"edge": "RIGHT", "elbow_u": +880.0, "elbow_v": 600.0},
            "G1": {"edge": "RIGHT", "elbow_u": +880.0, "elbow_v": 140.0},
        },
    )

    # 3. Main Girder 1 Longitudinal Elevation — K-308 `GIRDER_ELEV` (ONLY GIRDER STEEL! ZERO DECK/DIAPHRAGM REBAR CLUTTER!)
    yc0 = g.girder_ys[0]
    z_top_g0 = g.z_deck_top(yc0)
    v3_elev = CutPlaneSpec(
        view_id="ELEV_GIRDER1_SP34",
        title="VIEW 03: GIRDER 1 LONGITUDINAL ELEVATION — K-308 GIRDER-ONLY SP:34 VIEW (PURE 1:1 mm)",
        subtitle="ROLE: GIRDER_ELEV | ONLY 7 GIRDER MARKS (G1, G1A, G2, G3, S1, S2, S2B) | DECK & DIAPHRAGM CONCRETE CONTEXT ONLY!",
        view_type="REBAR_ELEVATION",
        view_role="GIRDER_ELEV",
        origin_3d=(0.0, yc0, 0.0),
        right_dir=(1.0, 0.0, 0.0),
        up_dir=(0.0, 0.0, 1.0),
        s_min=-310.0, s_max=+310.0, s_slice_plane=0.0,
        scale=50.0,
        concrete_mode="hlr",
        include_hidden_concrete=True,
        exclude_components={"BARRIER", "WEARING_COAT"},
        rebar_sub_tag_filter={"G1"},
        sp34_range_overrides={"S1": {"bar_frac": 0.45}, "S2": {"bar_frac": 0.56}, "S2B": {"bar_frac": 0.80}},
        dim_specs_h=[
            {"u1": 0.0, "u2": g.L_girder, "v_dim": z_top_g0 + 2100.0, "v_ext": z_top_g0, "suffix": " (L_GIRDER)"},
            {"u1": 0.0, "u2": g.len_end, "v_dim": z_top_g0 + 1620.0, "v_ext": z_top_g0, "suffix": " END"},
            {"u1": g.len_end, "u2": g.len_end + g.len_flare, "v_dim": z_top_g0 + 1620.0, "v_ext": z_top_g0, "suffix": " FLARE"},
            {"u1": g.x_brg_l, "u2": g.x_brg_r, "v_dim": z_top_g0 + 1150.0, "v_ext": z_top_g0, "suffix": " (L_EFF)"},
        ],
        dim_specs_v=[
            {"v1": 0.0, "v2": z_top_g0, "u_dim": -950.0, "u_ext": 0.0},
        ],
        show_section_cut_lines=[
            {"u": 750.0, "label": "B"},
            {"u": x_mid, "label": "A"},
        ],
        callout_overrides={
            "G2": {"edge": "TOP", "elbow_u": 11200.0, "tier": 0, "side": "right"},
            "S1": {"edge": "BOTTOM", "elbow_u": 1200.0, "tier": 0, "side": "right"},
            "G1": {"edge": "BOTTOM", "elbow_u": 5600.0, "tier": 0, "side": "right"},
            "G1A": {"edge": "BOTTOM", "elbow_u": 10800.0, "tier": 0, "side": "right"},
            "S2B": {"edge": "BOTTOM", "elbow_u": 7600.0, "tier": 1, "side": "right"},
            "S2": {"edge": "BOTTOM", "elbow_u": 13400.0, "tier": 1, "side": "right"},
            "G3": {"edge": "RIGHT", "elbow_v": 820.0},
        },
    )

    # 4. DECK TOP-MAT PLAN — K-307 Z-CUT UP + K-308 `DECK_TOP_PLAN` (ONLY D3, D4, D5 PRIMARY + CB1 MUTED INTERFACE REF!)
    v4_plan_top = CutPlaneSpec(
        view_id="PLAN_DECK_TOPMAT_ZCUT_UP",
        title="VIEW 04: DECK TOP-MAT REBAR PLAN — K-307 Z-CUT UP + K-308 DECK_TOP_PLAN",
        subtitle="ROLE: DECK_TOP_PLAN | ONLY TOP MAT (D3, D4, D5) PRIMARY + CB1 BARRIER STARTERS MUTED REF. | ZERO BOT MAT!",
        view_type="REBAR_PLAN",
        view_role="DECK_TOP_PLAN",
        origin_3d=(0.0, 0.0, 0.0),
        right_dir=(1.0, 0.0, 0.0),
        up_dir=(0.0, 1.0, 0.0),
        s_min=+2.0, s_max=+140.0, s_slice_plane=+50.0,
        scale=60.0,
        concrete_mode="hlr",
        exclude_components={"GIRDER", "DIAPHRAGM", "WEARING_COAT"},
        z_surface_fn=g.z_deck_mid,
        sp34_range_overrides={"D3": {"bar_frac": 0.35}, "D4": {"bar_frac": 0.65}, "D5": {"bar_frac": 0.50}},
        dim_specs_h=[
            {"u1": 0.0, "u2": g.L_girder, "v_dim": +g.half_W + 1700.0, "v_ext": +g.half_W, "suffix": " (L_DECK)"},
        ],
        dim_specs_v=[
            {"v1": -g.half_W, "v2": +g.half_W, "u_dim": -1400.0, "u_ext": 0.0, "suffix": " (WIDTH)"},
            {"v1": -g.half_CW, "v2": +g.half_CW, "u_dim": -750.0, "u_ext": 0.0, "suffix": " (CW)"},
        ],
        callout_overrides={
            "D3": {"edge": "TOP", "elbow_u": 5500.0, "tier": 0, "side": "right"},
            "D4": {"edge": "BOTTOM", "elbow_u": 11500.0, "tier": 0, "side": "right"},
            "D5": {"edge": "TOP", "elbow_u": 13500.0, "tier": 0, "side": "right"},
            "REF_BARRIER": {"edge": "BOTTOM", "elbow_u": 4800.0, "tier": 0, "side": "left"},
        },
    )

    # 5. DECK BOTTOM-MAT PLAN — K-307 Z-CUT DOWN + K-308 `DECK_BOT_PLAN` (100% PURE D1+D2 ONLY! ZERO GIRDER G2/S1/S2 CLUTTER!)
    v5_plan_bot = CutPlaneSpec(
        view_id="PLAN_DECK_BOTMAT_ZCUT_DOWN",
        title="VIEW 05: DECK BOTTOM-MAT REBAR PLAN — K-307 Z-CUT DOWN + K-308 DECK_BOT_PLAN",
        subtitle="ROLE: DECK_BOT_PLAN | 100% PURE BOT MAT (D1, D2) OVER HIDDEN DASHED GIRDERS & DIAPHRAGMS | ZERO GIRDER REBAR CLUTTER!",
        view_type="REBAR_PLAN",
        view_role="DECK_BOT_PLAN",
        origin_3d=(0.0, 0.0, 0.0),
        right_dir=(1.0, 0.0, 0.0),
        up_dir=(0.0, 1.0, 0.0),
        s_min=-140.0, s_max=-2.0, s_slice_plane=-50.0,
        scale=60.0,
        concrete_mode="hlr",
        exclude_components={"BARRIER", "WEARING_COAT"},
        hidden_components={"GIRDER", "DIAPHRAGM"},
        z_surface_fn=g.z_deck_mid,
        sp34_range_overrides={"D1": {"bar_frac": 0.35}, "D2": {"bar_frac": 0.65}},
        dim_specs_h=[
            {"u1": 0.0, "u2": g.L_girder, "v_dim": +g.half_W + 1700.0, "v_ext": +g.half_W, "suffix": " (L_DECK)"},
            {"u1": g.x_brg_l, "u2": g.mid_diaph_xs[0], "v_dim": -g.half_W - 1550.0, "v_ext": -g.half_W},
            {"u1": g.mid_diaph_xs[0], "u2": g.mid_diaph_xs[1], "v_dim": -g.half_W - 1550.0, "v_ext": -g.half_W},
            {"u1": g.mid_diaph_xs[1], "u2": g.x_brg_r, "v_dim": -g.half_W - 1550.0, "v_ext": -g.half_W},
        ],
        dim_specs_v=[
            {"v1": -g.half_W, "v2": +g.half_W, "u_dim": -1400.0, "u_ext": 0.0, "suffix": " (WIDTH)"},
            {"v1": g.girder_ys[0], "v2": g.girder_ys[1], "u_dim": g.L_girder + 950.0, "u_ext": g.L_girder},
            {"v1": g.girder_ys[1], "v2": g.girder_ys[2], "u_dim": g.L_girder + 950.0, "u_ext": g.L_girder},
            {"v1": g.girder_ys[2], "v2": g.girder_ys[3], "u_dim": g.L_girder + 950.0, "u_ext": g.L_girder},
        ],
        callout_overrides={
            "D1": {"edge": "TOP", "elbow_u": 5500.0, "tier": 0, "side": "right"},
            "D2": {"edge": "BOTTOM", "elbow_u": 11500.0, "tier": 0, "side": "right"},
        },
    )

    # 6. COMPONENT-OWNED REMOVABILITY PROOF (`exclude_components={"BARRIER"}`)
    z_dk_edge = g.z_deck_top(g.half_W)
    v6_no_barrier = CutPlaneSpec(
        view_id="SEC_AA_REMOVE_BARRIER",
        title="VIEW 06: SEC A-A — K-307 COMPONENT REMOVABILITY PROOF (BARRIER = REMOVED!)",
        subtitle="100% OF BARRIER CONCRETE, CB1/CB2 REBARS, DOTS, CALLOUTS & DIMS REMOVED -> ZERO ORPHAN ENTITIES!",
        view_type="REBAR_SECTION",
        view_role="SUPER_ASSEMBLY_XSEC",
        origin_3d=(x_mid, 0.0, 0.0),
        right_dir=(0.0, 1.0, 0.0),
        up_dir=(0.0, 0.0, 1.0),
        s_min=-170.0, s_max=+170.0, s_slice_plane=0.0,
        scale=30.0,
        concrete_mode="section",
        exclude_components={"BARRIER"},
        hidden_components={"WEARING_COAT"},
        dim_specs_h=[
            {"u1": -g.half_W, "u2": +g.half_W, "v_dim": g.D_crown + 1150.0, "v_ext": z_dk_edge, "suffix": " (OVERALL)"},
            {"u1": -g.half_CW, "u2": +g.half_CW, "v_dim": g.D_crown + 820.0, "v_ext": z_dk_edge, "suffix": " (CW 2.5% CAMBER)"},
            {"u1": g.girder_ys[0], "u2": g.girder_ys[1], "v_dim": -960.0, "v_ext": 0.0, "component_id": "GIRDER"},
            {"u1": g.girder_ys[1], "u2": g.girder_ys[2], "v_dim": -960.0, "v_ext": 0.0, "component_id": "GIRDER"},
            {"u1": g.girder_ys[2], "u2": g.girder_ys[3], "v_dim": -960.0, "v_ext": 0.0, "component_id": "GIRDER"},
        ],
        dim_specs_v=list(v1_sec_aa.dim_specs_v),
        callout_overrides={
            **v1_sec_aa.callout_overrides,
            "D3": {"edge": "TOP", "elbow_u": 1400.0, "elbow_v": g.D_crown + 480.0, "side": "right"},
            "D4": {"edge": "TOP", "elbow_u": -2200.0, "elbow_v": g.D_crown + 480.0, "side": "left"},
            "G2": {"edge": "TOP", "elbow_u": 4100.0, "elbow_v": g.D_crown + 480.0, "side": "right"},
        },
    )

    # 7. ENLARGED 1:10 NJ CRASH BARRIER DETAIL — K-308 TIER-1 BARRIER + TIER-2 DECK INTERFACE REF PROOF!
    v7_nj_detail = CutPlaneSpec(
        view_id="DETAIL_NJ_BARRIER_1to10",
        title="VIEW 07: ENLARGED NJ CRASH BARRIER DETAIL — K-308 TIER-1 + TIER-2 INTERFACE PROOF (1:10)",
        subtitle="ROLE: BARRIER_DETAIL | CB1 & CB2 PRIMARY (BOLD + BBS BUBBLE) | CANTILEVER DECK MATS MUTED INTERFACE REF. (NO DOUBLE BBS!)",
        view_type="DETAIL_BLOWUP",
        view_role="BARRIER_DETAIL",
        origin_3d=(x_mid, -g.half_W, 0.0),
        right_dir=(0.0, 1.0, 0.0),
        up_dir=(0.0, 0.0, 1.0),
        s_min=-170.0, s_max=+170.0, s_slice_plane=0.0,
        scale=10.0,
        concrete_mode="section",
        exclude_components={"GIRDER", "DIAPHRAGM"},
        hidden_components={"WEARING_COAT"},
        u_crop=(-40.0, +920.0),
        v_crop=(g.z_deck_soff(g.half_W) - 80.0, y_cb_top + 60.0),
        dim_specs_h=[
            {"u1": 0.0, "u2": g.cb_base, "v_dim": y_cb_top + 160.0, "v_ext": y_cb_top, "suffix": " (BASE)", "component_id": "BARRIER"},
            {"u1": 0.0, "u2": g.cb_top, "v_dim": y_cb_top + 95.0, "v_ext": y_cb_top, "suffix": " (TOP)", "component_id": "BARRIER"},
        ],
        dim_specs_v=[
            {"v1": z_dk_edge, "v2": y_cb_top, "u_dim": -140.0, "u_ext": 0.0, "component_id": "BARRIER"},
            {"v1": g.z_deck_soff(g.half_W), "v2": z_dk_edge, "u_dim": -140.0, "u_ext": 0.0, "component_id": "DECK"},
        ],
        callout_overrides={
            "CB1": {"edge": "RIGHT", "elbow_u": 640.0, "elbow_v": z_dk_edge + 760.0},
            "CB2": {"edge": "RIGHT", "elbow_u": 640.0, "elbow_v": z_dk_edge + 460.0},
            "REF_DECK": {"edge": "RIGHT", "elbow_u": 1000.0, "elbow_v": z_dk_edge - 90.0},
        },
    )

    return [v1_sec_aa, v2_sec_bb, v3_elev, v4_plan_top, v5_plan_bot, v6_no_barrier, v7_nj_detail]


def main() -> None:
    ap = argparse.ArgumentParser(description="Run bridge-gfc-suite v4.0 3D-CMP-01 + 6 Universal Plane-Cut 2D Views Proof")
    ap.add_argument("--out-dir", default=r"C:\Users\LAPTOP PC\Downloads\Bridge_GFC_v4_PlaneCut_3D_to_2D_Proof_2026-12-16")
    ap.add_argument("--dpi", type=int, default=300)
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print("[1/3] Building 3D-CMP-01 (OpenCASCADE Solids + Cover-Cage 3D Rebar + 0-Clash QA)...")
    asm, g = build_cmp3d_01_tbeam_slab(run_qa=True)
    qa3 = asm.qa_3d
    bbs = build_bbs_summary(asm.bars)
    boq = asm.concrete_boq_by_component()
    tot_c = round(sum(boq.values()), 3)
    tot_s = round(sum(r["total_kg"] for r in bbs), 1)
    print(f"      3D Solids: {len(asm.solids)} | Structural Concrete: {tot_c} m3 | Components: {asm.component_ids()}")
    print(f"      3D Rebars: {len(asm.bars)} | Steel: {tot_s} kg ({round(tot_s/tot_c,1)} kg/m3)")
    print(f"      3D QA: protrusions={qa3['protrusions_count']}, clashes={qa3['clashes_count']}, pass={qa3['qa_3d_pass']}")

    print("[2/3] Exporting 3D .STEP...")
    step_path = out_dir / "00_CMP3D_01_TBeam_Slab_Concrete.step"
    b3d.export_step(b3d.Compound(children=[s.shape for s in asm.solids]), str(step_path))

    print("[3/3] Extracting ALL 7 Pure 1:1 mm ModelSpace 2D Views (K-307 Plane-Cut + K-308 3-Tier Rebar Visibility)...")
    views = build_cmp3d_01_standard_views(g)
    view_results: list[dict[str, Any]] = []
    all_views_pass = True
    for idx, vspec in enumerate(views, start=1):
        stem = f"{idx:02d}_{vspec.view_id}"
        vr = extract_2d_view(asm, vspec, out_dir, stem=stem, dpi=args.dpi)
        view_results.append(vr)
        ok = vr["qa"]["qa_pass"]
        all_views_pass = all_views_pass and ok
        rv = vr["rebar_visibility"]
        print(f"      [{idx}/{len(views)}] {stem} ({vspec.view_role}): PASS={ok} | PRIMARY={rv['primary_marks']} | IFACE={rv['interface_marks']} | SUPP={rv['suppressed_marks']}")

    manifest = {
        "suite_version": "4.0.0-alpha",
        "component": "3D-CMP-01_RCC_TBEAM_SLAB",
        "concrete_boq_m3": boq,
        "total_concrete_m3": tot_c,
        "total_steel_kg": tot_s,
        "steel_density_kg_m3": round(tot_s / tot_c, 1),
        "qa_3d": qa3,
        "bbs": bbs,
        "step_3d": str(step_path),
        "views": view_results,
        "all_pass": bool(qa3["qa_3d_pass"] and all_views_pass),
    }
    (out_dir / "v4_planecut_proof_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nDONE -> {out_dir}")
    print(f"ALL_PASS = {manifest['all_pass']}")


if __name__ == "__main__":
    main()
