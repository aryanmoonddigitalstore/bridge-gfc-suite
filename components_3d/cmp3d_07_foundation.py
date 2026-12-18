# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`components_3d/cmp3d_07_foundation.py`)
Standard 3D Component Template `3D-CMP-07` (HD Reference-Verified per `K-309`):
  - **Mode A (`pile_cap`)** — Ref: `04_Composite_Steel/11_12_REF_PCap_PIER1` (`P02_V01`, `P02_V02`, `P02_V05`):
      Bored Cast-in-Situ RCC Pile Cap (`NxM` piles @ `3.0D`, `75 mm` embedment, `100/150 mm M15 PCC`)
      + Bottom 2-Way Heavy U-Grid (`FC1`/`FC2`), Top 2-Way Mat (`FC3`/`FC4`), Perimeter Side Lacing (`FC5`),
      + Pile Main Verticals (`PL1` anchored `1000 mm` into cap w/ `90°` inward bend) + 2-Zone Circular Confinement Hoops (`PL2`)!
  - **Mode B (`open_footing`)** — Ref: `01_PSC_GAD_Sub/04_RF_Abutment_SH-1` (`01_Section_A-A.png`):
      Tapered RCC Open/Raft Footing (`h_edge` sloping up to `h_root` at stem base + `150 mm M15 PCC`)
      + Bottom 2-Way Mat (`F2`/`F1`), Exact Sloped Top Mat (`F4`/`F3`), Edge Side Lacing (`F5`), Vertical U-Chairs (`F7`)!

Local Coordinate Frame (1:1 mm):
  - `X`: Bridge Longitudinal (`[-B_long/2, +B_long/2]`)
  - `Y`: Bridge Transverse (`[-L_trans/2, +L_trans/2]`)
  - `Z`: `0.0` = Pile Cap / Footing Bottom Soffit, `+H_cap` = Top, `-L_pile_show` = Pile Cutoff (with PCC at `[-150, 0]`)!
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
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakePrism
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt, gp_Vec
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
)
from core_3d.view_extractor_2d import CutPlaneSpec, auto_choose_scale, extract_2d_view


DEFAULT_CMP3D_07_SPEC: dict[str, Any] = {
    "project_name": "AAKLAN BRIDGE CIM v4.0 - 3D-CMP-07 FOUNDATION (PILE CAP / OPEN FOOTING)",
    "mode": "pile_cap",                 # "pile_cap" | "open_footing"
    # Mode A: Pile Cap + Bored Piles
    "pile_dia_mm": 1200.0,
    "n_piles_long": 2,                  # Along X
    "n_piles_trans": 4,                 # Along Y
    "pile_pitch_factor": 3.0,           # IRC:78 3.0D
    "pile_edge_overhang_mm": 150.0,     # Clear overhang beyond pile face (750mm from C/L for 1200 dia!)
    "cap_depth_mm": 1800.0,
    "pile_embed_mm": 75.0,
    "pile_show_len_mm": 3200.0,         # Modeled depth below cap for crisp 2D views
    "pile_total_len_mm": 16000.0,       # Design pile length
    "split_cap": False,                 # Split Twin Pile Cap (`50mm` gap, 0 tie-beam) when n_piles_trans >= 4
    "split_gap_mm": 50.0,
    # Mode B: Tapered Open Footing
    "ftg_width_x_mm": 6200.0,
    "ftg_length_y_mm": 11500.0,
    "ftg_edge_h_mm": 600.0,
    "ftg_root_h_mm": 1350.0,
    "stem_base_x_mm": 1200.0,
    "footing_collar_mm": 150.0,         # Set 0.0 for 0mm collar (`01_PSC_GAD_Sub` Open Raft)
    # Common
    "pcc_thk_mm": 150.0,
    "clear_cover_mm": 75.0,             # IRC:78 Foundation exposure = 75 mm
    "design_Mu_x_kNm_m": 1250.0,
    "design_Mu_y_kNm_m": 1050.0,
}


def _extrude_xz(pts_xz: list[tuple[float, float]], y0: float, y1: float) -> b3d.Shape:
    poly = BRepBuilderAPI_MakePolygon()
    for x, z in pts_xz:
        poly.Add(gp_Pnt(float(x), float(y0), float(z)))
    poly.Close()
    face = BRepBuilderAPI_MakeFace(poly.Wire(), True).Face()
    return b3d.Shape.cast(BRepPrimAPI_MakePrism(face, gp_Vec(0.0, float(y1 - y0), 0.0)).Shape())


def _make_cyl_z(cx: float, cy: float, z0: float, z1: float, dia: float) -> b3d.Shape:
    ax = gp_Ax2(gp_Pnt(float(cx), float(cy), float(z0)), gp_Dir(0.0, 0.0, 1.0))
    return b3d.Shape.cast(BRepPrimAPI_MakeCylinder(ax, float(0.5 * dia), float(z1 - z0)).Shape())


def _make_circ_hoop_xy(cx: float, cy: float, r: float, dia_mm: int, n_segs: int = 36, hook_ang_rad: float = 0.0) -> list[tuple[float, float]]:
    hl = min(max(10.0 * dia_mm, 85.0), 0.25 * r)
    p_h = (cx + r * math.cos(hook_ang_rad), cy + r * math.sin(hook_ang_rad))
    a1 = hook_ang_rad + math.radians(135.0)
    pts = [(p_h[0] + hl * math.cos(a1), p_h[1] + hl * math.sin(a1))]
    for k in range(n_segs + 1):
        a = hook_ang_rad + 2.0 * math.pi * k / n_segs
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    a2 = hook_ang_rad - math.radians(135.0)
    pts.append((p_h[0] + hl * math.cos(a2), p_h[1] + hl * math.sin(a2)))
    return pts


class FoundationGeom:
    def __init__(self, spec: dict[str, Any]) -> None:
        self.spec = spec
        self.mode = str(spec.get("mode", "pile_cap")).lower()
        self.cov = float(spec["clear_cover_mm"])
        self.pcc_thk = float(spec["pcc_thk_mm"])

        # Pile cap geometry
        self.dp = float(spec["pile_dia_mm"])
        self.nl = max(1, int(spec["n_piles_long"]))
        self.nt = max(2, int(spec["n_piles_trans"]))
        self.pitch = float(spec["pile_pitch_factor"]) * self.dp
        self.ovh = float(spec["pile_edge_overhang_mm"])
        self.cap_h = float(spec["cap_depth_mm"])
        self.embed = float(spec["pile_embed_mm"])
        self.pile_show = float(spec["pile_show_len_mm"])
        self.split_cap = bool(spec.get("split_cap", False)) and (self.nt >= 4)
        self.split_gap = max(40.0, float(spec.get("split_gap_mm", 50.0)))
        self.cap_bx = (self.nl - 1) * self.pitch + self.dp + 2.0 * self.ovh
        self.pile_xs = [(-0.5 * (self.nl - 1) + i) * self.pitch for i in range(self.nl)]
        if self.split_cap:
            nt_half = self.nt // 2
            half_ly = (nt_half - 1) * self.pitch + self.dp + 2.0 * self.ovh
            c_offs = [-(0.5 * half_ly + 0.5 * self.split_gap), +(0.5 * half_ly + 0.5 * self.split_gap)]
            self.split_halves: list[tuple[float, float, float]] = [(yc, yc - 0.5 * half_ly, yc + 0.5 * half_ly) for yc in c_offs]
            self.cap_ly = 2.0 * half_ly + self.split_gap
            self.pile_ys = [yc + (-0.5 * (nt_half - 1) + j) * self.pitch for yc in c_offs for j in range(nt_half)]
        else:
            self.cap_ly = (self.nt - 1) * self.pitch + self.dp + 2.0 * self.ovh
            self.split_halves = [(0.0, -0.5 * self.cap_ly, +0.5 * self.cap_ly)]
            self.pile_ys = [(-0.5 * (self.nt - 1) + j) * self.pitch for j in range(self.nt)]

        # Open footing geometry
        self.ftg_bx = float(spec["ftg_width_x_mm"])
        self.ftg_ly = float(spec["ftg_length_y_mm"])
        self.h_edge = float(spec["ftg_edge_h_mm"])
        self.h_root = float(spec["ftg_root_h_mm"])
        self.stem_bx = float(spec["stem_base_x_mm"])
        self.collar = max(0.0, float(spec.get("footing_collar_mm", 150.0)))

    def open_ftg_profile_xz(self) -> list[tuple[float, float]]:
        hx = 0.5 * self.ftg_bx
        hs = 0.5 * self.stem_bx + self.collar
        return [(-hx, 0.0), (+hx, 0.0), (+hx, self.h_edge), (+hs, self.h_root), (-hs, self.h_root), (-hx, self.h_edge)]

    def z_open_top_at_x(self, x: float) -> float:
        hx = 0.5 * self.ftg_bx
        hs = 0.5 * self.stem_bx + self.collar
        ax = abs(float(x))
        if ax <= hs:
            return self.h_root
        if ax >= hx:
            return self.h_edge
        t = (ax - hs) / max(1.0, hx - hs)
        return self.h_root + t * (self.h_edge - self.h_root)

    def z_cap_mid(self, _x: float, _y: float) -> float:
        return 0.5 * (self.cap_h if self.mode == "pile_cap" else self.h_edge)


def _verify_foundation_3d_qa(bars: list[RebarBar3D], g: FoundationGeom) -> dict[str, Any]:
    protrusions: list[dict[str, Any]] = []
    min_cov: dict[str, float] = {}
    if g.mode == "pile_cap":
        hx, hy = 0.5 * g.cap_bx, 0.5 * g.cap_ly
        cap_polys = [Polygon([(-hx, hy0), (hx, hy0), (hx, hy1), (-hx, hy1)]) for _, hy0, hy1 in g.split_halves]
        pile_polys = [Point(px, py).buffer(0.5 * g.dp, resolution=24) for px in g.pile_xs for py in g.pile_ys]
        piles_u = unary_union(pile_polys)
        for b in bars:
            rad = 0.5 * b.dia_mm
            for x, y, z in b.pts_3d:
                if z >= -1.0:
                    pt = Point(x, y)
                    cxy = max((p.exterior.distance(pt) - rad) if p.contains(pt) else (-p.exterior.distance(pt) - rad) for p in cap_polys)
                    cz = min(z - 0.0, g.cap_h - z) - rad if b.component_id == "PILE_CAP" else (g.cap_h - z - rad)
                    eff = min(cxy, cz)
                else:
                    pt = Point(x, y)
                    cxy = (piles_u.boundary.distance(pt) - rad) if piles_u.contains(pt) else (-piles_u.boundary.distance(pt) - rad)
                    cz = (z - (-g.pile_show)) - rad
                    eff = min(cxy, cz)
                if eff < min_cov.get(b.mark, 1e9):
                    min_cov[b.mark] = round(eff, 2)
                if eff < 0.0 and len(protrusions) < 20:
                    protrusions.append({"mark": b.mark, "pt": (round(x, 1), round(y, 1), round(z, 1)), "clear_mm": round(eff, 2)})
    else:
        ftg_xz = Polygon(g.open_ftg_profile_xz())
        hy = 0.5 * g.ftg_ly
        for b in bars:
            rad = 0.5 * b.dia_mm
            for x, y, z in b.pts_3d:
                cy = min(y - (-hy), hy - y) - rad
                pt = Point(x, z)
                cxz = (ftg_xz.exterior.distance(pt) - rad) if ftg_xz.contains(pt) else (-ftg_xz.exterior.distance(pt) - rad)
                eff = min(cy, cxz)
                if eff < min_cov.get(b.mark, 1e9):
                    min_cov[b.mark] = round(eff, 2)
                if eff < 0.0 and len(protrusions) < 20:
                    protrusions.append({"mark": b.mark, "pt": (round(x, 1), round(y, 1), round(z, 1)), "clear_mm": round(eff, 2)})

    seg_p1, seg_p2, seg_mid, seg_hl, seg_bi, seg_mk, seg_d = [], [], [], [], [], [], []
    for bi, b in enumerate(bars):
        pts = b.pts_3d
        for i in range(len(pts) - 1):
            a, c = np.array(pts[i], dtype=np.float64), np.array(pts[i + 1], dtype=np.float64)
            L = float(np.linalg.norm(c - a))
            if L < 1e-3:
                continue
            n_ch = max(1, int(math.ceil(L / 400.0)))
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


def build_cmp3d_07_foundation(spec: dict[str, Any] | None = None, *, run_qa: bool = True) -> tuple[BridgeAssembly3D, FoundationGeom]:
    """Builds HD-Reference-Verified `3D-CMP-07` Bored Pile Cap + Piles OR Tapered Open Footing!"""
    cfg = dict(DEFAULT_CMP3D_07_SPEC)
    if spec:
        cfg.update(spec)
    g = FoundationGeom(cfg)

    solids: list[ConcreteSolid3D] = []
    bars: list[RebarBar3D] = []
    groups_meta: list[RebarGroupMeta3D] = []
    cov = g.cov

    # Level-2 IRC:112 Flexural Sizing (per 1.0 m strip!)
    d_eff = (g.cap_h if g.mode == "pile_cap" else g.h_root) - cov - 25.0
    ast_x_req = (float(cfg["design_Mu_x_kNm_m"]) * 1e6) / (0.87 * 500.0 * 0.90 * d_eff)
    ast_y_req = (float(cfg["design_Mu_y_kNm_m"]) * 1e6) / (0.87 * 500.0 * 0.90 * d_eff)
    bot_x_sz = size_flexural_bars("Bottom Main X", ast_x_req, 1000.0, d_eff, cov, 12, 35, 500, preferred_dias=(25, 20), min_nos=5)
    bot_y_sz = size_flexural_bars("Bottom Main Y", ast_y_req, 1000.0, d_eff, cov, 12, 35, 500, preferred_dias=(20, 16), min_nos=5)
    irc_check = verify_zero_deficit([bot_x_sz, bot_y_sz])
    if not irc_check["all_pass"]:
        raise RuntimeError(f"IRC:112 Foundation DEFICIT: {irc_check}")

    if g.mode == "pile_cap":
        hx, hy = 0.5 * g.cap_bx, 0.5 * g.cap_ly
        for hi, (_, hy_lo, hy_hi) in enumerate(g.split_halves):
            cap_nm = f"Split_Pile_Cap_{'L' if hi == 0 else 'R'}_M35" if g.split_cap else "Pile_Cap_RCC_M35"
            solids.append(ConcreteSolid3D(cap_nm, "PILE_CAP", _extrude_xz([(-hx, 0.0), (hx, 0.0), (hx, g.cap_h), (-hx, g.cap_h)], hy_lo, hy_hi), "#94a3b8", True))
        solids.append(ConcreteSolid3D("PCC_M15_Leveling_Course", "PCC", _extrude_xz([(-hx - 150.0, -g.pcc_thk), (hx + 150.0, -g.pcc_thk), (hx + 150.0, 0.0), (-hx - 150.0, 0.0)], -hy - 150.0, +hy + 150.0), "#cbd5e1", False))
        for il, px in enumerate(g.pile_xs):
            for it, py in enumerate(g.pile_ys):
                solids.append(ConcreteSolid3D(f"Bored_Pile_P{il+1}_{it+1}", "PILES", _make_cyl_z(px, py, -g.pile_show, g.embed, g.dp), "#a8b8cc", True, sub_tag=f"P{il+1}_{it+1}"))

        d_fc1, d_fc2 = int(bot_x_sz["dia_mm"]), int(bot_y_sz["dia_mm"])
        d_fc3, d_fc4, d_fc5 = 16, 16, 16
        d_pl1, d_pl2 = 25, 10

        z_fc1 = cov + 0.5 * d_fc1 + 2.0
        z_fc2 = z_fc1 + 0.5 * (d_fc1 + d_fc2) + 6.0
        z_fc3 = g.cap_h - cov - 0.5 * d_fc3 - 2.0
        z_fc4 = z_fc3 - 0.5 * (d_fc3 + d_fc4) - 6.0
        x_u0, x_u1 = -hx + cov + 0.5 * d_fc1 + 25.0, +hx - cov - 0.5 * d_fc1 - 25.0
        hook_h = min(420.0, 0.35 * g.cap_h)

        sp_x = max(125.0, min(200.0, round(1000.0 / max(5, int(bot_x_sz["nos_total"])) / 25.0) * 25.0))
        sp_y = max(125.0, min(200.0, round(1000.0 / max(5, int(bot_y_sz["nos_total"])) / 25.0) * 25.0))
        fc2_xs = compute_zone_stations([(x_u0 + 40.0, x_u1 - 40.0, sp_y)])
        fc4_xs = compute_zone_stations([(x_u0 + 55.0, x_u1 - 55.0, 200.0)])
        x_sf = hx - cov - 0.5 * d_fc5 - 2.0
        all_fc1_ys: list[float] = []

        for _, hy_lo, hy_hi in g.split_halves:
            y_u0 = hy_lo + cov + 0.5 * d_fc2 + 25.0
            y_u1 = hy_hi - cov - 0.5 * d_fc2 - 25.0
            fc1_ys = compute_zone_stations([(y_u0 + 40.0, y_u1 - 40.0, sp_x)])
            all_fc1_ys.extend(fc1_ys)
            for fy in fc1_ys:
                bars.append(RebarBar3D("FC1", "PILE_CAP", "cap_bot", d_fc1, [(x_u0, fy, z_fc1 + hook_h), (x_u0, fy, z_fc1), (x_u1, fy, z_fc1), (x_u1, fy, z_fc1 + hook_h)], (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "21", 2, color_hex="#dc2626", spacing_note=f"T{d_fc1}@{int(sp_x)} Bot X", sub_tag="BOT_MAT"))
            for fx in fc2_xs:
                bars.append(RebarBar3D("FC2", "PILE_CAP", "cap_bot", d_fc2, [(fx, y_u0, z_fc2 + hook_h), (fx, y_u0, z_fc2), (fx, y_u1, z_fc2), (fx, y_u1, z_fc2 + hook_h)], (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "21", 2, color_hex="#ea580c", spacing_note=f"T{d_fc2}@{int(sp_y)} Bot Y", sub_tag="BOT_MAT"))

            fc3_ys = compute_zone_stations([(y_u0 + 55.0, y_u1 - 55.0, 200.0)])
            for fy in fc3_ys:
                bars.append(RebarBar3D("FC3", "PILE_CAP", "cap_top", d_fc3, [(x_u0 + 25.0, fy, z_fc3 - hook_h), (x_u0 + 25.0, fy, z_fc3), (x_u1 - 25.0, fy, z_fc3), (x_u1 - 25.0, fy, z_fc3 - hook_h)], (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "21", 2, color_hex="#2563eb", spacing_note="T16@200 Top X", sub_tag="TOP_MAT"))
            for fx in fc4_xs:
                bars.append(RebarBar3D("FC4", "PILE_CAP", "cap_top", d_fc4, [(fx, y_u0 + 25.0, z_fc4 - hook_h), (fx, y_u0 + 25.0, z_fc4), (fx, y_u1 - 25.0, z_fc4), (fx, y_u1 - 25.0, z_fc4 - hook_h)], (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "21", 2, color_hex="#0284c7", spacing_note="T16@200 Top Y", sub_tag="TOP_MAT"))

            y_sf0 = hy_lo + cov + 0.5 * d_fc5 + 2.0
            y_sf1 = hy_hi - cov - 0.5 * d_fc5 - 2.0
            for sz in compute_zone_stations([(z_fc2 + 240.0, z_fc4 - 240.0, 250.0)]):
                pts_l = [(-x_sf, y_sf0, sz), (x_sf, y_sf0, sz), (x_sf, y_sf1, sz), (-x_sf, y_sf1, sz), (-x_sf, y_sf0, sz)]
                bars.append(RebarBar3D("FC5", "PILE_CAP", "cap_side", d_fc5, pts_l, (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), "51", 1, color_hex="#7c3aed", spacing_note="T16@250 Cap Side Face", sub_tag="TOP_MAT"))

        # Bored Piles (`PL1` verticals rising 1000mm into cap w/ 90° inward bend + `PL2` 2-zone hoops — P02_V02!)
        r_hoop = 0.5 * g.dp - cov - 0.5 * d_pl2 - 2.0
        r_main = r_hoop - 0.5 * d_pl2 - 0.5 * d_pl1 - 12.0
        z_pl1_top = min(z_fc4 - 120.0, 1000.0)
        pl2_zs = compute_zone_stations([(-g.pile_show + 100.0, -g.pile_show + 1000.0, 100.0), (-g.pile_show + 1200.0, -1100.0, 200.0), (-1000.0, -80.0, 100.0)])
        for il, px in enumerate(g.pile_xs):
            for it, py in enumerate(g.pile_ys):
                ptag = f"P{il+1}_{it+1}"
                h_xy = _make_circ_hoop_xy(px, py, r_hoop, d_pl2, n_segs=36, hook_ang_rad=math.pi / 12.0)
                for hz in pl2_zs:
                    bars.append(RebarBar3D("PL2", "PILES", "pile_hoop", d_pl2, [(x, y, hz) for x, y in h_xy], (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), "77", 1, is_stirrup=True, color_hex="#0d9488", spacing_note="T10@100/200 Pile Hoop", sub_tag=ptag))
                placed_pl: list[tuple[float, float]] = []
                hk_a = math.pi / 12.0
                for k in range(12):
                    ang = 2.0 * math.pi * k / 12.0
                    bx, by = px + r_main * math.cos(ang), py + r_main * math.sin(ang)
                    for step in range(0, 90):
                        found_ok = False
                        for sgn_a in ((1,) if step == 0 else (1, -1)):
                            a_t = ang + math.radians(sgn_a * step * 1.0)
                            da_hk = abs((a_t - hk_a + math.pi) % (2.0 * math.pi) - math.pi)
                            if da_hk < math.radians(9.0):
                                continue
                            tx, ty = px + r_main * math.cos(a_t), py + r_main * math.sin(a_t)
                            if (
                                all(abs(ty - fy) >= 32.0 for fy in all_fc1_ys)
                                and all(abs(tx - fx) >= 32.0 for fx in fc2_xs)
                                and all(math.hypot(tx - qx, ty - qy) >= 44.0 for qx, qy in placed_pl)
                            ):
                                bx, by = tx, ty
                                ang = a_t
                                found_ok = True
                                break
                        if found_ok:
                            break
                    placed_pl.append((bx, by))
                    in_x = bx - 220.0 * math.cos(ang)
                    in_y = by - 220.0 * math.sin(ang)
                    bars.append(RebarBar3D("PL1", "PILES", "pile_vert", d_pl1, [(bx, by, -g.pile_show + 90.0), (bx, by, z_pl1_top), (in_x, in_y, z_pl1_top)], (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), "11", 2, color_hex="#15803d", spacing_note="12-T25/Pile Main", sub_tag=ptag))

        groups_meta = [
            RebarGroupMeta3D("FC1", "PILE_CAP", d_fc1, f"T{d_fc1}@{int(sp_x)} CAP BOT X", (1, 0, 0), (0, 1, 0)),
            RebarGroupMeta3D("FC2", "PILE_CAP", d_fc2, f"T{d_fc2}@{int(sp_y)} CAP BOT Y", (0, 1, 0), (1, 0, 0)),
            RebarGroupMeta3D("FC3", "PILE_CAP", d_fc3, "T16@200 CAP TOP X", (1, 0, 0), (0, 1, 0)),
            RebarGroupMeta3D("FC4", "PILE_CAP", d_fc4, "T16@200 CAP TOP Y", (0, 1, 0), (1, 0, 0)),
            RebarGroupMeta3D("FC5", "PILE_CAP", d_fc5, "T16@250 CAP SIDE LACING", (1, 0, 0), (0, 0, 1)),
            RebarGroupMeta3D("PL1", "PILES", d_pl1, "12-T25/PILE VERT (1000mm ANCHOR)", (0, 0, 1), (0, 1, 0)),
            RebarGroupMeta3D("PL2", "PILES", d_pl2, "T10@100/200 PILE HOOP", (1, 0, 0), (0, 0, 1), is_stirrup=True),
        ]
    else:
        # Mode B: Tapered Open Footing (Exact f1..f5, f7 from 01_Section_A-A.png!)
        hx, hy = 0.5 * g.ftg_bx, 0.5 * g.ftg_ly
        hs = 0.5 * g.stem_bx + g.collar
        solids.append(ConcreteSolid3D("Open_Footing_Tapered_M35", "FOUNDATION", _extrude_xz(g.open_ftg_profile_xz(), -hy, +hy), "#94a3b8", True))
        solids.append(ConcreteSolid3D("PCC_M15_Leveling_Course", "PCC", _extrude_xz([(-hx - 150.0, -g.pcc_thk), (hx + 150.0, -g.pcc_thk), (hx + 150.0, 0.0), (-hx - 150.0, 0.0)], -hy - 150.0, +hy + 150.0), "#cbd5e1", False))

        d_f2, d_f1 = int(bot_x_sz["dia_mm"]), int(bot_y_sz["dia_mm"])
        d_f4, d_f3, d_f5, d_f7 = 16, 12, 12, 12
        z_f2 = cov + 0.5 * d_f2 + 2.0
        z_f1 = z_f2 + 0.5 * (d_f2 + d_f1) + 6.0
        x_lo, x_hi = -hx + cov + 0.5 * d_f2 + 20.0, +hx - cov - 0.5 * d_f2 - 20.0
        y_lo, y_hi = -hy + cov + 0.5 * d_f1 + 20.0, +hy - cov - 0.5 * d_f1 - 20.0

        sp_f2 = max(125.0, min(200.0, round(1000.0 / max(5, int(bot_x_sz["nos_total"])) / 25.0) * 25.0))
        f2_ys = compute_zone_stations([(y_lo + 30.0, y_hi - 30.0, sp_f2)])
        f1_xs = compute_zone_stations([(x_lo + 40.0, x_hi - 40.0, 200.0)])
        for fy in f2_ys:
            bars.append(RebarBar3D("F2", "FOUNDATION", "ftg_bot", d_f2, [(x_lo, fy, z_f2 + 240.0), (x_lo, fy, z_f2), (x_hi, fy, z_f2), (x_hi, fy, z_f2 + 240.0)], (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "21", 2, color_hex="#dc2626", spacing_note=f"T{d_f2}@{int(sp_f2)} Ftg Bot Main", sub_tag="BOT_MAT"))
        for fx in f1_xs:
            bars.append(RebarBar3D("F1", "FOUNDATION", "ftg_bot", d_f1, [(fx, y_lo, z_f1), (fx, y_hi, z_f1)], (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "00", 2, color_hex="#ea580c", spacing_note=f"T{d_f1}@200 Ftg Bot Dist", sub_tag="BOT_MAT"))

        # Exact Sloped Top Mat (`F4` following tapered concrete slope at 75mm normal cover + `F3` underneath!)
        off_top = cov + 0.5 * d_f4 + 14.0
        f4_xz = [
            (x_lo + 20.0, g.z_open_top_at_x(x_lo + 20.0) - off_top),
            (-hs, g.h_root - off_top),
            (+hs, g.h_root - off_top),
            (x_hi - 20.0, g.z_open_top_at_x(x_hi - 20.0) - off_top),
        ]
        for fy in f2_ys:
            bars.append(RebarBar3D("F4", "FOUNDATION", "ftg_top", d_f4, [(x, fy, z) for x, z in f4_xz], (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), "99", 2, color_hex="#2563eb", spacing_note=f"T16@{int(sp_f2)} Sloped Top Main", sub_tag="TOP_MAT"))
        for fx in f1_xs:
            z_f3 = g.z_open_top_at_x(fx) - off_top - 0.5 * (d_f4 + d_f3) - 6.0
            if z_f3 > z_f1 + 40.0:
                bars.append(RebarBar3D("F3", "FOUNDATION", "ftg_top", d_f3, [(fx, y_lo, z_f3), (fx, y_hi, z_f3)], (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), "00", 2, color_hex="#0284c7", spacing_note="T12@200 Sloped Top Dist", sub_tag="TOP_MAT"))

        # Perimeter Edge Lacing (`F5`) on vertical outer toe/heel edges!
        x_f5 = hx - cov - 0.5 * d_f5 - 2.0
        for sz in (z_f1 + 110.0, g.h_edge - cov - 110.0):
            if sz > z_f1 + 40.0 and sz < g.h_edge - cov - 40.0:
                bars.append(RebarBar3D("F5", "FOUNDATION", "ftg_side", d_f5, [(-x_f5, y_lo, sz), (-x_f5, y_hi, sz)], (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), "00", 2, color_hex="#7c3aed", spacing_note="T12 Edge Side Lacing", sub_tag="TOP_MAT"))
                bars.append(RebarBar3D("F5", "FOUNDATION", "ftg_side", d_f5, [(+x_f5, y_lo, sz), (+x_f5, y_hi, sz)], (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), "00", 2, color_hex="#7c3aed", spacing_note="T12 Edge Side Lacing", sub_tag="TOP_MAT"))

        # Vertical U-Chairs (`F7` tying sloped top mat to bottom mat — exact f7 in 01_Section_A-A.png!)
        for fx in (-0.5 * (hs + hx), +0.5 * (hs + hx)):
            # Nudge fx away from f1_xs!
            fx_c = fx + 65.0 if any(abs(fx - q) < 25.0 for q in f1_xs) else fx
            z_top_c = g.z_open_top_at_x(fx_c) - off_top - 32.0
            for fy in f2_ys[1::4]:
                fy_c = fy + 45.0
                if fy_c < y_hi - 80.0 and all(abs(fy_c - q) >= 24.0 for q in f2_ys):
                    bars.append(RebarBar3D("F7", "FOUNDATION", "ftg_chair", d_f7, [(fx_c - 60.0, fy_c, z_f1 + 26.0), (fx_c, fy_c, z_f1 + 26.0), (fx_c, fy_c, z_top_c), (fx_c + 60.0, fy_c, z_top_c)], (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), "99", 1, color_hex="#0d9488", spacing_note="T12 Ftg U-Chair", sub_tag="TOP_MAT"))

        groups_meta = [
            RebarGroupMeta3D("F2", "FOUNDATION", d_f2, f"T{d_f2}@{int(sp_f2)} FTG BOT MAIN", (1, 0, 0), (0, 1, 0)),
            RebarGroupMeta3D("F1", "FOUNDATION", d_f1, f"T{d_f1}@200 FTG BOT DIST", (0, 1, 0), (1, 0, 0)),
            RebarGroupMeta3D("F4", "FOUNDATION", d_f4, f"T16@{int(sp_f2)} SLOPED TOP MAIN", (1, 0, 0), (0, 1, 0)),
            RebarGroupMeta3D("F3", "FOUNDATION", d_f3, "T12@200 SLOPED TOP DIST", (0, 1, 0), (1, 0, 0)),
            RebarGroupMeta3D("F5", "FOUNDATION", d_f5, "T12 EDGE SIDE LACING", (0, 1, 0), (0, 0, 1)),
            RebarGroupMeta3D("F7", "FOUNDATION", d_f7, "T12 FTG VERTICAL CHAIR", (0, 0, 1), (0, 1, 0)),
        ]

    qa_3d = _verify_foundation_3d_qa(bars, g) if run_qa else {}
    asm = BridgeAssembly3D(
        name=f"3D-CMP-07_{g.mode.upper()}", spec=cfg, solids=solids, bars=bars,
        groups_meta=groups_meta, qa_3d=qa_3d, irc_check=irc_check,
    )
    return asm, g


def build_cmp3d_07_standard_views(g: FoundationGeom) -> list[CutPlaneSpec]:
    """Extracts HD-Reference-matched Pure 1:1 mm 2D Views (Cross-Section + Z-Cut Bottom-Mat Plan!)."""
    if g.mode == "pile_cap":
        hx, hy = 0.5 * g.cap_bx, 0.5 * g.cap_ly
        sc_xs = auto_choose_scale(max(g.cap_bx, g.cap_h + g.pile_show), target_paper_mm=220.0)
        sc_pl = auto_choose_scale(max(g.cap_ly, g.cap_bx), target_paper_mm=280.0)
        p_xs, p_pl = (lambda m: m * sc_xs), (lambda m: m * sc_pl)

        v1_xsec = CutPlaneSpec(
            view_id="PILE_CAP_XSEC_LL",
            title=f"VIEW 01: PILE CAP & BORED PILE SECTION ({g.nl}x{g.nt} PILES @ {int(g.pitch)} c/c)",
            subtitle=f"ROLE: PILE_CAP_XSEC | FC1-FC5 PRIMARY + PL1 1000mm ANCHORED PILE DOWELS INTERFACE REF. | 1:{int(sc_xs)}",
            view_type="REBAR_SECTION",
            view_role="PILE_CAP_XSEC",
            origin_3d=(0.0, g.pile_ys[0], 0.0),
            right_dir=(1.0, 0.0, 0.0),
            up_dir=(0.0, 0.0, 1.0),
            s_min=-220.0, s_max=+220.0, s_slice_plane=0.0,
            scale=sc_xs,
            concrete_mode="section",
            hidden_components={"PCC"},
            dim_specs_h=[
                {"u1": -hx, "u2": +hx, "v_dim": g.cap_h + p_xs(24.0), "v_ext": g.cap_h, "suffix": " (CAP B)"},
                {"u1": g.pile_xs[0], "u2": g.pile_xs[-1], "v_dim": -g.pile_show - p_xs(16.0), "v_ext": -g.pile_show, "suffix": " (3.0D PITCH)"},
            ],
            dim_specs_v=[
                {"v1": 0.0, "v2": g.cap_h, "u_dim": -hx - p_xs(18.0), "u_ext": -hx, "suffix": " (CAP H)"},
            ],
            callout_overrides={
                "FC3": {"edge": "TOP", "elbow_u_frac": 0.30, "tier": 0, "side": "left"},
                "FC4": {"edge": "TOP", "elbow_u_frac": 0.70, "tier": 0, "side": "right"},
                "FC5": {"edge": "RIGHT", "elbow_v": 0.50 * g.cap_h},
                "FC2": {"edge": "RIGHT", "elbow_v": 220.0},
                "FC1": {"edge": "RIGHT", "elbow_v": -180.0},
                "REF_PILES": {"edge": "LEFT", "elbow_v": -1200.0},
            },
        )
        v2_plan = CutPlaneSpec(
            view_id="PILE_CAP_BOT_PLAN",
            title="VIEW 02: PILE CAP BOTTOM-MAT REBAR PLAN (Z-CUT DOWN — P02_V05 REF.)",
            subtitle=f"ROLE: PILE_CAP_BOT_PLAN | ONLY BOTTOM GRID (FC1, FC2) OVER HIDDEN PILES | ZERO TOP MAT | 1:{int(sc_pl)}",
            view_type="REBAR_PLAN",
            view_role="PILE_CAP_BOT_PLAN",
            origin_3d=(0.0, 0.0, 0.0),
            right_dir=(0.0, 1.0, 0.0),
            up_dir=(-1.0, 0.0, 0.0),
            s_min=-0.5 * g.cap_h, s_max=-20.0, s_slice_plane=-200.0,
            scale=sc_pl,
            concrete_mode="hlr",
            exclude_components={"PCC"},
            hidden_components={"PILES"},
            z_surface_fn=g.z_cap_mid,
            sp34_range_overrides={"FC1": {"bar_frac": 0.35}, "FC2": {"bar_frac": 0.65}},
            dim_specs_h=[
                {"u1": -hy, "u2": +hy, "v_dim": +hx + p_pl(26.0), "v_ext": +hx, "suffix": " (CAP L)"},
            ],
            dim_specs_v=[
                {"v1": -hx, "v2": +hx, "u_dim": -hy - p_pl(20.0), "u_ext": -hy, "suffix": " (CAP B)"},
            ],
            callout_overrides={
                "FC1": {"edge": "TOP", "elbow_u_frac": 0.28, "tier": 0, "side": "right"},
                "FC2": {"edge": "BOTTOM", "elbow_u_frac": 0.65, "tier": 0, "side": "right"},
                "REF_PILES": {"edge": "BOTTOM", "elbow_u_frac": 0.25, "tier": 0, "side": "left"},
            },
        )
        return [v1_xsec, v2_plan]

    # Mode B: Tapered Open Footing Views (matching 01_Section_A-A.png!)
    hx, hy = 0.5 * g.ftg_bx, 0.5 * g.ftg_ly
    sc_xs = auto_choose_scale(g.ftg_bx, target_paper_mm=260.0)
    sc_pl = auto_choose_scale(g.ftg_ly, target_paper_mm=280.0)
    p_xs, p_pl = (lambda m: m * sc_xs), (lambda m: m * sc_pl)
    v1_open = CutPlaneSpec(
        view_id="OPEN_FOOTING_XSEC_AA",
        title="VIEW 01: TAPERED OPEN FOOTING SECTION A-A (HD-REF 01_Section_A-A.png)",
        subtitle=f"ROLE: OPEN_FOOTING_XSEC | F1/F2 BOT MAT + F3/F4 EXACT SLOPED TOP MAT + F5 LACING + F7 U-CHAIRS | 1:{int(sc_xs)}",
        view_type="REBAR_SECTION",
        view_role="OPEN_FOOTING_XSEC",
        origin_3d=(0.0, 0.0, 0.0),
        right_dir=(1.0, 0.0, 0.0),
        up_dir=(0.0, 0.0, 1.0),
        s_min=-190.0, s_max=+190.0, s_slice_plane=0.0,
        scale=sc_xs,
        concrete_mode="section",
        hidden_components={"PCC"},
        dim_specs_h=[
            {"u1": -hx, "u2": +hx, "v_dim": -g.pcc_thk - p_xs(24.0), "v_ext": 0.0, "suffix": " (FTG B)"},
        ],
        dim_specs_v=[
            {"v1": 0.0, "v2": g.h_edge, "u_dim": -hx - p_xs(16.0), "u_ext": -hx, "suffix": " (EDGE)"},
            {"v1": 0.0, "v2": g.h_root, "u_dim": +hx + p_xs(16.0), "u_ext": +hx, "suffix": " (ROOT)"},
        ],
        callout_overrides={
            "F4": {"edge": "TOP", "elbow_u_frac": 0.25, "tier": 0, "side": "left"},
            "F3": {"edge": "TOP", "elbow_u_frac": 0.72, "tier": 0, "side": "right"},
            "F7": {"edge": "RIGHT", "elbow_u": +hx + p_xs(28.0), "elbow_v": g.h_root - 100.0},
            "F5": {"edge": "RIGHT", "elbow_u": +hx + p_xs(28.0), "elbow_v": 0.5 * g.h_edge},
            "F2": {"edge": "BOTTOM", "elbow_u_frac": 0.28, "tier": 0, "side": "left"},
            "F1": {"edge": "BOTTOM", "elbow_u_frac": 0.72, "tier": 0, "side": "right"},
        },
    )
    v2_open_pl = CutPlaneSpec(
        view_id="OPEN_FOOTING_BOT_PLAN",
        title="VIEW 02: OPEN FOOTING BOTTOM-MAT REBAR PLAN (Z-CUT DOWN)",
        subtitle=f"ROLE: OPEN_FOOTING_BOT_PLAN | ONLY BOTTOM 2-WAY GRID (F1, F2) | ZERO TOP MAT | 1:{int(sc_pl)}",
        view_type="REBAR_PLAN",
        view_role="OPEN_FOOTING_BOT_PLAN",
        origin_3d=(0.0, 0.0, 0.0),
        right_dir=(0.0, 1.0, 0.0),
        up_dir=(-1.0, 0.0, 0.0),
        s_min=-0.5 * g.h_edge, s_max=-10.0, s_slice_plane=-100.0,
        scale=sc_pl,
        concrete_mode="hlr",
        exclude_components={"PCC"},
        z_surface_fn=g.z_cap_mid,
        sp34_range_overrides={"F2": {"bar_frac": 0.35}, "F1": {"bar_frac": 0.65}},
        dim_specs_h=[
            {"u1": -hy, "u2": +hy, "v_dim": +hx + p_pl(24.0), "v_ext": +hx, "suffix": " (FTG L)"},
        ],
        dim_specs_v=[
            {"v1": -hx, "v2": +hx, "u_dim": -hy - p_pl(18.0), "u_ext": -hy, "suffix": " (FTG B)"},
        ],
        callout_overrides={
            "F2": {"edge": "TOP", "elbow_u_frac": 0.30, "tier": 0, "side": "right"},
            "F1": {"edge": "BOTTOM", "elbow_u_frac": 0.65, "tier": 0, "side": "right"},
        },
    )
    return [v1_open, v2_open_pl]


def run_cmp3d_07_suite(spec_overrides: dict[str, Any] | None, out_dir: Path, *, dpi: int = 240) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asm, g = build_cmp3d_07_foundation(spec_overrides, run_qa=True)
    bbs = build_bbs_summary(asm.bars)
    boq = asm.concrete_boq_by_component()
    tot_c = round(sum(boq.values()), 3)
    tot_s = round(sum(r["total_kg"] for r in bbs), 1)
    step_path = out_dir / f"00_CMP3D_07_{g.mode}.step"
    b3d.export_step(b3d.Compound(children=[s.shape for s in asm.solids]), str(step_path))
    views = build_cmp3d_07_standard_views(g)
    vrs = [extract_2d_view(asm, vs, out_dir, stem=f"{i:02d}_{vs.view_id}", dpi=dpi) for i, vs in enumerate(views, 1)]
    all_v = all(v["qa"]["qa_pass"] for v in vrs)
    man = {
        "component": asm.name, "spec": asm.spec, "total_concrete_m3": tot_c, "total_steel_kg": tot_s,
        "steel_density_kg_m3": round(tot_s / max(0.001, tot_c), 1), "irc_check": asm.irc_check,
        "qa_3d": asm.qa_3d, "bbs": bbs, "step_3d": str(step_path), "views": vrs,
        "all_pass": bool(asm.qa_3d.get("qa_3d_pass") and all_v and asm.irc_check.get("all_pass")),
    }
    (out_dir / f"cmp3d_07_{g.mode}_manifest.json").write_text(json.dumps(man, indent=2), encoding="utf-8")
    return man


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="pile_cap", choices=["pile_cap", "open_footing"])
    ap.add_argument("--out-dir", default=r"C:\Users\LAPTOP PC\Downloads\Bridge_GFC_v4_Substructure_Proof_2026-12-18\Foundation")
    a = ap.parse_args()
    m = run_cmp3d_07_suite({"mode": a.mode}, Path(a.out_dir))
    print(f"3D-CMP-07 ({a.mode}): PASS={m['all_pass']} | 3D={m['qa_3d']['qa_3d_pass']} (prot={m['qa_3d']['protrusions_count']}, clash={m['qa_3d']['clashes_count']})")
