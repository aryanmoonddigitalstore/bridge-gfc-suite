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
    socket_graph: dict[str, Any] = field(default_factory=dict)
    standard_cut_planes: dict[str, Any] = field(default_factory=dict)
    spans_all: list[dict[str, Any]] = field(default_factory=list)
    supports_all: list[dict[str, Any]] = field(default_factory=list)
    unique_groups: dict[str, Any] = field(default_factory=dict)
    piers_all: list[dict[str, Any]] = field(default_factory=list)
    abutments_all: list[dict[str, Any]] = field(default_factory=list)
    foundations_all: list[dict[str, Any]] = field(default_factory=list)
    raw_extents_list: list[dict[str, Any]] = field(default_factory=list)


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
        sock_raw = json.loads(zf.read("02_Master_Handover/bridge_socket_graph.json").decode("utf-8")) if "02_Master_Handover/bridge_socket_graph.json" in names else {}
        planes_raw = json.loads(zf.read("02_Master_Handover/standard_cut_planes.json").decode("utf-8")) if "02_Master_Handover/standard_cut_planes.json" in names else {}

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
        n_g = max(1, int(_f(gs.get("nG"), 1 if bt in ("SLAB", "VSLAB", "BOX", "BOXB") else (3 if W_mm <= 9000.0 else 4))))
        D_mm = round(_f(gs.get("D_total_m"), max(1.15, L_m / 11.7)) * 1000.0, 1)
        gir_d_mm = round(_f(gs.get("girder_depth_m"), max(0.6, D_mm / 1000.0 - ds_mm / 1000.0 - wc_mm / 1000.0)) * 1000.0, 1)
        sp_mm = round(_f(gs.get("sp"), W_mm / 1000.0 / max(1, n_g)) * 1000.0, 1)
        # Prefer actual positive FEA Mu/Vu from App steel extents for this span
        sp_tag = f"SP{si+1}-"
        sp_exts = [e for e in extents if str(e.get("extent_id", "")).startswith(sp_tag)]
        mu_vals = [_f(e.get("Mu_kNm")) for e in sp_exts if _f(e.get("Mu_kNm")) > 0.0]
        vu_vals = [_f(e.get("Vu_kN")) for e in sp_exts if _f(e.get("Vu_kN")) > 0.0]
        mu_kNm = max(mu_vals) if mu_vals else round(3100.0 * ((float(L_m) / 18.0) ** 1.85), 0)
        vu_kN = max(vu_vals) if vu_vals else round(1080.0 * (float(L_m) / 18.0), 0)
        n_cells_sp = max(1, int(_f(gs.get("n_cells") or bs.get("n_cells") or (g3d.get("box_culvert_spec") or {}).get("n_cells"), max(2, len(span_lens) if bt == "BOXB" else 2))))
        sig = (bt, round(float(L_m), 2), n_g, n_cells_sp if bt == "BOXB" else 0, round(D_mm, 0))
        sp_var_id = {
            "PSCI": "VAR_SUP_PSC_I_3ZONE", "PSC": "VAR_SUP_PSC_I_3ZONE",
            "TBEAM": "VAR_SUP_RCC_TBEAM", "RCC_TBEAM": "VAR_SUP_RCC_TBEAM",
            "SPLATE": "VAR_SUP_STEEL_COMP", "SBOX": "VAR_SUP_STEEL_COMP",
            "BOXB": "VAR_SUP_RCC_BOX", "SLAB": "VAR_SUP_RCC_SLAB",
        }.get(bt, "VAR_SUP_RCC_TBEAM")
        if sig in seen_sig:
            continue
        seen_sig.add(sig)
        super_specs.append({
            "span_index": si + 1,
            "bridge_type": bt,
            "variant_id": sp_var_id,
            "span_cc_m": float(L_m),
            "skew_deg": skew_deg,
            "overall_width_m": W_mm,
            "overall_width_mm": W_mm,
            "carriageway_mm": CW_mm,
            "n_girders": n_g,
            "n_cells": n_cells_sp,
            "girder_spacing_mm": sp_mm,
            "depth_crown_mm": D_mm,
            "girder_depth_mm": gir_d_mm,
            "deck_thk_mm": ds_mm,
            "wearing_coat_mm": wc_mm,
            "camber_pct": camber_pct,
            "len_end_mm": round(_f(gs.get("end_block_len_m"), 2.30 if bt == "PSCI" else 1.40) * 1000.0, 1),
            "len_flare_mm": round(_f(gs.get("flare_len_m"), 2.00 if bt == "PSCI" else 1.20) * 1000.0, 1),
            "b_web_mm": round(_f(gs.get("bw_m"), 0.30 if bt == "PSCI" else 0.35) * 1000.0, 1),
            "b_bulb_mm": max(500.0, round(_f(gs.get("bulb_w_m"), 0.90 if bt == "PSCI" else 0.625) * 1000.0, 1)),
            "h_bulb_mm": round(_f(gs.get("bulb_h_m"), 0.25) * 1000.0, 1),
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

    # 4. Foundation Spec (`3D-CMP-07`: Pile Cap OR Tapered Open Footing) + Multi-Support Normalization
    shp_cfg = dict(g3d.get("component_shapes") or {})

    def _normalize_foundation_spec(f_raw: dict[str, Any], f_var: str = "", support_id: str = "", stem_bx_m: float = 1.2) -> dict[str, Any]:
        fk = str(f_raw.get("kind") or ("pile" if "PILE" in f_var.upper() else ("open" if "OPEN" in f_var.upper() else "pile"))).lower()
        pcc_mm = round(_f(f_raw.get("pcc_thk_m"), 0.10) * 1000.0, 1)
        if "pile" in fk:
            is_split = bool(f_raw.get("split_cap")) or ("SPLIT" in f_var.upper()) or (str(shp_cfg.get("pile_cap_variant") or "").lower() in ("split", "twin"))
            return {
                "support_id": support_id,
                "variant_id": f_var or ("VAR_FND_PILECAP_SPLIT" if is_split else "VAR_FND_PILECAP_SINGLE"),
                "mode": "pile_cap",
                "pile_dia_mm": round(_f(f_raw.get("Dp") or f_raw.get("pile_dia_m"), 1.2) * 1000.0, 1),
                "n_piles_long": max(1, int(_f(f_raw.get("n_long"), 2))),
                "n_piles_trans": max(2, int(_f(f_raw.get("n_trans"), 4 if is_split else 3))),
                "cap_depth_mm": round(_f(f_raw.get("cap_h_m"), 1.5) * 1000.0, 1),
                "pile_total_len_mm": round(_f(f_raw.get("pile_len_m"), 14.0) * 1000.0, 1),
                "pile_embed_mm": round(_f(f_raw.get("embed_m"), 0.075) * 1000.0, 1),
                "pcc_thk_mm": pcc_mm,
                "split_cap": is_split,
                "split_gap_mm": round(_f(f_raw.get("split_gap_m"), 0.05) * 1000.0, 1),
            }
        root_h_mm = round(max(1.0, _f(f_raw.get("tc_m"), 1.35)) * 1000.0, 1)
        return {
            "support_id": support_id,
            "variant_id": f_var or "VAR_FND_OPEN_RAFT_TAPERED",
            "mode": "open_footing",
            "ftg_width_x_mm": round(max(4.8, _f(f_raw.get("B_m"), 6.0)) * 1000.0, 1),
            "ftg_length_y_mm": round(max(W_mm / 1000.0, _f(f_raw.get("L_m"), W_mm / 1000.0)) * 1000.0, 1),
            "ftg_root_h_mm": root_h_mm,
            "ftg_edge_h_mm": round(max(450.0, root_h_mm * _f(shp_cfg.get("footing_edge_ratio"), 0.50)), 1),
            "stem_base_x_mm": round(max(0.8, stem_bx_m) * 1000.0, 1),
            "footing_collar_mm": round(max(0.0, _f(shp_cfg.get("footing_collar_mm"), 150.0)), 1),
            "pcc_thk_mm": pcc_mm,
        }

    fnd_raw = dict((g_piers[0] if g_piers else ga).get("foundation") or {})
    foundation_spec: dict[str, Any] | None = _normalize_foundation_spec(fnd_raw, stem_bx_m=_f((g_piers[0] if g_piers else ga).get("col_dia_m") or ga.get("stem_thk_m"), 1.2))

    # 4B. Full Multi-Support Foundations, Piers, Abutments & Socket Graph Synthesis (v5.0 / K-313)
    socket_graph = dict(sock_raw or master.get("bridge_socket_graph") or {})
    if not socket_graph:
        # Synthesize socket graph seamlessly for legacy v7.x / v8.0 ZIPs
        synth_spans = []
        x_acc = 0.0
        for si, L_m in enumerate(span_lens):
            gs = dict(g_spans[si]) if si < len(g_spans) else {}
            bt = str(gs.get("type") or (span_types[si] if si < len(span_types) else "TBEAM")).upper()
            sp_var_id = {"PSCI": "VAR_SUP_PSC_I_3ZONE", "TBEAM": "VAR_SUP_RCC_TBEAM", "SPLATE": "VAR_SUP_STEEL_COMP", "BOXB": "VAR_SUP_RCC_BOX", "SLAB": "VAR_SUP_RCC_SLAB"}.get(bt, "VAR_SUP_RCC_TBEAM")
            synth_spans.append({
                "span_id": f"SP{si+1}", "span_index": si + 1, "bridge_type": bt, "variant_id": sp_var_id,
                "unique_group_key": f"GRP_{sp_var_id}_L{round(float(L_m)*1000)}",
                "L_c2c_m": float(L_m), "D_total_m": _f(gs.get("D_total_m"), 3.03 if bt == "PSCI" else 1.75),
                "n_girders": max(1, int(_f(gs.get("nG"), 3 if W_mm <= 9000 else 4))),
            })
            x_acc += float(L_m)
        socket_graph = {
            "schema_version": "aaklan_cim_socket_graph_v1.0_synthesized",
            "total_length_m": round(x_acc, 4),
            "skew_deg": skew_deg,
            "spans": synth_spans,
            "supports": [],
            "unique_groups": {},
        }

    supports_all = list(socket_graph.get("supports") or [])
    piers_all = [s for s in supports_all if s.get("role") == "PIER"]
    abutments_all = [s for s in supports_all if s.get("role") == "ABUTMENT"]
    foundations_all: list[dict[str, Any]] = []
    seen_fnd_keys: set[str] = set()
    for sup in supports_all:
        fnd_d = dict(sup.get("foundation") or {})
        f_var = str((sup.get("variant_ids") or {}).get("foundation") or ("VAR_FND_PILECAP_SINGLE" if "pile" in str(fnd_d.get("kind") or "pile").lower() else "VAR_FND_OPEN_RAFT_TAPERED"))
        sup_geom = dict(sup.get("geometry") or {})
        stem_bx = _f(sup_geom.get("col_dia_m") or sup_geom.get("stem_thk_m"), 1.2)
        f_norm = _normalize_foundation_spec(fnd_d, f_var=f_var, support_id=str(sup.get("support_id") or ""), stem_bx_m=stem_bx)
        fk_sig = (
            f"{f_var}_{f_norm['mode']}_"
            f"{f_norm.get('pile_dia_mm', f_norm.get('ftg_width_x_mm'))}_"
            f"{f_norm.get('n_piles_trans', f_norm.get('ftg_root_h_mm'))}_"
            f"{int(bool(f_norm.get('split_cap')))}"
        )
        if fk_sig not in seen_fnd_keys:
            seen_fnd_keys.add(fk_sig)
            foundations_all.append(f_norm)
    is_boxb_integral = bool(super_specs) and all(s.get("bridge_type") == "BOXB" for s in super_specs) and not supports_all
    if is_boxb_integral:
        pier_spec = None
        abutment_spec = None
        foundation_spec = None
        foundations_all = []
    elif not foundations_all and foundation_spec:
        foundations_all.append(foundation_spec)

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
        socket_graph=socket_graph,
        standard_cut_planes=dict(planes_raw or {}),
        spans_all=list(socket_graph.get("spans") or []),
        supports_all=supports_all,
        unique_groups=dict(socket_graph.get("unique_groups") or {}),
        piers_all=piers_all,
        abutments_all=abutments_all,
        foundations_all=foundations_all,
        raw_extents_list=extents,
    )
