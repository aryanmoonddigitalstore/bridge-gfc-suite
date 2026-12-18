# Bridge GFC Suite — Self-Improvement Change Log

## v2.0.0 (2026-12-15) — Modular Component-Composer, `design-line-smart-bridge-v2` Native Handover, Dual `.DXF`+`.LSP`, Report/BOQ & Self-Learning Engine
- **Added `scripts/ingest_v2_handover.py`:** Native intake for `design-line-smart-bridge-v2` (`schema_version: "design-line-smart-bridge-v7.0-external-drawing-handover"`, ZERO 3D rebar required!), complete bridge permutation detector (12 bridge types + 2+/3+ mixed spans + stepped transition piers + independent pier/abutment foundations), and deterministic `IS:1786 / IRC:112 / IRC:78` demand-driven rebar sizer (`Ast_prov >= max(Ast_req, Ast_min)`).
- **Added `components_lib/` (Modular Variable-Driven Ready-Made Component Programs):**
  - `cad_primitives.py` — Unified Dual `.DXF` (AutoCAD R2018) + OSNAP-safe `.LSP` (AutoLISP) emitter enforcing `M-01..M-34`, `ACI 7` / `ACI 150`, `$LWDISPLAY=0`, filleted rebar `LWPOLYLINE`s, `IS:2502` bar range paths (`|<---●--->|`), and `K-259` AI-explanatory metadata sidecar (`ai_guide.json`).
  - `comp_gad_views.py`, `comp_super_concrete.py`, `comp_super_steel.py`, `comp_deck_and_diaphragm.py`, `comp_bearings_joints.py`, `comp_pier_and_cap.py`, `comp_abutment_wings.py`, `comp_foundations.py` + `PROGRAM_REGISTRY.json`.
- **Added `scripts/component_sheet_composer.py`:** Generates every active bridge component separately in `01_Components/` (`1:1 mm` `.dxf` + `.lsp` + `bbs.json`) and dynamically combines them onto ISO A1/A3 Consultant GFC Sheets (`02_Combined_GFC_Sheets/`) with AutoCAD Dark (`#212830`) & White Paper (`.pdf`/`.png`) verification plots + `00_MASTER_DRAWING_BBS.json`.
- **Added `scripts/run_v2_complete_suite.py`:** One-command end-to-end production pipeline from `design-line-smart-bridge-v2` JSON -> Modular Components -> Combined A1/A3 GFC Sheets (`.dxf` + `.lsp` + `.pdf` + BBS) -> Complete Final Design Calculation Report (`.docx` + `.pdf`) -> Detailed Estimate & BOQ (`.xlsx` + `.pdf`, Haryana HSR / JKSOR / Custom SOR) -> 4-Gate QA Verifier.
- **Added `learning/` & `scripts/skill_evolver.py`:** Permanent self-improvement engine to record lessons, append user instructions, register/upgrade ready-made component programs, add SOR rates, and run skill health audits.
- **[2026-12-15]** Lesson recorded (ALL/cad_primitives): Applied dxf_clean_txt() globally in cad_primitives.py & component_sheet_composer.py to sanitize all DXF TEXT & dim overrides
- **[2026-12-15]** Registered verified code `superstructure_reinf_sheet_v21` (scripts/build_superstructure_reinf_sheet.py) into verified_codes/INDEX.md
- **[2026-12-15]** Auto-upgraded precaution `P-SUP-03` in `precautions/VIEW_SUPERSTRUCTURE_XSEC.md`: Short <=3-Char Bar Bubble Marks, Clear CL Labels & Offset Diaphragm Callouts
- **[2026-12-15]** Auto-upgraded precaution `P-PSCI-04` in `precautions/BRIDGE_PSCI_GIRDER.md`: Follow NHAI/Design-Line Multi-Sheet PSC Superstructure Reference Standard (Desktop/Drawings)
- **[2026-12-15]** Registered verified code `psc_ref_superstructure_suite_v22` (scripts/build_psc_superstructure_ref_suite.py) into verified_codes/INDEX.md
- **[2026-12-15]** Registered verified code `psc_ref_superstructure_suite_v22` (scripts/build_psc_superstructure_ref_suite.py) into verified_codes/INDEX.md
- **[2026-12-15]** Registered verified code `professional_gad_2sheet_v10` (scripts/build_professional_gad_2sheet.py) into verified_codes/INDEX.md
- **[2026-12-15]** Registered verified code `professional_gad_3sheet_v10` (scripts/build_professional_gad_3sheet.py) into verified_codes/INDEX.md
- **[2026-12-15]** Registered verified code `rcc_tgirder_complete_gfc_v10` (scripts/build_rcc_tgirder_complete_gfc.py) into verified_codes/INDEX.md
- **[2026-12-15]** Registered verified code `composite_steel_complete_gfc_v10` (scripts/build_composite_steel_complete_gfc.py) into verified_codes/INDEX.md

## v2.3 (2026-12-16) — Complete 229-File Skill Cleanup & 324-Subcrop Visual Precision Overhaul (`K-291` & `K-292`)
- Archived 107 legacy v1 / duplicate / web-app / leaked-reference files + deleted 33 `.pyc` bytecode files -> clean professional skill tree.
- Upgraded `cad_primitives.py`, `ingest_v2_handover.py`, all 5 `components_lib/comp_*.py` generators, `component_sheet_composer.py`, `run_v2_complete_suite.py`, and universal `hd_view_8x_subcrop_auditor.py` to `v2.3`.
- Eliminated 100% of concrete-protrusion, range-arrow-outside-concrete, crossing-leader, cross-sheet mark-collision, inter-view text-bleed, and white-plot SHX digit-smudging defects.
- **[2026-12-16]** Registered verified code `sheet_cad_engine_v24` (sheet_templates_lib/sheet_cad_engine.py) into verified_codes/INDEX.md
- **[2026-12-16]** Registered verified code `sht_psc_igirder_gad_sh01_v24` (sheet_templates_lib/sht_psc_igirder_gad_sh01_elevation_plan_girder_xsec_open_or_pile.py) into verified_codes/INDEX.md
- **[2026-12-16]** Registered verified code `sht_psc_igirder_gad_sh02_v24` (sheet_templates_lib/sht_psc_igirder_gad_sh02_transverse_sec_detail_a_notes_open_or_pile.py) into verified_codes/INDEX.md
- **[2026-12-16]** Registered verified code `surgical_hd_crop_v24` (scripts/surgical_hd_crop.py) into verified_codes/INDEX.md
- **[2026-12-16]** Auto-upgraded precaution `P-GLB-01` in `precautions/GLOBAL_CAD_AND_DIMENSION_PRECAUTIONS.md`: Template-Pack-First Stop-and-Ask Gate & 3-Span Stress Test (K-304)
- **[2026-12-16]** Auto-upgraded precaution `P-GLB-02` in `precautions/GLOBAL_CAD_AND_DIMENSION_PRECAUTIONS.md`: Single Continuous LWPOLYLINE 135-deg Seismic Stirrup (Zero Detached Crossing Hook Segments)
