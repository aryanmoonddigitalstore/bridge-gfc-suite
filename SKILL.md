---
name: bridge-gfc-suite
description: Complete Self-Contained & Self-Improving Indian Bridge 2D GFC Drawing (.DXF + .LSP), Draftsman Step-by-Step Component Architecture (`v3.0` — `K-305`: `11` Active Flexible Variable-Wired Components `CMP-01..CMP-11` + `11` Component SOPs + Real `IRC:112 / IS:1786 / IRC:78` `Ast/Asv` Auto-Sizer with `0 DEFICIT` + Mandatory Missing-Component Stop-and-Ask Gate for `CMP-12..15` + Part-2 Consultant Reference Library `35` Modules / `41` Sheets & `3,295` HD Crops), Final Design Calculation Report (.DOCX + .PDF) & Final BOQ Estimate (.XLSX + .PDF) Production Suite (Bridge-Domain Only). Handles ANY random span, width, foundation (`open_raft`/`bored_pile`), pier style (`circular_columns`/`wall_stadium`), and conditional toggles (`show_stone_pitching`, `include_lifting_lugs`, `include_crash_barrier`, `include_return_walls`, `include_stoppers`, `include_jacking_mesh`), emitting single-polyline `135-deg` stirrups (`P-GLB-02`), dual-mode `K-300` detailing, 100% bidirectional Vector BBS, native `1:1 mm` `.dxf` + `.lsp`, and 4-Gate QA + Vision Audit.
---

# Bridge GFC Suite (`bridge-gfc-suite` v3.0 — Draftsman Step-by-Step Component Architecture, `IRC:112` Zero-Deficit Auto-Sizer & `K-305` Edition)

This skill is a **100% standalone, deterministic, Draftsman Step-by-Step Indian Bridge Engineering 2D GFC Drawing, Final Design Calculation Report & Final BOQ Production Suite**. Rather than forcing fixed-span templates onto arbitrary projects or improvising raw drawings without structural sizing, `v3.0` drafts every bridge **component-by-component (`CMP-01..CMP-11`)** like a Senior Bridge Draftsman — reading handover/user variables, running real **`IRC:112-2020 / IS:1786 / IRC:78` `Ast/Asv` bar-area auto-sizing (`0 DEFICIT`)**, drawing **ONLY active components & bars** with **single-polyline `135°` closed stirrups (`P-GLB-02`)** and **100% bidirectional Vector BBS**, emitting native `1:1 mm` **`.DXF` + `.LSP` + `300/350 DPI` `_WHITE.pdf/.png`**, and stopping via the **Missing-Component Stop-and-Ask Gate (`K-304 / K-305`)** whenever an unbuilt exotic component (`CMP-12..15`: Well Caisson, PSC Box, Truss/Arch, Cable-Stayed) is requested.

> **Strict Bridge-Domain & Hygiene Discipline:** Exclusively for Indian Bridge Engineering (`IRC:5`, `IRC:6-2017`, `IRC:22`, `IRC:24`, `IRC:78-2014`, `IRC:83`, `IRC:112-2020`, `IRC:SP:114`, `IS:2502`, `SP:34`, `MoRTH 5th Rev.`, `Haryana HSR Ch.27`, `J&K JKSOR 2022-24`). Neutral consultancy branding (`Aaklan Infra Consultancy` or user `--client`/`--consultant`) — zero personal/government office identity, zero reference leaks, and always invoke Python with `python -B` (`PYTHONDONTWRITEBYTECODE=1`) so `__pycache__` never pollutes the skill folder.

---

## 0. Mandatory 8-Gate Pre-Flight Checklist (`v3.0` — Read BEFORE Building ANY Drawing!)

1. **THE SKILL SOUL (`00_SKILL_SOUL.md`) & SEPARATE MASTER INDEX (`01_MASTER_INDEX.md`) — MANDATORY FIRST READ & ATTACH WITH EVERY RESPONSE!:**
   - Always read **`00_SKILL_SOUL.md`** and **`01_MASTER_INDEX.md`** FIRST and link both in every response (`K-280`, `K-293`, `K-304` & `K-305`).
   - Enforces Quality-Over-Speed (`K-284`), Draftsman Component-by-Component Flexibility (`K-305`), Real `IRC:112` `Ast/Asv` `0 DEFICIT` Auto-Sizing (`rebar_area_engine.py`), Single-Polyline `135°` Stirrups (`P-GLB-02`), Dual-Mode `K-300` Rebar Law (`|<---●--->|` for line-drawn bars + 100% full visible tangential cross-sectional dots + zero concrete hatching in rebar views), Zero Bar-Outside-Concrete Containment (`K-280/K-292`), Native AutoCAD Entities (`LWPOLYLINE` + `DIMENSION` + `LEADER`, zero loose `LINE`s — `K-281`), and Monochrome Jet-Black White-Plot Hierarchy (`K-285/K-293`).
2. **MANDATORY STAGE 0.5 COMPONENT AVAILABILITY & STOP-AND-ASK GATE (`scripts/draftsman_orchestrator.py --check-only` — `K-304 / K-305` — NEVER SKIP!):**
   - Run `python -B "<SKILL_DIR>/scripts/draftsman_orchestrator.py" --handover "<Handover.zip>" --check-only` (or `--bridge-type ... --spans ... --foundation ... --check-only`) **BEFORE** generating any drawing!
   - If the output is **`COMPONENT_SOP_MISSING_STOP_AND_ASK`** (exit code `2` — e.g. `well_caisson`, `PSC_BOX`, `TRUSS`, `ARCH`, `CS`, `EXTRA`): **STOP IMMEDIATELY!** NEVER improvise amateur generic drawings. Report the exact missing component (`CMP-12..15`) to the user and ask to build & register a new permanent Draftsman Component SOP & Builder first!
   - If **`READY`**: run `draftsman_orchestrator.py` for **1 requested component (`--only CMP-02`) OR the full multi-component bridge set** with full `--overrides-json` flexibility!
3. **Live Team Dashboard (`00_START_HERE_TEAM_COMMON_GUIDE.md` + `TEAM_MASTER_INDEX.md`):**
   - Check `TEAM_MASTER_INDEX.md` before modifying code; log improvements via `python -B scripts/team_sync_indexer.py log ...` and `rebuild`.
4. **Per-Bridge & Per-View Precautions (`precautions/INDEX.md`):**
   - Read `precautions/GLOBAL_CAD_AND_DIMENSION_PRECAUTIONS.md` (incl. `P-GLB-02` Single-Polyline `135°` Stirrup Law) + matching view/bridge precaution files.
5. **Component Draftsman SOPs (`component_drafting_sops/00_DRAFTSMAN_SOP_INDEX.md`):**
   - Follow the variable map and conditional rules in `component_drafting_sops/01..11` for each component (`CMP-01..11`).
6. **3D <-> 2D Component Shape Parity (`scripts/render_3d_model_view.py`):**
   - Honor `geometry_3d.component_shapes` when a `design-line-smart-bridge-v2` handover ZIP is provided.
7. **Scale-Aware `1:1 mm` Geometry + Live `<>` Associative Dimensions + 4-Gate Automated QA:**
   - Every generated sheet is automatically verified by `audit_generated_sheet()`: `0` DXF audit errors, `$LWDISPLAY=0`, `0` loose `LINE`s, `0` `ACI 2` yellow, balanced `.lsp`, `0` Ast/Asv/Z deficit, and `100%` bidirectional BBS/Mark parity!
8. **Mandatory Visual Inspection Gate (`read_file` on `_WHITE.png` + `scripts/hd_view_8x_subcrop_auditor.py` — `K-286 / K-292`):**
   - Always visually inspect generated `_WHITE.png` renders (and `350 DPI` zoomed sub-crops on dense junctions) to confirm ZERO overlaps before final delivery!

---

## 1A. Primary `v3.0` Draftsman Component CLI (`scripts/draftsman_orchestrator.py` — `CMP-01..CMP-11`, ANY Random Span & Toggles, `K-305`)

```bash
# 1. Check component availability & Stop-and-Ask gate first:
python -B "<SKILL_DIR>/scripts/draftsman_orchestrator.py" --bridge-type TBEAM --spans "19.5,22.0,19.5" --foundation bored_pile --check-only

# 2. Run a COMPLETE flexible multi-component bridge set (ANY random spans, NO stone pitching, circular 3-col piers, 2x4 bored piles):
python -B "<SKILL_DIR>/scripts/draftsman_orchestrator.py" \
  --bridge-type TBEAM --spans "19.5,22.0,19.5" --foundation bored_pile --pier-style circular_columns --no-stone-pitching \
  --overrides-json '{"overall_width_mm": 11500, "carriageway_mm": 10500, "n_cols": 3, "n_pile_rows": 2, "n_pile_cols": 4, "include_lifting_lugs": true}' \
  --out-dir "<OUT_DIR>" --dpi 300

# 3. Run ONLY 1 or 2 requested components interactively (maximum flexibility!):
python -B "<SKILL_DIR>/scripts/draftsman_orchestrator.py" \
  --bridge-type TBEAM --spans "17.8" --only "CMP-02,CMP-06" \
  --overrides-json '{"ast_bot_mid_req_mm2": 6900, "include_crash_barrier": false}' \
  --out-dir "<OUT_DIR>" --dpi 300

# 4. Run directly from a `design-line-smart-bridge-v2` Handover `.ZIP` or `.JSON`:
python -B "<SKILL_DIR>/scripts/draftsman_orchestrator.py" --handover "<PATH_TO_Handover.zip>" --out-dir "<OUT_DIR>" --dpi 300

# 5. Part-2 Reference Sheet Template Library (`sheet_templates_lib/` — 35 Modules / 41 Reference Sheets):
python -B -c "from sheet_templates_lib import build_standardized_sheet; build_standardized_sheet('psc_igirder_gad_sh01', {'foundation_type': 'bored_pile'}, out_dir='out_sheets', dpi=350)"
```

---

## 1B. Complete Multi-Sheet Handover Pipeline (Handover `.ZIP` or `.JSON` -> Drawings + Report + BOQ + 4-Gate QA)

```bash
# 1. Run Complete GFC Suite (Stage 0 Ingest -> 01_Components -> 02_Combined_GFC_Sheets -> 03_Design_Report -> 04_Estimate_BOQ -> 05_QA_Report)
python -B "<SKILL_DIR>/scripts/run_v2_complete_suite.py" \
  "<PATH_TO_Handover_Pack.zip_OR_Handover.json>" \
  "<OUT_DIR>" \
  --paper A1 \
  --style design_line_consultant_a1 \
  --sor haryana_hsr_ch27 \
  --client "CLIENT / PWD DEPARTMENT" \
  --consultant "AAKLAN INFRA CONSULTANCY" \
  --prefix "DL-BRG" \
  --dpi 220

# 2. Optional Custom Component Combination onto Shared Sheets
python -B "<SKILL_DIR>/scripts/run_v2_complete_suite.py" \
  "<HANDOVER.json>" "<OUT_DIR>" \
  --combine "gad_main;span_grp_1_tbeam;deck_and_diaphragm;pier_cap_shaft+pier_foundation;abutment_wings+abutment_foundation"

# 3. Mandatory 350 DPI View-Crop & 8x Sub-Crop Visual Audit Gate
python -B "<SKILL_DIR>/scripts/hd_view_8x_subcrop_auditor.py" "<OUT_DIR>" --dpi 350 --grid 8
```

### Deliverables Generated by `run_v2_complete_suite.py`
| Folder | Deliverables | `v2.3` Engineering Guarantees |
|---|---|---|
| `00_Handover_Normalized/` | `normalized_bridge_project.json` | Per-span groups, stepped pier `>=50 mm` audit, collision-free IS:1786 rebar (`>=40 mm` gap), separate Pier vs Abutment foundations |
| `01_Components/<comp_id>/` | `<comp_id>_1to1.dxf`, `.lsp`, `_bbs.json` | Pure `1:1 mm` sheet-independent floating component drawings & BBS |
| `02_Combined_GFC_Sheets/` | `01_SH01_GAD..NN.dxf`, `.lsp`, `_DARK.png`, `_WHITE.png`, `_WHITE.pdf`, `.ai_guide.json`, `00_MASTER_DRAWING_BBS.json`, `.csv` | Zero loose `LINE`s, zero bar-outside-concrete, scale-aware view packing, complete K-285 Right Tower (`IS:2502` vector BBS, Fab, Compliance, Seat-Qualified Bearings, Design Basis, `IRC:112 Ld/L0` Table & Boxed Notes) |
| `03_Design_Report/` | `00_COMPLETE_BRIDGE_DESIGN_REPORT.docx`, `.pdf` | Executive summary, RL matrix, 3D geometry, FEA envelopes, IRC checks, bearings & 100% Master BBS sync |
| `04_Estimate_BOQ/` | `00_BRIDGE_DETAILED_ESTIMATE_BOQ.xlsx`, `.pdf`, `BOQ_SUMMARY.json` | 5-sheet live-formula Excel (`Abstract`, `Detailed BOQ`, `Measurements`, `Master BBS Sync`, `SOR Rates`), `0.000 MT` steel delta |
| `05_QA_Report/` | `QA_VERIFICATION_REPORT.json` | 4-Gate Bidirectional QA: `0` DXF errors, `0` dark RGB / yellow `ACI 2`, `0` loose `LINE`s, balanced `.lsp`, `uncalled == []` & `unscheduled == []`, `100%` doc sync |

---

## 2. Modular Component Library (`components_lib/` + Specialist Full-Sheet Generators)

| Module / Script | Engineering Scope |
|---|---|
| `components_lib/comp_gad_views.py` | Multi-span / mixed-type Elevation (per-support river-bed & 3D scour, concentric `e=0` abutments, `320x300` corbel, flush bearings on `BEARING` layer), Double-Line Split Plan, Enlarged Pier `DETAIL - 'B'` |
| `components_lib/comp_superstructure.py` | `TBEAM` / `PSCI` / `BOX` (`V01` Elevation with in-concrete 3-zone stirrup ranges + 1-bar `G4` vertical range + `135 deg` `G1A`, `V02` Mid-Span `Sec A-A` 4-leg stirrups + `G5` bulb link, `V03` Support `Sec B-B`), `SLAB`/`VSLAB` (`G1..G4`), `BOXB` (`BX1..BX5`), Composite Steel (`ST-TF..ST-XB` + K-bracing) |
| `components_lib/comp_deck_diaphragm_bearings.py` | Cambered Deck & true inward-normal NJ Crash Barrier (`D1..D5A`, per-span `<=12 m` stock-lapped `D3`), Monolithic End Cross-Girder (`XG1..XG4`, `260 mm` jack clearance), 2-Way Serpentine Pedestal Plan & `Sec I-I` (`BP1`, `BP2`) |
| `components_lib/comp_substructure.py` | Pier (`V01` Trans. Elev with pedestals/stoppers/base stub & in-concrete `PC4`/`P3`/`P3A` ranges, `V02` 6-leg `Sec B-B`, `V03` `hoop_circular_135` `Sec C-C`, `V04` Cap Plan); Abutment (`V01` Side Sec with vertical Dirt Wall + `320x300` Corbel + Approach Slab `AS1/AS2`, `V02` Front Elev, `V03` Cap & U-Wing Plan with `A7` `45 deg` corner haunches) |
| `components_lib/comp_foundations.py` | Distinct `PF1..PP2` (Pier) vs `AF1..AP2` (Abutment) marks; inward `90 deg` pile anchorage hooks (`11`), `75 mm` dashed embedment, trimmed `150 mm` PCC, starter stub, in-concrete plan ranges, `<=12 m` lapped binders & circular spiral (`67`) |
| `scripts/build_gad_elevation_only.py`, `build_professional_gad_2sheet.py`, `build_professional_gad_3sheet.py` | Standalone `1:1 mm` / 2-sheet / 3-sheet consultancy GAD packages (stone pitching opt-in only, default OFF) |
| `scripts/build_psc_superstructure_ref_suite.py`, `build_rcc_tgirder_complete_gfc.py`, `build_composite_steel_complete_gfc.py`, `build_superstructure_reinf_sheet.py` | Specialist 5-sheet reference-grade PSC I-Girder, RCC T-Girder (`1,000`-subcrop KB), and Composite Steel (`1,272`-subcrop KB) GFC suites |

---

## 3. Self-Improvement & Skill Evolution CLI (`scripts/skill_evolver.py` — Exact Flags)

```bash
# 1. Full Health Check (verifies programs, registries, zero .pyc, zero binary pollution)
python -B "<SKILL_DIR>/scripts/skill_evolver.py" health-check

# 2. Add a Permanent Visual / CAD Precaution (K-290 Auto-Precaution Rule)
python -B "<SKILL_DIR>/scripts/skill_evolver.py" add-precaution \
  --file VIEW_SUBSTRUCTURE_AND_FOUNDATION.md --code-prefix P-SUB \
  --title "Inward Pile Hooks" --problem "Outward hook pierced 150mm overhang" \
  --prevention "Always bend outer pile hooks 90 deg inward toward pile centerline."

# 3. Record a Mistake Lesson or User Instruction
python -B "<SKILL_DIR>/scripts/skill_evolver.py" record-lesson \
  --bridge-type ALL --component comp_foundations --mistake "..." --root-cause "..." --fix "..." --verified
python -B "<SKILL_DIR>/scripts/skill_evolver.py" record-instruction --title "..." --rule "..."

# 4. Add/Update a Custom State PWD SOR Rate
python -B "<SKILL_DIR>/scripts/skill_evolver.py" add-sor-rate \
  --schedule haryana_hsr_ch27 --item-key rebar_hysd --code "HSR-27.38" \
  --description "HYSD Fe500D TMT Reinforcement" --unit MT --rate 78500 --morth-ref "Cl. 1600/2700"

# 5. Register a New Component Program or Verified Code
python -B "<SKILL_DIR>/scripts/skill_evolver.py" register-program \
  --id comp_new --name "..." --module components_lib.comp_new --entry-function build_component \
  --scope superstructure --bridge-types "CS,EXTRA" --version "2.3.0"
python -B "<SKILL_DIR>/scripts/skill_evolver.py" register-verified-code \
  --id "new_code_v23" --title "..." --code-path "scripts/new_code.py" --views "..." --bridges "ALL"

# 6. Learn From User Reference PDF/DXF or Sample Style
python -B "<SKILL_DIR>/scripts/learn_from_reference_drawing.py" "<ref.dxf|ref.pdf>" --bridge-type TBEAM --drawing-kind REBAR --title "..."
python -B "<SKILL_DIR>/scripts/style_profile_manager.py" learn "<sample.pdf|sample.dxf>" --id "<style_id>" --name "<Style Name>"
```

---

## 4. Non-Negotiable `v2.3` Dual-Contrast ACI Palette & Quality Gates

1. **Canonical Dual-Contrast AutoCAD ACI Palette (`$LWDISPLAY = 0`, ZERO Dark RGB, ZERO Yellow `ACI 2`):**
   - `ACI 7`: `CONC_OUTLINE`, `BAR_MARK`, `TEXT_TITLE`, `TEXT_NOTE`, `TABLE_GRID`, `BORDER`, `TITLEBLOCK` (bright white on `#181f27` dark / crisp ink-black on white paper)
   - `ACI 150`: `DIMENSIONS` (sky blue on dark / royal navy on white)
   - `ACI 140`: `STEEL_MAIN` (distinct structural steel teal-blue)
   - `ACI 1`: `BEARING` & `REBAR_MAIN` (crimson red)
   - `ACI 4`: `REBAR_STIRRUP` & `CENTERLINE` (cyan -> dark slate teal on white)
   - `ACI 30`: `REBAR_DIST` (orange)
   - `ACI 6`: `PT_CABLE` (magenta)
   - `ACI 3`: `RANGE_ARROW` & `WATER_LEVEL` (green -> deep forest green on white)
   - `ACI 8 / 9`: `CONC_HIDDEN` & `CONC_HATCH` (non-rebar views only)
2. **4-Gate Automated QA + 350 DPI `8x` Sub-Crop Vision Verification:** Every run must achieve `"all_gates_pass": true` (`0` DXF errors, `0` loose `LINE`s, balanced `.lsp`, `uncalled_bbs_marks == []`, `unscheduled_called_marks == []`, `0.000 MT` BBS-Report-BOQ delta) AND pass zoomed HD sub-crop visual inspection before delivery.
3. **Curated Reference HD Crops & Cloud Sync Discipline (`K-301`):** Clean, non-blank reference HD cropped view & sub-crop images across all 4 suites (`41/41` sheets, zero PDFs/DXFs/blank tiles, `MAX_PATH`-safe) reside inside `reference_hd_crops/` (`INDEX.md` + `MANIFEST.json`). Sync skill + reference crops as **folders only (NEVER `.zip` files)** to Web Google Drive (`doforyouweb@gmail.com`), removing superseded Drive folders — never sync to Desktop `G:\My Drive\`.
