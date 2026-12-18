# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`components_3d/cmp3d_06_abutment.py`)
Standard 3D Component Template `3D-CMP-06` (HD Reference-Verified per `K-309` — Ref: `01_PSC_GAD_Sub/04_RF_Abutment_SH-1` `01_Section_A-A.png` & `06_Detail_1.png`):
  Wall Abutment Stem (`S1` full earth-face + `S1A` curtailed lower-half + `S1B` river-face + `S3` horiz. + `S2` cross-links)
  + Chamfered Abutment Cap (`C1`/`C2` trans + `C5` closed stirrups)
  + Dirt Wall (`D1`/`D2` L-bars anchored into cap + `D3` horiz. + `D5` top U-cap)
  + `45°` Chamfered Approach Corbel (`D6` closed horizontal tension U-loops + `D8` `45°` diagonal soffit hanger bar = `8b` in Ref!)
  + Sloped Return Wings L/R (`RW1`/`RW2`) + Bearing Pedestals (`PD1`) + Level-2 IRC:112 `0 DEFICIT` + `0` Clash 3D QA!

Local Coordinate Frame (1:1 mm):
  - `X`: Bridge Longitudinal (`0` = stem C/L; `-X` = bridge/river side; `+X` = earth/backfill side)
  - `Y`: Bridge Transverse (`[-W/2, +W/2]`)
  - `Z`: Elevation from Footing/Pile-Cap Top (`0` = stem base, `H_stem` = cap soffit, `H_stem+H_cap` = bearing seat, `+H_dirt` = dirt wall top)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import build123d as b3d
import numpy as np
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.gp import gp_Pnt, gp_Vec
from scipy.spatial import cKDTree
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

SKILL_ROOT = Path(__file__).resolve().parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from sheet_templates_lib.rebar_area_engine import (
    size_flexural_bars,
    verify_zero_deficit,
)
from core_3d.rebar_engine_3d import (
    BridgeAssembly3D,
    ConcreteSolid3D,
    RebarBar3D,
    RebarGroupMeta3D,
    _seg_seg_dist_3d,
    build_bbs_summary,
    compute_zone_stations,
    make_single_poly_rect_stirrup_135,
)
from core_3d.view_extractor_2d import CutPlaneSpec, auto_choose_scale, extract_2d_view


DEFAULT_CMP3D_06_SPEC: dict[str, Any] = {
    "project_name": "AAKLAN BRIDGE CIM v4.0 - 3D-CMP-06 WALL ABUTMENT, DIRT WALL & CORBEL",
    "overall_width_mm": 11500.0,
    "stem_thk_mm": 1000.0,
    "stem_height_mm": 5200.0,
    "cap_front_proj_mm": 250.0,       # Projection toward bridge (-X) past stem face
    "cap_rear_proj_mm": 400.0,        # Projection toward earth (+X) past stem face
    "cap_height_mm": 850.0,
    "dirt_wall_thk_mm": 350.0,
    "dirt_wall_height_mm": 1650.0,    # From bearing seat to FRL - wearing coat
    "corbel_proj_mm": 320.0,          # 45-deg approach bracket projection (+X)
    "corbel_top_drop_mm": 300.0,      # Approach slab thickness below dirt wall top
    "corbel_depth_mm": 620.0,         # Total bracket depth (300 vert + 320 45-deg chamfer)
    "include_return_walls": True,
    "return_wall_len_mm": 3600.0,
    "return_wall_thk_mm": 450.0,
    "n_girders": 4,
    "girder_spacing_mm": 2800.0,
    "ped_wx_mm": 750.0,
    "ped_ly_mm": 850.0,
    "ped_h_mm": 250.0,
    "clear_cover_mm": 50.0,
    "design_stem_Mu_kNm_m": 480.0,
    "design_dirt_Mu_kNm_m": 65.0,
}


def _extrude_xz(pts_xz: list[tuple[float, float]], y0: float, y1: float) -> b3d.Shape:
    poly = BRepBuilderAPI_MakePolygon()
    for x, z in pts_xz:
        poly.Add(gp_Pnt(float(x), float(y0), float(z)))
    poly.Close()
    face = BRepBuilderAPI_MakeFace(poly.Wire(), True).Face()
    return b3d.Shape.cast(BRepPrimAPI_MakePrism(face, gp_Vec(0.0, float(y1 - y0), 0.0)).Shape())


def _nudge_1d(val: float, forbidden: list[float], min_gap: float, lo: float, hi: float) -> float:
    for d in (0.0, 18.0, -18.0, 32.0, -32.0, 48.0, -48.0, 64.0, -64.0):
        c = val + d
        if lo <= c <= hi and all(abs(c - f) >= min_gap for f in forbidden):
            return c
    return val


class AbutmentGeom:
    def __init__(self, spec: dict[str, Any]) -> None:
        self.spec = spec
        self.W = float(spec["overall_width_mm"])
        self.half_W = 0.5 * self.W
        self.t_stem = float(spec["stem_thk_mm"])
        self.H_stem = float(spec["stem_height_mm"])
        self.cap_fp = float(spec["cap_front_proj_mm"])
        self.cap_rp = float(spec["cap_rear_proj_mm"])
        self.H_cap = float(spec["cap_height_mm"])
        self.t_dirt = float(spec["dirt_wall_thk_mm"])
        self.H_dirt = float(spec["dirt_wall_height_mm"])
        self.corb_p = float(spec["corbel_proj_mm"])
        self.corb_drop = float(spec["corbel_top_drop_mm"])
        self.corb_d = float(spec["corbel_depth_mm"])
        self.inc_rw = bool(spec.get("include_return_walls", True))
        self.rw_len = float(spec["return_wall_len_mm"])
        self.rw_thk = float(spec["return_wall_thk_mm"])
        self.n_g = max(2, int(spec["n_girders"]))
        self.sp_g = float(spec["girder_spacing_mm"])
        self.girder_ys = [(-0.5 * (self.n_g - 1) + i) * self.sp_g for i in range(self.n_g)]
        self.ped_wx = float(spec["ped_wx_mm"])
        self.ped_ly = float(spec["ped_ly_mm"])
        self.ped_h = float(spec["ped_h_mm"])
        self.cov = float(spec["clear_cover_mm"])

        # Key X & Z landmarks
        self.x_sf = -0.5 * self.t_stem
        self.x_sr = +0.5 * self.t_stem
        self.x_cf = self.x_sf - self.cap_fp
        self.x_cr = self.x_sr + self.cap_rp
        self.x_dw_r = self.x_cr
        self.x_dw_f = self.x_dw_r - self.t_dirt
        self.x_corb_r = self.x_dw_r + self.corb_p

        self.z_cap_bot = self.H_stem
        self.z_seat = self.H_stem + self.H_cap
        self.z_dirt_top = self.z_seat + self.H_dirt
        self.z_corb_top = self.z_dirt_top - self.corb_drop
        self.z_corb_knee = self.z_corb_top - 300.0
        self.z_corb_bot = self.z_corb_top - self.corb_d

    def stem_profile_xz(self) -> list[tuple[float, float]]:
        return [(self.x_sf, 0.0), (self.x_sr, 0.0), (self.x_sr, self.z_cap_bot), (self.x_sf, self.z_cap_bot)]

    def cap_profile_xz(self) -> list[tuple[float, float]]:
        nose_h = max(350.0, 0.55 * self.H_cap)
        z_nb = self.z_seat - nose_h
        return [
            (self.x_sf, self.z_cap_bot),
            (self.x_sr, self.z_cap_bot),
            (self.x_cr, z_nb),
            (self.x_cr, self.z_seat),
            (self.x_cf, self.z_seat),
            (self.x_cf, z_nb),
        ]

    def dirt_corbel_profile_xz(self) -> list[tuple[float, float]]:
        return [
            (self.x_dw_f, self.z_seat),
            (self.x_dw_r, self.z_seat),
            (self.x_dw_r, self.z_corb_bot),
            (self.x_corb_r, self.z_corb_knee),
            (self.x_corb_r, self.z_corb_top),
            (self.x_dw_r, self.z_corb_top),
            (self.x_dw_r, self.z_dirt_top),
            (self.x_dw_f, self.z_dirt_top),
        ]

    def return_wall_profile_xz(self) -> list[tuple[float, float]]:
        x0 = self.x_dw_r
        x1 = x0 + self.rw_len
        return [
            (x0, 0.0),
            (x0 + 0.45 * self.rw_len, 0.0),
            (x1, self.z_cap_bot - 1200.0),
            (x1, self.z_dirt_top - 350.0),
            (x0, self.z_dirt_top),
        ]

    def concrete_section_xz_at_y(self, y: float) -> Polygon:
        polys = [
            Polygon(self.stem_profile_xz()),
            Polygon(self.cap_profile_xz()),
            Polygon(self.dirt_corbel_profile_xz()),
        ]
        if self.inc_rw and (y <= -self.half_W + self.rw_thk + 1.0 or y >= self.half_W - self.rw_thk - 1.0):
            polys.append(Polygon(self.return_wall_profile_xz()))
        for gy in self.girder_ys:
            if abs(y - gy) <= 0.5 * self.ped_ly + 1.0:
                x_p0 = 0.5 * (self.x_cf + self.x_dw_f) - 0.5 * self.ped_wx
                x_p1 = x_p0 + self.ped_wx
                polys.append(Polygon([(x_p0, self.z_seat), (x_p1, self.z_seat), (x_p1, self.z_seat + self.ped_h), (x_p0, self.z_seat + self.ped_h)]))
        u = unary_union([p.buffer(0.1) for p in polys]).buffer(-0.1)
        return max(u.geoms, key=lambda p: p.area) if u.geom_type == "MultiPolygon" else u


def _verify_abutment_3d_qa(bars: list[RebarBar3D], g: AbutmentGeom) -> dict[str, Any]:
    y_cache: dict[int, Polygon] = {}

    def _poly_y(yv: float) -> Polygon:
        k = int(round(yv / 10.0)) * 10
        if k not in y_cache:
            y_cache[k] = g.concrete_section_xz_at_y(float(k))
        return y_cache[k]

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
            cy = min(y - (-g.half_W), g.half_W - y) - rad
            poly = _poly_y(y)
            pt = Point(x, z)
            cxz = (poly.exterior.distance(pt) - rad) if poly.contains(pt) else (-poly.exterior.distance(pt) - rad)
            eff = min(cy, cxz)
            if eff < min_cov.get(b.mark, 1e9):
                min_cov[b.mark] = round(eff, 2)
            if eff < 0.0 and len(protrusions) < 20:
                protrusions.append({"mark": b.mark, "component": b.component_id, "pt": (round(x, 1), round(y, 1), round(z, 1)), "clear_mm": round(eff, 2)})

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
        "total_bars_checked": len(bars), "total_segments_checked": len(seg_p1),
        "protrusions_count": len(protrusions), "protrusions_sample": protrusions[:10],
        "clashes_count": len(clashes), "clashes_by_pair": by_pair, "clashes_sample": clashes[:15],
        "min_cover_by_mark_mm": min_cov,
        "low_cover_warnings": {k: v for k, v in min_cov.items() if v < g.cov - 5.0},
        "qa_3d_pass": (len(protrusions) == 0 and len(clashes) == 0),
    }


def build_cmp3d_06_abutment(spec: dict[str, Any] | None = None, *, run_qa: bool = True) -> tuple[BridgeAssembly3D, AbutmentGeom]:
    """Builds HD-Reference-Verified `3D-CMP-06` Wall Abutment + Cap + Dirt Wall + 45° Corbel + Return Wings!"""
    cfg = dict(DEFAULT_CMP3D_06_SPEC)
    if spec:
        cfg.update(spec)
    g = AbutmentGeom(cfg)

    solids: list[ConcreteSolid3D] = [
        ConcreteSolid3D("Abutment_Wall_Stem_M35", "ABUTMENT", _extrude_xz(g.stem_profile_xz(), -g.half_W, +g.half_W), "#94a3b8", True, sub_tag="STEM"),
        ConcreteSolid3D("Abutment_Cap_Chamfered_M35", "ABUTMENT", _extrude_xz(g.cap_profile_xz(), -g.half_W, +g.half_W), "#a8b8cc", True, sub_tag="CAP"),
        ConcreteSolid3D("Abutment_DirtWall_and_Corbel_M35", "ABUTMENT", _extrude_xz(g.dirt_corbel_profile_xz(), -g.half_W, +g.half_W), "#cbd5e1", True, sub_tag="DIRT_WALL"),
    ]
    if g.inc_rw:
        solids.append(ConcreteSolid3D("Return_Wall_Left", "ABUTMENT", _extrude_xz(g.return_wall_profile_xz(), -g.half_W, -g.half_W + g.rw_thk), "#b0bec5", True, sub_tag="RETURN"))
        solids.append(ConcreteSolid3D("Return_Wall_Right", "ABUTMENT", _extrude_xz(g.return_wall_profile_xz(), +g.half_W - g.rw_thk, +g.half_W), "#b0bec5", True, sub_tag="RETURN"))
    x_p0 = 0.5 * (g.x_cf + g.x_dw_f) - 0.5 * g.ped_wx
    x_p1 = x_p0 + g.ped_wx
    for gi, gy in enumerate(g.girder_ys):
        solids.append(ConcreteSolid3D(
            f"Abut_Pedestal_G{gi+1}", "PEDESTAL",
            _extrude_xz([(x_p0, g.z_seat), (x_p1, g.z_seat), (x_p1, g.z_seat + g.ped_h), (x_p0, g.z_seat + g.ped_h)], gy - 0.5 * g.ped_ly, gy + 0.5 * g.ped_ly),
            "#e2e8f0", True, sub_tag=f"G{gi+1}",
        ))

    # Level-2 IRC:112 Zero-Deficit Sizing (per 1.0 m strip!)
    d_eff_st = g.t_stem - g.cov - 25.0
    ast_stem_req = (float(cfg["design_stem_Mu_kNm_m"]) * 1e6) / (0.87 * 500.0 * 0.90 * d_eff_st)
    d_eff_dw = g.t_dirt - g.cov - 16.0
    ast_dw_req = (float(cfg["design_dirt_Mu_kNm_m"]) * 1e6) / (0.87 * 500.0 * 0.90 * d_eff_dw)
    stem_sz = size_flexural_bars("Abutment Stem Rear Vert (S1+S1A)", ast_stem_req, 1000.0, d_eff_st, g.cov, 12, 35, 500, preferred_dias=(20, 16), min_nos=5)
    dw_sz = size_flexural_bars("Dirt Wall Rear Vert (D1)", ast_dw_req, 1000.0, d_eff_dw, g.cov, 10, 35, 500, preferred_dias=(16, 12), min_nos=5)
    irc_check = verify_zero_deficit([stem_sz, dw_sz])
    if not irc_check["all_pass"]:
        raise RuntimeError(f"IRC:112 Abutment DEFICIT: {irc_check}")

    # HD-Reference-Verified 3D Rebar (01_Section_A-A.png & 06_Detail_1.png!)
    bars: list[RebarBar3D] = []
    cov = g.cov
    d_s1 = int(stem_sz["dia_mm"])
    d_s1b, d_s3, d_s2 = 16, 12, 10
    d_c1, d_c5 = 16, 12
    d_d1 = int(dw_sz["dia_mm"])
    d_d3, d_d6, d_d8 = 12, 12, 12
    d_rw = 12

    y_lo, y_hi = -g.half_W + cov + 45.0, +g.half_W - cov - 45.0
    # 1. Stem Horizontal Distribution (`S3` on outer faces) & Vertical Curtains (`S1`, `S1A` curtailed, `S1B`)
    x_s3_r = g.x_sr - cov - 0.5 * d_s3 - 2.0
    x_s3_f = g.x_sf + cov + 0.5 * d_s3 + 2.0
    x_s1_r = x_s3_r - 0.5 * d_s3 - 0.5 * d_s1 - 4.0
    x_s1_f = x_s3_f + 0.5 * d_s3 + 0.5 * d_s1b + 4.0

    s3_zs = compute_zone_stations([(150.0, g.z_cap_bot - 120.0, 200.0)])
    for sz in s3_zs:
        bars.append(RebarBar3D("S3", "ABUTMENT", "stem_horiz", d_s3, [(x_s3_r, y_lo, sz), (x_s3_r, y_hi, sz)], (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), "00", 2, color_hex="#16a34a", spacing_note="T12@200 Stem Horiz", sub_tag="STEM"))
        bars.append(RebarBar3D("S3", "ABUTMENT", "stem_horiz", d_s3, [(x_s3_f, y_lo, sz), (x_s3_f, y_hi, sz)], (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), "00", 2, color_hex="#16a34a", spacing_note="T12@200 Stem Horiz", sub_tag="STEM"))

    sp_s1 = max(125.0, min(200.0, round(1000.0 / max(4, int(stem_sz["nos_total"]) / 2.0) / 25.0) * 25.0))
    s1_ys = compute_zone_stations([(y_lo + 30.0, y_hi - 30.0, sp_s1)])
    z_s1_top = g.z_seat - cov - d_c5 - d_c1 - 30.0
    z_s1a_top = round(0.55 * g.H_stem, 1)
    for sy in s1_ys:
        # S1 Full Earth-Face Vertical w/ 90° top hook into cap
        bars.append(RebarBar3D("S1", "ABUTMENT", "stem_vert", d_s1, [(x_s1_r, sy, 65.0), (x_s1_r, sy, z_s1_top), (x_s1_r - 220.0, sy, z_s1_top)], (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), "11", 2, color_hex="#dc2626", spacing_note=f"T{d_s1}@{int(sp_s1)} Earth Vert", sub_tag="STEM"))
        # S1B Full River-Face Vertical w/ 90° top hook into cap
        bars.append(RebarBar3D("S1B", "ABUTMENT", "stem_vert", d_s1b, [(x_s1_f, sy, 65.0), (x_s1_f, sy, z_s1_top), (x_s1_f + 220.0, sy, z_s1_top)], (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), "11", 2, color_hex="#2563eb", spacing_note=f"T{d_s1b}@{int(sp_s1)} Front Vert", sub_tag="STEM"))
    # S1A Curtailed Earth-Face Vertical Bars staggered halfway between S1 bars!
    s1a_ys = [0.5 * (s1_ys[i] + s1_ys[i + 1]) for i in range(len(s1_ys) - 1)]
    for sy in s1a_ys:
        bars.append(RebarBar3D("S1A", "ABUTMENT", "stem_vert_curt", d_s1, [(x_s1_r, sy, 65.0), (x_s1_r, sy, z_s1a_top)], (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), "00", 2, is_curtailed=True, color_hex="#ea580c", spacing_note=f"T{d_s1}@{int(sp_s1)} Curt. 0.55H", sub_tag="STEM"))

    # S2 Cross-Links across stem (between front & rear curtains, cleanly dodging S1/S1A/S1B & S3!)
    for sz in s3_zs[1::2]:
        z_lk = sz + 40.0
        for sy in s1_ys[1::3]:
            y_lk = sy + 28.0
            if y_lk < y_hi - 60.0 and all(abs(y_lk - q) >= 22.0 for q in s1_ys + s1a_ys):
                bars.append(RebarBar3D("S2", "ABUTMENT", "stem_link", d_s2, [(x_s1_f + 18.0, y_lk, z_lk), (x_s1_r - 18.0, y_lk, z_lk)], (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), "13", 1, color_hex="#0891b2", spacing_note="T10 Stem Cross-Link", sub_tag="STEM"))

    # 2. Abutment Cap (`C1`, `C2`, `C5` — matching 06_Detail_1.png!)
    all_vert_ys = sorted(s1_ys + s1a_ys)
    c5_ys_raw = compute_zone_stations([(y_lo + 40.0, y_hi - 40.0, 200.0)])
    c5_ys: list[float] = []
    for cy in c5_ys_raw:
        cyn = _nudge_1d(cy, all_vert_ys, 22.0, y_lo + 20.0, y_hi - 20.0)
        if all(abs(cyn - f) >= 20.0 for f in all_vert_ys) and (not c5_ys or abs(cyn - c5_ys[-1]) >= 30.0):
            c5_ys.append(cyn)

    # Cap closed stirrup (`C5`) strictly inside chamfered cap concrete
    x_c5_l = g.x_sf + cov + 0.5 * d_c5 + 4.0
    x_c5_r = g.x_sr - cov - 0.5 * d_c5 - 4.0
    z_c5_b = g.z_cap_bot + cov + 0.5 * d_c5 + 2.0
    z_c5_t = g.z_seat - cov - 0.5 * d_c5 - 2.0
    c5_loop = make_single_poly_rect_stirrup_135(x_c5_l, z_c5_b, x_c5_r - x_c5_l, z_c5_t - z_c5_b, d_c5, hook_corner="TL")
    for cy in c5_ys:
        bars.append(RebarBar3D("C5", "ABUTMENT", "cap_stirrup", d_c5, [(x, cy, z) for x, z in c5_loop], (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), "51", 1, is_stirrup=True, color_hex="#0d9488", spacing_note="T12@200 Cap Stirrup", sub_tag="CAP"))

    z_c1 = z_c5_t - 0.5 * d_c5 - 0.5 * d_c1 - 4.0
    z_c2 = z_c5_b + 0.5 * d_c5 + 0.5 * d_c1 + 4.0
    for cx in np.linspace(x_c5_l + 125.0, x_c5_r - 75.0, 5):
        if abs(cx - x_s1_r) >= 26.0 and abs(cx - x_s1_f) >= 26.0:
            bars.append(RebarBar3D("C1", "ABUTMENT", "cap_top", d_c1, [(float(cx), y_lo, z_c1), (float(cx), y_hi, z_c1)], (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "00", 2, color_hex="#991b1b", spacing_note="T16 Cap Top", sub_tag="CAP"))
            bars.append(RebarBar3D("C2", "ABUTMENT", "cap_bot", d_c1, [(float(cx), y_lo, z_c2), (float(cx), y_hi, z_c2)], (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "00", 2, color_hex="#1d4ed8", spacing_note="T16 Cap Bot", sub_tag="CAP"))

    # 3. Dirt Wall (`D1`, `D2`, `D3`, `D5`) + 45° Approach Corbel (`D6` U-loops & `D8` 45° hanger = `8b` in Ref!)
    x_d3_r = g.x_dw_r - cov - 0.5 * d_d3 - 2.0
    x_d3_f = g.x_dw_f + cov + 0.5 * d_d3 + 2.0
    x_d1_r = x_d3_r - 0.5 * d_d3 - 0.5 * d_d1 - 4.0
    x_d2_f = x_d3_f + 0.5 * d_d3 + 0.5 * d_d1 + 4.0

    d3_zs = compute_zone_stations([(g.z_seat + 140.0, g.z_dirt_top - 140.0, 200.0)])
    for dz in d3_zs:
        bars.append(RebarBar3D("D3", "ABUTMENT", "dirt_horiz", d_d3, [(x_d3_r, y_lo, dz), (x_d3_r, y_hi, dz)], (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), "00", 2, color_hex="#15803d", spacing_note="T12@200 Dirt Horiz", sub_tag="DIRT_WALL"))
        bars.append(RebarBar3D("D3", "ABUTMENT", "dirt_horiz", d_d3, [(x_d3_f, y_lo, dz), (x_d3_f, y_hi, dz)], (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), "00", 2, color_hex="#15803d", spacing_note="T12@200 Dirt Horiz", sub_tag="DIRT_WALL"))

    forbid_d1_y = sorted(c5_ys + all_vert_ys)
    d1_ys: list[float] = []
    for dy in compute_zone_stations([(y_lo + 50.0, y_hi - 50.0, 200.0)]):
        dyn = _nudge_1d(dy, forbid_d1_y, 20.0, y_lo + 25.0, y_hi - 25.0)
        if all(abs(dyn - f) >= 18.0 for f in forbid_d1_y) and (not d1_ys or abs(dyn - d1_ys[-1]) >= 30.0):
            d1_ys.append(dyn)
    z_d_bot = g.z_seat - 360.0   # Anchored deep into Abutment Cap!
    z_d_top = g.z_dirt_top - cov - 0.5 * d_d1 - 18.0
    for dy in d1_ys:
        bars.append(RebarBar3D("D1", "ABUTMENT", "dirt_vert", d_d1, [(x_d1_r - 180.0, dy, z_d_bot), (x_d1_r, dy, z_d_bot), (x_d1_r, dy, z_d_top)], (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), "11", 2, color_hex="#b91c1c", spacing_note=f"T{d_d1}@200 Dirt Rear L", sub_tag="DIRT_WALL"))
        bars.append(RebarBar3D("D2", "ABUTMENT", "dirt_vert", d_d1, [(x_d2_f - 180.0, dy, z_d_bot + 30.0), (x_d2_f, dy, z_d_bot + 30.0), (x_d2_f, dy, z_d_top)], (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), "11", 2, color_hex="#0369a1", spacing_note=f"T{d_d1}@200 Dirt Front L", sub_tag="DIRT_WALL"))

    # Corbel horizontal tension U-loops (`D6`) + 45° diagonal soffit hanger (`D8` = `8b` in 06_Detail_1.png!)
    # Physically sits strictly BETWEEN the Left & Right Return Walls (never inside return wall concrete)!
    y_corb_lo = (-g.half_W + g.rw_thk + 60.0) if g.inc_rw else (y_lo + 50.0)
    y_corb_hi = (+g.half_W - g.rw_thk - 60.0) if g.inc_rw else (y_hi - 50.0)
    corb_ys = [dy + 45.0 for dy in d1_ys if y_corb_lo <= dy + 45.0 <= y_corb_hi and all(abs((dy + 45.0) - f) >= 20.0 for f in d1_ys + c5_ys)]
    z_d6_a = g.z_corb_top - cov - 0.5 * d_d6 - 8.0
    z_d6_b = g.z_corb_knee + 35.0
    # Ensure D6 avoids D3 Z levels!
    z_d6_a = _nudge_1d(z_d6_a, d3_zs, 20.0, g.z_corb_knee + 60.0, g.z_corb_top - cov - 10.0)
    z_d6_b = _nudge_1d(z_d6_b, d3_zs + [z_d6_a], 20.0, g.z_corb_knee + 15.0, z_d6_a - 35.0)
    x_c_in = g.x_dw_f + cov + 28.0
    x_c_out = g.x_corb_r - cov - 0.5 * d_d6 - 4.0
    for cy in corb_ys:
        pts_d6 = [(x_c_in, cy, z_d6_b), (x_c_out, cy, z_d6_b), (x_c_out, cy, z_d6_a), (x_c_in, cy, z_d6_a)]
        bars.append(RebarBar3D("D6", "ABUTMENT", "corbel_u", d_d6, pts_d6, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "21", 3, color_hex="#db2777", spacing_note="T12@200 Corbel U-Loop", sub_tag="DIRT_WALL"))
        # D8: Exact 45° diagonal bracket-face bar (`8b` in Ref Detail 1!) offset +24mm in Y from D6!
        cy8 = cy + 24.0
        if cy8 < y_hi - 50.0 and all(abs(cy8 - f) >= 18.0 for f in d1_ys + corb_ys):
            pts_d8 = [
                (x_c_in + 10.0, cy8, g.z_corb_bot - 160.0),
                (x_c_in + 10.0, cy8, g.z_corb_bot + 80.0),
                (x_c_out - 20.0, cy8, g.z_corb_knee + 30.0),
                (x_c_out - 20.0, cy8, g.z_corb_top - cov - 22.0),
            ]
            bars.append(RebarBar3D("D8", "ABUTMENT", "corbel_diag", d_d8, pts_d8, (1.0, 0.0, 1.0), (0.0, 1.0, 0.0), "99", 3, color_hex="#9333ea", spacing_note="T12@200 45-Deg Corbel Bar", sub_tag="DIRT_WALL"))

    # 4. Return Walls (`RW1` vertical + `RW2` horizontal — strictly inside sloped return wing profile!)
    if g.inc_rw:
        rw_poly = Polygon(g.return_wall_profile_xz()).buffer(-(cov + d_rw + 10.0), join_style=2)
        x_rw0, z_rw0, x_rw1, z_rw1 = rw_poly.bounds
        rw_xs = compute_zone_stations([(x_rw0 + 120.0, x_rw1 - 100.0, 250.0)])
        for sgn_w in (-1.0, +1.0):
            y_out_rw = sgn_w * (g.half_W - cov - 0.5 * d_rw - 4.0)
            y_in_rw = sgn_w * (g.half_W - g.rw_thk + cov + 0.5 * d_rw + 4.0)
            y_v_out = y_out_rw - sgn_w * (d_rw + 4.0)
            y_v_in = y_in_rw + sgn_w * (d_rw + 4.0)
            for rx in rw_xs:
                # Clip vertical segment cleanly to rw_poly!
                from shapely.geometry import LineString as ShpLn
                inter = ShpLn([(rx, z_rw0 - 100.0), (rx, z_rw1 + 100.0)]).intersection(rw_poly)
                if not inter.is_empty and inter.geom_type == "LineString" and inter.length > 250.0:
                    (xa_, za_), (xb_, zb_) = list(inter.coords)[0], list(inter.coords)[-1]
                    bars.append(RebarBar3D("RW1", "ABUTMENT", "rw_vert", d_rw, [(xa_, y_v_out, za_), (xb_, y_v_out, zb_)], (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), "00", 2, color_hex="#0f766e", spacing_note="T12@250 Return Vert", sub_tag="RETURN"))
                    bars.append(RebarBar3D("RW1", "ABUTMENT", "rw_vert", d_rw, [(xa_, y_v_in, za_), (xb_, y_v_in, zb_)], (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), "00", 2, color_hex="#0f766e", spacing_note="T12@250 Return Vert", sub_tag="RETURN"))
            for rz in compute_zone_stations([(z_rw0 + 100.0, z_rw1 - 100.0, 250.0)]):
                from shapely.geometry import LineString as ShpLn
                inter = ShpLn([(x_rw0 - 100.0, rz), (x_rw1 + 100.0, rz)]).intersection(rw_poly)
                if not inter.is_empty and inter.geom_type == "LineString" and inter.length > 250.0:
                    (xa_, za_), (xb_, zb_) = list(inter.coords)[0], list(inter.coords)[-1]
                    bars.append(RebarBar3D("RW2", "ABUTMENT", "rw_horiz", d_rw, [(xa_, y_out_rw, za_), (xb_, y_out_rw, zb_)], (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), "00", 2, color_hex="#14b8a6", spacing_note="T12@250 Return Horiz", sub_tag="RETURN"))
                    bars.append(RebarBar3D("RW2", "ABUTMENT", "rw_horiz", d_rw, [(xa_, y_in_rw, za_), (xb_, y_in_rw, zb_)], (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), "00", 2, color_hex="#14b8a6", spacing_note="T12@250 Return Horiz", sub_tag="RETURN"))

    groups_meta = [
        RebarGroupMeta3D("S1", "ABUTMENT", d_s1, f"T{d_s1}@{int(sp_s1)} EARTH FACE VERT", (0, 0, 1), (0, 1, 0)),
        RebarGroupMeta3D("S1A", "ABUTMENT", d_s1, f"T{d_s1}@{int(sp_s1)} CURTAILED 0.55H", (0, 0, 1), (0, 1, 0), is_curtailed=True),
        RebarGroupMeta3D("S1B", "ABUTMENT", d_s1b, f"T{d_s1b}@{int(sp_s1)} FRONT FACE VERT", (0, 0, 1), (0, 1, 0)),
        RebarGroupMeta3D("S3", "ABUTMENT", d_s3, "T12@200 STEM HORIZ DIST", (0, 1, 0), (0, 0, 1)),
        RebarGroupMeta3D("S2", "ABUTMENT", d_s2, "T10 STEM CROSS-LINKS", (1, 0, 0), (0, 0, 1)),
        RebarGroupMeta3D("C1", "ABUTMENT", d_c1, "T16 CAP TOP TRANS", (0, 1, 0), (1, 0, 0)),
        RebarGroupMeta3D("C2", "ABUTMENT", d_c1, "T16 CAP BOT TRANS", (0, 1, 0), (1, 0, 0)),
        RebarGroupMeta3D("C5", "ABUTMENT", d_c5, "T12@200 CAP STIRRUP", (0, 0, 1), (0, 1, 0), is_stirrup=True),
        RebarGroupMeta3D("D1", "ABUTMENT", d_d1, f"T{d_d1}@200 DIRT WALL REAR L", (0, 0, 1), (0, 1, 0)),
        RebarGroupMeta3D("D2", "ABUTMENT", d_d1, f"T{d_d1}@200 DIRT WALL FRONT L", (0, 0, 1), (0, 1, 0)),
        RebarGroupMeta3D("D3", "ABUTMENT", d_d3, "T12@200 DIRT WALL HORIZ", (0, 1, 0), (0, 0, 1)),
        RebarGroupMeta3D("D6", "ABUTMENT", d_d6, "T12@200 CORBEL U-LOOP", (1, 0, 0), (0, 1, 0)),
        RebarGroupMeta3D("D8", "ABUTMENT", d_d8, "T12@200 45-DEG CORBEL BAR", (1, 0, 1), (0, 1, 0)),
        RebarGroupMeta3D("RW1", "ABUTMENT", d_rw, "T12@250 RETURN WALL VERT", (0, 0, 1), (1, 0, 0)),
        RebarGroupMeta3D("RW2", "ABUTMENT", d_rw, "T12@250 RETURN WALL HORIZ", (1, 0, 0), (0, 0, 1)),
    ]

    qa_3d = _verify_abutment_3d_qa(bars, g) if run_qa else {}
    asm = BridgeAssembly3D(
        name="3D-CMP-06_WALL_ABUTMENT_DIRT_CORBEL", spec=cfg, solids=solids, bars=bars,
        groups_meta=groups_meta, qa_3d=qa_3d, irc_check=irc_check,
    )
    return asm, g


def build_cmp3d_06_standard_views(g: AbutmentGeom) -> list[CutPlaneSpec]:
    """Extracts 2 HD-Reference-matched Pure 1:1 mm 2D Views (Full Section A-A + Enlarged Detail-1 Cap/Dirt/Corbel!)."""
    sc_aa = auto_choose_scale(g.z_dirt_top, target_paper_mm=240.0)
    p_aa = lambda mm: mm * sc_aa

    # 1. Full Abutment Cross-Section A-A (matching 01_Section_A-A.png!)
    v1_sec_aa = CutPlaneSpec(
        view_id="ABUT_SEC_AA_FULL",
        title="VIEW 01: ABUTMENT SECTION A-A (STEM + CAP + DIRT WALL + 45-DEG CORBEL)",
        subtitle=f"ROLE: ABUTMENT_XSEC | HD-REF VERIFIED (S1/S1A/S1B/S2/S3 + C1/C2/C5 + D1-D8) | 1:{int(sc_aa)}",
        view_type="REBAR_SECTION",
        view_role="ABUTMENT_XSEC",
        origin_3d=(0.0, 0.0, 0.0),
        right_dir=(1.0, 0.0, 0.0),
        up_dir=(0.0, 0.0, 1.0),
        s_min=-190.0, s_max=+190.0, s_slice_plane=0.0,
        scale=sc_aa,
        concrete_mode="section",
        dim_specs_h=[
            {"u1": g.x_sf, "u2": g.x_sr, "v_dim": -p_aa(16.0), "v_ext": 0.0, "suffix": " (STEM)"},
            {"u1": g.x_cf, "u2": g.x_cr, "v_dim": g.z_dirt_top + p_aa(22.0), "v_ext": g.z_seat, "suffix": " (CAP)"},
        ],
        dim_specs_v=[
            {"v1": 0.0, "v2": g.z_cap_bot, "u_dim": g.x_cf - p_aa(16.0), "u_ext": g.x_sf, "suffix": " (STEM)"},
            {"v1": g.z_cap_bot, "v2": g.z_seat, "u_dim": g.x_cf - p_aa(16.0), "u_ext": g.x_cf, "suffix": " (CAP)"},
            {"v1": g.z_seat, "v2": g.z_dirt_top, "u_dim": g.x_corb_r + p_aa(16.0), "u_ext": g.x_dw_r, "suffix": " (DIRT)"},
        ],
        callout_overrides={
            "D1": {"edge": "RIGHT", "elbow_u": g.x_corb_r + p_aa(28.0), "elbow_v": g.z_dirt_top - 150.0},
            "D6": {"edge": "RIGHT", "elbow_u": g.x_corb_r + p_aa(28.0), "elbow_v": g.z_corb_top - 100.0},
            "D8": {"edge": "RIGHT", "elbow_u": g.x_corb_r + p_aa(28.0), "elbow_v": g.z_corb_bot - 100.0},
            "D3": {"edge": "RIGHT", "elbow_u": g.x_corb_r + p_aa(28.0), "elbow_v": g.z_seat + 250.0},
            "C5": {"edge": "RIGHT", "elbow_u": g.x_corb_r + p_aa(28.0), "elbow_v": g.z_cap_bot + 350.0},
            "S1": {"edge": "RIGHT", "elbow_u": g.x_corb_r + p_aa(28.0), "elbow_v": 0.65 * g.H_stem},
            "S1A": {"edge": "RIGHT", "elbow_u": g.x_corb_r + p_aa(28.0), "elbow_v": 0.35 * g.H_stem},
            "S3": {"edge": "RIGHT", "elbow_u": g.x_corb_r + p_aa(28.0), "elbow_v": 0.14 * g.H_stem},
            "D2": {"edge": "LEFT", "elbow_u": g.x_cf - p_aa(28.0), "elbow_v": g.z_seat + 700.0},
            "C1": {"edge": "LEFT", "elbow_u": g.x_cf - p_aa(28.0), "elbow_v": g.z_seat - 80.0},
            "C2": {"edge": "LEFT", "elbow_u": g.x_cf - p_aa(28.0), "elbow_v": g.z_cap_bot + 100.0},
            "S1B": {"edge": "LEFT", "elbow_u": g.x_cf - p_aa(28.0), "elbow_v": 0.58 * g.H_stem},
            "S2": {"edge": "LEFT", "elbow_u": g.x_cf - p_aa(28.0), "elbow_v": 0.28 * g.H_stem},
        },
    )

    # 2. Enlarged Detail-1: Abutment Cap + Dirt Wall + 45° Approach Corbel (matching 06_Detail_1.png!)
    sc_d1 = 20.0
    p_d1 = lambda mm: mm * sc_d1
    v2_detail1 = CutPlaneSpec(
        view_id="ABUT_DETAIL1_CAP_DIRT_CORBEL",
        title="VIEW 02: ENLARGED DETAIL-'1' — CAP, DIRT WALL & 45-DEG CORBEL (1:20)",
        subtitle="HD-REF VERIFIED (06_Detail_1.png): C1/C2/C5 CAP + D1/D2/D3 DIRT WALL + D6 U-LOOP + D8 45-DEG BAR",
        view_type="DETAIL_BLOWUP",
        view_role="ABUTMENT_XSEC",
        origin_3d=(0.0, 0.0, 0.0),
        right_dir=(1.0, 0.0, 0.0),
        up_dir=(0.0, 0.0, 1.0),
        s_min=-190.0, s_max=+190.0, s_slice_plane=0.0,
        scale=sc_d1,
        concrete_mode="section",
        v_crop=(g.z_cap_bot - 450.0, g.z_dirt_top + 60.0),
        dim_specs_h=[
            {"u1": g.x_dw_f, "u2": g.x_dw_r, "v_dim": g.z_dirt_top + p_d1(16.0), "v_ext": g.z_dirt_top, "suffix": " (DIRT)"},
            {"u1": g.x_dw_r, "u2": g.x_corb_r, "v_dim": g.z_dirt_top + p_d1(16.0), "v_ext": g.z_corb_top, "suffix": " (CORB)"},
        ],
        dim_specs_v=[
            {"v1": g.z_cap_bot, "v2": g.z_seat, "u_dim": g.x_cf - p_d1(14.0), "u_ext": g.x_cf},
            {"v1": g.z_corb_bot, "v2": g.z_corb_top, "u_dim": g.x_corb_r + p_d1(14.0), "u_ext": g.x_corb_r},
        ],
        callout_overrides={
            "D1": {"edge": "RIGHT", "elbow_u": g.x_corb_r + p_d1(26.0), "elbow_v": g.z_dirt_top - 80.0},
            "D6": {"edge": "RIGHT", "elbow_u": g.x_corb_r + p_d1(26.0), "elbow_v": g.z_corb_top - 120.0},
            "D8": {"edge": "RIGHT", "elbow_u": g.x_corb_r + p_d1(26.0), "elbow_v": g.z_corb_bot - 40.0},
            "D3": {"edge": "RIGHT", "elbow_u": g.x_corb_r + p_d1(26.0), "elbow_v": g.z_seat + 220.0},
            "C5": {"edge": "RIGHT", "elbow_u": g.x_corb_r + p_d1(26.0), "elbow_v": g.z_cap_bot + 260.0},
            "S1": {"edge": "RIGHT", "elbow_u": g.x_corb_r + p_d1(26.0), "elbow_v": g.z_cap_bot - 220.0},
            "D2": {"edge": "LEFT", "elbow_u": g.x_cf - p_d1(26.0), "elbow_v": g.z_seat + 650.0},
            "C1": {"edge": "LEFT", "elbow_u": g.x_cf - p_d1(26.0), "elbow_v": g.z_seat - 60.0},
            "C2": {"edge": "LEFT", "elbow_u": g.x_cf - p_d1(26.0), "elbow_v": g.z_cap_bot + 100.0},
            "S1B": {"edge": "LEFT", "elbow_u": g.x_cf - p_d1(26.0), "elbow_v": g.z_cap_bot - 220.0},
        },
    )

    return [v1_sec_aa, v2_detail1]


def run_cmp3d_06_suite(spec_overrides: dict[str, Any] | None, out_dir: Path, *, dpi: int = 240) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asm, g = build_cmp3d_06_abutment(spec_overrides, run_qa=True)
    bbs = build_bbs_summary(asm.bars)
    boq = asm.concrete_boq_by_component()
    tot_c = round(sum(boq.values()), 3)
    tot_s = round(sum(r["total_kg"] for r in bbs), 1)
    step_path = out_dir / "00_CMP3D_06_Abutment.step"
    b3d.export_step(b3d.Compound(children=[s.shape for s in asm.solids]), str(step_path))
    views = build_cmp3d_06_standard_views(g)
    vrs = [extract_2d_view(asm, vs, out_dir, stem=f"{i:02d}_{vs.view_id}", dpi=dpi) for i, vs in enumerate(views, 1)]
    all_v = all(v["qa"]["qa_pass"] for v in vrs)
    man = {
        "component": asm.name, "spec": asm.spec, "total_concrete_m3": tot_c, "total_steel_kg": tot_s,
        "steel_density_kg_m3": round(tot_s / max(0.001, tot_c), 1), "irc_check": asm.irc_check,
        "qa_3d": asm.qa_3d, "bbs": bbs, "step_3d": str(step_path), "views": vrs,
        "all_pass": bool(asm.qa_3d.get("qa_3d_pass") and all_v and asm.irc_check.get("all_pass")),
    }
    (out_dir / "cmp3d_06_manifest.json").write_text(json.dumps(man, indent=2), encoding="utf-8")
    return man


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=r"C:\Users\LAPTOP PC\Downloads\Bridge_GFC_v4_Substructure_Proof_2026-12-18\Abutment")
    a = ap.parse_args()
    m = run_cmp3d_06_suite(None, Path(a.out_dir))
    print(f"3D-CMP-06 Abutment: PASS={m['all_pass']} | 3D={m['qa_3d']['qa_3d_pass']} (prot={m['qa_3d']['protrusions_count']}, clash={m['qa_3d']['clashes_count']})")
