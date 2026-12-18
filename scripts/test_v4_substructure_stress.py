# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 — Automated Substructure & Foundation Stress Test (`3D-CMP-05`, `06`, `07` — `K-309`)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from components_3d.cmp3d_05_pier_cap import run_cmp3d_05_suite
from components_3d.cmp3d_06_abutment import run_cmp3d_06_suite
from components_3d.cmp3d_07_foundation import run_cmp3d_07_suite


def main() -> None:
    out_root = Path(r"C:\Users\LAPTOP PC\Downloads\Bridge_GFC_v4_Substructure_Proof_2026-12-18")
    out_root.mkdir(parents=True, exist_ok=True)

    runs = [
        ("01_Pier_Circular_2Col", run_cmp3d_05_suite, {"pier_type": "circular_columns", "n_cols": 2}),
        ("02_Pier_Wall_Cutwater", run_cmp3d_05_suite, {"pier_type": "wall_cutwater", "wall_straight_len_mm": 7800.0}),
        ("03_Abutment_Dirt_Corbel_RW", run_cmp3d_06_suite, {"include_return_walls": True}),
        ("04_PileCap_2x4_BoredPiles", run_cmp3d_07_suite, {"mode": "pile_cap", "n_piles_long": 2, "n_piles_trans": 4}),
        ("05_OpenFooting_Tapered", run_cmp3d_07_suite, {"mode": "open_footing"}),
    ]

    overall = True
    summary = []
    for name, fn, ov in runs:
        print(f"\n=== SUBSTRUCTURE CASE: {name} ===")
        man = fn(ov, out_root / name, dpi=220)
        q3 = man["qa_3d"]
        print(
            f"  [3D] Conc={man['total_concrete_m3']} m3 | Steel={man['total_steel_kg']} kg ({man['steel_density_kg_m3']} kg/m3) "
            f"| bars={q3['total_bars_checked']} | prot={q3['protrusions_count']} | clash={q3['clashes_count']} | pass={q3['qa_3d_pass']}"
        )
        if q3["protrusions_count"]:
            print(f"    PROT SAMPLE: {q3['protrusions_sample'][:4]}")
        if q3["clashes_count"]:
            print(f"    CLASH PAIRS: {q3['clashes_by_pair']}")
            print(f"    CLASH SAMPLE: {q3['clashes_sample'][:3]}")
        for vr in man["views"]:
            qa = vr["qa"]
            print(
                f"  [2D] {vr['view_id']:28s} (1:{int(qa['effective_scale']):<3d}) | PASS={str(qa['qa_pass']):5s} "
                f"| dxf_err={qa['dxf_errors']} | loose={qa['loose_lines']} | txt_col={qa['text_collisions_count']}"
            )
            if qa["text_collisions_count"]:
                print(f"       TXT COL: {qa['text_collisions_sample']}")
        overall = overall and bool(man["all_pass"])
        summary.append({
            "case": name, "concrete_m3": man["total_concrete_m3"], "steel_kg": man["total_steel_kg"],
            "protrusions": q3["protrusions_count"], "clashes": q3["clashes_count"], "all_pass": man["all_pass"],
        })

    (out_root / "substructure_stress_summary.json").write_text(json.dumps({"overall_pass": overall, "cases": summary}, indent=2), encoding="utf-8")
    print(f"\nSUBSTRUCTURE OVERALL_PASS = {overall}")
    if not overall:
        sys.exit(1)


if __name__ == "__main__":
    main()
