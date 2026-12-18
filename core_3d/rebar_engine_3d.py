# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`core_3d/rebar_engine_3d.py`)
100% Open-Source Host-Face Cover-Cage + 4-Primitive 3D Rebar + Zero-Clash Engine
with Strict Component-Ownership (`K-307`) & 3D Array Metadata for Law-3 4-Case 2D Projection!

Every 3D concrete solid (`ConcreteSolid3D`) and every 3D rebar (`RebarBar3D`) + rebar group
(`RebarGroupMeta3D`) carries its exact `component_id` owner (e.g. `GIRDER`, `DECK`, `DIAPHRAGM`,
`BARRIER`, `WEARING_COAT`, `PIER_CAP`, `PIER_SHAFT`, `ABUTMENT`, `FOUNDATION`, `PILES`) so that:
  1. Removing ANY component in code OR in AutoCAD removes 100% of its concrete, rebar, dots,
     range arrows, callouts, dimensions, and BBS rows with ZERO orphan entities!
  2. `RebarGroupMeta3D` stores `(bar_axis, array_axis, array_zones, rep_bar_index, has_curtailment)`
     so `view_extractor_2d.py` automatically selects Law 3 Case A (All Dots), Case B (SP:34 1-Bar +
     Range Arrow |<---●--->|), Case C (Single Profile + Single Label), or Case D (45° Slash Ticks)!
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Callable

import build123d as b3d
import numpy as np
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, Polygon


# -----------------------------------------------------------------------------
# COMPONENT-OWNED 3D DATA MODELS
# -----------------------------------------------------------------------------

@dataclass
class ConcreteSolid3D:
    name: str
    component_id: str      # Canonical uppercase owner: GIRDER | DECK | DIAPHRAGM | BARRIER | WEARING_COAT | PIER_CAP | ...
    shape: b3d.Shape
    color_hex: str = "#cbd5e1"
    is_structural: bool = True
    sub_tag: str = ""      # e.g., "G1", "G2", "LEFT", "RIGHT", "END_1"

    @property
    def volume_m3(self) -> float:
        return round(float(self.shape.volume) / 1e9, 3)


@dataclass
class RebarBar3D:
    mark: str
    component_id: str      # Strict owner matching ConcreteSolid3D.component_id!
    role: str              # main_bot | curt_bot | main_top | skin | stirrup_end | stirrup_web | stirrup_bulb | deck_bot_t | deck_bot_l | deck_top_t | deck_top_l | deck_u | cg_bot | cg_top | cg_stirrup | cb_loop | cb_long
    dia_mm: int
    pts_3d: list[tuple[float, float, float]]   # 1:1 mm global 3D centerline vertices
    bar_axis: tuple[float, float, float]       # Unit dominant direction of this bar (for Law 3 |b·n|!)
    array_axis: tuple[float, float, float]     # Unit distribution path direction of its group (for Law 3 |a·n|!)
    shape_code: str = "00"                     # IS:2502 shape code
    layer_priority: int = 2
    is_closed: bool = False
    is_stirrup: bool = False
    is_curtailed: bool = False
    color_hex: str = "#dc2626"
    spacing_note: str = ""
    sub_tag: str = ""      # e.g., "G1", "TOP_MAT", "BOT_MAT", "LEFT"

    @property
    def cut_len_mm(self) -> float:
        tot = 0.0
        for i in range(len(self.pts_3d) - 1):
            a, b = self.pts_3d[i], self.pts_3d[i + 1]
            tot += math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + (b[2] - a[2]) ** 2)
        if self.is_closed and len(self.pts_3d) >= 3:
            a, b = self.pts_3d[-1], self.pts_3d[0]
            tot += math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + (b[2] - a[2]) ** 2)
        return round(tot, 1)

    @property
    def weight_kg(self) -> float:
        return round((self.dia_mm ** 2 / 162.2) * (self.cut_len_mm / 1000.0), 3)

    @property
    def bbox_3d(self) -> tuple[float, float, float, float, float, float]:
        xs = [p[0] for p in self.pts_3d]
        ys = [p[1] for p in self.pts_3d]
        zs = [p[2] for p in self.pts_3d]
        return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


@dataclass
class RebarGroupMeta3D:
    """Explicit 3D Array Metadata for SP:34 Two-Line Projection (Law 3 Case B)."""
    mark: str
    component_id: str
    dia_mm: int
    label_short: str       # e.g., "T10@150 END STIRRUP", "T16@150 TOP TRANS"
    bar_axis: tuple[float, float, float]
    array_axis: tuple[float, float, float]
    array_zones_3d: list[tuple[tuple[float, float, float], tuple[float, float, float], str]] = field(default_factory=list)
    is_curtailed: bool = False
    is_stirrup: bool = False
    sub_tag: str = ""


@dataclass
class BridgeAssembly3D:
    name: str
    spec: dict[str, Any]
    solids: list[ConcreteSolid3D] = field(default_factory=list)
    bars: list[RebarBar3D] = field(default_factory=list)
    groups_meta: list[RebarGroupMeta3D] = field(default_factory=list)
    dim_anchors: dict[str, Any] = field(default_factory=dict)
    qa_3d: dict[str, Any] = field(default_factory=dict)
    irc_check: dict[str, Any] = field(default_factory=dict)

    def component_ids(self) -> list[str]:
        seen: list[str] = []
        for s in self.solids:
            if s.component_id not in seen:
                seen.append(s.component_id)
        for b in self.bars:
            if b.component_id not in seen:
                seen.append(b.component_id)
        return seen

    def filtered(self, *, include_components: set[str] | None = None, exclude_components: set[str] | None = None) -> "BridgeAssembly3D":
        inc = {c.upper() for c in include_components} if include_components else None
        exc = {c.upper() for c in exclude_components} if exclude_components else set()

        def _keep(cid: str) -> bool:
            cu = cid.upper()
            if inc is not None and cu not in inc:
                return False
            return cu not in exc

        return BridgeAssembly3D(
            name=self.name,
            spec=self.spec,
            solids=[s for s in self.solids if _keep(s.component_id)],
            bars=[b for b in self.bars if _keep(b.component_id)],
            groups_meta=[gm for gm in self.groups_meta if _keep(gm.component_id)],
            dim_anchors=self.dim_anchors,
            qa_3d=self.qa_3d,
            irc_check=self.irc_check,
        )

    def concrete_boq_by_component(self) -> dict[str, float]:
        boq: dict[str, float] = {}
        for s in self.solids:
            if not s.is_structural:
                continue
            boq[s.component_id] = round(boq.get(s.component_id, 0.0) + s.volume_m3, 3)
        return boq


# -----------------------------------------------------------------------------
# COVER-CAGE ENGINE & 4 UNIVERSAL REBAR PRIMITIVES
# -----------------------------------------------------------------------------

def mandrel_bend_radius(dia_mm: int) -> float:
    """IRC:112-2020 Table 15.1 / IS:2502 centerline mandrel bend radius (internal R + d/2)."""
    internal_r = (2.0 * dia_mm) if dia_mm <= 16 else (3.5 * dia_mm)
    return internal_r + 0.5 * dia_mm


def offset_polygon_inward(
    pts_2d: list[tuple[float, float]],
    offset_mm: float,
    *,
    mitre_limit: float = 5.0,
) -> list[tuple[float, float]]:
    """Computes exact inward-offset polygon `P_cover` from ANY 2D concrete cross-section polygon."""
    poly = Polygon(pts_2d)
    if not poly.is_valid:
        poly = poly.buffer(0.0)
    shrunk = poly.buffer(-float(offset_mm), join_style=2, mitre_limit=mitre_limit)
    if shrunk.is_empty:
        raise ValueError(f"Inward offset {offset_mm} mm collapsed concrete polygon!")
    if shrunk.geom_type == "MultiPolygon":
        shrunk = max(shrunk.geoms, key=lambda g: g.area)
    coords = list(shrunk.exterior.coords)
    if len(coords) >= 2 and math.hypot(coords[0][0] - coords[-1][0], coords[0][1] - coords[-1][1]) < 1e-4:
        coords = coords[:-1]
    return [(float(p[0]), float(p[1])) for p in coords]


def fillet_polygon_2d(
    pts_2d: list[tuple[float, float]],
    radius_mm: float,
    *,
    closed: bool = True,
    arc_segs: int = 4,
) -> list[tuple[float, float]]:
    """Applies true tangent circular mandrel bend fillets at every corner of a 2D polyline/polygon."""
    n = len(pts_2d)
    if n < 3 or radius_mm <= 1.0:
        return list(pts_2d)
    out: list[tuple[float, float]] = []
    indices = range(n) if closed else range(1, n - 1)
    if not closed:
        out.append(pts_2d[0])
    for i in indices:
        p_prev, p_curr, p_next = pts_2d[(i - 1) % n], pts_2d[i], pts_2d[(i + 1) % n]
        v1 = (p_prev[0] - p_curr[0], p_prev[1] - p_curr[1])
        v2 = (p_next[0] - p_curr[0], p_next[1] - p_curr[1])
        l1, l2 = math.hypot(*v1), math.hypot(*v2)
        if l1 < 1e-3 or l2 < 1e-3:
            out.append(p_curr)
            continue
        u1, u2 = (v1[0] / l1, v1[1] / l1), (v2[0] / l2, v2[1] / l2)
        dot = max(-0.9999, min(0.9999, u1[0] * u2[0] + u1[1] * u2[1]))
        ang = math.acos(dot)
        if ang > math.radians(175.0) or ang < math.radians(10.0):
            out.append(p_curr)
            continue
        t_dist = min(radius_mm / math.tan(0.5 * ang), 0.42 * l1, 0.42 * l2)
        r_eff = t_dist * math.tan(0.5 * ang)
        t1 = (p_curr[0] + u1[0] * t_dist, p_curr[1] + u1[1] * t_dist)
        t2 = (p_curr[0] + u2[0] * t_dist, p_curr[1] + u2[1] * t_dist)
        bis = (u1[0] + u2[0], u1[1] + u2[1])
        bl = math.hypot(*bis)
        if bl < 1e-6:
            out.append(p_curr)
            continue
        c_dist = r_eff / math.sin(0.5 * ang)
        cx, cy = p_curr[0] + (bis[0] / bl) * c_dist, p_curr[1] + (bis[1] / bl) * c_dist
        a1, a2 = math.atan2(t1[1] - cy, t1[0] - cx), math.atan2(t2[1] - cy, t2[0] - cx)
        da = (a2 - a1 + math.pi) % (2.0 * math.pi) - math.pi
        for k in range(arc_segs + 1):
            a = a1 + da * (k / arc_segs)
            out.append((cx + r_eff * math.cos(a), cy + r_eff * math.sin(a)))
    if not closed:
        out.append(pts_2d[-1])
    return out


def make_single_poly_rect_stirrup_135(
    u0: float,
    v0: float,
    w: float,
    h: float,
    dia_mm: int,
    *,
    hook_corner: str = "TL",
) -> list[tuple[float, float]]:
    """Single continuous 135° closed seismic stirrup polyline (P-GLB-02: parallel hooks, ZERO crossing X)."""
    r = min(mandrel_bend_radius(dia_mm), 0.16 * min(w, h))
    hl = min(max(10.0 * dia_mm, 75.0), 0.34 * min(w, h))
    u1, v1 = u0 + w, v0 + h
    corners = [
        ("TL", u0 + r, v1 - r, 180.0, 90.0),
        ("TR", u1 - r, v1 - r, 90.0, 0.0),
        ("BR", u1 - r, v0 + r, 0.0, -90.0),
        ("BL", u0 + r, v0 + r, -90.0, -180.0),
    ]
    start_idx = next((i for i, c in enumerate(corners) if c[0] == hook_corner.upper()), 0)

    def _arc(cu: float, cv: float, a0: float, a1: float, n: int) -> list[tuple[float, float]]:
        return [
            (cu + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cv + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)
        ]

    _, hcu, hcv, ha_in, ha_out = corners[start_idx]
    ang_core = math.radians(ha_out - 135.0)
    du, dv = math.cos(ang_core), math.sin(ang_core)
    a_start = ha_out + 135.0
    p1 = (hcu + r * math.cos(math.radians(a_start)), hcv + r * math.sin(math.radians(a_start)))
    pts = [(p1[0] + hl * du, p1[1] + hl * dv)]
    pts.extend(_arc(hcu, hcv, a_start, ha_out, 5))
    for step in (1, 2, 3):
        _, cu, cv, ai, ao = corners[(start_idx + step) % 4]
        pts.extend(_arc(cu, cv, ai, ao, 4))
    a_end = ha_in - 135.0
    pts.extend(_arc(hcu, hcv, ha_in, a_end, 5))
    p2 = pts[-1]
    pts.append((p2[0] + hl * du, p2[1] + hl * dv))
    return pts


def compute_zone_stations(
    zones: list[tuple[float, float, float]],
    *,
    avoid_xs: list[float] | None = None,
    min_clear_mm: float = 22.0,
) -> list[float]:
    xs: list[float] = []
    for s0, s1, sp in zones:
        if s1 <= s0 or sp <= 1.0:
            continue
        x = float(s0)
        while x <= s1 + 1e-3:
            if not xs or abs(x - xs[-1]) > 10.0:
                xs.append(x)
            x += sp
    if avoid_xs:
        return [x for x in xs if all(abs(x - ax) >= min_clear_mm for ax in avoid_xs)]
    return xs


def make_longitudinal_bar_x(
    x_start: float,
    x_end: float,
    y_fn: Callable[[float], float],
    z_fn: Callable[[float], float],
    dia_mm: int,
    *,
    hook_start_dz: float = 0.0,
    hook_end_dz: float = 0.0,
    x_breakpoints: list[float] | None = None,
) -> list[tuple[float, float, float]]:
    pts: list[tuple[float, float, float]] = []
    if abs(hook_start_dz) > 1.0:
        pts.append((x_start, y_fn(x_start), z_fn(x_start) + hook_start_dz))
    xs = [x_start]
    if x_breakpoints:
        for xb in sorted(x_breakpoints):
            if x_start + 5.0 < xb < x_end - 5.0:
                xs.append(xb)
    xs.append(x_end)
    for x in xs:
        pts.append((float(x), float(y_fn(x)), float(z_fn(x))))
    if abs(hook_end_dz) > 1.0:
        pts.append((x_end, y_fn(x_end), z_fn(x_end) + hook_end_dz))
    return pts


def make_nj_barrier_loop_yz(
    nj_concrete_poly_yz: list[tuple[float, float]],
    side_sign: float,
    z_deck_top_seat: float,
    z_foot_anchor: float,
    clear_cover_mm: float,
    dia_mm: int,
    foot_hook_len_mm: float = 170.0,
    *,
    d_cb_long: int = 12,
    closed_deck_foot: bool = True,
) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """Derives NJ Crash Barrier anchor loop (`CB1`, Ref `Mark 15`) & perimeter longitudinals (`CB2`, Ref `Mark 14`) via Shapely inward offset!"""
    r_loop_off = clear_cover_mm + 0.5 * dia_mm
    inner_poly = offset_polygon_inward(nj_concrete_poly_yz, r_loop_off)
    min_z = min(p[1] for p in inner_poly)
    bot_verts = [p for p in inner_poly if abs(p[1] - min_z) < 25.0]
    if side_sign < 0:
        p_bot_outer = min(bot_verts, key=lambda p: p[0])
        p_bot_inner = max(bot_verts, key=lambda p: p[0])
    else:
        p_bot_outer = max(bot_verts, key=lambda p: p[0])
        p_bot_inner = min(bot_verts, key=lambda p: p[0])

    idx_out, idx_in, n = inner_poly.index(p_bot_outer), inner_poly.index(p_bot_inner), len(inner_poly)
    path_fwd: list[tuple[float, float]] = []
    i = idx_out
    while True:
        path_fwd.append(inner_poly[i])
        if i == idx_in:
            break
        i = (i + 1) % n
    path_bwd: list[tuple[float, float]] = []
    i = idx_out
    while True:
        path_bwd.append(inner_poly[i])
        if i == idx_in:
            break
        i = (i - 1) % n
    upper_chain = path_fwd if len(path_fwd) >= len(path_bwd) else path_bwd

    y_out, y_in = p_bot_outer[0], p_bot_inner[0]
    inward_dir = -side_sign
    if closed_deck_foot:
        # Matches `006 Deck Slab` Mark 15 (`sub05_R2C1`): outer leg goes deep to deck bottom mat,
        # runs horizontally across full barrier base inside deck slab, with crisp 45° closing return!
        y_close = y_in - inward_dir * 26.0
        loop_raw = (
            [(y_close - inward_dir * 48.0, z_foot_anchor + 40.0), (y_close, z_foot_anchor), (y_out, z_foot_anchor)]
            + upper_chain[1:-1]
            + [(y_in, z_foot_anchor + 18.0), (y_in + inward_dir * 55.0, z_foot_anchor + 18.0)]
        )
    else:
        loop_raw = (
            [(y_out + inward_dir * foot_hook_len_mm, z_foot_anchor), (y_out, z_foot_anchor)]
            + upper_chain[1:-1]
            + [(y_in, z_foot_anchor), (y_in + inward_dir * foot_hook_len_mm, z_foot_anchor)]
        )
    loop_filleted = fillet_polygon_2d(loop_raw, mandrel_bend_radius(dia_mm), closed=False, arc_segs=4)

    r_long_off = clear_cover_mm + dia_mm + 0.5 * d_cb_long + 3.0
    long_poly = offset_polygon_inward(nj_concrete_poly_yz, r_long_off)
    long_pts: list[tuple[float, float]] = []
    for k in range(len(long_poly)):
        a, b = long_poly[k], long_poly[(k + 1) % len(long_poly)]
        long_pts.append(a)
        seg_l = math.hypot(b[0] - a[0], b[1] - a[1])
        if seg_l > 210.0:
            n_sub = max(2, int(round(seg_l / 185.0)))
            for m in range(1, n_sub):
                t = m / n_sub
                long_pts.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))

    loop_line = LineString(loop_filleted)
    req_clear = 0.5 * (dia_mm + d_cb_long) + 3.0
    cx_p = sum(p[0] for p in long_poly) / max(1, len(long_poly))
    cz_p = sum(p[1] for p in long_poly) / max(1, len(long_poly))
    dedup_long: list[tuple[float, float]] = []
    for p in long_pts:
        py, pz = float(p[0]), float(p[1])
        for _ in range(35):
            if loop_line.distance(Point(py, pz)) >= req_clear:
                break
            vy, vz = cx_p - py, cz_p - pz
            vl = math.hypot(vy, vz)
            if vl < 1e-3:
                break
            py += (vy / vl) * 1.5
            pz += (vz / vl) * 1.5
        if loop_line.distance(Point(py, pz)) < req_clear - 0.5:
            continue
        if all(math.hypot(py - q[0], pz - q[1]) > 55.0 for q in dedup_long):
            dedup_long.append((round(py, 2), round(pz, 2)))
    return loop_filleted, dedup_long


def make_cambered_deck_transverse_bar_yz(
    half_W: float,
    half_CW: float,
    z_fn: Callable[[float], float],
    edge_cover_mm: float,
    dia_mm: int,
    *,
    hook_dz: float = 0.0,
) -> list[tuple[float, float]]:
    y_l = -half_W + edge_cover_mm + 0.5 * dia_mm
    y_r = +half_W - edge_cover_mm - 0.5 * dia_mm
    pts: list[tuple[float, float]] = []
    if abs(hook_dz) > 1.0:
        pts.append((y_l, z_fn(y_l) + hook_dz))
    for y in (y_l, -half_CW, 0.0, +half_CW, y_r):
        pts.append((float(y), float(z_fn(y))))
    if abs(hook_dz) > 1.0:
        pts.append((y_r, z_fn(y_r) + hook_dz))
    return pts


# -----------------------------------------------------------------------------
# AUTOMATED 3D CONTAINMENT + 3D CLASH QA VERIFIER
# -----------------------------------------------------------------------------

def _seg_seg_dist_3d(p1: np.ndarray, p2: np.ndarray, q1: np.ndarray, q2: np.ndarray) -> float:
    u, v, w = p2 - p1, q2 - q1, p1 - q1
    a, b, c = float(np.dot(u, u)), float(np.dot(u, v)), float(np.dot(v, v))
    d, e = float(np.dot(u, w)), float(np.dot(v, w))
    D, SMALL = a * c - b * b, 1e-9
    if D < SMALL:
        sc, tc = 0.0, (e / c) if c > SMALL else 0.0
    else:
        sc, tc = (b * e - c * d) / D, (a * e - b * d) / D
    if sc < 0.0:
        sc, tc = 0.0, (e / c) if c > SMALL else 0.0
    elif sc > 1.0:
        sc, tc = 1.0, ((e + b) / c) if c > SMALL else 0.0
    if tc < 0.0:
        tc = 0.0
        sc = max(0.0, min(1.0, (-d / a) if a > SMALL else 0.0))
    elif tc > 1.0:
        tc = 1.0
        sc = max(0.0, min(1.0, ((b - d) / a) if a > SMALL else 0.0))
    return float(np.linalg.norm(w + sc * u - tc * v))


def verify_3d_containment_and_clashes(
    bars: list[RebarBar3D],
    section_polygon_fn: Callable[[float], Polygon],
    x_bounds: tuple[float, float],
    *,
    cover_tolerance_mm: float = 3.0,
    min_expected_cover_mm: float = 38.0,
    clash_tol_mm: float = 0.5,
    skew_tan: float = 0.0,
) -> dict[str, Any]:
    x_min_c, x_max_c = x_bounds
    cos_skew = 1.0 / math.sqrt(1.0 + skew_tan * skew_tan) if abs(skew_tan) > 1e-9 else 1.0
    protrusions: list[dict[str, Any]] = []
    min_cover_by_mark: dict[str, float] = {}

    for b in bars:
        rad = 0.5 * b.dia_mm
        pts = b.pts_3d
        sample_pts: list[tuple[float, float, float]] = list(pts)
        for i in range(len(pts) - 1):
            p0, p1 = pts[i], pts[i + 1]
            L = math.sqrt((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2 + (p1[2] - p0[2]) ** 2)
            n_sub = max(1, int(L // 450.0))
            for k in range(1, n_sub):
                t = k / n_sub
                sample_pts.append((p0[0] + t * (p1[0] - p0[0]), p0[1] + t * (p1[1] - p0[1]), p0[2] + t * (p1[2] - p0[2])))
        for x, y, z in sample_pts:
            # Inverse-unshear into local deck/girder X for skewed bridges (exact affine inverse of x' = x + y*tan(skew))
            x_loc = x - y * skew_tan
            cx_clear = min(x_loc - x_min_c, x_max_c - x_loc) * cos_skew - rad
            poly = section_polygon_fn(x_loc)
            pt = Point(y, z)
            cyz_clear = (poly.exterior.distance(pt) - rad) if poly.contains(pt) else (-poly.exterior.distance(pt) - rad)
            eff_cov = min(cx_clear, cyz_clear)
            if eff_cov < min_cover_by_mark.get(b.mark, 1e9):
                min_cover_by_mark[b.mark] = round(eff_cov, 2)
            if eff_cov < 0.0 and len(protrusions) < 20:
                protrusions.append({"mark": b.mark, "component": b.component_id, "pt": (round(x, 1), round(y, 1), round(z, 1)), "clear_mm": round(eff_cov, 2)})

    seg_p1: list[np.ndarray] = []
    seg_p2: list[np.ndarray] = []
    seg_mid: list[np.ndarray] = []
    seg_hl: list[float] = []
    seg_bi: list[int] = []
    seg_mk: list[str] = []
    seg_d: list[float] = []

    MAX_CHUNK = 350.0
    for bi, b in enumerate(bars):
        pts = b.pts_3d
        for i in range(len(pts) - 1):
            a, c = np.array(pts[i], dtype=np.float64), np.array(pts[i + 1], dtype=np.float64)
            L = float(np.linalg.norm(c - a))
            if L < 1e-3:
                continue
            n_ch = max(1, int(math.ceil(L / MAX_CHUNK)))
            for k in range(n_ch):
                p1, p2 = a + (c - a) * (k / n_ch), a + (c - a) * ((k + 1) / n_ch)
                seg_p1.append(p1)
                seg_p2.append(p2)
                seg_mid.append(0.5 * (p1 + p2))
                seg_hl.append(0.5 * float(np.linalg.norm(p2 - p1)))
                seg_bi.append(bi)
                seg_mk.append(b.mark)
                seg_d.append(float(b.dia_mm))

    clashes: list[dict[str, Any]] = []
    if seg_mid:
        mids = np.vstack(seg_mid)
        tree = cKDTree(mids)
        pairs = tree.query_pairs(r=2.0 * max(seg_hl) + max(seg_d) + 5.0, output_type="ndarray")
        for idx_a, idx_b in pairs:
            ia, ib = int(idx_a), int(idx_b)
            if seg_bi[ia] == seg_bi[ib]:
                continue
            req = 0.5 * (seg_d[ia] + seg_d[ib]) - clash_tol_mm
            if float(np.linalg.norm(mids[ia] - mids[ib])) > (seg_hl[ia] + seg_hl[ib] + req):
                continue
            d3 = _seg_seg_dist_3d(seg_p1[ia], seg_p2[ia], seg_p1[ib], seg_p2[ib])
            if d3 < req:
                clashes.append({
                    "bar_a": seg_mk[ia],
                    "bar_b": seg_mk[ib],
                    "penetration_mm": round(0.5 * (seg_d[ia] + seg_d[ib]) - d3, 2),
                    "loc_mm": [round(float(v), 1) for v in (0.5 * (mids[ia] + mids[ib]))],
                })

    clashes_by_pair: dict[str, int] = {}
    for cl in clashes:
        pk = " <-> ".join(sorted([cl["bar_a"], cl["bar_b"]]))
        clashes_by_pair[pk] = clashes_by_pair.get(pk, 0) + 1

    return {
        "total_bars_checked": len(bars),
        "total_segments_checked": len(seg_p1),
        "protrusions_count": len(protrusions),
        "protrusions_sample": protrusions[:10],
        "clashes_count": len(clashes),
        "clashes_by_pair": clashes_by_pair,
        "clashes_sample": clashes[:15],
        "min_cover_by_mark_mm": min_cover_by_mark,
        "low_cover_warnings": {k: v for k, v in min_cover_by_mark.items() if v < (min_expected_cover_mm - cover_tolerance_mm)},
        "qa_3d_pass": (len(protrusions) == 0 and len(clashes) == 0),
    }


def build_bbs_summary(bars: list[RebarBar3D]) -> list[dict[str, Any]]:
    by_mark: dict[str, dict[str, Any]] = {}
    for b in bars:
        rec = by_mark.setdefault(b.mark, {
            "mark": b.mark, "component_id": b.component_id, "role": b.role,
            "dia_mm": b.dia_mm, "shape_code": b.shape_code, "spacing_note": b.spacing_note,
            "count": 0, "total_len_m": 0.0, "total_kg": 0.0, "cut_lens_mm": [],
        })
        rec["count"] += 1
        rec["total_len_m"] += b.cut_len_mm / 1000.0
        rec["total_kg"] += b.weight_kg
        rec["cut_lens_mm"].append(b.cut_len_mm)
    rows: list[dict[str, Any]] = []
    for rec in by_mark.values():
        avg_cut = sum(rec["cut_lens_mm"]) / max(1, len(rec["cut_lens_mm"]))
        mn, mx = min(rec["cut_lens_mm"]), max(rec["cut_lens_mm"])
        rows.append({
            "mark": rec["mark"], "component_id": rec["component_id"], "role": rec["role"],
            "dia_mm": rec["dia_mm"], "shape_code": rec["shape_code"], "spacing_note": rec["spacing_note"],
            "count": rec["count"], "avg_cut_mm": round(avg_cut, 0),
            "cut_range_mm": f"{int(round(mn))}" if abs(mx - mn) < 5 else f"{int(round(mn))}..{int(round(mx))}",
            "total_len_m": round(rec["total_len_m"], 2), "total_kg": round(rec["total_kg"], 1),
        })
    return rows
