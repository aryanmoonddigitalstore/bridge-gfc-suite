# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`core_3d/handover_adapter.py`)
Universal App-to-Skill Handover Adapter (`design-line-smart-bridge-v2` v7.x / v8.0 -> `components_3d/`).

Implements Kapil Sir's `K-309` 2-Level Steel & Concrete Contract:
  1. Reads `00_SKILL_HANDOVER_MANIFEST.json`, `01_3D_Model/Bridge_3D_Elements_Shape_and_Size.json`,
     `02_Master_Handover/Bridge_Skill_Handover.json`, and optional `01_3D_Model/Bridge_3D_Model.step`.
  2. Audits Level-1 `design_readiness_gate` (flags any `FAIL` / `DC > 1.0` zones upfront!).
  3. Translates App `geometry_3d`, `vertical_levels_matrix`, `component_shapes`, and `47 steel_requirement_extents_3d`
     directly into clean parametric specs for `3D-CMP-01` (T-Beam Superstructure), `3D-CMP-05` (Pier+Cap),
     `3D-CMP-06` (Abutment+Dirt Wall+Corbel+Return Wings), and `3D-CMP-07` (Pile Cap / Open Footing)!
"""
from __future__ import annotations

import json
import math
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


def _f(v: Any, d: float = 0.0) -> float:
    try:
        if v is None or v == "":
            return d
        x = float(v)
        return x if math.isfinite(x) else d
    except Exception:
        return d


@dataclass
class ParsedHandoverV4:
    project_name: str
    handover_version: str
    has_app_step_3d: bool
    app_step_bytes: bytes
    level1_ready: bool
    level1_verdict: str
    level1_worst_dc: float
    level1_blocking_fails: list[dict[str, Any]]
    bridge_summary: dict[str, Any]
    datum_levels_m: dict[str, Any]
    vertical_levels_matrix: list[dict[str, Any]]
    superstructure_specs: list[dict[str, Any]] = field(default_factory=list)
    pier_spec: dict[str, Any] | None = None
    abutment_spec: dict[str, Any] | None = None
    foundation_spec: dict[str, Any] | None = None
    raw_extents_count: int = 0
    raw_elements_count: int = 0


def parse_handover_zip(zip_path: str | Path) -> ParsedHandoverV4:
    """Reads ANY `design-line-smart-bridge-v2` Handover ZIP (`v7.x` or `v8.0`) into typed `v4.0` 3D specs."""
    zp = Path(zip_path)
    if not zp.exists():
        raise FileNotFoundError(f"Handover ZIP not found: {zp}")

    with zipfile.ZipFile(zp, "r") as zf:
        names = set(zf.namelist())
        manifest = json.loads(zf.read("00_SKILL_HANDOVER_MANIFEST.json").decode("utf-8")) if "00_SKILL_HANDOVER_MANIFEST.json" in names else {}
        master = json.loads(zf.read("02_Master_Handover/Bridge_Skill_Handover.json").decode("utf-8"))
        elem_cat = json.loads(zf.read("01_3D_Model/Bridge_3D_Elements_Shape_and_Size.json").decode("utf-8")) if "01_3D_Model/Bridge_3D_Elements_Shape_and_Size.json" in names else {}
        step_bytes = zf.read("01_3D_Model/Bridge_3D_Model.step") if "01_3D_Model/Bridge_3D_Model.step" in names else b""

    rep = dict(master.get("steel_requirement_report") or {})
    bs = dict(rep.get("bridge_summary") or manifest.get("bridge_summary") or {})
    g3d = dict(master.get("geometry_3d") or {})
    extents = list(rep.get("steel_requirement_extents_3d") or [])
    lvls = list(rep.get("vertical_levels_matrix") or [])

    # Level-1 Design Readiness Gate (read from v8.0 OR compute live for legacy v7.x ZIPs!)
    gate = dict(master.get("design_readiness_gate") or manifest.get("design_readiness_gate") or {})
    if not gate:
        fails = [
            {"extent_id": e.get("extent_id"), "component": e.get("component"), "DC": _f(e.get("DC")), "status": e.get("status")}
            for e in extents
            if str(e.get("status", "PASS")).upper() == "FAIL" or _f(e.get("DC")) > 1.001
        ]
        gate = {
            "ready_for_gfc": (len(fails) == 0 and bool(rep.get("all_pass", True))),
            "verdict": "READY_FOR_GFC_3D_REBAR" if not fails else "ACTION_REQUIRED_FIX_FAIL_SECTIONS",
            "worst_dc": max([_f(rep.get("worst_dc"))] + [_f(e.get("DC")) for e in extents] + [0.0]),
            "blocking_fails": fails,
        }

    deck_g = dict(g3d.get("deck") or {})
    W_mm = round(_f(deck_g.get("overall_width_m"), _f(bs.get("overall_width_m"), 12.0)) * 1000.0, 1)
    CW_mm = round(_f(deck_g.get("carriageway_width_m"), _f(bs.get("carriageway_m"), max(W_mm / 1000.0 - 1.0, 7.5))) * 1000.0, 1)
    ds_mm = round(_f(deck_g.get("slab_thk_m"), 0.22) * 1000.0, 1)
    wc_mm = round(_f(deck_g.get("wearing_coat_m"), 0.065) * 1000.0, 1)
    skew_deg = round(_f(g3d.get("skew_deg"), _f(bs.get("skew_deg"), 0.0)), 2)
    camber_pct = _f((g3d.get("component_shapes") or {}).get("deck_camber_pct"), _f(elem_cat.get("camber_pct"), 2.5))

    # 1. Superstructure Specs (`3D-CMP-01` for TBEAM spans)
    g_spans = list(g3d.get("spans") or [])
    span_lens = list(bs.get("span_lengths_m") or [18.0])
    span_types = [str(x).upper() for x in (bs.get("span_types") or ["TBEAM"] * len(span_lens))]
    super_specs: list[dict[str, Any]] = []
    seen_sig: set[tuple] = set()
    for si, L_m in enumerate(span_lens):
        gs = dict(g_spans[si]) if si < len(g_spans) else {}
        bt = str(gs.get("type") or (span_types[si] if si < len(span_types) else "TBEAM")).upper()
        n_g = max(3, int(_f(gs.get("nG"), 4)))
        D_mm = round(_f(gs.get("D_total_m"), max(1.15, L_m / 11.7)) * 1000.0, 1)
        sp_mm = round(_f(gs.get("sp"), W_mm / 1000.0 / n_g) * 1000.0, 1)
        # Extract governing Mu/Vu from App steel extents for this span!
        sp_tag = f"SP{si+1}-"
        sp_exts = [e for e in extents if str(e.get("extent_id", "")).startswith(sp_tag)]
        mu_kNm = max([_f(e.get("Mu_kNm")) for e in sp_exts] + [round(3100.0 * ((float(L_m) / 18.0) ** 1.85), 0)])
        vu_kN = max([_f(e.get("Vu_kN")) for e in sp_exts] + [round(1080.0 * (float(L_m) / 18.0), 0)])
        sig = (bt, round(float(L_m), 2), n_g, round(D_mm, 0))
        if sig in seen_sig:
            continue
        seen_sig.add(sig)
        super_specs.append({
            "span_index": si + 1,
            "bridge_type": bt,
            "span_cc_m": float(L_m),
            "skew_deg": skew_deg,
            "overall_width_mm": W_mm,
            "carriageway_mm": CW_mm,
            "n_girders": n_g,
            "girder_spacing_mm": sp_mm,
            "depth_crown_mm": D_mm,
            "deck_thk_mm": ds_mm,
            "wearing_coat_mm": wc_mm,
            "camber_pct": camber_pct,
            "b_web_mm": round(_f(gs.get("bw_m"), 0.35) * 1000.0, 1),
            "b_bulb_mm": max(500.0, round(_f(gs.get("bulb_w_m"), 0.55) * 1000.0, 1)),
            "h_bulb_mm": round(_f(gs.get("bulb_h_m"), 0.24) * 1000.0, 1),
            "design_Mu_kNm": max(900.0, mu_kNm),
            "design_Vu_kN": max(450.0, vu_kN),
            "clear_cover_mm": 40.0,
        })

    # 2. Pier Spec (`3D-CMP-05`) if multi-span
    pier_spec: dict[str, Any] | None = None
    g_piers = list(g3d.get("piers") or [])
    if len(span_lens) > 1 or g_piers:
        gp = dict(g_piers[0]) if g_piers else {}
        n_cols = int(_f(gp.get("n_cols"), 2))
        pier_kind = "wall_cutwater" if str(gp.get("pier_type") or "").lower().startswith("wall") else "circular_columns"
        sp0 = super_specs[0] if super_specs else {"n_girders": 4, "girder_spacing_mm": 2800.0}
        pier_spec = {
            "pier_type": pier_kind,
            "n_cols": max(1, n_cols),
            "col_dia_mm": round(_f(gp.get("col_dia_m"), 1.2) * 1000.0, 1),
            "shaft_height_mm": round(_f(gp.get("shaft_h_m"), 6.2) * 1000.0, 1),
            "cap_width_long_mm": round(_f(gp.get("cap_w_long_m"), 2.2) * 1000.0, 1),
            "cap_length_trans_mm": round(_f(gp.get("cap_l_trans_m"), W_mm / 1000.0) * 1000.0, 1),
            "cap_height_mm": round(_f(gp.get("cap_h_m"), 1.35) * 1000.0, 1),
            "n_girders": sp0["n_girders"],
            "girder_spacing_mm": sp0["girder_spacing_mm"],
        }

    # 3. Abutment Spec (`3D-CMP-06`)
    g_abuts = list(g3d.get("abutments") or [])
    ga = dict(g_abuts[0]) if g_abuts else {}
    sp0 = super_specs[0] if super_specs else {"n_girders": 4, "girder_spacing_mm": 2800.0}
    abutment_spec = {
        "overall_width_mm": W_mm,
        "stem_thk_mm": round(_f(ga.get("stem_thk_m"), 0.95) * 1000.0, 1),
        "stem_height_mm": round(_f(ga.get("stem_h_m"), 5.5) * 1000.0, 1),
        "cap_height_mm": round(_f(ga.get("cap_h_m"), 0.85) * 1000.0, 1),
        "dirt_wall_thk_mm": round(_f(ga.get("dirt_wall_thk_m"), 0.35) * 1000.0, 1),
        "return_wall_len_mm": round(_f(ga.get("return_wall_len_m"), 3.6) * 1000.0, 1),
        "n_girders": sp0["n_girders"],
        "girder_spacing_mm": sp0["girder_spacing_mm"],
        "include_return_walls": True,
    }

    # 4. Foundation Spec (`3D-CMP-07`: Pile Cap OR Tapered Open Footing)
    fnd_raw = dict((g_piers[0] if g_piers else ga).get("foundation") or {})
    f_kind = str(fnd_raw.get("kind") or "pile").lower()
    if "pile" in f_kind:
        foundation_spec = {
            "mode": "pile_cap",
            "pile_dia_mm": round(_f(fnd_raw.get("Dp") or fnd_raw.get("pile_dia_m"), 1.2) * 1000.0, 1),
            "n_piles_long": max(1, int(_f(fnd_raw.get("n_long"), 2))),
            "n_piles_trans": max(2, int(_f(fnd_raw.get("n_trans"), 3))),
            "cap_depth_mm": round(_f(fnd_raw.get("cap_h_m"), 1.5) * 1000.0, 1),
            "pile_total_len_mm": round(_f(fnd_raw.get("pile_len_m"), 14.0) * 1000.0, 1),
        }
    else:
        foundation_spec = {
            "mode": "open_footing",
            "ftg_width_x_mm": round(max(4.8, _f(fnd_raw.get("B_m"), 6.0)) * 1000.0, 1),
            "ftg_length_y_mm": round(max(W_mm / 1000.0, _f(fnd_raw.get("L_m"), W_mm / 1000.0)) * 1000.0, 1),
            "ftg_root_h_mm": round(max(1.0, _f(fnd_raw.get("tc_m"), 1.35)) * 1000.0, 1),
        }

    return ParsedHandoverV4(
        project_name=str(master.get("project_name") or manifest.get("project_name") or zp.stem),
        handover_version=str(master.get("handover_pack_version") or manifest.get("manifest_version") or "7.x"),
        has_app_step_3d=(len(step_bytes) > 64),
        app_step_bytes=step_bytes,
        level1_ready=bool(gate.get("ready_for_gfc", True)),
        level1_verdict=str(gate.get("verdict", "READY_FOR_GFC_3D_REBAR")),
        level1_worst_dc=round(_f(gate.get("worst_dc"), 0.0), 3),
        level1_blocking_fails=list(gate.get("blocking_fails") or []),
        bridge_summary=bs,
        datum_levels_m=dict(elem_cat.get("datum_levels_m") or {}),
        vertical_levels_matrix=lvls,
        superstructure_specs=super_specs,
        pier_spec=pier_spec,
        abutment_spec=abutment_spec,
        foundation_spec=foundation_spec,
        raw_extents_count=len(extents),
        raw_elements_count=int(elem_cat.get("total_elements") or 0),
    )
