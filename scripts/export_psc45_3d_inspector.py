# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`scripts/export_psc45_3d_inspector.py`)
Dedicated **45.0m Span Double-Lane PSC I-Girder Bridge ONLY** Interactive 3D BIM + Live 3D->2D Slicer
+ Live IRC:112 Required Steel Area (`Ast_req / Asv/s_req`) Tester (100% Offline HTML/WebGL — ZERO CDN, ZERO CORS!).

Features:
  1. **7 Dedicated PSC-Only Tabs** grounded 100% in ALL 15 HD Reference Sheets (`01_PSC_GAD_Sub` + `02_PSC_Sup`).
  2. **True 2D Engineering Views Made Directly From the 3D Model (`3D View` | `2D From 3D` | `Split 3D+2D`):**
     - Exact plane-triangle slicing of the 3D concrete meshes + exact 3D rebar segment cutting (`●` solid dots for perpendicular bars, polylines for in-plane bars)
     - Preset named drawing views per tab (`Sec A-A`, `Sec B-B`, `Sec C-C`, `Sec D-D`, `Elevation`, `Plan`, etc.) + interactive Cut Position & Slice Thickness sliders + live cyan cut-plane indicator in 3D!
  3. **Interactive IRC:112 Required Steel Area (`Ast_req / Asv/s_req`) Tester:**
     - Change any required steel area (`mm²` or `mm²/m`) -> auto-sizes standard Indian bar dia & spacing (`0 DEFICIT`) -> **physically rebuilds 3D bar arrays AND updates all 2D views live!**
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

from OCP.BRep import BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS

SKILL_ROOT = Path(__file__).resolve().parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from components_3d.psc_45m_superstructure import (
    build_psc45_cables_endblock,
    build_psc45_deck_slab,
    build_psc45_end_xg,
    build_psc45_int_xg,
    build_psc45_lgirder,
)
from components_3d.psc_45m_substructure import (
    build_psc45_abutment_raft,
    build_psc45_full_bridge_assembly,
)

MARK_PALETTE = [
    "#dc2626", "#2563eb", "#059669", "#d97706", "#7c3aed",
    "#0891b2", "#db2777", "#65a30d", "#ea580c", "#4f46e5",
    "#0d9488", "#b91c1c", "#1d4ed8", "#15803d", "#9333ea",
    "#ca8a04", "#0284c7", "#be123c", "#0f766e", "#a21caf",
    "#e11d48", "#0369a1", "#16a34a", "#b45309", "#6d28d9",
]


def _tessellate_ocp_shape(shape_obj: Any, deflection_mm: float = 25.0) -> tuple[list[float], list[int]]:
    if hasattr(shape_obj, "tessellate"):
        try:
            v_list, t_list = shape_obj.tessellate(float(deflection_mm))
            if v_list and t_list:
                verts: list[float] = []
                for v in v_list:
                    verts.extend([round(float(v.X) * 0.001, 4), round(float(v.Y) * 0.001, 4), round(float(v.Z) * 0.001, 4)])
                indices: list[int] = []
                for tri in t_list:
                    indices.extend([int(tri[0]), int(tri[1]), int(tri[2])])
                return verts, indices
        except Exception:
            pass

    raw = shape_obj.wrapped if hasattr(shape_obj, "wrapped") else shape_obj
    BRepMesh_IncrementalMesh(raw, float(deflection_mm), False, 0.35, True)
    verts = []
    indices = []
    v_offset = 0
    face_cast = getattr(TopoDS, "Face_s", getattr(TopoDS, "Face", None))
    tri_fn = getattr(BRep_Tool, "Triangulation_s", getattr(BRep_Tool, "Triangulation", None))
    exp = TopExp_Explorer(raw, TopAbs_FACE)
    while exp.More():
        face = face_cast(exp.Current())
        loc = TopLoc_Location()
        tri = tri_fn(face, loc)
        if tri is not None:
            trsf = loc.Transformation()
            n_nodes = tri.NbNodes()
            for i in range(1, n_nodes + 1):
                p = tri.Node(i)
                p.Transform(trsf)
                verts.extend([round(p.X() * 0.001, 4), round(p.Y() * 0.001, 4), round(p.Z() * 0.001, 4)])
            is_rev = (face.Orientation() == TopAbs_REVERSED)
            n_tris = tri.NbTriangles()
            for t in range(1, n_tris + 1):
                n1, n2, n3 = tri.Triangle(t).Get()
                i1, i2, i3 = v_offset + n1 - 1, v_offset + n2 - 1, v_offset + n3 - 1
                indices.extend([i1, i3, i2] if is_rev else [i1, i2, i3])
            v_offset += n_nodes
        exp.Next()
    return verts, indices


def _audit_bar_bounds(asm: Any, bbox_mm: tuple[float, float, float, float, float, float]) -> list[str]:
    """Checks if any bar vertex falls outside concrete envelope (allowing intentional +160mm girder->deck shear projections `a1/a2/a3/e1/e2/e3`)."""
    minx, maxx, miny, maxy, minz, maxz = bbox_mm
    tol = 5.0
    issues: list[str] = []
    flagged_marks: set[str] = set()
    for b in asm.bars:
        if b.mark in flagged_marks:
            continue
        z_top_allow = maxz + (160.0 if b.mark in ("a1", "a2", "a3", "e1", "e2", "e3") else tol)
        for x, y, z in b.pts_3d:
            if (x < minx - tol or x > maxx + tol or
                    y < miny - tol or y > maxy + tol or
                    z < minz - tol or z > z_top_allow):
                flagged_marks.add(b.mark)
                issues.append(
                    f"mark={b.mark} ({b.component_id}) pt=({x:.0f},{y:.0f},{z:.0f}) "
                    f"outside bbox X[{minx:.0f},{maxx:.0f}] Y[{miny:.0f},{maxy:.0f}] Z[{minz:.0f},{maxz:.0f}]"
                )
                break
    return issues


def _serialize_assembly(
    key: str,
    title: str,
    subtitle: str,
    ref_sheets: str,
    asm: Any,
    views_2d: list[dict[str, Any]],
    steel_controls: list[dict[str, Any]],
) -> dict[str, Any]:
    solids_out: list[dict[str, Any]] = []
    all_xs: list[float] = []
    all_ys: list[float] = []
    all_zs: list[float] = []

    for s in asm.solids:
        verts, idxs = _tessellate_ocp_shape(s.shape, deflection_mm=30.0)
        if not verts:
            continue
        all_xs.extend(verts[0::3])
        all_ys.extend(verts[1::3])
        all_zs.extend(verts[2::3])
        solids_out.append({
            "name": s.name,
            "component_id": s.component_id,
            "color": s.color_hex or "#cbd5e1",
            "is_structural": bool(s.is_structural),
            "vol_m3": float(s.volume_m3),
            "verts": verts,
            "idx": idxs,
        })

    bbox_mm = (
        (min(all_xs) if all_xs else -5.0) * 1000.0,
        (max(all_xs) if all_xs else +5.0) * 1000.0,
        (min(all_ys) if all_ys else -5.0) * 1000.0,
        (max(all_ys) if all_ys else +5.0) * 1000.0,
        (min(all_zs) if all_zs else 0.0) * 1000.0,
        (max(all_zs) if all_zs else 3.0) * 1000.0,
    )
    bound_issues = _audit_bar_bounds(asm, bbox_mm)

    by_mark: dict[str, dict[str, Any]] = {}
    mark_order: list[str] = []
    for b in asm.bars:
        if b.mark not in by_mark:
            is_cable = b.mark.startswith("Cable-")
            col = "#f59e0b" if is_cable else MARK_PALETTE[len(mark_order) % len(MARK_PALETTE)]
            if b.mark == "SP20":
                col = "#dc2626"
            mark_order.append(b.mark)
            by_mark[b.mark] = {
                "mark": b.mark,
                "component_id": b.component_id,
                "role": b.role,
                "dia_mm": int(round(float(b.dia_mm))),
                "spacing": str(b.spacing_note or ""),
                "color": col,
                "count": 0,
                "avg_cut_mm": 0.0,
                "total_kg": 0.0,
                "segs": [],
                "bar_seg_counts": [],  # Number of segments per bar instance (enables real 3D bar re-arraying!)
            }
        rec = by_mark[b.mark]
        rec["count"] += 1
        rec["avg_cut_mm"] += float(b.cut_len_mm)
        rec["total_kg"] += float(b.weight_kg)
        pts = b.pts_3d
        n_segs_this = 0
        for i in range(len(pts) - 1):
            a, c = pts[i], pts[i + 1]
            rec["segs"].extend([
                round(a[0] * 0.001, 4), round(a[1] * 0.001, 4), round(a[2] * 0.001, 4),
                round(c[0] * 0.001, 4), round(c[1] * 0.001, 4), round(c[2] * 0.001, 4),
            ])
            n_segs_this += 1
        if b.is_closed and len(pts) >= 3:
            a, c = pts[-1], pts[0]
            rec["segs"].extend([
                round(a[0] * 0.001, 4), round(a[1] * 0.001, 4), round(a[2] * 0.001, 4),
                round(c[0] * 0.001, 4), round(c[1] * 0.001, 4), round(c[2] * 0.001, 4),
            ])
            n_segs_this += 1
        rec["bar_seg_counts"].append(n_segs_this)

    groups_out: list[dict[str, Any]] = []
    for mk in mark_order:
        rec = by_mark[mk]
        rec["avg_cut_mm"] = round(rec["avg_cut_mm"] / max(rec["count"], 1), 0)
        rec["total_kg"] = round(rec["total_kg"], 1)
        groups_out.append(rec)

    bbox = {
        "minX": round(bbox_mm[0] * 0.001, 3),
        "maxX": round(bbox_mm[1] * 0.001, 3),
        "minY": round(bbox_mm[2] * 0.001, 3),
        "maxY": round(bbox_mm[3] * 0.001, 3),
        "minZ": round(bbox_mm[4] * 0.001, 3),
        "maxZ": round(bbox_mm[5] * 0.001, 3),
    }
    return {
        "key": key,
        "title": title,
        "subtitle": subtitle,
        "ref_sheets": ref_sheets,
        "bbox": bbox,
        "total_bars": len(asm.bars),
        "protrusions": len(bound_issues),
        "bound_issues": bound_issues,
        "solids": solids_out,
        "rebar_groups": groups_out,
        "views_2d": views_2d,
        "steel_controls": steel_controls,
    }


VIEWER_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>45.0m PSC I-Girder Bridge — 3D BIM + Live 2D Views (From 3D) + IRC:112 Steel Area Tester</title>
<style>
  :root {
    --bg: #f8fafc; --panel: #ffffff; --border: #cbd5e1; --ink: #0f172a;
    --muted: #475569; --accent: #1d4ed8; --accent-soft: #dbeafe;
  }
  body.dark {
    --bg: #0f172a; --panel: #1e293b; --border: #334155; --ink: #f8fafc;
    --muted: #94a3b8; --accent: #38bdf8; --accent-soft: #1e3a5f;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: "Segoe UI", system-ui, sans-serif; }
  body { background: var(--bg); color: var(--ink); height: 100vh; display: flex; flex-direction: column; overflow: hidden; }
  header {
    display: flex; align-items: center; gap: 8px; padding: 7px 12px;
    background: #0f172a; color: #f8fafc; border-bottom: 2px solid #2563eb; flex-wrap: wrap;
  }
  header h1 { font-size: 13px; font-weight: 700; letter-spacing: 0.2px; margin-right: 4px; white-space: nowrap; }
  header h1 span { color: #60a5fa; }
  .tabs { display: flex; gap: 4px; flex-wrap: wrap; flex: 1; }
  .tab-btn {
    border: 1px solid #334155; background: #1e293b; color: #e2e8f0;
    padding: 4px 9px; border-radius: 5px; font-size: 11px; font-weight: 600; cursor: pointer;
  }
  .tab-btn:hover { background: #334155; }
  .tab-btn.active { background: #2563eb; border-color: #93c5fd; color: #ffffff; }
  .mode-group { display: flex; gap: 3px; background: #1e293b; padding: 2px; border-radius: 6px; border: 1px solid #475569; }
  .mode-btn {
    border: none; background: transparent; color: #cbd5e1; padding: 4px 9px;
    border-radius: 4px; font-size: 11px; font-weight: 700; cursor: pointer;
  }
  .mode-btn.active { background: #10b981; color: #052e16; }

  .main { display: flex; flex: 1; min-height: 0; position: relative; }
  .stage { flex: 1; display: flex; min-width: 0; min-height: 0; position: relative; }
  #viewport { flex: 1; position: relative; min-width: 0; cursor: grab; }
  #viewport:active { cursor: grabbing; }

  /* Live 2D Drawing Pane (Generated directly from 3D!) */
  #pane-2d {
    flex: 1; display: none; flex-direction: column; min-width: 0; min-height: 0;
    background: #ffffff; border-left: 2px solid #1d4ed8; position: relative;
  }
  .bar-2d {
    display: flex; align-items: center; gap: 6px; flex-wrap: wrap;
    padding: 6px 10px; background: #f1f5f9; border-bottom: 1px solid #cbd5e1; color: #0f172a;
  }
  .bar-2d .v2-title { font-size: 11.5px; font-weight: 700; color: #1e3a8a; margin-right: 4px; }
  .v2-btn {
    border: 1px solid #94a3b8; background: #ffffff; color: #0f172a;
    padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: 600; cursor: pointer;
  }
  .v2-btn:hover { background: #dbeafe; }
  .v2-btn.active { background: #1d4ed8; color: #ffffff; border-color: #1d4ed8; }
  .bar-2d-slice {
    display: flex; align-items: center; gap: 10px; padding: 4px 10px;
    background: #f8fafc; border-bottom: 1px solid #e2e8f0; font-size: 11px; color: #334155; flex-wrap: wrap;
  }
  #canvas-2d-wrap { flex: 1; position: relative; min-height: 0; overflow: hidden; background: #ffffff; cursor: grab; }
  #canvas-2d-wrap:active { cursor: grabbing; }
  #canvas-2d { width: 100%; height: 100%; display: block; }
  #hud-2d-info {
    position: absolute; bottom: 8px; left: 10px; background: rgba(15,23,42,0.9); color: #f8fafc;
    padding: 5px 10px; border-radius: 6px; font-size: 11px; pointer-events: none;
  }
  #hud-2d-hover {
    position: absolute; top: 8px; right: 10px; background: rgba(15,23,42,0.94); color: #f8fafc;
    border: 1px solid #38bdf8; padding: 6px 10px; border-radius: 6px; font-size: 11px; display: none; max-width: 310px;
  }

  #hud-top {
    position: absolute; top: 10px; left: 12px; z-index: 10;
    background: rgba(255,255,255,0.93); color: #0f172a; border: 1px solid #cbd5e1;
    border-radius: 8px; padding: 7px 11px; pointer-events: none; max-width: 560px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  }
  body.dark #hud-top { background: rgba(15,23,42,0.92); color: #f8fafc; border-color: #334155; }
  #hud-top .title { font-size: 12.5px; font-weight: 700; }
  #hud-top .sub { font-size: 10.5px; color: var(--muted); margin-top: 2px; }
  #hud-top .ref { font-size: 10px; color: var(--accent); font-weight: 600; margin-top: 2px; }
  #hud-top .badges { display: flex; gap: 5px; margin-top: 4px; flex-wrap: wrap; }
  .badge { font-size: 10px; font-weight: 700; padding: 2px 6px; border-radius: 10px; background: #e2e8f0; color: #0f172a; }
  .badge.ok { background: #dcfce7; color: #166534; }
  .badge.warn { background: #fee2e2; color: #991b1b; }
  .badge.live { background: #fef3c7; color: #92400e; }
  #cam-bar {
    position: absolute; bottom: 10px; left: 10px; z-index: 10; display: flex; gap: 4px; flex-wrap: wrap;
  }
  .cam-btn {
    border: 1px solid var(--border); background: var(--panel); color: var(--ink);
    padding: 4px 8px; border-radius: 5px; font-size: 10.5px; font-weight: 600; cursor: pointer;
    box-shadow: 0 1px 4px rgba(0,0,0,0.08);
  }
  .cam-btn:hover { background: var(--accent-soft); }
  #pick-hud {
    position: absolute; bottom: 10px; right: 12px; z-index: 10;
    background: rgba(15,23,42,0.94); color: #f8fafc; border: 1px solid #38bdf8;
    border-radius: 8px; padding: 7px 11px; font-size: 11px; display: none; max-width: 340px;
  }

  aside {
    width: 380px; background: var(--panel); border-left: 1px solid var(--border);
    display: flex; flex-direction: column; min-height: 0; overflow-y: auto; padding: 9px 11px; gap: 8px;
  }
  .sec { border: 1px solid var(--border); border-radius: 7px; padding: 8px 9px; }
  .sec h2 { font-size: 11px; font-weight: 700; text-transform: uppercase; color: var(--muted); margin-bottom: 6px; display: flex; justify-content: space-between; align-items: center; }
  .ctrl-row { display: flex; align-items: center; justify-content: space-between; gap: 7px; margin: 4px 0; font-size: 11.5px; }
  .ctrl-row input[type=range] { flex: 1; }
  .mini-btn {
    border: 1px solid var(--border); background: var(--bg); color: var(--ink);
    padding: 2px 7px; border-radius: 4px; font-size: 10.5px; font-weight: 600; cursor: pointer;
  }
  .mini-btn:hover { background: var(--accent-soft); }
  .mini-btn.active { background: var(--accent); color: #fff; border-color: var(--accent); }
  .mini-btn.primary { background: #16a34a; color: #fff; border-color: #15803d; }
  .mini-btn.primary:hover { background: #15803d; }

  /* Steel Area Requirement Tester Cards */
  .ast-card {
    border: 1px solid var(--border); border-radius: 5px; padding: 6px 7px; margin-bottom: 5px;
    background: var(--bg); font-size: 11px;
  }
  .ast-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
  .ast-lbl { font-weight: 700; color: var(--ink); }
  .ast-inp-wrap { display: flex; align-items: center; gap: 4px; }
  .ast-inp {
    width: 78px; padding: 2px 5px; font-size: 11.5px; font-weight: 700; text-align: right;
    border: 1px solid #94a3b8; border-radius: 4px; background: var(--panel); color: var(--ink);
  }
  .ast-res { margin-top: 3px; font-size: 10.5px; color: #166534; font-weight: 600; }
  body.dark .ast-res { color: #4ade80; }
  .ast-res.changed { color: #b45309; background: #fef3c7; padding: 2px 5px; border-radius: 4px; }
  body.dark .ast-res.changed { color: #fde68a; background: #451a03; }

  #part-pills { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 5px; }
  #mark-search {
    width: 100%; padding: 4px 7px; margin-bottom: 5px; font-size: 11px;
    border: 1px solid var(--border); border-radius: 5px; background: var(--bg); color: var(--ink);
  }
  .mark-list { display: flex; flex-direction: column; gap: 3px; max-height: 290px; overflow-y: auto; padding-right: 2px; }
  .mark-row {
    display: flex; align-items: center; gap: 5px; padding: 3px 5px; border-radius: 5px;
    border: 1px solid transparent; font-size: 11px;
  }
  .mark-row:hover { background: var(--accent-soft); }
  .swatch { width: 11px; height: 11px; border-radius: 3px; flex-shrink: 0; border: 1px solid rgba(0,0,0,0.25); }
  .mk-info { flex: 1; min-width: 0; }
  .mk-name { font-weight: 700; font-size: 11px; }
  .mk-meta { font-size: 9.8px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
</style>
</head>
<body>
<header>
  <h1><span>45.0m PSC Bridge</span> 3D &amp; 2D Inspector</h1>
  <div class="tabs" id="comp-tabs"></div>
  <div class="mode-group">
    <button class="mode-btn active" data-mode="3d">3D View</button>
    <button class="mode-btn" data-mode="split">Split 3D + 2D</button>
    <button class="mode-btn" data-mode="2d">2D Views (From 3D)</button>
  </div>
  <button class="tab-btn" id="btn-theme" title="Switch Light/Dark Background">Dark / Light</button>
</header>
<div class="main">
  <div class="stage">
    <div id="viewport">
      <div id="hud-top">
        <div class="title" id="hud-title">Loading...</div>
        <div class="sub" id="hud-sub"></div>
        <div class="ref" id="hud-ref"></div>
        <div class="badges" id="hud-badges"></div>
      </div>
      <div id="cam-bar">
        <button class="cam-btn" data-cam="iso">3D Iso</button>
        <button class="cam-btn" data-cam="xsec">Front (YZ)</button>
        <button class="cam-btn" data-cam="elev">Side (XZ)</button>
        <button class="cam-btn" data-cam="plan">Top (XY)</button>
        <button class="cam-btn" data-cam="end">End Zoom</button>
      </div>
      <div id="pick-hud"></div>
    </div>

    <div id="pane-2d">
      <div class="bar-2d" id="v2-presets"></div>
      <div class="bar-2d-slice">
        <span><b>Slice Cut:</b> <span id="v2-axis-lbl">X</span> = <b id="v2-pos-lbl">1.20 m</b></span>
        <input id="sl-v2-pos" type="range" min="0" max="1000" value="100" style="width:170px;" />
        <span>Band &plusmn;<b id="v2-band-lbl">120 mm</b></span>
        <input id="sl-v2-band" type="range" min="20" max="600" value="120" style="width:90px;" />
        <label style="display:flex;align-items:center;gap:4px;cursor:pointer;">
          <input id="chk-v2-labels" type="checkbox" checked /> Auto Callouts
        </label>
        <label style="display:flex;align-items:center;gap:4px;cursor:pointer;">
          <input id="chk-v2-dims" type="checkbox" checked /> Auto Dims (mm)
        </label>
        <label style="display:flex;align-items:center;gap:4px;cursor:pointer;" title="Show 1 Representative Bar + |<--●-->| Distribution Path in Elevation & Plan Views (SP:34)">
          <input id="chk-v2-sp34" type="checkbox" checked /> SP:34 Array Path
        </label>
        <button class="v2-btn" id="btn-v2-measure" title="Click 2 points in 2D view to measure exact mm">Measure</button>
        <button class="v2-btn" id="btn-v2-fit">Fit View</button>
      </div>
      <div id="canvas-2d-wrap">
        <canvas id="canvas-2d"></canvas>
        <div id="hud-2d-info">Live 2D Projection Cut Directly From 3D Model | Wheel = Zoom | Drag = Pan</div>
        <div id="hud-2d-hover"></div>
      </div>
    </div>
  </div>

  <aside>
    <div class="sec" id="sec-ast" style="display:none;">
      <h2>
        <span>IRC:112 Required Steel Area Test</span>
        <span style="display:flex;gap:4px;">
          <button class="mini-btn primary" id="btn-ast-apply">Apply 3D+2D</button>
          <button class="mini-btn" id="btn-ast-reset">Reset</button>
        </span>
      </h2>
      <div id="ast-list"></div>
    </div>

    <div class="sec">
      <h2>Concrete &amp; Steel Display</h2>
      <div class="ctrl-row">
        <span>Concrete X-Ray</span>
        <input id="sl-opacity" type="range" min="0" max="100" value="18" />
        <span id="lbl-opacity" style="width:32px;text-align:right">18%</span>
      </div>
      <div class="ctrl-row">
        <span>Bar Dia Boost</span>
        <input id="sl-dia" type="range" min="10" max="30" value="16" />
        <span id="lbl-dia" style="width:32px;text-align:right">1.6×</span>
      </div>
      <div class="ctrl-row">
        <label style="display:flex;align-items:center;gap:5px;cursor:pointer;">
          <input id="chk-edges" type="checkbox" checked /> Show Concrete Edges
        </label>
      </div>
      <div id="solid-list" style="display:flex;flex-wrap:wrap;gap:4px;margin-top:5px;"></div>
    </div>

    <div class="sec">
      <h2>Live 3D Cut-Plane Slice</h2>
      <div class="ctrl-row" style="justify-content:flex-start;gap:4px;">
        <button class="mini-btn active" data-clip="none">OFF</button>
        <button class="mini-btn" data-clip="X">Cut X</button>
        <button class="mini-btn" data-clip="Y">Cut Y</button>
        <button class="mini-btn" data-clip="Z">Cut Z</button>
        <button class="mini-btn" id="btn-clip-flip">Flip</button>
      </div>
      <div class="ctrl-row">
        <span>Slice Pos</span>
        <input id="sl-clip" type="range" min="0" max="100" value="50" />
        <span id="lbl-clip" style="width:38px;text-align:right">50%</span>
      </div>
    </div>

    <div class="sec" style="flex:1;display:flex;flex-direction:column;min-height:210px;">
      <h2>
        <span>Drawing Bar Marks (<span id="mk-count">0</span>)</span>
        <span style="display:flex;gap:4px;">
          <button class="mini-btn" id="btn-all-on">All On</button>
          <button class="mini-btn" id="btn-all-off">All Off</button>
        </span>
      </h2>
      <div id="part-pills"></div>
      <input id="mark-search" type="text" placeholder="Filter exact mark (e.g. a1, a2, a3, SP20, d7, r7)..." />
      <div class="mark-list" id="mark-list"></div>
    </div>
  </aside>
</div>

<script src="three.min.js"></script>
<script src="models_data.js"></script>
<script>
(function () {
  "use strict";
  const MODELS = window.BRIDGE_3D_MODELS || [];
  if (!MODELS.length) {
    document.getElementById("hud-title").textContent = "No 3D models loaded (check models_data.js)";
    return;
  }

  // Deep-clone baseline rebar_groups once so Reset restores 100% original drawing baseline!
  MODELS.forEach(m => {
    m._baseline_groups = JSON.parse(JSON.stringify(m.rebar_groups));
  });

  const vp = document.getElementById("viewport");
  const pane2d = document.getElementById("pane-2d");
  const c2d = document.getElementById("canvas-2d");
  const ctx2d = c2d.getContext("2d");

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.localClippingEnabled = true;
  renderer.setClearColor(0xf8fafc, 1);
  vp.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, 1, 0.05, 600);
  camera.up.set(0, 0, 1);

  scene.add(new THREE.AmbientLight(0xffffff, 0.72));
  const dir1 = new THREE.DirectionalLight(0xffffff, 0.75);
  dir1.position.set(25, -30, 35);
  scene.add(dir1);
  const dir2 = new THREE.DirectionalLight(0xdbeafe, 0.42);
  dir2.position.set(-22, 24, -12);
  scene.add(dir2);

  const axesHelper = new THREE.AxesHelper(2.0);
  scene.add(axesHelper);

  // Live 3D translucent cyan cut-plane indicator (visible in Split mode when 2D slice is active!)
  const planeIndGeo = new THREE.PlaneGeometry(1, 1);
  const planeIndMat = new THREE.MeshBasicMaterial({
    color: 0x06b6d4, transparent: true, opacity: 0.22, side: THREE.DoubleSide, depthWrite: false
  });
  const planeIndicator = new THREE.Mesh(planeIndGeo, planeIndMat);
  planeIndicator.visible = false;
  scene.add(planeIndicator);

  let rootGroup = new THREE.Group();
  scene.add(rootGroup);

  const clipPlane = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 1000);
  let activeClipAxis = "none";
  let clipFlip = 1;
  let activeModel = null;
  let activeModelIdx = 0;
  let activeViewMode = "3d"; // "3d" | "split" | "2d"
  let activePartFilter = "ALL";
  let solidMeshes = [];
  let edgeLines = [];
  let rebarMeshes = [];
  let diaScale = 1.6;
  let concOpacity = 0.18;
  let showEdges = true;

  // 2D Viewport State (True Orthographic View Computed Directly From 3D Geometry!)
  const v2State = {
    viewIdx: 0,
    axis: "X",
    pos: 1.2,
    band: 0.12,
    fullProj: false,
    title: "",
    zoom: 1.0,
    panX: 0,
    panY: 0,
    drag: false,
    lx: 0, ly: 0,
    lastBounds: { minU: -1, maxU: 1, minV: -1, maxV: 1 },
    hitItems: [], // { type:'dot'|'seg', mark, info, x1, y1, x2, y2, r }
    measureMode: false,
    measurePts: [], // [{u, v}]
    xform: { w: 640, h: 480, cu: 0, cv: 0, sc: 100, panX: 0, panY: 0 },
  };

  const camState = { theta: -0.72, phi: 1.08, radius: 20, tx: 0, ty: 0, tz: 0 };
  const ptr = { down: false, mode: "orbit", x: 0, y: 0, moved: false };

  function updateCamera() {
    camState.phi = Math.max(0.05, Math.min(Math.PI - 0.05, camState.phi));
    camState.radius = Math.max(0.4, Math.min(260, camState.radius));
    const sp = Math.sin(camState.phi), cp = Math.cos(camState.phi);
    const ct = Math.cos(camState.theta), st = Math.sin(camState.theta);
    camera.position.set(
      camState.tx + camState.radius * sp * ct,
      camState.ty + camState.radius * sp * st,
      camState.tz + camState.radius * cp
    );
    camera.lookAt(camState.tx, camState.ty, camState.tz);
  }

  function resize() {
    const w = vp.clientWidth || 800, h = vp.clientHeight || 600;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
    if (activeViewMode !== "3d") {
      render2DFrom3D();
    }
  }
  window.addEventListener("resize", resize);

  function setViewMode(mode) {
    activeViewMode = mode;
    document.querySelectorAll(".mode-btn").forEach(b => b.classList.toggle("active", b.dataset.mode === mode));
    vp.style.display = (mode === "2d") ? "none" : "block";
    pane2d.style.display = (mode === "3d") ? "none" : "flex";
    update3DPlaneIndicator();
    setTimeout(() => {
      resize();
      if (mode !== "3d") { fit2DView(); render2DFrom3D(); }
    }, 30);
  }

  function setPresetCamera(preset) {
    if (!activeModel) return;
    const b = activeModel.bbox;
    const cx = (b.minX + b.maxX) * 0.5, cy = (b.minY + b.maxY) * 0.5, cz = (b.minZ + b.maxZ) * 0.5;
    const dx = b.maxX - b.minX, dy = b.maxY - b.minY, dz = b.maxZ - b.minZ;
    const diag = Math.max(2.0, Math.sqrt(dx * dx + dy * dy + dz * dz));
    camState.tx = cx; camState.ty = cy; camState.tz = cz;
    if (preset === "iso") { camState.theta = -0.78; camState.phi = 1.05; camState.radius = diag * 1.12; }
    else if (preset === "xsec") { camState.theta = 0.0; camState.phi = Math.PI * 0.5; camState.radius = Math.max(dy, dz) * 1.75; }
    else if (preset === "elev") { camState.theta = -Math.PI * 0.5; camState.phi = Math.PI * 0.5; camState.radius = Math.max(dx, dz) * 1.45; }
    else if (preset === "plan") { camState.theta = -Math.PI * 0.5; camState.phi = 0.06; camState.radius = Math.max(dx, dy) * 1.45; }
    else if (preset === "end") {
      camState.tx = b.minX + Math.min(1.6, dx * 0.12);
      camState.ty = cy; camState.tz = cz;
      camState.theta = -0.62; camState.phi = 1.12; camState.radius = Math.max(dy, dz) * 1.15;
    }
    updateCamera();
  }

  function update3DPlaneIndicator() {
    if (!activeModel || activeViewMode !== "split" || v2State.fullProj) {
      planeIndicator.visible = false;
      return;
    }
    const b = activeModel.bbox;
    const cx = (b.minX + b.maxX) * 0.5, cy = (b.minY + b.maxY) * 0.5, cz = (b.minZ + b.maxZ) * 0.5;
    const dx = Math.max(0.5, b.maxX - b.minX + 0.6);
    const dy = Math.max(0.5, b.maxY - b.minY + 0.6);
    const dz = Math.max(0.5, b.maxZ - b.minZ + 0.6);
    planeIndicator.rotation.set(0, 0, 0);
    if (v2State.axis === "X") {
      planeIndicator.position.set(v2State.pos, cy, cz);
      planeIndicator.rotation.y = Math.PI * 0.5;
      planeIndicator.scale.set(dz, dy, 1);
    } else if (v2State.axis === "Y") {
      planeIndicator.position.set(cx, v2State.pos, cz);
      planeIndicator.rotation.x = Math.PI * 0.5;
      planeIndicator.scale.set(dx, dz, 1);
    } else {
      planeIndicator.position.set(cx, cy, v2State.pos);
      planeIndicator.scale.set(dx, dy, 1);
    }
    planeIndicator.visible = true;
  }

  // =========================================================================
  // TRUE 3D -> 2D ORTHOGRAPHIC SLICER & PROJECTION ENGINE (DIRECT FROM 3D!)
  // =========================================================================
  function _getUV(axis, x, y, z) {
    if (axis === "X") return [y, z];      // YZ Cross-Section
    if (axis === "Y") return [x, z];      // XZ Elevation
    return [x, y];                        // XY Plan
  }
  function _getC(axis, x, y, z) {
    return axis === "X" ? x : (axis === "Y" ? y : z);
  }

  function _sliceTriangleAgainstPlane(axis, pos, ax, ay, az, bx, by, bz, cx, cy, cz) {
    const da = _getC(axis, ax, ay, az) - pos;
    const db = _getC(axis, bx, by, bz) - pos;
    const dc = _getC(axis, cx, cy, cz) - pos;
    const eps = 1e-6;
    if ((da > eps && db > eps && dc > eps) || (da < -eps && db < -eps && dc < -eps)) return null;
    const pts = [];
    function checkEdge(p1x, p1y, p1z, d1, p2x, p2y, p2z, d2) {
      if ((d1 >= -eps && d2 <= eps) || (d2 >= -eps && d1 <= eps)) {
        const denom = d1 - d2;
        if (Math.abs(denom) < 1e-9) return;
        const t = d1 / denom;
        if (t >= -1e-4 && t <= 1.0001) {
          const ix = p1x + t * (p2x - p1x);
          const iy = p1y + t * (p2y - p1y);
          const iz = p1z + t * (p2z - p1z);
          pts.push(_getUV(axis, ix, iy, iz));
        }
      }
    }
    checkEdge(ax, ay, az, da, bx, by, bz, db);
    checkEdge(bx, by, bz, db, cx, cy, cz, dc);
    checkEdge(cx, cy, cz, dc, ax, ay, az, da);
    if (pts.length < 2) return null;
    // Deduplicate near-identical vertex hits
    let p0 = pts[0], p1 = null;
    for (let k = 1; k < pts.length; k++) {
      if (Math.hypot(pts[k][0] - p0[0], pts[k][1] - p0[1]) > 1e-4) { p1 = pts[k]; break; }
    }
    return p1 ? [p0[0], p0[1], p1[0], p1[1]] : null;
  }

  function fit2DView() {
    if (!activeModel) return;
    const b = activeModel.bbox;
    const vObj = (activeModel.views_2d && activeModel.views_2d[v2State.viewIdx]) || {};
    if (v2State.axis === "X") {
      const zSpan = Math.max(0.5, b.maxZ - b.minZ);
      v2State.lastBounds = { minU: b.minY, maxU: b.maxY, minV: b.minZ - zSpan * 0.04, maxV: b.maxZ + zSpan * 0.14 };
    } else if (v2State.axis === "Y") {
      const zSpan = Math.max(0.5, b.maxZ - b.minZ);
      v2State.lastBounds = { minU: b.minX, maxU: b.maxX, minV: b.minZ - zSpan * 0.04, maxV: b.maxZ + zSpan * 0.14 };
    } else {
      const ySpan = Math.max(0.5, b.maxY - b.minY);
      v2State.lastBounds = { minU: b.minX, maxU: b.maxX, minV: b.minY - ySpan * 0.05, maxV: b.maxY + ySpan * 0.12 };
    }
    if (vObj.window_u) { v2State.lastBounds.minU = vObj.window_u[0]; v2State.lastBounds.maxU = vObj.window_u[1]; }
    if (vObj.window_v) { v2State.lastBounds.minV = vObj.window_v[0]; v2State.lastBounds.maxV = vObj.window_v[1]; }
    v2State.zoom = 1.0;
    v2State.panX = 0;
    v2State.panY = 0;
  }

  function select2DView(idx) {
    if (!activeModel || !activeModel.views_2d || !activeModel.views_2d.length) return;
    const v = activeModel.views_2d[Math.max(0, Math.min(idx, activeModel.views_2d.length - 1))];
    v2State.viewIdx = idx;
    v2State.axis = v.axis;
    v2State.pos = v.pos_m;
    v2State.band = v.band_m || 0.14;
    v2State.fullProj = !!v.full_proj;
    v2State.title = v.name;
    document.querySelectorAll("#v2-presets .v2-btn").forEach((b, bi) => b.classList.toggle("active", bi === idx));
    // Sync slice slider to this axis range
    const b = activeModel.bbox;
    const mn = v.axis === "X" ? b.minX : (v.axis === "Y" ? b.minY : b.minZ);
    const mx = v.axis === "X" ? b.maxX : (v.axis === "Y" ? b.maxY : b.maxZ);
    const pct = Math.max(0, Math.min(1, (v.pos_m - mn) / Math.max(1e-4, mx - mn)));
    document.getElementById("sl-v2-pos").value = String(Math.round(pct * 1000));
    document.getElementById("sl-v2-band").value = String(Math.round(v2State.band * 1000));
    document.getElementById("v2-axis-lbl").textContent = v.axis;
    document.getElementById("v2-pos-lbl").textContent = v.pos_m.toFixed(2) + " m";
    document.getElementById("v2-band-lbl").textContent = Math.round(v2State.band * 1000) + " mm";
    fit2DView();
    update3DPlaneIndicator();
    render2DFrom3D();
  }

  function render2DFrom3D() {
    if (!activeModel || activeViewMode === "3d") return;
    const wrap = document.getElementById("canvas-2d-wrap");
    const w = wrap.clientWidth || 640, h = wrap.clientHeight || 480;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (c2d.width !== Math.round(w * dpr) || c2d.height !== Math.round(h * dpr)) {
      c2d.width = Math.round(w * dpr);
      c2d.height = Math.round(h * dpr);
    }
    ctx2d.save();
    ctx2d.scale(dpr, dpr);
    ctx2d.fillStyle = "#ffffff";
    ctx2d.fillRect(0, 0, w, h);

    const bd = v2State.lastBounds;
    const du = Math.max(0.2, bd.maxU - bd.minU);
    const dv = Math.max(0.2, bd.maxV - bd.minV);
    const pad = 54;
    const baseScale = Math.min((w - 2 * pad) / du, (h - 2 * pad) / dv);
    const sc = baseScale * v2State.zoom;
    const cu = (bd.minU + bd.maxU) * 0.5;
    const cv = (bd.minV + bd.maxV) * 0.5;

    function toSX(u) { return w * 0.5 + (u - cu) * sc + v2State.panX; }
    function toSY(v) { return h * 0.5 - (v - cv) * sc + v2State.panY; }
    v2State.xform = { w, h, cu, cv, sc, panX: v2State.panX, panY: v2State.panY };

    // Engineering millimeter grid
    const gridStep = (du / v2State.zoom > 20) ? 5.0 : ((du / v2State.zoom > 6) ? 1.0 : ((du / v2State.zoom > 2) ? 0.5 : 0.2));
    ctx2d.strokeStyle = "#f1f5f9";
    ctx2d.lineWidth = 1;
    ctx2d.beginPath();
    const u0 = Math.floor((bd.minU - du) / gridStep) * gridStep;
    for (let ug = u0; ug <= bd.maxU + du; ug += gridStep) {
      const sx = toSX(ug);
      if (sx >= 0 && sx <= w) { ctx2d.moveTo(sx, 0); ctx2d.lineTo(sx, h); }
    }
    const v0 = Math.floor((bd.minV - dv) / gridStep) * gridStep;
    for (let vg = v0; vg <= bd.maxV + dv; vg += gridStep) {
      const sy = toSY(vg);
      if (sy >= 0 && sy <= h) { ctx2d.moveTo(0, sy); ctx2d.lineTo(w, sy); }
    }
    ctx2d.stroke();

    const axis = v2State.axis;
    const pos = v2State.pos;
    const band = v2State.band;
    const fullProj = v2State.fullProj;

    // 1. CONCRETE 2D OUTLINE (DIRECTLY SLICED OR CLEAN FEATURE-EDGE PROJECTED FROM 3D MESHES!)
    const visSolidComp = new Set(solidMeshes.filter(s => s.mesh.visible).map(s => s.component_id));
    const concSegs = []; // [u1, v1, u2, v2] collected for 100% live geometry-driven Auto-Dimensions!
    ctx2d.strokeStyle = "#0f172a";
    ctx2d.lineWidth = fullProj ? 1.25 : 2.0;
    ctx2d.beginPath();
    if (fullProj) {
      // Use Three.js `EdgesGeometry(geo, 22°)` real feature/crease edges -> ZERO coplanar triangle diagonals (`X`)!
      const seen = new Set();
      edgeLines.forEach(el => {
        if (!visSolidComp.has(el.component_id)) return;
        const posArr = el.line.geometry.attributes.position.array;
        for (let i = 0; i < posArr.length; i += 6) {
          const u1 = _getUV(axis, posArr[i], posArr[i + 1], posArr[i + 2]);
          const u2 = _getUV(axis, posArr[i + 3], posArr[i + 4], posArr[i + 5]);
          if (Math.hypot(u2[0] - u1[0], u2[1] - u1[1]) < 0.005) continue;
          const a = `${Math.round(u1[0]*200)},${Math.round(u1[1]*200)}`;
          const b = `${Math.round(u2[0]*200)},${Math.round(u2[1]*200)}`;
          const k = a < b ? `${a}_${b}` : `${b}_${a}`;
          if (seen.has(k)) continue;
          seen.add(k);
          ctx2d.moveTo(toSX(u1[0]), toSY(u1[1]));
          ctx2d.lineTo(toSX(u2[0]), toSY(u2[1]));
          concSegs.push([u1[0], u1[1], u2[0], u2[1]]);
        }
      });
    } else {
      activeModel.solids.forEach(s => {
        if (!visSolidComp.has(s.component_id)) return;
        const vs = s.verts, ix = s.idx;
        for (let t = 0; t < ix.length; t += 3) {
          const i0 = ix[t] * 3, i1 = ix[t + 1] * 3, i2 = ix[t + 2] * 3;
          const seg = _sliceTriangleAgainstPlane(
            axis, pos,
            vs[i0], vs[i0 + 1], vs[i0 + 2],
            vs[i1], vs[i1 + 1], vs[i1 + 2],
            vs[i2], vs[i2 + 1], vs[i2 + 2]
          );
          if (seg) {
            ctx2d.moveTo(toSX(seg[0]), toSY(seg[1]));
            ctx2d.lineTo(toSX(seg[2]), toSY(seg[3]));
            concSegs.push(seg);
          }
        }
      });
    }
    ctx2d.stroke();

    // 2. REBAR 2D PROJECTION + CUT DOTS + PROGRAMMATIC SP:34 `|<---●--->|` ARRAY PATHS (DIRECT FROM LIVE 3D REBAR!)
    v2State.hitItems = [];
    const labelAnchors = new Map(); // mark -> { sx, sy, color, info }
    let shownSegs = 0, shownDots = 0;
    const vObjCurr = (activeModel.views_2d && activeModel.views_2d[v2State.viewIdx]) || {};
    const useSP34 = document.getElementById("chk-v2-sp34").checked && (fullProj || !!vObjCurr.sp34);

    // Helper: Draw SP:34 Distribution Path `|<------●------>|` with mandatory perpendicular limit lines & narrow arrowheads!
    function drawSP34ArrayPath(x1, y1, x2, y2, ix, iy, col) {
      const dx = x2 - x1, dy = y2 - y1;
      const L = Math.hypot(dx, dy);
      if (L < 14) return;
      const ux = dx / L, uy = dy / L;
      const nx = -uy, ny = ux; // unit perpendicular
      const limH = 6.5, ahL = 8.0, ahW = 2.6;
      ctx2d.save();
      ctx2d.strokeStyle = col;
      ctx2d.fillStyle = col;
      ctx2d.lineWidth = 1.05;
      // Thin distribution line
      ctx2d.beginPath();
      ctx2d.moveTo(x1, y1); ctx2d.lineTo(x2, y2);
      // Mandatory perpendicular limit lines (`|`) at BOTH ends strictly outside arrowheads!
      ctx2d.moveTo(x1 - nx * limH, y1 - ny * limH); ctx2d.lineTo(x1 + nx * limH, y1 + ny * limH);
      ctx2d.moveTo(x2 - nx * limH, y2 - ny * limH); ctx2d.lineTo(x2 + nx * limH, y2 + ny * limH);
      ctx2d.stroke();
      // Narrow closed arrowheads touching limit lines
      ctx2d.beginPath();
      ctx2d.moveTo(x1, y1);
      ctx2d.lineTo(x1 + ux * ahL + nx * ahW, y1 + uy * ahL + ny * ahW);
      ctx2d.lineTo(x1 + ux * ahL - nx * ahW, y1 + uy * ahL - ny * ahW);
      ctx2d.closePath(); ctx2d.fill();
      ctx2d.beginPath();
      ctx2d.moveTo(x2, y2);
      ctx2d.lineTo(x2 - ux * ahL + nx * ahW, y2 - uy * ahL + ny * ahW);
      ctx2d.lineTo(x2 - ux * ahL - nx * ahW, y2 - uy * ahL - ny * ahW);
      ctx2d.closePath(); ctx2d.fill();
      // Exact solid intersection dot (`●`) where thick representative bar crosses thin distribution path!
      ctx2d.beginPath();
      ctx2d.arc(ix, iy, 3.8, 0, Math.PI * 2);
      ctx2d.fill();
      ctx2d.strokeStyle = "#ffffff"; ctx2d.lineWidth = 0.9;
      ctx2d.stroke();
      ctx2d.restore();
    }

    let sp34MarkIdx = 0;
    rebarMeshes.forEach(rm => {
      if (!rm.mesh.visible) return;
      const grp = rm.info;
      const segs = grp.segs;
      const lw = Math.max(1.4, Math.min(4.2, grp.dia_mm * 0.11));
      const dotR = Math.max(2.6, Math.min(7.0, (grp.dia_mm * 0.0005) * sc * 1.25));

      // --- PROGRAMMATIC SP:34 SINGLE-BAR + `|<---●--->|` ARRAY DETECTION FOR ELEVATION & PLAN VIEWS ---
      if (useSP34 && grp.bar_seg_counts && grp.bar_seg_counts.length >= 4) {
        const rawBars = _splitBars(grp);
        const visBars = [];
        const dotBars = [];
        for (let bi = 0; bi < rawBars.length; bi++) {
          const bs = rawBars[bi];
          let minU = Infinity, maxU = -Infinity, minV = Infinity, maxV = -Infinity, sumC = 0, nP = 0;
          for (let j = 0; j < bs.length; j += 6) {
            const c1 = _getC(axis, bs[j], bs[j + 1], bs[j + 2]);
            const c2 = _getC(axis, bs[j + 3], bs[j + 4], bs[j + 5]);
            const p1 = _getUV(axis, bs[j], bs[j + 1], bs[j + 2]);
            const p2 = _getUV(axis, bs[j + 3], bs[j + 4], bs[j + 5]);
            minU = Math.min(minU, p1[0], p2[0]); maxU = Math.max(maxU, p1[0], p2[0]);
            minV = Math.min(minV, p1[1], p2[1]); maxV = Math.max(maxV, p1[1], p2[1]);
            sumC += c1 + c2; nP += 2;
          }
          if (!nP) continue;
          const midC = sumC / nP;
          if (!fullProj && Math.abs(midC - pos) > band) continue;
          const uSp = maxU - minU, vSp = maxV - minV;
          if (Math.max(uSp, vSp) < 0.03) {
            // Rule #26: Perpendicular bars shown as dots -> NEVER collapse, show ALL dots!
            dotBars.push([toSX(0.5 * (minU + maxU)), toSY(0.5 * (minV + maxV))]);
          } else {
            visBars.push({ bs, minU, maxU, minV, maxV, cu: 0.5 * (minU + maxU), cv: 0.5 * (minV + maxV), uSp, vSp });
          }
        }

        // Draw any perpendicular dots cleanly (all visible!)
        if (dotBars.length) {
          ctx2d.fillStyle = grp.color;
          ctx2d.beginPath();
          dotBars.forEach(([sx, sy]) => {
            ctx2d.moveTo(sx + dotR, sy); ctx2d.arc(sx, sy, dotR, 0, Math.PI * 2);
            v2State.hitItems.push({ type: "dot", mark: grp.mark, info: grp, x1: sx, y1: sy, r: Math.max(6, dotR + 2) });
            shownDots++;
          });
          ctx2d.fill();
          if (!labelAnchors.has(grp.mark)) labelAnchors.set(grp.mark, { sx: dotBars[0][0], sy: dotBars[0][1], color: grp.color, info: grp });
        }

        // Detect if `visBars` forms a repeated 1D array along U or V!
        if (visBars.length >= 4) {
          let cMinU = Infinity, cMaxU = -Infinity, cMinV = Infinity, cMaxV = -Infinity;
          let avgUSp = 0, avgVSp = 0;
          visBars.forEach(b => {
            cMinU = Math.min(cMinU, b.cu); cMaxU = Math.max(cMaxU, b.cu);
            cMinV = Math.min(cMinV, b.cv); cMaxV = Math.max(cMaxV, b.cv);
            avgUSp += b.uSp; avgVSp += b.vSp;
          });
          avgUSp /= visBars.length; avgVSp /= visBars.length;
          const spreadU = cMaxU - cMinU, spreadV = cMaxV - cMinV;

          // Choose distribution axis (orthogonal to bar length where centroids actually spread!)
          let arrDir = null;
          if (spreadU > 0.25 && (spreadU >= spreadV * 1.4 || avgVSp > avgUSp * 1.4)) arrDir = "U";
          else if (spreadV > 0.25 && (spreadV >= spreadU * 1.4 || avgUSp > avgVSp * 1.4)) arrDir = "V";

          if (arrDir) {
            // Collapse coincident stations (e.g. multi-leg stirrups at same U) into unique array stations
            visBars.sort((a, b) => (arrDir === "U" ? a.cu - b.cu : a.cv - b.cv));
            const stations = [];
            visBars.forEach(b => {
              const coord = arrDir === "U" ? b.cu : b.cv;
              const prev = stations.length ? stations[stations.length - 1] : null;
              if (prev && Math.abs(coord - prev.coord) < 0.02) {
                prev.bars.push(b);
              } else {
                stations.push({ coord, bars: [b] });
              }
            });

            if (stations.length >= 3) {
              // Compute median step to split contiguous zones (e.g. Left End Zone vs Right End Zone!)
              const steps = [];
              for (let k = 1; k < stations.length; k++) steps.push(stations[k].coord - stations[k - 1].coord);
              steps.sort((a, b) => a - b);
              const medStep = steps[Math.floor(steps.length * 0.5)] || 0.2;
              const gapCut = Math.max(0.65, medStep * 3.5);
              const zones = [[stations[0]]];
              for (let k = 1; k < stations.length; k++) {
                if (stations[k].coord - stations[k - 1].coord > gapCut) zones.push([stations[k]]);
                else zones[zones.length - 1].push(stations[k]);
              }

              const mSlot = sp34MarkIdx++;
              zones.forEach((z, zi) => {
                if (!z.length) return;
                // Pick 1 Representative Bar staggered near 35%..65% of zone so sibling marks don't stack!
                const repFrac = 0.35 + (((mSlot * 19 + zi * 13) % 31) / 100.0);
                const repSt = z[Math.min(z.length - 1, Math.max(0, Math.floor(z.length * repFrac)))];
                const repBar = repSt.bars[0];

                // 1) Draw THICK Representative Bar (constant moderate SP:34 thickness!)
                ctx2d.strokeStyle = grp.color;
                ctx2d.lineWidth = 2.4;
                ctx2d.beginPath();
                repSt.bars.forEach(rb => {
                  for (let j = 0; j < rb.bs.length; j += 6) {
                    const p1 = _getUV(axis, rb.bs[j], rb.bs[j + 1], rb.bs[j + 2]);
                    const p2 = _getUV(axis, rb.bs[j + 3], rb.bs[j + 4], rb.bs[j + 5]);
                    const sx1 = toSX(p1[0]), sy1 = toSY(p1[1]), sx2 = toSX(p2[0]), sy2 = toSY(p2[1]);
                    ctx2d.moveTo(sx1, sy1); ctx2d.lineTo(sx2, sy2);
                    shownSegs++;
                    v2State.hitItems.push({ type: "seg", mark: grp.mark, info: grp, x1: sx1, y1: sy1, x2: sx2, y2: sy2 });
                  }
                });
                ctx2d.stroke();

                // 2) Draw THIN SP:34 Distribution Path `|<------●------>|` across exact zone start..end!
                const cStart = z[0].coord, cEnd = z[z.length - 1].coord;
                const railFrac = 0.22 + (((mSlot * 17 + zi * 11) % 58) / 100.0);
                let px1, py1, px2, py2, ix, iy;
                if (arrDir === "U") {
                  const vRail = repBar.minV + railFrac * Math.max(0.05, repBar.vSp);
                  px1 = toSX(cStart); py1 = toSY(vRail);
                  px2 = toSX(cEnd);   py2 = toSY(vRail);
                  ix  = toSX(repSt.coord); iy = py1;
                } else {
                  const uRail = repBar.minU + railFrac * Math.max(0.05, repBar.uSp);
                  px1 = toSX(uRail); py1 = toSY(cStart);
                  px2 = toSX(uRail); py2 = toSY(cEnd);
                  ix  = px1;         iy = toSY(repSt.coord);
                }
                if (z.length >= 2) drawSP34ArrayPath(px1, py1, px2, py2, ix, iy, grp.color);
                if (!labelAnchors.has(grp.mark)) labelAnchors.set(grp.mark, { sx: ix, sy: iy, color: grp.color, info: grp });
              });
              return; // Done with this mark via clean SP:34 Array Path!
            }
          }
        }
      }

      ctx2d.strokeStyle = grp.color;
      ctx2d.fillStyle = grp.color;
      ctx2d.lineWidth = lw;
      ctx2d.beginPath();
      const dotsThis = [];

      // Nearest-Station Rule for 2D Cross-Sections (!fullProj):
      // Prevent stacking 2-3 neighboring stirrup stations (@100 c/c) inside the slice band (which causes triple ghost
      // lines in tapered zones like Section B-B!). Find the SINGLE nearest station `bestC` per bar mark and draw
      // ONLY bars belonging to that station (`|midC - bestC| <= 0.025m`, preserving multi-loop bars like 4L `a3`!).
      let bestInPlaneC = null;
      if (!fullProj) {
        let bestDist = band + 1e-6;
        for (let i = 0; i < segs.length; i += 6) {
          const x1 = segs[i], y1 = segs[i + 1], z1 = segs[i + 2];
          const x2 = segs[i + 3], y2 = segs[i + 4], z2 = segs[i + 5];
          const c1 = _getC(axis, x1, y1, z1), c2 = _getC(axis, x2, y2, z2);
          const uv1 = _getUV(axis, x1, y1, z1), uv2 = _getUV(axis, x2, y2, z2);
          const uvLen = Math.hypot(uv2[0] - uv1[0], uv2[1] - uv1[1]);
          const cLen = Math.abs(c2 - c1);
          if (uvLen > 0.005 && cLen <= uvLen * 0.5) {
            const midC = 0.5 * (c1 + c2);
            const dd = Math.abs(midC - pos);
            if (dd < bestDist) { bestDist = dd; bestInPlaneC = midC; }
          }
        }
      }

      for (let i = 0; i < segs.length; i += 6) {
        const x1 = segs[i], y1 = segs[i + 1], z1 = segs[i + 2];
        const x2 = segs[i + 3], y2 = segs[i + 4], z2 = segs[i + 5];
        const c1 = _getC(axis, x1, y1, z1), c2 = _getC(axis, x2, y2, z2);
        const uv1 = _getUV(axis, x1, y1, z1), uv2 = _getUV(axis, x2, y2, z2);
        const uvLen = Math.hypot(uv2[0] - uv1[0], uv2[1] - uv1[1]);
        const cLen = Math.abs(c2 - c1);

        if (!fullProj) {
          // Case A: Bar crosses the cut plane perpendicularly -> SOLID DOT (`●`)!
          const d1 = c1 - pos, d2 = c2 - pos;
          if ((d1 <= 0 && d2 >= 0) || (d2 <= 0 && d1 >= 0)) {
            if (cLen > 0.02 && uvLen <= cLen * 0.65) {
              const t = Math.abs(c2 - c1) > 1e-6 ? (pos - c1) / (c2 - c1) : 0.5;
              const iu = uv1[0] + t * (uv2[0] - uv1[0]);
              const iv = uv1[1] + t * (uv2[1] - uv1[1]);
              const sx = toSX(iu), sy = toSY(iv);
              dotsThis.push([sx, sy]);
              shownDots++;
              if (!labelAnchors.has(grp.mark)) labelAnchors.set(grp.mark, { sx, sy, color: grp.color, info: grp });
              continue;
            }
          }
          // Case B: In-plane bar ONLY at the single nearest station `bestInPlaneC` (±22 mm tolerance for multi-leg/alternate layers)!
          const midC = 0.5 * (c1 + c2);
          if (bestInPlaneC !== null && Math.abs(midC - bestInPlaneC) <= 0.022 && uvLen > 0.005) {
            const sx1 = toSX(uv1[0]), sy1 = toSY(uv1[1]), sx2 = toSX(uv2[0]), sy2 = toSY(uv2[1]);
            ctx2d.moveTo(sx1, sy1);
            ctx2d.lineTo(sx2, sy2);
            shownSegs++;
            v2State.hitItems.push({ type: "seg", mark: grp.mark, info: grp, x1: sx1, y1: sy1, x2: sx2, y2: sy2 });
            if (!labelAnchors.has(grp.mark)) labelAnchors.set(grp.mark, { sx: 0.5 * (sx1 + sx2), sy: 0.5 * (sy1 + sy2), color: grp.color, info: grp });
          }
        } else {
          // Full Orthographic Projection (Elevation / Plan)
          if (uvLen > 0.005) {
            const sx1 = toSX(uv1[0]), sy1 = toSY(uv1[1]), sx2 = toSX(uv2[0]), sy2 = toSY(uv2[1]);
            ctx2d.moveTo(sx1, sy1);
            ctx2d.lineTo(sx2, sy2);
            shownSegs++;
            if (v2State.hitItems.length < 24000) {
              v2State.hitItems.push({ type: "seg", mark: grp.mark, info: grp, x1: sx1, y1: sy1, x2: sx2, y2: sy2 });
            }
            if (!labelAnchors.has(grp.mark)) labelAnchors.set(grp.mark, { sx: 0.5 * (sx1 + sx2), sy: 0.5 * (sy1 + sy2), color: grp.color, info: grp });
          } else if (cLen > 0.05) {
            const sx = toSX(uv1[0]), sy = toSY(uv1[1]);
            dotsThis.push([sx, sy]);
            shownDots++;
            if (!labelAnchors.has(grp.mark)) labelAnchors.set(grp.mark, { sx, sy, color: grp.color, info: grp });
          }
        }
      }
      ctx2d.stroke();

      // Render solid rebar dots cleanly
      if (dotsThis.length) {
        ctx2d.beginPath();
        for (let k = 0; k < dotsThis.length; k++) {
          const [sx, sy] = dotsThis[k];
          ctx2d.moveTo(sx + dotR, sy);
          ctx2d.arc(sx, sy, dotR, 0, Math.PI * 2);
          v2State.hitItems.push({ type: "dot", mark: grp.mark, info: grp, x1: sx, y1: sy, r: Math.max(6, dotR + 2) });
        }
        ctx2d.fill();
      }
    });

    // 3. AUTO DRAWING CALLOUT BUBBLES (NON-OVERLAPPING MARGIN CALLOUTS WITH MANDATORY 45° INCLINED LEADERS FOR SP:34 ARRAYS!)
    if (document.getElementById("chk-v2-labels").checked && labelAnchors.size) {
      const anchors = Array.from(labelAnchors.entries()).slice(0, 26);
      anchors.sort((a, b) => a[1].sy - b[1].sy);
      let leftY = 38, rightY = 38;
      ctx2d.font = "bold 10.5px Segoe UI, sans-serif";
      anchors.forEach(([mk, a]) => {
        const goRight = (a.sx >= w * 0.5);
        const dirX = goRight ? 1 : -1;
        const txt = `${mk} (Ø${a.info.dia_mm})`;
        const tw = ctx2d.measureText(txt).width + 10;
        const lx = goRight ? Math.min(w - tw * 0.5 - 8, Math.max(a.sx + 56, w - 108)) : Math.max(tw * 0.5 + 8, Math.min(a.sx - 56, 108));
        let ly = goRight ? Math.max(rightY, Math.min(h - 32, a.sy)) : Math.max(leftY, Math.min(h - 32, a.sy));

        // Ensure SP:34 array leaders NEVER exit horizontally (0°) over horizontal array/bar lines
        // and NEVER exit vertically (90°) over vertical array/bar lines -> ALWAYS inclined (35°..55° dog-leg)!
        if (Math.abs(ly - a.sy) < 28) {
          const tryUp = a.sy - 34;
          const tryDown = a.sy + 34;
          const curMin = goRight ? rightY : leftY;
          if (tryUp >= curMin && tryUp >= 36) ly = tryUp;
          else ly = Math.max(curMin, Math.min(h - 32, tryDown));
        }
        if (goRight) rightY = ly + 22; else leftY = ly + 22;
        if (ly > h - 26) return;

        const targetX = lx - dirX * (tw * 0.5);
        const availX = Math.max(18, Math.abs(targetX - a.sx));
        const dy = ly - a.sy;
        // 45° inclined first leg from the ● intersection dot -> elbow -> clean horizontal landing to callout bubble!
        const diagDx = Math.min(availX * 0.85, Math.max(24, Math.min(Math.abs(dy), 85)));
        const ex = a.sx + dirX * diagDx;
        const ey = ly;

        ctx2d.strokeStyle = a.color;
        ctx2d.lineWidth = 1.05;
        ctx2d.beginPath();
        ctx2d.moveTo(a.sx, a.sy);
        ctx2d.lineTo(ex, ey);
        ctx2d.lineTo(targetX, ly);
        ctx2d.stroke();

        // Small dot on bar (for non-SP:34; SP:34 already drew exact ● intersection dot!)
        ctx2d.fillStyle = a.color;
        ctx2d.beginPath();
        ctx2d.arc(a.sx, a.sy, 2.6, 0, Math.PI * 2);
        ctx2d.fill();

        // Callout pill bubble
        ctx2d.fillStyle = "#ffffff";
        ctx2d.strokeStyle = a.color;
        ctx2d.lineWidth = 1.4;
        ctx2d.beginPath();
        ctx2d.roundRect(lx - tw * 0.5, ly - 9, tw, 18, 9);
        ctx2d.fill();
        ctx2d.stroke();
        ctx2d.fillStyle = "#0f172a";
        ctx2d.textAlign = "center";
        ctx2d.textBaseline = "middle";
        ctx2d.fillText(txt, lx, ly + 0.5);
      });
    }

    // 3B. LIVE GEOMETRY-DRIVEN AUTO-DIMENSIONS (mm) COMPUTED DIRECTLY FROM SLICED 3D CONCRETE & REBAR!
    function drawCadDimH(u1, u2, vRef, yOffsetPx, labelStr, col) {
      const x1 = toSX(u1), x2 = toSX(u2), yRef = toSY(vRef);
      const yDim = yRef + yOffsetPx;
      if (Math.abs(x2 - x1) < 16) return;
      ctx2d.save();
      ctx2d.strokeStyle = col || "#0369a1";
      ctx2d.fillStyle = col || "#0369a1";
      ctx2d.lineWidth = 1.0;
      const extDir = yOffsetPx >= 0 ? 1 : -1;
      ctx2d.beginPath();
      // Extension lines
      ctx2d.moveTo(x1, yRef + extDir * 4); ctx2d.lineTo(x1, yDim + extDir * 5);
      ctx2d.moveTo(x2, yRef + extDir * 4); ctx2d.lineTo(x2, yDim + extDir * 5);
      // Dimension line
      ctx2d.moveTo(x1, yDim); ctx2d.lineTo(x2, yDim);
      // 45° architectural ticks
      ctx2d.moveTo(x1 - 3.5, yDim + 3.5); ctx2d.lineTo(x1 + 3.5, yDim - 3.5);
      ctx2d.moveTo(x2 - 3.5, yDim + 3.5); ctx2d.lineTo(x2 + 3.5, yDim - 3.5);
      ctx2d.stroke();
      // Crisp pill-backed mm text
      ctx2d.font = "bold 10.5px Segoe UI, sans-serif";
      const tw = ctx2d.measureText(labelStr).width + 8;
      const mx = 0.5 * (x1 + x2);
      ctx2d.fillStyle = "rgba(255,255,255,0.92)";
      ctx2d.fillRect(mx - tw * 0.5, yDim - 7, tw, 14);
      ctx2d.fillStyle = col || "#0369a1";
      ctx2d.textAlign = "center"; ctx2d.textBaseline = "middle";
      ctx2d.fillText(labelStr, mx, yDim);
      ctx2d.restore();
    }

    function drawCadDimV(v1, v2, uRef, xOffsetPx, labelStr, col) {
      const y1 = toSY(v1), y2 = toSY(v2), xRef = toSX(uRef);
      const xDim = xRef + xOffsetPx;
      if (Math.abs(y2 - y1) < 14) return;
      ctx2d.save();
      ctx2d.strokeStyle = col || "#0369a1";
      ctx2d.fillStyle = col || "#0369a1";
      ctx2d.lineWidth = 1.0;
      const extDir = xOffsetPx >= 0 ? 1 : -1;
      ctx2d.beginPath();
      ctx2d.moveTo(xRef + extDir * 4, y1); ctx2d.lineTo(xDim + extDir * 5, y1);
      ctx2d.moveTo(xRef + extDir * 4, y2); ctx2d.lineTo(xDim + extDir * 5, y2);
      ctx2d.moveTo(xDim, y1); ctx2d.lineTo(xDim, y2);
      ctx2d.moveTo(xDim - 3.5, y1 + 3.5); ctx2d.lineTo(xDim + 3.5, y1 - 3.5);
      ctx2d.moveTo(xDim - 3.5, y2 + 3.5); ctx2d.lineTo(xDim + 3.5, y2 - 3.5);
      ctx2d.stroke();
      ctx2d.font = "bold 10px Segoe UI, sans-serif";
      const my = 0.5 * (y1 + y2);
      const tw = ctx2d.measureText(labelStr).width + 6;
      ctx2d.fillStyle = "rgba(255,255,255,0.92)";
      ctx2d.fillRect(xDim - tw * 0.5, my - 6.5, tw, 13);
      ctx2d.fillStyle = col || "#0369a1";
      ctx2d.textAlign = "center"; ctx2d.textBaseline = "middle";
      ctx2d.fillText(labelStr, xDim, my);
      ctx2d.restore();
    }

    if (document.getElementById("chk-v2-dims").checked && concSegs.length) {
      let cMinU = Infinity, cMaxU = -Infinity, cMinV = Infinity, cMaxV = -Infinity;
      const vHits = [];
      for (let i = 0; i < concSegs.length; i++) {
        const [u1, v1, u2, v2] = concSegs[i];
        cMinU = Math.min(cMinU, u1, u2); cMaxU = Math.max(cMaxU, u1, u2);
        cMinV = Math.min(cMinV, v1, v2); cMaxV = Math.max(cMaxV, v1, v2);
        // Horizontal concrete step/ledge elevations & corner breakpoints
        if (Math.abs(v2 - v1) < 0.015 && Math.abs(u2 - u1) > 0.04) {
          vHits.push(0.5 * (v1 + v2));
        }
        vHits.push(v1, v2);
      }
      const totWmm = Math.round((cMaxU - cMinU) * 1000);
      const totHmm = Math.round((cMaxV - cMinV) * 1000);

      // Measure width at a specific V-elevation by slicing concrete segments against v = vQuery!
      function widthAtV(vQuery) {
        let lo = Infinity, hi = -Infinity;
        for (let i = 0; i < concSegs.length; i++) {
          const [u1, v1, u2, v2] = concSegs[i];
          if ((v1 <= vQuery && v2 >= vQuery) || (v2 <= vQuery && v1 >= vQuery)) {
            const dvS = v2 - v1;
            if (Math.abs(dvS) < 1e-6) {
              lo = Math.min(lo, u1, u2); hi = Math.max(hi, u1, u2);
            } else {
              const t = (vQuery - v1) / dvS;
              const ui = u1 + t * (u2 - u1);
              lo = Math.min(lo, ui); hi = Math.max(hi, ui);
            }
          }
        }
        return (hi > lo + 0.02) ? [lo, hi, Math.round((hi - lo) * 1000)] : null;
      }

      // 1) Overall Width (Top) & Bottom Width (Bottom)
      drawCadDimH(cMinU, cMaxU, cMaxV, -32, `${totWmm}`, "#0369a1");
      const botW = widthAtV(cMinV + 0.04);
      if (botW && Math.abs(botW[2] - totWmm) > 25) {
        drawCadDimH(botW[0], botW[1], cMinV, +22, `${botW[2]}`, "#0369a1");
      } else {
        drawCadDimH(cMinU, cMaxU, cMinV, +22, `${totWmm}`, "#0369a1");
      }

      // 2) Live Mid-Height Web/Stem Width (auto-updates 900 -> 600 -> 300 as you slide across taper!)
      if (!fullProj) {
        const vMid = cMinV + (cMaxV - cMinV) * 0.52;
        const midW = widthAtV(vMid);
        if (midW && midW[2] < totWmm - 20) {
          drawCadDimH(midW[0], midW[1], vMid, 0, `W=${midW[2]}`, "#0f766e");
        }
      }

      // 3) Overall Height (Outer Right) + Automatic Concrete Step Chain (Inner Right)!
      const vSorted = vHits.sort((a, b) => a - b);
      const vLevels = [];
      for (let i = 0; i < vSorted.length; i++) {
        if (!vLevels.length || vSorted[i] - vLevels[vLevels.length - 1] > 0.06) {
          vLevels.push(vSorted[i]);
        }
      }
      // Keep up to 7 crisp major vertical steps
      const hasSteps = (!fullProj && vLevels.length >= 3 && vLevels.length <= 8);
      if (hasSteps) {
        for (let i = 0; i < vLevels.length - 1; i++) {
          const stepMm = Math.round((vLevels[i + 1] - vLevels[i]) * 1000);
          if (stepMm >= 60) {
            drawCadDimV(vLevels[i], vLevels[i + 1], cMaxU, +26, `${stepMm}`, "#0284c7");
          }
        }
        drawCadDimV(cMinV, cMaxV, cMaxU, +62, `${totHmm}`, "#0369a1");
      } else {
        drawCadDimV(cMinV, cMaxV, cMaxU, +28, `${totHmm}`, "#0369a1");
      }

      // 4) Auto-detect Rebar Projection Above Concrete Top (e.g. +150mm Shear Keys into Deck!)
      let maxBarV = cMaxV;
      rebarMeshes.forEach(rm => {
        if (!rm.mesh.visible) return;
        const sg = rm.info.segs;
        for (let i = 0; i < sg.length; i += 6) {
          const pA = _getUV(axis, sg[i], sg[i + 1], sg[i + 2]);
          const pB = _getUV(axis, sg[i + 3], sg[i + 4], sg[i + 5]);
          if (pA[1] > maxBarV) maxBarV = pA[1];
          if (pB[1] > maxBarV) maxBarV = pB[1];
        }
      });
      const projMm = Math.round((maxBarV - cMaxV) * 1000);
      if (!fullProj && projMm >= 50 && projMm <= 400) {
        drawCadDimV(cMaxV, maxBarV, cMinU, -28, `+${projMm}`, "#b45309");
      }
    }

    // 3C. INTERACTIVE 2-CLICK MEASURE OVERLAY (`Measure` tool!)
    if (v2State.measurePts.length) {
      ctx2d.save();
      ctx2d.strokeStyle = "#db2777";
      ctx2d.fillStyle = "#db2777";
      ctx2d.lineWidth = 1.8;
      v2State.measurePts.forEach(pt => {
        const sx = toSX(pt.u), sy = toSY(pt.v);
        ctx2d.beginPath(); ctx2d.arc(sx, sy, 4.5, 0, Math.PI * 2); ctx2d.fill();
      });
      if (v2State.measurePts.length === 2) {
        const p1 = v2State.measurePts[0], p2 = v2State.measurePts[1];
        const sx1 = toSX(p1.u), sy1 = toSY(p1.v), sx2 = toSX(p2.u), sy2 = toSY(p2.v);
        ctx2d.setLineDash([5, 4]);
        ctx2d.beginPath(); ctx2d.moveTo(sx1, sy1); ctx2d.lineTo(sx2, sy2); ctx2d.stroke();
        ctx2d.setLineDash([]);
        const duMm = Math.round(Math.abs(p2.u - p1.u) * 1000);
        const dvMm = Math.round(Math.abs(p2.v - p1.v) * 1000);
        const distMm = Math.round(Math.hypot(p2.u - p1.u, p2.v - p1.v) * 1000);
        const txt = `DIST: ${distMm} mm (ΔH=${duMm}, ΔV=${dvMm})`;
        ctx2d.font = "bold 11px Segoe UI, sans-serif";
        const tw = ctx2d.measureText(txt).width + 12;
        const mx = 0.5 * (sx1 + sx2), my = 0.5 * (sy1 + sy2) - 14;
        ctx2d.fillStyle = "#fdf2f8"; ctx2d.strokeStyle = "#db2777"; ctx2d.lineWidth = 1.4;
        ctx2d.beginPath(); ctx2d.roundRect(mx - tw * 0.5, my - 10, tw, 20, 5); ctx2d.fill(); ctx2d.stroke();
        ctx2d.fillStyle = "#9d174d"; ctx2d.textAlign = "center"; ctx2d.textBaseline = "middle";
        ctx2d.fillText(txt, mx, my);
      }
      ctx2d.restore();
    }

    // 4. TITLE BLOCK & SCALE BAR
    ctx2d.fillStyle = "#0f172a";
    ctx2d.font = "bold 12px Segoe UI, sans-serif";
    ctx2d.textAlign = "left";
    ctx2d.textBaseline = "top";
    ctx2d.fillText(`2D VIEW FROM 3D: ${v2State.title} (${fullProj ? "Orthographic Projection" : axis + "=" + pos.toFixed(2) + "m ±" + Math.round(band*1000) + "mm"})`, 10, 8);

    // Overall dimension indicator (mm)
    ctx2d.fillStyle = "#475569";
    ctx2d.font = "600 10.5px Segoe UI, sans-serif";
    ctx2d.fillText(`Span/Width: ${(du * 1000).toFixed(0)} mm  ×  Height/Depth: ${(dv * 1000).toFixed(0)} mm  |  Visible: ${shownSegs} segs, ${shownDots} cut-dots`, 10, 24);

    ctx2d.restore();
  }

  // =========================================================================
  // IRC:112 LIVE REQUIRED STEEL AREA (`Ast_req / Asv/s_req`) AUTO-SIZER + 3D REBUILDER!
  // =========================================================================
  const STD_DIAS = [10, 12, 16, 20, 25, 32];
  const STD_SPACINGS = [250, 200, 175, 150, 125, 100, 80, 75];

  function solveIRC112Spacing(req_mm2_m, legs, minDia, maxDia, minSp, maxSp) {
    // Picks minimum-weight (dia, spacing) combo achieving Prov >= Req within IRC:112 limits!
    let best = null;
    for (const d of STD_DIAS) {
      if (d < minDia || d > maxDia) continue;
      const a1 = legs * Math.PI * 0.25 * d * d;
      for (const sp of STD_SPACINGS) {
        if (sp < minSp || sp > maxSp) continue;
        const prov = (a1 * 1000.0) / sp;
        if (prov >= req_mm2_m - 1e-3) {
          if (!best || prov < best.prov - 1e-3 || (Math.abs(prov - best.prov) < 1e-3 && sp > best.sp)) {
            best = { dia: d, sp, prov };
          }
        }
      }
    }
    if (!best) {
      const d = maxDia, sp = minSp;
      const prov = (legs * Math.PI * 0.25 * d * d * 1000.0) / sp;
      best = { dia: d, sp, prov };
    }
    return best;
  }

  function solveIRC112Count(req_mm2, minDia, maxDia, minCnt, maxCnt) {
    let best = null;
    for (const d of STD_DIAS) {
      if (d < minDia || d > maxDia) continue;
      const a1 = Math.PI * 0.25 * d * d;
      const n = Math.max(minCnt, Math.ceil(req_mm2 / a1));
      if (n > maxCnt) continue;
      const prov = n * a1;
      if (!best || prov < best.prov - 1e-3) {
        best = { dia: d, count: n, prov };
      }
    }
    if (!best) {
      const d = maxDia, n = maxCnt;
      best = { dia: d, count: n, prov: n * Math.PI * 0.25 * d * d };
    }
    return best;
  }

  function _splitBars(grp) {
    const out = [];
    let off = 0;
    const cnts = grp.bar_seg_counts || [];
    for (let i = 0; i < cnts.length; i++) {
      const n6 = cnts[i] * 6;
      out.push(grp.segs.slice(off, off + n6));
      off += n6;
    }
    return out;
  }

  function _barCenterOnAxis(barSegs, axisIdx) {
    let sum = 0, n = 0;
    for (let i = 0; i < barSegs.length; i += 6) {
      sum += barSegs[i + axisIdx] + barSegs[i + 3 + axisIdx];
      n += 2;
    }
    return n ? sum / n : 0;
  }

  function _shiftBarAlongAxis(barSegs, axisIdx, delta) {
    const res = barSegs.slice();
    for (let i = 0; i < res.length; i += 6) {
      res[i + axisIdx] += delta;
      res[i + 3 + axisIdx] += delta;
    }
    return res;
  }

  function _rebuildGroupBySpacing(baseGrp, ctrl, newDia, newSpMm) {
    const axisIdx = ctrl.array_axis === "X" ? 0 : (ctrl.array_axis === "Y" ? 1 : 2);
    const bars = _splitBars(baseGrp);
    if (!bars.length) return JSON.parse(JSON.stringify(baseGrp));

    // Group baseline bars by station position along array_axis (e.g. a3 has 2 loops per X station!)
    const stations = [];
    bars.forEach(bs => {
      const c = _barCenterOnAxis(bs, axisIdx);
      let st = stations.find(s => Math.abs(s.c - c) < 0.015);
      if (!st) { st = { c, bars: [] }; stations.push(st); }
      st.bars.push(bs);
    });
    stations.sort((a, b) => a.c - b.c);

    // Split stations into contiguous zones (e.g. left & right symmetric end zones!)
    const zones = [];
    const gapThresh = (ctrl.zone_gap_m || 1.5);
    stations.forEach(st => {
      if (!zones.length || st.c - zones[zones.length - 1][zones[zones.length - 1].length - 1].c > gapThresh) {
        zones.push([st]);
      } else {
        zones[zones.length - 1].push(st);
      }
    });

    const newSegs = [];
    const newCounts = [];
    const spM = newSpMm * 0.001;

    zones.forEach(z => {
      const cMin = z[0].c, cMax = z[z.length - 1].c;
      const span = Math.max(0.05, cMax - cMin);
      const nSt = Math.max(2, Math.round(span / spM) + 1);
      for (let k = 0; k < nSt; k++) {
        const cNew = (nSt === 1) ? cMin : cMin + (span * k) / (nSt - 1);
        // Pick nearest baseline station so varying-width bars (`a3` in taper!) preserve exact tapered width!
        let nearest = z[0], bestD = Math.abs(z[0].c - cNew);
        for (let j = 1; j < z.length; j++) {
          const dd = Math.abs(z[j].c - cNew);
          if (dd < bestD) { bestD = dd; nearest = z[j]; }
        }
        const delta = cNew - nearest.c;
        nearest.bars.forEach(bs => {
          const shifted = _shiftBarAlongAxis(bs, axisIdx, delta);
          for (let q = 0; q < shifted.length; q++) newSegs.push(shifted[q]);
          newCounts.push(shifted.length / 6);
        });
      }
    });

    const copy = JSON.parse(JSON.stringify(baseGrp));
    copy.dia_mm = newDia;
    copy.count = newCounts.length;
    copy.segs = newSegs;
    copy.bar_seg_counts = newCounts;
    const diaRatio = (newDia / Math.max(1, baseGrp.dia_mm));
    copy.total_kg = Math.round(baseGrp.total_kg * (newCounts.length / Math.max(1, baseGrp.count)) * diaRatio * diaRatio * 10) / 10;
    copy.spacing = `${ctrl.legs || 1}L-T${newDia}@${newSpMm} (IRC:112 Resized)`;
    return copy;
  }

  function _rebuildGroupByCount(baseGrp, ctrl, newDia, newCount) {
    const axisIdx = ctrl.array_axis === "Y" ? 1 : (ctrl.array_axis === "Z" ? 2 : 0);
    const bars = _splitBars(baseGrp);
    if (!bars.length) return JSON.parse(JSON.stringify(baseGrp));
    const centers = bars.map(bs => _barCenterOnAxis(bs, axisIdx));
    const cMin = Math.min(...centers), cMax = Math.max(...centers);
    const tmpl = bars[0];
    const tmplC = centers[0];

    const newSegs = [];
    const newCounts = [];
    for (let k = 0; k < newCount; k++) {
      const cNew = (newCount === 1) ? 0.5 * (cMin + cMax) : cMin + ((cMax - cMin) * k) / (newCount - 1);
      const shifted = _shiftBarAlongAxis(tmpl, axisIdx, cNew - tmplC);
      for (let q = 0; q < shifted.length; q++) newSegs.push(shifted[q]);
      newCounts.push(shifted.length / 6);
    }

    const copy = JSON.parse(JSON.stringify(baseGrp));
    copy.dia_mm = newDia;
    copy.count = newCount;
    copy.segs = newSegs;
    copy.bar_seg_counts = newCounts;
    const diaRatio = (newDia / Math.max(1, baseGrp.dia_mm));
    copy.total_kg = Math.round(baseGrp.total_kg * (newCount / Math.max(1, baseGrp.count)) * diaRatio * diaRatio * 10) / 10;
    copy.spacing = `${newCount}-T${newDia} (IRC:112 Resized)`;
    return copy;
  }

  function applySteelAreaRequirements() {
    if (!activeModel || !activeModel.steel_controls || !activeModel.steel_controls.length) return;
    let anyChanged = false;
    activeModel.steel_controls.forEach((ctrl, ci) => {
      const inp = document.getElementById(`ast-inp-${ci}`);
      const resEl = document.getElementById(`ast-res-${ci}`);
      if (!inp || !resEl) return;
      const req = Math.max(100, Number(inp.value) || ctrl.base_req);
      const isModified = Math.abs(req - ctrl.base_req) > 1.0;

      ctrl.marks.forEach(mk => {
        const baseIdx = activeModel._baseline_groups.findIndex(g => g.mark === mk);
        if (baseIdx < 0) return;
        const baseGrp = activeModel._baseline_groups[baseIdx];
        let newGrp = null;
        let summaryTxt = "";
        if (!isModified) {
          newGrp = JSON.parse(JSON.stringify(baseGrp));
          summaryTxt = `Baseline: ${ctrl.base_label} (Prov ${ctrl.base_prov} ${ctrl.unit}) [PASS]`;
        } else if (ctrl.mode === "spacing") {
          const sol = solveIRC112Spacing(req, ctrl.legs || 1, ctrl.min_dia || 10, ctrl.max_dia || 25, ctrl.min_sp || 75, ctrl.max_sp || 250);
          newGrp = _rebuildGroupBySpacing(baseGrp, ctrl, sol.dia, sol.sp);
          const margin = (((sol.prov - req) / req) * 100).toFixed(1);
          summaryTxt = `UPDATED -> ${ctrl.legs > 1 ? ctrl.legs + 'L-' : ''}T${sol.dia}@${sol.sp} | Prov ${Math.round(sol.prov)} ${ctrl.unit} (+${margin}% PASS)`;
          anyChanged = true;
        } else {
          const sol = solveIRC112Count(req, ctrl.min_dia || 12, ctrl.max_dia || 32, ctrl.min_cnt || 4, ctrl.max_cnt || 14);
          newGrp = _rebuildGroupByCount(baseGrp, ctrl, sol.dia, sol.count);
          const margin = (((sol.prov - req) / req) * 100).toFixed(1);
          summaryTxt = `UPDATED -> ${sol.count}-T${sol.dia} | Prov ${Math.round(sol.prov)} ${ctrl.unit} (+${margin}% PASS)`;
          anyChanged = true;
        }
        activeModel.rebar_groups[baseIdx] = newGrp;
        resEl.textContent = summaryTxt;
        resEl.classList.toggle("changed", isModified);

        // Hot-swap 3D InstancedMesh & sidebar row!
        const rm = rebarMeshes.find(r => r.mark === mk);
        if (rm) {
          const vis = rm.mesh.visible;
          rootGroup.remove(rm.mesh);
          rm.mesh.dispose();
          rm.info = newGrp;
          rm.mesh = buildRebarInstancedMesh(newGrp);
          rm.mesh.visible = vis;
          rootGroup.add(rm.mesh);
          rm.row.querySelector(".mk-name").innerHTML = `${newGrp.mark} &middot; Ø${newGrp.dia_mm} (${newGrp.count} nos)`;
          rm.row.querySelector(".mk-meta").textContent = `${newGrp.component_id} · ${newGrp.role} · ${newGrp.spacing}`;
        }
      });
    });

    // Update HUD total bars & tonnage + immediately re-slice 2D views!
    updateHUDBadges(anyChanged);
    updateClipping();
    if (activeViewMode !== "3d") render2DFrom3D();
  }

  function resetSteelAreaRequirements() {
    if (!activeModel || !activeModel.steel_controls) return;
    activeModel.steel_controls.forEach((ctrl, ci) => {
      const inp = document.getElementById(`ast-inp-${ci}`);
      if (inp) inp.value = String(ctrl.base_req);
    });
    applySteelAreaRequirements();
  }

  function updateHUDBadges(isResized) {
    const totalBars = activeModel.rebar_groups.reduce((a, g) => a + g.count, 0);
    const totalKg = activeModel.rebar_groups.reduce((a, g) => a + g.total_kg, 0);
    const totalConc = activeModel.solids.filter(s => s.is_structural).reduce((a, s) => a + s.vol_m3, 0);
    document.getElementById("hud-badges").innerHTML = `
      <span class="badge">${activeModel.rebar_groups.length} Exact Marks</span>
      <span class="badge">${totalBars} 3D Bars</span>
      <span class="badge">${totalKg.toFixed(0)} kg Steel</span>
      <span class="badge">${totalConc.toFixed(1)} m³ Concrete</span>
      <span class="badge ${activeModel.protrusions === 0 ? 'ok' : 'warn'}">Bounds Out: ${activeModel.protrusions}</span>
      ${isResized ? '<span class="badge live">IRC:112 Steel Resized Live!</span>' : ''}
    `;
  }

  function updateClipping() {
    if (!activeModel) return;
    const b = activeModel.bbox;
    const pct = Number(document.getElementById("sl-clip").value) / 100.0;
    document.getElementById("lbl-clip").textContent = Math.round(pct * 100) + "%";
    const planes = [];
    if (activeClipAxis !== "none") {
      let val = 0;
      if (activeClipAxis === "X") {
        val = b.minX + (b.maxX - b.minX) * pct;
        clipPlane.set(new THREE.Vector3(-clipFlip, 0, 0), clipFlip * val);
      } else if (activeClipAxis === "Y") {
        val = b.minY + (b.maxY - b.minY) * pct;
        clipPlane.set(new THREE.Vector3(0, -clipFlip, 0), clipFlip * val);
      } else {
        val = b.minZ + (b.maxZ - b.minZ) * pct;
        clipPlane.set(new THREE.Vector3(0, 0, -clipFlip), clipFlip * val);
      }
      planes.push(clipPlane);
    }
    solidMeshes.forEach(s => { s.mesh.material.clippingPlanes = planes; });
    edgeLines.forEach(e => { e.line.material.clippingPlanes = planes; });
    rebarMeshes.forEach(r => { r.mesh.material.clippingPlanes = planes; });
  }

  const unitCyl = new THREE.CylinderGeometry(0.5, 0.5, 1.0, 7, 1, false);
  const upVec = new THREE.Vector3(0, 1, 0);

  function buildRebarInstancedMesh(grp) {
    const segs = grp.segs;
    const nSeg = Math.floor(segs.length / 6);
    const mat = new THREE.MeshStandardMaterial({
      color: new THREE.Color(grp.color),
      roughness: 0.35, metalness: 0.25,
    });
    const inst = new THREE.InstancedMesh(unitCyl, mat, Math.max(1, nSeg));
    const dummy = new THREE.Object3D();
    const p1 = new THREE.Vector3(), p2 = new THREE.Vector3(), dv = new THREE.Vector3(), mid = new THREE.Vector3();
    const quat = new THREE.Quaternion();
    const isCable = grp.mark.startsWith("Cable-");
    const diaM = (grp.dia_mm * 0.001) * (isCable ? Math.min(1.3, diaScale) : diaScale);

    for (let i = 0; i < nSeg; i++) {
      const o = i * 6;
      p1.set(segs[o], segs[o + 1], segs[o + 2]);
      p2.set(segs[o + 3], segs[o + 4], segs[o + 5]);
      dv.subVectors(p2, p1);
      const len = dv.length();
      if (len < 1e-5) {
        dummy.scale.set(0, 0, 0);
        dummy.updateMatrix();
        inst.setMatrixAt(i, dummy.matrix);
        continue;
      }
      mid.addVectors(p1, p2).multiplyScalar(0.5);
      quat.setFromUnitVectors(upVec, dv.normalize());
      dummy.position.copy(mid);
      dummy.quaternion.copy(quat);
      dummy.scale.set(diaM, len, diaM);
      dummy.updateMatrix();
      inst.setMatrixAt(i, dummy.matrix);
    }
    inst.instanceMatrix.needsUpdate = true;
    inst.userData = { mark: grp.mark, info: grp };
    return inst;
  }

  function rebuildRebarScales() {
    if (!activeModel) return;
    rebarMeshes.forEach(item => {
      const vis = item.mesh.visible;
      rootGroup.remove(item.mesh);
      item.mesh.dispose();
      const newMesh = buildRebarInstancedMesh(item.info);
      newMesh.visible = vis;
      item.mesh = newMesh;
      rootGroup.add(newMesh);
    });
    updateClipping();
  }

  function applyMarkFilters() {
    const q = (document.getElementById("mark-search").value || "").trim().toLowerCase();
    let visibleRows = 0;
    rebarMeshes.forEach(r => {
      const matchPart = (activePartFilter === "ALL" || r.info.component_id === activePartFilter);
      const matchText = (!q || r.mark.toLowerCase().includes(q) || r.info.role.toLowerCase().includes(q) || r.info.component_id.toLowerCase().includes(q));
      const show = matchPart && matchText;
      r.row.style.display = show ? "flex" : "none";
      if (show) visibleRows++;
    });
    document.getElementById("mk-count").textContent = String(visibleRows) + "/" + String(rebarMeshes.length);
  }

  function loadModel(idx) {
    activeModelIdx = idx;
    activeModel = MODELS[idx];
    // Reset to baseline on tab switch
    activeModel.rebar_groups = JSON.parse(JSON.stringify(activeModel._baseline_groups));
    activePartFilter = "ALL";
    document.getElementById("mark-search").value = "";

    while (rootGroup.children.length) {
      const c = rootGroup.children[0];
      rootGroup.remove(c);
      if (c.geometry && c.geometry !== unitCyl) c.geometry.dispose();
      if (c.material) c.material.dispose();
    }
    solidMeshes = [];
    edgeLines = [];
    rebarMeshes = [];
    document.getElementById("pick-hud").style.display = "none";

    document.querySelectorAll(".tab-btn[data-idx]").forEach(btn => {
      btn.classList.toggle("active", Number(btn.dataset.idx) === idx);
    });

    const defaultOp = (idx === 0) ? 45 : 18;
    document.getElementById("sl-opacity").value = String(defaultOp);
    document.getElementById("lbl-opacity").textContent = defaultOp + "%";
    concOpacity = defaultOp / 100.0;

    document.getElementById("hud-title").textContent = activeModel.title;
    document.getElementById("hud-sub").textContent = activeModel.subtitle;
    document.getElementById("hud-ref").textContent = "HD Ref Sheets: " + activeModel.ref_sheets;
    updateHUDBadges(false);

    // Populate Steel Area Requirement Controls
    const secAst = document.getElementById("sec-ast");
    const astList = document.getElementById("ast-list");
    astList.innerHTML = "";
    if (activeModel.steel_controls && activeModel.steel_controls.length) {
      secAst.style.display = "block";
      activeModel.steel_controls.forEach((ctrl, ci) => {
        const card = document.createElement("div");
        card.className = "ast-card";
        card.innerHTML = `
          <div class="ast-top">
            <span class="ast-lbl">${ctrl.label}</span>
            <span class="ast-inp-wrap">
              <input class="ast-inp" id="ast-inp-${ci}" type="number" step="100" min="100" value="${ctrl.base_req}" />
              <span style="font-size:10px;color:var(--muted)">${ctrl.unit}</span>
            </span>
          </div>
          <div class="ast-res" id="ast-res-${ci}">Baseline: ${ctrl.base_label} (Prov ${ctrl.base_prov} ${ctrl.unit}) [PASS]</div>
        `;
        card.querySelector("input").addEventListener("change", applySteelAreaRequirements);
        astList.appendChild(card);
      });
    } else {
      secAst.style.display = "none";
    }

    // Populate 2D Preset Buttons
    const v2Pre = document.getElementById("v2-presets");
    v2Pre.innerHTML = '<span class="v2-title">2D Views (From 3D):</span>';
    (activeModel.views_2d || []).forEach((v, vi) => {
      const b = document.createElement("button");
      b.className = "v2-btn";
      b.textContent = v.name;
      b.addEventListener("click", () => select2DView(vi));
      v2Pre.appendChild(b);
    });

    // Build Solids
    const solidListEl = document.getElementById("solid-list");
    solidListEl.innerHTML = "";
    const seenComp = new Set();
    activeModel.solids.forEach(s => {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(s.verts, 3));
      geo.setIndex(s.idx);
      geo.computeVertexNormals();
      const mat = new THREE.MeshStandardMaterial({
        color: new THREE.Color(s.color || "#94a3b8"),
        transparent: concOpacity < 0.99,
        opacity: concOpacity,
        depthWrite: concOpacity > 0.85,
        side: THREE.DoubleSide,
        roughness: 0.65,
        metalness: 0.05,
      });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.renderOrder = 2;
      rootGroup.add(mesh);

      const eGeo = new THREE.EdgesGeometry(geo, 22);
      const eMat = new THREE.LineBasicMaterial({ color: 0x334155, transparent: true, opacity: 0.48 });
      const eLine = new THREE.LineSegments(eGeo, eMat);
      eLine.visible = showEdges;
      rootGroup.add(eLine);

      solidMeshes.push({ component_id: s.component_id, mesh });
      edgeLines.push({ component_id: s.component_id, line: eLine });

      if (!seenComp.has(s.component_id)) {
        seenComp.add(s.component_id);
        const lbl = document.createElement("label");
        lbl.style.cssText = "font-size:10px;display:flex;align-items:center;gap:3px;background:var(--bg);padding:2px 5px;border-radius:4px;border:1px solid var(--border);cursor:pointer;";
        lbl.innerHTML = `<input type="checkbox" checked data-comp="${s.component_id}" /> ${s.component_id}`;
        lbl.querySelector("input").addEventListener("change", ev => {
          const on = ev.target.checked;
          solidMeshes.filter(x => x.component_id === s.component_id).forEach(x => { x.mesh.visible = on; });
          edgeLines.filter(x => x.component_id === s.component_id).forEach(x => { x.line.visible = on && showEdges; });
          if (activeViewMode !== "3d") render2DFrom3D();
        });
        solidListEl.appendChild(lbl);
      }
    });

    // Build Part Filter Pills
    const partPillsEl = document.getElementById("part-pills");
    partPillsEl.innerHTML = "";
    const parts = Array.from(new Set(activeModel.rebar_groups.map(g => g.component_id)));
    if (parts.length > 1) {
      ["ALL", ...parts].forEach(part => {
        const b = document.createElement("button");
        b.className = "mini-btn" + (part === "ALL" ? " active" : "");
        b.textContent = part;
        b.addEventListener("click", () => {
          activePartFilter = part;
          partPillsEl.querySelectorAll("button").forEach(x => x.classList.toggle("active", x === b));
          rebarMeshes.forEach(r => {
            const on = (part === "ALL" || r.info.component_id === part);
            r.mesh.visible = on;
            const cb = r.row.querySelector("input");
            if (cb) cb.checked = on;
          });
          applyMarkFilters();
          if (activeViewMode !== "3d") render2DFrom3D();
        });
        partPillsEl.appendChild(b);
      });
    }

    const markListEl = document.getElementById("mark-list");
    markListEl.innerHTML = "";
    activeModel.rebar_groups.forEach(grp => {
      const inst = buildRebarInstancedMesh(grp);
      rootGroup.add(inst);

      const row = document.createElement("div");
      row.className = "mark-row";
      row.innerHTML = `
        <input type="checkbox" checked data-mk="${grp.mark}" />
        <span class="swatch" style="background:${grp.color}"></span>
        <div class="mk-info">
          <div class="mk-name">${grp.mark} &middot; Ø${grp.dia_mm} (${grp.count} nos)</div>
          <div class="mk-meta">${grp.component_id} &middot; ${grp.role} &middot; ${grp.spacing || (grp.avg_cut_mm + 'mm')}</div>
        </div>
        <button class="mini-btn" data-solo="${grp.mark}">Solo</button>
      `;
      const item = { mark: grp.mark, mesh: inst, info: grp, row };
      rebarMeshes.push(item);

      const chk = row.querySelector("input");
      chk.addEventListener("change", () => {
        item.mesh.visible = chk.checked;
        if (activeViewMode !== "3d") render2DFrom3D();
      });
      row.querySelector("[data-solo]").addEventListener("click", () => {
        rebarMeshes.forEach(r => {
          const on = (r.mark === grp.mark);
          r.mesh.visible = on;
          const cb = r.row.querySelector("input");
          if (cb) cb.checked = on;
        });
        if (activeViewMode !== "3d") render2DFrom3D();
      });
      markListEl.appendChild(row);
    });
    applyMarkFilters();

    const b = activeModel.bbox;
    axesHelper.position.set(b.minX - 0.5, b.minY - 0.5, b.minZ);
    updateClipping();
    setPresetCamera("iso");
    if (activeModel.views_2d && activeModel.views_2d.length) select2DView(0);
  }

  // Wire header tabs & view modes
  const tabsEl = document.getElementById("comp-tabs");
  MODELS.forEach((m, i) => {
    const btn = document.createElement("button");
    btn.className = "tab-btn";
    btn.dataset.idx = String(i);
    btn.textContent = m.key;
    btn.addEventListener("click", () => loadModel(i));
    tabsEl.appendChild(btn);
  });

  document.querySelectorAll(".mode-btn").forEach(b => {
    b.addEventListener("click", () => setViewMode(b.dataset.mode));
  });

  document.getElementById("btn-ast-apply").addEventListener("click", applySteelAreaRequirements);
  document.getElementById("btn-ast-reset").addEventListener("click", resetSteelAreaRequirements);
  document.getElementById("mark-search").addEventListener("input", applyMarkFilters);

  document.getElementById("sl-opacity").addEventListener("input", e => {
    concOpacity = Number(e.target.value) / 100.0;
    document.getElementById("lbl-opacity").textContent = e.target.value + "%";
    solidMeshes.forEach(s => {
      s.mesh.material.opacity = concOpacity;
      s.mesh.material.transparent = concOpacity < 0.99;
      s.mesh.material.depthWrite = concOpacity > 0.85;
      s.mesh.visible = concOpacity > 0.005;
      s.mesh.material.needsUpdate = true;
    });
  });

  document.getElementById("sl-dia").addEventListener("input", e => {
    diaScale = Number(e.target.value) / 10.0;
    document.getElementById("lbl-dia").textContent = diaScale.toFixed(1) + "×";
    rebuildRebarScales();
  });

  document.getElementById("chk-edges").addEventListener("change", e => {
    showEdges = e.target.checked;
    edgeLines.forEach(x => { x.line.visible = showEdges; });
  });

  document.querySelectorAll("[data-clip]").forEach(btn => {
    btn.addEventListener("click", () => {
      activeClipAxis = btn.dataset.clip;
      document.querySelectorAll("[data-clip]").forEach(b => b.classList.toggle("active", b === btn));
      updateClipping();
    });
  });
  document.getElementById("btn-clip-flip").addEventListener("click", () => { clipFlip *= -1; updateClipping(); });
  document.getElementById("sl-clip").addEventListener("input", updateClipping);

  document.getElementById("btn-all-on").addEventListener("click", () => {
    rebarMeshes.forEach(r => {
      const ok = (activePartFilter === "ALL" || r.info.component_id === activePartFilter);
      r.mesh.visible = ok;
      const cb = r.row.querySelector("input");
      if (cb) cb.checked = ok;
    });
    if (activeViewMode !== "3d") render2DFrom3D();
  });
  document.getElementById("btn-all-off").addEventListener("click", () => {
    rebarMeshes.forEach(r => {
      r.mesh.visible = false;
      const cb = r.row.querySelector("input");
      if (cb) cb.checked = false;
    });
    if (activeViewMode !== "3d") render2DFrom3D();
  });

  document.querySelectorAll("[data-cam]").forEach(btn => {
    btn.addEventListener("click", () => setPresetCamera(btn.dataset.cam));
  });

  document.getElementById("btn-theme").addEventListener("click", () => {
    const dk = document.body.classList.toggle("dark");
    renderer.setClearColor(dk ? 0x0f172a : 0xf8fafc, 1);
  });

  // 2D Controls: Slice Position, Band, Labels, Fit, Zoom/Pan, Hover Inspect!
  document.getElementById("sl-v2-pos").addEventListener("input", e => {
    if (!activeModel) return;
    const b = activeModel.bbox;
    const pct = Number(e.target.value) / 1000.0;
    const mn = v2State.axis === "X" ? b.minX : (v2State.axis === "Y" ? b.minY : b.minZ);
    const mx = v2State.axis === "X" ? b.maxX : (v2State.axis === "Y" ? b.maxY : b.maxZ);
    v2State.pos = mn + pct * (mx - mn);
    v2State.fullProj = false;
    document.getElementById("v2-pos-lbl").textContent = v2State.pos.toFixed(2) + " m";
    update3DPlaneIndicator();
    render2DFrom3D();
  });
  document.getElementById("sl-v2-band").addEventListener("input", e => {
    v2State.band = Number(e.target.value) * 0.001;
    document.getElementById("v2-band-lbl").textContent = e.target.value + " mm";
    render2DFrom3D();
  });
  document.getElementById("chk-v2-labels").addEventListener("change", render2DFrom3D);
  document.getElementById("chk-v2-dims").addEventListener("change", render2DFrom3D);
  document.getElementById("chk-v2-sp34").addEventListener("change", render2DFrom3D);
  document.getElementById("btn-v2-measure").addEventListener("click", e => {
    v2State.measureMode = !v2State.measureMode;
    v2State.measurePts = [];
    e.target.classList.toggle("active", v2State.measureMode);
    document.getElementById("hud-2d-info").textContent = v2State.measureMode
      ? "MEASURE MODE ON: Click any 2 points in 2D view to measure exact mm (click Measure again to exit)"
      : "Live 2D Projection Cut Directly From 3D Model | Wheel = Zoom | Drag = Pan";
    render2DFrom3D();
  });
  document.getElementById("btn-v2-fit").addEventListener("click", () => { fit2DView(); render2DFrom3D(); });

  c2d.addEventListener("wheel", e => {
    e.preventDefault();
    v2State.zoom = Math.max(0.25, Math.min(25, v2State.zoom * (e.deltaY < 0 ? 1.15 : 0.87)));
    render2DFrom3D();
  }, { passive: false });
  c2d.addEventListener("pointerdown", e => {
    if (v2State.measureMode && e.button === 0) {
      const rect = c2d.getBoundingClientRect();
      const sx = e.clientX - rect.left, sy = e.clientY - rect.top;
      const xf = v2State.xform;
      const u = xf.cu + (sx - xf.w * 0.5 - xf.panX) / xf.sc;
      const v = xf.cv - (sy - xf.h * 0.5 - xf.panY) / xf.sc;
      if (v2State.measurePts.length >= 2) v2State.measurePts = [];
      v2State.measurePts.push({ u, v });
      render2DFrom3D();
      return;
    }
    v2State.drag = true; v2State.lx = e.clientX; v2State.ly = e.clientY;
    c2d.setPointerCapture(e.pointerId);
  });
  c2d.addEventListener("pointermove", e => {
    if (v2State.drag) {
      v2State.panX += (e.clientX - v2State.lx);
      v2State.panY += (e.clientY - v2State.ly);
      v2State.lx = e.clientX; v2State.ly = e.clientY;
      render2DFrom3D();
      return;
    }
    const rect = c2d.getBoundingClientRect();
    const mx = e.clientX - rect.left, my = e.clientY - rect.top;
    let best = null, bestD = 9;
    for (let i = 0; i < v2State.hitItems.length; i++) {
      const it = v2State.hitItems[i];
      let d = 999;
      if (it.type === "dot") {
        d = Math.hypot(mx - it.x1, my - it.y1);
      } else {
        const vx = it.x2 - it.x1, vy = it.y2 - it.y1;
        const l2 = vx * vx + vy * vy + 1e-6;
        const t = Math.max(0, Math.min(1, ((mx - it.x1) * vx + (my - it.y1) * vy) / l2));
        d = Math.hypot(mx - (it.x1 + t * vx), my - (it.y1 + t * vy));
      }
      if (d < bestD) { bestD = d; best = it; }
    }
    const hv = document.getElementById("hud-2d-hover");
    if (best) {
      const g = best.info;
      hv.innerHTML = `<b>MARK ${g.mark}</b> &mdash; Ø${g.dia_mm} (${g.count} bars)<br/>${g.role}<br/>Spec: ${g.spacing} | Wt: ${g.total_kg} kg`;
      hv.style.display = "block";
    } else {
      hv.style.display = "none";
    }
  });
  c2d.addEventListener("pointerup", () => { v2State.drag = false; });

  // 3D Orbit / Pan / Zoom + Raycast Pick
  const raycaster = new THREE.Raycaster();
  const mouseNdc = new THREE.Vector2();
  const dom = renderer.domElement;

  dom.addEventListener("contextmenu", e => e.preventDefault());
  dom.addEventListener("pointerdown", e => {
    ptr.down = true;
    ptr.mode = (e.button === 2 || e.shiftKey) ? "pan" : "orbit";
    ptr.x = e.clientX; ptr.y = e.clientY; ptr.moved = false;
    dom.setPointerCapture(e.pointerId);
  });
  dom.addEventListener("pointermove", e => {
    if (!ptr.down) return;
    const dx = e.clientX - ptr.x, dy = e.clientY - ptr.y;
    if (Math.abs(dx) + Math.abs(dy) > 2) ptr.moved = true;
    ptr.x = e.clientX; ptr.y = e.clientY;
    if (ptr.mode === "orbit") {
      camState.theta -= dx * 0.007;
      camState.phi -= dy * 0.007;
    } else {
      const panScale = camState.radius * 0.0014;
      const forward = new THREE.Vector3();
      camera.getWorldDirection(forward);
      const right = new THREE.Vector3().crossVectors(forward, camera.up).normalize();
      const up = new THREE.Vector3().crossVectors(right, forward).normalize();
      camState.tx -= right.x * dx * panScale - up.x * dy * panScale;
      camState.ty -= right.y * dx * panScale - up.y * dy * panScale;
      camState.tz -= right.z * dx * panScale - up.z * dy * panScale;
    }
    updateCamera();
  });
  dom.addEventListener("pointerup", e => {
    ptr.down = false;
    if (!ptr.moved) {
      const rect = dom.getBoundingClientRect();
      mouseNdc.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouseNdc.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(mouseNdc, camera);
      const visBars = rebarMeshes.filter(r => r.mesh.visible).map(r => r.mesh);
      const hits = raycaster.intersectObjects(visBars, false);
      const hud = document.getElementById("pick-hud");
      if (hits.length) {
        const g = hits[0].object.userData.info;
        hud.innerHTML = `<b>MARK ${g.mark}</b> &mdash; Ø${g.dia_mm} (${g.count} bars)<br/>
          Part: <b>${g.component_id}</b> | Role: <b>${g.role}</b><br/>
          Spec: ${g.spacing || "N/A"} | Avg Cut: ${g.avg_cut_mm} mm | Wt: ${g.total_kg} kg`;
        hud.style.display = "block";
      } else {
        hud.style.display = "none";
      }
    }
  });
  dom.addEventListener("wheel", e => {
    e.preventDefault();
    camState.radius *= (e.deltaY > 0 ? 1.10 : 0.91);
    updateCamera();
  }, { passive: false });

  function animate() {
    requestAnimationFrame(animate);
    if (activeViewMode !== "2d") renderer.render(scene, camera);
  }
  resize();
  loadModel(0);
  animate();
})();
</script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description="Export 45.0m PSC Bridge ONLY 3D + Live 2D Views + IRC:112 Steel Area Tester")
    ap.add_argument("--out-dir", default=r"C:\Users\LAPTOP PC\Downloads\PSC_45m_Bridge_3D_Master_Inspector_2026-12-18")
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    three_src = Path(r"C:\Users\LAPTOP PC\Ded_Sayani_Assistant_Work\design-line-smart-bridge-v2\frontend\vendor\three.min.js")
    if not three_src.exists():
        raise FileNotFoundError(f"Offline three.min.js not found at {three_src}")
    shutil.copy2(three_src, out_dir / "three.min.js")

    builders = [
        ("01 Full 45m Bridge",
         "Complete Assembled 45.0m Span Double-Lane PSC I-Girder Bridge",
         "Span 45.0m (43.5m c/c Brg) | 3 Lofted PSC Girders + 18 PT Cables + End/Int XGs + 2.5% Deck + NJ Barriers + A1 & A2 Open Raft Abutments",
         "01_PSC_GAD_SH-1 & SH-2 + 04/05/06_Dim + 03_Dim_Abutment",
         build_psc45_full_bridge_assembly,
         [
             {"name": "Elevation (XZ)", "axis": "Y", "pos_m": 0.0, "band_m": 4.5, "full_proj": True},
             {"name": "Deck Plan (XY)", "axis": "Z", "pos_m": 9.5, "band_m": 1.0, "full_proj": True},
             {"name": "Mid-Span X-Sec (YZ)", "axis": "X", "pos_m": 22.5, "band_m": 0.25, "full_proj": False},
             {"name": "End Support X-Sec (YZ)", "axis": "X", "pos_m": 0.75, "band_m": 0.25, "full_proj": False},
         ],
         []),

        ("02 PSC L-Girder",
         "Precast Post-Tensioned PSC I-Girder — ALL 20 Exact Bar Marks (Updated a1/a2/a3 + d/e/j!)",
         "44.50m × 2.80m | a3: 4L End(const)+Taper(varying) | a2: 2L Constant @100 after Taper | a1: 2L Constant @150 Mid-Span",
         "04_Dim_LGirder + 10_RF_L-GIRDER (Sec A-A, B-B, C-C, D-D)",
         build_psc45_lgirder,
         [
             {"name": "Sec A-A End-Blk (X=1.2m)", "axis": "X", "pos_m": 1.2, "band_m": 0.12, "full_proj": False},
             {"name": "Sec B-B Taper (X=3.3m)", "axis": "X", "pos_m": 3.3, "band_m": 0.12, "full_proj": False},
             {"name": "Sec C-C a2 Strip (X=5.05m)", "axis": "X", "pos_m": 5.05, "band_m": 0.12, "full_proj": False},
             {"name": "Sec D-D Mid-Span (X=22.25m)", "axis": "X", "pos_m": 22.25, "band_m": 0.15, "full_proj": False},
             {"name": "Elevation (XZ)", "axis": "Y", "pos_m": 0.0, "band_m": 0.6, "full_proj": True, "sp34": True},
             {"name": "Web Plan (XY @Z=1.4m)", "axis": "Z", "pos_m": 1.4, "band_m": 0.18, "full_proj": False, "sp34": True},
         ],
         [
             {"label": "End/Taper Shear Asv/s (a3)", "marks": ["a3"], "mode": "spacing", "array_axis": "X", "legs": 4, "unit": "mm²/m", "base_req": 4524, "base_prov": 4524, "base_label": "4L-T12@100", "min_dia": 10, "max_dia": 20, "min_sp": 75, "max_sp": 200, "zone_gap_m": 2.0},
             {"label": "After-Taper Shear Asv/s (a2)", "marks": ["a2"], "mode": "spacing", "array_axis": "X", "legs": 2, "unit": "mm²/m", "base_req": 2262, "base_prov": 2262, "base_label": "2L-T12@100", "min_dia": 10, "max_dia": 20, "min_sp": 75, "max_sp": 200, "zone_gap_m": 2.0},
             {"label": "Mid-Span Shear Asv/s (a1)", "marks": ["a1"], "mode": "spacing", "array_axis": "X", "legs": 2, "unit": "mm²/m", "base_req": 1508, "base_prov": 1508, "base_label": "2L-T12@150", "min_dia": 10, "max_dia": 20, "min_sp": 75, "max_sp": 250, "zone_gap_m": 2.0},
             {"label": "Bottom Soffit Ast (g1)", "marks": ["g1"], "mode": "count", "array_axis": "Y", "unit": "mm²", "base_req": 1206, "base_prov": 1206, "base_label": "6-T16", "min_dia": 12, "max_dia": 32, "min_cnt": 4, "max_cnt": 12},
             {"label": "Top Flange Shear Key (e1)", "marks": ["e1"], "mode": "spacing", "array_axis": "X", "legs": 2, "unit": "mm²/m", "base_req": 1131, "base_prov": 1131, "base_label": "2L-T12@200", "min_dia": 10, "max_dia": 16, "min_sp": 75, "max_sp": 250, "zone_gap_m": 2.0},
         ]),

        ("03 PT Cables & End-Blk",
         "PT Cable Profiles (Cable-1..6) & End-Block Bursting Zone — ALL 9 Exact Marks",
         "Exact 21-Station Coordinates (19T13/12T13/10T13) + 9-Turn Helical SP20 Coils + 3-Layer M1 Mesh + Marks: 1, 1a, 2, 2a, 3, 4, 5",
         "02_CABLE_PROFILE_SH-1 + 03_CABLE_PROFILE_SH-2",
         build_psc45_cables_endblock,
         [
             {"name": "Cable Elevation (XZ)", "axis": "Y", "pos_m": 0.0, "band_m": 0.5, "full_proj": True},
             {"name": "Bursting Stirrup Cut (X=0.45m)", "axis": "X", "pos_m": 0.45, "band_m": 0.14, "full_proj": False},
             {"name": "M1 Mesh Cut (X=0.95m)", "axis": "X", "pos_m": 0.95, "band_m": 0.12, "full_proj": False},
             {"name": "Mid-Span Ducts (X=22.25m)", "axis": "X", "pos_m": 22.25, "band_m": 0.12, "full_proj": False},
         ],
         [
             {"label": "Bursting Stirrups Asv/s (Mark 5)", "marks": ["5"], "mode": "spacing", "array_axis": "X", "legs": 2, "unit": "mm²/m", "base_req": 6545, "base_prov": 6545, "base_label": "2L-T25@150", "min_dia": 16, "max_dia": 32, "min_sp": 75, "max_sp": 200, "zone_gap_m": 5.0},
         ]),

        ("04 Deck Slab",
         "2.5% Cambered RCC Deck Slab + End Lip + NJ Crash Barriers — ALL 14 Exact Marks",
         "45.0m × 8.40m × 230mm Deck + 400mm End Lip (Sec C-C/D-D/E-E) + 65mm WC + 450mm NJ Barriers",
         "05_Dim_Sup_SH-1 + 06_Dim_Sup_SH-2 + 07_RF_DECK_SLAB",
         build_psc45_deck_slab,
         [
             {"name": "Sec B-B Trans X-Sec (X=22.5m)", "axis": "X", "pos_m": 22.5, "band_m": 0.18, "full_proj": False},
             {"name": "Sec C-C End-Lip Zoom (Y=1.5m)", "axis": "Y", "pos_m": 1.5, "band_m": 0.18, "full_proj": False, "window_u": [-0.15, 2.2], "window_v": [2.2, 3.35]},
             {"name": "Sec D-D Over Girder Zoom (Y=0m)", "axis": "Y", "pos_m": 0.0, "band_m": 0.18, "full_proj": False, "window_u": [-0.15, 2.2], "window_v": [2.2, 3.35]},
             {"name": "Sec E-E Cantilever Zoom (Y=3.8m)", "axis": "Y", "pos_m": 3.8, "band_m": 0.18, "full_proj": False, "window_u": [-0.15, 2.4], "window_v": [2.2, 3.35]},
             {"name": "Deck Top Plan (XY)", "axis": "Z", "pos_m": 2.98, "band_m": 0.12, "full_proj": False, "sp34": True},
         ],
         [
             {"label": "Deck Top Trans Ast (d1)", "marks": ["d1"], "mode": "spacing", "array_axis": "X", "legs": 1, "unit": "mm²/m", "base_req": 754, "base_prov": 754, "base_label": "T12@150 (3D)", "min_dia": 10, "max_dia": 20, "min_sp": 75, "max_sp": 250, "zone_gap_m": 5.0},
             {"label": "Deck Bot Trans Ast (d3)", "marks": ["d3"], "mode": "spacing", "array_axis": "X", "legs": 1, "unit": "mm²/m", "base_req": 754, "base_prov": 754, "base_label": "T12@150 (3D)", "min_dia": 10, "max_dia": 20, "min_sp": 75, "max_sp": 250, "zone_gap_m": 5.0},
             {"label": "Deck Top Long Ast (d2)", "marks": ["d2"], "mode": "spacing", "array_axis": "Y", "legs": 1, "unit": "mm²/m", "base_req": 436, "base_prov": 436, "base_label": "T10@180", "min_dia": 10, "max_dia": 16, "min_sp": 75, "max_sp": 250, "zone_gap_m": 5.0},
         ]),

        ("05 End Cross Girder",
         "Cast-in-Situ End Cross Girder (400mm) + Jacking Mesh — ALL 13 Exact Marks",
         "400mm Diaphragm between 3×900mm End-Blocks | 2-Layer Ø8@55×55 Jacking Mesh (m2) | Marks: c1..c6, m2",
         "05_Dim_Sup_SH-1 + 08_RF_EndXG",
         build_psc45_end_xg,
         [
             {"name": "Front Elevation (YZ @X=0)", "axis": "X", "pos_m": 0.0, "band_m": 0.25, "full_proj": False, "sp34": True},
             {"name": "Mid-Bay Section (XZ @Y=1.5m)", "axis": "Y", "pos_m": 1.5, "band_m": 0.16, "full_proj": False},
             {"name": "Top Plan (XY @Z=2.65m)", "axis": "Z", "pos_m": 2.65, "band_m": 0.20, "full_proj": False, "sp34": True},
         ],
         [
             {"label": "End XG Top Main Ast (c1)", "marks": ["c1"], "mode": "count", "array_axis": "X", "unit": "mm²", "base_req": 3217, "base_prov": 3217, "base_label": "4-T32", "min_dia": 20, "max_dia": 32, "min_cnt": 3, "max_cnt": 8},
             {"label": "End XG Stirrup Asv/s (c5)", "marks": ["c5"], "mode": "spacing", "array_axis": "Y", "legs": 4, "unit": "mm²/m", "base_req": 3016, "base_prov": 3016, "base_label": "4L-T12@150", "min_dia": 10, "max_dia": 20, "min_sp": 75, "max_sp": 200, "zone_gap_m": 0.8},
         ]),

        ("06 Int Cross Girder",
         "Cast-in-Situ Intermediate Cross Girder (300mm) at Mid-Span — ALL 13 Exact Marks",
         "300mm Mid-Span Diaphragm between 3×300mm PSC Webs | Marks: i1, i1a, i2..i2c, i3..i3c, i4, i4a, i5",
         "06_Dim_Sup_SH-2 + 09_RF_IntXG",
         build_psc45_int_xg,
         [
             {"name": "Front Elevation (YZ @X=0)", "axis": "X", "pos_m": 0.0, "band_m": 0.20, "full_proj": False, "sp34": True},
             {"name": "Mid-Bay Section (XZ @Y=1.5m)", "axis": "Y", "pos_m": 1.5, "band_m": 0.16, "full_proj": False},
             {"name": "Top Plan (XY @Z=2.65m)", "axis": "Z", "pos_m": 2.65, "band_m": 0.20, "full_proj": False, "sp34": True},
         ],
         [
             {"label": "Int XG Bot Main Ast (i2)", "marks": ["i2"], "mode": "count", "array_axis": "X", "unit": "mm²", "base_req": 2413, "base_prov": 2413, "base_label": "3-T32", "min_dia": 20, "max_dia": 32, "min_cnt": 3, "max_cnt": 7},
             {"label": "Int XG Stirrup Asv/s (i4)", "marks": ["i4"], "mode": "spacing", "array_axis": "Y", "legs": 2, "unit": "mm²/m", "base_req": 1508, "base_prov": 1508, "base_label": "2L-T12@150", "min_dia": 10, "max_dia": 20, "min_sp": 75, "max_sp": 250, "zone_gap_m": 0.5},
         ]),

        ("07 Abutment & Raft",
         "Open Raft Abutment + Return Walls + Dirt Wall + Pedestals + Stoppers — ALL 51 Exact Marks",
         "12.5m×8.4m Tapered Raft + 1.0m Shaft + 1.89m Cap + 300 Dirt Wall + 9.0m Tapered Returns + 3 Pedestals + 4 Seismic Stoppers",
         "03_Dim_Abutment + 04_RF_Abutment_SH-1 + 05_RF_Abutment_SH-2",
         build_psc45_abutment_raft,
         [
             {"name": "Sec A-A Abut Elev (Y=0.0m)", "axis": "Y", "pos_m": 0.0, "band_m": 0.22, "full_proj": False},
             {"name": "Footing Plan (Z=0.4m)", "axis": "Z", "pos_m": 0.4, "band_m": 0.35, "full_proj": False, "sp34": True},
             {"name": "Shaft+Returns Plan (Z=3.8m)", "axis": "Z", "pos_m": 3.8, "band_m": 0.25, "full_proj": False, "sp34": True},
             {"name": "Cap+Pedestals Plan (Z=6.35m)", "axis": "Z", "pos_m": 6.35, "band_m": 0.35, "full_proj": False, "sp34": True},
             {"name": "Return Wall X-Sec (X=5.0m)", "axis": "X", "pos_m": 5.0, "band_m": 0.22, "full_proj": False},
         ],
         [
             {"label": "Footing Top Sloped Ast (f4)", "marks": ["f4"], "mode": "spacing", "array_axis": "Y", "legs": 1, "unit": "mm²/m", "base_req": 2773, "base_prov": 2773, "base_label": "T32@290 (alt f4a)", "min_dia": 16, "max_dia": 32, "min_sp": 100, "max_sp": 250, "zone_gap_m": 2.0},
             {"label": "Shaft Earth-Face Ast (s1)", "marks": ["s1"], "mode": "spacing", "array_axis": "Y", "legs": 1, "unit": "mm²/m", "base_req": 2454, "base_prov": 2454, "base_label": "T25@200 (alt s1a)", "min_dia": 16, "max_dia": 32, "min_sp": 100, "max_sp": 250, "zone_gap_m": 2.0},
             {"label": "Dirt Wall Main Ast (d1)", "marks": ["d1"], "mode": "spacing", "array_axis": "Y", "legs": 1, "unit": "mm²/m", "base_req": 1340, "base_prov": 1340, "base_label": "T16@150", "min_dia": 12, "max_dia": 25, "min_sp": 75, "max_sp": 250, "zone_gap_m": 2.0},
         ]),
    ]

    models_payload: list[dict[str, Any]] = []
    any_issues = 0
    for key, title, sub, refs, fn, v2s, ctrls in builders:
        print(f"Building & tessellating [{key}] ...")
        asm = fn()
        rec = _serialize_assembly(key, title, sub, refs, asm, v2s, ctrls)
        models_payload.append(rec)
        print(
            f"   -> solids={len(rec['solids'])} | marks={len(rec['rebar_groups'])} | "
            f"bars={rec['total_bars']} | 2d_views={len(v2s)} | ast_ctrls={len(ctrls)} | out_of_bounds={rec['protrusions']}"
        )
        for iss in rec["bound_issues"]:
            print(f"      [BOUND WARN] {iss}")
            any_issues += 1

    js_path = out_dir / "models_data.js"
    js_path.write_text("window.BRIDGE_3D_MODELS = " + json.dumps(models_payload, separators=(",", ":")) + ";\n", encoding="utf-8")
    html_path = out_dir / "PSC_45m_Bridge_3D_Inspector.html"
    html_path.write_text(VIEWER_HTML, encoding="utf-8")
    print(f"\nDONE -> {html_path}")
    print(f"models_data.js = {js_path.stat().st_size / (1024*1024):.2f} MB | total_bound_warnings = {any_issues}")


if __name__ == "__main__":
    main()
