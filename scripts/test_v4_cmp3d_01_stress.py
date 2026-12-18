# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 — Automated Multi-Span, Multi-Girder & Skew Stress Test (`3D-CMP-01`).

Verifies 100% parametric robustness across 3 structurally distinct bridges:
  1. Short Span:  12.0 m, 8.5 m width (7.5 m CW), 3 Girders,  0 deg Square
  2. Standard:    18.0 m, 12.0 m width (11.0 m CW), 4 Girders, 0 deg Square
  3. Long Skew:   24.0 m, 11.5 m width (10.5 m CW), 4 Girders, 20 deg Skew

Every bridge MUST pass ALL 8 Automated Gates across ALL 7 2D Views:
  - IRC:112 Flexural & Shear `0 DEFICIT`
  - 3D Containment `0` Protrusions & `0` Bar-to-Bar Clashes
  - 2D DXF `0` Audit Errors, `0` Loose LINEs, `0` ACI 2, `$LWDISPLAY=0`
  - 2D Text & Bubble Bounding-Box Collision Gate (`text_collisions_count == 0`)
  - K-307 Component Removability (`leaked_excluded_components == []`)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from components_3d.cmp3d_01_tbeam_slab import run_cmp3d_01_suite


STRESS_CASES = [
    (
        "01_Short_12m_3G_Square",
        {"span_cc_m": 12.0, "overall_width_mm": 8500.0, "carriageway_mm": 7500.0, "n_girders": 3, "skew_deg": 0.0},
    ),
    (
        "02_Std_18m_4G_Square",
        {"span_cc_m": 18.0, "overall_width_mm": 12000.0, "carriageway_mm": 11000.0, "n_girders": 4, "skew_deg": 0.0},
    ),
    (
        "03_Long_24m_4G_Skew20",
        {"span_cc_m": 24.0, "overall_width_mm": 11500.0, "carriageway_mm": 10500.0, "n_girders": 4, "skew_deg": 20.0},
    ),
]


def main() -> None:
    ap = argparse.ArgumentParser(description="Run bridge-gfc-suite v4.0 3D-CMP-01 Multi-Span & Skew Stress Test")
    ap.add_argument("--out-root", default=r"C:\Users\LAPTOP PC\Downloads\Bridge_GFC_v4_StressTest_2026-12-18")
    ap.add_argument("--dpi", type=int, default=240)
    args = ap.parse_args()

    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    summary_rows: list[dict] = []
    overall_pass = True

    for case_name, ov in STRESS_CASES:
        print(f"\n=== STRESS CASE: {case_name} ({ov}) ===")
        case_dir = out_root / case_name
        man = run_cmp3d_01_suite(ov, case_dir, dpi=args.dpi, export_step=True)
        qa3 = man["qa_3d"]
        print(
            f"  [3D] D_crown={man['spec']['depth_crown_mm']}mm | sp_g={man['spec']['girder_spacing_mm']}mm "
            f"| Concrete={man['total_concrete_m3']} m3 | Steel={man['total_steel_kg']} kg ({man['steel_density_kg_m3']} kg/m3)"
        )
        print(
            f"  [3D QA] bars={qa3['total_bars_checked']} | protrusions={qa3['protrusions_count']} "
            f"| clashes={qa3['clashes_count']} | low_cover={qa3['low_cover_warnings']} | pass={qa3['qa_3d_pass']}"
        )
        if qa3["protrusions_count"]:
            print(f"    PROTRUSIONS SAMPLE: {qa3['protrusions_sample'][:5]}")
        if qa3["clashes_count"]:
            print(f"    CLASHES BY PAIR: {qa3['clashes_by_pair']}")

        failed_views = []
        for vr in man["views"]:
            qa = vr["qa"]
            print(
                f"  [2D] {vr['view_id']:28s} (1:{int(qa['effective_scale']):<3d}) | PASS={str(qa['qa_pass']):5s} "
                f"| dxf_err={qa['dxf_errors']} | loose={qa['loose_lines']} | txt_col={qa['text_collisions_count']} "
                f"| leaked={len(qa['leaked_excluded_components'])}"
            )
            if qa["text_collisions_count"]:
                print(f"       TEXT COLLISIONS: {qa['text_collisions_sample']}")
            if not qa["qa_pass"]:
                failed_views.append(vr["view_id"])

        overall_pass = overall_pass and bool(man["all_pass"])
        summary_rows.append({
            "case": case_name,
            "overrides": ov,
            "concrete_m3": man["total_concrete_m3"],
            "steel_kg": man["total_steel_kg"],
            "density_kg_m3": man["steel_density_kg_m3"],
            "protrusions": qa3["protrusions_count"],
            "clashes": qa3["clashes_count"],
            "low_cover_warnings": qa3["low_cover_warnings"],
            "failed_views": failed_views,
            "all_pass": man["all_pass"],
        })

    report = {"overall_pass": overall_pass, "cases": summary_rows}
    (out_root / "v4_stress_test_summary.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\n====================================================")
    print(f"STRESS TEST OVERALL_PASS = {overall_pass}")
    print(f"Summary -> {out_root / 'v4_stress_test_summary.json'}")
    print(f"====================================================")
    if not overall_pass:
        sys.exit(1)


if __name__ == "__main__":
    main()
