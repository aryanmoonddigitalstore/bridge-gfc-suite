# -*- coding: utf-8 -*-
"""Single-Command End-to-End Orchestrator & 4-Gate QA Verifier (`bridge-gfc-suite` v2.3).

Pipeline:
  design-line-smart-bridge-v2 Handover ZIP/JSON (`POST /api/midas/steel-report/json`)
    -> Stage 0: Ingest, Permutation Detection & IS:1786 Auto-Sizing (`00_Handover_Normalized/`)
    -> Stage 1A: Pure 1:1 mm Sheet-Independent Floating Components (`01_Components/`)
    -> Stage 1B: Dynamically Combined ISO A1/A3 GFC Sheets + Vector IS:2502 BBS (`02_Combined_GFC_Sheets/`)
    -> Stage 2: Final Consultant Design Calculation Report .DOCX + .PDF (`03_Design_Report/`)
    -> Stage 3: Final Master-BBS-Synced Detailed BOQ & Cost Estimate .XLSX + .PDF (`04_Estimate_BOQ/`)
    -> Stage 4: Strict 4-Gate Bidirectional QA Audit (`05_QA_Report/QA_VERIFICATION_REPORT.json`)
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

import ezdxf

SKILL_DIR = Path(__file__).resolve().parent.parent
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))

from scripts.build_v2_report_and_estimate import build_report_and_estimate
from scripts.component_sheet_composer import compose_all_components_and_sheets
from scripts.ingest_v2_handover import ingest_v2_handover, load_handover_input

FORBIDDEN_LEAK_TOKENS = ("KOTLI", "KATRA", "REASI J&K", "FE-415", "SDO MICADA", "SDONARWANACAD", "STANDALONE_IRC_FEA")


def run_qa_gates(out_root: Path, master_bbs: dict[str, Any], rep_boq: dict[str, Any]) -> dict[str, Any]:
    """Run strict 4-Gate QA check across all generated DXF, LSP, BBS, Report & BOQ deliverables."""
    issues: list[str] = []

    # --- GATE 1: DXF Integrity, $LWDISPLAY=0, Zero Dark RGB / Outlawed ACI 2, Zero Reference Leaks ---
    dxf_files = sorted(list((out_root / "01_Components").rglob("*.dxf")) + list((out_root / "02_Combined_GFC_Sheets").glob("*.dxf")))
    dxf_checked = 0
    total_dxf_errors = 0
    dark_rgb_leaks = 0
    yellow_aci2_leaks = 0
    loose_line_entities = 0
    ref_leaks: list[str] = []

    for dp in dxf_files:
        dxf_checked += 1
        doc = ezdxf.readfile(str(dp))
        aud = doc.audit()
        if aud.errors:
            total_dxf_errors += len(aud.errors)
            issues.append(f"Gate1 DXF audit errors ({len(aud.errors)}) in {dp.name}")
        if int(doc.header.get("$LWDISPLAY", 1)) != 0:
            issues.append(f"Gate1 $LWDISPLAY != 0 in {dp.name}")
        for ly in doc.layers:
            if ly.dxf.name != "0" and int(ly.color) == 2:
                yellow_aci2_leaks += 1
        for ent in doc.modelspace():
            if ent.dxftype() == "LINE":
                loose_line_entities += 1
            if int(ent.dxf.get("color", 256)) == 2:
                yellow_aci2_leaks += 1
            tc = ent.dxf.get("true_color", None)
            if tc is not None:
                r = (tc >> 16) & 0xFF
                g = (tc >> 8) & 0xFF
                b = tc & 0xFF
                if (0.299 * r + 0.587 * g + 0.114 * b) < 95.0:
                    dark_rgb_leaks += 1
            if ent.dxftype() in ("TEXT", "MTEXT"):
                tval = (ent.dxf.text if ent.dxftype() == "TEXT" else ent.text).upper()
                for tok in FORBIDDEN_LEAK_TOKENS:
                    if tok in tval:
                        ref_leaks.append(f"{dp.name}:{tok}")
    if dark_rgb_leaks > 0:
        issues.append(f"Gate1 Dark TrueColor RGB leaks detected: {dark_rgb_leaks}")
    if yellow_aci2_leaks > 0:
        issues.append(f"Gate1 Outlawed low-contrast yellow ACI 2 detected: {yellow_aci2_leaks}")
    if loose_line_entities > 0:
        issues.append(f"Gate1 Loose LINE entities detected (must be LWPOLYLINE per K-281): {loose_line_entities}")
    if ref_leaks:
        issues.append(f"Gate1 Reference/Identity leaks detected: {ref_leaks[:5]}")

    # --- GATE 2: AutoLISP (.lsp) Parity, Parenthesis Balance & OSNAP/LWDISPLAY Guards ---
    lsp_checked = 0
    for dp in dxf_files:
        lp = dp.with_suffix(".lsp")
        if not lp.exists():
            issues.append(f"Gate2 Missing companion AutoLISP file for {dp.name}")
            continue
        txt = lp.read_text(encoding="utf-8", errors="replace")
        lsp_checked += 1
        depth = 0
        for ln in txt.splitlines():
            in_str = False
            esc = False
            for ch in ln:
                if esc:
                    esc = False
                    continue
                if ch == "\\":
                    esc = True
                    continue
                if ch == '"':
                    in_str = not in_str
                    continue
                if not in_str:
                    if ch == ";":
                        break
                    if ch == "(":
                        depth += 1
                    elif ch == ")":
                        depth -= 1
        if depth != 0:
            issues.append(f"Gate2 Unbalanced code parentheses (delta={depth}) in {lp.name}")
        if '(setvar "OSMODE" 0)' not in txt or '(setvar "LWDISPLAY" 0)' not in txt:
            issues.append(f"Gate2 Missing OSMODE/LWDISPLAY guard in {lp.name}")

    # --- GATE 3: Bidirectional View <-> Schedule Parity (K-139 / K-285) & Ast_prov >= Ast_req ---
    uncalled_map: dict[str, list[str]] = {}
    unscheduled_map: dict[str, list[str]] = {}
    for sh in master_bbs.get("sheets") or []:
        unc = sh.get("uncalled_bbs_marks") or []
        uns = sh.get("unscheduled_called_marks") or []
        if unc:
            uncalled_map[sh["sheet_id"]] = unc
            issues.append(f"Gate3 Uncalled scheduled marks on {sh['sheet_id']}: {unc}")
        if uns:
            unscheduled_map[sh["sheet_id"]] = uns
            issues.append(f"Gate3 Unscheduled view callout marks on {sh['sheet_id']}: {uns}")
    deficit_rows = [c for c in (master_bbs.get("compliance_rows") or []) if str(c.get("status", "")).upper() != "PASS"]
    if deficit_rows:
        issues.append(f"Gate3 {len(deficit_rows)} compliance row(s) have Ast_prov < Ast_req")

    # --- GATE 4: Cross-Document Quantity Reconciliation (Drawings == Report == BOQ) ---
    tot_bbs = master_bbs["totals"]
    boq = rep_boq["boq"]
    rep = rep_boq["report"]
    if abs(tot_bbs["hysd_rebar_mt"] - boq["reconciled_hysd_rebar_mt"]) > 0.002:
        issues.append(f"Gate4 HYSD Rebar MT mismatch: BBS={tot_bbs['hysd_rebar_mt']} vs BOQ={boq['reconciled_hysd_rebar_mt']}")
    if abs(tot_bbs["structural_steel_mt"] - boq["reconciled_structural_steel_mt"]) > 0.002:
        issues.append(f"Gate4 Structural Steel MT mismatch: BBS={tot_bbs['structural_steel_mt']} vs BOQ={boq['reconciled_structural_steel_mt']}")
    if abs(tot_bbs["pt_strands_mt"] - boq["reconciled_pt_strands_mt"]) > 0.002:
        issues.append(f"Gate4 PT Strands MT mismatch: BBS={tot_bbs['pt_strands_mt']} vs BOQ={boq['reconciled_pt_strands_mt']}")
    for req_file in [rep["docx"], rep["pdf"], boq["xlsx"], boq["pdf"]]:
        p = Path(req_file)
        if not p.exists() or p.stat().st_size < 1000:
            issues.append(f"Gate4 Missing or empty deliverable: {p.name}")

    qa_report = {
        "schema_version": "bridge_qa_v2.3",
        "verified_at": dt.datetime.now().isoformat(timespec="seconds"),
        "all_gates_pass": len(issues) == 0,
        "gate_1_dxf": {
            "files_checked": dxf_checked,
            "dxf_errors": total_dxf_errors,
            "dark_rgb_leaks": dark_rgb_leaks,
            "yellow_aci2_leaks": yellow_aci2_leaks,
            "loose_line_entities": loose_line_entities,
            "ref_leaks": len(ref_leaks),
        },
        "gate_2_lsp": {"files_checked": lsp_checked},
        "gate_3_bbs_and_compliance": {
            "total_bbs_rows": tot_bbs["total_bbs_rows"],
            "uncalled_marks_by_sheet": uncalled_map,
            "unscheduled_marks_by_sheet": unscheduled_map,
            "deficit_rows": len(deficit_rows),
        },
        "gate_4_sync": {
            "hysd_rebar_mt": tot_bbs["hysd_rebar_mt"],
            "structural_steel_mt": tot_bbs["structural_steel_mt"],
            "pt_strands_mt": tot_bbs["pt_strands_mt"],
            "concrete_m3": boq["reconciled_concrete_m3"],
            "grand_total_lakhs": boq["grand_total_lakhs"],
        },
        "issues": issues,
    }
    qa_dir = out_root / "05_QA_Report"
    qa_dir.mkdir(parents=True, exist_ok=True)
    (qa_dir / "QA_VERIFICATION_REPORT.json").write_text(json.dumps(qa_report, indent=2, ensure_ascii=False), encoding="utf-8")
    return qa_report


def run_complete_suite(
    handover_json: Path,
    out_root: Path,
    *,
    paper: str = "A1",
    style_id: str = "design_line_consultant_a1",
    sor_name: str = "haryana_hsr_ch27",
    client_name: str = "PUBLIC WORKS DEPARTMENT / CLIENT",
    consultant_name: str = "AAKLAN INFRA CONSULTANCY",
    drg_prefix: str = "DL-BRG",
    combine_spec: str = "",
    dpi: int = 180,
) -> dict[str, Any]:
    out_root.mkdir(parents=True, exist_ok=True)

    norm_dir = out_root / "00_Handover_Normalized"
    norm_dir.mkdir(parents=True, exist_ok=True)
    raw, pack_meta = load_handover_input(handover_json, extract_dir=norm_dir / "source_handover_pack")
    norm = ingest_v2_handover(raw, client_name=client_name, consultant_name=consultant_name)
    norm["source_handover_pack"] = pack_meta
    norm_p = norm_dir / "normalized_bridge_project.json"
    norm_p.write_text(json.dumps(norm, indent=2, ensure_ascii=False), encoding="utf-8")

    master_bbs = compose_all_components_and_sheets(
        norm,
        out_root,
        paper=paper,
        style_id=style_id,
        drg_prefix=drg_prefix,
        combine_spec=combine_spec,
        render_dpi=dpi,
    )

    rep_boq = build_report_and_estimate(norm, master_bbs, out_root, sor_name=sor_name)
    qa = run_qa_gates(out_root, master_bbs, rep_boq)

    return {
        "ok": qa["all_gates_pass"],
        "input_kind": pack_meta["input_kind"],
        "project_name": norm["project_meta"]["project_name"],
        "bridge_type": norm["bridge_summary"].get("bridge_type"),
        "steel_extent_zones_loaded": len(norm.get("steel_requirement_extents_3d") or []),
        "pre_rendered_3d_views_available": len(pack_meta.get("views_png") or []),
        "normalized_json": str(norm_p),
        "components_built": [c["component_id"] for c in master_bbs["components"]],
        "sheets_built": [s["sheet_id"] for s in master_bbs["sheets"]],
        "master_bbs_totals": master_bbs["totals"],
        "report": rep_boq["report"],
        "boq_summary": {
            "sor": rep_boq["boq"]["sor_schedule"],
            "grand_total_lakhs": rep_boq["boq"]["grand_total_lakhs"],
            "grand_total_crores": rep_boq["boq"]["grand_total_crores"],
            "cost_per_sqm_inr": rep_boq["boq"]["cost_per_sqm_inr"],
            "xlsx": rep_boq["boq"]["xlsx"],
            "pdf": rep_boq["boq"]["pdf"],
        },
        "qa": qa,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Run Complete bridge-gfc-suite v2.3 Pipeline (Handover ZIP/JSON -> Components -> GFC Sheets -> Report -> BOQ -> 4-Gate QA)")
    ap.add_argument("handover_json", help="Path to design-line-smart-bridge-v2 Complete Handover .ZIP Pack OR Handover .JSON")
    ap.add_argument("out_root", help="Output deliverable directory")
    ap.add_argument("--paper", default="A1", choices=["A0", "A1", "A2", "A3"])
    ap.add_argument("--style", default="design_line_consultant_a1")
    ap.add_argument("--sor", default="haryana_hsr_ch27", choices=["haryana_hsr_ch27", "jk_jammu_sor_2022_24"])
    ap.add_argument("--client", default="PUBLIC WORKS DEPARTMENT / CLIENT")
    ap.add_argument("--consultant", default="AAKLAN INFRA CONSULTANCY")
    ap.add_argument("--prefix", default="DL-BRG")
    ap.add_argument("--combine", default="", help="Optional custom sheet grouping e.g. 'gad_main;pier_cap_shaft+pier_foundation'")
    ap.add_argument("--dpi", type=int, default=180)
    args = ap.parse_args()

    res = run_complete_suite(
        Path(args.handover_json),
        Path(args.out_root),
        paper=args.paper,
        style_id=args.style,
        sor_name=args.sor,
        client_name=args.client,
        consultant_name=args.consultant,
        drg_prefix=args.prefix,
        combine_spec=args.combine,
        dpi=args.dpi,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    if not res["ok"]:
        sys.exit(2)


if __name__ == "__main__":
    main()
