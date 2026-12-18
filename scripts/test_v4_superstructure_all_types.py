# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`scripts/test_v4_superstructure_all_types.py`)
Automated 3D + 2D Stress Test for `3D-CMP-02` (PSC I-Girder), `3D-CMP-03` (Steel Composite Plate Girder),
and `3D-CMP-04` (Multi-Cell RCC Box Culvert w/ 45° Corner Haunches)!
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from components_3d.cmp3d_02_psc_igirder import run_cmp3d_02_suite
from components_3d.cmp3d_03_steel_composite import run_cmp3d_03_suite
from components_3d.cmp3d_04_box_culvert import run_cmp3d_04_suite


def main() -> None:
    out_root = Path(r"C:\Users\LAPTOP PC\Downloads\Bridge_GFC_v4_SuperTypes_Proof_2026-12-18")
    out_root.mkdir(parents=True, exist_ok=True)

    results = {}
    cases = [
        ("01_PSC_IGirder_30m_4Cables", run_cmp3d_02_suite, {"span_cc_m": 30.0, "n_cables": 4}),
        ("02_Steel_Composite_25m_4G", run_cmp3d_03_suite, {"span_cc_m": 25.0, "n_girders": 4}),
        ("03_Box_Culvert_2Cell_4x3p5m", run_cmp3d_04_suite, {"n_cells": 2, "clear_span_mm": 4000.0, "clear_height_mm": 3500.0}),
    ]
    overall = True
    for name, fn, ov in cases:
        man = fn(ov, out_root / name, dpi=220)
        qa = man["qa_3d"]
        v_ok = sum(1 for v in man["views"] if v["qa"]["qa_pass"])
        results[name] = {
            "all_pass": man["all_pass"],
            "bars": qa["total_bars_checked"],
            "protrusions": qa["protrusions_count"],
            "clashes": qa["clashes_count"],
            "clashes_by_pair": qa["clashes_by_pair"],
            "protrusions_sample": qa["protrusions_sample"][:4],
            "views_pass": f"{v_ok}/{len(man['views'])}",
            "concrete_m3": man["total_concrete_m3"],
            "steel_kg": man["total_steel_kg"],
        }
        overall = overall and bool(man["all_pass"])
        print(
            f"[{name}] PASS={man['all_pass']} | bars={qa['total_bars_checked']} | "
            f"prot={qa['protrusions_count']} | clash={qa['clashes_count']} {qa['clashes_by_pair']} | "
            f"views={v_ok}/{len(man['views'])} | conc={man['total_concrete_m3']} m3 | steel={man['total_steel_kg']} kg"
        )
        if qa["protrusions_sample"]:
            print("   PROT SAMPLE:", qa["protrusions_sample"][:3])
        if qa["clashes_sample"]:
            print("   CLASH SAMPLE:", qa["clashes_sample"][:3])
        for v in man["views"]:
            if not v["qa"]["qa_pass"]:
                print("   VIEW FAIL:", v["view_id"], v["qa"])

    (out_root / "00_SUPERTYPES_STRESS_SUMMARY.json").write_text(
        json.dumps({"overall_pass": overall, "results": results}, indent=2), encoding="utf-8"
    )
    print(f"=== SUPERSTRUCTURE ALL-TYPES OVERALL_PASS = {overall} ===")
    if not overall:
        sys.exit(1)


if __name__ == "__main__":
    main()
