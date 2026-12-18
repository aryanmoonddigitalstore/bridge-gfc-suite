# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`core_3d/view_extractor_2d.py`)
Universal 3D-to-2D Plane-Cut & Component-Owned AutoCAD View Extractor.

Implements ALL 8 Laws of `3D_TO_2D_CONVERSION_RULEBOOK.md` + Kapil Sir's `K-307`:
  - Law 1 (`CutPlaneSpec`): Explicit 3D Cut Plane + Look Direction + Depth Slab `[s_min, s_max]`
    (plus optional `z_surface_fn(x, y)` for cambered-deck mid-surface Top-Mat vs Bottom-Mat slicing!).
  - Law 1B (Strict Component Ownership — BOTH AutoCAD Mechanisms!):
      1. Component-Prefixed AutoCAD Layers: `<COMP>__CONC_CUT`, `<COMP>__CONC_EDGE`, `<COMP>__CONC_HIDDEN`,
         `<COMP>__REBAR_MAIN`, `<COMP>__REBAR_STIR`, `<COMP>__REBAR_SEC`, `<COMP>__ANNO`, `<COMP>__DIM`.
      2. Dedicated AutoCAD Named Block per Component: `<VIEW_ID>__<COMP>` inserted at `(0, 0)` in `1:1 mm` ModelSpace!
         -> 1 click in AutoCAD selects & deletes 100% of that component (concrete + rebar + dots + range arrows + callouts),
            OR freeze `<COMP>__*` layers, OR pass `exclude_components={"BARRIER"}` in Python -> ZERO orphan entities!
  - Law 2 (OpenCASCADE Concrete Extraction): Exact `BRepAlgoAPI_Section` + `HLRBRep_Algo` (VCompound + OutLineV + optional Hidden;
    drops `Rg1LineVCompound` smooth seam streaks; deduplicated native `LWPOLYLINE`s, ZERO loose `LINE`s!).
  - Law 3 (4-Case Mathematical 3D Rebar Classifier):
      * Case A (`|b·n| >= 0.70`): Exact 3D plane-segment intersection -> ALL Tangential Dots Fully Visible (`K-300B`)!
      * Case B (`|b·n| < 0.30` & `|a·n| < 0.30`): SP:34 Two-Line Rule (`K-280 / K-300A`) -> 1 Thick Rep Bar + Thin Range Arrow
        with Perpendicular Limit Ticks `|<---●--->|` + Exact Crossing Dot `●` + Outside Callout!
      * Case C (`|b·n| < 0.30` & `|a·n| >= 0.70`): 1 Clean Superimposed `LWPOLYLINE` + Single Outside Callout (no range arrow)!
      * Case D (`is_curtailed`): Automatic `45°` slash ticks at curtailed ends!
  - Law 4 & 5: Monochrome white-plot pen hierarchy (`$LWDISPLAY=0`, `0` `ACI 2`), 4-Zone Zero-Crossing Annotation Corridors
    with 1D Callout Collision Packer, live `1:1 mm` associative `DIMENSION`s (`<>`), and Pure ModelSpace default (`.DXF` + `.LSP`
    + `300 DPI _WHITE.pdf/.png`)!
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

import build123d as b3d
import ezdxf
from ezdxf import units as dxf_units
from ezdxf.enums import TextEntityAlignment
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle as MplCircle, Polygon as MplPolygon
from matplotlib.collections import LineCollection
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Section
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.BRepLib import BRepLib
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.GeomAbs import GeomAbs_Line
from OCP.gp import gp_Ax2, gp_Ax3, gp_Dir, gp_Pln, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from shapely.geometry import LineString as ShpLine, box as shp_box

from .rebar_engine_3d import BridgeAssembly3D, ConcreteSolid3D, RebarBar3D, RebarGroupMeta3D
from .rebar_visibility_rules import RebarVisibilityPolicy, resolve_view_rebar_policy


# -----------------------------------------------------------------------------
# VECTOR MATH & CUT-PLANE SPECIFICATION (LAW 1)
# -----------------------------------------------------------------------------

def _vnorm(v: tuple[float, float, float]) -> tuple[float, float, float]:
    l = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
    return (v[0] / l, v[1] / l, v[2] / l) if l > 1e-12 else (0.0, 0.0, 1.0)


def _vdot(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _vcross(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


@dataclass
class CutPlaneSpec:
    """Explicit 3D Cut-Plane & Projection Contract (`K-307` Universal Plane-Cut Law).

    Coordinate frame `(U, V, S)`:
      - `right_dir` = +U (horizontal right in 2D ModelSpace)
      - `up_dir`    = +V (vertical up in 2D ModelSpace)
      - `normal`    = `right_dir × up_dir` = +S (pointing out of 2D paper toward viewer!)
      - Signed depth of any 3D point `P`:
          * Flat plane: `s = (P - origin_3d) · normal`
          * Cambered/datum surface (`z_surface_fn` set, when `normal == (0,0,1)`): `s = P.z - z_surface_fn(P.x, P.y)`
      - Active Depth Slab: keeps concrete/rebar within `s ∈ [s_min, s_max]`!
        * Example 1 (Cross-Section A-A at `X=8980`): `origin=(8980,0,0), right=(0,1,0), up=(0,0,1) => normal=(1,0,0), s_min=-160, s_max=+160`
        * Example 2 (Girder 1 Elev at `Y=-4200`): `origin=(0,-4200,0), right=(1,0,0), up=(0,0,1) => normal=(0,-1,0), s_min=-320, s_max=+320`
        * Example 3 (Deck Top Mat Plan — Cut at mid-surface looking UP!): `origin=(0,0,0), right=(1,0,0), up=(0,1,0) => normal=(0,0,1), s_min=+2.0, s_max=+130.0` (+ `z_surface_fn`!)
        * Example 4 (Deck Bot Mat Plan — Cut at mid-surface looking DOWN!): `origin=(0,0,0), right=(1,0,0), up=(0,1,0) => normal=(0,0,1), s_min=-130.0, s_max=-2.0` (+ `z_surface_fn`!)
    """
    view_id: str
    title: str
    subtitle: str = ""
    view_type: str = "REBAR_SECTION"          # REBAR_SECTION | REBAR_ELEVATION | REBAR_PLAN | GA_SECTION | GA_ELEVATION | GA_PLAN
    view_role: str = ""                       # K-308 canonical 3-Tier visibility role (e.g. GIRDER_ELEV, DECK_TOP_PLAN, DECK_BOT_PLAN, BARRIER_DETAIL)
    visibility_policy: RebarVisibilityPolicy | None = None
    origin_3d: tuple[float, float, float] = (0.0, 0.0, 0.0)
    right_dir: tuple[float, float, float] = (0.0, 1.0, 0.0)
    up_dir: tuple[float, float, float] = (0.0, 0.0, 1.0)
    s_min: float = -160.0                     # Back depth bound along normal
    s_max: float = +160.0                     # Front depth bound along normal
    s_slice_plane: float = 0.0                # Exact cut plane S value for BRepAlgoAPI_Section & Case-A piercing dots
    scale: float = 25.0                       # Design scale for annotation sizing (`1:25`, `1:50`, `1:15`)
    concrete_mode: str = "section"            # "section" (BRepAlgoAPI_Section) | "hlr" (HLRBRep_Algo) | "plan_xray" (solid + hidden sub)
    include_hidden_concrete: bool = False
    hidden_components: set[str] = field(default_factory=set)      # Rendered as CONC_HIDDEN (e.g. girders/diaph below deck in Bot-Mat Plan)
    include_components: set[str] | None = None
    exclude_components: set[str] = field(default_factory=set)
    rebar_sub_tag_filter: set[str] | None = None                  # e.g. {"G1"} for Girder 1 elevation
    z_surface_fn: Callable[[float, float], float] | None = None   # Optional curved/cambered datum surface for slab horizontal cuts
    u_crop: tuple[float, float] | None = None                     # Optional local U crop window (mm)
    v_crop: tuple[float, float] | None = None                     # Optional local V crop window (mm)
    dim_specs_h: list[dict[str, Any]] = field(default_factory=list)
    dim_specs_v: list[dict[str, Any]] = field(default_factory=list)
    callout_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)
    sp34_range_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)
    show_section_cut_lines: list[dict[str, Any]] = field(default_factory=list)
    auto_dims_from_cut: bool = True
    suppress_3d_rebar_filter_in_section: bool = True
    callout_marks_allow: set[str] | None = None

    @property
    def u_vec(self) -> tuple[float, float, float]:
        return _vnorm(self.right_dir)

    @property
    def v_vec(self) -> tuple[float, float, float]:
        return _vnorm(self.up_dir)

    @property
    def n_vec(self) -> tuple[float, float, float]:
        return _vnorm(_vcross(self.u_vec, self.v_vec))

    def project_3d(self, p: tuple[float, float, float]) -> tuple[float, float, float]:
        """Projects 3D global point `p` into view local `(u, v, s)` in exact `1:1 mm`!"""
        dx = p[0] - self.origin_3d[0]
        dy = p[1] - self.origin_3d[1]
        dz = p[2] - self.origin_3d[2]
        u = _vdot((dx, dy, dz), self.u_vec)
        v = _vdot((dx, dy, dz), self.v_vec)
        if self.z_surface_fn is not None:
            s = p[2] - self.z_surface_fn(p[0], p[1])
        else:
            s = _vdot((dx, dy, dz), self.n_vec)
        return (u, v, s)


# -----------------------------------------------------------------------------
# OPENCASCADE 3D CONCRETE EXTRACTOR (LAW 2: SECTION + HLR PER COMPONENT)
# -----------------------------------------------------------------------------

def _clip_polyline_2d(
    pts: list[tuple[float, float]],
    u_crop: tuple[float, float] | None,
    v_crop: tuple[float, float] | None,
) -> list[list[tuple[float, float]]]:
    """Exact mathematical 2D polyline clipping against `(u_crop, v_crop)` via Shapely (ZERO fake boundary tails!)."""
    if u_crop is None and v_crop is None:
        return [pts] if len(pts) >= 2 else []
    if len(pts) < 2:
        return []
    u_lo, u_hi = u_crop if u_crop is not None else (-1e9, 1e9)
    v_lo, v_hi = v_crop if v_crop is not None else (-1e9, 1e9)
    clipped = ShpLine(pts).intersection(shp_box(u_lo, v_lo, u_hi, v_hi))
    if clipped.is_empty:
        return []
    out: list[list[tuple[float, float]]] = []
    if clipped.geom_type == "LineString":
        c = [(float(p[0]), float(p[1])) for p in clipped.coords]
        if len(c) >= 2:
            out.append(c)
    elif clipped.geom_type in ("MultiLineString", "GeometryCollection"):
        for g in clipped.geoms:
            if g.geom_type == "LineString":
                c = [(float(p[0]), float(p[1])) for p in g.coords]
                if len(c) >= 2:
                    out.append(c)
    return out


def _extract_edges_2d(
    comp: Any,
    spec: CutPlaneSpec,
    *,
    is_hlr_2d: bool = False,
    tol_round: float = 1.0,
    min_len: float = 2.0,
    curve_segs: int = 16,
) -> list[list[tuple[float, float]]]:
    if comp is None or comp.IsNull():
        return []
    BRepLib.BuildCurves3d_s(comp)
    seen: set[tuple[int, int, int, int]] = set()
    polys: list[list[tuple[float, float]]] = []
    exp = TopExp_Explorer(comp, TopAbs_EDGE)
    while exp.More():
        edge = TopoDS.Edge(exp.Current())
        exp.Next()
        try:
            c = BRepAdaptor_Curve(edge)
            u0, u1 = c.FirstParameter(), c.LastParameter()
            if not (math.isfinite(u0) and math.isfinite(u1)) or abs(u1 - u0) < 1e-6:
                continue
            n_pts = 2 if c.GetType() == GeomAbs_Line else curve_segs
            pts: list[tuple[float, float]] = []
            for k in range(n_pts):
                t = u0 + (u1 - u0) * (k / max(1, n_pts - 1))
                p = c.Value(t)
                if is_hlr_2d:
                    pts.append((float(p.X()), float(p.Y())))
                else:
                    pu, pv, _ = spec.project_3d((float(p.X()), float(p.Y()), float(p.Z())))
                    pts.append((pu, pv))
            if len(pts) < 2:
                continue
            for seg_pts in _clip_polyline_2d(pts, spec.u_crop, spec.v_crop):
                if len(seg_pts) == 2:
                    if math.hypot(seg_pts[1][0] - seg_pts[0][0], seg_pts[1][1] - seg_pts[0][1]) < min_len:
                        continue
                    a = (int(round(seg_pts[0][0] / tol_round)), int(round(seg_pts[0][1] / tol_round)))
                    b = (int(round(seg_pts[1][0] / tol_round)), int(round(seg_pts[1][1] / tol_round)))
                    key = (a[0], a[1], b[0], b[1]) if a <= b else (b[0], b[1], a[0], a[1])
                    if key in seen:
                        continue
                    seen.add(key)
                polys.append(seg_pts)
        except Exception:
            continue
    return polys


def _extract_concrete_for_solid(solid: ConcreteSolid3D, spec: CutPlaneSpec) -> dict[str, list[list[tuple[float, float]]]]:
    """Extracts 2D concrete polylines strictly owned by ONE `ConcreteSolid3D` according to `CutPlaneSpec`!"""
    out: dict[str, list[list[tuple[float, float]]]] = {"cut": [], "edge": [], "hidden": []}
    is_hid_comp = solid.component_id.upper() in {c.upper() for c in spec.hidden_components}

    # Quick 3D bbox reject along cut normal for tight-depth Elevation / Section views
    bb = solid.shape.bounding_box()
    corners = [
        (float(cx), float(cy), float(cz))
        for cx in (bb.min.X, bb.max.X)
        for cy in (bb.min.Y, bb.max.Y)
        for cz in (bb.min.Z, bb.max.Z)
    ]
    s_vals = [spec.project_3d(c)[2] for c in corners]
    # Allow generous margin for hidden background components in X-Ray plans
    if not is_hid_comp and (max(s_vals) < spec.s_min - 50.0 or min(s_vals) > spec.s_max + 50.0):
        return out

    if spec.concrete_mode == "section":
        n = spec.n_vec
        u = spec.u_vec
        ox = spec.origin_3d[0] + n[0] * spec.s_slice_plane
        oy = spec.origin_3d[1] + n[1] * spec.s_slice_plane
        oz = spec.origin_3d[2] + n[2] * spec.s_slice_plane
        pln = gp_Pln(gp_Ax3(gp_Pnt(ox, oy, oz), gp_Dir(*n), gp_Dir(*u)))
        face_pln = BRepBuilderAPI_MakeFace(pln).Face()
        sec = BRepAlgoAPI_Section(solid.shape.wrapped, face_pln, False)
        sec.Approximation(True)
        sec.Build()
        polys = _extract_edges_2d(sec.Shape(), spec, is_hlr_2d=False)
        if is_hid_comp:
            out["hidden"].extend(polys)
        else:
            out["cut"].extend(polys)
        return out

    # HLR Projection (Elevation / Plan / X-Ray Plan)
    # Note: HLRAlgo_Projector(gp_Ax2(origin, N, Vx)) maps +Vx -> +X_2d, N × Vx -> +Y_2d!
    # Our spec has n_vec = u_vec × v_vec => n_vec × u_vec = +v_vec! Exact match!!
    ax2 = gp_Ax2(gp_Pnt(*spec.origin_3d), gp_Dir(*spec.n_vec), gp_Dir(*spec.u_vec))
    hlr = HLRBRep_Algo()
    hlr.Add(solid.shape.wrapped)
    hlr.Projector(HLRAlgo_Projector(ax2))
    hlr.Update()
    hlr.Hide()
    h2s = HLRBRep_HLRToShape(hlr)
    vis = _extract_edges_2d(h2s.VCompound(), spec, is_hlr_2d=True)
    vis.extend(_extract_edges_2d(h2s.OutLineVCompound(), spec, is_hlr_2d=True))
    if is_hid_comp:
        out["hidden"].extend(vis)
    else:
        out["cut"].extend(vis)
        if spec.include_hidden_concrete:
            hid = _extract_edges_2d(h2s.HCompound(), spec, is_hlr_2d=True)
            hid.extend(_extract_edges_2d(h2s.OutLineHCompound(), spec, is_hlr_2d=True))
            out["hidden"].extend(hid)
    return out


# -----------------------------------------------------------------------------
# LAW 3: 4-CASE MATHEMATICAL 3D REBAR-TO-2D CLASSIFIER & PROJECTOR
# -----------------------------------------------------------------------------

def _rebar_role_sublayer(role: str, is_stirrup: bool) -> str:
    rl = str(role or "").lower()
    if is_stirrup or "stirrup" in rl or "stir" in rl or "loop" in rl or "spiral" in rl or "link" in rl:
        return "REBAR_STIR"
    if rl in ("main_bot", "curt_bot", "main_top", "cg_bot", "cg_top") or "soffit main" in rl or "bot main" in rl or "top flange" in rl:
        return "REBAR_MAIN"
    return "REBAR_SEC"


def _classify_and_extract_rebars(
    asm: BridgeAssembly3D,
    spec: CutPlaneSpec,
) -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    """Groups 3D rebars by `(component_id, mark)` applying BOTH:
      1. K-308 3-Tier Structural Rebar View-Visibility Intelligence (`PRIMARY` | `INTERFACE` | `SUPPRESSED`)
      2. Law 3 4-Case Mathematical 3D-to-2D Projection Matrix (Case A Dots / Case B SP:34 Range / Case C Profile / Case D Slash)!
    """
    n_vec = spec.n_vec
    policy = spec.visibility_policy or resolve_view_rebar_policy(spec.view_role)
    per_comp: dict[str, dict[str, Any]] = {}
    vis_summary: dict[str, list[str]] = {"primary_marks": [], "interface_marks": [], "suppressed_marks": []}

    def _bucket(cid: str) -> dict[str, Any]:
        return per_comp.setdefault(cid, {"dots": [], "polys": [], "ranges": [], "callouts": []})

    # Pre-filter bars by sub_tag & K-308 3-Tier Policy!
    by_cm_tier: dict[tuple[str, str, str], list[RebarBar3D]] = {}
    suppressed_seen: set[str] = set()
    for b in asm.bars:
        if spec.rebar_sub_tag_filter and b.component_id == "GIRDER" and b.sub_tag and b.sub_tag not in spec.rebar_sub_tag_filter:
            continue
        tier = policy.classify_bar(b.component_id, b.role, b.sub_tag) if policy else "PRIMARY"
        if tier == "SUPPRESSED":
            suppressed_seen.add(b.mark)
            continue
        by_cm_tier.setdefault((b.component_id, b.mark, tier), []).append(b)
    vis_summary["suppressed_marks"] = sorted(suppressed_seen)

    meta_by_mark = {gm.mark: gm for gm in asm.groups_meta}
    # Track 1 plain reference callout per INTERFACE component (never clutter with 5 interface bubbles!)
    interface_callout_emitted: set[str] = set()

    for (cid, mark, tier), grp_bars in by_cm_tier.items():
        rep0 = grp_bars[0]
        is_iface = (tier == "INTERFACE")
        b_dot_n = abs(_vdot(_vnorm(rep0.bar_axis), n_vec))
        a_dot_n = abs(_vdot(_vnorm(rep0.array_axis), n_vec))
        sub_lay = "REBAR_REF" if is_iface else _rebar_role_sublayer(rep0.role, rep0.is_stirrup)
        bkt = _bucket(cid)
        gm = meta_by_mark.get(mark)

        def _record_vis() -> None:
            key_l = "interface_marks" if is_iface else "primary_marks"
            if mark not in vis_summary[key_l]:
                vis_summary[key_l].append(mark)

        def _maybe_add_callout(u: float, v: float, cands: list[tuple[float, float]] | None, case_lbl: str, cnt: int) -> None:
            if is_iface:
                if cid in interface_callout_emitted:
                    return
                interface_callout_emitted.add(cid)
                ref_note = f"{cid} REBAR (REF. {cid} DRG)"
                bkt["callouts"].append({
                    "mark": f"REF_{cid}", "u": u, "v": v, "candidates": cands,
                    "desc": ref_note, "case": case_lbl, "count_in_view": cnt,
                    "component_id": cid, "is_interface_ref": True,
                })
            else:
                if spec.callout_marks_allow is not None and mark not in spec.callout_marks_allow:
                    return
                if gm:
                    desc_s = gm.label_short
                else:
                    sn = str(rep0.spacing_note or "").strip()
                    rl_s = str(rep0.role or "").strip()
                    if sn:
                        # Avoid duplicate "T12 T12@100 d1" or "T85 19T13 PT" prefixes!
                        toks = sn.split()
                        if len(toks) >= 2 and toks[-1].lower() == mark.lower():
                            sn = " ".join(toks[:-1])
                        has_prefix = (rep0.dia_mm >= 60) or any(sn.upper().startswith(px) for px in (f"T{rep0.dia_mm}", "2L-", "4L-", "6-", "4-", "2-", "8MM", "20T", "19T", "12T", "10T")) or "MM" in sn.upper()
                        desc_s = sn if has_prefix else f"T{rep0.dia_mm} {sn}"
                    else:
                        desc_s = rl_s or f"T{rep0.dia_mm}"
                bkt["callouts"].append({
                    "mark": mark, "u": u, "v": v, "candidates": cands,
                    "desc": desc_s, "case": case_lbl, "count_in_view": cnt,
                    "component_id": cid, "is_interface_ref": False,
                })

        # =====================================================================
        # CASE A: PIERCING BARS (|b · n| >= 0.70) -> ALL DOTS FULLY VISIBLE!
        # =====================================================================
        if b_dot_n >= 0.70:
            found_dots: list[dict[str, Any]] = []
            for b in grp_bars:
                proj = [spec.project_3d(p) for p in b.pts_3d]
                for i in range(len(proj) - 1):
                    u0, v0, s0 = proj[i]
                    u1, v1, s1 = proj[i + 1]
                    ds0 = s0 - spec.s_slice_plane
                    ds1 = s1 - spec.s_slice_plane
                    if ds0 * ds1 <= 0.0 and abs(s1 - s0) > 1e-4:
                        t = (spec.s_slice_plane - s0) / (s1 - s0)
                        if 0.0 <= t <= 1.0:
                            ui = u0 + t * (u1 - u0)
                            vi = v0 + t * (v1 - v0)
                            if spec.u_crop and not (spec.u_crop[0] <= ui <= spec.u_crop[1]):
                                continue
                            if spec.v_crop and not (spec.v_crop[0] <= vi <= spec.v_crop[1]):
                                continue
                            found_dots.append({"u": ui, "v": vi, "dia_mm": b.dia_mm, "mark": mark, "layer": sub_lay, "role": b.role})
                            break
            if found_dots:
                _record_vis()
                bkt["dots"].extend(found_dots)
                found_dots_sorted = sorted(found_dots, key=lambda d: (d["u"], d["v"]))
                anchor = found_dots_sorted[len(found_dots_sorted) // 2]
                _maybe_add_callout(anchor["u"], anchor["v"], [(d["u"], d["v"]) for d in found_dots], "A", len(found_dots))
            continue

        # Filter bars whose 3D centerline lies inside the active cut-depth slab [s_min, s_max]!
        in_slab: list[tuple[float, RebarBar3D, list[tuple[float, float, float]]]] = []
        for b in grp_bars:
            proj = [spec.project_3d(p) for p in b.pts_3d]
            s_bar = [p[2] for p in proj]
            s_mid = 0.5 * (min(s_bar) + max(s_bar))
            if spec.s_min <= s_mid <= spec.s_max:
                if spec.u_crop and (max(p[0] for p in proj) < spec.u_crop[0] or min(p[0] for p in proj) > spec.u_crop[1]):
                    continue
                if spec.v_crop and (max(p[1] for p in proj) < spec.v_crop[0] or min(p[1] for p in proj) > spec.v_crop[1]):
                    continue
                in_slab.append((abs(s_mid - spec.s_slice_plane), b, proj))
        if not in_slab:
            continue

        # =====================================================================
        # CASE B: IN-PLANE BAR + IN-PLANE ARRAY (|b·n| < 0.30 & |a·n| < 0.30)
        # -> SP:34 TWO-LINE RULE (PRIMARY ONLY! Interface bars never draw range arrows!)
        # =====================================================================
        if (not is_iface) and b_dot_n < 0.30 and a_dot_n < 0.30 and len(in_slab) >= 3:
            _record_vis()
            au = _vdot(_vnorm(rep0.array_axis), spec.u_vec)
            av = _vdot(_vnorm(rep0.array_axis), spec.v_vec)
            al = math.hypot(au, av)
            au, av = (au / al, av / al) if al > 1e-6 else (1.0, 0.0)

            scored = []
            for ds, b, proj in in_slab:
                mu = sum(p[0] for p in proj) / len(proj)
                mv = sum(p[1] for p in proj) / len(proj)
                scored.append((mu * au + mv * av, mu, mv, b, proj))
            scored.sort(key=lambda t: t[0])

            zones_list: list[list[Any]] = [[scored[0]]]
            for item in scored[1:]:
                if item[0] - zones_list[-1][-1][0] > 650.0:
                    zones_list.append([item])
                else:
                    zones_list[-1].append(item)

            for zi, z_items in enumerate(zones_list):
                rep_idx = len(z_items) // 2
                _, rep_u, rep_v, rep_b, rep_proj = z_items[rep_idx]
                pts_2d_list = _clip_polyline_2d([(p[0], p[1]) for p in rep_proj], spec.u_crop, spec.v_crop)
                if not pts_2d_list:
                    continue
                pts_2d = pts_2d_list[0]
                bkt["polys"].append({
                    "pts": pts_2d, "layer": sub_lay, "mark": mark,
                    "slash_ends": bool(rep_b.is_curtailed), "role": rep_b.role,
                })
                ov_r = spec.sp34_range_overrides.get(mark, {})
                frac = float(ov_r.get("bar_frac", 0.50))
                # Exact centerline interpolation along rep bar (0.00 mm precision for BOTH square and skewed bars!)
                bar_ln = ShpLine(pts_2d)
                if bar_ln.length > 1e-3:
                    cp = bar_ln.interpolate(frac, normalized=True)
                    p_cross_u, p_cross_v = float(cp.x), float(cp.y)
                else:
                    p_cross_u, p_cross_v = rep_u, rep_v

                a0, a1, a_rep = z_items[0][0], z_items[-1][0], z_items[rep_idx][0]
                p_start = (p_cross_u + (a0 - a_rep) * au, p_cross_v + (a0 - a_rep) * av)
                p_end = (p_cross_u + (a1 - a_rep) * au, p_cross_v + (a1 - a_rep) * av)
                bkt["ranges"].append({
                    "mark": mark, "p_start": p_start, "p_end": p_end, "p_cross": (p_cross_u, p_cross_v),
                    "desc": gm.label_short if gm else f"T{rep0.dia_mm} {rep0.spacing_note}",
                    "zone_idx": zi, "count_in_zone": len(z_items), "component_id": cid,
                })
                if zi == 0:
                    _maybe_add_callout(p_cross_u, p_cross_v, None, "B", len(in_slab))
            continue

        # =====================================================================
        # CASE C: IN-PLANE BAR + NORMAL-TO-SHEET ARRAY (OR INTERFACE PROFILE)
        # =====================================================================
        # Nearest-Station In-Plane Section Rule (`K-312`): in tapered cross-sections (e.g. Sec B-B),
        # keep ONLY the station closest to the cut plane so neighboring stirrups don't create triple ghost lines!
        if spec.suppress_3d_rebar_filter_in_section and "SECTION" in str(spec.view_type).upper() and len(in_slab) > 1:
            best_ds = min(ds for ds, _, _ in in_slab)
            if max(ds for ds, _, _ in in_slab) - best_ds > 25.0:
                in_slab = [(ds, b, proj) for ds, b, proj in in_slab if ds <= best_ds + 22.0]

        clusters: dict[tuple[int, int], tuple[float, RebarBar3D, list[tuple[float, float, float]]]] = {}
        for ds, b, proj in in_slab:
            cu = int(round((0.5 * (min(p[0] for p in proj) + max(p[0] for p in proj))) / 160.0))
            cv = int(round((0.5 * (min(p[1] for p in proj) + max(p[1] for p in proj))) / 160.0))
            ck = (cu, cv)
            if ck not in clusters or ds < clusters[ck][0]:
                clusters[ck] = (ds, b, proj)

        rep_anchor: tuple[float, float] | None = None
        cand_pts_c: list[tuple[float, float]] = []
        for _, b, proj in clusters.values():
            for pts_2d in _clip_polyline_2d([(p[0], p[1]) for p in proj], spec.u_crop, spec.v_crop):
                if len(pts_2d) >= 2:
                    bkt["polys"].append({
                        "pts": pts_2d, "layer": sub_lay, "mark": mark,
                        "slash_ends": (bool(b.is_curtailed) and not is_iface), "role": b.role,
                    })
                    for k_i in range(len(pts_2d)):
                        cand_pts_c.append(pts_2d[k_i])
                        if k_i + 1 < len(pts_2d):
                            p0, p1 = pts_2d[k_i], pts_2d[k_i + 1]
                            cand_pts_c.append((0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])))
                    if rep_anchor is None:
                        rep_anchor = pts_2d[len(pts_2d) // 2]
        if rep_anchor is not None:
            _record_vis()
            _maybe_add_callout(rep_anchor[0], rep_anchor[1], cand_pts_c, "C", len(in_slab))

    vis_summary["primary_marks"] = sorted(vis_summary["primary_marks"])
    vis_summary["interface_marks"] = sorted(vis_summary["interface_marks"])
    return per_comp, vis_summary


# -----------------------------------------------------------------------------
# LAW 5: 1D CALLOUT COLLISION PACKER & ZERO-CROSSING 4-ZONE LAYOUT
# -----------------------------------------------------------------------------

def _pack_1d_positions(vals: list[float], min_gap: float) -> list[float]:
    """Guarantees minimum separation `min_gap` along 1D edge while staying close to anchor coordinates!"""
    if len(vals) <= 1:
        return list(vals)
    indexed = sorted(enumerate(vals), key=lambda t: t[1])
    placed = [t[1] for t in indexed]
    # Forward push
    for i in range(1, len(placed)):
        if placed[i] - placed[i - 1] < min_gap:
            placed[i] = placed[i - 1] + min_gap
    # Center back around original mean
    orig_mean = sum(vals) / len(vals)
    new_mean = sum(placed) / len(placed)
    shift = orig_mean - new_mean
    placed = [p + shift for p in placed]
    out = [0.0] * len(vals)
    for (orig_i, _), pv in zip(indexed, placed):
        out[orig_i] = pv
    return out


def _pack_1d_intervals(
    anchors: list[float],
    left_extents: list[float],
    right_extents: list[float],
    pad: float,
) -> list[float]:
    """Width-aware 1D interval collision packer for TOP/BOTTOM callouts with arbitrary label lengths!"""
    n = len(anchors)
    if n <= 1:
        return list(anchors)
    indexed = sorted(range(n), key=lambda i: anchors[i])
    placed = [anchors[i] for i in indexed]
    for k in range(1, n):
        i_prev, i_curr = indexed[k - 1], indexed[k]
        req_sep = right_extents[i_prev] + left_extents[i_curr] + pad
        if placed[k] - placed[k - 1] < req_sep:
            placed[k] = placed[k - 1] + req_sep
    orig_mean = sum(anchors) / n
    new_mean = sum(placed) / n
    shift = orig_mean - new_mean
    out = [0.0] * n
    for idx_orig, pv in zip(indexed, placed):
        out[idx_orig] = pv + shift
    return out


def auto_choose_scale(span_mm: float, target_paper_mm: float = 340.0) -> float:
    """Chooses the tightest standard Indian bridge drawing scale so `span_mm` fits `target_paper_mm` cleanly."""
    std_scales = (5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 40.0, 50.0, 60.0, 75.0, 100.0, 125.0, 150.0, 200.0)
    raw = max(5.0, float(span_mm) / max(50.0, float(target_paper_mm)))
    for s in std_scales:
        if s >= raw - 1e-6:
            return s
    return std_scales[-1]


def _text_bbox_2d(
    tx: float, ty: float, txt: str, h_mod: float, ha: str, va: str, rot_deg: float
) -> tuple[float, float, float, float]:
    """Axis-aligned 2D bounding box `(x0, y0, x1, y1)` in model mm for a rendered text item."""
    tw = max(h_mod * 0.85, len(txt) * h_mod * 0.58)
    th = h_mod * 0.95
    if abs(rot_deg) > 45.0:
        # Rotated 90 deg CCW around anchor (`rotation_mode="anchor"`):
        # local +x -> global +y (up), local +y -> global -x (left)
        if ha == "left":
            y0, y1 = ty, ty + tw
        elif ha == "right":
            y0, y1 = ty - tw, ty
        else:
            y0, y1 = ty - 0.5 * tw, ty + 0.5 * tw
        if va == "bottom":
            x0, x1 = tx - th, tx
        elif va == "top":
            x0, x1 = tx, tx + th
        else:
            x0, x1 = tx - 0.5 * th, tx + 0.5 * th
        return (x0, y0, x1, y1)
    if ha == "left":
        x0, x1 = tx, tx + tw
    elif ha == "right":
        x0, x1 = tx - tw, tx
    else:
        x0, x1 = tx - 0.5 * tw, tx + 0.5 * tw
    if va == "bottom":
        y0, y1 = ty, ty + th
    elif va == "top":
        y0, y1 = ty - th, ty
    else:
        y0, y1 = ty - 0.5 * th, ty + 0.5 * th
    return (x0, y0, x1, y1)


def _audit_2d_text_collisions(
    render_texts: list[tuple[float, float, str, float, str, str, float]],
    render_circles: list[tuple[float, float, float, str]],
    tol_mm: float = 2.0,
) -> list[dict[str, Any]]:
    """Automated 2D Text-to-Text & Bubble-to-Text Bounding-Box Collision Gate (v4.0)."""
    boxes = [_text_bbox_2d(*t) for t in render_texts]
    collisions: list[dict[str, Any]] = []
    n = len(boxes)
    for i in range(n):
        ax0, ay0, ax1, ay1 = boxes[i]
        for j in range(i + 1, n):
            bx0, by0, bx1, by1 = boxes[j]
            ox = min(ax1, bx1) - max(ax0, bx0)
            oy = min(ay1, by1) - max(ay0, by0)
            if ox > tol_mm and oy > tol_mm:
                collisions.append({
                    "type": "text_text",
                    "a": render_texts[i][2],
                    "b": render_texts[j][2],
                    "overlap_mm": (round(ox, 1), round(oy, 1)),
                })
    for cb_item in render_circles:
        cx, cy, r, _ = cb_item[:4]
        hw = cb_item[4] if len(cb_item) > 4 else r
        bx0, by0, bx1, by1 = cx - hw, cy - r, cx + hw, cy + r
        for i, (tx, ty, txt, _h, _ha, _va, _rot) in enumerate(render_texts):
            # Ignore the mark label intentionally centered inside this exact bubble!
            if math.hypot(tx - cx, ty - cy) <= r * 0.55:
                continue
            ax0, ay0, ax1, ay1 = boxes[i]
            ox = min(ax1, bx1) - max(ax0, bx0)
            oy = min(ay1, by1) - max(ay0, by0)
            if ox > tol_mm and oy > tol_mm:
                collisions.append({
                    "type": "bubble_text",
                    "bubble_center": (round(cx, 1), round(cy, 1)),
                    "text": txt,
                    "overlap_mm": (round(ox, 1), round(oy, 1)),
                })
    return collisions


# -----------------------------------------------------------------------------
# NATIVE DXF + AUTOLISP + 300 DPI MONOCHROME WHITE-PLOT EXPORTER (LAWS 4 & 8)
# -----------------------------------------------------------------------------

# Pen color & lineweight specs per sublayer (Law 4: ZERO ACI 2, crisp white-plot contrast!)
_LAYER_STYLE_REBAR = {
    "CONC_CUT":     (7, 20, "Continuous"),
    "CONC_EDGE":    (8, 15, "Continuous"),
    "CONC_HIDDEN":  (8, 13, "DASHED"),
    "REBAR_MAIN":   (1, 35, "Continuous"),
    "REBAR_STIR":   (140, 30, "Continuous"),
    "REBAR_SEC":    (94, 30, "Continuous"),
    "REBAR_REF":    (9, 15, "DASHED"),       # K-308 Tier-2 Interface Anchorage (muted reference, NEVER competes w/ Primary!)
    "ANNO":         (7, 13, "Continuous"),
    "DIM":          (150, 13, "Continuous"),
}

_LAYER_STYLE_GA = {
    "CONC_CUT":     (7, 40, "Continuous"),
    "CONC_EDGE":    (8, 20, "Continuous"),
    "CONC_HIDDEN":  (8, 15, "DASHED"),
    "REBAR_MAIN":   (1, 35, "Continuous"),
    "REBAR_STIR":   (140, 30, "Continuous"),
    "REBAR_SEC":    (94, 30, "Continuous"),
    "REBAR_REF":    (9, 15, "DASHED"),
    "ANNO":         (7, 13, "Continuous"),
    "DIM":          (150, 13, "Continuous"),
}

# Monochrome high-contrast white-plot ink map for PDF/PNG rendering
_INK_COLOR = {
    "CONC_CUT":     ("#0f172a", 1.15, "-"),
    "CONC_EDGE":    ("#475569", 0.75, "-"),
    "CONC_HIDDEN":  ("#64748b", 0.65, (0, (4, 3))),
    "REBAR_MAIN":   ("#991b1b", 1.65, "-"),
    "REBAR_STIR":   ("#0f766e", 1.25, "-"),
    "REBAR_SEC":    ("#166534", 1.25, "-"),
    "REBAR_REF":    ("#94a3b8", 0.80, (0, (3, 2))),   # K-308 Tier-2 Interface Ref (crisp light slate dashed!)
    "ANNO":         ("#111827", 0.70, "-"),
    "DIM":          ("#1d4ed8", 0.65, "-"),
    "TITLE":        ("#0f172a", 1.10, "-"),
    "CENTER":       ("#0369a1", 0.65, (0, (8, 3, 2, 3))),
}


def _sublayer_key(layer_name: str) -> str:
    if "__" in layer_name:
        return layer_name.split("__", 1)[1]
    return layer_name


def _ensure_layer(doc: ezdxf.document.Drawing, name: str, is_ga: bool) -> None:
    if name in doc.layers:
        return
    sk = _sublayer_key(name)
    styles = _LAYER_STYLE_GA if is_ga else _LAYER_STYLE_REBAR
    col, lw, lt = styles.get(sk, (7, 18, "Continuous"))
    if sk == "CENTER":
        col, lw, lt = (140, 13, "CENTER")
    elif sk == "TITLE":
        col, lw, lt = (7, 25, "Continuous")
    doc.layers.add(name, color=col, lineweight=lw, linetype=lt)


def _add_lwpoly(target, pts: list[tuple[float, float]], layer: str, *, closed: bool = False, width: float = 0.0) -> None:
    if len(pts) < 2:
        return
    pl = target.add_lwpolyline(pts, close=closed, dxfattribs={"layer": layer})
    if width > 0.0:
        pl.dxf.const_width = width


def _add_filled_dot(target, u: float, v: float, r: float, layer: str) -> None:
    """Native filled rebar dot using a 2-arc closed LWPOLYLINE with `const_width = r` (100% LWPOLYLINE, 0 loose LINEs!)."""
    half_r = max(2.0, 0.5 * r)
    pts = [(u - half_r, v, 0.0, 0.0, 1.0), (u + half_r, v, 0.0, 0.0, 1.0)]
    pl = target.add_lwpolyline(pts, format="xyseb", close=True, dxfattribs={"layer": layer})
    pl.dxf.const_width = r


def _add_arrow_triangle(target, tip: tuple[float, float], dir_unit: tuple[float, float], length: float, half_w: float, layer: str) -> None:
    """Crisp closed arrowhead triangle (`LWPOLYLINE` + `SOLID` fill)."""
    bx = tip[0] - dir_unit[0] * length
    by = tip[1] - dir_unit[1] * length
    px, py = -dir_unit[1] * half_w, dir_unit[0] * half_w
    p1 = (bx + px, by + py)
    p2 = (bx - px, by - py)
    target.add_solid([tip, p1, p2, p2], dxfattribs={"layer": layer})


def _add_circle_bubble(target, cx: float, cy: float, r: float, mark: str, h_txt: float, layer: str, half_w_override: float | None = None) -> None:
    hw = max(r, half_w_override if half_w_override is not None else r)
    if hw <= r * 1.05:
        target.add_circle((cx, cy), r, dxfattribs={"layer": layer})
    else:
        # Clean rounded stadium pill capsule in LWPOLYLINE for 4+ char marks (Cable-1, CB_loop, SP20)!
        pts_cap = [
            (cx - hw + r, cy - r, 0.0, 0.0, -1.0),
            (cx - hw + r, cy + r, 0.0, 0.0, 0.0),
            (cx + hw - r, cy + r, 0.0, 0.0, -1.0),
            (cx + hw - r, cy - r, 0.0, 0.0, 0.0),
        ]
        target.add_lwpolyline(pts_cap, format="xyseb", close=True, dxfattribs={"layer": layer})
    t = target.add_text(mark, dxfattribs={"layer": layer, "height": h_txt, "style": "AAKLAN_TXT"})
    t.set_placement((cx, cy), align=TextEntityAlignment.MIDDLE_CENTER)


def _lsp_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def extract_2d_view(
    asm: BridgeAssembly3D,
    spec: CutPlaneSpec,
    out_dir: Path,
    stem: str | None = None,
    *,
    dpi: int = 300,
) -> dict[str, Any]:
    """Master 3D-to-2D Extraction Pipeline:
      1. Filters `BridgeAssembly3D` cleanly by `include_components` / `exclude_components` (ZERO leaks!)
      2. Extracts concrete per solid & rebars per component via Laws 1–3
      3. Packs Zone-1 callouts (1D collision solver), Zone-2 associative 1:1mm `DIMENSION`s, Zone-3 titles
      4. Writes native `1:1 mm` Pure ModelSpace `.DXF` with BOTH Component-Prefixed Layers AND Named Blocks (`<VIEW_ID>__<COMP>`)
      5. Writes matching `.LSP` + `300 DPI _WHITE.pdf` & `_WHITE.png` + runs full automated QA audit!
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = stem or spec.view_id
    is_ga = spec.view_type.startswith("GA_")

    # Step 1: Filter 3D model strictly by component ownership (K-307)
    filt_asm = asm.filtered(
        include_components=spec.include_components,
        exclude_components=spec.exclude_components,
    )

    # Step 2: Extract concrete geometry grouped strictly by `component_id`
    conc_by_comp: dict[str, dict[str, list[list[tuple[float, float]]]]] = {}
    for sol in filt_asm.solids:
        res_c = _extract_concrete_for_solid(sol, spec)
        if any(res_c.values()):
            bkt = conc_by_comp.setdefault(sol.component_id, {"cut": [], "edge": [], "hidden": []})
            bkt["cut"].extend(res_c["cut"])
            bkt["edge"].extend(res_c["edge"])
            bkt["hidden"].extend(res_c["hidden"])

    # Step 3: Extract 3D rebars grouped strictly by `component_id` via K-308 3-Tier Policy + Law 3 4-Case Classifier!
    if is_ga:
        reb_by_comp, vis_summary = {}, {"primary_marks": [], "interface_marks": [], "suppressed_marks": []}
    else:
        reb_by_comp, vis_summary = _classify_and_extract_rebars(filt_asm, spec)

    # Collect all active component IDs in this view
    active_comps = sorted(set(conc_by_comp.keys()) | set(reb_by_comp.keys()))

    # Compute exact 2D concrete/rebar bounding box for Auto-Scale & 4-Zone Annotation Corridors (Law 5!)
    all_u: list[float] = []
    all_v: list[float] = []
    for cdata in conc_by_comp.values():
        for lst in cdata.values():
            for pl in lst:
                for u, v in pl:
                    all_u.append(u)
                    all_v.append(v)
    for rdata in reb_by_comp.values():
        for pl in rdata["polys"]:
            for u, v in pl["pts"]:
                all_u.append(u)
                all_v.append(v)
        for dt in rdata["dots"]:
            all_u.append(dt["u"])
            all_v.append(dt["v"])
    if not all_u:
        raise ValueError(f"View {spec.view_id} produced empty geometry — check CutPlaneSpec!")
    u_min, u_max = min(all_u), max(all_u)
    v_min, v_max = min(all_v), max(all_v)

    sc = float(spec.scale) if float(spec.scale) > 0.0 else auto_choose_scale(max(u_max - u_min, v_max - v_min))
    p2m = lambda mm_paper: mm_paper * sc   # paper mm -> 1:1 mm model units!

    # Step 4: Initialize Native AutoCAD R2018 1:1 mm ModelSpace DXF
    doc = ezdxf.new("R2018", setup=True)
    doc.units = dxf_units.MM
    doc.header["$INSUNITS"] = 4
    doc.header["$LWDISPLAY"] = 0
    if "AAKLAN_TXT" not in doc.styles:
        doc.styles.add("AAKLAN_TXT", font="txt.shx")
    # Configure crisp associative DIMSTYLE scaled to `spec.scale`
    dimst = doc.dimstyles.new("AAKLAN_DIM")
    dimst.dxf.dimscale = sc
    dimst.dxf.dimtxt = 2.4
    dimst.dxf.dimasz = 2.2
    dimst.dxf.dimtsz = 0.0       # Sleek closed filled arrows!
    dimst.dxf.dimexo = 1.5
    dimst.dxf.dimexe = 1.8
    dimst.dxf.dimgap = 0.9
    dimst.dxf.dimtad = 1
    dimst.dxf.dimtih = 0
    dimst.dxf.dimtoh = 0
    dimst.dxf.dimdec = 0
    dimst.dxf.dimclrd = 150
    dimst.dxf.dimclre = 150
    dimst.dxf.dimclrt = 150
    dimst.dxf.dimtxsty = "AAKLAN_TXT"

    msp = doc.modelspace()
    _ensure_layer(doc, "VIEW__DIM", is_ga)
    _ensure_layer(doc, "VIEW__TITLE", is_ga)
    _ensure_layer(doc, "VIEW__CENTER", is_ga)

    # Also build parallel AutoLISP commands list & render collector (exact 1:1 parity!)
    lsp_lines: list[str] = [
        f";; Aaklan Bridge CIM v4.0 — Pure 1:1 mm ModelSpace 2D View: {spec.view_id}",
        f";; Component-Prefixed Layers + Named Component Blocks (K-307 Clean Removability!)",
        f"(defun c:DRAW_{spec.view_id.upper()} ( / old_os)",
        '  (setq old_os (getvar "OSMODE")) (setvar "OSMODE" 0) (setvar "LWDISPLAY" 0)',
    ]
    render_lines: list[tuple[list[tuple[float, float]], str]] = []
    render_dots: list[tuple[float, float, float, str]] = []
    render_tris: list[tuple[list[tuple[float, float]], str]] = []
    render_circles: list[tuple[float, float, float, str]] = []
    render_texts: list[tuple[float, float, str, float, str, str, float]] = []   # (u, v, txt, h_model, ha, va, rot_deg)

    # Step 5: Plan Zero-Crossing Zone-1 Callout Slots across TOP/BOTTOM/LEFT/RIGHT corridors (Law 5!)
    all_callouts: list[dict[str, Any]] = []
    for cid in active_comps:
        if cid in reb_by_comp:
            all_callouts.extend(reb_by_comp[cid]["callouts"])

    # Assign each callout to nearest/overridden outer corridor edge
    edge_buckets: dict[str, list[dict[str, Any]]] = {"TOP": [], "BOTTOM": [], "LEFT": [], "RIGHT": []}
    for co in all_callouts:
        ov = spec.callout_overrides.get(co["mark"], {})
        if "edge" in ov:
            edge = ov["edge"].upper()
        else:
            d_top = abs(v_max - co["v"])
            d_bot = abs(co["v"] - v_min)
            d_lft = abs(co["u"] - u_min)
            d_rgt = abs(u_max - co["u"])
            # Prefer TOP/BOTTOM for wide views, LEFT/RIGHT for tall narrow views
            if (u_max - u_min) > 1.4 * (v_max - v_min):
                edge = "TOP" if d_top <= d_bot else "BOTTOM"
            else:
                edge = "RIGHT" if d_rgt <= d_lft else "LEFT"
        co["_edge"] = edge
        co["_ov"] = ov
        edge_buckets[edge].append(co)

    # Pack 1D coordinates along each edge with guaranteed zero-collision spacing + NEAREST-ANCHOR SNAP!
    z1_off = p2m(11.5 if spec.show_section_cut_lines else 10.0)
    min_pitch_v = p2m(8.8)    # Vertical stacked label row pitch
    r_bub_plan = p2m(2.5)
    h_bub_plan = p2m(1.85)
    h_desc_plan = p2m(1.90)
    du_span = max(1.0, u_max - u_min)
    dv_span = max(1.0, v_max - v_min)

    def _bubble_hw(mk: str, r_b: float, h_b: float) -> float:
        return r_b if len(mk) <= 3 else max(r_b, 0.56 * len(mk) * h_b * 0.74 + p2m(1.9))

    def _resolve_u(c: dict[str, Any], default_u: float) -> float:
        ov = c["_ov"]
        if "elbow_u" in ov:
            return float(ov["elbow_u"])
        if "elbow_u_frac" in ov:
            return u_min + float(ov["elbow_u_frac"]) * du_span
        if "elbow_u_offset_paper" in ov:
            off_p = float(ov["elbow_u_offset_paper"])
            return (u_max + p2m(off_p)) if off_p >= 0.0 else (u_min + p2m(off_p))
        return default_u

    def _resolve_v(c: dict[str, Any], default_v: float) -> float:
        ov = c["_ov"]
        if "elbow_v" in ov:
            return float(ov["elbow_v"])
        if "elbow_v_frac" in ov:
            return v_min + float(ov["elbow_v_frac"]) * dv_span
        if "elbow_v_offset_paper" in ov:
            off_p = float(ov["elbow_v_offset_paper"])
            return (v_max + p2m(off_p)) if off_p >= 0.0 else (v_min + p2m(off_p))
        return default_v

    for edge, lst in edge_buckets.items():
        if not lst:
            continue
        if edge in ("TOP", "BOTTOM"):
            by_tier: dict[int, list[dict[str, Any]]] = {}
            for c in lst:
                by_tier.setdefault(int(c["_ov"].get("tier", 0)), []).append(c)
            base_v = (v_max + z1_off) if edge == "TOP" else (v_min - z1_off)
            sign = +1.0 if edge == "TOP" else -1.0
            for tier, t_lst in by_tier.items():
                raw_us: list[float] = []
                l_exts: list[float] = []
                r_exts: list[float] = []
                sides: list[str] = []
                for c in t_lst:
                    side = str(c["_ov"].get("side", "right"))
                    sides.append(side)
                    def_u = c["u"]
                    # Mandatory 45-deg inclined dog-leg offset for SP:34 Case B crossing dots so leader never rides on bar!
                    if c.get("case") == "B" and "elbow_u" not in c["_ov"] and "elbow_u_frac" not in c["_ov"]:
                        def_u = c["u"] + (p2m(5.8) if side == "right" else -p2m(5.8))
                    raw_us.append(_resolve_u(c, def_u))
                    bub_hw = _bubble_hw(c["mark"], r_bub_plan, h_bub_plan)
                    if c.get("is_interface_ref"):
                        w_tot = p2m(5.0) + max(h_desc_plan, len(c["desc"]) * h_desc_plan * 0.62)
                    else:
                        w_tot = p2m(4.0) + 2.0 * bub_hw + p2m(1.8) + max(h_desc_plan, len(c["desc"]) * h_desc_plan * 0.64)
                    if side == "right":
                        l_exts.append(p2m(1.5))
                        r_exts.append(w_tot)
                    else:
                        l_exts.append(w_tot)
                        r_exts.append(p2m(1.5))
                packed_us = _pack_1d_intervals(raw_us, l_exts, r_exts, pad=p2m(4.2))
                for c, pu, side in zip(t_lst, packed_us, sides):
                    c["_eu"] = pu
                    c["_ev"] = _resolve_v(c, base_v + sign * tier * p2m(8.5))
                    c["_side"] = side
        else:
            v_mid_c = 0.5 * (v_min + v_max)
            raw_vs = []
            for c in lst:
                def_v = c["v"]
                if c.get("case") == "B" and "elbow_v" not in c["_ov"] and "elbow_v_frac" not in c["_ov"]:
                    def_v = c["v"] + (p2m(5.0) if c["v"] >= v_mid_c else -p2m(5.0))
                raw_vs.append(_resolve_v(c, def_v))
            packed_vs = _pack_1d_positions(raw_vs, min_pitch_v)
            base_u = (u_max + z1_off) if edge == "RIGHT" else (u_min - z1_off)
            for c, pv in zip(lst, packed_vs):
                c["_eu"] = _resolve_u(c, base_u)
                c["_ev"] = pv
                c["_side"] = "right" if edge == "RIGHT" else "left"

        # Nearest-Anchor Snap: snap every Case-A / Case-C callout leader to the closest actual bar/dot to its elbow!
        for c in lst:
            cands = c.get("candidates")
            if cands and c.get("case") != "B":
                eu, ev = c["_eu"], c["_ev"]
                best = min(cands, key=lambda pt: (pt[0] - eu) ** 2 + (pt[1] - ev) ** 2)
                c["u"], c["v"] = best[0], best[1]

    # Step 6: Build ONE Dedicated AutoCAD Named Block `<VIEW_ID>__<COMP>` per Component! (K-307!)
    comp_stats: dict[str, dict[str, int]] = {}
    for cid in active_comps:
        blk_name = f"{spec.view_id}__{cid}"
        blk = doc.blocks.new(name=blk_name)
        for sk in ("CONC_CUT", "CONC_EDGE", "CONC_HIDDEN", "REBAR_MAIN", "REBAR_STIR", "REBAR_SEC", "REBAR_REF", "ANNO", "DIM"):
            lname = f"{cid}__{sk}"
            _ensure_layer(doc, lname, is_ga)
            lsp_lines.append(f'  (command "_.-LAYER" "_M" "{lname}" "")')

        n_conc_pl, n_reb_pl, n_dots, n_ranges, n_callouts = 0, 0, 0, 0, 0
        # Start AutoLISP block capture list
        lsp_lines.append(f'  ;; --- Component Block: {blk_name} ---')

        # 6A. Concrete Polylines owned by `cid`
        if cid in conc_by_comp:
            for ctype, sk in (("hidden", "CONC_HIDDEN"), ("edge", "CONC_EDGE"), ("cut", "CONC_CUT")):
                lname = f"{cid}__{sk}"
                for pl in conc_by_comp[cid][ctype]:
                    _add_lwpoly(blk, pl, lname, closed=False)
                    render_lines.append((pl, sk))
                    n_conc_pl += 1
                    pts_str = " ".join(f'"{u:.1f},{v:.1f}"' for u, v in pl)
                    lsp_lines.append(f'  (setvar "CLAYER" "{lname}") (command "_.PLINE" {pts_str} "")')

        # 6B. Rebar Polylines, Tangential Dots, SP:34 Range Arrows & Callouts owned by `cid`
        if cid in reb_by_comp:
            rdata = reb_by_comp[cid]
            for rp in rdata["polys"]:
                sk = rp["layer"]
                lname = f"{cid}__{sk}"
                pts = rp["pts"]
                _add_lwpoly(blk, pts, lname, closed=False)
                render_lines.append((pts, sk))
                n_reb_pl += 1
                pts_str = " ".join(f'"{u:.1f},{v:.1f}"' for u, v in pts)
                lsp_lines.append(f'  (setvar "CLAYER" "{lname}") (command "_.PLINE" {pts_str} "")')
                # Law 3 Case D: 45° End Slash Ticks for Curtailed Bars!
                if rp.get("slash_ends") and len(pts) >= 2:
                    sl_r = p2m(1.8)
                    for end_pt in (pts[0], pts[-1]):
                        tick = [(end_pt[0] - sl_r, end_pt[1] - sl_r), (end_pt[0] + sl_r, end_pt[1] + sl_r)]
                        _add_lwpoly(blk, tick, lname, closed=False)
                        render_lines.append((tick, sk))

            for dt in rdata["dots"]:
                sk = dt["layer"]
                lname = f"{cid}__{sk}"
                r_dot = max(p2m(0.45), 0.52 * dt["dia_mm"])
                _add_filled_dot(blk, dt["u"], dt["v"], r_dot, lname)
                render_dots.append((dt["u"], dt["v"], r_dot, sk))
                n_dots += 1

            # SP:34 Two-Line Range Arrows (`|<———●———>|`) — Law 3 Case B!
            anno_l = f"{cid}__ANNO"
            arr_len = p2m(2.4)
            arr_hw = p2m(0.70)
            tick_hl = p2m(2.0)
            dot_r = p2m(0.85)
            for rng in rdata["ranges"]:
                ps, pe, pc = rng["p_start"], rng["p_end"], rng["p_cross"]
                du, dv = pe[0] - ps[0], pe[1] - ps[1]
                rl = math.hypot(du, dv)
                if rl < 10.0:
                    continue
                ux, uy = du / rl, dv / rl
                px, py = -uy, ux
                # Main thin range line
                _add_lwpoly(blk, [ps, pe], anno_l)
                render_lines.append(([ps, pe], "ANNO"))
                # Mandatory Perpendicular Ending Limit Ticks (`|`) at BOTH ends!
                t1 = [(ps[0] - px * tick_hl, ps[1] - py * tick_hl), (ps[0] + px * tick_hl, ps[1] + py * tick_hl)]
                t2 = [(pe[0] - px * tick_hl, pe[1] - py * tick_hl), (pe[0] + px * tick_hl, pe[1] + py * tick_hl)]
                _add_lwpoly(blk, t1, anno_l)
                _add_lwpoly(blk, t2, anno_l)
                render_lines.append((t1, "ANNO"))
                render_lines.append((t2, "ANNO"))
                # Closed arrowheads pointing outward to both perpendicular limit lines!
                _add_arrow_triangle(blk, ps, (-ux, -uy), arr_len, arr_hw, anno_l)
                _add_arrow_triangle(blk, pe, (ux, uy), arr_len, arr_hw, anno_l)
                render_tris.append(([ps, (ps[0] + ux * arr_len + px * arr_hw, ps[1] + uy * arr_len + py * arr_hw), (ps[0] + ux * arr_len - px * arr_hw, ps[1] + uy * arr_len - py * arr_hw)], "ANNO"))
                render_tris.append(([pe, (pe[0] - ux * arr_len + px * arr_hw, pe[1] - uy * arr_len + py * arr_hw), (pe[0] - ux * arr_len - px * arr_hw, pe[1] - uy * arr_len - py * arr_hw)], "ANNO"))
                # Exact Crossing Dot Circle `●` where range line crosses Representative Bar!
                _add_filled_dot(blk, pc[0], pc[1], dot_r, anno_l)
                render_dots.append((pc[0], pc[1], dot_r, "ANNO"))
                n_ranges += 1

            # Zone-1 Callout Bubbles + Narrow-Arrow Leaders!
            r_bub = p2m(2.5)
            h_bub = p2m(1.85)
            h_desc = p2m(1.90)
            for co in rdata["callouts"]:
                au, av = co["u"], co["v"]
                eu, ev = co["_eu"], co["_ev"]
                side = co["_side"]
                sgn = +1.0 if side == "right" else -1.0
                bub_hw = _bubble_hw(co["mark"], r_bub, h_bub)
                # Leader line from exact bar/dot to elbow -> capsule/bubble center
                bub_u = eu + sgn * (p2m(4.0) + bub_hw)
                ldr_pts = [(au, av), (eu, ev), (eu + sgn * p2m(4.0), ev)]
                _add_lwpoly(blk, ldr_pts, anno_l)
                render_lines.append((ldr_pts, "ANNO"))
                # Narrow arrowhead at exact target `(au, av)`
                lu, lv = au - eu, av - ev
                ll = math.hypot(lu, lv)
                if ll > 1.0:
                    ux, uy = lu / ll, lv / ll
                    px, py = -uy, ux
                    al_c, hw_c = p2m(2.1), p2m(0.55)
                    _add_arrow_triangle(blk, (au, av), (ux, uy), al_c, hw_c, anno_l)
                    render_tris.append(([(au, av), (au - ux * al_c + px * hw_c, av - uy * al_c + py * hw_c), (au - ux * al_c - px * hw_c, av - uy * al_c - py * hw_c)], "ANNO"))
                if co.get("is_interface_ref"):
                    # K-308 Tier-2 Interface Anchorage: PLAIN REFERENCE TEXT ONLY (NO circular BBS mark bubble!)
                    txt_u = eu + sgn * p2m(5.0)
                    t_ent = blk.add_text(co["desc"], dxfattribs={"layer": anno_l, "height": h_desc * 0.90, "style": "AAKLAN_TXT"})
                    t_ent.set_placement((txt_u, ev), align=TextEntityAlignment.MIDDLE_LEFT if sgn > 0 else TextEntityAlignment.MIDDLE_RIGHT)
                    render_texts.append((txt_u, ev, co["desc"], h_desc * 0.90, "left" if sgn > 0 else "right", "center", 0.0))
                else:
                    # Tier-1 Primary Owned: Circular or pill BBS mark bubble + description!
                    _add_circle_bubble(blk, bub_u, ev, r_bub, co["mark"], h_bub, anno_l, half_w_override=bub_hw)
                    render_circles.append((bub_u, ev, r_bub, "ANNO", bub_hw))
                    render_texts.append((bub_u, ev, co["mark"], h_bub, "center", "center", 0.0))
                    txt_u = bub_u + sgn * (bub_hw + p2m(1.6))
                    t_ent = blk.add_text(co["desc"], dxfattribs={"layer": anno_l, "height": h_desc, "style": "AAKLAN_TXT"})
                    t_ent.set_placement((txt_u, ev), align=TextEntityAlignment.MIDDLE_LEFT if sgn > 0 else TextEntityAlignment.MIDDLE_RIGHT)
                    render_texts.append((txt_u, ev, co["desc"], h_desc, "left" if sgn > 0 else "right", "center", 0.0))
                n_callouts += 1

        # Insert Component Block at exact 1:1 mm `(0, 0)` in ModelSpace!
        msp.add_blockref(blk_name, (0.0, 0.0), dxfattribs={"layer": f"{cid}__ANNO"})
        comp_stats[cid] = {
            "block_name": blk_name,
            "concrete_polylines": n_conc_pl,
            "rebar_polylines": n_reb_pl,
            "rebar_dots": n_dots,
            "sp34_ranges": n_ranges,
            "callouts": n_callouts,
        }

    # Step 7: Zone-2 Live Associative 1:1 mm AutoCAD Dimensions (`<>`) + Geometry Auto-Dims (`K-312`) + Section Cut Arrows + Zone-3 Title!
    eff_dims_h = list(spec.dim_specs_h)
    eff_dims_v = list(spec.dim_specs_v)
    if spec.auto_dims_from_cut and not eff_dims_h and not eff_dims_v:
        cu_vals = [u for cdata in conc_by_comp.values() for lst in cdata.values() for pl in lst for u, _ in pl]
        cv_vals = [v for cdata in conc_by_comp.values() for lst in cdata.values() for pl in lst for _, v in pl]
        if cu_vals and cv_vals:
            cu0, cu1 = min(cu_vals), max(cu_vals)
            cv0, cv1 = min(cv_vals), max(cv_vals)
            # Place overall H-dim safely clear of TOP/BOTTOM callouts, and overall V-dim safely clear of LEFT/RIGHT callouts!
            v_dim_top = v_max + p2m(6.0)
            if edge_buckets["TOP"]:
                v_dim_top = max(float(c["_ev"]) for c in edge_buckets["TOP"]) + p2m(6.5)
            u_dim_lft = u_min - p2m(6.0)
            if edge_buckets["LEFT"]:
                u_dim_lft = min(float(c["_eu"]) for c in edge_buckets["LEFT"]) - p2m(38.0)
            if cu1 - cu0 >= 10.0:
                eff_dims_h.append({"u1": cu0, "u2": cu1, "v_dim": v_dim_top, "v_ext": cv1})
            if cv1 - cv0 >= 10.0:
                eff_dims_v.append({"v1": cv0, "v2": cv1, "u_dim": u_dim_lft, "u_ext": cu0})

    for d in eff_dims_h:
        # Skip component-owned dim if that component was excluded!
        d_owner = str(d.get("component_id", "")).upper()
        if d_owner and d_owner not in active_comps:
            continue
        d_lay = f"{d_owner}__DIM" if d_owner else "VIEW__DIM"
        _ensure_layer(doc, d_lay, is_ga)
        x1, x2, y_dim, y_ext = float(d["u1"]), float(d["u2"]), float(d["v_dim"]), float(d["v_ext"])
        suf = str(d.get("suffix", ""))
        ov_txt = f"<>{suf}" if suf else "<>"
        dim = msp.add_linear_dim(
            base=(0.5 * (x1 + x2), y_dim), p1=(x1, y_ext), p2=(x2, y_ext),
            dimstyle="AAKLAN_DIM", override={"dimpost": ov_txt} if suf else None,
            dxfattribs={"layer": d_lay},
        )
        dim.render()
        # Add to PDF/PNG renderer
        sgn = +1.0 if y_dim >= y_ext else -1.0
        render_lines.append(([(x1, y_ext + sgn * p2m(1.5)), (x1, y_dim + sgn * p2m(1.8))], "DIM"))
        render_lines.append(([(x2, y_ext + sgn * p2m(1.5)), (x2, y_dim + sgn * p2m(1.8))], "DIM"))
        render_lines.append(([(x1, y_dim), (x2, y_dim)], "DIM"))
        al_d, hw_d = p2m(2.0), p2m(0.55)
        render_tris.append(([(x1, y_dim), (x1 + al_d, y_dim + hw_d), (x1 + al_d, y_dim - hw_d)], "DIM"))
        render_tris.append(([(x2, y_dim), (x2 - al_d, y_dim + hw_d), (x2 - al_d, y_dim - hw_d)], "DIM"))
        val_lbl = f"{int(round(abs(x2 - x1)))}{suf}"
        render_texts.append((0.5 * (x1 + x2), y_dim + p2m(1.2), val_lbl, p2m(2.2), "center", "bottom", 0.0))
        lsp_lines.append(f'  (setvar "CLAYER" "{d_lay}") (command "_.DIMLINEAR" "{x1:.1f},{y_ext:.1f}" "{x2:.1f},{y_ext:.1f}" "{0.5*(x1+x2):.1f},{y_dim:.1f}")')

    for d in eff_dims_v:
        d_owner = str(d.get("component_id", "")).upper()
        if d_owner and d_owner not in active_comps:
            continue
        d_lay = f"{d_owner}__DIM" if d_owner else "VIEW__DIM"
        _ensure_layer(doc, d_lay, is_ga)
        y1, y2, x_dim, x_ext = float(d["v1"]), float(d["v2"]), float(d["u_dim"]), float(d["u_ext"])
        suf = str(d.get("suffix", ""))
        dim = msp.add_linear_dim(
            base=(x_dim, 0.5 * (y1 + y2)), p1=(x_ext, y1), p2=(x_ext, y2), angle=90.0,
            dimstyle="AAKLAN_DIM", override={"dimpost": f"<>{suf}"} if suf else None,
            dxfattribs={"layer": d_lay},
        )
        dim.render()
        sgn = +1.0 if x_dim >= x_ext else -1.0
        render_lines.append(([(x_ext + sgn * p2m(1.5), y1), (x_dim + sgn * p2m(1.8), y1)], "DIM"))
        render_lines.append(([(x_ext + sgn * p2m(1.5), y2), (x_dim + sgn * p2m(1.8), y2)], "DIM"))
        render_lines.append(([(x_dim, y1), (x_dim, y2)], "DIM"))
        al_d, hw_d = p2m(2.0), p2m(0.55)
        render_tris.append(([(x_dim, y1), (x_dim - hw_d, y1 + al_d), (x_dim + hw_d, y1 + al_d)], "DIM"))
        render_tris.append(([(x_dim, y2), (x_dim - hw_d, y2 - al_d), (x_dim + hw_d, y2 - al_d)], "DIM"))
        val_lbl = f"{int(round(abs(y2 - y1)))}{suf}"
        # ISO standard vertical dimension text rotated 90 deg CCW, centered along dim line and offset left (ZERO parallel chain clash!)
        render_texts.append((x_dim - p2m(1.2), 0.5 * (y1 + y2), val_lbl, p2m(2.2), "center", "bottom", 90.0))
        lsp_lines.append(f'  (setvar "CLAYER" "{d_lay}") (command "_.DIMLINEAR" "{x_ext:.1f},{y1:.1f}" "{x_ext:.1f},{y2:.1f}" "{x_dim:.1f},{0.5*(y1+y2):.1f}")')

    # Optional Section Cut Lines (`A-A`, `B-B`) on Elevation/Plan views
    for sc_ln in spec.show_section_cut_lines:
        cu = float(sc_ln["u"])
        lbl = str(sc_ln["label"])
        c_pts = [(cu, v_min - p2m(4.2)), (cu, v_max + p2m(4.2))]
        _add_lwpoly(msp, c_pts, "VIEW__CENTER")
        render_lines.append((c_pts, "CENTER"))
        for zv in (v_max + p2m(5.8), v_min - p2m(5.8)):
            t_sc = msp.add_text(lbl, dxfattribs={"layer": "VIEW__TITLE", "height": p2m(2.6), "style": "AAKLAN_TXT"})
            t_sc.set_placement((cu, zv), align=TextEntityAlignment.MIDDLE_CENTER)
            render_texts.append((cu, zv, lbl, p2m(2.6), "center", "center", 0.0))

    # Zone-3 Clean View Title & Subtitle automatically positioned safely BELOW ALL callouts & dimensions!
    v_lowest = v_min - p2m(10.0)
    for d in eff_dims_h:
        d_owner = str(d.get("component_id", "")).upper()
        if not d_owner or d_owner in active_comps:
            v_lowest = min(v_lowest, float(d["v_dim"]))
    for edge_nm in ("BOTTOM", "LEFT", "RIGHT"):
        for c in edge_buckets.get(edge_nm, []):
            v_lowest = min(v_lowest, float(c["_ev"]) - p2m(6.0))
    v_title_y = v_lowest - p2m(10.0)
    u_mid = 0.5 * (u_min + u_max)
    t_main = msp.add_text(spec.title, dxfattribs={"layer": "VIEW__TITLE", "height": p2m(3.4), "style": "AAKLAN_TXT"})
    t_main.set_placement((u_mid, v_title_y), align=TextEntityAlignment.TOP_CENTER)
    render_texts.append((u_mid, v_title_y, spec.title, p2m(3.4), "center", "top", 0.0))
    sub_txt = spec.subtitle or f"PURE 1:1 mm MODELSPACE VIEW | SCALE 1:{int(sc)} | COMPONENTS: {', '.join(active_comps)}"
    t_sub = msp.add_text(sub_txt, dxfattribs={"layer": "VIEW__TITLE", "height": p2m(2.2), "style": "AAKLAN_TXT"})
    t_sub.set_placement((u_mid, v_title_y - p2m(5.2)), align=TextEntityAlignment.TOP_CENTER)
    render_texts.append((u_mid, v_title_y - p2m(5.2), sub_txt, p2m(2.2), "center", "top", 0.0))

    lsp_lines.append('  (setvar "OSMODE" old_os) (command "_.ZOOM" "_E") (princ)')
    lsp_lines.append(")")
    lsp_lines.append(f'(princ "\\nLoaded Aaklan CIM v4.0 2D View: type DRAW_{spec.view_id.upper()} to draw.\\n")')

    # Save DXF & LSP
    dxf_path = out_dir / f"{stem}.dxf"
    lsp_path = out_dir / f"{stem}.lsp"
    pdf_path = out_dir / f"{stem}_WHITE.pdf"
    png_path = out_dir / f"{stem}_WHITE.png"

    doc.saveas(str(dxf_path))
    lsp_text = "\n".join(lsp_lines) + "\n"
    lsp_path.write_text(lsp_text, encoding="utf-8")

    # Step 8: Render Crisp 300 DPI Monochrome White-Plot PDF & PNG (ZERO matplotlib chart axes!)
    _render_pure_view_white_plot(
        render_lines, render_dots, render_tris, render_circles, render_texts,
        pdf_path=pdf_path, png_path=png_path, dpi=dpi, scale=sc,
    )

    # Step 9: Independent Gate-2 & Component-Ownership QA Audit!
    doc_check = ezdxf.readfile(str(dxf_path))
    aud = doc_check.audit()
    loose_lines = 0
    aci2_count = 0
    # Audit BOTH ModelSpace AND every Component Block!
    for e in doc_check.modelspace():
        if e.dxftype() == "LINE":
            loose_lines += 1
        if getattr(e.dxf, "color", 256) == 2:
            aci2_count += 1
    for blk_def in doc_check.blocks:
        if blk_def.name.startswith("*"):
            continue  # Skip AutoCAD *D dimension anonymous blocks
        for e in blk_def:
            if e.dxftype() == "LINE":
                loose_lines += 1
            if getattr(e.dxf, "color", 256) == 2:
                aci2_count += 1

    # Verify ZERO leaked entities from any excluded component!
    leaked_excluded: list[str] = []
    exc_upper = {c.upper() for c in spec.exclude_components}
    for lname in [l.dxf.name for l in doc_check.layers]:
        if "__" in lname and lname.split("__", 1)[0].upper() in exc_upper:
            leaked_excluded.append(lname)
    for blk_def in doc_check.blocks:
        if "__" in blk_def.name and blk_def.name.split("__", 1)[1].upper() in exc_upper:
            leaked_excluded.append(blk_def.name)

    text_cols = _audit_2d_text_collisions(render_texts, render_circles, tol_mm=p2m(0.20))

    qa = {
        "effective_scale": sc,
        "dxf_errors": len(aud.errors),
        "loose_lines": loose_lines,
        "aci2": aci2_count,
        "lwdisplay": int(doc_check.header.get("$LWDISPLAY", 0)),
        "lsp_balanced": (lsp_text.count("(") == lsp_text.count(")")),
        "text_collisions_count": len(text_cols),
        "text_collisions_sample": text_cols[:10],
        "component_blocks": [f"{spec.view_id}__{c}" for c in active_comps],
        "leaked_excluded_components": leaked_excluded,
        "qa_pass": (
            len(aud.errors) == 0
            and loose_lines == 0
            and aci2_count == 0
            and int(doc_check.header.get("$LWDISPLAY", 0)) == 0
            and len(leaked_excluded) == 0
            and len(text_cols) == 0
        ),
    }

    return {
        "view_id": spec.view_id,
        "view_role": spec.view_role,
        "active_components": active_comps,
        "rebar_visibility": vis_summary,
        "component_stats": comp_stats,
        "qa": qa,
        "files": {"dxf": str(dxf_path), "lsp": str(lsp_path), "pdf": str(pdf_path), "png": str(png_path)},
    }


def _render_pure_view_white_plot(
    render_lines: list[tuple[list[tuple[float, float]], str]],
    render_dots: list[tuple[float, float, float, str]],
    render_tris: list[tuple[list[tuple[float, float]], str]],
    render_circles: list[tuple[float, float, float, str]],
    render_texts: list[tuple[float, float, str, float, str, str, float]],
    *,
    pdf_path: Path,
    png_path: Path,
    dpi: int,
    scale: float,
) -> None:
    """High-contrast monochrome white-plot PDF + PNG renderer for Pure 1:1 mm ModelSpace 2D Views."""
    xs: list[float] = []
    ys: list[float] = []
    for pl, _ in render_lines:
        for x, y in pl:
            xs.append(x); ys.append(y)
    for x, y, r, _ in render_dots:
        xs.extend([x - r, x + r]); ys.extend([y - r, y + r])
    for cb_item in render_circles:
        x, y, r, _ = cb_item[:4]
        hw = cb_item[4] if len(cb_item) > 4 else r
        xs.extend([x - hw, x + hw]); ys.extend([y - r, y + r])
    for x, y, txt, h, ha, _va, rot in render_texts:
        tw = max(h * 1.5, len(txt) * h * 0.62)
        if abs(rot) > 45.0:
            xs.extend([x - h * 1.6, x + h * 1.6])
            ys.extend([y - 0.5 * tw, y + 0.5 * tw])
        else:
            if ha == "left":
                xs.extend([x, x + tw])
            elif ha == "right":
                xs.extend([x - tw, x])
            else:
                xs.extend([x - 0.5 * tw, x + 0.5 * tw])
            ys.extend([y - h * 1.2, y + h * 1.2])

    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    dx = max(500.0, x1 - x0)
    dy = max(500.0, y1 - y0)
    pad_x, pad_y = 0.055 * dx, 0.075 * dy
    x0 -= pad_x; x1 += pad_x; y0 -= pad_y; y1 += pad_y

    aspect = (x1 - x0) / max(1.0, (y1 - y0))
    fig_w = 14.0
    fig_h = max(4.8, min(11.5, fig_w / max(0.55, aspect)))
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), facecolor="#ffffff")
    ax.set_facecolor("#ffffff")
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.axis("off")

    # Group segments by style for ultra-fast vector rendering
    by_sk: dict[str, list[list[tuple[float, float]]]] = {}
    for pl, sk in render_lines:
        by_sk.setdefault(sk, []).append(pl)

    draw_order = ["CONC_HIDDEN", "CONC_EDGE", "CONC_CUT", "CENTER", "REBAR_REF", "DIM", "ANNO", "REBAR_SEC", "REBAR_STIR", "REBAR_MAIN", "TITLE"]
    for sk in draw_order:
        pls = by_sk.get(sk)
        if not pls:
            continue
        col, lw, ls = _INK_COLOR.get(sk, ("#111827", 0.9, "-"))
        lc = LineCollection(pls, colors=col, linewidths=lw, linestyles=ls, capstyle="round", joinstyle="round", zorder=3 if sk.startswith("REBAR") else 2)
        ax.add_collection(lc)

    for tri, sk in render_tris:
        col = _INK_COLOR.get(sk, ("#111827", 0.8, "-"))[0]
        ax.add_patch(MplPolygon(tri, closed=True, facecolor=col, edgecolor=col, linewidth=0.2, zorder=4))

    for cx, cy, r, sk in render_dots:
        col = _INK_COLOR.get(sk, ("#111827", 0.8, "-"))[0]
        ax.add_patch(MplCircle((cx, cy), r, facecolor=col, edgecolor=col, linewidth=0.2, zorder=5))

    for cb_item in render_circles:
        cx, cy, r, sk = cb_item[:4]
        hw = cb_item[4] if len(cb_item) > 4 else r
        col = _INK_COLOR.get(sk, ("#111827", 0.8, "-"))[0]
        if hw <= r * 1.05:
            ax.add_patch(MplCircle((cx, cy), r, facecolor="#ffffff", edgecolor=col, linewidth=0.85, zorder=5))
        else:
            from matplotlib.patches import FancyBboxPatch
            ax.add_patch(FancyBboxPatch((cx - hw + r * 0.35, cy - r), 2.0 * (hw - r * 0.35), 2.0 * r, boxstyle=f"round,pad=0,rounding_size={r}", facecolor="#ffffff", edgecolor=col, linewidth=0.85, zorder=5))

    # Convert model text height to crisp figure points
    pts_per_model_u = (fig_w * 72.0) / max(1.0, (x1 - x0))
    for tx, ty, txt, h_mod, ha, va, rot in render_texts:
        fs = max(4.8, min(12.5, h_mod * pts_per_model_u * 1.05))
        ax.text(tx, ty, txt, fontsize=fs, fontfamily="monospace", color="#0f172a", ha=ha, va=va, rotation=rot, rotation_mode="anchor", zorder=6)

    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    fig.savefig(str(pdf_path), format="pdf", facecolor="#ffffff")
    fig.savefig(str(png_path), format="png", dpi=dpi, facecolor="#ffffff")
    plt.close(fig)
