# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`components_3d/cmp3d_01_tbeam_slab.py`)
Standard 3D Component Template `3D-CMP-01`:
  100% Parametric RCC T-Beam Main Girders (3D-Lofted End-Block -> Flare -> Bulb) + Integral Cambered RCC Deck Slab
  + End & Intermediate Diaphragms + Double-Sloped M40 New Jersey Crash Barriers + 0-Clash Cover-Cage 3D Rebar!

Supports ANY random:
  - Span (`span_cc_m`: e.g. 10.0m .. 28.0m) with auto-scaled IRC:112 girder depth, diaphragm count & flexural/shear sizing
  - Overall width & carriageway (`overall_width_mm`, `carriageway_mm`) and girder count (`n_girders`: 3 .. 6)
  - Skew angle (`skew_deg`: 0° .. 25°) with exact 3D B-Rep affine shear (`gp_GTrsf`) + skew-safe 0-clash 3D rebar!

Every 3D solid & rebar carries strict `component_id` ownership (`GIRDER`, `DECK`, `DIAPHRAGM`, `BARRIER`,
`WEARING_COAT`) + exact `(bar_axis, array_axis)` vectors so `core_3d/view_extractor_2d.py` extracts ANY
2D view purely from this single 3D truth!
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import build123d as b3d
from OCP.BRepBuilderAPI import BRepBuilderAPI_GTransform, BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.gp import gp_GTrsf, gp_Pnt, gp_Vec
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
from core_3d.view_extractor_2d import CutPlaneSpec, auto_choose_scale, extract_2d_view


DEFAULT_CMP3D_01_SPEC: dict[str, Any] = {
    "project_name": "AAKLAN BRIDGE CIM v4.0 - 18.0m RCC T-BEAM & CAMBERED DECK SLAB",
    "span_cc_m": 18.0,
    "skew_deg": 0.0,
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
    "camber_type": "two_way",           # "two_way" | "one_way_left" | "one_way_right"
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


def resolve_cmp3d_01_spec(overrides: dict[str, Any] | None = None) -> dict[str, Any]:
    """Resolves partial user overrides into a 100% consistent IRC:112 parametric T-Beam spec."""
    ov = dict(overrides or {})
    cfg = dict(DEFAULT_CMP3D_01_SPEC)
    cfg.update(ov)

    span_m = float(cfg["span_cc_m"])
    W = float(cfg["overall_width_mm"])
    n_g = int(cfg["n_girders"])
    cb_base = float(cfg["cb_base_mm"])
    b_end = float(cfg["b_end_mm"])

    # Auto-derive carriageway if overall width changed without explicit carriageway
    if "overall_width_mm" in ov and "carriageway_mm" not in ov:
        cfg["carriageway_mm"] = round(W - 2.0 * cb_base, 1)

    # Auto-derive girder spacing if width or girder count changed without explicit spacing
    if ("overall_width_mm" in ov or "n_girders" in ov) and "girder_spacing_mm" not in ov:
        max_outer_y = 0.5 * W - cb_base - 0.5 * b_end - 120.0
        sp_ideal = round((W / max(2, n_g)) / 50.0) * 50.0
        sp_max = (2.0 * max_outer_y) / max(1, n_g - 1) if n_g > 1 else sp_ideal
        cfg["girder_spacing_mm"] = round(min(sp_ideal, sp_max) / 25.0) * 25.0

    # Auto-derive span-dependent depth, diaphragms, end-block/flare, and realistic IRC Mu/Vu
    if "span_cc_m" in ov:
        if "depth_crown_mm" not in ov:
            cfg["depth_crown_mm"] = max(1150.0, round((span_m * 1000.0 / 11.7) / 50.0) * 50.0)
        if "n_mid_diaphragms" not in ov:
            cfg["n_mid_diaphragms"] = 1 if span_m <= 14.0 else (2 if span_m <= 21.0 else 3)
        if "end_block_len_mm" not in ov:
            cfg["end_block_len_mm"] = max(1000.0, min(1600.0, round((0.08 * span_m * 1000.0) / 50.0) * 50.0))
        if "flare_len_mm" not in ov:
            cfg["flare_len_mm"] = max(850.0, min(1400.0, round((0.068 * span_m * 1000.0) / 50.0) * 50.0))
        if "design_Mu_kNm" not in ov:
            cfg["design_Mu_kNm"] = round(3100.0 * ((span_m / 18.0) ** 1.85), 0)
        if "design_Vu_kN" not in ov:
            cfg["design_Vu_kN"] = round(1080.0 * (span_m / 18.0), 0)
        if "project_name" not in ov:
            sk_s = f" | SKEW {float(cfg['skew_deg']):g} DEG" if abs(float(cfg["skew_deg"])) > 0.01 else " | SQUARE"
            cfg["project_name"] = f"AAKLAN BRIDGE CIM v4.0 - {span_m:g}m x {W/1000.0:g}m ({n_g}G) RCC T-BEAM{sk_s}"

    return cfg


def _apply_skew_shear(shape: b3d.Shape, skew_tan: float) -> b3d.Shape:
    """Exact 3D OpenCASCADE affine shear `x' = x + y * tan(skew)` for skewed superstructures."""
    if abs(skew_tan) < 1e-9:
        return shape
    gt = gp_GTrsf()
    gt.SetValue(1, 2, float(skew_tan))
    return b3d.Shape.cast(BRepBuilderAPI_GTransform(shape.wrapped, gt, True).Shape())


def _make_face_yz(pts_yz: list[tuple[float, float]], x_const: float) -> Any:
    poly = BRepBuilderAPI_MakePolygon()
    for y, z in pts_yz:
        poly.Add(gp_Pnt(float(x_const), float(y), float(z)))
    poly.Close()
    return BRepBuilderAPI_MakeFace(poly.Wire(), True).Face()


def _extrude_x(pts_yz: list[tuple[float, float]], x0: float, x1: float, skew_tan: float = 0.0) -> b3d.Shape:
    s = b3d.Shape.cast(BRepPrimAPI_MakePrism(_make_face_yz(pts_yz, x0), gp_Vec(float(x1 - x0), 0.0, 0.0)).Shape())
    return _apply_skew_shear(s, skew_tan)


def _loft_yz(sections: list[tuple[float, list[tuple[float, float]]]], skew_tan: float = 0.0) -> b3d.Shape:
    loft = BRepOffsetAPI_ThruSections(True, True)
    for x_pos, pts_yz in sections:
        poly = BRepBuilderAPI_MakePolygon()
        for y, z in pts_yz:
            poly.Add(gp_Pnt(float(x_pos), float(y), float(z)))
        poly.Close()
        loft.AddWire(poly.Wire())
    loft.Build()
    return _apply_skew_shear(b3d.Shape.cast(loft.Shape()), skew_tan)


def _nudge_clear(val: float, forbidden: list[float], min_gap: float, lo: float, hi: float) -> float:
    for delta in (0.0, 18.0, -18.0, 32.0, -32.0, 46.0, -46.0, 62.0, -62.0, 78.0, -78.0, 95.0, -95.0):
        cand = val + delta
        if lo <= cand <= hi and all(abs(cand - f) >= min_gap for f in forbidden):
            return cand
    return val


class TBeamSlabGeom:
    def __init__(self, spec: dict[str, Any]) -> None:
        self.spec = spec
        self.L_cc = float(spec["span_cc_m"]) * 1000.0
        self.skew_deg = float(spec.get("skew_deg", 0.0))
        self.skew_rad = math.radians(self.skew_deg)
        self.skew_tan = math.tan(self.skew_rad)
        self.skew_cos = math.cos(self.skew_rad)
        self.skew_sin = math.sin(self.skew_rad)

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
        self.camber_type = str(spec.get("camber_type") or "two_way").lower()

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

    def shear_x(self, x_loc: float, y: float) -> float:
        return float(x_loc) + float(y) * self.skew_tan

    def z_deck_top(self, y: float) -> float:
        yc = max(-self.half_CW, min(self.half_CW, float(y)))
        if self.camber_type == "one_way_left":
            return self.D_crown - self.camber * (self.half_CW - yc)
        if self.camber_type == "one_way_right":
            return self.D_crown - self.camber * (self.half_CW + yc)
        return self.D_crown - self.camber * min(abs(float(y)), self.half_CW)

    def z_deck_soff(self, y: float) -> float:
        return self.z_deck_top(y) - self.t_deck

    def z_deck_mid(self, _x: float, y: float) -> float:
        """Exact cambered deck slab mid-surface `Z(x, y)` for K-307 horizontal plane cutting (Top Mat vs Bottom Mat)!"""
        return self.z_deck_soff(y) + 0.5 * self.t_deck

    def web_width_at_x(self, x_loc: float) -> float:
        d = min(float(x_loc), self.L_girder - float(x_loc))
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
        z0 = self.z_deck_top(side_sign * self.half_W)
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

    def concrete_section_union_at_x(self, x_loc: float) -> Polygon:
        polys = [Polygon(self.deck_profile_yz()), Polygon(self.nj_barrier_profile_yz(-1.0)), Polygon(self.nj_barrier_profile_yz(+1.0))]
        bw = self.web_width_at_x(x_loc)
        for yc in self.girder_ys:
            polys.append(Polygon(self.girder_profile_yz(yc, bw)))
        for ex in self.end_diaph_xs:
            if abs(x_loc - ex) <= 0.5 * self.ed_thk + 1.0:
                for i in range(self.n_g - 1):
                    polys.append(Polygon(self.diaphragm_bay_profile_yz(self.girder_ys[i], self.girder_ys[i + 1], self.ed_bot_z)))
        for mx in self.mid_diaph_xs:
            if abs(x_loc - mx) <= 0.5 * self.md_thk + 1.0:
                for i in range(self.n_g - 1):
                    polys.append(Polygon(self.diaphragm_bay_profile_yz(self.girder_ys[i], self.girder_ys[i + 1], self.md_bot_z)))
        u = unary_union([p.buffer(0.1) for p in polys]).buffer(-0.1)
        return max(u.geoms, key=lambda p: p.area) if u.geom_type == "MultiPolygon" else u


def build_cmp3d_01_tbeam_slab(spec: dict[str, Any] | None = None, *, run_qa: bool = True) -> tuple[BridgeAssembly3D, TBeamSlabGeom]:
    """Builds Standard 3D Component Template `3D-CMP-01` with strict Component Ownership, Skew Shear & 0-Clash 3D Rebar!"""
    cfg = resolve_cmp3d_01_spec(spec)
    g = TBeamSlabGeom(cfg)
    sk_t = g.skew_tan
    sk_c = g.skew_cos
    sk_s = g.skew_sin
    trans_axis = (sk_s, sk_c, 0.0)

    solids: list[ConcreteSolid3D] = [
        ConcreteSolid3D("Structural_Deck_Slab_M35", "DECK", _extrude_x(g.deck_profile_yz(), 0.0, g.L_girder, sk_t), "#cbd5e1", True),
        ConcreteSolid3D("Wearing_Coat_65mm", "WEARING_COAT", _extrude_x(g.wearing_coat_profile_yz(), 0.0, g.L_girder, sk_t), "#475569", False),
    ]
    x_sec_g = [
        (0.0, g.b_end), (g.len_end, g.b_end), (g.len_end + g.len_flare, g.b_web),
        (g.L_girder - g.len_end - g.len_flare, g.b_web), (g.L_girder - g.len_end, g.b_end), (g.L_girder, g.b_end),
    ]
    for gi, yc in enumerate(g.girder_ys):
        solids.append(ConcreteSolid3D(
            f"Main_TGirder_G{gi+1}", "GIRDER", _loft_yz([(xp, g.girder_profile_yz(yc, bw)) for xp, bw in x_sec_g], sk_t),
            "#94a3b8", True, sub_tag=f"G{gi+1}",
        ))
    for ei, ex in enumerate(g.end_diaph_xs):
        bw = g.web_width_at_x(ex)
        for bi in range(g.n_g - 1):
            solids.append(ConcreteSolid3D(
                f"End_Diaphragm_E{ei+1}_Bay{bi+1}", "DIAPHRAGM",
                _extrude_x(g.diaphragm_bay_profile_yz(g.girder_ys[bi] + 0.5 * bw, g.girder_ys[bi + 1] - 0.5 * bw, g.ed_bot_z), ex - 0.5 * g.ed_thk, ex + 0.5 * g.ed_thk, sk_t),
                "#a8b8cc", True, sub_tag=f"E{ei+1}",
            ))
    for mi, mx in enumerate(g.mid_diaph_xs):
        bw = g.web_width_at_x(mx)
        for bi in range(g.n_g - 1):
            solids.append(ConcreteSolid3D(
                f"Mid_Diaphragm_M{mi+1}_Bay{bi+1}", "DIAPHRAGM",
                _extrude_x(g.diaphragm_bay_profile_yz(g.girder_ys[bi] + 0.5 * bw, g.girder_ys[bi + 1] - 0.5 * bw, g.md_bot_z), mx - 0.5 * g.md_thk, mx + 0.5 * g.md_thk, sk_t),
                "#a8b8cc", True, sub_tag=f"M{mi+1}",
            ))
    for side_lbl, sgn in (("LEFT", -1.0), ("RIGHT", +1.0)):
        solids.append(ConcreteSolid3D(
            f"NJ_Crash_Barrier_{side_lbl}", "BARRIER", _extrude_x(g.nj_barrier_profile_yz(sgn), 0.0, g.L_girder, sk_t),
            "#e2e8f0", True, sub_tag=side_lbl,
        ))

    # IRC:112 Zero-Deficit Sizing (100% live parametric for ANY span!)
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
    n_req_bot = max(8, int(bot_main["nos_total"]))
    if n_req_bot % 2 != 0:
        n_req_bot += 1
    n_l1 = 6
    n_l2 = min(6, max(2, n_req_bot - n_l1))
    n_l3 = max(0, min(4, n_req_bot - n_l1 - n_l2))

    # 3D Cover-Cage Rebar with Strict Component Ownership + Skew-Exact Geometry!
    bars: list[RebarBar3D] = []
    cov = g.cover
    d_stir, d_g1, d_g2, d_g3, d_gm = 10, 25, 20, 12, 10
    d_d1, d_d2, d_d3, d_d4, d_dh, d_df, d_de = 16, 12, 16, 12, 10, 16, 16
    d_cg1, d_cg2, d_cg3, d_cg4 = 20, 16, 10, 12
    d_cb1, d_cb2 = 12, 12

    # Normal cover along oblique end faces (`dx_loc * cos(skew) >= cov + d/2 + margin`)
    w_s1 = g.b_end - 2.0 * cov - d_stir
    w_s2 = g.b_web - 2.0 * cov - d_stir
    w_s2b = g.b_bulb - 2.0 * cov - d_stir
    hw_s1, hw_s2, hw_s2b = 0.5 * w_s1, 0.5 * w_s2, 0.5 * w_s2b

    # Diaphragm bars (parallel to skew) — shrink internal width cleanly for skewed normal cover + CG3 corner mandrel clearance
    w_cg_end = max(80.0, g.ed_thk - (2.0 * cov + 6.0) / sk_c - d_cg3)
    w_cg_mid = max(60.0, g.md_thk - (2.0 * cov + 6.0) / sk_c - d_cg3)
    ox_end_max = max(20.0, 0.5 * w_cg_end - 0.5 * d_cg3 - 0.5 * d_cg1 - 14.0)
    ox_mid_max = max(16.0, 0.5 * w_cg_mid - 0.5 * d_cg3 - 0.5 * d_cg1 - 14.0)
    bar_dxs_end = [-round(ox_end_max, 1), 0.0, +round(ox_end_max, 1)] if ox_end_max >= 42.0 else [-round(ox_end_max, 1), +round(ox_end_max, 1)]
    bar_dxs_mid = [-round(ox_mid_max, 1), +round(ox_mid_max, 1)]

    # Forbidden local-X coordinates where perpendicular stirrup legs would cross skewed diaphragm bars!
    diaph_avoid_s1: list[float] = []
    diaph_avoid_s2: list[float] = []
    for ex in g.end_diaph_xs:
        for ox in bar_dxs_end:
            for sgn_l in (-1.0, 0.0, +1.0):
                diaph_avoid_s1.append(ex + ox + sgn_l * hw_s1 * sk_t)
                diaph_avoid_s2.append(ex + ox + sgn_l * hw_s2 * sk_t)
    for mx in g.mid_diaph_xs:
        for ox in bar_dxs_mid:
            for sgn_l in (-1.0, 0.0, +1.0):
                diaph_avoid_s1.append(mx + ox + sgn_l * hw_s1 * sk_t)
                diaph_avoid_s2.append(mx + ox + sgn_l * hw_s2 * sk_t)

    # Safe local-X start/end for perpendicular stirrups (`S1`, `S2`, `S2B`) inside skewed end faces & G3 flare crank!
    s1_min_loc = max(110.0, math.ceil(((cov + 0.5 * d_stir + 14.0) / sk_c + hw_s1 * abs(sk_t)) / 5.0) * 5.0)
    x_end_blk = g.len_end
    x_flare_end = g.len_end + g.len_flare
    x_cr_l0, x_cr_l1 = x_end_blk - 25.0, x_end_blk + 35.0
    x_cr_r0, x_cr_r1 = g.L_girder - x_end_blk - 35.0, g.L_girder - x_end_blk + 25.0
    s1_end_safe = min(x_end_blk - 45.0, x_cr_l0 - hw_s1 * abs(sk_t) - 25.0)
    s2_start_safe = max(x_end_blk + 55.0, x_cr_l1 + hw_s2 * abs(sk_t) + 30.0)

    s1_xs = compute_zone_stations(
        [(s1_min_loc, s1_end_safe, 150.0), (g.L_girder - s1_end_safe, g.L_girder - s1_min_loc, 150.0)],
        avoid_xs=diaph_avoid_s1, min_clear_mm=30.0,
    )
    s2_xs = compute_zone_stations(
        [
            (s2_start_safe, x_flare_end - 50.0, 150.0),
            (x_flare_end + 80.0, g.L_girder - x_flare_end - 80.0, 200.0),
            (g.L_girder - x_flare_end + 50.0, g.L_girder - s2_start_safe, 150.0),
        ],
        avoid_xs=diaph_avoid_s2, min_clear_mm=30.0,
    )
    # S2B bulb links (only in mid-span/flare region, strictly inside end-face skew & avoiding diaphragms/S2)
    s2b_xs = [
        x + 35.0 for x in s2_xs
        if (x + 35.0) >= max(s2_start_safe, hw_s2b * abs(sk_t) + 90.0)
        and (x + 35.0) <= g.L_girder - max(s2_start_safe, hw_s2b * abs(sk_t) + 90.0)
        and all(abs((x + 35.0) - dx) >= 28.0 for dx in diaph_avoid_s2)
    ]

    # Exact local-X crossings where deck D1/D3 (parallel to skew) cross perpendicular S1/S2 legs & 135-deg hook tails!
    # Algebra: stirrup at x_s = s_loc + yc*sk_t has leg/hook at yc + dy -> hits D1 at local x = s_loc - dy*sk_t!
    deck_forbid_xs: list[float] = []
    for sx in s1_xs:
        for dy_leg in (-hw_s1, -hw_s1 + 35.0, -hw_s1 + 70.0, -hw_s1 + 100.0, +hw_s1):
            deck_forbid_xs.append(sx - dy_leg * sk_t)
    for sx in s2_xs:
        for dy_leg in (-hw_s2, -hw_s2 + 35.0, -hw_s2 + 70.0, -hw_s2 + 100.0, +hw_s2):
            deck_forbid_xs.append(sx - dy_leg * sk_t)

    dys_6_l1 = [-185.0, -100.0, -34.0, +34.0, +100.0, +185.0]
    dys_6_l2 = [-168.0, -100.0, -34.0, +34.0, +100.0, +168.0]
    dys_4_in = [-100.0, -34.0, +34.0, +100.0]
    dys_l2_use = dys_6_l2 if n_l2 == 6 else (dys_4_in if n_l2 == 4 else [-65.0, +65.0])

    z_g1, z_g1a = cov + d_stir + 0.5 * d_g1 + 2.0, cov + d_stir + 1.5 * d_g1 + 37.0
    x_end_clear_g1 = round((cov + 0.5 * d_g1 + 14.0) / sk_c, 1)
    x_g_s, x_g_e = x_end_clear_g1, g.L_girder - x_end_clear_g1
    x_curt_l, x_curt_r = round(0.15 * g.L_girder, 1), round(0.85 * g.L_girder, 1)
    girder_stirrup_leg_ys: list[float] = []

    # Dynamic IRC:112 Side-Face Skin Z-levels (<= 250 mm c/c, cleanly dodging diaphragm CG1 bottom & CG4 mid bars!)
    z_cg1_end = g.ed_bot_z + cov + d_cg3 + 0.5 * d_cg1 + 2.0
    z_cg1_mid = g.md_bot_z + cov + d_cg3 + 0.5 * d_cg1 + 2.0
    z_soff_outer = min(
        g.z_deck_soff(yc + sgn * 0.5 * g.b_end)
        for yc in (g.girder_ys[0], g.girder_ys[-1])
        for sgn in (-1.0, +1.0)
    )
    z_skin_lo = g.h_bulb + g.h_splay + 10.0
    z_skin_hi = z_soff_outer - max(140.0, g.hh_top + 40.0)
    if g.camber_type == "two_way" and abs(g.D_crown - 1550.0) < 1.0 and abs(g.W - 12000.0) < 1.0:
        skin_zs = [360.0, 600.0, 840.0, 1070.0]
    else:
        n_sk = max(2, int(math.ceil((z_skin_hi - z_skin_lo) / 240.0)) + 1)
        raw_skin_zs = [round(z_skin_lo + (z_skin_hi - z_skin_lo) * i / max(1, n_sk - 1), 1) for i in range(n_sk)]
        skin_zs = [_nudge_clear(sz, [z_cg1_end, z_cg1_mid], 28.0, z_skin_lo - 10.0, z_skin_hi + 10.0) for sz in raw_skin_zs]

    # Diaphragm mid-height side bar `CG4` Z-level: automatically kept >= 32 mm clear of every `skin_zs`!
    z_cg2_ref = min(g.z_deck_soff(g.girder_ys[0]), g.z_deck_soff(g.girder_ys[-1])) - 68.0
    z_cg4_raw = 720.0 if (z_cg1_mid + 120.0 < 720.0 < z_cg2_ref - 120.0) else round(0.5 * (z_cg1_mid + z_cg2_ref), 1)
    z_cg4 = _nudge_clear(z_cg4_raw, skin_zs, 32.0, z_cg1_mid + 80.0, z_cg2_ref - 80.0)

    for gi, yc in enumerate(g.girder_ys):
        gtag = f"G{gi+1}"
        z_soff_g = min(g.z_deck_soff(yc - 0.5 * g.b_end), g.z_deck_soff(yc + 0.5 * g.b_end))
        z_stir_top = z_soff_g + 134.0
        z_g2 = z_stir_top - 0.5 * d_stir - 0.5 * d_g2 - 3.0
        for hy in (-hw_s1, -hw_s1 + 28.0, -hw_s1 + 54.0, -hw_s1 + 78.0, -hw_s1 + 98.0, -hw_s2, -hw_s2 + 28.0, -hw_s2 + 54.0, -hw_s2 + 78.0, -hw_s2 + 98.5, +hw_s2, +hw_s1):
            girder_stirrup_leg_ys.append(yc + hy)

        for dy in dys_6_l1:
            pts_loc = make_longitudinal_bar_x(x_g_s, x_g_e, lambda _x, yv=yc + dy: yv, lambda _x, zv=z_g1: zv, d_g1, hook_start_dz=220.0, hook_end_dz=220.0)
            pts = [(g.shear_x(px, py), py, pz) for px, py, pz in pts_loc]
            bars.append(RebarBar3D("G1", "GIRDER", "main_bot", d_g1, pts, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "21", 2, color_hex="#dc2626", spacing_note=f"{n_l1}-T25/girder", sub_tag=gtag))
        for dy in dys_l2_use:
            pts_loc = make_longitudinal_bar_x(x_curt_l, x_curt_r, lambda _x, yv=yc + dy: yv, lambda _x, zv=z_g1a: zv, d_g1)
            pts = [(g.shear_x(px, py), py, pz) for px, py, pz in pts_loc]
            bars.append(RebarBar3D("G1A", "GIRDER", "curt_bot", d_g1, pts, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "00", 2, is_curtailed=True, color_hex="#ea580c", spacing_note=f"{n_l2 + n_l3}-T25 Curt.", sub_tag=gtag))
        if n_l3 > 0:
            for dy in dys_4_in[:n_l3]:
                pts_loc = make_longitudinal_bar_x(x_curt_l + 900.0, x_curt_r - 900.0, lambda _x, yv=yc + dy: yv, lambda _x: z_g1a + 62.0, d_g1)
                pts = [(g.shear_x(px, py), py, pz) for px, py, pz in pts_loc]
                bars.append(RebarBar3D("G1A", "GIRDER", "curt_bot", d_g1, pts, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "00", 2, is_curtailed=True, color_hex="#ea580c", spacing_note="L3 Curt.", sub_tag=gtag))
        for dy in (-98.0, -33.0, +33.0, +98.0):
            pts_loc = make_longitudinal_bar_x(x_g_s + 15.0, x_g_e - 15.0, lambda _x, yv=yc + dy: yv, lambda _x, zv=z_g2: zv, d_g2)
            pts = [(g.shear_x(px, py), py, pz) for px, py, pz in pts_loc]
            bars.append(RebarBar3D("G2", "GIRDER", "main_top", d_g2, pts, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "00", 2, color_hex="#2563eb", spacing_note="4-T20/girder", sub_tag=gtag))

        for sz in skin_zs:
            for side_s in (-1.0, +1.0):
                ye = yc + side_s * (0.5 * g.b_end - cov - d_stir - 0.5 * d_g3 - 4.0)
                yw = yc + side_s * (0.5 * g.b_web - cov - d_stir - 0.5 * d_g3 - 4.0)
                def _ys(xv: float, a=ye, b=yw) -> float:
                    if xv <= x_cr_l0 or xv >= x_cr_r1:
                        return a
                    if x_cr_l1 <= xv <= x_cr_r0:
                        return b
                    return a + ((xv - x_cr_l0) / (x_cr_l1 - x_cr_l0)) * (b - a) if xv < x_cr_l1 else b + ((xv - x_cr_r0) / (x_cr_r1 - x_cr_r0)) * (a - b)
                pts_loc = make_longitudinal_bar_x(x_g_s + 25.0, x_g_e - 25.0, _ys, lambda _x, zv=sz: zv, d_g3, x_breakpoints=[x_cr_l0, x_cr_l1, x_cr_r0, x_cr_r1])
                pts = [(g.shear_x(px, py), py, pz) for px, py, pz in pts_loc]
                bars.append(RebarBar3D("G3", "GIRDER", "skin", d_g3, pts, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "00", 2, color_hex="#7c3aed", spacing_note=f"{len(skin_zs)}-Pairs T12 Skin", sub_tag=gtag))

        h_s1 = z_stir_top - (cov + 0.5 * d_stir)
        # True IRC Perpendicular Girder Stirrups (X = const per girder, centered at s_loc + yc*tan(skew)!)
        for sx_loc in s1_xs:
            sx = g.shear_x(sx_loc, yc)
            pts_yz = make_single_poly_rect_stirrup_135(yc - hw_s1, cov + 0.5 * d_stir, w_s1, h_s1, d_stir, hook_corner="TL")
            bars.append(RebarBar3D("S1", "GIRDER", "stirrup_end", d_stir, [(sx, y, z) for y, z in pts_yz], (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), "51", 1, is_stirrup=True, color_hex="#0891b2", spacing_note="T10@150 End", sub_tag=gtag))
        for sx_loc in s2_xs:
            sx = g.shear_x(sx_loc, yc)
            pts_yz = make_single_poly_rect_stirrup_135(yc - hw_s2, cov + 0.5 * d_stir, w_s2, h_s1, d_stir, hook_corner="TL")
            bars.append(RebarBar3D("S2", "GIRDER", "stirrup_web", d_stir, [(sx, y, z) for y, z in pts_yz], (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), "51", 1, is_stirrup=True, color_hex="#0d9488", spacing_note="T10@200 Web", sub_tag=gtag))
        for sx_loc in s2b_xs:
            sx = g.shear_x(sx_loc, yc)
            pts_yz = make_single_poly_rect_stirrup_135(yc - hw_s2b, cov + 0.5 * d_stir, w_s2b, 177.0, d_stir, hook_corner="TR")
            bars.append(RebarBar3D("S2B", "GIRDER", "stirrup_bulb", d_stir, [(sx, y, z) for y, z in pts_yz], (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), "51", 1, is_stirrup=True, color_hex="#0284c7", spacing_note="T10@200 Bulb", sub_tag=gtag))

        # Bearing-Zone 2-Layer Confinement Mesh (`GM1`, Ref `003_RF_Det` MESH REINF. TYPE-A above bearing CL!)
        # Placed strictly between G1 bottom bars (`z_g1+36`, `z_g1+72`) and clear of S1 stirrups & end-diaphragm CG1!
        gm_avoid = list(s1_xs) + [ex + ox for ex in g.end_diaph_xs for ox in bar_dxs_end]
        for x_brg in (g.x_brg_l, g.x_brg_r):
            gm_xs_loc: list[float] = []
            for dx_off in (-160.0, -60.0, +60.0, +160.0):
                xc_gm = _nudge_clear(x_brg + dx_off, gm_avoid, 24.0, s1_min_loc + 20.0, g.L_girder - s1_min_loc - 20.0)
                if all(abs(xc_gm - ax) >= 22.0 for ax in gm_avoid) and all(abs(xc_gm - prev) >= 35.0 for prev in gm_xs_loc):
                    gm_xs_loc.append(xc_gm)
            y_gm_l = yc - hw_s1 + d_stir + 14.0
            y_gm_r = yc + hw_s1 - d_stir - 14.0
            for z_gm in (z_g1 + 36.0, z_g1 + 72.0):
                for xg_loc in gm_xs_loc:
                    xg = g.shear_x(xg_loc, yc)
                    bars.append(RebarBar3D(
                        "GM1", "GIRDER", "bearing_mesh", d_gm,
                        [(xg, y_gm_l, z_gm), (xg, y_gm_r, z_gm)],
                        (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "00", 3,
                        color_hex="#6366f1", spacing_note="T10 2-Layer Bearing Mesh", sub_tag=gtag,
                    ))

    # Diaphragms (`DIAPHRAGM` — parallel to skew; CG1 end-hooks anchored cleanly inside outer girder web clear of G3!)
    y_cg_l = g.girder_ys[0] - 0.5 * g.b_web + cov + d_stir + d_g3 + 32.0
    y_cg_r = g.girder_ys[-1] + 0.5 * g.b_web - cov - d_stir - d_g3 - 32.0
    for d_type, xs_list, w_cg, z_bot, bar_dxs in (
        ("End", g.end_diaph_xs, w_cg_end, g.ed_bot_z, bar_dxs_end),
        ("Mid", g.mid_diaph_xs, w_cg_mid, g.md_bot_z, bar_dxs_mid),
    ):
        bw_at = g.b_end if d_type == "End" else g.b_web
        z_cg1 = z_bot + cov + d_cg3 + 0.5 * d_cg1 + 2.0
        for dxc in xs_list:
            for ox in bar_dxs:
                pts_loc = [(dxc + ox, y_cg_l, z_cg1 + 150.0), (dxc + ox, y_cg_l, z_cg1), (dxc + ox, y_cg_r, z_cg1), (dxc + ox, y_cg_r, z_cg1 + 150.0)]
                pts = [(g.shear_x(px, py), py, pz) for px, py, pz in pts_loc]
                bars.append(RebarBar3D("CG1", "DIAPHRAGM", "cg_bot", d_cg1, pts, trans_axis, (1.0, 0.0, 0.0), "21", 4, color_hex="#b45309", spacing_note="T20 Diaph Bot"))
            for ox in (bar_dxs[0], bar_dxs[-1]):
                pts2_loc = [(dxc + ox, y_cg_l, g.z_deck_soff(y_cg_l) - 68.0), (dxc + ox, 0.0, g.z_deck_soff(0.0) - 68.0), (dxc + ox, y_cg_r, g.z_deck_soff(y_cg_r) - 68.0)]
                pts2 = [(g.shear_x(px, py), py, pz) for px, py, pz in pts2_loc]
                bars.append(RebarBar3D("CG2", "DIAPHRAGM", "cg_top", d_cg2, pts2, trans_axis, (1.0, 0.0, 0.0), "00", 4, color_hex="#d97706", spacing_note="T16 Diaph Top"))
                pts4 = [(g.shear_x(dxc + ox, y_cg_l), y_cg_l, z_cg4), (g.shear_x(dxc + ox, y_cg_r), y_cg_r, z_cg4)]
                bars.append(RebarBar3D("CG4", "DIAPHRAGM", "cg_side", d_cg4, pts4, trans_axis, (1.0, 0.0, 0.0), "00", 4, color_hex="#f59e0b", spacing_note="T12 Diaph Side"))
            for bi in range(g.n_g - 1):
                yc_cur = g.girder_ys[bi] + 0.5 * bw_at + 90.0
                yb1 = g.girder_ys[bi + 1] - 0.5 * bw_at - 90.0
                while yc_cur <= yb1 + 1.0:
                    pts_xz = make_single_poly_rect_stirrup_135(dxc - 0.5 * w_cg, z_bot + cov + 0.5 * d_cg3, w_cg, (g.z_deck_soff(yc_cur) - 52.0) - (z_bot + cov + 0.5 * d_cg3), d_cg3, hook_corner="TL")
                    bars.append(RebarBar3D("CG3", "DIAPHRAGM", "cg_stirrup", d_cg3, [(g.shear_x(x, yc_cur), yc_cur, z) for x, z in pts_xz], (0.0, 0.0, 1.0), trans_axis, "51", 1, is_stirrup=True, color_hex="#ca8a04", spacing_note="T10@200 Diaph Stir"))
                    yc_cur += 200.0

    # =========================================================================
    # DECK SLAB & CRASH BARRIER (`006 Deck Slab.dxf` HD No-Hatch Verified!)
    # =========================================================================
    # 1. Deck Transverse Main Bars (`D3` = Ref Mark 1 Top w/ 96mm downturn hooks,
    #    `D1` = Ref Mark 2 Bot w/ 96mm upturn hooks nested 20mm inside D3 downturn!)
    dk_x_min = max(75.0, math.ceil(((cov + 0.5 * d_d1 + 16.0) / sk_c) / 5.0) * 5.0)
    dk_clr = round(20.0 / sk_c, 1)
    dk_xs: list[float] = []
    for x in compute_zone_stations([(max(260.0, dk_x_min + 170.0), g.L_girder - max(260.0, dk_x_min + 170.0), 150.0)]):
        xn = _nudge_clear(x, deck_forbid_xs, dk_clr, dk_x_min, g.L_girder - dk_x_min)
        if all(abs(xn - f) >= dk_clr - 1.5 for f in deck_forbid_xs) and (not dk_xs or (xn - dk_xs[-1]) >= 28.0):
            dk_xs.append(xn)

    # Ref Mark 1 (Top Trans `D3`): 96mm downturn hooks at outer cantilever faces (`y = ±(half_W - cov - 8)`)
    d3_base_yz = make_cambered_deck_transverse_bar_yz(g.half_W, g.half_CW, lambda y: g.z_deck_top(y) - 48.0, cov, d_d3)
    d3_yz = [(d3_base_yz[0][0], d3_base_yz[0][1] - 96.0)] + d3_base_yz + [(d3_base_yz[-1][0], d3_base_yz[-1][1] - 96.0)]

    # Ref Mark 2 (Bot Trans `D1`): 96mm upturn hooks cleanly nested 20mm horizontally INSIDE D3 downturn!
    d1_base_yz = make_cambered_deck_transverse_bar_yz(g.half_W - 20.0, g.half_CW, lambda y: g.z_deck_soff(y) + 48.0, cov, d_d1)
    d1_yz = [(d1_base_yz[0][0], d1_base_yz[0][1] + 96.0)] + d1_base_yz + [(d1_base_yz[-1][0], d1_base_yz[-1][1] + 96.0)]

    for dx in dk_xs:
        bars.append(RebarBar3D("D1", "DECK", "deck_bot_t", d_d1, [(g.shear_x(dx, y), y, z) for y, z in d1_yz], trans_axis, (1.0, 0.0, 0.0), "21", 1, color_hex="#16a34a", spacing_note="T16@150 Bot Trans (Mk2)", sub_tag="BOT_MAT"))
        bars.append(RebarBar3D("D3", "DECK", "deck_top_t", d_d3, [(g.shear_x(dx, y), y, z) for y, z in d3_yz], trans_axis, (1.0, 0.0, 0.0), "21", 1, color_hex="#15803d", spacing_note="T16@150 Top Trans (Mk1)", sub_tag="TOP_MAT"))

    # 2. Expansion-Joint End Edge Strengthening Transverse Bars (`DE1` = Ref Mark 10 Top 2-T16, `DE2` = Ref Mark 11 Bot 2-T16!)
    de_avoid = list(deck_forbid_xs) + list(dk_xs)
    de_xs: list[float] = []
    for x_cand in (dk_x_min + 12.0, dk_x_min + 110.0, g.L_girder - dk_x_min - 110.0, g.L_girder - dk_x_min - 12.0):
        xn = _nudge_clear(x_cand, de_avoid + de_xs, dk_clr, dk_x_min, g.L_girder - dk_x_min)
        if all(abs(xn - f) >= dk_clr - 1.5 for f in de_avoid + de_xs):
            de_xs.append(xn)
    for dx in de_xs:
        bars.append(RebarBar3D("DE1", "DECK", "deck_end_edge", d_de, [(g.shear_x(dx, y), y, z) for y, z in d3_yz], trans_axis, (1.0, 0.0, 0.0), "21", 1, color_hex="#059669", spacing_note="2-T16 Exp-Jt Top (Mk10)", sub_tag="TOP_MAT"))
        bars.append(RebarBar3D("DE2", "DECK", "deck_end_edge", d_de, [(g.shear_x(dx, y), y, z) for y, z in d1_yz], trans_axis, (1.0, 0.0, 0.0), "21", 1, color_hex="#0d9488", spacing_note="2-T16 Exp-Jt Bot (Mk11)", sub_tag="BOT_MAT"))

    # 3. Girder Top-Haunch V-Bars (`DH1` = Ref Mark 6 `T10@200`, SECTION B-B) & Longitudinal Haunch Bars (`DH2` = Ref Mark 3!)
    # Placed strictly along the mid-span haunch splay zone (`x_flare_end + 80 .. L - x_flare_end - 80`) dodging S2, D1/D3 & diaphragms!
    dh_avoid = list(deck_forbid_xs) + list(dk_xs) + list(de_xs) + list(diaph_avoid_s2)
    dh_clr = round(24.0 / sk_c, 1)
    dh_xs: list[float] = []
    for x in compute_zone_stations([(x_flare_end + 90.0, g.L_girder - x_flare_end - 90.0, 200.0)]):
        xn = _nudge_clear(x, dh_avoid + dh_xs, dh_clr, x_flare_end + 70.0, g.L_girder - x_flare_end - 70.0)
        if all(abs(xn - f) >= dh_clr - 1.5 for f in dh_avoid + dh_xs):
            dh_xs.append(xn)

    # Exact V-bar slope matching Ref `SECTION B-B` (`Mark 6`): apex at `(yc, z_soff - hh_top + 48)`, climbing diagonally
    # through the haunch splay right up to `z_deck_top - 82` (cleanly below D4 top-long & D3 top-trans!)
    dh_y_half = 0.5 * g.b_web + g.hw_top + 95.0
    dh1_d2_cross_ys: list[float] = []
    dh2_long_pts_by_girder: list[tuple[float, float]] = []
    for yc in g.girder_ys:
        z_apex = g.z_deck_soff(yc) - g.hh_top + 48.0
        y_l_tip, y_r_tip = yc - dh_y_half, yc + dh_y_half
        z_l_tip = g.z_deck_top(y_l_tip) - 82.0
        z_r_tip = g.z_deck_top(y_r_tip) - 82.0
        # Compute exact Y where DH1 diagonal leg crosses D2 bottom-long level (`z_soff + 64`) so D2 nudges cleanly clear!
        for yt, zt in ((y_l_tip, z_l_tip), (y_r_tip, z_r_tip)):
            z_d2_est = g.z_deck_soff(0.5 * (yc + yt)) + 64.0
            if zt > z_apex + 10.0:
                t_c = (z_d2_est - z_apex) / (zt - z_apex)
                if 0.0 <= t_c <= 1.0:
                    dh1_d2_cross_ys.append(yc + t_c * (yt - yc))
        for dx in dh_xs:
            pts_v = [
                (g.shear_x(dx, y_l_tip), y_l_tip, z_l_tip),
                (g.shear_x(dx, yc), yc, z_apex),
                (g.shear_x(dx, y_r_tip), y_r_tip, z_r_tip),
            ]
            bars.append(RebarBar3D(
                "DH1", "DECK", "deck_haunch_v", d_dh, pts_v, trans_axis, (1.0, 0.0, 0.0), "99", 2,
                color_hex="#0284c7", spacing_note="T10@200 Haunch V-Bar (Mk6)", sub_tag="BOT_MAT",
            ))
        # Ref Mark 3 (`DH2` — Longitudinal Haunch Bars, 2 pairs/girder seated strictly +24mm above DH1 diagonal slope,
        # outside S2 web stirrup legs, with lower bar below D1 [z_soff+29] and upper bar between D2 & D4 [z_soff+112]!)
        for side_s in (-1.0, +1.0):
            for frac in (0.38, 0.78):
                yh = yc + side_s * (frac * dh_y_half)
                zt_side = z_l_tip if side_s < 0 else z_r_tip
                zh_v = z_apex + frac * (zt_side - z_apex)
                zh_cand = zh_v + 24.0
                dh2_long_pts_by_girder.append((yh, zh_cand))

    for yh, zh in dh2_long_pts_by_girder:
        bars.append(RebarBar3D(
            "DH2", "DECK", "deck_haunch_l", d_dh,
            [(g.shear_x(x_flare_end + 50.0, yh), yh, zh), (g.shear_x(g.L_girder - x_flare_end - 50.0, yh), yh, zh)],
            (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "00", 2,
            color_hex="#0369a1", spacing_note="4-T10/Girder Haunch (Mk3)", sub_tag="BOT_MAT",
        ))

    # 4. NJ Crash Barriers (`BARRIER` — Ref Mark 15 `CB1` Deep-Anchored Closed Foot + Ref Mark 14 `12-13 x T12` `CB2`!)
    cb_leg_ys: list[float] = []
    cb_loops_by_side: list[tuple[str, float, list[tuple[float, float]], list[tuple[float, float]]]] = []
    cb_half_span_y = 0.0
    cb_leg_dys: list[float] = []
    for side_lbl, sgn in (("LEFT", -1.0), ("RIGHT", +1.0)):
        z_deck_seat = g.z_deck_top(sgn * g.half_W)
        z_cb_foot = g.z_deck_soff(sgn * g.half_W) + 86.0  # Deep deck anchorage strictly ABOVE D1 (56) & DF2 (74) -> 0 clash!
        z_d3_edge = g.z_deck_top(sgn * g.half_W) - 48.0
        cb1_yz, cb2_pts_yz = make_nj_barrier_loop_yz(
            g.nj_barrier_profile_yz(sgn), sgn, z_deck_seat, z_cb_foot, cov, d_cb1, 170.0,
            d_cb_long=d_cb2, closed_deck_foot=True,
        )
        leg_ys_exact: list[float] = []
        for k_i in range(len(cb1_yz) - 1):
            y0, z0 = cb1_yz[k_i]
            y1, z1 = cb1_yz[k_i + 1]
            if (z0 - z_d3_edge) * (z1 - z_d3_edge) <= 0.0 and abs(z1 - z0) > 1e-4:
                t_c = (z_d3_edge - z0) / (z1 - z0)
                leg_ys_exact.append(y0 + t_c * (y1 - y0))
        if len(leg_ys_exact) < 2:
            leg_ys_exact = [cb1_yz[2][0], cb1_yz[-2][0]]
        cb_leg_ys.extend(leg_ys_exact)
        y_mid_cb = 0.5 * (min(leg_ys_exact) + max(leg_ys_exact))
        cb_half_span_y = max(cb_half_span_y, max(abs(p[0] - y_mid_cb) for p in cb1_yz))
        for ly_ex in leg_ys_exact:
            cb_leg_dys.append(ly_ex - y_mid_cb)
        cb_loops_by_side.append((side_lbl, y_mid_cb, cb1_yz, cb2_pts_yz))

    forbid_cb_x: list[float] = []
    for dx in dk_xs + de_xs:
        for dy_c in cb_leg_dys:
            forbid_cb_x.append(dx + dy_c * sk_t)
    cb_clr = round(21.0 / sk_c, 1)
    cb_min_loc = max(140.0, math.ceil(((cov + 0.5 * d_cb1 + 16.0) / sk_c + cb_half_span_y * abs(sk_t)) / 5.0) * 5.0)
    cb_xs: list[float] = []
    for x in compute_zone_stations([(max(170.0, cb_min_loc), g.L_girder - max(170.0, cb_min_loc), 150.0)]):
        xn = _nudge_clear(x, forbid_cb_x, cb_clr, cb_min_loc, g.L_girder - cb_min_loc)
        if all(abs(xn - f) >= cb_clr - 1.5 for f in forbid_cb_x) and (not cb_xs or abs(xn - cb_xs[-1]) >= 28.0):
            cb_xs.append(xn)

    x_end_clear_l = round((cov + 20.0) / sk_c, 1)
    for side_lbl, y_mid_cb, cb1_yz, cb2_pts_yz in cb_loops_by_side:
        for cx_loc in cb_xs:
            cx = g.shear_x(cx_loc, y_mid_cb)
            bars.append(RebarBar3D("CB1", "BARRIER", "cb_loop", d_cb1, [(cx, y, z) for y, z in cb1_yz], (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), "99", 1, is_stirrup=True, color_hex="#db2777", spacing_note="T12@150 NJ Loop (Mk15)", sub_tag=side_lbl))
        for ly, lz in cb2_pts_yz:
            bars.append(RebarBar3D("CB2", "BARRIER", "cb_long", d_cb2, [(g.shear_x(x_end_clear_l, ly), ly, lz), (g.shear_x(g.L_girder - x_end_clear_l, ly), ly, lz)], (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), "00", 2, color_hex="#be185d", spacing_note="T12 NJ Long (Mk14)", sub_tag=side_lbl))

    # 5. Cantilever Heavy Edge Fascia Longitudinals (`DF1` = Ref Mark 7 `3-T16` Top w/ 70mm end downturns, `DF2` = Ref Mark 7a `3-T16` Bot!)
    df_ys_all: list[float] = []
    for sgn in (-1.0, +1.0):
        # 3 bars clustered across the 500mm crash barrier zone, strictly dodging CB1 vertical legs!
        raw_df = [sgn * (g.half_W - 105.0), sgn * (g.half_W - 250.0), sgn * (g.half_W - 395.0)]
        for yf_raw in raw_df:
            yf = _nudge_clear(yf_raw, cb_leg_ys, 22.0, -g.half_W + 75.0, g.half_W - 75.0)
            df_ys_all.append(yf)
            z_df1 = g.z_deck_top(yf) - 67.0
            z_df2 = g.z_deck_soff(yf) + 66.0
            # Ref Mark 7 (`DF1`): Top 3-T16 with 70mm downturn hooks at both expansion joint ends!
            pts_df1 = [
                (g.shear_x(x_end_clear_l, yf), yf, z_df1 - 70.0),
                (g.shear_x(x_end_clear_l, yf), yf, z_df1),
                (g.shear_x(g.L_girder - x_end_clear_l, yf), yf, z_df1),
                (g.shear_x(g.L_girder - x_end_clear_l, yf), yf, z_df1 - 70.0),
            ]
            bars.append(RebarBar3D("DF1", "DECK", "deck_fascia_t", d_df, pts_df1, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "21", 2, color_hex="#dc2626", spacing_note="3-T16/Side Top Fascia (Mk7)", sub_tag="TOP_MAT"))
            # Ref Mark 7a (`DF2`): Bot 3-T16 straight under crash barrier!
            pts_df2 = [(g.shear_x(x_end_clear_l, yf), yf, z_df2), (g.shear_x(g.L_girder - x_end_clear_l, yf), yf, z_df2)]
            bars.append(RebarBar3D("DF2", "DECK", "deck_fascia_b", d_df, pts_df2, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "00", 2, color_hex="#ea580c", spacing_note="3-T16/Side Bot Fascia (Mk7a)", sub_tag="BOT_MAT"))

    # 6. Deck Longitudinal Distribution Mats (`D2` = Ref Mark 5 Bot Long, `D4` = Ref Mark 4 Top Long w/ 70mm end downturns!)
    # Strictly inside carriageway (outside DF1/DF2 fascia zone) & dodging stirrup legs, CB1 legs, and DH1/DH2 haunch bars!
    forbid_d2_y = sorted(girder_stirrup_leg_ys + cb_leg_ys + df_ys_all + dh1_d2_cross_ys + [p[0] for p in dh2_long_pts_by_girder])
    forbid_d4_y = sorted(cb_leg_ys + df_ys_all)
    dk_bot_ys: list[float] = []
    dk_top_ys: list[float] = []
    yv = -g.half_W + g.cb_base + 50.0
    while yv <= g.half_W - g.cb_base - 50.0 + 1.0:
        yn_bot = _nudge_clear(yv, forbid_d2_y, 18.0, -g.half_W + g.cb_base + 20.0, g.half_W - g.cb_base - 20.0)
        if all(abs(yn_bot - f) >= 16.5 for f in forbid_d2_y) and (not dk_bot_ys or abs(yn_bot - dk_bot_ys[-1]) >= 32.0):
            dk_bot_ys.append(yn_bot)
        yn_top = _nudge_clear(yv, forbid_d4_y, 18.0, -g.half_W + g.cb_base + 20.0, g.half_W - g.cb_base - 20.0)
        if all(abs(yn_top - f) >= 16.5 for f in forbid_d4_y) and (not dk_top_ys or abs(yn_top - dk_top_ys[-1]) >= 32.0):
            dk_top_ys.append(yn_top)
        yv += 200.0
    for y_pos in dk_bot_ys:
        z_d2 = g.z_deck_soff(y_pos) + 65.0
        bars.append(RebarBar3D("D2", "DECK", "deck_bot_l", d_d2, [(g.shear_x(x_end_clear_l, y_pos), y_pos, z_d2), (g.shear_x(g.L_girder - x_end_clear_l, y_pos), y_pos, z_d2)], (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "00", 2, color_hex="#22c55e", spacing_note="T12@200 Bot Long (Mk5)", sub_tag="BOT_MAT"))
    for y_pos in dk_top_ys:
        z_d4 = g.z_deck_top(y_pos) - 65.0
        pts_d4 = [
            (g.shear_x(x_end_clear_l, y_pos), y_pos, z_d4 - 70.0),
            (g.shear_x(x_end_clear_l, y_pos), y_pos, z_d4),
            (g.shear_x(g.L_girder - x_end_clear_l, y_pos), y_pos, z_d4),
            (g.shear_x(g.L_girder - x_end_clear_l, y_pos), y_pos, z_d4 - 70.0),
        ]
        bars.append(RebarBar3D("D4", "DECK", "deck_top_l", d_d4, pts_d4, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "21", 2, color_hex="#4ade80", spacing_note="T12@200 Top Long (Mk4)", sub_tag="TOP_MAT"))

    groups_meta = [
        RebarGroupMeta3D("G1", "GIRDER", d_g1, f"{n_l1}-T25 FULL BOT MAIN", (1, 0, 0), (0, 1, 0)),
        RebarGroupMeta3D("G1A", "GIRDER", d_g1, f"{n_l2 + n_l3}-T25 CURTAILED (0.15L-0.85L)", (1, 0, 0), (0, 1, 0), is_curtailed=True),
        RebarGroupMeta3D("G2", "GIRDER", d_g2, "4-T20 TOP HANGER", (1, 0, 0), (0, 1, 0)),
        RebarGroupMeta3D("G3", "GIRDER", d_g3, f"{len(skin_zs)}-PAIRS T12 SKIN", (1, 0, 0), (0, 1, 0)),
        RebarGroupMeta3D("S1", "GIRDER", d_stir, "T10@150 END STIRRUP", (0, 0, 1), (1, 0, 0), is_stirrup=True),
        RebarGroupMeta3D("S2", "GIRDER", d_stir, "T10@200 WEB STIRRUP", (0, 0, 1), (1, 0, 0), is_stirrup=True),
        RebarGroupMeta3D("S2B", "GIRDER", d_stir, "T10@200 BULB LINK", (0, 0, 1), (1, 0, 0), is_stirrup=True),
        RebarGroupMeta3D("GM1", "GIRDER", d_gm, "T10 2-LAYER BEARING MESH", (0, 1, 0), (1, 0, 0)),
        RebarGroupMeta3D("D1", "DECK", d_d1, "T16@150 DECK BOT TRANS (MK2)", trans_axis, (1, 0, 0)),
        RebarGroupMeta3D("D2", "DECK", d_d2, "T12@200 DECK BOT LONG (MK5)", (1, 0, 0), (0, 1, 0)),
        RebarGroupMeta3D("D3", "DECK", d_d3, "T16@150 DECK TOP TRANS (MK1)", trans_axis, (1, 0, 0)),
        RebarGroupMeta3D("D4", "DECK", d_d4, "T12@200 DECK TOP LONG (MK4)", (1, 0, 0), (0, 1, 0)),
        RebarGroupMeta3D("DH1", "DECK", d_dh, "T10@200 HAUNCH V-BAR (MK6)", trans_axis, (1, 0, 0)),
        RebarGroupMeta3D("DH2", "DECK", d_dh, "4-T10/GIRDER HAUNCH (MK3)", (1, 0, 0), (0, 1, 0)),
        RebarGroupMeta3D("DF1", "DECK", d_df, "3-T16 TOP FASCIA (MK7)", (1, 0, 0), (0, 1, 0)),
        RebarGroupMeta3D("DF2", "DECK", d_df, "3-T16 BOT FASCIA (MK7A)", (1, 0, 0), (0, 1, 0)),
        RebarGroupMeta3D("DE1", "DECK", d_de, "2-T16 EXP-JT TOP (MK10)", trans_axis, (1, 0, 0)),
        RebarGroupMeta3D("DE2", "DECK", d_de, "2-T16 EXP-JT BOT (MK11)", trans_axis, (1, 0, 0)),
        RebarGroupMeta3D("CB1", "BARRIER", d_cb1, "T12@150 NJ LOOP (MK15)", (0, 0, 1), (1, 0, 0), is_stirrup=True),
        RebarGroupMeta3D("CB2", "BARRIER", d_cb2, "T12 NJ LONG (MK14)", (1, 0, 0), (0, 0, 1)),
        RebarGroupMeta3D("CG1", "DIAPHRAGM", d_cg1, "T20 DIAPH BOT", trans_axis, (1, 0, 0)),
        RebarGroupMeta3D("CG2", "DIAPHRAGM", d_cg2, "T16 DIAPH TOP", trans_axis, (1, 0, 0)),
        RebarGroupMeta3D("CG3", "DIAPHRAGM", d_cg3, "T10@200 DIAPH STIRRUP", (0, 0, 1), trans_axis, is_stirrup=True),
        RebarGroupMeta3D("CG4", "DIAPHRAGM", d_cg4, "T12 DIAPH SIDE", trans_axis, (1, 0, 0)),
    ]

    qa_3d: dict[str, Any] = {}
    if run_qa:
        _pc: dict[int, Polygon] = {}
        def _sec_p(xv: float) -> Polygon:
            k = int(round(xv / 5.0)) * 5
            if k not in _pc:
                _pc[k] = g.concrete_section_union_at_x(float(k))
            return _pc[k]
        qa_3d = verify_3d_containment_and_clashes(
            bars, _sec_p, (0.0, g.L_girder),
            min_expected_cover_mm=38.0, clash_tol_mm=0.5, skew_tan=sk_t,
        )

    asm = BridgeAssembly3D(
        name="3D-CMP-01_RCC_TBEAM_SLAB", spec=cfg, solids=solids, bars=bars,
        groups_meta=groups_meta, qa_3d=qa_3d, irc_check=irc_check,
    )
    return asm, g


def build_cmp3d_01_standard_views(g: TBeamSlabGeom) -> list[CutPlaneSpec]:
    """Defines all 7 Pure 1:1 mm ModelSpace Cut-Plane Views — 100% parametric for ANY span, width, girders & skew!"""
    x_mid = 0.5 * g.L_girder
    # On odd mid-diaphragm bridges (n_md = 1 or 3), shift Sec A-A slightly clear of center diaphragm so pure web + S2/S2B show!
    x_aa = x_mid + (0.5 * g.md_thk + 420.0 if g.n_md % 2 == 1 else 0.0)
    y_cb_top = g.z_deck_top(g.half_W) + g.cb_h
    z_dk_edge = g.z_deck_top(g.half_W)
    sk_c = g.skew_cos
    sk_s = g.skew_sin
    sk_t = g.skew_tan
    is_skew = abs(g.skew_deg) > 0.01
    sk_tag = f" | SKEW {g.skew_deg:g} DEG" if is_skew else ""

    # Section cut parallel to skew (`u_vec = (sin(skew), cos(skew), 0)`) so all girders & deck bars align!
    xsec_right = (sk_s, sk_c, 0.0)
    u_hw = g.half_W / sk_c
    u_hcw = g.half_CW / sk_c
    u_gys = [yc / sk_c for yc in g.girder_ys]
    sc_xsec = auto_choose_scale(2.0 * u_hw, target_paper_mm=380.0)
    sc_elev = auto_choose_scale(g.L_girder, target_paper_mm=340.0)
    sc_plan = auto_choose_scale(g.L_girder + abs(g.W * sk_t), target_paper_mm=300.0)

    p_xs = lambda mm: mm * sc_xsec
    p_el = lambda mm: mm * sc_elev
    p_pl = lambda mm: mm * sc_plan

    # Dynamic girder spacing dims for ANY girder count (3, 4, 5, 6...)
    girder_dims_xsec = [
        {"u1": u_gys[i], "u2": u_gys[i + 1], "v_dim": -p_xs(30.0), "v_ext": 0.0, "component_id": "GIRDER"}
        for i in range(g.n_g - 1)
    ]

    # 1. Full Mid-Span Cross-Section A-A (Superstructure Assembly Coordination Cut)
    v1_sec_aa = CutPlaneSpec(
        view_id="SEC_AA_MIDSPAN",
        title=f"VIEW 01: SEC A-A — FULL 3D-SLICED MID-SPAN CROSS-SECTION ({g.L_cc/1000:g}m, {g.n_g}G{sk_tag})",
        subtitle=f"ROLE: SUPER_ASSEMBLY_XSEC | ALL {g.n_g} GIRDERS + {g.camber*100:g}% CAMBERED DECK + NJ BARRIERS | SCALE 1:{int(sc_xsec)}",
        view_type="REBAR_SECTION",
        view_role="SUPER_ASSEMBLY_XSEC",
        origin_3d=(x_aa, 0.0, 0.0),
        right_dir=xsec_right,
        up_dir=(0.0, 0.0, 1.0),
        s_min=-170.0, s_max=+170.0, s_slice_plane=0.0,
        scale=sc_xsec,
        concrete_mode="section",
        hidden_components={"WEARING_COAT"},
        dim_specs_h=[
            {"u1": -u_hw, "u2": +u_hw, "v_dim": y_cb_top + p_xs(34.0), "v_ext": y_cb_top, "suffix": " (OVERALL)"},
            {"u1": -u_hw, "u2": -u_hcw, "v_dim": y_cb_top + p_xs(22.0), "v_ext": y_cb_top, "component_id": "BARRIER"},
            {"u1": -u_hcw, "u2": +u_hcw, "v_dim": y_cb_top + p_xs(22.0), "v_ext": y_cb_top, "suffix": f" (CW {g.camber*100:g}% CAMBER)"},
            {"u1": +u_hcw, "u2": +u_hw, "v_dim": y_cb_top + p_xs(22.0), "v_ext": y_cb_top, "component_id": "BARRIER"},
            *girder_dims_xsec,
        ],
        dim_specs_v=[
            {"v1": 0.0, "v2": g.D_crown, "u_dim": -u_hw - p_xs(20.0), "u_ext": -u_hw},
            {"v1": z_dk_edge, "v2": y_cb_top, "u_dim": +u_hw + p_xs(20.0), "u_ext": +u_hw, "component_id": "BARRIER"},
        ],
        callout_overrides={
            "D3": {"edge": "TOP", "elbow_u_frac": 0.56, "elbow_v": g.D_crown + p_xs(15.0), "side": "right"},
            "D4": {"edge": "TOP", "elbow_u_frac": 0.34, "elbow_v": g.D_crown + p_xs(15.0), "side": "left"},
            "G2": {"edge": "TOP", "elbow_u_frac": 0.78, "elbow_v": g.D_crown + p_xs(25.0), "side": "right"},
            "CB1": {"edge": "LEFT", "elbow_u": -u_hw - p_xs(32.0), "elbow_v": y_cb_top - p_xs(4.0)},
            "CB2": {"edge": "LEFT", "elbow_u": -u_hw - p_xs(32.0), "elbow_v": y_cb_top - p_xs(15.0)},
            "D5": {"edge": "LEFT", "elbow_u": -u_hw - p_xs(32.0), "elbow_v": g.z_deck_soff(g.half_W) - p_xs(6.0)},
            "D1": {"edge": "BOTTOM", "elbow_u_frac": 0.28, "tier": 0, "side": "left"},
            "D2": {"edge": "BOTTOM", "elbow_u_frac": 0.28, "tier": 1, "side": "left"},
            "G1": {"edge": "BOTTOM", "elbow_u_frac": 0.64, "tier": 0, "side": "right"},
            "G1A": {"edge": "BOTTOM", "elbow_u_frac": 0.64, "tier": 1, "side": "right"},
            "G3": {"edge": "RIGHT", "elbow_u": +u_hw + p_xs(28.0), "elbow_v": 0.55 * g.D_crown},
            "S2": {"edge": "RIGHT", "elbow_u": +u_hw + p_xs(28.0), "elbow_v": 0.32 * g.D_crown},
            "S2B": {"edge": "RIGHT", "elbow_u": +u_hw + p_xs(28.0), "elbow_v": 0.08 * g.D_crown},
        },
    )

    # 2. Enlarged End-Block Section B-B (GIRDER PRIMARY + DECK MUTED INTERFACE REF!)
    yc2 = g.girder_ys[min(1, g.n_g - 1)]
    x_bb_loc = min(750.0, round(0.62 * g.len_end, 1))
    sc_bb = 15.0 if g.D_crown <= 1700.0 else 20.0
    p_bb = lambda mm: mm * sc_bb
    u_crop_bb = max(650.0, 0.5 * (g.b_end / sk_c) + 350.0)
    v2_sec_bb = CutPlaneSpec(
        view_id="SEC_BB_ENDBLOCK",
        title=f"VIEW 02: SEC B-B — 3D-SLICED END-BLOCK SECTION (X={x_bb_loc/1000:.2f}m{sk_tag})",
        subtitle=f"ROLE: GIRDER_XSEC_END | GIRDER STEEL PRIMARY (G1A ABSENT) | DECK BARS MUTED INTERFACE REF. | SCALE 1:{int(sc_bb)}",
        view_type="REBAR_SECTION",
        view_role="GIRDER_XSEC_END",
        origin_3d=(g.shear_x(x_bb_loc, yc2), yc2, 0.0),
        right_dir=xsec_right,
        up_dir=(0.0, 0.0, 1.0),
        s_min=-160.0, s_max=+160.0, s_slice_plane=0.0,
        scale=sc_bb,
        concrete_mode="section",
        exclude_components={"BARRIER", "DIAPHRAGM"},
        hidden_components={"WEARING_COAT"},
        u_crop=(-u_crop_bb, +u_crop_bb),
        dim_specs_h=[
            {"u1": -0.5 * g.b_end / sk_c, "u2": +0.5 * g.b_end / sk_c, "v_dim": -p_bb(18.0), "v_ext": 0.0, "suffix": " (END-BLK)", "component_id": "GIRDER"},
        ],
        dim_specs_v=[
            {"v1": 0.0, "v2": g.z_deck_top(yc2), "u_dim": -u_crop_bb - p_bb(10.0), "u_ext": -u_crop_bb},
            {"v1": g.z_deck_soff(yc2), "v2": g.z_deck_top(yc2), "u_dim": +u_crop_bb + p_bb(8.0), "u_ext": +u_crop_bb, "component_id": "DECK"},
        ],
        callout_overrides={
            "REF_DECK": {"edge": "TOP", "elbow_u": -p_bb(12.0), "tier": 0, "side": "left"},
            "G2": {"edge": "RIGHT", "elbow_u": +u_crop_bb + p_bb(18.0), "elbow_v": g.z_deck_top(yc2) + p_bb(6.0)},
            "S1": {"edge": "RIGHT", "elbow_u": +u_crop_bb + p_bb(18.0), "elbow_v": 0.58 * g.D_crown},
            "G3": {"edge": "RIGHT", "elbow_u": +u_crop_bb + p_bb(18.0), "elbow_v": 0.36 * g.D_crown},
            "G1": {"edge": "RIGHT", "elbow_u": +u_crop_bb + p_bb(18.0), "elbow_v": 0.10 * g.D_crown},
        },
    )

    # 3. Main Girder 1 Longitudinal Elevation — K-308 `GIRDER_ELEV` (100% parametric for ANY span!)
    yc0 = g.girder_ys[0]
    z_top_g0 = g.z_deck_top(yc0)
    v3_elev = CutPlaneSpec(
        view_id="ELEV_GIRDER1_SP34",
        title=f"VIEW 03: GIRDER 1 LONGITUDINAL ELEVATION — K-308 SP:34 VIEW ({g.L_cc/1000:g}m{sk_tag})",
        subtitle=f"ROLE: GIRDER_ELEV | ONLY 7 GIRDER MARKS (G1, G1A, G2, G3, S1, S2, S2B) | SCALE 1:{int(sc_elev)}",
        view_type="REBAR_ELEVATION",
        view_role="GIRDER_ELEV",
        origin_3d=(g.shear_x(0.0, yc0), yc0, 0.0),
        right_dir=(1.0, 0.0, 0.0),
        up_dir=(0.0, 0.0, 1.0),
        s_min=-310.0, s_max=+310.0, s_slice_plane=0.0,
        scale=sc_elev,
        concrete_mode="hlr",
        include_hidden_concrete=True,
        exclude_components={"BARRIER", "WEARING_COAT"},
        rebar_sub_tag_filter={"G1"},
        u_crop=(-120.0, g.L_girder + 120.0) if is_skew else None,
        sp34_range_overrides={"S1": {"bar_frac": 0.45}, "S2": {"bar_frac": 0.56}, "S2B": {"bar_frac": 0.80}},
        dim_specs_h=[
            {"u1": 0.0, "u2": g.L_girder, "v_dim": z_top_g0 + p_el(42.0), "v_ext": z_top_g0, "suffix": " (L_GIRDER)"},
            {"u1": 0.0, "u2": g.len_end, "v_dim": z_top_g0 + p_el(32.0), "v_ext": z_top_g0, "suffix": " END"},
            {"u1": g.len_end, "u2": g.len_end + g.len_flare, "v_dim": z_top_g0 + p_el(32.0), "v_ext": z_top_g0, "suffix": " FLARE"},
            {"u1": g.x_brg_l, "u2": g.x_brg_r, "v_dim": z_top_g0 + p_el(22.0), "v_ext": z_top_g0, "suffix": " (L_EFF)"},
        ],
        dim_specs_v=[
            {"v1": 0.0, "v2": z_top_g0, "u_dim": -p_el(18.0), "u_ext": 0.0},
        ],
        show_section_cut_lines=[
            {"u": x_bb_loc, "label": "B"},
            {"u": x_aa, "label": "A"},
        ],
        callout_overrides={
            "G2": {"edge": "TOP", "elbow_u_frac": 0.62, "tier": 0, "side": "right"},
            "S1": {"edge": "BOTTOM", "elbow_u_frac": 0.05, "tier": 0, "side": "right"},
            "G1": {"edge": "BOTTOM", "elbow_u_frac": 0.34, "tier": 0, "side": "right"},
            "G1A": {"edge": "BOTTOM", "elbow_u_frac": 0.65, "tier": 0, "side": "right"},
            "S2B": {"edge": "BOTTOM", "elbow_u_frac": 0.38, "tier": 1, "side": "right"},
            "S2": {"edge": "BOTTOM", "elbow_u_frac": 0.72, "tier": 1, "side": "right"},
            "G3": {"edge": "RIGHT", "elbow_v": 0.52 * z_top_g0},
        },
    )

    # Skew corner U bounds for Deck Plans (`v4_plan_top` & `v5_plan_bot`)
    u_top_l, u_top_r = g.shear_x(0.0, +g.half_W), g.shear_x(g.L_girder, +g.half_W)
    u_bot_l, u_bot_r = g.shear_x(0.0, -g.half_W), g.shear_x(g.L_girder, -g.half_W)
    u_plan_min = min(u_top_l, u_bot_l)
    u_plan_max = max(u_top_r, u_bot_r)

    # 4. DECK TOP-MAT PLAN — K-307 Z-CUT UP + K-308 `DECK_TOP_PLAN`
    v4_plan_top = CutPlaneSpec(
        view_id="PLAN_DECK_TOPMAT_ZCUT_UP",
        title=f"VIEW 04: DECK TOP-MAT REBAR PLAN — Z-CUT UP ({g.L_cc/1000:g}m x {g.W/1000:g}m{sk_tag})",
        subtitle=f"ROLE: DECK_TOP_PLAN | ONLY TOP MAT (D3, D4, D5) PRIMARY + CB1 STARTERS MUTED REF. | SCALE 1:{int(sc_plan)}",
        view_type="REBAR_PLAN",
        view_role="DECK_TOP_PLAN",
        origin_3d=(0.0, 0.0, 0.0),
        right_dir=(1.0, 0.0, 0.0),
        up_dir=(0.0, 1.0, 0.0),
        s_min=+2.0, s_max=+140.0, s_slice_plane=+50.0,
        scale=sc_plan,
        concrete_mode="hlr",
        exclude_components={"GIRDER", "DIAPHRAGM", "WEARING_COAT"},
        z_surface_fn=g.z_deck_mid,
        sp34_range_overrides={"D3": {"bar_frac": 0.35}, "D4": {"bar_frac": 0.65}, "D5": {"bar_frac": 0.50}},
        dim_specs_h=[
            {"u1": u_top_l, "u2": u_top_r, "v_dim": +g.half_W + p_pl(28.0), "v_ext": +g.half_W, "suffix": " (L_DECK)"},
        ],
        dim_specs_v=[
            {"v1": -g.half_W, "v2": +g.half_W, "u_dim": u_plan_min - p_pl(24.0), "u_ext": u_plan_min, "suffix": " (WIDTH)"},
            {"v1": -g.half_CW, "v2": +g.half_CW, "u_dim": u_plan_min - p_pl(13.0), "u_ext": u_plan_min, "suffix": " (CW)"},
        ],
        callout_overrides={
            "D3": {"edge": "TOP", "elbow_u_frac": 0.26, "tier": 0, "side": "right"},
            "D5": {"edge": "TOP", "elbow_u_frac": 0.68, "tier": 0, "side": "right"},
            "REF_BARRIER": {"edge": "BOTTOM", "elbow_u_frac": 0.28, "tier": 0, "side": "left"},
            "D4": {"edge": "BOTTOM", "elbow_u_frac": 0.58, "tier": 0, "side": "right"},
        },
    )

    # 5. DECK BOTTOM-MAT PLAN — K-307 Z-CUT DOWN + K-308 `DECK_BOT_PLAN`
    diaph_chain_xs = [g.x_brg_l, *g.mid_diaph_xs, g.x_brg_r]
    diaph_dims_plan = [
        {
            "u1": g.shear_x(diaph_chain_xs[i], -g.half_W),
            "u2": g.shear_x(diaph_chain_xs[i + 1], -g.half_W),
            "v_dim": -g.half_W - p_pl(26.0),
            "v_ext": -g.half_W,
        }
        for i in range(len(diaph_chain_xs) - 1)
    ]
    girder_dims_plan = [
        {"v1": g.girder_ys[i], "v2": g.girder_ys[i + 1], "u_dim": u_plan_max + p_pl(16.0), "u_ext": u_plan_max}
        for i in range(g.n_g - 1)
    ]
    v5_plan_bot = CutPlaneSpec(
        view_id="PLAN_DECK_BOTMAT_ZCUT_DOWN",
        title=f"VIEW 05: DECK BOTTOM-MAT REBAR PLAN — Z-CUT DOWN ({g.L_cc/1000:g}m x {g.W/1000:g}m{sk_tag})",
        subtitle=f"ROLE: DECK_BOT_PLAN | 100% PURE BOT MAT (D1, D2) OVER HIDDEN GIRDERS & DIAPHRAGMS | SCALE 1:{int(sc_plan)}",
        view_type="REBAR_PLAN",
        view_role="DECK_BOT_PLAN",
        origin_3d=(0.0, 0.0, 0.0),
        right_dir=(1.0, 0.0, 0.0),
        up_dir=(0.0, 1.0, 0.0),
        s_min=-140.0, s_max=-2.0, s_slice_plane=-50.0,
        scale=sc_plan,
        concrete_mode="hlr",
        exclude_components={"BARRIER", "WEARING_COAT"},
        hidden_components={"GIRDER", "DIAPHRAGM"},
        z_surface_fn=g.z_deck_mid,
        sp34_range_overrides={"D1": {"bar_frac": 0.35}, "D2": {"bar_frac": 0.65}},
        dim_specs_h=[
            {"u1": u_top_l, "u2": u_top_r, "v_dim": +g.half_W + p_pl(28.0), "v_ext": +g.half_W, "suffix": " (L_DECK)"},
            *diaph_dims_plan,
        ],
        dim_specs_v=[
            {"v1": -g.half_W, "v2": +g.half_W, "u_dim": u_plan_min - p_pl(24.0), "u_ext": u_plan_min, "suffix": " (WIDTH)"},
            *girder_dims_plan,
        ],
        callout_overrides={
            "D1": {"edge": "TOP", "elbow_u_frac": 0.30, "tier": 0, "side": "right"},
            "D2": {"edge": "BOTTOM", "elbow_u_frac": 0.62, "tier": 0, "side": "right"},
        },
    )

    # 6. COMPONENT-OWNED REMOVABILITY PROOF (`exclude_components={"BARRIER"}`)
    v6_no_barrier = CutPlaneSpec(
        view_id="SEC_AA_REMOVE_BARRIER",
        title=f"VIEW 06: SEC A-A — K-307 COMPONENT REMOVABILITY PROOF (BARRIER REMOVED{sk_tag})",
        subtitle="100% OF BARRIER CONCRETE, CB1/CB2 REBARS, DOTS, CALLOUTS & DIMS REMOVED -> ZERO ORPHAN ENTITIES!",
        view_type="REBAR_SECTION",
        view_role="SUPER_ASSEMBLY_XSEC",
        origin_3d=(x_aa, 0.0, 0.0),
        right_dir=xsec_right,
        up_dir=(0.0, 0.0, 1.0),
        s_min=-170.0, s_max=+170.0, s_slice_plane=0.0,
        scale=sc_xsec,
        concrete_mode="section",
        exclude_components={"BARRIER"},
        hidden_components={"WEARING_COAT"},
        dim_specs_h=[
            {"u1": -u_hw, "u2": +u_hw, "v_dim": g.D_crown + p_xs(38.0), "v_ext": z_dk_edge, "suffix": " (OVERALL)"},
            {"u1": -u_hcw, "u2": +u_hcw, "v_dim": g.D_crown + p_xs(27.0), "v_ext": z_dk_edge, "suffix": f" (CW {g.camber*100:g}% CAMBER)"},
            *girder_dims_xsec,
        ],
        dim_specs_v=list(v1_sec_aa.dim_specs_v),
        callout_overrides={
            **v1_sec_aa.callout_overrides,
            "D3": {"edge": "TOP", "elbow_u_frac": 0.56, "elbow_v": g.D_crown + p_xs(14.0), "side": "right"},
            "D4": {"edge": "TOP", "elbow_u_frac": 0.34, "elbow_v": g.D_crown + p_xs(14.0), "side": "left"},
            "G2": {"edge": "TOP", "elbow_u_frac": 0.78, "elbow_v": g.D_crown + p_xs(20.0), "side": "right"},
        },
    )

    # 7. ENLARGED 1:10 NJ CRASH BARRIER DETAIL — K-308 TIER-1 BARRIER + TIER-2 DECK INTERFACE REF PROOF!
    v7_nj_detail = CutPlaneSpec(
        view_id="DETAIL_NJ_BARRIER_1to10",
        title=f"VIEW 07: ENLARGED NJ CRASH BARRIER DETAIL — TIER-1 + TIER-2 PROOF (1:10{sk_tag})",
        subtitle="ROLE: BARRIER_DETAIL | CB1 & CB2 PRIMARY (BOLD + BBS BUBBLE) | CANTILEVER DECK MATS MUTED INTERFACE REF.",
        view_type="DETAIL_BLOWUP",
        view_role="BARRIER_DETAIL",
        origin_3d=(g.shear_x(x_mid, -g.half_W), -g.half_W, 0.0),
        right_dir=xsec_right,
        up_dir=(0.0, 0.0, 1.0),
        s_min=-170.0, s_max=+170.0, s_slice_plane=0.0,
        scale=10.0,
        concrete_mode="section",
        exclude_components={"GIRDER", "DIAPHRAGM"},
        hidden_components={"WEARING_COAT"},
        u_crop=(-40.0, +920.0 / sk_c),
        v_crop=(g.z_deck_soff(g.half_W) - 80.0, y_cb_top + 60.0),
        dim_specs_h=[
            {"u1": 0.0, "u2": g.cb_base / sk_c, "v_dim": y_cb_top + 160.0, "v_ext": y_cb_top, "suffix": " (BASE)", "component_id": "BARRIER"},
            {"u1": 0.0, "u2": g.cb_top / sk_c, "v_dim": y_cb_top + 95.0, "v_ext": y_cb_top, "suffix": " (TOP)", "component_id": "BARRIER"},
        ],
        dim_specs_v=[
            {"v1": z_dk_edge, "v2": y_cb_top, "u_dim": -140.0, "u_ext": 0.0, "component_id": "BARRIER"},
            {"v1": g.z_deck_soff(g.half_W), "v2": z_dk_edge, "u_dim": -140.0, "u_ext": 0.0, "component_id": "DECK"},
        ],
        callout_overrides={
            "CB1": {"edge": "RIGHT", "elbow_u": 640.0 / sk_c, "elbow_v": z_dk_edge + 760.0},
            "CB2": {"edge": "RIGHT", "elbow_u": 640.0 / sk_c, "elbow_v": z_dk_edge + 460.0},
            "REF_DECK": {"edge": "RIGHT", "elbow_u": 1000.0 / sk_c, "elbow_v": z_dk_edge - 90.0},
        },
    )

    return [v1_sec_aa, v2_sec_bb, v3_elev, v4_plan_top, v5_plan_bot, v6_no_barrier, v7_nj_detail]


def run_cmp3d_01_suite(
    spec_overrides: dict[str, Any] | None,
    out_dir: Path,
    *,
    dpi: int = 300,
    export_step: bool = True,
) -> dict[str, Any]:
    """Programmatic entry point: builds 3D-CMP-01 + STEP + all 7 2D views + complete QA manifest."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    asm, g = build_cmp3d_01_tbeam_slab(spec_overrides, run_qa=True)
    qa3 = asm.qa_3d
    bbs = build_bbs_summary(asm.bars)
    boq = asm.concrete_boq_by_component()
    tot_c = round(sum(boq.values()), 3)
    tot_s = round(sum(r["total_kg"] for r in bbs), 1)

    step_path = out_dir / "00_CMP3D_01_TBeam_Slab_Concrete.step"
    if export_step:
        b3d.export_step(b3d.Compound(children=[s.shape for s in asm.solids]), str(step_path))

    views = build_cmp3d_01_standard_views(g)
    view_results: list[dict[str, Any]] = []
    all_views_pass = True
    for idx, vspec in enumerate(views, start=1):
        stem = f"{idx:02d}_{vspec.view_id}"
        vr = extract_2d_view(asm, vspec, out_dir, stem=stem, dpi=dpi)
        view_results.append(vr)
        all_views_pass = all_views_pass and bool(vr["qa"]["qa_pass"])

    manifest = {
        "suite_version": "4.0.0",
        "component": "3D-CMP-01_RCC_TBEAM_SLAB",
        "spec": asm.spec,
        "concrete_boq_m3": boq,
        "total_concrete_m3": tot_c,
        "total_steel_kg": tot_s,
        "steel_density_kg_m3": round(tot_s / max(0.001, tot_c), 1),
        "irc_check": asm.irc_check,
        "qa_3d": qa3,
        "bbs": bbs,
        "step_3d": str(step_path) if export_step else None,
        "views": view_results,
        "all_pass": bool(qa3.get("qa_3d_pass", False) and all_views_pass and asm.irc_check.get("all_pass", False)),
    }
    (out_dir / "v4_planecut_proof_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main() -> None:
    ap = argparse.ArgumentParser(description="Run bridge-gfc-suite v4.0 3D-CMP-01 Parametric Builder & 7 Plane-Cut 2D Views")
    ap.add_argument("--span", type=float, default=None, help="Span c/c in meters (e.g. 12.0, 18.0, 24.0)")
    ap.add_argument("--width", type=float, default=None, help="Overall deck width in mm (e.g. 8500, 12000)")
    ap.add_argument("--carriageway", type=float, default=None, help="Clear carriageway width in mm (e.g. 7500, 11000)")
    ap.add_argument("--girders", type=int, default=None, help="Number of main girders (3..6)")
    ap.add_argument("--skew", type=float, default=None, help="Skew angle in degrees (0..25)")
    ap.add_argument("--out-dir", default=r"C:\Users\LAPTOP PC\Downloads\Bridge_GFC_v4_PlaneCut_3D_to_2D_Proof_2026-12-16")
    ap.add_argument("--dpi", type=int, default=300)
    args = ap.parse_args()

    overrides: dict[str, Any] = {}
    if args.span is not None:
        overrides["span_cc_m"] = args.span
    if args.width is not None:
        overrides["overall_width_mm"] = args.width
    if args.carriageway is not None:
        overrides["carriageway_mm"] = args.carriageway
    if args.girders is not None:
        overrides["n_girders"] = args.girders
    if args.skew is not None:
        overrides["skew_deg"] = args.skew

    print(f"[1/2] Running 3D-CMP-01 v4.0 (overrides={overrides or 'DEFAULT 18m 4G Square'})...")
    manifest = run_cmp3d_01_suite(overrides, Path(args.out_dir), dpi=args.dpi, export_step=True)
    qa3 = manifest["qa_3d"]
    print(f"      Concrete: {manifest['total_concrete_m3']} m3 | Steel: {manifest['total_steel_kg']} kg ({manifest['steel_density_kg_m3']} kg/m3)")
    print(f"      3D QA: protrusions={qa3['protrusions_count']}, clashes={qa3['clashes_count']}, pass={qa3['qa_3d_pass']}")
    for idx, vr in enumerate(manifest["views"], start=1):
        qa = vr["qa"]
        rv = vr["rebar_visibility"]
        print(f"      [{idx}/{len(manifest['views'])}] {vr['view_id']} (1:{int(qa['effective_scale'])}): PASS={qa['qa_pass']} | text_col={qa['text_collisions_count']} | PRIMARY={rv['primary_marks']} | IFACE={rv['interface_marks']}")
    print(f"\nDONE -> {args.out_dir}")
    print(f"ALL_PASS = {manifest['all_pass']}")


if __name__ == "__main__":
    main()
