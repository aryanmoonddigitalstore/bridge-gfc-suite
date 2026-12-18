# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`scripts/run_v4_from_handover.py`)
One-Command App Handover ZIP (`v7.x` / `v8.0`) -> Complete 3D-First BIM-to-2D GFC Pipeline!

Executes BOTH Levels of Kapil Sir's `K-309` Contract:
  1. Level-1 Incoming Readiness Gate (blocks FAIL / DC>1.0 designs unless `--allow-advisory` is passed)
  2. Level-2 Physical 3D Component Modeling (`3D-CMP-01`, `3D-CMP-05`, `3D-CMP-06`, `3D-CMP-07`) with
     IRC:112 `0 DEFICIT` + `cKDTree` `0` Protrusion / `0` Clash QA
  3. Universal Plane-Cut 2D Extraction (Pure `1:1 mm` `.DXF` + `.LSP` + `300 DPI _WHITE.pdf/.png` + `0` Text Collisions)
  4. Unified Master `IS:2502` BBS (`.CSV`) + Volumetric 3D Concrete BOQ + Master Manifest (`.JSON`)!
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from core_3d.handover_adapter import parse_handover_zip
from core_3d.sheet_composer_a1 import compose_a1_gad_sheet, compose_a1_gfc_sheet
from core_3d.variant_registry import audit_graph_variants
from components_3d.cmp3d_01_tbeam_slab import run_cmp3d_01_suite
from components_3d.cmp3d_02_psc_igirder import run_cmp3d_02_suite
from components_3d.cmp3d_03_steel_composite import run_cmp3d_03_suite
from components_3d.cmp3d_04_box_culvert import run_cmp3d_04_suite
from components_3d.cmp3d_05_pier_cap import run_cmp3d_05_suite
from components_3d.cmp3d_06_abutment import run_cmp3d_06_suite
from components_3d.cmp3d_07_foundation import run_cmp3d_07_suite
from components_3d.var_sup_psc_igirder import run_var_sup_psc_igirder_suite


def pack_a1_sheets_for_run(
    parsed: Any,
    comp_manifests: dict[str, Any],
    out_dir: Path,
    *,
    show_stone_pitching: bool = False,
    client_name: str = "PUBLIC WORKS / IRRIGATION DEPARTMENT, HARYANA",
    dpi: int = 220,
) -> list[dict[str, Any]]:
    """Packs Layer-3 A1 GFC Sheets + GAD Sheet from already-generated Layer-2 1:1 mm 3D views!"""
    sheets_dir = out_dir / "A1_GFC_Sheets"
    sheets_dir.mkdir(parents=True, exist_ok=True)
    tot_conc = round(sum(m["total_concrete_m3"] for m in comp_manifests.values()), 3)
    tot_steel = round(sum(m["total_steel_kg"] for m in comp_manifests.values()), 1)

    # Locate primary Mid-Span Cross-Section for GAD Sheet 01
    xsec_png = None
    xsec_dxf = None
    for tag, m in comp_manifests.items():
        if tag.startswith("01_Super"):
            for v in m.get("views", []):
                fdict = v.get("files") if isinstance(v.get("files"), dict) else v
                if "SEC_AA" in str(v.get("view_id", "")) or "MIDSPAN" in str(fdict.get("dxf", "")).upper():
                    xsec_png = Path(str(fdict.get("png", "")))
                    xsec_dxf = Path(str(fdict.get("dxf", "")))
                    break
            break

    packed: list[dict[str, Any]] = []
    # SH-01: General Arrangement Drawing (GAD)
    gad_res = compose_a1_gad_sheet(
        parsed,
        sheets_dir / "SH01_GENERAL_ARRANGEMENT_DRAWING_A1",
        cross_section_png=xsec_png,
        cross_section_dxf=xsec_dxf,
        total_concrete_m3=tot_conc,
        total_steel_kg=tot_steel,
        show_stone_pitching=show_stone_pitching,
        client_name=client_name,
        dpi=dpi,
    )
    packed.append(gad_res)

    # SH-02..N: Component GFC Reinforcement Sheets
    sh_num = 2
    for tag, m in comp_manifests.items():
        views = list(m.get("views", []))
        if not views:
            continue
        # If more than 6 views (e.g. 7 T-Beam views), split cleanly across SH-02A (Views 1..4) & SH-02B (Views 5..7)
        chunks = [views[:4], views[4:]] if len(views) > 6 else [views]
        for ci, chunk in enumerate(chunks):
            suf = f"_{chr(65 + ci)}" if len(chunks) > 1 else ""
            sh_code = f"SH-{sh_num:02d}{suf}"
            title_clean = tag.replace("_", " ").upper() + (f" (PART {ci + 1})" if len(chunks) > 1 else "")
            res = compose_a1_gfc_sheet(
                chunk,
                sheets_dir / f"SH{sh_num:02d}{suf}_{tag}_A1",
                sheet_title=f"{title_clean} — REINFORCEMENT DETAILS",
                sheet_no=sh_code,
                project_name=parsed.project_name,
                client_name=client_name,
                concrete_grade="M40" if "Super" in tag else "M35",
                steel_grade="Fe500D",
                bbs_rows=list(m.get("bbs", [])),
                qa_summary={
                    "all_pass": bool(m.get("all_pass", True)),
                    "protrusions": int((m.get("qa_3d") or {}).get("protrusions_count", 0)),
                    "clashes": int((m.get("qa_3d") or {}).get("clashes_count", 0)),
                },
                concrete_m3=float(m.get("total_concrete_m3", 0.0)),
                steel_kg=float(m.get("total_steel_kg", 0.0)),
                dpi=dpi,
            )
            packed.append(res)
        sh_num += 1
    return packed


def run_v4_handover_pipeline(
    zip_path: Path,
    out_dir: Path,
    *,
    allow_advisory: bool = False,
    pack_sheet: bool = False,
    show_stone_pitching: bool = False,
    dpi: int = 240,
) -> dict[str, Any]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    parsed = parse_handover_zip(zip_path)
    print(f"[1/4] Parsed Handover v{parsed.handover_version}: {parsed.project_name}")
    print(f"      Elements={parsed.raw_elements_count} | Steel Zones={parsed.raw_extents_count} | App .STEP={parsed.has_app_step_3d}")
    print(f"      Level-1 Gate: {parsed.level1_verdict} (worst DC={parsed.level1_worst_dc}, fails={len(parsed.level1_blocking_fails)})")

    if not parsed.level1_ready and not allow_advisory:
        raise SystemExit(
            f"LEVEL-1 BLOCKED ({parsed.level1_verdict}): {len(parsed.level1_blocking_fails)} FAIL zone(s), worst DC={parsed.level1_worst_dc}. "
            f"Fix concrete/steel inside Design App first, OR pass --allow-advisory to draft with warning."
        )

    # Gate 1B: Multi-Shape Variant Registry STOP & ASK Gate (`K-313` — NEVER guess unverified rebar!)
    if parsed.socket_graph:
        v_ok, v_missing = audit_graph_variants(parsed.socket_graph)
        if not v_ok:
            msg_lines = [f"  - {m['node_id']} ({m['variant_id']}): {m['reason']}" for m in v_missing]
            sys.stderr.write("VARIANT_RECIPE_MISSING_STOP_AND_ASK:\n" + "\n".join(msg_lines) + "\n")
            raise SystemExit(2)

    if parsed.has_app_step_3d:
        (out_dir / "00_App_Full_Bridge_Concrete_OpenCASCADE.step").write_bytes(parsed.app_step_bytes)

    comp_manifests: dict[str, Any] = {}
    unified_bbs_rows: list[dict[str, Any]] = []
    all_pass = True

    print("[2/4] Building 3D Components + Level-2 0-Deficit / 0-Clash QA + Pure 1:1 mm 2D Views...")
    # A. Superstructure (`3D-CMP-01` TBEAM | `3D-CMP-02` PSCI | `3D-CMP-03` SPLATE | `3D-CMP-04` BOXB)
    for sp_spec in parsed.superstructure_specs:
        bt = str(sp_spec.get("bridge_type", "TBEAM")).upper()
        tag = f"01_Super_Span{sp_spec['span_index']}_{bt}_{sp_spec['span_cc_m']:g}m"
        if bt in ("TBEAM", "RCC_TBEAM", "SLAB"):
            ov = {k: v for k, v in sp_spec.items() if k not in ("span_index", "bridge_type")}
            man = run_cmp3d_01_suite(ov, out_dir / tag, dpi=dpi, export_step=True)
        elif bt in ("PSCI", "PSC", "PSC_IGIRDER", "PSC_GIRDER"):
            # Extract steel demands for this span from App steel_requirement_extents_3d
            sp_tag = f"SP{sp_spec['span_index']}-"
            sp_exts = [e for e in parsed.raw_extents_list if str(e.get("extent_id", "")).startswith(sp_tag)]
            ast_bot_req = max([float(e.get("Ast_req") or 0.0) for e in sp_exts if "BOT" in str(e.get("zone_code", "")).upper() or "FLX" in str(e.get("extent_id", "")).upper()] + [0.0])
            asv_end_req = max([float(e.get("Asv_s_req_mm2_m") or 0.0) for e in sp_exts if "END" in str(e.get("zone_code", "")).upper() or "SUP" in str(e.get("zone_code", "")).upper()] + [0.0])
            asv_mid_req = max([float(e.get("Asv_s_req_mm2_m") or 0.0) for e in sp_exts if "MID" in str(e.get("zone_code", "")).upper()] + [0.0])
            wc_mm = float(sp_spec.get("wearing_coat_mm", 65.0))
            gir_d_fallback = max(1800.0, float(sp_spec.get("depth_crown_mm", 3095.0)) - float(sp_spec.get("deck_thk_mm", 230.0)) - wc_mm)
            ov_psc = {
                "span_cc_m": sp_spec["span_cc_m"],
                "girder_depth_mm": float(sp_spec.get("girder_depth_mm") or gir_d_fallback),
                "deck_thk_mm": sp_spec.get("deck_thk_mm", 230.0),
                "overall_width_mm": sp_spec.get("overall_width_mm", 8400.0),
                "carriageway_mm": sp_spec.get("carriageway_mm", 7500.0),
                "n_girders": sp_spec.get("n_girders", 3),
                "girder_spacing_mm": sp_spec.get("girder_spacing_mm", 3000.0),
                "b_web_mm": sp_spec.get("b_web_mm", 300.0),
                "b_bulb_mm": sp_spec.get("b_bulb_mm", 900.0),
                "h_bulb_mm": sp_spec.get("h_bulb_mm", 250.0),
                "camber_pct": sp_spec.get("camber_pct", 2.5),
                "design_Mu_kNm": sp_spec.get("design_Mu_kNm", 9500.0),
                "design_Vu_kN": sp_spec.get("design_Vu_kN", 2200.0),
                **({"ast_bot_req_mm2": ast_bot_req} if ast_bot_req > 0 else {}),
                **({"asv_end_req_mm2_m": asv_end_req} if asv_end_req > 0 else {}),
                **({"asv_mid_req_mm2_m": asv_mid_req} if asv_mid_req > 0 else {}),
            }
            man = run_var_sup_psc_igirder_suite(ov_psc, out_dir / tag, dpi=dpi, export_step=True)
        elif bt in ("SPLATE", "STEEL", "COMPOSITE", "STEEL_COMPOSITE"):
            ov_st = {
                "span_cc_m": sp_spec["span_cc_m"],
                "overall_width_mm": sp_spec.get("overall_width_mm", 12000.0),
                "carriageway_mm": sp_spec.get("carriageway_mm", 11000.0),
                "n_girders": sp_spec.get("n_girders", 4),
                "girder_spacing_mm": sp_spec.get("girder_spacing_mm", 2850.0),
                "steel_depth_mm": max(1100.0, float(sp_spec.get("depth_crown_mm", 1800.0)) - float(sp_spec.get("deck_thk_mm", 250.0))),
                "deck_thk_mm": sp_spec.get("deck_thk_mm", 250.0),
            }
            man = run_cmp3d_03_suite(ov_st, out_dir / tag, dpi=dpi)
        elif bt in ("BOXB", "BOX", "BOX_CULVERT"):
            ov_bx = {
                "n_cells": max(1, min(4, int(sp_spec.get("n_cells") or max(1, int(sp_spec.get("n_girders", 3)) - 1)))),
                "clear_span_mm": max(2000.0, float(sp_spec["span_cc_m"]) * 1000.0),
                "barrel_length_mm": sp_spec.get("overall_width_mm", 12000.0),
            }
            man = run_cmp3d_04_suite(ov_bx, out_dir / tag, dpi=dpi)
        else:
            continue
        comp_manifests[tag] = man
        all_pass = all_pass and bool(man["all_pass"])
        for r in man["bbs"]:
            unified_bbs_rows.append({"module": tag, **r})
        print(f"      {tag}: PASS={man['all_pass']} | Conc={man['total_concrete_m3']} m3 | Steel={man['total_steel_kg']} kg | Views={len(man['views'])}")

    # B. Pier + Tapered Cap (`3D-CMP-05`)
    if parsed.pier_spec:
        man_p = run_cmp3d_05_suite(parsed.pier_spec, out_dir / "02_Pier_and_Cap", dpi=dpi)
        comp_manifests["02_Pier_and_Cap"] = man_p
        all_pass = all_pass and bool(man_p["all_pass"])
        for r in man_p["bbs"]:
            unified_bbs_rows.append({"module": "02_Pier_and_Cap", **r})
        print(f"      02_Pier_and_Cap: PASS={man_p['all_pass']} | Conc={man_p['total_concrete_m3']} m3 | Steel={man_p['total_steel_kg']} kg | Views={len(man_p['views'])}")

    # C. Abutment + Dirt Wall + 45° Corbel + Return Wings (`3D-CMP-06`)
    if parsed.abutment_spec:
        man_a = run_cmp3d_06_suite(parsed.abutment_spec, out_dir / "03_Abutment_Dirt_Corbel", dpi=dpi)
        comp_manifests["03_Abutment_Dirt_Corbel"] = man_a
        all_pass = all_pass and bool(man_a["all_pass"])
        for r in man_a["bbs"]:
            unified_bbs_rows.append({"module": "03_Abutment_Dirt_Corbel", **r})
        print(f"      03_Abutment_Dirt_Corbel: PASS={man_a['all_pass']} | Conc={man_a['total_concrete_m3']} m3 | Steel={man_a['total_steel_kg']} kg | Views={len(man_a['views'])}")

    # D. Foundation (`3D-CMP-07`) — iterates ALL unique foundations (supports mixed Open Raft + Split/Single Pile Cap!)
    fnd_specs_run = list(parsed.foundations_all or ([parsed.foundation_spec] if parsed.foundation_spec else []))
    for fi, f_spec in enumerate(fnd_specs_run):
        f_tag = "04_Foundation" if len(fnd_specs_run) == 1 else f"04_Foundation_{f_spec.get('support_id') or f'F{fi+1}'}_{f_spec['mode']}"
        clean_fspec = {k: v for k, v in f_spec.items() if k not in ("support_id", "variant_id")}
        man_f = run_cmp3d_07_suite(clean_fspec, out_dir / f_tag, dpi=dpi)
        comp_manifests[f_tag] = man_f
        all_pass = all_pass and bool(man_f["all_pass"])
        for r in man_f["bbs"]:
            unified_bbs_rows.append({"module": f_tag, **r})
        print(f"      {f_tag} ({f_spec['mode']}): PASS={man_f['all_pass']} | Conc={man_f['total_concrete_m3']} m3 | Steel={man_f['total_steel_kg']} kg | Views={len(man_f['views'])}")

    print("[3/4] Writing Unified Master IS:2502 BBS CSV & Volumetric BOQ Manifest...")
    bbs_csv = out_dir / "00_UNIFIED_IS2502_BBS.csv"
    if unified_bbs_rows:
        cols: list[str] = []
        seen_c: set[str] = set()
        for row_u in unified_bbs_rows:
            for k in row_u.keys():
                if k not in seen_c:
                    seen_c.add(k)
                    cols.append(k)
        with bbs_csv.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(unified_bbs_rows)

    a1_sheets: list[dict[str, Any]] = []
    if pack_sheet:
        print("[3.5/4] Packing Layer-3 Consultant A1 GFC Sheets + GAD Sheet (`--pack-sheet`)...")
        a1_sheets = pack_a1_sheets_for_run(
            parsed, comp_manifests, out_dir,
            show_stone_pitching=show_stone_pitching, dpi=dpi,
        )
        print(f"        Packed {len(a1_sheets)} A1 GFC Sheets -> {out_dir / 'A1_GFC_Sheets'}")

    tot_conc = round(sum(m["total_concrete_m3"] for m in comp_manifests.values()), 3)
    tot_steel = round(sum(m["total_steel_kg"] for m in comp_manifests.values()), 1)
    tot_views = sum(len(m["views"]) for m in comp_manifests.values())
    master_out = {
        "suite_version": "4.0.0",
        "source_handover_zip": str(zip_path),
        "project_name": parsed.project_name,
        "handover_version": parsed.handover_version,
        "app_step_3d_included": parsed.has_app_step_3d,
        "level1_gate": {
            "ready": parsed.level1_ready, "verdict": parsed.level1_verdict,
            "worst_dc": parsed.level1_worst_dc, "blocking_fails_count": len(parsed.level1_blocking_fails),
        },
        "total_modules_built": len(comp_manifests),
        "total_2d_views_extracted": tot_views,
        "total_a1_sheets_packed": len(a1_sheets),
        "total_modeled_concrete_m3": tot_conc,
        "total_modeled_steel_kg": tot_steel,
        "unified_bbs_csv": str(bbs_csv),
        "a1_sheets": a1_sheets,
        "modules_summary": {
            k: {
                "all_pass": m["all_pass"], "concrete_m3": m["total_concrete_m3"],
                "steel_kg": m["total_steel_kg"], "protrusions": m["qa_3d"]["protrusions_count"],
                "clashes": m["qa_3d"]["clashes_count"], "views": len(m["views"]),
            }
            for k, m in comp_manifests.items()
        },
        "all_pass": bool(all_pass and all(s.get("audit_errors", 0) == 0 for s in a1_sheets)),
    }
    (out_dir / "00_UNIFIED_BRIDGE_MANIFEST.json").write_text(json.dumps(master_out, indent=2), encoding="utf-8")
    print(f"[4/4] DONE -> {out_dir}")
    print(f"      Modules={len(comp_manifests)} | Views={tot_views} | A1 Sheets={len(a1_sheets)} | Conc={tot_conc} m3 | Steel={tot_steel} kg | ALL_PASS={master_out['all_pass']}")
    return master_out


def main() -> None:
    ap = argparse.ArgumentParser(description="Run bridge-gfc-suite v4.0 directly from design-line-smart-bridge-v2 Handover ZIP")
    ap.add_argument("zip_path", help="Path to App Handover ZIP (v7.x or v8.0)")
    ap.add_argument("--out-dir", required=True, help="Output folder")
    ap.add_argument("--allow-advisory", action="store_true", help="Proceed even if App Level-1 gate has FAIL zones")
    ap.add_argument("--pack-sheet", action="store_true", help="Pack Layer-3 Consultant A1 GFC Sheets + GAD Sheet")
    ap.add_argument("--show-stone-pitching", action="store_true", help="Include approach stone pitching on GAD (default OFF per K-298)")
    ap.add_argument("--dpi", type=int, default=240)
    args = ap.parse_args()
    out = run_v4_handover_pipeline(
        Path(args.zip_path), Path(args.out_dir),
        allow_advisory=args.allow_advisory,
        pack_sheet=args.pack_sheet,
        show_stone_pitching=args.show_stone_pitching,
        dpi=args.dpi,
    )
    if not out["all_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
