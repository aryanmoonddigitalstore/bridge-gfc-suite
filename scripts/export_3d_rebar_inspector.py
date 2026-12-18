# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`scripts/export_3d_rebar_inspector.py`)
Interactive 3D Concrete + Rebar Placement Inspector Studio (100% Offline Three.js WebGL!).

Builds ALL 8 Standard `v4.0` 3D Bridge Components (`3D-CMP-01` .. `3D-CMP-07B`), tessellates their exact
OpenCASCADE 3D B-Rep Concrete/Steel Solids (`BRepMesh_IncrementalMesh`), packs EVERY 3D Rebar centerline
with Mark/Dia/Role/Spacing metadata, and outputs a ZERO-CORS, 100% Offline Interactive 3D WebGL Viewer
(`Bridge_3D_Rebar_Inspector.html` + `models_data.js` + `three.min.js`) with:
  - 8-Component Switcher Tabs (T-Beam, PSC I-Girder, Steel Composite, Box Culvert, Pier+Cap, Abutment, Pile Cap, Open Footing)
  - Concrete X-Ray Opacity Slider (0%..100%) + Per-Component Concrete Toggles
  - Per-Bar-Mark Checkboxes + 1-Click `SOLO` Button for inspecting any individual bar mark inside translucent concrete
  - Live 3D Section-Cut Clipping Plane Slider (X / Y / Z)
  - True 3D Cylindrical Rebar Rods (`InstancedMesh`) with Dia Scale Slider (`1.0x True` .. `2.5x Boost`)
  - Click-to-Inspect HUD (Mark, Dia, Role, Component, Cut Length, Spacing) + Preset Camera Views (Iso / X-Sec / Elev / Plan)
"""
from __future__ import annotations

import argparse
import json
import math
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

from components_3d.cmp3d_01_tbeam_slab import build_cmp3d_01_tbeam_slab
from components_3d.cmp3d_02_psc_igirder import build_psc_igirder_3d
from components_3d.cmp3d_03_steel_composite import build_steel_composite_3d
from components_3d.cmp3d_04_box_culvert import build_box_culvert_3d
from components_3d.cmp3d_05_pier_cap import build_cmp3d_05_pier_cap
from components_3d.cmp3d_06_abutment import build_cmp3d_06_abutment
from components_3d.cmp3d_07_foundation import build_cmp3d_07_foundation


# High-contrast color palette per bar mark (crisp on both Light & Dark 3D studio backgrounds)
MARK_PALETTE = [
    "#dc2626", "#2563eb", "#059669", "#d97706", "#7c3aed",
    "#0891b2", "#db2777", "#65a30d", "#ea580c", "#4f46e5",
    "#0d9488", "#b91c1c", "#1d4ed8", "#15803d", "#9333ea",
    "#ca8a04", "#0284c7", "#be123c", "#0f766e", "#a21caf",
]


def _tessellate_ocp_shape(shape_obj: Any, deflection_mm: float = 25.0) -> tuple[list[float], list[int]]:
    """Tessellates a build123d / OCP TopoDS_Shape into flat `[x,y,z,...]` vertices (metres) & triangle indices."""
    # Fast native build123d tessellation first (returns (list[Vector], list[tuple[int,int,int]]))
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


def _serialize_assembly(key: str, title: str, subtitle: str, asm: Any) -> dict[str, Any]:
    """Serializes one `BridgeAssembly3D` into compact metres-based Three.js geometry + grouped rebar segments."""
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

    # Group bars by mark so user can toggle/SOLO any bar mark instantaneously
    by_mark: dict[str, dict[str, Any]] = {}
    mark_order: list[str] = []
    for b in asm.bars:
        if b.mark not in by_mark:
            col = MARK_PALETTE[len(mark_order) % len(MARK_PALETTE)]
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
                "segs": [],  # Flat [x1,y1,z1, x2,y2,z2, ...] in metres!
            }
        rec = by_mark[b.mark]
        rec["count"] += 1
        rec["avg_cut_mm"] += float(b.cut_len_mm)
        rec["total_kg"] += float(b.weight_kg)
        pts = b.pts_3d
        for i in range(len(pts) - 1):
            a, c = pts[i], pts[i + 1]
            rec["segs"].extend([
                round(a[0] * 0.001, 4), round(a[1] * 0.001, 4), round(a[2] * 0.001, 4),
                round(c[0] * 0.001, 4), round(c[1] * 0.001, 4), round(c[2] * 0.001, 4),
            ])
        if b.is_closed and len(pts) >= 3:
            a, c = pts[-1], pts[0]
            rec["segs"].extend([
                round(a[0] * 0.001, 4), round(a[1] * 0.001, 4), round(a[2] * 0.001, 4),
                round(c[0] * 0.001, 4), round(c[1] * 0.001, 4), round(c[2] * 0.001, 4),
            ])

    groups_out: list[dict[str, Any]] = []
    for mk in mark_order:
        rec = by_mark[mk]
        rec["avg_cut_mm"] = round(rec["avg_cut_mm"] / max(rec["count"], 1), 0)
        rec["total_kg"] = round(rec["total_kg"], 1)
        groups_out.append(rec)

    bbox = {
        "minX": round(min(all_xs) if all_xs else -5.0, 3),
        "maxX": round(max(all_xs) if all_xs else +5.0, 3),
        "minY": round(min(all_ys) if all_ys else -5.0, 3),
        "maxY": round(max(all_ys) if all_ys else +5.0, 3),
        "minZ": round(min(all_zs) if all_zs else 0.0, 3),
        "maxZ": round(max(all_zs) if all_zs else 3.0, 3),
    }
    qa = dict(asm.qa_3d or {})
    return {
        "key": key,
        "title": title,
        "subtitle": subtitle,
        "bbox": bbox,
        "total_bars": len(asm.bars),
        "protrusions": int(qa.get("protrusions_count", 0)),
        "clashes": int(qa.get("clashes_count", 0)),
        "solids": solids_out,
        "rebar_groups": groups_out,
    }


VIEWER_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Bridge GFC Suite v4.0 — Interactive 3D Concrete & Rebar Placement Inspector</title>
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
    display: flex; align-items: center; gap: 10px; padding: 8px 14px;
    background: #0f172a; color: #f8fafc; border-bottom: 2px solid #1d4ed8; flex-wrap: wrap;
  }
  header h1 { font-size: 14px; font-weight: 700; letter-spacing: 0.3px; margin-right: 8px; white-space: nowrap; }
  .tabs { display: flex; gap: 5px; flex-wrap: wrap; flex: 1; }
  .tab-btn {
    border: 1px solid #334155; background: #1e293b; color: #e2e8f0;
    padding: 5px 10px; border-radius: 6px; font-size: 11.5px; font-weight: 600; cursor: pointer;
  }
  .tab-btn:hover { background: #334155; }
  .tab-btn.active { background: #2563eb; border-color: #60a5fa; color: #ffffff; }
  .main { display: flex; flex: 1; min-height: 0; position: relative; }
  #viewport { flex: 1; position: relative; min-width: 0; cursor: grab; }
  #viewport:active { cursor: grabbing; }
  #hud-top {
    position: absolute; top: 10px; left: 12px; z-index: 10;
    background: rgba(255,255,255,0.92); color: #0f172a; border: 1px solid #cbd5e1;
    border-radius: 8px; padding: 8px 12px; pointer-events: none; max-width: 540px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  }
  body.dark #hud-top { background: rgba(15,23,42,0.9); color: #f8fafc; border-color: #334155; }
  #hud-top .title { font-size: 13px; font-weight: 700; }
  #hud-top .sub { font-size: 11px; color: var(--muted); margin-top: 2px; }
  #hud-top .badges { display: flex; gap: 6px; margin-top: 5px; flex-wrap: wrap; }
  .badge { font-size: 10.5px; font-weight: 700; padding: 2px 7px; border-radius: 10px; background: #e2e8f0; color: #0f172a; }
  .badge.ok { background: #dcfce7; color: #166534; }
  .badge.warn { background: #fee2e2; color: #991b1b; }
  #cam-bar {
    position: absolute; bottom: 12px; left: 12px; z-index: 10; display: flex; gap: 5px; flex-wrap: wrap;
  }
  .cam-btn {
    border: 1px solid var(--border); background: var(--panel); color: var(--ink);
    padding: 5px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; cursor: pointer;
    box-shadow: 0 1px 4px rgba(0,0,0,0.08);
  }
  .cam-btn:hover { background: var(--accent-soft); }
  #pick-hud {
    position: absolute; bottom: 12px; right: 355px; z-index: 10;
    background: rgba(15,23,42,0.92); color: #f8fafc; border: 1px solid #38bdf8;
    border-radius: 8px; padding: 8px 12px; font-size: 11.5px; display: none; max-width: 360px;
  }
  aside {
    width: 342px; background: var(--panel); border-left: 1px solid var(--border);
    display: flex; flex-direction: column; min-height: 0; overflow-y: auto; padding: 10px 12px; gap: 10px;
  }
  .sec { border: 1px solid var(--border); border-radius: 8px; padding: 9px 10px; }
  .sec h2 { font-size: 11.5px; font-weight: 700; text-transform: uppercase; color: var(--muted); margin-bottom: 7px; display: flex; justify-content: space-between; align-items: center; }
  .ctrl-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin: 5px 0; font-size: 12px; }
  .ctrl-row input[type=range] { flex: 1; }
  .mini-btn {
    border: 1px solid var(--border); background: var(--bg); color: var(--ink);
    padding: 2px 7px; border-radius: 4px; font-size: 10.5px; font-weight: 600; cursor: pointer;
  }
  .mini-btn:hover { background: var(--accent-soft); }
  .mini-btn.active { background: var(--accent); color: #fff; border-color: var(--accent); }
  .mark-list { display: flex; flex-direction: column; gap: 4px; max-height: 360px; overflow-y: auto; padding-right: 2px; }
  .mark-row {
    display: flex; align-items: center; gap: 6px; padding: 4px 6px; border-radius: 5px;
    border: 1px solid transparent; font-size: 11.5px;
  }
  .mark-row:hover { background: var(--accent-soft); }
  .swatch { width: 12px; height: 12px; border-radius: 3px; flex-shrink: 0; border: 1px solid rgba(0,0,0,0.25); }
  .mk-info { flex: 1; min-width: 0; }
  .mk-name { font-weight: 700; font-size: 11.5px; }
  .mk-meta { font-size: 10px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .help-note { font-size: 10.5px; color: var(--muted); line-height: 1.4; }
</style>
</head>
<body>
<header>
  <h1>3D BIM Rebar Inspector (v4.0)</h1>
  <div class="tabs" id="comp-tabs"></div>
  <button class="tab-btn" id="btn-theme" title="Switch Light/Dark Background">Dark / Light</button>
</header>
<div class="main">
  <div id="viewport">
    <div id="hud-top">
      <div class="title" id="hud-title">Loading...</div>
      <div class="sub" id="hud-sub"></div>
      <div class="badges" id="hud-badges"></div>
    </div>
    <div id="cam-bar">
      <button class="cam-btn" data-cam="iso">3D Iso</button>
      <button class="cam-btn" data-cam="xsec">Front (YZ X-Sec)</button>
      <button class="cam-btn" data-cam="elev">Side (XZ Elev)</button>
      <button class="cam-btn" data-cam="plan">Top (XY Plan)</button>
      <button class="cam-btn" data-cam="end">End / Junction Zoom</button>
    </div>
    <div id="pick-hud"></div>
  </div>
  <aside>
    <div class="sec">
      <h2>Concrete &amp; Steel Display</h2>
      <div class="ctrl-row">
        <span>Concrete X-Ray</span>
        <input id="sl-opacity" type="range" min="0" max="100" value="18" />
        <span id="lbl-opacity" style="width:34px;text-align:right">18%</span>
      </div>
      <div class="ctrl-row">
        <span>Bar Dia Boost</span>
        <input id="sl-dia" type="range" min="10" max="30" value="16" />
        <span id="lbl-dia" style="width:34px;text-align:right">1.6×</span>
      </div>
      <div class="ctrl-row">
        <label style="display:flex;align-items:center;gap:5px;cursor:pointer;">
          <input id="chk-edges" type="checkbox" checked /> Show Concrete Edges
        </label>
      </div>
      <div id="solid-list" style="display:flex;flex-wrap:wrap;gap:5px;margin-top:6px;"></div>
    </div>

    <div class="sec">
      <h2>Live 3D Cut-Plane Slice</h2>
      <div class="ctrl-row" style="justify-content:flex-start;gap:5px;">
        <button class="mini-btn active" data-clip="none">OFF</button>
        <button class="mini-btn" data-clip="X">Cut X</button>
        <button class="mini-btn" data-clip="Y">Cut Y</button>
        <button class="mini-btn" data-clip="Z">Cut Z</button>
        <button class="mini-btn" id="btn-clip-flip">Flip</button>
      </div>
      <div class="ctrl-row">
        <span>Slice Pos</span>
        <input id="sl-clip" type="range" min="0" max="100" value="50" />
        <span id="lbl-clip" style="width:42px;text-align:right">50%</span>
      </div>
    </div>

    <div class="sec" style="flex:1;display:flex;flex-direction:column;min-height:200px;">
      <h2>
        <span>Rebar Marks (<span id="mk-count">0</span>)</span>
        <span style="display:flex;gap:4px;">
          <button class="mini-btn" id="btn-all-on">All On</button>
          <button class="mini-btn" id="btn-all-off">All Off</button>
        </span>
      </h2>
      <div class="mark-list" id="mark-list"></div>
    </div>

    <div class="help-note">
      <b>Controls:</b> Left-Drag = Orbit &nbsp;|&nbsp; Right-Drag / Shift+Drag = Pan &nbsp;|&nbsp; Scroll = Zoom &nbsp;|&nbsp; Click <b>Solo</b> to inspect any single bar mark inside translucent concrete!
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

  const vp = document.getElementById("viewport");
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.localClippingEnabled = true;
  renderer.setClearColor(0xf8fafc, 1);
  vp.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, 1, 0.05, 500);
  // Engineering Z-up coordinate system!
  camera.up.set(0, 0, 1);

  scene.add(new THREE.AmbientLight(0xffffff, 0.72));
  const dir1 = new THREE.DirectionalLight(0xffffff, 0.75);
  dir1.position.set(18, -22, 28);
  scene.add(dir1);
  const dir2 = new THREE.DirectionalLight(0xdbeafe, 0.40);
  dir2.position.set(-16, 20, -10);
  scene.add(dir2);

  // Axis Triad Helper (X=Red, Y=Green, Z=Blue)
  const axesHelper = new THREE.AxesHelper(2.0);
  scene.add(axesHelper);

  let rootGroup = new THREE.Group();
  scene.add(rootGroup);

  const clipPlane = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 1000);
  let activeClipAxis = "none";
  let clipFlip = 1;
  let activeModel = null;
  let solidMeshes = [];
  let edgeLines = [];
  let rebarMeshes = []; // { mark, mesh, info, segCount }
  let diaScale = 1.6;
  let concOpacity = 0.18;
  let showEdges = true;

  // Spherical Z-up Orbit Camera State
  const camState = { theta: -0.72, phi: 1.08, radius: 20, tx: 0, ty: 0, tz: 0 };
  const ptr = { down: false, mode: "orbit", x: 0, y: 0, moved: false };

  function updateCamera() {
    camState.phi = Math.max(0.05, Math.min(Math.PI - 0.05, camState.phi));
    camState.radius = Math.max(0.4, Math.min(200, camState.radius));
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
  }
  window.addEventListener("resize", resize);
  resize();

  function setPresetCamera(preset) {
    if (!activeModel) return;
    const b = activeModel.bbox;
    const cx = (b.minX + b.maxX) * 0.5, cy = (b.minY + b.maxY) * 0.5, cz = (b.minZ + b.maxZ) * 0.5;
    const dx = b.maxX - b.minX, dy = b.maxY - b.minY, dz = b.maxZ - b.minZ;
    const diag = Math.max(2.0, Math.sqrt(dx * dx + dy * dy + dz * dz));
    camState.tx = cx; camState.ty = cy; camState.tz = cz;
    if (preset === "iso") { camState.theta = -0.78; camState.phi = 1.05; camState.radius = diag * 1.15; }
    else if (preset === "xsec") { camState.theta = 0.0; camState.phi = Math.PI * 0.5; camState.radius = Math.max(dy, dz) * 1.75; }
    else if (preset === "elev") { camState.theta = -Math.PI * 0.5; camState.phi = Math.PI * 0.5; camState.radius = Math.max(dx, dz) * 1.55; }
    else if (preset === "plan") { camState.theta = -Math.PI * 0.5; camState.phi = 0.06; camState.radius = Math.max(dx, dy) * 1.55; }
    else if (preset === "end") {
      camState.tx = b.minX + Math.min(1.5, dx * 0.15);
      camState.theta = -0.65; camState.phi = 1.12; camState.radius = Math.max(dy, dz) * 0.95;
    }
    updateCamera();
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
    const diaM = (grp.dia_mm * 0.001) * diaScale;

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

  function loadModel(idx) {
    activeModel = MODELS[idx];
    // Clear previous scene group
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

    // Highlight active tab
    document.querySelectorAll(".tab-btn[data-idx]").forEach(btn => {
      btn.classList.toggle("active", Number(btn.dataset.idx) === idx);
    });

    // Update HUD
    document.getElementById("hud-title").textContent = activeModel.title;
    document.getElementById("hud-sub").textContent = activeModel.subtitle;
    const totalKg = activeModel.rebar_groups.reduce((a, g) => a + g.total_kg, 0);
    const totalConc = activeModel.solids.filter(s => s.is_structural).reduce((a, s) => a + s.vol_m3, 0);
    document.getElementById("hud-badges").innerHTML = `
      <span class="badge">${activeModel.total_bars} 3D Bars</span>
      <span class="badge">${totalKg.toFixed(0)} kg Rebar</span>
      <span class="badge">${totalConc.toFixed(2)} m³ Concrete</span>
      <span class="badge ${activeModel.protrusions === 0 ? 'ok' : 'warn'}">Protrusions: ${activeModel.protrusions}</span>
      <span class="badge ${activeModel.clashes === 0 ? 'ok' : 'warn'}">3D Clashes: ${activeModel.clashes}</span>
    `;

    // Build Concrete / Steel Solids
    const solidListEl = document.getElementById("solid-list");
    solidListEl.innerHTML = "";
    const seenComp = new Set();
    activeModel.solids.forEach(s => {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(s.verts, 3));
      geo.setIndex(s.idx);
      geo.computeVertexNormals();
      const isSteel = (s.component_id === "STEEL_GIRDER");
      const mat = new THREE.MeshStandardMaterial({
        color: new THREE.Color(isSteel ? "#334155" : (s.color || "#94a3b8")),
        transparent: !isSteel || concOpacity < 0.99,
        opacity: isSteel ? Math.max(0.45, concOpacity) : concOpacity,
        depthWrite: isSteel || concOpacity > 0.85,
        side: THREE.DoubleSide,
        roughness: 0.65,
        metalness: isSteel ? 0.5 : 0.05,
      });
      const mesh = new THREE.Mesh(geo, mat);
      mesh.renderOrder = 2;
      rootGroup.add(mesh);

      const eGeo = new THREE.EdgesGeometry(geo, 22);
      const eMat = new THREE.LineBasicMaterial({ color: isSteel ? 0x0f172a : 0x475569, transparent: true, opacity: 0.45 });
      const eLine = new THREE.LineSegments(eGeo, eMat);
      eLine.visible = showEdges;
      rootGroup.add(eLine);

      solidMeshes.push({ component_id: s.component_id, mesh, isSteel });
      edgeLines.push({ component_id: s.component_id, line: eLine });

      if (!seenComp.has(s.component_id)) {
        seenComp.add(s.component_id);
        const lbl = document.createElement("label");
        lbl.style.cssText = "font-size:10.5px;display:flex;align-items:center;gap:3px;background:var(--bg);padding:2px 6px;border-radius:4px;border:1px solid var(--border);cursor:pointer;";
        lbl.innerHTML = `<input type="checkbox" checked data-comp="${s.component_id}" /> ${s.component_id}`;
        lbl.querySelector("input").addEventListener("change", ev => {
          const on = ev.target.checked;
          solidMeshes.filter(x => x.component_id === s.component_id).forEach(x => { x.mesh.visible = on; });
          edgeLines.filter(x => x.component_id === s.component_id).forEach(x => { x.line.visible = on && showEdges; });
        });
        solidListEl.appendChild(lbl);
      }
    });

    // Build Rebar Groups
    const markListEl = document.getElementById("mark-list");
    markListEl.innerHTML = "";
    document.getElementById("mk-count").textContent = String(activeModel.rebar_groups.length);
    activeModel.rebar_groups.forEach(grp => {
      const inst = buildRebarInstancedMesh(grp);
      rootGroup.add(inst);
      const item = { mark: grp.mark, mesh: inst, info: grp };
      rebarMeshes.push(item);

      const row = document.createElement("div");
      row.className = "mark-row";
      row.innerHTML = `
        <input type="checkbox" checked data-mk="${grp.mark}" />
        <span class="swatch" style="background:${grp.color}"></span>
        <div class="mk-info">
          <div class="mk-name">${grp.mark} &middot; T${grp.dia_mm} (${grp.count} nos)</div>
          <div class="mk-meta">${grp.component_id} &middot; ${grp.role} &middot; ${grp.spacing || (grp.avg_cut_mm + 'mm')}</div>
        </div>
        <button class="mini-btn" data-solo="${grp.mark}">Solo</button>
      `;
      const chk = row.querySelector("input");
      chk.addEventListener("change", () => { item.mesh.visible = chk.checked; });
      row.querySelector("[data-solo]").addEventListener("click", () => {
        rebarMeshes.forEach(r => {
          const on = (r.mark === grp.mark);
          r.mesh.visible = on;
          const cb = markListEl.querySelector(`input[data-mk="${r.mark}"]`);
          if (cb) cb.checked = on;
        });
      });
      markListEl.appendChild(row);
    });

    // Scale axes helper nicely
    const b = activeModel.bbox;
    axesHelper.position.set(b.minX - 0.5, b.minY - 0.5, b.minZ);
    updateClipping();
    setPresetCamera("iso");
  }

  // Build top component tabs
  const tabsEl = document.getElementById("comp-tabs");
  MODELS.forEach((m, i) => {
    const btn = document.createElement("button");
    btn.className = "tab-btn";
    btn.dataset.idx = String(i);
    btn.textContent = m.key;
    btn.addEventListener("click", () => loadModel(i));
    tabsEl.appendChild(btn);
  });

  // Wire controls
  document.getElementById("sl-opacity").addEventListener("input", e => {
    concOpacity = Number(e.target.value) / 100.0;
    document.getElementById("lbl-opacity").textContent = e.target.value + "%";
    solidMeshes.forEach(s => {
      s.mesh.material.opacity = s.isSteel ? Math.max(0.45, concOpacity) : concOpacity;
      s.mesh.material.transparent = (!s.isSteel) || concOpacity < 0.99;
      s.mesh.material.depthWrite = s.isSteel || concOpacity > 0.85;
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
    rebarMeshes.forEach(r => { r.mesh.visible = true; });
    document.querySelectorAll("#mark-list input[type=checkbox]").forEach(cb => { cb.checked = true; });
  });
  document.getElementById("btn-all-off").addEventListener("click", () => {
    rebarMeshes.forEach(r => { r.mesh.visible = false; });
    document.querySelectorAll("#mark-list input[type=checkbox]").forEach(cb => { cb.checked = false; });
  });

  document.querySelectorAll("[data-cam]").forEach(btn => {
    btn.addEventListener("click", () => setPresetCamera(btn.dataset.cam));
  });

  document.getElementById("btn-theme").addEventListener("click", () => {
    const dk = document.body.classList.toggle("dark");
    renderer.setClearColor(dk ? 0x0f172a : 0xf8fafc, 1);
  });

  // Orbit / Pan / Zoom + Raycast Pick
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
        hud.innerHTML = `<b>MARK ${g.mark}</b> &mdash; T${g.dia_mm} (${g.count} bars)<br/>
          Component: <b>${g.component_id}</b> | Role: <b>${g.role}</b><br/>
          Spacing: ${g.spacing || "N/A"} | Avg Cut: ${g.avg_cut_mm} mm | Total: ${g.total_kg} kg`;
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
    renderer.render(scene, camera);
  }
  loadModel(0);
  animate();
})();
</script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description="Export Interactive Offline 3D Concrete + Rebar Inspector for ALL 8 v4.0 Components")
    ap.add_argument("--out-dir", default=r"C:\Users\LAPTOP PC\Downloads\Bridge_GFC_v4_3D_Rebar_Inspector_2026-12-18")
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Copy offline Three.js locally beside HTML (100% offline, zero CDN needed!)
    three_src = Path(r"C:\Users\LAPTOP PC\Ded_Sayani_Assistant_Work\design-line-smart-bridge-v2\frontend\vendor\three.min.js")
    if not three_src.exists():
        raise FileNotFoundError(f"Offline three.min.js not found at {three_src}")
    shutil.copy2(three_src, out_dir / "three.min.js")

    def _unwrap(res: Any) -> Any:
        return res[0] if isinstance(res, tuple) else res

    builders = [
        ("01 T-Beam+Deck", "3D-CMP-01: RCC T-Beam + 2.5% Cambered Deck + Diaphragms + NJ Barriers (18m 4G)",
         "Span 18m | Overall Width 12.0m | 4 Bulb-T Girders | Skew 0°", lambda: _unwrap(build_cmp3d_01_tbeam_slab({"span_cc_m": 18.0, "n_girders": 4, "skew_deg": 0.0}))),
        ("02 PSC I-Girder", "3D-CMP-02: Precast PSC I-Girder + Parabolic PT Tendons + Bursting Coils (30m)",
         "Span 30m | D=2100mm | 4 Parabolic HDPE PT Ducts | SP20 Bursting Coils | Shear Keys", lambda: _unwrap(build_psc_igirder_3d({"span_cc_m": 30.0, "n_cables": 4}))),
        ("03 Steel Comp", "3D-CMP-03: Composite Steel Plate Girder + K-Bracing + Ø22 Studs + Deck (25m)",
         "Span 25m | 4 Welded I-Girders | Web Stiffeners | K-Bracing | Ø22 Shear Studs | 2.5% Deck", lambda: _unwrap(build_steel_composite_3d({"span_cc_m": 25.0, "n_girders": 4}))),
        ("04 Box Culvert", "3D-CMP-04: 2-Cell Monolithic RCC Box Culvert + 45° Corner Haunches (4×3.5m)",
         "2 Cells (4.0m × 3.5m) | 300×300 45° Haunches | Portal Frame + Diagonal Haunch Bars", lambda: _unwrap(build_box_culvert_3d({"n_cells": 2, "clear_span_mm": 4000.0, "clear_height_mm": 3500.0}))),
        ("05 Pier+Cap", "3D-CMP-05: Circular 2-Col Pier Shaft + Tapered Pier Cap + Pedestals",
         "2×Ø1200mm Circular Columns | Tapered Pier Cap (6-Leg Stirrups) | Twin Pedestal Meshes", lambda: _unwrap(build_cmp3d_05_pier_cap({"pier_type": "circular_columns", "n_cols": 2}))),
        ("06 Abutment", "3D-CMP-06: Wall Abutment + Dirt Wall + 45° Corbel + Sloped Return Wings",
         "Wall Stem (S1/S1A Curt.) | Chamfered Cap | Dirt Wall | 45° Corbel (D6/D8) | Return Wings", lambda: _unwrap(build_cmp3d_06_abutment({}))),
        ("07A Pile Cap", "3D-CMP-07A: Bored Cast-in-Situ Pile Cap + 2×3 Piles (Ø1000mm @ 3.0D)",
         "2×3 Bored Piles | 1000mm Anchored Dowels (PL1) | 2-Zone Hoops (PL2) | Cap Grid", lambda: _unwrap(build_cmp3d_07_foundation({"mode": "pile_cap", "n_piles_x": 2, "n_piles_y": 3}))),
        ("07B Open Ftg", "3D-CMP-07B: Tapered RCC Open Footing + Sloped Top Mat + U-Chairs",
         "Tapered Open Footing | Bottom U-Mat | Exact Sloped Top Mat | Vertical U-Chairs (F7)", lambda: _unwrap(build_cmp3d_07_foundation({"mode": "open_footing"}))),
    ]

    models_payload: list[dict[str, Any]] = []
    for key, title, sub, fn in builders:
        print(f"Building & tessellating [{key}] ...")
        asm = fn()
        rec = _serialize_assembly(key, title, sub, asm)
        models_payload.append(rec)
        print(f"   -> solids={len(rec['solids'])} | rebar_groups={len(rec['rebar_groups'])} | bars={rec['total_bars']} | prot={rec['protrusions']} | clash={rec['clashes']}")

    js_path = out_dir / "models_data.js"
    js_path.write_text("window.BRIDGE_3D_MODELS = " + json.dumps(models_payload, separators=(",", ":")) + ";\n", encoding="utf-8")
    html_path = out_dir / "Bridge_3D_Rebar_Inspector.html"
    html_path.write_text(VIEWER_HTML, encoding="utf-8")
    print(f"DONE -> {html_path} (models_data.js = {js_path.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
