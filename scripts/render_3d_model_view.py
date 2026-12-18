# -*- coding: utf-8 -*-
"""On-Demand 3D Model View Taker & Individual Component Shape Inspector for `bridge-gfc-suite` v2.1.

Because the app's lightweight Handover ZIP delivers `01_3D_Model/Bridge_3D_Model.obj` + `.mtl` +
`Bridge_3D_Elements_Shape_and_Size.json` (with ZERO heavy 3D DXF and ZERO pre-rendered PNG bloat),
the skill calls THIS tool anytime it needs to visually inspect:
  1. Whole-bridge views from ANY angle (`--preset iso_se|elev|plan|end` or `--azim/--elev`), OR
  2. Individual Component 4-View X-Ray Shape Sheet (`--inspect-component A1_`, `--inspect-component P1_`,
     `--inspect-component SP1_`, or `--inspect-all`) showing Side Elevation + End Cross-Section + Plan + 3D Iso
     ALONG WITH exact `component_shapes` metadata — guaranteeing 100% 3D <-> 2D shape parity!

Usage:
  python render_3d_model_view.py <Handover.zip | Bridge_3D_Model.obj> --preset iso_se --out iso_se.png
  python render_3d_model_view.py <Handover.zip | Bridge_3D_Model.obj> --inspect-component A1_ --out a1_xray.png
  python render_3d_model_view.py <Handover.zip | Bridge_3D_Model.obj> --inspect-all --out-dir ./3d_inspection
"""
from __future__ import annotations

import argparse
import json
import tempfile
import zipfile
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

PRESETS: dict[str, tuple[float, float]] = {
    "iso_se": (22.0, -55.0),
    "iso_nw": (24.0, 130.0),
    "iso_sw": (22.0, -130.0),
    "iso_ne": (24.0, 50.0),
    "elev": (0.0, -90.0),
    "end": (4.0, 0.0),
    "plan": (89.0, -90.0),
}


def _resolve_model_inputs(path_in: Path) -> tuple[Path, dict[str, Any], dict[str, Any]]:
    """Accept EITHER a Handover .zip pack OR a direct Bridge_3D_Model.obj path."""
    shape_cat: dict[str, Any] = {}
    comp_shapes: dict[str, Any] = {}
    if path_in.suffix.lower() == ".zip":
        tmp_dir = Path(tempfile.mkdtemp(prefix="bridge_3d_inspect_"))
        with zipfile.ZipFile(path_in, "r") as zf:
            for nm in zf.namelist():
                if nm.endswith((".obj", ".mtl")) or nm.endswith("Shape_and_Size.json") or nm.endswith("Bridge_Skill_Handover.json"):
                    zf.extract(nm, tmp_dir)
        objs = list(tmp_dir.rglob("*.obj"))
        if not objs:
            raise FileNotFoundError(f"No .obj model found inside {path_in}")
        obj_p = objs[0]
        cats = list(tmp_dir.rglob("*Shape_and_Size.json"))
        if cats:
            shape_cat = json.loads(cats[0].read_text(encoding="utf-8"))
            comp_shapes = dict(shape_cat.get("component_shapes") or {})
        hjs = list(tmp_dir.rglob("Bridge_Skill_Handover.json"))
        if hjs and not comp_shapes:
            hd = json.loads(hjs[0].read_text(encoding="utf-8"))
            comp_shapes = dict((hd.get("geometry_3d") or {}).get("component_shapes") or {})
        return obj_p, shape_cat, comp_shapes

    obj_p = path_in
    cat_p = obj_p.parent / "Bridge_3D_Elements_Shape_and_Size.json"
    if cat_p.exists():
        shape_cat = json.loads(cat_p.read_text(encoding="utf-8"))
        comp_shapes = dict(shape_cat.get("component_shapes") or {})
    return obj_p, shape_cat, comp_shapes


def _load_mtl(mtl_path: Path) -> dict[str, tuple[float, float, float]]:
    mats: dict[str, tuple[float, float, float]] = {}
    cur = None
    if not mtl_path.exists():
        return mats
    for ln in mtl_path.read_text(encoding="utf-8", errors="replace").splitlines():
        p = ln.strip().split()
        if len(p) >= 2 and p[0] == "newmtl":
            cur = p[1]
        elif cur and len(p) >= 4 and p[0] == "Kd":
            mats[cur] = (float(p[1]), float(p[2]), float(p[3]))
    return mats


def _parse_obj(obj_path: Path) -> tuple[list[tuple[float, float, float]], list[tuple[str, str, list[list[int]]]]]:
    verts: list[tuple[float, float, float]] = []
    groups: list[tuple[str, str, list[list[int]]]] = []
    cur_obj, cur_mat, cur_faces = "ROOT", "CONC_GIRDER", []
    for ln in obj_path.read_text(encoding="utf-8", errors="replace").splitlines():
        p = ln.strip().split()
        if not p:
            continue
        if p[0] == "v" and len(p) >= 4:
            verts.append((float(p[1]), float(p[2]), float(p[3])))
        elif p[0] == "o" and len(p) >= 2:
            if cur_faces:
                groups.append((cur_obj, cur_mat, cur_faces))
            cur_obj, cur_faces = p[1], []
        elif p[0] == "usemtl" and len(p) >= 2:
            cur_mat = p[1]
        elif p[0] == "f" and len(p) >= 4:
            cur_faces.append([int(tok.split("/")[0]) - 1 for tok in p[1:]])
    if cur_faces:
        groups.append((cur_obj, cur_mat, cur_faces))
    return verts, groups


def _filter_groups(groups: list[tuple[str, str, list[list[int]]]], focus: str) -> list[tuple[str, str, list[list[int]]]]:
    if not focus.strip():
        return groups
    toks = [t.strip().upper() for t in focus.split(",") if t.strip()]
    return [
        g for g in groups
        if any((g[0].upper().startswith(t) if t.endswith("_") else (t in g[0].upper())) for t in toks)
    ]


def _draw_3d_panel(
    ax: Any,
    verts: list[tuple[float, float, float]],
    groups: list[tuple[str, str, list[list[int]]]],
    mats: dict[str, tuple[float, float, float]],
    elev: float,
    azim: float,
    title: str,
) -> None:
    xs, ys, zs = [], [], []
    for _nm, mk, fcs in groups:
        rgb = mats.get(mk, (0.68, 0.74, 0.80))
        polys = [[verts[i] for i in fc] for fc in fcs]
        for poly in polys:
            for vx, vy, vz in poly:
                xs.append(vx)
                ys.append(vy)
                zs.append(vz)
        ax.add_collection3d(Poly3DCollection(polys, facecolors=rgb, edgecolors="#1e293b", linewidths=0.45, alpha=0.96))
    if xs:
        dx = max(0.5, max(xs) - min(xs))
        dy = max(0.5, max(ys) - min(ys))
        dz = max(0.5, max(zs) - min(zs))
        pad = 0.08 * max(dx, dy, dz)
        ax.set_xlim(min(xs) - pad, max(xs) + pad)
        ax.set_ylim(min(ys) - pad, max(ys) + pad)
        ax.set_zlim(min(zs) - pad, max(zs) + pad)
        ax.set_box_aspect((max(dx, 0.25 * max(dy, dz)), max(dy, 0.25 * max(dx, dz)), max(dz, 0.25 * max(dx, dy))))
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlabel("X (m)", fontsize=8)
    ax.set_ylabel("Y (m)", fontsize=8)
    ax.set_zlabel("RL Z (m)", fontsize=8)
    ax.set_title(title, fontsize=9.5, fontweight="bold", color="#0f294a")


def render_view_from_obj(
    input_path: Path,
    out_png: Path,
    *,
    elev: float = 22.0,
    azim: float = -55.0,
    focus: str = "",
    dpi: int = 160,
) -> dict[str, Any]:
    obj_path, _cat, comp_shapes = _resolve_model_inputs(input_path)
    mats = _load_mtl(obj_path.with_suffix(".mtl"))
    verts, all_groups = _parse_obj(obj_path)
    groups = _filter_groups(all_groups, focus)

    fig = plt.figure(figsize=(12.5, 7.5), dpi=dpi, facecolor="#ffffff")
    ax = fig.add_subplot(111, projection="3d", facecolor="#f8fafc")
    _draw_3d_panel(
        ax, verts, groups, mats, elev, azim,
        f"On-Demand 3D Inspection View | elev={elev:.0f} deg, azim={azim:.0f} deg | focus='{focus or 'ALL'}' ({len(groups)} elements)",
    )
    legend_items = [
        ("#a3b5c7", "RCC/PSC"), ("#2473c7", "Struct Steel"), ("#0f9eb8", "Bracing/Truss"),
        ("#dc2e2e", "Bearings"), ("#e39429", "Pedestals"), ("#c2a175", "Caps/Footings"), ("#389966", "Bored Piles"),
    ]
    handles = [plt.Rectangle((0, 0), 1, 1, facecolor=c, edgecolor="#334155") for c, _ in legend_items]
    ax.legend(handles, [l for _, l in legend_items], loc="lower center", bbox_to_anchor=(0.5, -0.04), ncol=7, fontsize=8)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(out_png), dpi=dpi, bbox_inches="tight", facecolor="#ffffff")
    plt.close(fig)
    return {
        "ok": True,
        "out_png": str(out_png),
        "elements_rendered": len(groups),
        "element_names": [g[0] for g in groups[:40]],
        "component_shapes": comp_shapes,
        "elev": elev,
        "azim": azim,
        "focus": focus or "ALL",
    }


def inspect_individual_component(
    input_path: Path,
    focus: str,
    out_png: Path,
    *,
    dpi: int = 160,
) -> dict[str, Any]:
    """Generate a 4-View X-Ray Shape Sheet (Side Elevation, End Cross-Section, Plan, 3D Iso)
    for ONE isolated bridge component (`A1_`, `P1_`, `SP1_`, `A2_`) so the skill SEES its exact 3D profile!"""
    obj_path, shape_cat, comp_shapes = _resolve_model_inputs(input_path)
    mats = _load_mtl(obj_path.with_suffix(".mtl"))
    verts, all_groups = _parse_obj(obj_path)
    groups = _filter_groups(all_groups, focus)

    fig = plt.figure(figsize=(14.0, 10.5), dpi=dpi, facecolor="#ffffff")
    panels = [
        (221, 0.0, -90.0, f"{focus} — Side Elevation (Longitudinal X-Z)"),
        (222, 0.0, 0.0, f"{focus} — End / Transverse Cross-Section (Y-Z)"),
        (223, 89.0, -90.0, f"{focus} — Top Plan View (X-Y)"),
        (224, 24.0, -52.0, f"{focus} — 3D Isometric Profile"),
    ]
    for sub, ev, az, ttl in panels:
        ax = fig.add_subplot(sub, projection="3d", facecolor="#f8fafc")
        _draw_3d_panel(ax, verts, groups, mats, ev, az, ttl)

    # Extract matching element shape metadata
    matched_meta = [
        {
            "id": e.get("element_id"),
            "shape_type": e.get("shape_type"),
            "dims_mm": e.get("dimensions_mm"),
            "details": e.get("shape_details") or {},
        }
        for e in (shape_cat.get("elements") or [])
        if any(
            (str(e.get("element_id", "")).upper().startswith(t) if t.endswith("_") else (t in str(e.get("element_id", "")).upper()))
            for t in [x.strip().upper() for x in focus.split(",") if x.strip()]
        )
    ]

    shp_banner = ", ".join(f"{k}={v}" for k, v in list(comp_shapes.items())[:8]) or "Standard IRC Shapes"
    fig.suptitle(
        f"INDIVIDUAL COMPONENT 3D SHAPE X-RAY: {focus} ({len(groups)} Elements)\nActive 3D Shape Profile: {shp_banner}",
        fontsize=11.5, fontweight="bold", color="#0f172a", y=0.98,
    )
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(out_png), dpi=dpi, bbox_inches="tight", facecolor="#ffffff")
    plt.close(fig)
    return {
        "ok": True,
        "focus": focus,
        "out_png": str(out_png),
        "elements_rendered": len(groups),
        "component_shapes": comp_shapes,
        "matched_elements": matched_meta[:30],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="On-demand ANY-angle 3D & Individual Component X-Ray Shape Inspector")
    ap.add_argument("input_path", help="Path to Handover .zip OR 01_3D_Model/Bridge_3D_Model.obj")
    ap.add_argument("--preset", choices=sorted(PRESETS.keys()), default="")
    ap.add_argument("--elev", type=float, default=22.0)
    ap.add_argument("--azim", type=float, default=-55.0)
    ap.add_argument("--focus", default="", help="Optional comma-separated element prefix filter e.g. 'P1_' or 'SP1_,P1_'")
    ap.add_argument("--inspect-component", default="", help="Generate 4-View X-Ray Shape Sheet for one component prefix (e.g. 'A1_', 'P1_', 'SP1_')")
    ap.add_argument("--inspect-all", action="store_true", help="Generate 4-View X-Ray Shape Sheets for ALL major components (A1_, P1_, SP1_)")
    ap.add_argument("--out", default="", help="Output PNG path")
    ap.add_argument("--out-dir", default="", help="Output directory when using --inspect-all")
    ap.add_argument("--dpi", type=int, default=160)
    args = ap.parse_args()

    inp = Path(args.input_path)
    if args.inspect_all:
        od = Path(args.out_dir or (inp.parent / "3d_component_xrays"))
        obj_p, _cat, _cs = _resolve_model_inputs(inp)
        _v, grps = _parse_obj(obj_p)
        prefixes: list[str] = []
        for nm, _, _ in grps:
            pref = nm.split("_")[0] + "_"
            if pref not in prefixes and pref in ("A1_", "A2_", "P1_", "P2_", "P3_", "SP1_", "SP2_", "SP3_", "BOX_"):
                prefixes.append(pref)
        results = [inspect_individual_component(inp, pf, od / f"XRAY_{pf.rstrip('_')}.png", dpi=args.dpi) for pf in prefixes]
        print(json.dumps({"ok": True, "components_inspected": len(results), "sheets": results}, indent=2))
        return

    if args.inspect_component:
        out_p = Path(args.out or f"XRAY_{args.inspect_component.rstrip('_')}.png")
        res = inspect_individual_component(inp, args.inspect_component, out_p, dpi=args.dpi)
        print(json.dumps(res, indent=2))
        return

    ev, az = PRESETS[args.preset] if args.preset else (args.elev, args.azim)
    res = render_view_from_obj(inp, Path(args.out or "3d_view.png"), elev=ev, azim=az, focus=args.focus, dpi=args.dpi)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
