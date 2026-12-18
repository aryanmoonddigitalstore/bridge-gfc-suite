# Bridge GFC Suite (`bridge-gfc-suite` v3.0) — Common Team Working Guide & Shared Drive Protocol

> **READ THIS FIRST (For EVERY Engineer & AI Agent Working on This Shared Skill!)**
> First read [00_SKILL_SOUL.md](00_SKILL_SOUL.md) and [01_MASTER_INDEX.md](01_MASTER_INDEX.md) and attach their reference in every response. This shared folder on Google Drive (`doforyouweb@gmail.com`) is our **single common workspace** (folders only — ZERO `.zip` files) where engineers and AI assistants collaborate to maintain 100% submission-grade Indian Bridge 2D CAD drawings (`.dxf` + `.lsp`), Design Reports, and BOQ Estimates.

---

## 1. Quick Setup (2 Minutes on Any PC)

1. **Copy / Sync `bridge-gfc-suite/`** from the Shared Drive (`Bridge_GFC_Suite_Complete_Skill_v3.0/bridge-gfc-suite/`) into your AI agent's skills folder:
   - **Antigravity:** `~/.gemini/config/skills/bridge-gfc-suite/`
   - **Codex CLI:** `~/.codex/skills/bridge-gfc-suite/`
   - **Claude Code:** `~/.claude/skills/bridge-gfc-suite/`
   - **Grok CLI:** `~/.grok/skills/bridge-gfc-suite/`
2. **Install Python dependencies (Python 3.10+):**
   ```bash
   pip install -r "<SKILL_DIR>/requirements.txt"
   ```
3. **Verify full skill health (`always use python -B` so `.pyc` bytecode is never written!):**
   ```bash
   python -B "<SKILL_DIR>/scripts/skill_evolver.py" health-check
   ```

---

## 2. Shared Folder Map (What Goes Where — STRICT RULES!)

| Folder / File | Purpose | Who Edits & Hygiene Rule |
|---|---|---|
| `00_SKILL_SOUL.md` & `01_MASTER_INDEX.md` | **Skill Soul & Master Index** — Dual-Mode `K-300` (SP:34 `|<---●--->|` + full tangential cross-section dots, zero concrete hatching in rebar views), Zero-Outside-Concrete, 4-Pillar GFC standard & complete file map | Read FIRST before every task; attach link in every response |
| `00_START_HERE_TEAM_COMMON_GUIDE.md` | **This file** — common rules & 5-step team workflow | Team leads / maintainers |
| `TEAM_MASTER_INDEX.md` | **Auto-generated live dashboard** of bridge maturity, verified codes, precautions & learned references | **AUTO-GENERATED** via `python -B scripts/team_sync_indexer.py rebuild` — never edit manually! |
| `SKILL.md` & `QUICKSTART.md` | Master `v3.0` workflow, 8-gate pre-flight checklist & `draftsman_orchestrator.py` CLI commands | Update only when adding a major permanent workflow |
| `draftsman_components/` & `component_drafting_sops/` | **Primary `v3.0` Draftsman Component Engine (`CMP-01..11` + `00..11` SOPs + `DRAFTSMAN_COMPONENTS_REGISTRY.json`)** with `IRC:112` `0 DEFICIT` auto-sizing (`rebar_area_engine.py`), single-polyline `135°` stirrups (`P-GLB-02`), and Missing-Component Stop-and-Ask Gate (`CMP-12..15`) | Parametric variables only; test via `draftsman_orchestrator.py` 4-Gate QA + Vision audit |
| `sheet_templates_lib/` | **Core CAD Engine (`sheet_cad_engine.py`, `rebar_area_engine.py`) + Part-2 Consultant Reference Sheet Library (`35` modules / `41` sheets)** | Keep `sheet_cad_engine.py` & `rebar_area_engine.py` 100% single-polyline & zero-deficit |
| `reference_hd_crops/` | **Curated HD Reference Image Bank (`41/41` sheets, `3,295` clean non-blank cropped PNG/JPG views & `8x/16x` sub-crops)** across all 4 consultant suites | Clean reference crops ONLY — zero blank images, zero PDFs, zero `.zip` files! |
| `team_contributions/` | `CONTRIBUTIONS_LEDGER.json` + `inbox/` (drop experimental `.py` scripts here before QA promotion) | **EVERYONE** logs work via `team_sync_indexer.py log` / `status` |
| `precautions/` | 9 per-bridge & per-view mistake-prevention checklists (`INDEX.md` + 8 topic files) | **EVERYONE** records real visual/CAD findings immediately via `skill_evolver.py add-precaution` (`K-290`) |
| `verified_codes/` | `INDEX.md` + `registry.json` — index of `54` proven reusable `.py` drawing generators | **CODES ONLY!** Zero `.png`, `.dxf`, `.pdf`, or `.dwg` files! |
| `learned_references/` | Sanitized `.md` cards distilled from consultant PDF/DXF reference drawings (`INDEX.md` + `catalog.json`) | Add via `scripts/learn_from_reference_drawing.py` (never copy raw PDF/DXF or personal PII!) |
| `components_lib/` & `scripts/` | Core Python CAD primitives, 5 modular component builders & full-sheet generators | Test every edit with `run_v2_complete_suite.py` + `hd_view_8x_subcrop_auditor.py` (`0` DXF errors, `0` loose `LINE`s)! |
| `knowledge_base/` & `templates/` | IRC:5/6/22/24/78/83/112/SP:114, HSR/JKSOR, 12 `bt_*.md`, `3,361`-subcrop research & variable wiring JSONs | Reference corpus & parametric schemas |

---

## 3. Mandatory 5-Step Team Improvement Workflow

1. **Check `TEAM_MASTER_INDEX.md` First:** See current `VERIFIED` / `IMPROVING` status and active owners.
2. **Read `00_SKILL_SOUL.md` + `01_MASTER_INDEX.md` + Matching `precautions/*.md`:** Reuse `sheet_templates_lib/` & `verified_codes/INDEX.md` generators — never start from scratch.
3. **Run 4-Gate Automated QA + 350 DPI `8x/16x` Sub-Crop Vision Audit:**
   - `0` `ezdxf` audit errors, `0` loose `LINE` entities, `0` dark RGB / outlawed yellow `ACI 2` leaks, `$LWDISPLAY = 0`.
   - `0` bars outside concrete, Dual-Mode `K-300` (`|<---●--->|` for line-drawn bars, ALL cross-section dots 100% visible & tangential, ZERO concrete hatching in rebar views), monotonic non-crossing callouts, and two-way `View <-> Schedule` mark parity (`uncalled == []` & `unscheduled == []`).
   - Run `python -B scripts/hd_view_8x_subcrop_auditor.py "<OUT_DIR>" --dpi 350 --grid 8` and inspect zoomed sub-crops against `reference_hd_crops/`!
4. **Log Any New Precaution, Reference Learning, or Verified Code:**
   ```bash
   python -B scripts/skill_evolver.py add-precaution --file VIEW_GAD_ELEVATION.md --code-prefix P-GAD --title "..." --problem "..." --prevention "..."
   python -B scripts/learn_from_reference_drawing.py "path/to/ref.pdf" --bridge-type PSCI --drawing-kind REBAR --title "..."
   python -B scripts/skill_evolver.py register-verified-code --id "my_code_v26" --title "..." --code-path "scripts/my_script.py" --views "..." --bridges "PSCI,TBEAM"
   ```
5. **Log Contribution & Rebuild `TEAM_MASTER_INDEX.md`:**
   ```bash
   python -B scripts/team_sync_indexer.py log --author "YourName" --bridge "TBEAM" --view "RF_GIRDER" --status "VERIFIED" --summary "..." --files "sheet_templates_lib/sh_rcc_tbeam_03_girder_rebar.py"
   python -B scripts/team_sync_indexer.py rebuild
   ```

---

## 4. Non-Negotiable Hygiene Rules (NEVER BREAK!)
1. **Always use `python -B`** (`PYTHONDONTWRITEBYTECODE=1`) so `__pycache__/*.pyc` is never created inside `bridge-gfc-suite/`.
2. **ZERO Secrets / API Keys / Tokens / Personal Machine Paths / Office Letters** inside the shared skill folder.
3. **ZERO `.zip`, `.dxf`, `.pdf`, `.dwg`, or stray `.png/.jpg` outside `reference_hd_crops/`** (curated reference HD cropped PNG/JPG images live strictly inside `reference_hd_crops/`; generated project outputs go in your local `Downloads/` task folder!).
4. **Shared Drive Policy (`K-301`):** Official Web Google Drive is `doforyouweb@gmail.com` — folders ONLY, NEVER upload `.zip` archives.
5. **Keep consultancy branding strictly neutral** (`Aaklan Infra Consultancy` or `--client`/`--consultant` CLI flags).
