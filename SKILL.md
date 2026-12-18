---
name: bridge-gfc-suite
description: Complete Self-Contained & Self-Improving Indian Bridge 3D-First BIM-to-2D GFC Drawing (.DXF + .LSP + .STEP + Interactive 3D Viewer), Final Design Calculation Report (.DOCX + .PDF) & Final BOQ Estimate (.XLSX + .PDF) Production Suite (`v4.0` — `K-306/K-307/K-308`: OpenCASCADE 3D B-Rep Concrete + Shapely Cover-Cage 3D Rebar + `cKDTree` 0-Protrusion/0-Clash QA + Universal Explicit Cut-Plane 2D Extractor + Component-Prefixed Layers & Named AutoCAD Blocks + 3-Tier Structural Rebar View-Visibility Intelligence across 24 Bridge Views + 2D Text-Collision Gate; backed by `v3.0` Draftsman 2D Fallback `CMP-01..11`, `IRC:112` `0 DEFICIT` Auto-Sizer, Mandatory Stop-and-Ask Gate for `CMP-12..15`, and Part-2 Consultant Reference Library `35` Modules / `41` Sheets & `3,295` HD Crops).
---

# Bridge GFC Suite (`bridge-gfc-suite` v4.0 — 3D-First Open-Source Component BIM → Universal 2D Views)

This skill is a **100% standalone, open-source Indian Bridge Engineering 3D-to-2D GFC Drawing, Design Calculation Report & BOQ Production Suite** (zero commercial BIM dependency).

Its **Primary Engine (`v4.0` — `core_3d/` + `components_3d/`)** builds each bridge component ONCE as a true `1:1 mm` **OpenCASCADE (`OCP`/`build123d`) 3D B-Rep Concrete Solid + Shapely Host-Face Cover-Cage 3D Rebar Cage** verified to **`0` 3D Protrusions, `0` 3D Bar-to-Bar Clashes, and `0` `IRC:112` Steel Deficit**, and then extracts ANY requested **Pure `1:1 mm` AutoCAD ModelSpace 2D View** (`.DXF` + `.LSP` + `300 DPI _WHITE.pdf/.png`) via an explicit 3D Cut Plane (`K-307`), Component-Owned Layers & Named AutoCAD Blocks (`K-307`), and **3-Tier Structural Rebar View-Visibility Intelligence (`K-308`)**.

For exotic bridge types (`CMP-12..15`: Well Caisson, PSC Box, Truss/Arch, Cable-Stayed), the skill strictly halts via the **Stop-and-Ask Gate** (`scripts/draftsman_orchestrator.py --check-only`). All 7 standard Indian highway bridge components (`3D-CMP-01..07`: RCC T-Beam, PSC I-Girder, Steel Composite Plate Girder, Multi-Cell Box Culvert, Pier+Cap, Abutment+Dirt Wall+Corbel+Return Wings, Pile Cap & Open Footing) PLUS the **One-Command App Handover ZIP Pipeline (`scripts/run_v4_from_handover.py`)** and **Layer-3 Consultant A1 GFC & GAD Composer (`core_3d/sheet_composer_a1.py`)** are **100% ACTIVE & 0-CLASH VERIFIED** in `v4.0` (`K-309`)!

> **Strict Bridge-Domain & Hygiene Discipline:** Exclusively for Indian Bridge Engineering (`IRC:5`, `IRC:6-2017`, `IRC:22`, `IRC:24`, `IRC:78-2014`, `IRC:83`, `IRC:112-2020`, `IRC:SP:114`, `IS:2502`, `SP:34`, `ISO 3766`, `ISO 128-3`, `MoRTH 5th Rev.`, `Haryana HSR Ch.27`, `J&K JKSOR 2022-24`). Neutral consultancy branding (`Aaklan Infra Consultancy` or user `--client`/`--consultant`) — zero personal/government office identity, zero secrets, and always run Python with `python -B`.

---

## 0. Mandatory 8-Gate Pre-Flight Checklist (`v4.0` — Read BEFORE Building ANY Drawing!)

1. **READ `00_SKILL_SOUL.md` & `01_MASTER_INDEX.md` FIRST** and link both in every response (`K-280`, `K-293`, `K-305..K-308`).
2. **FOLLOW `3D_TO_2D_CONVERSION_RULEBOOK.md` & `REBAR_VIEW_VISIBILITY_MATRIX.md`:**
   - Default 2D output = **Pure `1:1 mm` AutoCAD ModelSpace Views** (`.DXF` + `.LSP` + `_WHITE.pdf/.png`); wrap onto A1 Consultant Sheet only when `--pack-sheet` is requested (`K-307`).
   - Slice every Plan / Section / Top-Mat / Bottom-Mat with an **explicit 3D `CutPlaneSpec`** (`K-307`).
   - Tag every entity with its `component_id` via **BOTH Component-Prefixed Layers (`<COMP>__*`) AND Named AutoCAD Blocks (`<VIEW_ID>__<COMP>`)** so removing any component leaves `0` orphan lines (`leaked == []`, `K-307`).
   - Apply **`K-308` 3-Tier Rebar Visibility** (`PRIMARY_OWNED` bold + circular BBS bubble | `INTERFACE_ANCHORAGE` muted `REBAR_REF` dashed + plain `REF.` note, NO BBS double-counting | `SUPPRESSED` 100% hidden with concrete outline context preserved!).
3. **ENGINE ROUTING (`v4.0` Primary → `v3.0` Fallback → Stop-and-Ask Gate):**
   - If the requested component is active in `components_3d/` (`3D-CMP-01`: RCC T-Beam + Integral Cambered Deck + Diaphragms + NJ Crash Barriers — ANY span, width, skew), ALWAYS use **`v4.0` 3D-First (`core_3d/` + `components_3d/`)**!
   - If not yet migrated to `components_3d/`, run `python -B "<SKILL_DIR>/scripts/draftsman_orchestrator.py" --check-only` to route to `v3.0` (`CMP-01..11`) or trigger **`COMPONENT_SOP_MISSING_STOP_AND_ASK`** (exit code `2`) for `CMP-12..15`.
4. **REAL `IRC:112` `0 DEFICIT` SIZING & ZERO SKIPPED BARS:** Run `sheet_templates_lib/rebar_area_engine.py` (`verify_zero_deficit`); never delete slab/girder bars to avoid stirrup clash (nudge cleanly by `15–25 mm` instead so no `400 mm` blank gap appears!).
5. **SINGLE-POLYLINE `135°` STIRRUPS (`P-GLB-02`) & SP:34 DUAL-MODE (`K-300`):** Every `135°` stirrup = 1 continuous `LWPOLYLINE` with parallel hooks (zero X-crossing); Case A dots = 100% fully visible & tangential; Case B line-drawn arrays = 1 Representative Bar + `|<---●--->|` range arrow; ZERO concrete hatching in rebar views!
6. **4-GATE AUTOMATED QA ON EVERY VIEW:**
   - Gate 1 (3D): `protrusions == 0`, `clashes == 0`, `IRC:112 deficit == 0`.
   - Gate 2 (2D CAD): `dxf_errors == 0`, `loose_lines == 0`, `aci2 == 0`, `$LWDISPLAY == 0`, balanced `.lsp`, `leaked_excluded == []`.
   - Gate 3 (2D Layout & Parity): **`2D text_collisions == 0`** + `100%` `3D ↔ 2D ↔ BBS ↔ BOQ` parity.
   - Gate 4 (Vision Audit): Inspect rendered `300–350 DPI` `_WHITE.png` via Vision (`read_file`) before final delivery!
7. **PRECAUTIONS & TEAM LEDGER:** Read `precautions/GLOBAL_CAD_AND_DIMENSION_PRECAUTIONS.md` and log any new CAD lesson immediately into `precautions/*.md`.
8. **PUBLIC GITHUB & WEB DRIVE SYNC (`K-301 / K-309`):** Keep `https://github.com/aryanmoonddigitalstore/bridge-gfc-suite` (Public, `0` secrets) and `doforyouweb@gmail.com` Web Drive (`ZERO .zip files`) synced on every verified milestone.

---

## 1A. Primary `v4.0` 3D-First Engine CLI (`core_3d/` + `components_3d/` — `3D-CMP-01..07`)

```bash
# 1. ONE-COMMAND Unified App Handover ZIP (v7.x / v8.0) -> Full 3D Bridge + Pure 1:1 mm Views + Unified BBS + A1 GFC & GAD Sheets:
python -B "<SKILL_DIR>/scripts/run_v4_from_handover.py" "<PATH_TO_Handover.zip>" --out-dir "<OUT_DIR>" --pack-sheet --dpi 240

# 2. Run 3D-CMP-01 (RCC T-Beam + Cambered Deck + Diaphragms + NJ Crash Barriers) for ANY span / width / skew:
python -B "<SKILL_DIR>/components_3d/cmp3d_01_tbeam_slab.py" \
  --span 24.0 --width 11500 --carriageway 10500 --girders 4 --skew 20 \
  --out-dir "<OUT_DIR>" --dpi 300

# 3. Stress-Test Suites (T-Beam Skew, Substructure+Foundation, PSC+Steel Composite+Box Culvert):
python -B "<SKILL_DIR>/scripts/test_v4_cmp3d_01_stress.py"
python -B "<SKILL_DIR>/scripts/test_v4_substructure_stress.py"
python -B "<SKILL_DIR>/scripts/test_v4_superstructure_all_types.py"
```

---

## 1B. Fallback `v3.0` Draftsman 2D Component CLI (`scripts/draftsman_orchestrator.py` — `CMP-01..11`)

```bash
# 1. Check component availability & Stop-and-Ask gate:
python -B "<SKILL_DIR>/scripts/draftsman_orchestrator.py" --bridge-type TBEAM --spans "19.5,22.0,19.5" --foundation bored_pile --check-only

# 2. Run specific fallback 2D components (e.g., Pier, Abutment, Foundation, PSC, Steel, Box):
python -B "<SKILL_DIR>/scripts/draftsman_orchestrator.py" \
  --bridge-type TBEAM --spans "19.5,22.0,19.5" --foundation bored_pile --pier-style circular_columns --no-stone-pitching \
  --only "CMP-01,CMP-08,CMP-09,CMP-10" --out-dir "<OUT_DIR>" --dpi 300

# 3. Run from a Handover .ZIP / .JSON (Full Drawings + Design Report .DOCX/.PDF + BOQ .XLSX/.PDF):
python -B "<SKILL_DIR>/scripts/run_v2_complete_suite.py" "<PATH_TO_Handover.zip>" "<OUT_DIR>" --paper A1 --sor haryana_hsr_ch27
```

---

## 2. Self-Improvement & Health Check CLI (`scripts/skill_evolver.py`)

```bash
python -B "<SKILL_DIR>/scripts/skill_evolver.py" health-check
python -B "<SKILL_DIR>/scripts/hd_view_8x_subcrop_auditor.py" "<OUT_DIR>" --dpi 350 --grid 8
```
