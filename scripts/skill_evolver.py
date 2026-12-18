# -*- coding: utf-8 -*-
"""Self-Improvement & Program/Rule/Learning Manager for `bridge-gfc-suite` (v2.0).

Allows ANY AI agent or engineer using this skill to continuously evolve it:
  - `record-lesson`      : Store a real CAD/report/estimate mistake -> root cause -> permanent fix
  - `record-instruction` : Store a new durable user drafting/design instruction in USER_INSTRUCTIONS_LEDGER.md
  - `register-program`   : Add or upgrade a ready-made variable-driven component program in PROGRAM_REGISTRY.json
  - `list-programs`      : Inspect all registered component programs & supported bridge permutations
  - `add-sor-rate`       : Add or update an SOR item rate in learning/CUSTOM_SOR_RATES.json
  - `health-check`       : Validate every JSON registry, program import, drafting rule, and style profile
"""
from __future__ import annotations

import argparse
import importlib
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
LEARNING_DIR = SKILL_DIR / "learning"
COMP_DIR = SKILL_DIR / "components_lib"
PRECAUTIONS_DIR = SKILL_DIR / "precautions"
VERIFIED_CODES_DIR = SKILL_DIR / "verified_codes"
LEARNED_REFS_DIR = SKILL_DIR / "learned_references"
REGISTRY_PATH = COMP_DIR / "PROGRAM_REGISTRY.json"
VERIFIED_REG_PATH = VERIFIED_CODES_DIR / "registry.json"
VERIFIED_INDEX_PATH = VERIFIED_CODES_DIR / "INDEX.md"
LESSONS_PATH = LEARNING_DIR / "LEARNED_LESSONS.jsonl"
INSTR_PATH = LEARNING_DIR / "USER_INSTRUCTIONS_LEDGER.md"
CHANGELOG_PATH = LEARNING_DIR / "CHANGE_LOG.md"
CUSTOM_SOR_PATH = LEARNING_DIR / "CUSTOM_SOR_RATES.json"


def _now_date() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def _append_changelog(entry: str) -> None:
    LEARNING_DIR.mkdir(parents=True, exist_ok=True)
    existing = CHANGELOG_PATH.read_text(encoding="utf-8") if CHANGELOG_PATH.is_file() else "# Bridge GFC Suite — Self-Improvement Change Log\n"
    stamp = f"\n- **[{_now_date()}]** {entry}\n"
    CHANGELOG_PATH.write_text(existing.rstrip() + stamp, encoding="utf-8")


def cmd_record_lesson(args: argparse.Namespace) -> dict[str, Any]:
    LEARNING_DIR.mkdir(parents=True, exist_ok=True)
    rec = {
        "date": _now_date(),
        "bridge_type": args.bridge_type,
        "component": args.component,
        "mistake_seen": args.mistake,
        "root_cause": args.root_cause,
        "permanent_fix": args.fix,
        "program_updated": args.program or "",
        "verified": bool(args.verified),
    }
    with LESSONS_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    _append_changelog(f"Lesson recorded ({args.bridge_type}/{args.component}): {args.fix}")
    return {"ok": True, "lesson": rec, "path": str(LESSONS_PATH)}


def cmd_record_instruction(args: argparse.Namespace) -> dict[str, Any]:
    LEARNING_DIR.mkdir(parents=True, exist_ok=True)
    txt = INSTR_PATH.read_text(encoding="utf-8") if INSTR_PATH.is_file() else "# User Instructions Ledger\n"
    existing_nums = [int(x) for x in __import__("re").findall(r"\bU-(\d{3})\b", txt)]
    next_id = f"U-{(max(existing_nums) + 1) if existing_nums else 1:03d}"
    block = f"\n\n{len(existing_nums) + 1}. **{next_id} ({args.title} — {_now_date()}):**\n   {args.rule}\n"
    INSTR_PATH.write_text(txt.rstrip() + block, encoding="utf-8")
    _append_changelog(f"User instruction {next_id} ({args.title}) saved to USER_INSTRUCTIONS_LEDGER.md")
    return {"ok": True, "id": next_id, "path": str(INSTR_PATH)}


def cmd_register_program(args: argparse.Namespace) -> dict[str, Any]:
    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8")) if REGISTRY_PATH.is_file() else {"schema_version": "2.0", "programs": []}
    progs = [p for p in reg.get("programs", []) if p.get("id") != args.id]
    entry = {
        "id": args.id,
        "name": args.name,
        "module": args.module,
        "entry_function": args.entry_function,
        "component_scope": args.scope,
        "supported_bridge_types": [x.strip().upper() for x in args.bridge_types.split(",") if x.strip()],
        "variables": [x.strip() for x in (args.variables or "").split(",") if x.strip()],
        "outputs": ["dxf", "lsp", "bbs_json", "ai_guide_json"],
        "version": args.version,
        "updated_at": _now_date(),
        "description": args.description or "",
    }
    progs.append(entry)
    reg["programs"] = sorted(progs, key=lambda x: x["id"])
    reg["updated_at"] = _now_date()
    REGISTRY_PATH.write_text(json.dumps(reg, indent=2, ensure_ascii=False), encoding="utf-8")
    _append_changelog(f"Registered/updated component program `{args.id}` v{args.version} ({args.module})")
    return {"ok": True, "program": entry, "total_programs": len(progs)}


def cmd_list_programs(_args: argparse.Namespace) -> dict[str, Any]:
    if not REGISTRY_PATH.is_file():
        return {"ok": False, "error": "PROGRAM_REGISTRY.json not found"}
    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    return {"ok": True, "total_programs": len(reg.get("programs", [])), "programs": reg.get("programs", [])}


def cmd_add_sor_rate(args: argparse.Namespace) -> dict[str, Any]:
    LEARNING_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads(CUSTOM_SOR_PATH.read_text(encoding="utf-8")) if CUSTOM_SOR_PATH.is_file() else {"schedules": {}}
    sched = data.setdefault("schedules", {}).setdefault(args.schedule, {})
    sched[args.item_key] = {
        "code": args.code,
        "description": args.description,
        "unit": args.unit,
        "rate_inr": float(args.rate),
        "morth_ref": args.morth_ref or "",
        "updated_at": _now_date(),
    }
    CUSTOM_SOR_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    _append_changelog(f"SOR rate updated: {args.schedule}.{args.item_key} = INR {args.rate}/{args.unit}")
    return {"ok": True, "schedule": args.schedule, "item": sched[args.item_key]}


def cmd_add_precaution(args: argparse.Namespace) -> dict[str, Any]:
    """Automatically append a newly discovered PNG/AutoCAD finding to the target bridge/view precaution file & INDEX."""
    PRECAUTIONS_DIR.mkdir(parents=True, exist_ok=True)
    fname = args.file if args.file.endswith(".md") else f"{args.file}.md"
    target = PRECAUTIONS_DIR / fname
    prefix = args.code_prefix.upper().strip() or "P-AUTO"
    txt = target.read_text(encoding="utf-8") if target.is_file() else f"# Precaution File: {fname}\n\n"
    import re
    nums = [int(x) for x in re.findall(rf"\b{re.escape(prefix)}-(\d+)\b", txt)]
    next_id = f"{prefix}-{(max(nums) + 1) if nums else 1:02d}"
    block = (
        f"\n\n## {next_id}: {args.title}\n"
        f"- **Real Problem Caught ({_now_date()}):** {args.problem}\n"
        f"- **Mandatory Prevention:** {args.prevention}\n"
    )
    target.write_text(txt.rstrip() + block, encoding="utf-8")
    idx_p = PRECAUTIONS_DIR / "INDEX.md"
    if idx_p.is_file():
        idx_txt = idx_p.read_text(encoding="utf-8").rstrip()
        idx_txt += f"\n- `{_now_date()}`: Added `{next_id}` to `{fname}` — {args.title}\n"
        idx_p.write_text(idx_txt, encoding="utf-8")
    _append_changelog(f"Auto-upgraded precaution `{next_id}` in `precautions/{fname}`: {args.title}")
    return {"ok": True, "precaution_id": next_id, "file": str(target)}


def cmd_register_verified_code(args: argparse.Namespace) -> dict[str, Any]:
    """Register a verified reusable Python drawing code into verified_codes/ (STRICTLY CODES ONLY — NO PNG/DXF/PDF!)."""
    VERIFIED_CODES_DIR.mkdir(parents=True, exist_ok=True)
    cpath = str(args.code_path).strip()
    if any(cpath.lower().endswith(bad) for bad in (".png", ".jpg", ".jpeg", ".dxf", ".pdf", ".dwg")):
        return {"ok": False, "error": f"POLICY VIOLATION: verified_codes stores reusable .py CODES ONLY, never '{cpath}'!"}
    reg = json.loads(VERIFIED_REG_PATH.read_text(encoding="utf-8")) if VERIFIED_REG_PATH.is_file() else {
        "schema_version": "2.1", "policy": "CODES_ONLY_NEVER_STORE_PNG_OR_DXF_OR_PDF", "entries": []
    }
    entries = [e for e in reg.get("entries", []) if e.get("code_id") != args.id]
    entry = {
        "code_id": args.id,
        "title": args.title,
        "code_path": cpath,
        "entry_point": args.entry_point or "",
        "view_types": [x.strip().upper() for x in args.views.split(",") if x.strip()],
        "bridge_types": [x.strip().upper() for x in args.bridges.split(",") if x.strip()],
        "key_variables": [x.strip() for x in (args.variables or "").split(",") if x.strip()],
        "cad_features": [x.strip() for x in (args.features or "").split("|") if x.strip()],
        "verified_date": _now_date(),
        "verified_qa": args.qa or "Verified QA + Vision Audit PASS",
    }
    entries.append(entry)
    reg["entries"] = entries
    reg["updated_at"] = _now_date()
    VERIFIED_REG_PATH.write_text(json.dumps(reg, indent=2, ensure_ascii=False), encoding="utf-8")

    # Regenerate verified_codes/INDEX.md cleanly
    lines = [
        "# Bridge GFC Suite — Verified Reusable Drawing Codes Index (`verified_codes/INDEX.md`)",
        "",
        "> **CODES ONLY — NEVER STORE `.png`, `.dxf`, OR `.pdf` FILES INSIDE `verified_codes/`!**",
        "",
        "| Code ID | Code Path (`.py`) | View Types | Bridge Types | Verified CAD & Engineering Capabilities |",
        "|---|---|---|---|---|",
    ]
    for e in entries:
        vt = ", ".join(e.get("view_types") or [])
        bt = ", ".join(e.get("bridge_types") or [])
        ft = "; ".join((e.get("cad_features") or [e.get("title", "")])[:2])
        lines.append(f"| `{e['code_id']}` | `{e['code_path']}` | `{vt}` | `{bt}` | {ft} |")
    VERIFIED_INDEX_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    _append_changelog(f"Registered verified code `{args.id}` ({cpath}) into verified_codes/INDEX.md")
    return {"ok": True, "entry": entry, "total_verified_codes": len(entries)}


def cmd_health_check(_args: argparse.Namespace) -> dict[str, Any]:
    issues: list[str] = []
    if str(SKILL_DIR) not in sys.path:
        sys.path.insert(0, str(SKILL_DIR))
    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))

    # 1. Check JSON registries
    for jp in [
        REGISTRY_PATH,
        SKILL_DIR / "rules" / "DRAFTING_RULES_INDEX.json",
        SKILL_DIR / "styles" / "STYLE_INDEX.json",
        SKILL_DIR / "references" / "handover_schema.v1.json",
    ]:
        if not jp.is_file():
            issues.append(f"Missing required registry: {jp.name}")
        else:
            try:
                json.loads(jp.read_text(encoding="utf-8"))
            except Exception as exc:
                issues.append(f"Invalid JSON in {jp.name}: {exc}")

    # 2. Check all registered component programs import cleanly & expose entry_function
    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8")) if REGISTRY_PATH.is_file() else {"programs": []}
    verified_progs = []
    for p in reg.get("programs", []):
        mod_name = str(p.get("module") or "")
        fn_name = str(p.get("entry_function") or "")
        try:
            mod = importlib.import_module(mod_name)
            if not hasattr(mod, fn_name):
                issues.append(f"Program `{p.get('id')}` missing entry function `{fn_name}` in `{mod_name}`")
            else:
                verified_progs.append(p.get("id"))
        except Exception as exc:
            issues.append(f"Import failed for `{p.get('id')}` ({mod_name}): {exc}")

    # 3. Count learned lessons
    n_lessons = 0
    if LESSONS_PATH.is_file():
        for ln in LESSONS_PATH.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                try:
                    json.loads(ln)
                    n_lessons += 1
                except Exception as exc:
                    issues.append(f"Malformed JSONL line in LEARNED_LESSONS.jsonl: {exc}")

    # 4. Check precautions/, verified_codes/ (NO PNG/DXF/PDF pollution & every code_path exists!), __pycache__, and path leaks!
    if not (PRECAUTIONS_DIR / "INDEX.md").is_file():
        issues.append("Missing precautions/INDEX.md")
    if not VERIFIED_REG_PATH.is_file():
        issues.append("Missing verified_codes/registry.json")
    else:
        for bad_f in VERIFIED_CODES_DIR.rglob("*"):
            if bad_f.is_file() and bad_f.suffix.lower() in (".png", ".dxf", ".pdf", ".dwg", ".jpg", ".jpeg"):
                issues.append(f"POLICY VIOLATION: Found non-code binary/drawing '{bad_f.name}' inside verified_codes/!")
        vreg_data = json.loads(VERIFIED_REG_PATH.read_text(encoding="utf-8"))
        for vent in vreg_data.get("entries") or []:
            cpath = SKILL_DIR / str(vent.get("code_path") or "")
            if not cpath.is_file():
                issues.append(f"Missing verified code_path '{vent.get('code_path')}' for '{vent.get('code_id')}'")
    for pyc in SKILL_DIR.rglob("*.pyc"):
        issues.append(f"Bytecode leak inside skill: {pyc.relative_to(SKILL_DIR)}")
    if not (LEARNED_REFS_DIR / "INDEX.md").is_file():
        issues.append("Missing learned_references/INDEX.md")

    n_precautions = len(list(PRECAUTIONS_DIR.glob("*.md"))) if PRECAUTIONS_DIR.is_dir() else 0
    n_verified_codes = len(json.loads(VERIFIED_REG_PATH.read_text(encoding="utf-8")).get("entries", [])) if VERIFIED_REG_PATH.is_file() else 0

    return {
        "ok": len(issues) == 0,
        "skill_dir": str(SKILL_DIR),
        "verified_programs": verified_progs,
        "program_count": len(verified_progs),
        "precaution_files_count": n_precautions,
        "verified_codes_count": n_verified_codes,
        "learned_lessons_count": n_lessons,
        "issues": issues,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Bridge GFC Suite v2.3 Self-Improvement & Registry Manager")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_ls = sub.add_parser("record-lesson")
    p_ls.add_argument("--bridge-type", required=True)
    p_ls.add_argument("--component", required=True)
    p_ls.add_argument("--mistake", required=True)
    p_ls.add_argument("--root-cause", required=True)
    p_ls.add_argument("--fix", required=True)
    p_ls.add_argument("--program", default="")
    p_ls.add_argument("--verified", action="store_true")

    p_in = sub.add_parser("record-instruction")
    p_in.add_argument("--title", required=True)
    p_in.add_argument("--rule", required=True)

    p_rg = sub.add_parser("register-program")
    p_rg.add_argument("--id", required=True)
    p_rg.add_argument("--name", required=True)
    p_rg.add_argument("--module", required=True)
    p_rg.add_argument("--entry-function", required=True)
    p_rg.add_argument("--scope", required=True)
    p_rg.add_argument("--bridge-types", required=True)
    p_rg.add_argument("--variables", default="")
    p_rg.add_argument("--version", default="2.0.0")
    p_rg.add_argument("--description", default="")

    sub.add_parser("list-programs")

    p_sr = sub.add_parser("add-sor-rate")
    p_sr.add_argument("--schedule", required=True)
    p_sr.add_argument("--item-key", required=True)
    p_sr.add_argument("--code", required=True)
    p_sr.add_argument("--description", required=True)
    p_sr.add_argument("--unit", required=True)
    p_sr.add_argument("--rate", required=True, type=float)
    p_sr.add_argument("--morth-ref", default="")

    p_ap = sub.add_parser("add-precaution")
    p_ap.add_argument("--file", required=True, help="Target file inside precautions/ e.g. VIEW_GAD_ELEVATION.md")
    p_ap.add_argument("--code-prefix", default="P-AUTO")
    p_ap.add_argument("--title", required=True)
    p_ap.add_argument("--problem", required=True)
    p_ap.add_argument("--prevention", required=True)

    p_vc = sub.add_parser("register-verified-code")
    p_vc.add_argument("--id", required=True)
    p_vc.add_argument("--title", required=True)
    p_vc.add_argument("--code-path", required=True)
    p_vc.add_argument("--entry-point", default="")
    p_vc.add_argument("--views", required=True)
    p_vc.add_argument("--bridges", required=True)
    p_vc.add_argument("--variables", default="")
    p_vc.add_argument("--features", default="", help="Pipe-separated CAD/engineering capabilities")
    p_vc.add_argument("--qa", default="Verified QA + Vision Audit PASS")

    sub.add_parser("health-check")

    args = ap.parse_args()
    handlers = {
        "record-lesson": cmd_record_lesson,
        "record-instruction": cmd_record_instruction,
        "register-program": cmd_register_program,
        "list-programs": cmd_list_programs,
        "add-sor-rate": cmd_add_sor_rate,
        "add-precaution": cmd_add_precaution,
        "register-verified-code": cmd_register_verified_code,
        "health-check": cmd_health_check,
    }
    res = handlers[args.cmd](args)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    if not res.get("ok"):
        sys.exit(1)


if __name__ == "__main__":
    main()
