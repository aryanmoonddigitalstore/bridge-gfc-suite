# Bridge GFC Suite (`bridge-gfc-suite` v2.6) — Complete Self-Contained AI Skill Transfer & Install Guide

> **What is inside this package?**
> The **COMPLETE, self-contained, self-improving Indian Bridge Engineering 2D CAD Drawing (`.DXF` + `.LSP`), 35-Module / 41-Sheet Standardized Consultant Template Library (`sheet_templates_lib/`), Curated `41/41`-Sheet Reference HD Crop Bank (`reference_hd_crops/`, `3,295` clean images), Final Design Report (`.DOCX` + `.PDF`), Final BOQ Estimate (`.XLSX` + `.PDF`), `3,361`-Subcrop Reference Knowledge Base, Precautions Bank, `54` Verified Reusable Drawing Codes & Universal `350 DPI` `8x/16x` Sub-Crop Auditor** (`v2.6`) — zero secrets, zero `.pyc`, zero `.zip`, 100% portable to ANY computer or AI agent!

---

## 1. Clean Folder Architecture Inside `bridge-gfc-suite/`

| Folder / File | Purpose |
|---|---|
| `00_SKILL_SOUL.md` & `01_MASTER_INDEX.md` | Mandatory Soul rules (`K-280..K-301`, Dual-Mode `K-300`) & complete Master Index of every file in the skill |
| `SKILL.md` & `QUICKSTART.md` | Master `v2.6` workflow, 7-gate pre-flight protocol, and 60-second CLI reference |
| `sheet_templates_lib/` | **35 Standardized Parametric Consultant Sheet Generators (`41` sheets)** across PSC GAD/Substructure, PSC Superstructure, RCC T-Girder & Composite Steel + Bored Pile (`SHEET_LIBRARY_REGISTRY.json` v2.6.0, `sheet_cad_engine.py`) |
| `reference_hd_crops/` | **Curated HD Cropped Reference Image Bank (`41/41` reference sheets, `3,295` clean non-blank views & `8x/16x` sub-crops)** across all 4 suites |
| `precautions/` | 9 per-bridge & per-view mistake-prevention checklists (`INDEX.md` + 8 topic files), auto-upgraded via `skill_evolver.py add-precaution` |
| `verified_codes/` | Reusable verified Python drawing code index (`INDEX.md` + `registry.json` — `54` codes, **CODES ONLY**) |
| `learned_references/` | Distilled engineering cards from `3,361` HD sub-crops of real consultant PDF/DXF reference bridge sets (`INDEX.md` + `catalog.json`) |
| `components_lib/` | Modular sheet-independent `1:1 mm` floating CAD generators (`cad_primitives.py`, `comp_gad_views.py`, `comp_superstructure.py`, `comp_deck_diaphragm_bearings.py`, `comp_substructure.py`, `comp_foundations.py`, `PROGRAM_REGISTRY.json`) |
| `scripts/` | Production pipelines: `run_v2_complete_suite.py`, `ingest_v2_handover.py`, `component_sheet_composer.py`, `build_v2_report_and_estimate.py`, `hd_view_8x_subcrop_auditor.py`, `render_3d_model_view.py`, specialist GAD/PSCI/T-Beam/Composite-Steel suites, `learn_from_reference_drawing.py`, `style_profile_manager.py`, `skill_evolver.py`, `team_sync_indexer.py`, `export_clean_skill.py` |
| `knowledge_base/` | Complete Indian Bridge Engineering corpus: `IRC:5`, `IRC:6-2017`, `IRC:22/24`, `IRC:78/83`, `IRC:112-2020`, `IRC:SP:114`, `IS:2502`, `MoRTH`, `Haryana HSR Ch.27`, `J&K JKSOR`, `12` bridge-type guides (`bridge_types/bt_*.md`), and `3,361`-image pixel-verified PSCI/T-Girder/Composite-Steel research |
| `templates/` | Machine-readable component & reference variable-to-rebar wiring JSON schemas (`component_templates_kb.json`, `*_variable_wiring.json`) |
| `rules/`, `styles/`, `references/` | Extensible drafting rules index (`DRAFTING_RULES_INDEX.json`), dual-contrast A1 style profiles (`STYLE_INDEX.json`), and canonical `handover_schema.v1.json` |
| `learning/`, `team_contributions/`, `examples/` | CAD mistakes pre-flight, user instructions ledger, learned lessons JSONL, custom SOR rates, team ledger, and `sample_3span_tbeam_pile_handover.json` |

---

## 2. How to Install on ANY Computer (2 Minutes)

### Step 1: Copy `bridge-gfc-suite/` into Your AI Agent's Skills Directory
- **Google Antigravity:** `~/.gemini/config/skills/bridge-gfc-suite/`
- **Codex CLI:** `~/.codex/skills/bridge-gfc-suite/`
- **Claude Code:** `~/.claude/skills/bridge-gfc-suite/`
- **Grok CLI:** `~/.grok/skills/bridge-gfc-suite/`

### Step 2: Install Python Dependencies (Python 3.10+)
```bash
pip install -r "<SKILL_DIR>/requirements.txt"
```

### Step 3: Verify Installation Health
```bash
python -B "<SKILL_DIR>/scripts/skill_evolver.py" health-check
```
Expected output: `"ok": true, "issues": []`.

---

## 3. Quick Production Commands (`design-line-smart-bridge-v2` Handover `.ZIP` or `.JSON`)

```bash
# 1. Generate Complete Multi-Sheet GFC Pack + Final Design Report (.docx/.pdf) + Final BOQ (.xlsx/.pdf) + 4-Gate QA
python -B "<SKILL_DIR>/scripts/run_v2_complete_suite.py" "<Handover_Pack.zip>" "<OUT_DIR>" --paper A1 --sor haryana_hsr_ch27 --dpi 220

# 2. Run Mandatory 350 DPI View-Crop & 8x Sub-Crop Visual Gate
python -B "<SKILL_DIR>/scripts/hd_view_8x_subcrop_auditor.py" "<OUT_DIR>" --dpi 350 --grid 8

# 3. Generate TRUE 1:1 mm Full-Sheet GAD Longitudinal Elevation-Only (Live <> Dims + ISO A1 Viewport)
python -B "<SKILL_DIR>/scripts/build_gad_elevation_only.py" "<Handover_Pack.zip>" "<OUT_DIR>/GAD_1to1" --paper A1 --dpi 220

# 4. Inspect ANY Individual Component's 3D Shape (4-View X-Ray: Elevation, End, Plan, 3D Iso)
python -B "<SKILL_DIR>/scripts/render_3d_model_view.py" "<Handover_Pack.zip>" --inspect-component A1_ --out "<OUT_DIR>/a1_xray.png"

# 5. Teach the Skill From ANY Reference PDF or DXF Drawing
python -B "<SKILL_DIR>/scripts/learn_from_reference_drawing.py" "<ref.dxf|ref.pdf>" --bridge-type PSCI --drawing-kind GAD --title "Reference Title"
```
