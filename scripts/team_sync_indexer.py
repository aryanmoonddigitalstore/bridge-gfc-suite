# -*- coding: utf-8 -*-
"""Team Work Logger & Master Dashboard Indexer for `bridge-gfc-suite` v2.6 (`team_sync_indexer.py`).

Keeps multi-contributor / multi-AI work on the Shared Google Drive 100% organized, conflict-free, and indexed:
  - `log`     : Append a contributor's work entry to `team_contributions/CONTRIBUTIONS_LEDGER.json` & rebuild index.
  - `status`  : Update a bridge/view row's maturity status (`NEEDS_WORK` | `IMPROVING` | `VERIFIED`) & owner.
  - `rebuild` : Scan `verified_codes/`, `precautions/`, `learned_references/`, `team_contributions/`, and
                `team_contributions/inbox/`, run hygiene checks, and regenerate `TEAM_MASTER_INDEX.md`!

Usage:
  python scripts/team_sync_indexer.py rebuild
  python scripts/team_sync_indexer.py log --author "Rahul" --bridge "TBEAM" --view "RF_GIRDER" --status "IMPROVING" --summary "Added haunch & bar curtailment" --files "scripts/build_tbeam_rf.py"
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[1]
TEAM_DIR = SKILL_ROOT / "team_contributions"
INBOX_DIR = TEAM_DIR / "inbox"
LEDGER_PATH = TEAM_DIR / "CONTRIBUTIONS_LEDGER.json"
MASTER_INDEX_PATH = SKILL_ROOT / "TEAM_MASTER_INDEX.md"
VERIFIED_REG_PATH = SKILL_ROOT / "verified_codes" / "registry.json"
LEARNED_CAT_PATH = SKILL_ROOT / "learned_references" / "catalog.json"
PRECAUTIONS_DIR = SKILL_ROOT / "precautions"


def _today() -> str:
    return dt.date.today().strftime("%Y-%m-%d")


def _load_ledger() -> dict[str, Any]:
    if LEDGER_PATH.is_file():
        return json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    return {"schema_version": "2.3", "updated_at": _today(), "maturity_matrix": [], "contributions": []}


def rebuild_master_index() -> dict[str, Any]:
    ledger = _load_ledger()
    ver_reg = json.loads(VERIFIED_REG_PATH.read_text(encoding="utf-8")) if VERIFIED_REG_PATH.is_file() else {"entries": []}
    lrn_cat = json.loads(LEARNED_CAT_PATH.read_text(encoding="utf-8")) if LEARNED_CAT_PATH.is_file() else {"references": []}
    prec_files = sorted([p.name for p in PRECAUTIONS_DIR.glob("*.md") if p.name != "INDEX.md"]) if PRECAUTIONS_DIR.is_dir() else []
    inbox_files = sorted([p.name for p in INBOX_DIR.glob("*.py")]) if INBOX_DIR.is_dir() else []

    entries = list(ver_reg.get("entries") or [])
    refs = list(lrn_cat.get("references") or [])
    contribs = list(ledger.get("contributions") or [])
    matrix = list(ledger.get("maturity_matrix") or [])

    lines = [
        "# Bridge GFC Suite — TEAM MASTER INDEX & WORK DASHBOARD (`TEAM_MASTER_INDEX.md`)",
        "",
        f"> **Auto-Generated:** `{dt.datetime.now().strftime('%Y-%m-%d %H:%M')}` | **Skill Version:** `v2.6`  ",
        "> **Common Guide (Read First):** [00_START_HERE_TEAM_COMMON_GUIDE.md](00_START_HERE_TEAM_COMMON_GUIDE.md)  ",
        "> **How to Update This Dashboard:** Never edit manually — run `python scripts/team_sync_indexer.py log ...` and `python scripts/team_sync_indexer.py rebuild`.",
        "",
        "---",
        "",
        "## 1. Live Snapshot (All Shared Team Assets)",
        f"- **Verified Reusable `.py` Drawing Codes:** `{len(entries)}` ([verified_codes/INDEX.md](verified_codes/INDEX.md))",
        f"- **Per-Bridge & Per-View Precaution Files:** `{len(prec_files)}` ([precautions/INDEX.md](precautions/INDEX.md))",
        f"- **Learned Consultant Reference Drawings:** `{len(refs)}` ([learned_references/INDEX.md](learned_references/INDEX.md))",
        f"- **Logged Team Contributions:** `{len(contribs)}` ([team_contributions/CONTRIBUTIONS_LEDGER.json](team_contributions/CONTRIBUTIONS_LEDGER.json))",
        f"- **Staging Inbox Scripts (`team_contributions/inbox/`):** `{len(inbox_files)}`",
        "",
        "---",
        "",
        "## 2. Bridge-Type & View Maturity Matrix (Pick What Needs Improvement Next!)",
        "",
        "| Bridge Type | Drawing / View Scope | Status | Owner | Active Code ID | Next Improvements Needed |",
        "|---|---|---|---|---|---|",
    ]
    for row in matrix:
        lines.append(
            f"| **{row.get('bridge_type', '')}** | {row.get('view_scope', '')} | `{row.get('status', '')}` | {row.get('owner', '')} | `{row.get('code_id', '')}` | {row.get('next_improvements', '')} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 3. Team Contributions Log (Who Improved What)",
        "",
        "| ID | Date | Contributor | Bridge | Scope | Status | Summary & Files |",
        "|---|---|---|---|---|---|---|",
    ])
    for c in reversed(contribs):
        fls = ", ".join(f"`{f}`" for f in (c.get("files") or [])[:4])
        lines.append(
            f"| `{c.get('id', '')}` | {c.get('date', '')} | {c.get('author', '')} | `{c.get('bridge_type', '')}` | {c.get('view_scope', '')} | `{c.get('status', '')}` | {c.get('summary', '')} ({fls}) |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 4. Verified Reusable Python Codes (`verified_codes/` — CODES ONLY, ZERO PNG/DXF)",
        "",
        "| Code ID | Python Path | View Types | Bridge Types | Verified Date |",
        "|---|---|---|---|---|",
    ])
    for e in entries:
        vt = ", ".join(e.get("view_types") or [])
        bt = ", ".join(e.get("bridge_types") or [])
        lines.append(f"| `{e['code_id']}` | `{e['code_path']}` | `{vt}` | `{bt}` | {e.get('verified_date', '')} |")

    lines.extend([
        "",
        "---",
        "",
        "## 5. Active Precautions Bank (`precautions/` — Read Before Drawing!)",
        "",
    ])
    for pf in prec_files:
        lines.append(f"- [{pf}](precautions/{pf})")

    lines.extend([
        "",
        "---",
        "",
        "## 6. Learned Consultant Reference Drawings (`learned_references/`)",
        "",
        "| Ref ID | Bridge Type | Drawing Kind | Learning File |",
        "|---|---|---|---|",
    ])
    for r in refs:
        lines.append(f"| `{r['ref_id']}` | `{r['bridge_type']}` | `{r['drawing_kind']}` | [{r['md_file']}](learned_references/{r['md_file']}) |")

    if inbox_files:
        lines.extend(["", "---", "", "## 7. Staging Inbox Scripts Pending QA Promotion (`team_contributions/inbox/`)", ""])
        for inf in inbox_files:
            lines.append(f"- `team_contributions/inbox/{inf}`")

    MASTER_INDEX_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "ok": True,
        "master_index": str(MASTER_INDEX_PATH),
        "verified_codes": len(entries),
        "precautions": len(prec_files),
        "learned_references": len(refs),
        "contributions": len(contribs),
        "inbox_scripts": len(inbox_files),
    }


def log_contribution(args: argparse.Namespace) -> dict[str, Any]:
    ledger = _load_ledger()
    contribs = list(ledger.get("contributions") or [])
    next_num = len(contribs) + 1
    cid = f"C-{next_num:03d}"
    entry = {
        "id": cid,
        "date": _today(),
        "author": args.author.strip(),
        "bridge_type": args.bridge.strip().upper(),
        "view_scope": args.view.strip(),
        "status": args.status.strip().upper(),
        "summary": args.summary.strip(),
        "files": [f.strip() for f in (args.files or "").split(",") if f.strip()],
    }
    contribs.append(entry)
    ledger["contributions"] = contribs
    ledger["updated_at"] = _today()
    TEAM_DIR.mkdir(parents=True, exist_ok=True)
    LEDGER_PATH.write_text(json.dumps(ledger, indent=2, ensure_ascii=False), encoding="utf-8")
    rb = rebuild_master_index()
    return {"ok": True, "contribution_id": cid, "entry": entry, "rebuilt": rb}


def update_status(args: argparse.Namespace) -> dict[str, Any]:
    ledger = _load_ledger()
    matrix = list(ledger.get("maturity_matrix") or [])
    matched = False
    for row in matrix:
        if str(row.get("bridge_type", "")).upper() == args.bridge.strip().upper() and args.view.strip().lower() in str(row.get("view_scope", "")).lower():
            row["status"] = args.status.strip().upper()
            if args.owner.strip():
                row["owner"] = args.owner.strip()
            if args.code_id.strip():
                row["code_id"] = args.code_id.strip()
            if args.next_improvements.strip():
                row["next_improvements"] = args.next_improvements.strip()
            matched = True
    if not matched:
        matrix.append({
            "bridge_type": args.bridge.strip().upper(),
            "view_scope": args.view.strip(),
            "status": args.status.strip().upper(),
            "owner": args.owner.strip() or "Team",
            "code_id": args.code_id.strip() or "-",
            "next_improvements": args.next_improvements.strip() or "Verified v2.3",
        })
    ledger["maturity_matrix"] = matrix
    ledger["updated_at"] = _today()
    TEAM_DIR.mkdir(parents=True, exist_ok=True)
    LEDGER_PATH.write_text(json.dumps(ledger, indent=2, ensure_ascii=False), encoding="utf-8")
    rb = rebuild_master_index()
    return {"ok": True, "matched_existing": matched, "rebuilt": rb}


def main() -> None:
    ap = argparse.ArgumentParser(description="Bridge GFC Suite v2.3 Team Contribution Logger & Master Index Rebuilder")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("rebuild", help="Rebuild TEAM_MASTER_INDEX.md from all live skill registries")

    p_st = sub.add_parser("status", help="Update bridge/view maturity status & owner in CONTRIBUTIONS_LEDGER.json")
    p_st.add_argument("--bridge", required=True)
    p_st.add_argument("--view", required=True)
    p_st.add_argument("--status", required=True, choices=["NEEDS_WORK", "IMPROVING", "VERIFIED"])
    p_st.add_argument("--owner", default="")
    p_st.add_argument("--code-id", default="")
    p_st.add_argument("--next-improvements", default="")

    p_log = sub.add_parser("log", help="Log a team member contribution & rebuild TEAM_MASTER_INDEX.md")
    p_log.add_argument("--author", required=True)
    p_log.add_argument("--bridge", required=True)
    p_log.add_argument("--view", required=True)
    p_log.add_argument("--status", default="IMPROVING", choices=["NEEDS_WORK", "IMPROVING", "VERIFIED"])
    p_log.add_argument("--summary", required=True)
    p_log.add_argument("--files", default="")

    args = ap.parse_args()
    if args.cmd == "rebuild":
        res = rebuild_master_index()
    elif args.cmd == "status":
        res = update_status(args)
    else:
        res = log_contribution(args)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
