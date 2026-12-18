# -*- coding: utf-8 -*-
"""Mandatory Stage 0.5 Pre-Flight Template Pack Matcher & Missing-Pack Gate (`bridge-gfc-suite` v2.7 — `K-304`).

Enforces Kapil Sir's Template-Pack-First Engineering Discipline:
  1. Checks if a verified Bridge Template Pack exists for the requested bridge type(s),
     foundation type(s), substructure type(s), and span/width/skew parametric operating envelope.
  2. Supports verified Cross-Pack Composition (e.g. PACK-03 T-Girder Superstructure + PACK-04 Bored Pile Substructure).
  3. If ANY required Template Pack is MISSING or ANY span/geometry falls OUTSIDE the pack's validated
     parametric envelope -> returns `status: "PACK_MISSING_STOP_AND_ASK"` so the skill NEVER improvises
     an unprofessional generic drawing and instead asks the user to create & register a new permanent
     Template Pack first!

Usage:
  python -B scripts/template_pack_matcher.py --bridge-type PSCI --spans 30,30 --foundation bored_pile
  python -B scripts/template_pack_matcher.py --bridge-type SLAB --spans 10 --foundation open_raft
  python -B scripts/template_pack_matcher.py --handover "<Handover_Pack.zip_or_json>"
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[1]
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

PACK_REG_PATH = SKILL_ROOT / "sheet_templates_lib" / "TEMPLATE_PACKS_REGISTRY.json"

BRIDGE_TYPE_ALIASES = {
    "PSCI": "PSCI",
    "PSC_I": "PSCI",
    "PSC_IGIRDER": "PSCI",
    "PSC-I": "PSCI",
    "TBEAM": "TBEAM",
    "T_BEAM": "TBEAM",
    "T-BEAM": "TBEAM",
    "RCC_TBEAM": "TBEAM",
    "RCC_TGIRDER": "TBEAM",
    "T-GIRDER": "TBEAM",
    "SPLATE": "SPLATE",
    "STEEL_COMPOSITE": "SPLATE",
    "COMPOSITE_STEEL": "SPLATE",
    "STEEL_PLATE": "SPLATE",
    "SLAB": "SLAB",
    "SOLID_SLAB": "SLAB",
    "RCC_SLAB": "SLAB",
    "VSLAB": "VSLAB",
    "VOIDED_SLAB": "VSLAB",
    "BOXB": "BOXB",
    "BOX_CULVERT": "BOXB",
    "CULVERT": "BOXB",
    "BOX": "BOX",
    "PSC_BOX": "BOX",
    "TRUSS": "TRUSS",
    "STEEL_TRUSS": "TRUSS",
    "ARCH": "ARCH",
    "BOWSTRING": "ARCH",
    "SBOX": "SBOX",
    "STEEL_BOX": "SBOX",
    "CS": "CS",
    "CABLE_STAYED": "CS",
    "EXTRA": "EXTRA",
    "EXTRADOSED": "EXTRA",
    "SUSP": "SUSP",
}

FOUNDATION_ALIASES = {
    "open": "open_raft",
    "open_raft": "open_raft",
    "open_footing": "open_raft",
    "raft": "open_raft",
    "shallow": "open_raft",
    "pile": "bored_pile",
    "bored_pile": "bored_pile",
    "pile_foundation": "bored_pile",
    "well": "well_caisson",
    "well_caisson": "well_caisson",
    "caisson": "well_caisson",
}


def load_pack_registry() -> dict[str, Any]:
    return json.loads(PACK_REG_PATH.read_text(encoding="utf-8"))


def normalize_bridge_type(raw: str) -> str:
    key = str(raw or "").strip().upper().replace(" ", "_")
    return BRIDGE_TYPE_ALIASES.get(key, key)


def normalize_foundation(raw: str) -> str:
    key = str(raw or "open_raft").strip().lower().replace(" ", "_").replace("-", "_")
    return FOUNDATION_ALIASES.get(key, key)


def _find_planned_pack(reg: dict[str, Any], bt: str = "", fnd: str = "", sub: str = "") -> dict[str, Any] | None:
    for pp in reg.get("planned_missing_packs") or []:
        if bt and bt in [x.upper() for x in (pp.get("bridge_types") or [])]:
            return pp
        if fnd and fnd in [x.lower() for x in (pp.get("foundation_types") or [])]:
            return pp
        if sub and sub in [x.lower() for x in (pp.get("substructure_types") or [])]:
            return pp
    return None


def match_template_packs(
    bridge_types: list[str],
    spans_m: list[float],
    foundation_type: str = "open_raft",
    deck_width_m: float = 10.5,
    skew_deg: float = 0.0,
    substructure_type: str = "",
) -> dict[str, Any]:
    """Evaluate Template Pack readiness and enforce the K-304 Stop-and-Ask Gate."""
    reg = load_pack_registry()
    active_packs = reg.get("active_packs") or []

    norm_bts = [normalize_bridge_type(b) for b in (bridge_types or []) if str(b).strip()]
    if not norm_bts:
        norm_bts = ["UNKNOWN"]
    norm_fnd = normalize_foundation(foundation_type)
    norm_sub = str(substructure_type or "").strip().lower().replace(" ", "_")
    spans_clean = [float(s) for s in (spans_m or []) if float(s) > 0]
    n_spans = len(spans_clean)

    selected_packs: list[dict[str, Any]] = []
    selected_sheet_ids: list[str] = []
    gaps: list[dict[str, Any]] = []
    warnings: list[str] = []

    # 1. Match each superstructure bridge type & span envelope
    for idx, bt in enumerate(dict.fromkeys(norm_bts)):
        matching = [p for p in active_packs if bt in [x.upper() for x in (p.get("bridge_types") or [])]]
        if not matching:
            planned = _find_planned_pack(reg, bt=bt)
            gaps.append({
                "kind": "MISSING_BRIDGE_TYPE_PACK",
                "requested": bt,
                "planned_pack_id": planned["pack_id"] if planned else "NEW_PACK",
                "planned_pack_name": planned["name"] if planned else f"{bt} Bridge Template Pack",
                "planned_sheets": planned.get("planned_sheets", []) if planned else [],
                "reason": f"No verified Template Pack exists yet for bridge type '{bt}'. Generic improvisation is forbidden (K-304).",
            })
            continue

        # Validate span / width / skew against the pack envelope
        primary_pack = matching[0]
        env = primary_pack.get("envelope") or {}
        s_min = float(env.get("span_min_m", 0.0))
        s_max = float(env.get("span_max_m", 999.0))
        w_min = float(env.get("deck_width_min_m", 0.0))
        w_max = float(env.get("deck_width_max_m", 999.0))
        sk_max = float(env.get("skew_max_deg", 90.0))
        max_sp = int(env.get("max_spans", 20))

        out_of_range_spans = [s for s in spans_clean if (s < s_min or s > s_max)]
        if out_of_range_spans:
            # Suggest an alternative planned pack if span clearly belongs to Slab/Box/PSC-Box/Truss
            suggested = ""
            if min(out_of_range_spans) < 12.0:
                suggested = "PACK-05 (RCC Solid Slab, 5-14m) or PACK-06 (RCC Box Culvert, 2-10m)"
            elif max(out_of_range_spans) > 50.0:
                suggested = "PACK-07 (PSC Box Girder, 35-75m) or PACK-10 (Steel Truss/Bowstring Arch, 40-120m)"
            gaps.append({
                "kind": "SPAN_OUT_OF_PACK_ENVELOPE",
                "requested": f"{bt} spans={out_of_range_spans}m",
                "pack_id": primary_pack["pack_id"],
                "validated_envelope_m": [s_min, s_max],
                "suggested_pack": suggested or f"Extended/Dedicated {bt} Pack for {out_of_range_spans}m",
                "reason": (
                    f"Span(s) {out_of_range_spans}m fall OUTSIDE {primary_pack['pack_id']} ({bt}) validated "
                    f"parametric envelope [{s_min}m .. {s_max}m]. Forcing out-of-envelope spans causes poor scale/detailing."
                ),
            })

        if deck_width_m < w_min or deck_width_m > w_max:
            warnings.append(
                f"Deck width {deck_width_m}m is outside {primary_pack['pack_id']} nominal envelope [{w_min}m..{w_max}m]; verify transverse section layout at 350 DPI."
            )
        if abs(skew_deg) > sk_max:
            gaps.append({
                "kind": "SKEW_OUT_OF_PACK_ENVELOPE",
                "requested": f"{bt} skew={skew_deg} deg",
                "pack_id": primary_pack["pack_id"],
                "validated_max_skew_deg": sk_max,
                "reason": f"Skew angle {skew_deg} deg exceeds {primary_pack['pack_id']} validated skew limit ({sk_max} deg).",
            })
        if n_spans > max_sp:
            warnings.append(f"Span count {n_spans} exceeds typical single-sheet limit ({max_sp}); split GAD elevation into match-lined sheets.")

        for p in matching:
            if p["pack_id"] not in [sp["pack_id"] for sp in selected_packs]:
                selected_packs.append({"pack_id": p["pack_id"], "name": p["name"], "role": p["role"]})
            for sid in p.get("sheet_template_ids") or []:
                if sid not in selected_sheet_ids:
                    selected_sheet_ids.append(sid)

    # 2. Match Foundation Pack (including Cross-Pack Composition!)
    if norm_fnd in ("well_caisson",):
        planned = _find_planned_pack(reg, fnd=norm_fnd)
        gaps.append({
            "kind": "MISSING_FOUNDATION_PACK",
            "requested": norm_fnd,
            "planned_pack_id": planned["pack_id"] if planned else "PACK-08",
            "planned_pack_name": planned["name"] if planned else "Well Caisson Foundation Pack",
            "planned_sheets": planned.get("planned_sheets", []) if planned else [],
            "reason": "No verified Template Pack exists yet for Well Caisson foundation (K-304).",
        })
    elif norm_fnd == "bored_pile":
        # Check if PACK-04 reusable pile substructure sheets should be composed with PSCI / TBEAM
        if not any(sp["pack_id"] == "PACK-04" for sp in selected_packs) and not any(g["kind"] == "MISSING_BRIDGE_TYPE_PACK" for g in gaps):
            p4 = next((p for p in active_packs if p["pack_id"] == "PACK-04"), None)
            if p4:
                selected_packs.append({
                    "pack_id": "PACK-04-SUB",
                    "name": "Reusable Bored Pile, Wall Abutment & Stadium Pier Sub-Pack (from PACK-04)",
                    "role": "CROSS_PACK_SUBSTRUCTURE_FOUNDATION",
                })
                for sid in p4.get("reusable_substructure_pile_template_ids") or []:
                    if sid not in selected_sheet_ids:
                        selected_sheet_ids.append(sid)
    elif norm_fnd == "open_raft":
        # Check if SPLATE + open_raft needs cross-pack or dedicated open footing pier/abutment sheets
        if "SPLATE" in norm_bts and not any(sp["pack_id"] == "PACK-01" for sp in selected_packs):
            selected_packs.append({
                "pack_id": "PACK-01-SUB",
                "name": "Reusable Open/Raft Abutment Sub-Pack (from PACK-01 sh03..sh05)",
                "role": "CROSS_PACK_SUBSTRUCTURE_FOUNDATION",
            })
            for sid in ("psc_igirder_sub_sh03", "psc_igirder_sub_sh04", "psc_igirder_sub_sh05"):
                if sid not in selected_sheet_ids:
                    selected_sheet_ids.append(sid)
        elif "TBEAM" in norm_bts and not any(sp["pack_id"] == "PACK-01" for sp in selected_packs):
            selected_packs.append({
                "pack_id": "PACK-01-SUB",
                "name": "Reusable Open/Raft Abutment Sub-Pack (from PACK-01 sh03..sh05)",
                "role": "CROSS_PACK_SUBSTRUCTURE_FOUNDATION",
            })
            for sid in ("psc_igirder_sub_sh03", "psc_igirder_sub_sh04", "psc_igirder_sub_sh05"):
                if sid not in selected_sheet_ids:
                    selected_sheet_ids.append(sid)
    else:
        gaps.append({
            "kind": "UNKNOWN_FOUNDATION_PACK",
            "requested": norm_fnd,
            "reason": f"Foundation type '{norm_fnd}' does not have a verified Template Pack yet (supported: open_raft, bored_pile).",
        })

    # 3. Optional Specialized Substructure Check (Circular/Hammerhead Pier, Counterfort Abutment)
    if norm_sub in ("circular_pier", "multicolumn_pier", "hammerhead_pier", "counterfort_abutment", "spill_through_abutment"):
        planned = _find_planned_pack(reg, sub=norm_sub)
        gaps.append({
            "kind": "MISSING_SUBSTRUCTURE_PACK",
            "requested": norm_sub,
            "planned_pack_id": planned["pack_id"] if planned else "NEW_SUB_PACK",
            "planned_pack_name": planned["name"] if planned else norm_sub,
            "planned_sheets": planned.get("planned_sheets", []) if planned else [],
            "reason": f"Dedicated consultant Template Pack for '{norm_sub}' is not built yet (K-304).",
        })

    # 4. Final Verdict
    if gaps:
        missing_summary = "; ".join(f"{g['kind']}: {g['requested']}" for g in gaps)
        user_question_hi = (
            f"सर, इस ब्रिज कॉन्फ़िगरेशन ({', '.join(norm_bts)} | स्पैन {spans_clean}m | फाउंडेशन {norm_fnd}) के लिए "
            f"हमारी लाइब्रेरी में अभी वेरिफ़ाइड Template Pack उपलब्ध नहीं है ({missing_summary})। "
            "बिना समर्पित Template Pack के ड्रॉइंग 100% प्रोफेशनल कंसल्टेंट स्तर की नहीं बनेगी। "
            "क्या हम पहले इसके लिए नया स्थायी Template Pack बनाएँ (आप रेफ़रेंस PDF/DXF दे सकते हैं, या मैं IRC कोड्स + रिसर्च से नया पैरामेट्रिक पैक बनाकर लाइब्रेरी में जोड़ दूँ)?"
        )
        return {
            "status": "PACK_MISSING_STOP_AND_ASK",
            "can_draft_directly": False,
            "requested": {
                "bridge_types": norm_bts,
                "spans_m": spans_clean,
                "foundation_type": norm_fnd,
                "deck_width_m": deck_width_m,
                "skew_deg": skew_deg,
                "substructure_type": norm_sub,
            },
            "gaps": gaps,
            "warnings": warnings,
            "available_active_packs": [
                {"pack_id": p["pack_id"], "bridge_types": p["bridge_types"], "span_range_m": [p["envelope"]["span_min_m"], p["envelope"]["span_max_m"]], "foundations": p["envelope"].get("supported_foundations", ["see_cross_pack"])}
                for p in active_packs
            ],
            "ask_user_prompt_hi": user_question_hi,
        }

    is_cross_mix = any("CROSS_PACK" in sp["role"] for sp in selected_packs) or len(set(norm_bts)) > 1
    return {
        "status": "READY_CROSS_PACK_MIX" if is_cross_mix else "READY",
        "can_draft_directly": True,
        "requested": {
            "bridge_types": norm_bts,
            "spans_m": spans_clean,
            "foundation_type": norm_fnd,
            "deck_width_m": deck_width_m,
            "skew_deg": skew_deg,
            "substructure_type": norm_sub,
        },
        "selected_packs": selected_packs,
        "recommended_sheet_template_ids": selected_sheet_ids,
        "warnings": warnings,
        "note": "All required Template Packs are verified & span/geometry is inside the validated parametric envelope. Dynamically bind actual handover dimensions, RLs & IS:1786 rebar and run 350 DPI visual QA.",
    }


def match_from_handover(handover_path: Path) -> dict[str, Any]:
    from scripts.ingest_v2_handover import ingest_v2_handover, load_handover_input

    raw = load_handover_input(handover_path)
    norm = ingest_v2_handover(raw)
    bs = norm.get("bridge_summary") or {}
    span_groups = norm.get("span_groups") or []
    bts = [str(g.get("bridge_type") or "") for g in span_groups if g.get("bridge_type")]
    if not bts and bs.get("bridge_type"):
        bts = [str(bs["bridge_type"])]
    spans_m = [float(x) for x in (bs.get("spans_m") or [])]
    if not spans_m:
        for g in span_groups:
            if g.get("span_m"):
                spans_m.append(float(g["span_m"]))
    fnd = str(bs.get("foundation_type") or bs.get("pier_foundation_type") or "open_raft")
    w = float(bs.get("deck_width_m") or bs.get("overall_width_m") or 10.5)
    sk = float(bs.get("skew_deg") or 0.0)
    return match_template_packs(bts, spans_m, foundation_type=fnd, deck_width_m=w, skew_deg=sk)


def main() -> None:
    ap = argparse.ArgumentParser(description="Stage 0.5 Template Pack Matcher & Missing-Pack Stop-and-Ask Gate (K-304)")
    ap.add_argument("--handover", default="", help="Path to design-line-smart-bridge-v2 Handover ZIP or JSON")
    ap.add_argument("--bridge-type", default="", help="Comma-separated bridge type(s), e.g. PSCI or TBEAM or SLAB or BOXB")
    ap.add_argument("--spans", default="", help="Comma-separated span lengths in meters, e.g. 30,30 or 18")
    ap.add_argument("--foundation", default="open_raft", help="Foundation type: open_raft | bored_pile | well_caisson")
    ap.add_argument("--width", type=float, default=10.5, help="Overall deck width in meters")
    ap.add_argument("--skew", type=float, default=0.0, help="Skew angle in degrees")
    ap.add_argument("--substructure", default="", help="Optional specialized substructure (e.g. circular_pier, counterfort_abutment)")
    args = ap.parse_args()

    if args.handover.strip():
        res = match_from_handover(Path(args.handover))
    else:
        bts = [x.strip() for x in args.bridge_type.split(",") if x.strip()]
        sps = [float(x.strip()) for x in args.spans.split(",") if x.strip()]
        res = match_template_packs(bts, sps, foundation_type=args.foundation, deck_width_m=args.width, skew_deg=args.skew, substructure_type=args.substructure)

    print(json.dumps(res, indent=2, ensure_ascii=False))
    sys.exit(0 if res.get("can_draft_directly") else 2)


if __name__ == "__main__":
    main()
