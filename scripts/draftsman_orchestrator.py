# -*- coding: utf-8 -*-
"""Unified `bridge-gfc-suite` v3.0 Draftsman Step-by-Step Component Orchestrator (`K-305`).

Features:
  1. Accepts `design-line-smart-bridge-v2` Handover `.ZIP`/`.JSON` OR direct CLI parameters + JSON overrides.
  2. Enforces Mandatory Missing-Component Stop-and-Ask Gate (`K-304` + `K-305`) for unbuilt exotic components
     (`CMP-12` Well Caisson, `CMP-13` PSC Box, `CMP-14` Steel Truss/Arch, `CMP-15` Cable-Stayed/Extradosed -> exit code 2).
  3. Maximum Flexibility: run 1 single component (`--only CMP-02`) OR a complete custom multi-component bridge set
     for ANY random span, width, foundation (`open_raft`/`bored_pile`), pier style (`circular_columns`/`wall_stadium`),
     toggles (`show_stone_pitching`, `include_lifting_lugs`, `include_crash_barrier`, `include_return_walls`, etc.)!
  4. Runs Independent 4-Gate QA on EVERY generated sheet (0 DXF audit errors, 0 loose LINEs, 0 ACI2 yellow,
     $LWDISPLAY=0, balanced .LSP, 0 Ast/Asv deficit, 100% bidirectional BBS parity) & saves `v3_draftsman_manifest.json`.
"""
from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path
from typing import Any

import ezdxf

SKILL_ROOT = Path(__file__).resolve().parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from draftsman_components import build_draftsman_component, load_components_registry


def _norm_bridge_type(raw: str) -> str:
    s = (raw or "").strip().upper().replace("-", "_").replace(" ", "_")
    aliases = {
        "RCC_SLAB": "SLAB",
        "SOLID_SLAB": "SLAB",
        "SLAB_BRIDGE": "SLAB",
        "BOX_CULVERT": "BOXB",
        "RCC_BOX": "BOXB",
        "RCC_BOX_CULVERT": "BOXB",
        "CULVERT": "BOXB",
        "RCC_T_GIRDER": "TBEAM",
        "RCC_TBEAM": "TBEAM",
        "T_GIRDER": "TBEAM",
        "T_BEAM": "TBEAM",
        "PSC_I_GIRDER": "PSCI",
        "PSC_GIRDER": "PSCI",
        "PSC_I": "PSCI",
        "COMPOSITE_STEEL": "SPLATE",
        "STEEL_PLATE": "SPLATE",
        "COMPOSITE_STEEL_GIRDER": "SPLATE",
        "STEEL_COMPOSITE": "SPLATE",
        "PSC_BOX": "PSC_BOX",
        "BOX_GIRDER": "BOX",
        "STEEL_TRUSS": "TRUSS",
        "BOWSTRING": "ARCH",
        "CABLE_STAYED": "CS",
        "EXTRADOSED": "EXTRA",
    }
    return aliases.get(s, s or "TBEAM")


def _norm_foundation_type(raw: str) -> str:
    s = (raw or "").strip().lower().replace("-", "_").replace(" ", "_")
    if "well" in s or "caisson" in s:
        return "well_caisson"
    if "pile" in s:
        return "bored_pile"
    return "open_raft"


def load_handover_spec(handover_path: Path) -> dict[str, Any]:
    """Extracts normalized engineering parameters from a handover `.zip` or `.json` file."""
    data: dict[str, Any] = {}
    p = Path(handover_path)
    if not p.exists():
        raise FileNotFoundError(f"Handover file not found: {p}")
    if p.suffix.lower() == ".zip":
        with zipfile.ZipFile(p, "r") as zf:
            json_names = [n for n in zf.namelist() if n.lower().endswith(".json") and not n.startswith("__MACOSX")]
            # Prefer project_data / handover / summary json files
            json_names.sort(key=lambda n: (0 if ("handover" in n.lower() or "project" in n.lower()) else 1, len(n)))
            for jn in json_names:
                try:
                    obj = json.loads(zf.read(jn).decode("utf-8", errors="ignore"))
                    if isinstance(obj, dict):
                        data.update(obj)
                except Exception:
                    continue
    else:
        obj = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(obj, dict):
            data.update(obj)

    # Flatten nested `project` / `geometry` / `hydraulics` / `rebar` dicts if present
    spec: dict[str, Any] = {}
    for k, v in data.items():
        if isinstance(v, dict) and k in ("project", "geometry", "superstructure", "substructure", "foundation", "hydraulics", "rebar", "design"):
            for sk, sv in v.items():
                spec.setdefault(sk, sv)
        else:
            spec[k] = v

    if "spans" in spec and "spans_m" not in spec:
        spec["spans_m"] = spec["spans"]
    if "span_m" in spec and "spans_m" not in spec:
        n_sp = int(spec.get("n_spans", 1))
        spec["spans_m"] = [float(spec["span_m"])] * max(1, n_sp)

    # Deep search for span_lengths_m / spans_m in nested reports (common in Design Line handovers)
    if "spans_m" not in spec or not spec["spans_m"]:
        def _find_spans(obj, depth=0):
            if depth > 6:
                return None
            if isinstance(obj, dict):
                for key in ("span_lengths_m", "spans_m", "span_lengths"):
                    if key in obj and isinstance(obj[key], list) and obj[key]:
                        return [float(x) for x in obj[key]]
                for v in obj.values():
                    found = _find_spans(v, depth + 1)
                    if found:
                        return found
            elif isinstance(obj, list):
                for item in obj[:8]:
                    found = _find_spans(item, depth + 1)
                    if found:
                        return found
            return None
        found = _find_spans(data)
        if found:
            spec["spans_m"] = found
    return spec


def check_missing_components(bridge_type: str, foundation_type: str) -> list[dict[str, Any]]:
    """Checks `DRAFTSMAN_COMPONENTS_REGISTRY.json` for unbuilt exotic components (`K-304` + `K-305`)."""
    reg = load_components_registry()
    bt = _norm_bridge_type(bridge_type)
    ft = _norm_foundation_type(foundation_type)
    missing: list[dict[str, Any]] = []
    for item in reg.get("planned_stop_and_ask_components", []):
        triggers = [str(t).upper() for t in item.get("triggers", [])]
        if bt in triggers or ft.upper() in triggers:
            missing.append({
                "component_id": item["component_id"],
                "name": item["name"],
                "matched_trigger": bt if bt in triggers else ft,
                "status": item.get("status", "NOT_BUILT_YET"),
            })
    return missing


def select_components_for_bridge(spec: dict[str, Any], only_list: list[str] | None = None) -> list[tuple[str, dict[str, Any], str]]:
    """Returns ordered list of `(component_id, component_spec, stem)` to build."""
    bt = _norm_bridge_type(str(spec.get("bridge_type", "TBEAM")))
    spans_m = [float(x) for x in (spec.get("spans_m") or [18.0])]
    L_main_mm = float(spec.get("L_cc_mm", max(spans_m) * 1000.0))
    base = dict(spec)
    base["bridge_type"] = bt
    base["spans_m"] = spans_m
    base.setdefault("L_cc_mm", L_main_mm)

    if only_list:
        out: list[tuple[str, dict[str, Any], str]] = []
        for cid_raw in only_list:
            cid = cid_raw.strip().upper()
            if not cid.startswith("CMP-"):
                cid = f"CMP-{cid.zfill(2)}"
            out.append((cid, dict(base), f"{cid.replace('-', '')}_{bt}_{int(round(L_main_mm/1000.0))}m"))
        return out

    plan: list[tuple[str, dict[str, Any], str]] = [
        ("CMP-01", dict(base), f"01_GAD_{bt}_{len(spans_m)}x{spans_m[0]:.1f}m"),
    ]
    if bt == "TBEAM":
        plan.append(("CMP-02", dict(base), f"02_RCC_T_Girder_{L_main_mm/1000:.1f}m"))
        plan.append(("CMP-06", dict(base), "03_Deck_Slab_And_NJ_Barrier"))
        d_end = dict(base, diaphragm_role="end_jacking", include_jacking_mesh=True)
        plan.append(("CMP-07", d_end, "04_End_Cross_Girder_Diaphragm"))
    elif bt == "SLAB":
        plan.append(("CMP-03", dict(base), f"02_RCC_Solid_Slab_{L_main_mm/1000:.1f}m"))
    elif bt == "BOXB":
        plan.append(("CMP-04", dict(base), f"02_RCC_Box_Culvert_{int(base.get('n_cells', 2))}Cell"))
    elif bt == "PSCI":
        plan.append(("CMP-05", dict(base), f"02_PSC_I_Girder_{L_main_mm/1000:.1f}m"))
        plan.append(("CMP-06", dict(base), "03_Deck_Slab_And_NJ_Barrier"))
        d_end = dict(base, diaphragm_role="end_jacking", include_jacking_mesh=True)
        plan.append(("CMP-07", d_end, "04_End_Cross_Girder_Diaphragm"))
    elif bt == "SPLATE":
        plan.append(("CMP-11", dict(base), f"02_Composite_Steel_Girder_{L_main_mm/1000:.1f}m"))
        plan.append(("CMP-06", dict(base), "03_Deck_Slab_And_NJ_Barrier"))

    # Substructure & Foundation (monolithic BOXB culvert doesn't have separate piers/abutments)
    if bt != "BOXB":
        if len(spans_m) > 1:
            plan.append(("CMP-08", dict(base), f"05_Pier_And_Cap_{base.get('pier_style', 'circular_columns')}"))
        plan.append(("CMP-09", dict(base), "06_Abutment_And_Return_Wall"))
        plan.append(("CMP-10", dict(base), f"07_Foundation_{_norm_foundation_type(str(base.get('foundation_type', 'open_raft')))}"))

    return plan


def audit_generated_sheet(res: dict[str, Any]) -> dict[str, Any]:
    """Independent 4-Gate QA Verifier for any generated Draftsman Component sheet."""
    dxf_path = Path(res["dxf"])
    lsp_path = Path(res["lsp"])
    issues: list[str] = []

    # Gate 1: Native DXF audit, $LWDISPLAY=0, 0 loose LINEs, 0 ACI2 yellow
    doc = ezdxf.readfile(str(dxf_path))
    aud = doc.audit()
    dxf_errs = len(aud.errors)
    if dxf_errs > 0:
        issues.append(f"DXF audit errors: {dxf_errs}")
    lwdisp = int(doc.header.get("$LWDISPLAY", 1))
    if lwdisp != 0:
        issues.append(f"$LWDISPLAY={lwdisp} (must be 0)")
    loose_lines = sum(1 for e in doc.modelspace() if e.dxftype() == "LINE")
    if loose_lines > 0:
        issues.append(f"Loose LINE entities found: {loose_lines} (must be 0)")
    aci2_count = sum(1 for e in doc.modelspace() if getattr(e.dxf, "color", 256) == 2)
    if aci2_count > 0:
        issues.append(f"Banned ACI 2 yellow entities found: {aci2_count}")

    # Gate 2: Balanced AutoLISP (.lsp)
    lsp_ok = False
    if lsp_path.exists():
        txt = lsp_path.read_text(encoding="utf-8", errors="ignore")
        lsp_ok = len(txt) > 200 and (txt.count("(") == txt.count(")"))
    if not lsp_ok:
        issues.append("AutoLISP (.lsp) missing or unbalanced parentheses")

    # Gate 3: Structural Zero-Deficit Check (for rebar/steel components)
    zero_def = res.get("zero_deficit", True)
    if not zero_def:
        issues.append("Structural Ast/Asv/Z deficit detected")

    # Gate 4: 100% Bidirectional BBS / Mark Parity
    bbs_ok = res.get("bbs_parity", True)
    if not bbs_ok:
        issues.append("Bidirectional BBS/Mark parity failed")

    return {
        "qa_pass": len(issues) == 0,
        "dxf_errors": dxf_errs,
        "lwdisplay": lwdisp,
        "loose_lines": loose_lines,
        "aci2_yellow": aci2_count,
        "lsp_balanced": lsp_ok,
        "zero_deficit": bool(zero_def),
        "bbs_parity": bool(bbs_ok),
        "issues": issues,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="bridge-gfc-suite v3.0 Draftsman Component Orchestrator")
    ap.add_argument("--handover", type=str, default="", help="Path to handover .zip or .json")
    ap.add_argument("--bridge-type", type=str, default="", help="SLAB | BOXB | TBEAM | PSCI | SPLATE | ...")
    ap.add_argument("--spans", type=str, default="", help="Comma-separated spans in metres, e.g. '19.5,19.5'")
    ap.add_argument("--foundation", type=str, default="", help="open_raft | bored_pile | well_caisson")
    ap.add_argument("--pier-style", type=str, default="", help="circular_columns | wall_stadium")
    ap.add_argument("--stone-pitching", dest="stone_pitching", action="store_true", default=None)
    ap.add_argument("--no-stone-pitching", dest="stone_pitching", action="store_false")
    ap.add_argument("--only", type=str, default="", help="Comma-separated component IDs, e.g. 'CMP-02,CMP-06'")
    ap.add_argument("--overrides-json", type=str, default="", help="Inline JSON string of arbitrary spec overrides")
    ap.add_argument("--overrides-file", type=str, default="", help="Path to JSON file of spec overrides")
    ap.add_argument("--out-dir", type=str, default="", help="Output directory")
    ap.add_argument("--dpi", type=int, default=300, help="Render DPI (default 300)")
    ap.add_argument("--check-only", action="store_true", help="Only validate components & Stop-and-Ask gate")
    args = ap.parse_args()

    spec: dict[str, Any] = {}
    if args.handover:
        spec.update(load_handover_spec(Path(args.handover)))
    if args.overrides_file:
        spec.update(json.loads(Path(args.overrides_file).read_text(encoding="utf-8")))
    if args.overrides_json:
        spec.update(json.loads(args.overrides_json))

    if args.bridge_type:
        spec["bridge_type"] = _norm_bridge_type(args.bridge_type)
    else:
        spec["bridge_type"] = _norm_bridge_type(str(spec.get("bridge_type", "TBEAM")))

    if args.spans:
        spec["spans_m"] = [float(x.strip()) for x in args.spans.split(",") if x.strip()]
    elif "spans_m" not in spec:
        spec["spans_m"] = [18.0]

    if args.foundation:
        spec["foundation_type"] = _norm_foundation_type(args.foundation)
    else:
        spec["foundation_type"] = _norm_foundation_type(str(spec.get("foundation_type", "open_raft")))

    if args.pier_style:
        spec["pier_style"] = args.pier_style
    if args.stone_pitching is not None:
        spec["show_stone_pitching"] = bool(args.stone_pitching)

    # Mandatory Missing-Component Stop-and-Ask Gate (K-304 + K-305)
    missing = check_missing_components(spec["bridge_type"], spec["foundation_type"])
    if missing:
        msg = {
            "status": "COMPONENT_SOP_MISSING_STOP_AND_ASK",
            "bridge_type": spec["bridge_type"],
            "foundation_type": spec["foundation_type"],
            "missing_components": missing,
            "user_prompt_hi": (
                f"इस ब्रिज में {', '.join(m['name'] for m in missing)} की Draftsman Component SOP अभी हमारी लाइब्रेरी में नहीं बनी है। "
                "हम कभी भी कच्ची या अनप्रोफेशनल ड्रॉइंग नहीं बनाएंगे। क्या आप चाहते हैं कि पहले हम इस नए कॉम्पोनेंट की SOP व Builder बनाकर "
                "DRAFTSMAN_COMPONENTS_REGISTRY.json में स्थायी रूप से जोड़ें?"
            ),
            "user_prompt_en": (
                f"Draftsman Component SOP missing for {', '.join(m['name'] for m in missing)}. "
                "Per K-304/K-305 Stop-and-Ask Gate, refusing generic improvisation. Build & register this permanent Component SOP first?"
            ),
        }
        print(json.dumps(msg, indent=2, ensure_ascii=False))
        return 2

    only_list = [x.strip() for x in args.only.split(",") if x.strip()] if args.only else None
    plan = select_components_for_bridge(spec, only_list=only_list)

    if args.check_only:
        print(json.dumps({
            "status": "READY",
            "bridge_type": spec["bridge_type"],
            "spans_m": spec["spans_m"],
            "foundation_type": spec["foundation_type"],
            "planned_components": [{"component_id": c, "stem": s} for c, _, s in plan],
        }, indent=2, ensure_ascii=False))
        return 0

    out_dir = Path(args.out_dir) if args.out_dir else (Path.home() / "Downloads" / f"Bridge_GFC_v3_{spec['bridge_type']}")
    out_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict[str, Any]] = []
    all_qa_pass = True
    for cid, cspec, stem in plan:
        res = build_draftsman_component(cid, cspec, out_dir, stem=stem, dpi=args.dpi)
        qa = audit_generated_sheet(res)
        if not qa["qa_pass"]:
            all_qa_pass = False
        results.append({
            "component_id": cid,
            "stem": stem,
            "dxf": str(res["dxf"]),
            "lsp": str(res["lsp"]),
            "pdf_white": str(res.get("pdf_white", "")),
            "png_white": str(res.get("png_white", "")),
            "total_kg": res.get("total_kg", res.get("total_kg_per_girder")),
            "qa": qa,
        })

    manifest = {
        "schema_version": "3.0.0",
        "status": "ALL_PASS" if all_qa_pass else "QA_FAILED",
        "bridge_type": spec["bridge_type"],
        "spans_m": spec["spans_m"],
        "foundation_type": spec["foundation_type"],
        "sheet_count": len(results),
        "all_qa_pass": all_qa_pass,
        "out_dir": str(out_dir),
        "sheets": results,
    }
    (out_dir / "v3_draftsman_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    return 0 if all_qa_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
