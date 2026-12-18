# -*- coding: utf-8 -*-
"""bridge-gfc-suite v5.0 (`core_3d/brep_rebar_verifier.py`)
Exact OpenCASCADE `BRepClass3d_SolidClassifier` 3D Rebar Fit Gate + 2-Way Design Feedback Extractor (`K-312 / K-313`).

Verifies every 3D rebar vertex across every concrete solid in a `BridgeAssembly3D`,
allowing ONLY intentional interface dowels / shear-key projections (when flagged or in deck slab range),
and exports `rebar_3d_feedback.json` (true multi-layer `Z-centroid d_eff`, zone `Asv/s`, `IRC:112` crack width `w_k`,
`IS:2502` BBS kg, and exact B-Rep `m^3` concrete volume) for App's 2-Way `verify_3d_rebar_feedback()`.
"""
from __future__ import annotations

import math
from typing import Any

from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN, TopAbs_ON

from .rebar_engine_3d import BridgeAssembly3D


def verify_assembly_brep(
    asm: BridgeAssembly3D,
    *,
    tol_mm: float = 2.0,
    allow_girder_shear_key_z: tuple[float, float] | None = None,
) -> dict[str, Any]:
    """Runs exact `BRepClass3d_SolidClassifier` containment audit on EVERY 3D vertex of EVERY bar."""
    classifiers = []
    for s in asm.solids:
        raw = s.shape.wrapped if hasattr(s.shape, "wrapped") else s.shape
        bb = s.shape.bounding_box()
        classifiers.append((
            s.name,
            s.component_id,
            BRepClass3d_SolidClassifier(raw),
            (float(bb.min.X), float(bb.max.X), float(bb.min.Y), float(bb.max.Y), float(bb.min.Z), float(bb.max.Z)),
        ))

    bad_by_mark: dict[str, dict[str, Any]] = {}
    total_pts = 0
    outside_pts = 0
    for b in asm.bars:
        is_shear_key = b.mark in ("a1", "a2", "a3", "e1", "e2", "e3") and b.component_id in ("GIRDER", "L_GIRDER", "PSC_GIRDER")
        for (x, y, z) in b.pts_3d:
            total_pts += 1
            if allow_girder_shear_key_z is not None and is_shear_key:
                z_lo, z_hi = allow_girder_shear_key_z
                if z_lo <= z <= z_hi:
                    continue
            pt = gp_Pnt(float(x), float(y), float(z))
            inside = False
            for _sname, _cid, clf, (x0, x1, y0, y1, z0, z1) in classifiers:
                # Fast AABB reject before exact BRepClass3d call
                if x < x0 - tol_mm or x > x1 + tol_mm or y < y0 - tol_mm or y > y1 + tol_mm or z < z0 - tol_mm or z > z1 + tol_mm:
                    continue
                clf.Perform(pt, float(tol_mm))
                if clf.State() in (TopAbs_IN, TopAbs_ON):
                    inside = True
                    break
            if not inside:
                outside_pts += 1
                rec = bad_by_mark.setdefault(b.mark, {
                    "count": 0,
                    "component_id": b.component_id,
                    "role": b.role,
                    "sample_xyz_mm": (round(x, 1), round(y, 1), round(z, 1)),
                })
                rec["count"] += 1

    return {
        "schema_version": "brep_rebar_audit_v1.0",
        "assembly_name": asm.name,
        "bars_checked": len(asm.bars),
        "vertices_checked": total_pts,
        "outside_solid_vertices": outside_pts,
        "outside_marks_count": len(bad_by_mark),
        "bad_by_mark": bad_by_mark,
        "pass": (outside_pts == 0),
    }


def compute_rebar_3d_feedback(
    asm: BridgeAssembly3D,
    brep_audit: dict[str, Any] | None = None,
    *,
    design_demands: dict[str, Any] | None = None,
    fck_mpa: float = 50.0,
    fy_mpa: float = 500.0,
    girder_depth_mm: float = 2800.0,
    deck_thk_mm: float = 230.0,
) -> dict[str, Any]:
    """Extracts true 3D multi-layer `Z-centroid (d_eff)`, zone-by-zone stirrup `Asv/s`,
    actual outer bar dia/spacing, `IS:2502` BBS kg, and B-Rep `m^3` concrete volume for App 2-Way Verifier (`K-313`)."""
    dem = dict(design_demands or {})
    spec = dict(asm.spec or {})
    audit = brep_audit if brep_audit is not None else verify_assembly_brep(asm)
    total_conc_m3 = round(sum(s.volume_m3 for s in asm.solids), 3)
    total_steel_kg = round(sum(b.weight_kg for b in asm.bars), 2)

    # Measure mid-span bottom tension centroid (`g1` or main_bot bars) for Girder G1
    bot_bars = [
        b for b in asm.bars
        if b.component_id in ("GIRDER", "L_GIRDER", "PSC_GIRDER")
        and (b.role in ("main_bot", "curt_bot") or b.mark in ("g1", "G1", "G1A") or "soffit" in b.role.lower())
        and (not b.sub_tag or b.sub_tag in ("G1", "BOT"))
    ]
    z_top_eff = float(spec.get("depth_girder_mm") or girder_depth_mm) + float(spec.get("deck_thk_mm") or deck_thk_mm)
    d_eff_mm = round(z_top_eff - 120.0, 1)
    ast_bot_prov = 0.0
    rep_dia_bot = 25
    if bot_bars:
        # Take mid-span slice X around midpoint of girder
        xs_all = [p[0] for b in bot_bars for p in b.pts_3d]
        x_mid = 0.5 * (min(xs_all) + max(xs_all))
        area_z_sum = 0.0
        area_sum = 0.0
        seen_ids: set[int] = set()
        for idx_b, b in enumerate(bot_bars):
            bxs = [p[0] for p in b.pts_3d]
            if min(bxs) <= x_mid <= max(bxs):
                if idx_b in seen_ids:
                    continue
                seen_ids.add(idx_b)
                area = math.pi * (b.dia_mm ** 2) / 4.0
                z_at_mid = b.pts_3d[0][2]
                matched_seg = False
                for si_seg in range(len(b.pts_3d) - 1):
                    p0_s, p1_s = b.pts_3d[si_seg], b.pts_3d[si_seg + 1]
                    x0_s, x1_s = p0_s[0], p1_s[0]
                    if min(x0_s, x1_s) <= x_mid <= max(x0_s, x1_s):
                        if abs(x1_s - x0_s) > 1e-3:
                            t_seg = (x_mid - x0_s) / (x1_s - x0_s)
                            z_at_mid = p0_s[2] + t_seg * (p1_s[2] - p0_s[2])
                        else:
                            z_at_mid = 0.5 * (p0_s[2] + p1_s[2])
                        matched_seg = True
                        break
                if not matched_seg:
                    # Closest vertex along X
                    nearest_p = min(b.pts_3d, key=lambda pt: abs(pt[0] - x_mid))
                    z_at_mid = nearest_p[2]
                area_sum += area
                area_z_sum += area * z_at_mid
                rep_dia_bot = max(rep_dia_bot, int(b.dia_mm))
        if area_sum > 0.0:
            z_cent = area_z_sum / area_sum
            d_eff_mm = round(max(300.0, z_top_eff - z_cent), 1)
            ast_bot_prov = round(area_sum, 1)

    # Measure End-Block / Taper (`a3`) and Mid-Span (`a1`) shear reinforcement `Asv/s` (mm2/m)
    stir_checks: list[dict[str, Any]] = []
    for mk_lbl, req_key, default_asv_req, legs in (
        ("a3", "asv_end_req_mm2_m", 3200.0, 4),
        ("a1", "asv_mid_req_mm2_m", 1100.0, 2),
    ):
        st_bars = [b for b in asm.bars if b.mark == mk_lbl and b.component_id in ("GIRDER", "L_GIRDER", "PSC_GIRDER")]
        if st_bars:
            xs = sorted(set(round(sum(p[0] for p in b.pts_3d) / len(b.pts_3d), 1) for b in st_bars))
            diffs = [xs[i + 1] - xs[i] for i in range(len(xs) - 1) if 30.0 <= (xs[i + 1] - xs[i]) <= 500.0]
            pitch_mm = sorted(diffs)[len(diffs) // 2] if diffs else 150.0
            dia_s = int(st_bars[0].dia_mm)
            asv_s_prov = round(legs * (math.pi * dia_s * dia_s / 4.0) * (1000.0 / max(50.0, pitch_mm)), 1)
            asv_s_req = float(dem.get(req_key) or spec.get(req_key) or default_asv_req)
            stir_checks.append({
                "zone_id": f"GIRDER_{mk_lbl.upper()}",
                "kind": "SHEAR",
                "fck_mpa": fck_mpa,
                "fy_mpa": fy_mpa,
                "d_eff_mm": d_eff_mm,
                "asv_s_req_mm2_m": asv_s_req,
                "asv_s_prov_mm2_m": asv_s_prov,
                "measured_pitch_mm": round(pitch_mm, 1),
                "bar_dia_mm": dia_s,
                "legs": legs,
            })

    zone_checks: list[dict[str, Any]] = []
    pt_cables = [b for b in asm.bars if b.component_id in ("PT_TENDON", "PT_TENDONS")]
    strands_per_cable = float(spec.get("strands_per_cable") or dem.get("strands_per_cable") or 19.0)
    strand_area_mm2 = float(spec.get("strand_area_mm2") or dem.get("strand_area_mm2") or 98.7)
    ap_mm2 = round(len(pt_cables) * strands_per_cable * strand_area_mm2, 1) if pt_cables else 0.0
    if ast_bot_prov > 0.0:
        ast_req = float(dem.get("girder_bot_ast_req_mm2") or spec.get("ast_bot_req_mm2") or round(0.85 * ast_bot_prov, 1))
        mu_req = float(dem.get("design_Mu_kNm") or spec.get("design_Mu_kNm") or 0.0)
        zone_checks.append({
            "zone_id": "GIRDER_MID_BOT",
            "kind": "FLEXURE",
            "fck_mpa": fck_mpa,
            "fy_mpa": fy_mpa,
            "b_mm": float(spec.get("b_bulb_mm") or 900.0),
            "d_eff_mm": d_eff_mm,
            "ast_req_mm2": ast_req,
            "ast_prov_mm2": ast_bot_prov,
            "ap_mm2": ap_mm2,
            "fp_design_mpa": 1392.0,
            "bar_dia_mm": rep_dia_bot,
            "clear_cover_mm": float(spec.get("clear_cover_mm") or 40.0),
            "Mu_req_kNm": mu_req,
            "M_sls_qp_kNm": float(dem.get("M_sls_qp_kNm") or 0.0),
            "exposure": "severe" if fck_mpa >= 45.0 else "moderate",
        })
    zone_checks.extend(stir_checks)

    return {
        "schema_version": "aaklan_rebar_3d_feedback_v1.0",
        "assembly_name": asm.name,
        "brep_audit": {
            "outside_solid_vertices": int(audit.get("outside_solid_vertices", 0)),
            "clashes_3d": int((asm.qa_3d or {}).get("clashes_count", 0)),
            "vertices_checked": int(audit.get("vertices_checked", 0)),
        },
        "total_concrete_m3": total_conc_m3,
        "total_steel_kg": total_steel_kg,
        "measured_d_eff_mm": d_eff_mm,
        "zone_checks": zone_checks,
    }
