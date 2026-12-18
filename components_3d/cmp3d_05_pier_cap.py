# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`components_3d/cmp3d_05_pier_cap.py`)
Standard 3D Component Template `3D-CMP-05` (HD Reference-Verified per `K-309` — Ref: `04_Composite_Steel/SH10 & SH11`):
  RCC Pier Shaft (`circular_columns` 1..4 cols OR `wall_cutwater` semi-circular cutwater wall)
  + Tapered RCC Pier Cap (6-Leg Closed Tapered Stirrups, Cantilever Top U-Bars, Bottom Flared Bars, Side Lacing)
  + Twin Bearing Pedestals (Serpentine Mesh + Starter Loops) + Level-2 IRC:112 `0 DEFICIT` + `0` Clash 3D QA!

Global/Local Coordinate Frame (1:1 mm):
  - `X`: Bridge Longitudinal (`[-cap_w/2, +cap_w/2]`)
  - `Y`: Bridge Transverse (`[-cap_l/2, +cap_l/2]`)
  - `Z`: Elevation from Footing/Pile-Cap Top (`0` = shaft base, `H_shaft` = cap soffit, `H_shaft+H_cap` = bearing seat)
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
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakePrism
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt, gp_Vec
from shapely.geometry import Point, Polygon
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
    fillet_polygon_2d,
    make_single_poly_rect_stirrup_135,
    mandrel_bend_radius,
    verify_3d_containment_and_clashes,
)
from core_3d.view_extractor_2d import CutPlaneSpec, auto_choose_scale, extract_2d_view


DEFAULT_CMP3D_05_SPEC: dict[str, Any] = {
    "project_name": "AAKLAN BRIDGE CIM v4.0 - 3D-CMP-05 PIER & TAPERED PIER CAP",
    "pier_type": "circular_columns",    # "circular_columns" | "wall_cutwater"
    "n_cols": 2,                        # Used when pier_type == "circular_columns"
    "col_dia_mm": 1200.0,               # Circular col dia OR wall pier thickness
    "wall_straight_len_mm": 7800.0,     # Straight length between cutwater centers (wall_cutwater)
    "shaft_height_mm": 6200.0,
    "cap_width_long_mm": 2200.0,        # Longitudinal width (X)
    "cap_length_trans_mm": 11500.0,     # Transverse length (Y)
    "cap_height_mm": 1350.0,            # Total pier cap depth at shaft
    "cap_nose_height_mm": 550.0,        # Vertical edge depth at cap tips (tapered soffit below!)
    "n_girders": 4,
    "girder_spacing_mm": 2800.0,
    "brg_twin_offset_mm": 525.0,        # ±X offset of twin bearing lines on pier cap
    "ped_w_x_mm": 750.0,
    "ped_l_y_mm": 850.0,
    "ped_h_mm": 250.0,
    "clear_cover_mm": 50.0,             # IRC:112 Severe Substructure exposure = 50 mm
    "design_cap_Mu_kNm": 2400.0,
    "design_cap_Vu_kN": 1850.0,
    "design_shaft_Ast_req_mm2": 11500.0,
}


def _extrude_xz(pts_xz: list[tuple[float, float]], y0: float, y1: float) -> b3d.Shape:
    poly = BRepBuilderAPI_MakePolygon()
    for x, z in pts_xz:
        poly.Add(gp_Pnt(float(x), float(y0), float(z)))
    poly.Close()
    face = BRepBuilderAPI_MakeFace(poly.Wire(), True).Face()
    return b3d.Shape.cast(BRepPrimAPI_MakePrism(face, gp_Vec(0.0, float(y1 - y0), 0.0)).Shape())


def _extrude_xy(pts_xy: list[tuple[float, float]], z0: float, z1: float) -> b3d.Shape:
    poly = BRepBuilderAPI_MakePolygon()
    for x, y in pts_xy:
        poly.Add(gp_Pnt(float(x), float(y), float(z0)))
    poly.Close()
    face = BRepBuilderAPI_MakeFace(poly.Wire(), True).Face()
    return b3d.Shape.cast(BRepPrimAPI_MakePrism(face, gp_Vec(0.0, 0.0, float(z1 - z0))).Shape())


def _make_cyl_z(cx: float, cy: float, z0: float, z1: float, dia: float) -> b3d.Shape:
    ax = gp_Ax2(gp_Pnt(float(cx), float(cy), float(z0)), gp_Dir(0.0, 0.0, 1.0))
    return b3d.Shape.cast(BRepPrimAPI_MakeCylinder(ax, float(0.5 * dia), float(z1 - z0)).Shape())


def _make_circ_hoop_xy(cx: float, cy: float, r: float, dia_mm: int, n_segs: int = 36, hook_ang_rad: float = 0.0) -> list[tuple[float, float]]:
    """Closed circular seismic hoop with parallel 135-deg inward hooks (`P-GLB-02`) rotated to `hook_ang_rad`."""
    hl = min(max(10.0 * dia_mm, 85.0), 0.25 * r)
    pts: list[tuple[float, float]] = []
    p_h = (cx + r * math.cos(hook_ang_rad), cy + r * math.sin(hook_ang_rad))
    a1 = hook_ang_rad + math.radians(135.0)
    pts.append((p_h[0] + hl * math.cos(a1), p_h[1] + hl * math.sin(a1)))
    for k in range(n_segs + 1):
        a = hook_ang_rad + 2.0 * math.pi * k / n_segs
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    a2 = hook_ang_rad - math.radians(135.0)
    pts.append((p_h[0] + hl * math.cos(a2), p_h[1] + hl * math.sin(a2)))
    return pts


def _make_stadium_poly_xy(half_w: float, half_straight: float, n_arc: int = 12) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    # Top semicircle (+Y)
    for k in range(n_arc + 1):
        a = math.pi * k / n_arc
        pts.append((half_w * math.cos(a), +half_straight + half_w * math.sin(a)))
    # Bottom semicircle (-Y)
    for k in range(n_arc + 1):
        a = math.pi + math.pi * k / n_arc
        pts.append((half_w * math.cos(a), -half_straight + half_w * math.sin(a)))
    return pts


def _nudge_1d(val: float, forbidden: list[float], min_gap: float, lo: float, hi: float) -> float:
    for d in (0.0, 18.0, -18.0, 32.0, -32.0, 48.0, -48.0, 64.0, -64.0):
        c = val + d
        if lo <= c <= hi and all(abs(c - f) >= min_gap for f in forbidden):
            return c
    return val


class PierCapGeom:
    def __init__(self, spec: dict[str, Any]) -> None:
        self.spec = spec
        self.pier_type = str(spec.get("pier_type", "circular_columns")).lower()
        self.n_cols = max(1, int(spec.get("n_cols", 2)))
        self.col_dia = float(spec["col_dia_mm"])
        self.wall_straight = float(spec["wall_straight_len_mm"])
        self.H_shaft = float(spec["shaft_height_mm"])
        self.cap_w = float(spec["cap_width_long_mm"])
        self.cap_l = float(spec["cap_length_trans_mm"])
        self.H_cap = float(spec["cap_height_mm"])
        self.H_nose = min(self.H_cap - 150.0, float(spec["cap_nose_height_mm"]))
        self.n_g = max(2, int(spec["n_girders"]))
        self.sp_g = float(spec["girder_spacing_mm"])
        self.girder_ys = [(-0.5 * (self.n_g - 1) + i) * self.sp_g for i in range(self.n_g)]
        self.e_brg = float(spec["brg_twin_offset_mm"])
        self.ped_wx = float(spec["ped_w_x_mm"])
        self.ped_ly = float(spec["ped_l_y_mm"])
        self.ped_h = float(spec["ped_h_mm"])
        self.cov = float(spec["clear_cover_mm"])

        self.z_cap_bot = self.H_shaft
        self.z_cap_top = self.H_shaft + self.H_cap
        self.z_ped_top = self.z_cap_top + self.ped_h
        self.z_nose_bot = self.z_cap_top - self.H_nose

        if self.pier_type == "circular_columns":
            if self.n_cols == 1:
                self.col_ys = [0.0]
            else:
                col_sp = min((self.cap_l - self.col_dia - 1800.0) / (self.n_cols - 1), max(self.col_dia * 2.5, 4200.0))
                col_sp = max(self.col_dia * 2.0, col_sp)
                self.col_ys = [(-0.5 * (self.n_cols - 1) + i) * col_sp for i in range(self.n_cols)]
        else:
            self.col_ys = [0.0]

    def cap_profile_xz(self) -> list[tuple[float, float]]:
        hw_sh = 0.5 * self.col_dia + 40.0
        hw_cap = 0.5 * self.cap_w
        return [
            (-hw_sh, self.z_cap_bot),
            (+hw_sh, self.z_cap_bot),
            (+hw_cap, self.z_nose_bot),
            (+hw_cap, self.z_cap_top),
            (-hw_cap, self.z_cap_top),
            (-hw_cap, self.z_nose_bot),
        ]

    def z_cap_soffit_at_x(self, x: float) -> float:
        hw_sh = 0.5 * self.col_dia + 40.0
        hw_cap = 0.5 * self.cap_w
        ax = abs(float(x))
        if ax <= hw_sh:
            return self.z_cap_bot
        if ax >= hw_cap:
            return self.z_nose_bot
        t = (ax - hw_sh) / max(1.0, hw_cap - hw_sh)
        return self.z_cap_bot + t * (self.z_nose_bot - self.z_cap_bot)

    def concrete_section_xy_at_z(self, z: float) -> Polygon:
        """Exact horizontal `(X, Y)` cross-section polygon at elevation `z` for 3D containment QA!"""
        polys: list[Polygon] = []
        if 0.0 <= z <= self.z_cap_bot + 1.0:
            if self.pier_type == "circular_columns":
                for cy in self.col_ys:
                    polys.append(Point(0.0, cy).buffer(0.5 * self.col_dia, resolution=24))
            else:
                polys.append(Polygon(_make_stadium_poly_xy(0.5 * self.col_dia, 0.5 * self.wall_straight, n_arc=16)))
        if self.z_cap_bot - 1.0 <= z <= self.z_cap_top + 1.0:
            # Cap X half-width at elevation z
            hw_sh = 0.5 * self.col_dia + 40.0
            hw_cap = 0.5 * self.cap_w
            if z >= self.z_nose_bot:
                hx = hw_cap
            else:
                t = max(0.0, min(1.0, (z - self.z_cap_bot) / max(1.0, self.z_nose_bot - self.z_cap_bot)))
                hx = hw_sh + t * (hw_cap - hw_sh)
            hy = 0.5 * self.cap_l
            polys.append(Polygon([(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]))
        if self.z_cap_top - 1.0 <= z <= self.z_ped_top + 1.0:
            for sx in (-self.e_brg, +self.e_brg):
                for gy in self.girder_ys:
                    polys.append(Polygon([
                        (sx - 0.5 * self.ped_wx, gy - 0.5 * self.ped_ly),
                        (sx + 0.5 * self.ped_wx, gy - 0.5 * self.ped_ly),
                        (sx + 0.5 * self.ped_wx, gy + 0.5 * self.ped_ly),
                        (sx - 0.5 * self.ped_wx, gy + 0.5 * self.ped_ly),
                    ]))
        if not polys:
            return Polygon()
        u = unary_union([p.buffer(0.1) for p in polys]).buffer(-0.1)
        return u


def _verify_vertical_3d_containment_and_clashes(
    bars: list[RebarBar3D],
    g: PierCapGeom,
    min_expected_cover_mm: float = 46.0,
) -> dict[str, Any]:
    """Exact 3D containment (using Z-slice horizontal polygons!) + full 3D segment-to-segment `cKDTree` clash check."""
    # Reuse the exact cKDTree clash detector by passing a permissive dummy section & doing true Z-slice containment here!
    import numpy as np
    from scipy.spatial import cKDTree
    from core_3d.rebar_engine_3d import _seg_seg_dist_3d

    z_cache: dict[int, Any] = {}

    def _poly_z(zv: float) -> Any:
        k = int(round(zv / 5.0)) * 5
        if k not in z_cache:
            z_cache[k] = g.concrete_section_xy_at_z(float(k))
        return z_cache[k]

    protrusions: list[dict[str, Any]] = []
    min_cov: dict[str, float] = {}
    for b in bars:
        rad = 0.5 * b.dia_mm
        pts = b.pts_3d
        spts = list(pts)
        for i in range(len(pts) - 1):
            p0, p1 = pts[i], pts[i + 1]
            L = math.sqrt((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2 + (p1[2] - p0[2]) ** 2)
            ns = max(1, int(L // 400.0))
            for k in range(1, ns):
                t = k / ns
                spts.append((p0[0] + t * (p1[0] - p0[0]), p0[1] + t * (p1[1] - p0[1]), p0[2] + t * (p1[2] - p0[2])))
        for x, y, z in spts:
            cz = min(z - 0.0, g.z_ped_top - z) - rad
            poly = _poly_z(z)
            pt = Point(x, y)
            if poly.is_empty:
                cxy = -100.0
            elif poly.contains(pt):
                cxy = poly.boundary.distance(pt) - rad
            else:
                cxy = -poly.boundary.distance(pt) - rad
            eff = min(cz, cxy)
            if eff < min_cov.get(b.mark, 1e9):
                min_cov[b.mark] = round(eff, 2)
            if eff < 0.0 and len(protrusions) < 20:
                protrusions.append({"mark": b.mark, "component": b.component_id, "pt": (round(x, 1), round(y, 1), round(z, 1)), "clear_mm": round(eff, 2)})

    # Full 3D cKDTree segment-to-segment clash check
    seg_p1, seg_p2, seg_mid, seg_hl, seg_bi, seg_mk, seg_d = [], [], [], [], [], [], []
    for bi, b in enumerate(bars):
        pts = b.pts_3d
        for i in range(len(pts) - 1):
            a, c = np.array(pts[i], dtype=np.float64), np.array(pts[i + 1], dtype=np.float64)
            L = float(np.linalg.norm(c - a))
            if L < 1e-3:
                continue
            n_ch = max(1, int(math.ceil(L / 350.0)))
            for k in range(n_ch):
                p1, p2 = a + (c - a) * (k / n_ch), a + (c - a) * ((k + 1) / n_ch)
                seg_p1.append(p1); seg_p2.append(p2); seg_mid.append(0.5 * (p1 + p2))
                seg_hl.append(0.5 * float(np.linalg.norm(p2 - p1)))
                seg_bi.append(bi); seg_mk.append(b.mark); seg_d.append(float(b.dia_mm))

    clashes: list[dict[str, Any]] = []
    if seg_mid:
        mids = np.vstack(seg_mid)
        tree = cKDTree(mids)
        pairs = tree.query_pairs(r=2.0 * max(seg_hl) + max(seg_d) + 5.0, output_type="ndarray")
        for ia, ib in pairs:
            ia, ib = int(ia), int(ib)
            if seg_bi[ia] == seg_bi[ib]:
                continue
            req = 0.5 * (seg_d[ia] + seg_d[ib]) - 0.5
            if float(np.linalg.norm(mids[ia] - mids[ib])) > (seg_hl[ia] + seg_hl[ib] + req):
                continue
            d3 = _seg_seg_dist_3d(seg_p1[ia], seg_p2[ia], seg_p1[ib], seg_p2[ib])
            if d3 < req:
                clashes.append({"bar_a": seg_mk[ia], "bar_b": seg_mk[ib], "penetration_mm": round(0.5 * (seg_d[ia] + seg_d[ib]) - d3, 2), "loc_mm": [round(float(v), 1) for v in (0.5 * (mids[ia] + mids[ib]))]})

    by_pair: dict[str, int] = {}
    for cl in clashes:
        pk = " <-> ".join(sorted([cl["bar_a"], cl["bar_b"]]))
        by_pair[pk] = by_pair.get(pk, 0) + 1

    return {
        "total_bars_checked": len(bars),
        "total_segments_checked": len(seg_p1),
        "protrusions_count": len(protrusions),
        "protrusions_sample": protrusions[:10],
        "clashes_count": len(clashes),
        "clashes_by_pair": by_pair,
        "clashes_sample": clashes[:15],
        "min_cover_by_mark_mm": min_cov,
        "low_cover_warnings": {k: v for k, v in min_cov.items() if v < min_expected_cover_mm - 3.0},
        "qa_3d_pass": (len(protrusions) == 0 and len(clashes) == 0),
    }


def build_cmp3d_05_pier_cap(spec: dict[str, Any] | None = None, *, run_qa: bool = True) -> tuple[BridgeAssembly3D, PierCapGeom]:
    """Builds HD-Reference-Verified `3D-CMP-05` Pier + Tapered Cap + Twin Pedestals with 0-Clash 3D Rebar!"""
    cfg = dict(DEFAULT_CMP3D_05_SPEC)
    if spec:
        cfg.update(spec)
    g = PierCapGeom(cfg)

    # 1. OpenCASCADE 3D Concrete Solids
    solids: list[ConcreteSolid3D] = [
        ConcreteSolid3D("Pier_Cap_Tapered_M35", "PIER_CAP", _extrude_xz(g.cap_profile_xz(), -0.5 * g.cap_l, +0.5 * g.cap_l), "#94a3b8", True),
    ]
    if g.pier_type == "circular_columns":
        for ci, cy in enumerate(g.col_ys):
            solids.append(ConcreteSolid3D(f"Pier_Column_C{ci+1}", "PIER_SHAFT", _make_cyl_z(0.0, cy, 0.0, g.z_cap_bot, g.col_dia), "#cbd5e1", True, sub_tag=f"C{ci+1}"))
    else:
        solids.append(ConcreteSolid3D("Pier_Wall_Cutwater", "PIER_SHAFT", _extrude_xy(_make_stadium_poly_xy(0.5 * g.col_dia, 0.5 * g.wall_straight, n_arc=16), 0.0, g.z_cap_bot), "#cbd5e1", True, sub_tag="WALL"))

    for si, sx in enumerate((-g.e_brg, +g.e_brg)):
        for gi, gy in enumerate(g.girder_ys):
            p_xy = [
                (sx - 0.5 * g.ped_wx, gy - 0.5 * g.ped_ly),
                (sx + 0.5 * g.ped_wx, gy - 0.5 * g.ped_ly),
                (sx + 0.5 * g.ped_wx, gy + 0.5 * g.ped_ly),
                (sx - 0.5 * g.ped_wx, gy + 0.5 * g.ped_ly),
            ]
            solids.append(ConcreteSolid3D(f"Pedestal_{'L' if si==0 else 'R'}{gi+1}", "PEDESTAL", _extrude_xy(p_xy, g.z_cap_top, g.z_ped_top), "#e2e8f0", True, sub_tag=f"{'L' if si==0 else 'R'}{gi+1}"))

    # 2. Level-2 IRC:112 Zero-Deficit Sizing
    d_eff_cap = g.H_cap - g.cov - 30.0
    ast_cap_req = (float(cfg["design_cap_Mu_kNm"]) * 1e6) / (0.87 * 500.0 * 0.90 * d_eff_cap)
    asv_cap_req = max(1.5, (float(cfg["design_cap_Vu_kN"]) * 1e3 * 0.65) / (0.87 * 500.0 * 0.90 * d_eff_cap))
    cap_top_s = size_flexural_bars("Pier Cap Top Main (PC1)", ast_cap_req, g.cap_w, d_eff_cap, g.cov, 12, 35, 500, preferred_dias=(25, 20), min_nos=10)
    cap_bot_s = size_flexural_bars("Pier Cap Bot Main (PC2)", max(0.45 * ast_cap_req, 2200.0), g.col_dia, d_eff_cap, g.cov, 12, 35, 500, preferred_dias=(20, 16), min_nos=6)
    cap_st_s = size_shear_stirrups("Pier Cap 6-Leg Stirrup (PC4)", asv_cap_req, g.cap_w, d_eff_cap, 35, 500, max_legs=6)
    irc_check = verify_zero_deficit([cap_top_s, cap_bot_s, cap_st_s])
    if not irc_check["all_pass"]:
        raise RuntimeError(f"IRC:112 Pier Cap DEFICIT: {irc_check}")

    # 3. HD-Reference-Verified 3D Rebar (Page02_14_REF_PCap_PIER3_300DPI.jpg: PC1..PC4 + P1..P2 + PD1..PD2!)
    bars: list[RebarBar3D] = []
    cov = g.cov
    d_pc1 = int(cap_top_s["dia_mm"])
    d_pc2 = int(cap_bot_s["dia_mm"])
    d_pc3 = 16
    d_pc4 = 12
    d_p1 = 25
    d_p2 = 10
    d_pd = 12

    # 3A. Pier Cap 6-Leg Closed Tapered Stirrups (`PC4`) along Y @ 150 mm c/c
    pc4_ys = compute_zone_stations([(-0.5 * g.cap_l + cov + 45.0, +0.5 * g.cap_l - cov - 45.0, 150.0)])
    # Tapered outer loop inset by cov + d_pc4/2 using Shapely offset -> guaranteed >=50mm cover on sloped soffit!
    cap_poly = Polygon(g.cap_profile_xz())
    pc4_inner = cap_poly.buffer(-(cov + 0.5 * d_pc4 + 2.0), join_style=2)
    pc4_outer_xz = list(pc4_inner.exterior.coords)
    pc4_outer_fil = fillet_polygon_2d(pc4_outer_xz[:-1], mandrel_bend_radius(d_pc4), closed=True, arc_segs=3)
    pc4_outer_fil.append(pc4_outer_fil[0])
    # Inner pair of closed vertical stirrups (creating true 6-Leg Shear Cage — exact shape 4 in HD Ref!)
    hw_sh_in = 0.5 * g.col_dia - cov - 30.0
    z_st_bot = g.z_cap_bot + cov + 0.5 * d_pc4 + 2.0
    h_st_in = (g.z_cap_top - cov - 0.5 * d_pc4 - 2.0) - z_st_bot
    w_in_loop = max(240.0, 0.42 * hw_sh_in * 2.0)
    in_loop_l = make_single_poly_rect_stirrup_135(-hw_sh_in + 20.0, z_st_bot, w_in_loop, h_st_in, d_pc4, hook_corner="TL")
    in_loop_r = make_single_poly_rect_stirrup_135(+hw_sh_in - 20.0 - w_in_loop, z_st_bot, w_in_loop, h_st_in, d_pc4, hook_corner="TR")

    for py in pc4_ys:
        bars.append(RebarBar3D("PC4", "PIER_CAP", "cap_stirrup", d_pc4, [(x, py, z) for x, z in pc4_outer_fil], (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), "51", 1, is_stirrup=True, color_hex="#0d9488", spacing_note="6L-T12@150 Cap Stir"))
        # Slight Y offset (+24 mm) for inner loops so they NEVER touch outer loop at same Y!
        py_in = py + 24.0
        if py_in < 0.5 * g.cap_l - cov - 40.0:
            bars.append(RebarBar3D("PC4", "PIER_CAP", "cap_stirrup", d_pc4, [(x, py_in, z) for x, z in in_loop_l], (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), "51", 1, is_stirrup=True, color_hex="#0d9488", spacing_note="6L-T12@150 Cap Stir"))
            bars.append(RebarBar3D("PC4", "PIER_CAP", "cap_stirrup", d_pc4, [(x, py_in, z) for x, z in in_loop_r], (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), "51", 1, is_stirrup=True, color_hex="#0d9488", spacing_note="6L-T12@150 Cap Stir"))

    pc4_all_ys = sorted(pc4_ys + [y + 24.0 for y in pc4_ys])

    # 3B. Pier Cap Top Main U-Bars (`PC1` — Shape 1 in HD Ref: strictly clear of PC4 outer fillet & inner loop legs!)
    n_pc1 = max(10, int(cap_top_s["nos_total"]))
    x_pc1_lim = 0.5 * g.cap_w - cov - d_pc4 - 0.5 * d_pc1 - 32.0
    z_pc1 = g.z_cap_top - cov - d_pc4 - 0.5 * d_pc1 - 14.0
    y_cap_end = 0.5 * g.cap_l - cov - 0.5 * d_pc1 - 15.0
    # Vertical legs & 135-deg diagonal hook zones of PC4 inner loops + outer loop top fillet corners
    r_hk = min(mandrel_bend_radius(d_pc4), 0.16 * min(w_in_loop, h_st_in))
    x_leg1, x_leg2 = -hw_sh_in + 20.0, -hw_sh_in + 20.0 + w_in_loop
    x_leg3, x_leg4 = +hw_sh_in - 20.0 - w_in_loop, +hw_sh_in - 20.0
    forbid_pc1_x = [x_leg1, x_leg1 + 45.0, x_leg1 + 85.0, x_leg2, x_leg3, x_leg4 - 85.0, x_leg4 - 45.0, x_leg4]
    raw_pc1_xs = [round(-x_pc1_lim + (2.0 * x_pc1_lim) * i / max(1, n_pc1 - 1), 1) for i in range(n_pc1)]
    pc1_xs: list[float] = []
    min_pc1_clear = 0.5 * d_pc1 + 0.5 * d_pc4 + 6.0
    for px in raw_pc1_xs:
        p_cand = px
        for delta in (0.0, 24.0, -24.0, 48.0, -48.0, 72.0, -72.0, 96.0, -96.0):
            pt = max(-x_pc1_lim, min(x_pc1_lim, px + delta))
            if all(abs(pt - fx) >= min_pc1_clear for fx in forbid_pc1_x) and all(abs(pt - ox) >= (d_pc1 + 8.0) for ox in pc1_xs):
                p_cand = round(pt, 1)
                break
        pc1_xs.append(p_cand)
    pc1_xs = sorted(pc1_xs)
    for px in pc1_xs:
        pts_1 = [(px, -y_cap_end, z_pc1 - 300.0), (px, -y_cap_end, z_pc1), (px, +y_cap_end, z_pc1), (px, +y_cap_end, z_pc1 - 300.0)]
        bars.append(RebarBar3D("PC1", "PIER_CAP", "cap_top", d_pc1, pts_1, (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "21", 2, color_hex="#dc2626", spacing_note=f"{n_pc1}-T{d_pc1} Cap Top"))

    # 3C. Pier Cap Bottom Main U-Bars (`PC2` — strictly inside P1 vertical curtain & PC4 inner loop fillet -> ZERO clash!)
    n_pc2 = max(6, int(cap_bot_s["nos_total"]))
    x_pc2_lim = 0.5 * g.col_dia - cov - d_pc4 - 0.5 * d_pc2 - 68.0
    z_pc2 = g.z_cap_bot + cov + d_pc4 + 0.5 * d_pc2 + 16.0
    pc2_xs = [round(-x_pc2_lim + (2.0 * x_pc2_lim) * i / max(1, n_pc2 - 1), 1) for i in range(n_pc2)]
    for px in pc2_xs:
        pts_2 = [(px, -y_cap_end + 30.0, z_pc2 + 260.0), (px, -y_cap_end + 30.0, z_pc2), (px, +y_cap_end - 30.0, z_pc2), (px, +y_cap_end - 30.0, z_pc2 + 260.0)]
        bars.append(RebarBar3D("PC2", "PIER_CAP", "cap_bot", d_pc2, pts_2, (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "21", 2, color_hex="#2563eb", spacing_note=f"{n_pc2}-T{d_pc2} Cap Bot"))

    # 3D. Pier Cap Side-Face Horizontal Lacing (`PC3` — Shape 3 in HD Ref!)
    pc3_zs = [round(g.z_nose_bot + 120.0 + k * 210.0, 1) for k in range(2) if g.z_nose_bot + 120.0 + k * 210.0 < z_pc1 - 60.0]
    for sz in pc3_zs:
        for sgn_x in (-1.0, +1.0):
            px = sgn_x * (0.5 * g.cap_w - cov - d_pc4 - 0.5 * d_pc3 - 4.0)
            bars.append(RebarBar3D("PC3", "PIER_CAP", "cap_side", d_pc3, [(px, -y_cap_end + 55.0, sz), (px, +y_cap_end - 55.0, sz)], (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), "00", 2, color_hex="#7c3aed", spacing_note="T16 Cap Side Face"))

    # 3E. Pier Shaft Vertical Main Bars (`P1`) + Confining Hoops (`P2`)
    z_p1_top = z_pc1 - 0.5 * d_pc1 - 35.0
    p2_zs = compute_zone_stations([
        (100.0, 1100.0, 100.0),
        (1300.0, g.z_cap_bot - 1100.0, 200.0),
        (g.z_cap_bot - 1000.0, g.z_cap_bot - 80.0, 100.0),
    ])
    forbid_p1_x = sorted(pc1_xs + pc2_xs + [-hw_sh_in + 20.0, -hw_sh_in + 20.0 + w_in_loop, hw_sh_in - 20.0 - w_in_loop, hw_sh_in - 20.0])

    if g.pier_type == "circular_columns":
        n_p1_per_col = max(16, int(math.ceil(float(cfg["design_shaft_Ast_req_mm2"]) / max(1, g.n_cols) / (math.pi * d_p1 * d_p1 / 4.0))))
        if n_p1_per_col % 2 != 0:
            n_p1_per_col += 1
        r_hoop = 0.5 * g.col_dia - cov - 0.5 * d_p2 - 2.0
        r_main = r_hoop - 0.5 * d_p2 - 0.5 * d_p1 - 12.0
        hook_ang = math.pi / n_p1_per_col
        for ci, cy in enumerate(g.col_ys):
            ctag = f"C{ci+1}"
            hoop_xy = _make_circ_hoop_xy(0.0, cy, r_hoop, d_p2, n_segs=36, hook_ang_rad=hook_ang)
            for hz in p2_zs:
                bars.append(RebarBar3D("P2", "PIER_SHAFT", "shaft_hoop", d_p2, [(x, y, hz) for x, y in hoop_xy], (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), "77", 1, is_stirrup=True, color_hex="#0891b2", spacing_note="T10@100/200 Col Hoop", sub_tag=ctag))
            placed_col: list[tuple[float, float]] = []
            for k in range(n_p1_per_col):
                ang = 2.0 * math.pi * k / n_p1_per_col
                bx, by = r_main * math.cos(ang), cy + r_main * math.sin(ang)
                # Adjust angle cleanly if vertical bar approaches PC4 stirrup Y-plane, PC2 X, hoop hook, or another P1 bar!
                for step in range(0, 55):
                    found_ok = False
                    for sgn_a in ((1,) if step == 0 else (1, -1)):
                        a_try = ang + math.radians(sgn_a * step * 1.1)
                        da_hk = abs((a_try - hook_ang + math.pi) % (2.0 * math.pi) - math.pi)
                        if da_hk < math.radians(9.0):
                            continue
                        tx, ty = r_main * math.cos(a_try), cy + r_main * math.sin(a_try)
                        if (
                            all(abs(ty - fy) >= 24.0 for fy in pc4_all_ys)
                            and all(abs(tx - fx) >= 26.0 for fx in pc2_xs)
                            and all(math.hypot(tx - qx, ty - qy) >= 38.0 for qx, qy in placed_col)
                        ):
                            bx, by = tx, ty
                            found_ok = True
                            break
                    if found_ok:
                        break
                placed_col.append((bx, by))
                bars.append(RebarBar3D("P1", "PIER_SHAFT", "shaft_vert", d_p1, [(bx, by, 65.0), (bx, by, z_p1_top)], (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), "00", 2, color_hex="#b91c1c", spacing_note=f"{n_p1_per_col}-T25/Col Main", sub_tag=ctag))
    else:
        # Wall Pier with Semi-Circular Cutwaters (`04_Composite_Steel/SH10`)
        hw_tie = 0.5 * g.col_dia - cov - 0.5 * d_p2 - 2.0
        hs_tie = 0.5 * g.wall_straight
        stad_tie = _make_stadium_poly_xy(hw_tie, hs_tie, n_arc=12)
        stad_tie.append(stad_tie[0])
        for hz in p2_zs:
            bars.append(RebarBar3D("P2", "PIER_SHAFT", "shaft_hoop", d_p2, [(x, y, hz) for x, y in stad_tie], (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), "51", 1, is_stirrup=True, color_hex="#0891b2", spacing_note="T10@100/200 Wall Tie", sub_tag="WALL"))
        # Vertical wall bars around perimeter (strictly inside P2 & dodging PC4 Y-stations)
        r_in_w = hw_tie - 0.5 * d_p2 - 0.5 * d_p1 - 4.0
        wy_list = compute_zone_stations([(-hs_tie, +hs_tie, 200.0)])
        for wy in wy_list:
            wyn = _nudge_1d(wy, pc4_all_ys, 22.0, -hs_tie, +hs_tie)
            if all(abs(wyn - fy) >= 20.0 for fy in pc4_all_ys):
                for sgn_x in (-1.0, +1.0):
                    bx = sgn_x * r_in_w
                    bars.append(RebarBar3D("P1", "PIER_SHAFT", "shaft_vert", d_p1, [(bx, wyn, 65.0), (bx, wyn, z_p1_top)], (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), "00", 2, color_hex="#b91c1c", spacing_note="T25@200 Wall Vert", sub_tag="WALL"))

    # 3F. Bearing Pedestal Top Bursting Grid (`PD1` — Shape 8 in HD Ref!)
    for si, sx in enumerate((-g.e_brg, +g.e_brg)):
        for gi, gy in enumerate(g.girder_ys):
            ptag = f"{'L' if si==0 else 'R'}{gi+1}"
            for layer_i, z_m in enumerate((g.z_ped_top - 58.0, g.z_ped_top - 125.0)):
                for ox in (-240.0, -120.0, 0.0, +120.0, +240.0):
                    bars.append(RebarBar3D("PD1", "PEDESTAL", "ped_mesh", d_pd, [(sx + ox, gy - 0.5 * g.ped_ly + 55.0, z_m), (sx + ox, gy + 0.5 * g.ped_ly - 55.0, z_m)], (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "00", 1, color_hex="#d97706", spacing_note="2-Layer T12@120 Ped Mesh", sub_tag=ptag))
                for oy in (-270.0, -135.0, 0.0, +135.0, +270.0):
                    bars.append(RebarBar3D("PD2", "PEDESTAL", "ped_mesh", d_pd, [(sx - 0.5 * g.ped_wx + 55.0, gy + oy, z_m - 16.0), (sx + 0.5 * g.ped_wx - 55.0, gy + oy, z_m - 16.0)], (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "00", 1, color_hex="#b45309", spacing_note="2-Layer T12@135 Ped Cross", sub_tag=ptag))

    groups_meta = [
        RebarGroupMeta3D("PC1", "PIER_CAP", d_pc1, f"{n_pc1}-T{d_pc1} CAP TOP U-BAR", (0, 1, 0), (1, 0, 0)),
        RebarGroupMeta3D("PC2", "PIER_CAP", d_pc2, f"{n_pc2}-T{d_pc2} CAP BOT U-BAR", (0, 1, 0), (1, 0, 0)),
        RebarGroupMeta3D("PC3", "PIER_CAP", d_pc3, "T16 CAP SIDE FACE", (0, 1, 0), (0, 0, 1)),
        RebarGroupMeta3D("PC4", "PIER_CAP", d_pc4, "6L-T12@150 CAP STIRRUP", (0, 0, 1), (0, 1, 0), is_stirrup=True),
        RebarGroupMeta3D("P1", "PIER_SHAFT", d_p1, "T25 PIER MAIN VERT", (0, 0, 1), (0, 1, 0)),
        RebarGroupMeta3D("P2", "PIER_SHAFT", d_p2, "T10@100/200 SHAFT HOOP", (1, 0, 0), (0, 0, 1), is_stirrup=True),
        RebarGroupMeta3D("PD1", "PEDESTAL", d_pd, "T12@120 PEDESTAL MESH X", (0, 1, 0), (1, 0, 0)),
        RebarGroupMeta3D("PD2", "PEDESTAL", d_pd, "T12@135 PEDESTAL MESH Y", (1, 0, 0), (0, 1, 0)),
    ]

    qa_3d = _verify_vertical_3d_containment_and_clashes(bars, g, min_expected_cover_mm=46.0) if run_qa else {}
    asm = BridgeAssembly3D(
        name=f"3D-CMP-05_PIER_CAP_{g.pier_type.upper()}", spec=cfg, solids=solids, bars=bars,
        groups_meta=groups_meta, qa_3d=qa_3d, irc_check=irc_check,
    )
    return asm, g


def build_cmp3d_05_standard_views(g: PierCapGeom) -> list[CutPlaneSpec]:
    """Extracts 3 canonical HD-reference-matched Pure 1:1 mm 2D Views for `3D-CMP-05`."""
    sc_el = auto_choose_scale(max(g.cap_l, g.z_ped_top), target_paper_mm=340.0)
    sc_xs = auto_choose_scale(max(g.cap_w, g.H_cap + g.ped_h + 1500.0), target_paper_mm=180.0)
    p_el = lambda mm: mm * sc_el
    p_xs = lambda mm: mm * sc_xs

    # 1. Pier Cap Longitudinal Elevation (looking along bridge X, showing full Y width + tapered cap + shaft starters)
    v1_cap_elev = CutPlaneSpec(
        view_id="PIER_CAP_TRANS_ELEV",
        title=f"VIEW 01: PIER & CAP ELEVATION (T-T AXIS | {g.pier_type.upper()})",
        subtitle=f"ROLE: PIER_CAP_ELEV | CAP STEEL PRIMARY (PC1-PC4) | SHAFT STARTERS MUTED INTERFACE REF. | 1:{int(sc_el)}",
        view_type="REBAR_ELEVATION",
        view_role="PIER_CAP_ELEV",
        origin_3d=(0.0, 0.0, 0.0),
        right_dir=(0.0, 1.0, 0.0),
        up_dir=(0.0, 0.0, 1.0),
        s_min=-0.5 * g.cap_w - 50.0, s_max=+0.5 * g.cap_w + 50.0, s_slice_plane=0.0,
        scale=sc_el,
        concrete_mode="hlr",
        sp34_range_overrides={"PC4": {"bar_frac": 0.45}},
        dim_specs_h=[
            {"u1": -0.5 * g.cap_l, "u2": +0.5 * g.cap_l, "v_dim": g.z_ped_top + p_el(26.0), "v_ext": g.z_cap_top, "suffix": " (CAP LEN)"},
        ],
        dim_specs_v=[
            {"v1": 0.0, "v2": g.z_cap_bot, "u_dim": -0.5 * g.cap_l - p_el(18.0), "u_ext": -0.5 * g.cap_l, "suffix": " (SHAFT)"},
            {"v1": g.z_cap_bot, "v2": g.z_cap_top, "u_dim": -0.5 * g.cap_l - p_el(18.0), "u_ext": -0.5 * g.cap_l, "suffix": " (CAP)"},
        ],
        callout_overrides={
            "PC1": {"edge": "TOP", "elbow_u_frac": 0.25, "tier": 0, "side": "right"},
            "PC4": {"edge": "TOP", "elbow_u_frac": 0.62, "tier": 0, "side": "right"},
            "PC2": {"edge": "RIGHT", "elbow_v": g.z_cap_bot + 160.0},
            "PC3": {"edge": "RIGHT", "elbow_v": g.z_nose_bot + 160.0},
            "REF_PIER_SHAFT": {"edge": "BOTTOM", "elbow_u_frac": 0.55, "tier": 0, "side": "right"},
        },
    )

    # 2. Tapered Pier Cap Section L-L (Cross-Section showing exact tapered soffit + 6-Leg PC4 + PC1/PC2 dots!)
    v2_cap_xsec = CutPlaneSpec(
        view_id="PIER_CAP_XSEC_LL",
        title="VIEW 02: TAPERED PIER CAP SECTION L-L (6-LEG STIRRUP & DOTS)",
        subtitle=f"ROLE: PIER_CAP_ELEV | EXACT TAPERED CAP PROFILE + PC1/PC2/PC3 DOTS + PC4 6-LEG LOOP | 1:{int(sc_xs)}",
        view_type="REBAR_SECTION",
        view_role="PIER_CAP_ELEV",
        origin_3d=(0.0, g.col_ys[0], 0.0),
        right_dir=(1.0, 0.0, 0.0),
        up_dir=(0.0, 0.0, 1.0),
        s_min=-160.0, s_max=+160.0, s_slice_plane=0.0,
        scale=sc_xs,
        concrete_mode="section",
        v_crop=(g.z_cap_bot - 900.0, g.z_ped_top + 60.0),
        dim_specs_h=[
            {"u1": -0.5 * g.cap_w, "u2": +0.5 * g.cap_w, "v_dim": g.z_ped_top + p_xs(24.0), "v_ext": g.z_cap_top, "suffix": " (CAP W)"},
            {"u1": -0.5 * g.col_dia, "u2": +0.5 * g.col_dia, "v_dim": g.z_cap_bot - 900.0 - p_xs(14.0), "v_ext": g.z_cap_bot - 900.0, "suffix": " (SHAFT)"},
        ],
        dim_specs_v=[
            {"v1": g.z_cap_bot, "v2": g.z_cap_top, "u_dim": -0.5 * g.cap_w - p_xs(16.0), "u_ext": -0.5 * g.cap_w},
            {"v1": g.z_nose_bot, "v2": g.z_cap_top, "u_dim": +0.5 * g.cap_w + p_xs(14.0), "u_ext": +0.5 * g.cap_w},
        ],
        callout_overrides={
            "PC1": {"edge": "TOP", "elbow_u_frac": 0.65, "tier": 0, "side": "right"},
            "PC4": {"edge": "RIGHT", "elbow_v": g.z_cap_bot + 0.65 * g.H_cap},
            "PC3": {"edge": "RIGHT", "elbow_v": g.z_nose_bot + 140.0},
            "PC2": {"edge": "RIGHT", "elbow_v": g.z_cap_bot + 120.0},
            "REF_PIER_SHAFT": {"edge": "LEFT", "elbow_v": g.z_cap_bot - 450.0},
        },
    )

    # 3. Pier Shaft Horizontal Section Plan (Z = mid-shaft — ALL P1 vertical dots + P2 closed hoops!)
    sc_pl = 25.0 if g.pier_type == "circular_columns" else 40.0
    p_pl = lambda mm: mm * sc_pl
    v3_shaft_plan = CutPlaneSpec(
        view_id="PIER_SHAFT_PLAN_ZMID",
        title=f"VIEW 03: PIER SHAFT HORIZONTAL SECTION ({g.pier_type.upper()})",
        subtitle=f"ROLE: PIER_SHAFT_PLAN | ALL P1 VERTICAL DOTS + P2 CONFINEMENT HOOPS/TIES | 1:{int(sc_pl)}",
        view_type="REBAR_SECTION",
        view_role="PIER_SHAFT_PLAN",
        origin_3d=(0.0, 0.0, 0.5 * g.H_shaft),
        right_dir=(0.0, 1.0, 0.0),
        up_dir=(-1.0, 0.0, 0.0),
        s_min=-180.0, s_max=+180.0, s_slice_plane=0.0,
        scale=sc_pl,
        concrete_mode="section",
        exclude_components={"PIER_CAP", "PEDESTAL"},
        dim_specs_v=[
            {"v1": -0.5 * g.col_dia, "v2": +0.5 * g.col_dia, "u_dim": -(0.5 * g.wall_straight + 0.5 * g.col_dia if g.pier_type != "circular_columns" else (abs(g.col_ys[0]) + 0.5 * g.col_dia)) - p_pl(16.0), "u_ext": -(0.5 * g.wall_straight + 0.5 * g.col_dia if g.pier_type != "circular_columns" else (abs(g.col_ys[0]) + 0.5 * g.col_dia))},
        ],
        callout_overrides={
            "P1": {"edge": "TOP", "elbow_u_frac": 0.30, "tier": 0, "side": "right"},
            "P2": {"edge": "BOTTOM", "elbow_u_frac": 0.65, "tier": 0, "side": "right"},
        },
    )

    return [v1_cap_elev, v2_cap_xsec, v3_shaft_plan]


def run_cmp3d_05_suite(spec_overrides: dict[str, Any] | None, out_dir: Path, *, dpi: int = 240) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asm, g = build_cmp3d_05_pier_cap(spec_overrides, run_qa=True)
    bbs = build_bbs_summary(asm.bars)
    boq = asm.concrete_boq_by_component()
    tot_c = round(sum(boq.values()), 3)
    tot_s = round(sum(r["total_kg"] for r in bbs), 1)
    step_path = out_dir / "00_CMP3D_05_Pier_Cap.step"
    b3d.export_step(b3d.Compound(children=[s.shape for s in asm.solids]), str(step_path))
    views = build_cmp3d_05_standard_views(g)
    vrs = [extract_2d_view(asm, vs, out_dir, stem=f"{i:02d}_{vs.view_id}", dpi=dpi) for i, vs in enumerate(views, 1)]
    all_v = all(v["qa"]["qa_pass"] for v in vrs)
    man = {
        "component": asm.name, "spec": asm.spec, "total_concrete_m3": tot_c, "total_steel_kg": tot_s,
        "steel_density_kg_m3": round(tot_s / max(0.001, tot_c), 1), "irc_check": asm.irc_check,
        "qa_3d": asm.qa_3d, "bbs": bbs, "step_3d": str(step_path), "views": vrs,
        "all_pass": bool(asm.qa_3d.get("qa_3d_pass") and all_v and asm.irc_check.get("all_pass")),
    }
    (out_dir / "cmp3d_05_manifest.json").write_text(json.dumps(man, indent=2), encoding="utf-8")
    return man


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pier-type", default="circular_columns", choices=["circular_columns", "wall_cutwater"])
    ap.add_argument("--out-dir", default=r"C:\Users\LAPTOP PC\Downloads\Bridge_GFC_v4_Substructure_Proof_2026-12-18\Pier")
    a = ap.parse_args()
    m = run_cmp3d_05_suite({"pier_type": a.pier_type}, Path(a.out_dir))
    print(f"3D-CMP-05 ({a.pier_type}): PASS={m['all_pass']} | 3D={m['qa_3d']['qa_3d_pass']} (prot={m['qa_3d']['protrusions_count']}, clash={m['qa_3d']['clashes_count']})")
