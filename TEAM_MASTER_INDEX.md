# Bridge GFC Suite — TEAM MASTER INDEX & WORK DASHBOARD (`TEAM_MASTER_INDEX.md`)

> **Auto-Generated:** `2026-12-16 15:57` | **Skill Version:** `v2.6`  
> **Common Guide (Read First):** [00_START_HERE_TEAM_COMMON_GUIDE.md](00_START_HERE_TEAM_COMMON_GUIDE.md)  
> **How to Update This Dashboard:** Never edit manually — run `python scripts/team_sync_indexer.py log ...` and `python scripts/team_sync_indexer.py rebuild`.

---

## 1. Live Snapshot (All Shared Team Assets)
- **Verified Reusable `.py` Drawing Codes:** `54` ([verified_codes/INDEX.md](verified_codes/INDEX.md))
- **Per-Bridge & Per-View Precaution Files:** `8` ([precautions/INDEX.md](precautions/INDEX.md))
- **Learned Consultant Reference Drawings:** `3` ([learned_references/INDEX.md](learned_references/INDEX.md))
- **Logged Team Contributions:** `7` ([team_contributions/CONTRIBUTIONS_LEDGER.json](team_contributions/CONTRIBUTIONS_LEDGER.json))
- **Staging Inbox Scripts (`team_contributions/inbox/`):** `0`

---

## 2. Bridge-Type & View Maturity Matrix (Pick What Needs Improvement Next!)

| Bridge Type | Drawing / View Scope | Status | Owner | Active Code ID | Next Improvements Needed |
|---|---|---|---|---|---|
| **PSCI (PSC I-Girder)** | GAD Longitudinal Elevation-Only (1:1 mm + Live <> + 3D Shapes) | `VERIFIED` | Core Team / Ded Sayani | `gad_elevation_only_v21` | Add optional GAD Plan + Typical Cross-Section companion sheet in 1:1 mm |
| **PSCI (PSC I-Girder)** | 5-Sheet Superstructure Reinf. Suite (SH01 L-Girder, SH02 Cable Profile, SH03 Deck Slab, SH04 End Block, SH05 Cross Girders) | `VERIFIED` | Core Team / Open for Team Polish | `psc_ref_superstructure_suite_v22` | Refine dense AutoCAD visual detailing, exact bar cut-lengths, curved cable anchor pockets, and full-scale AutoCAD linetype/text weights against Desktop/Drawings |
| **TBEAM & SLAB (RCC T-Beam / Solid Slab)** | Superstructure + Deck + Substructure Modular GFC | `VERIFIED` | Open for Team Contributors | `comp_superstructure_v23` | Create dedicated NHAI reference-matched multi-sheet RCC T-Beam & Solid Slab scripts matching real consultant drawings |
| **SPLATE / SBOX (Steel Plate & Composite)** | Composite Steel Girder + Shear Studs + Splice + Cross-Bracing | `VERIFIED` | Open for Team Contributors | `comp_superstructure_v23` | Add detailed bolted field splice, bearing/intermediate stiffeners, precamber diagram, and fabrication schedule |
| **SUBSTRUCTURE & FOUNDATIONS (All Types)** | Pier, Stepped Transition Pier, Abutment (Wall/Spill/Counterfort), Pile Cap, Bored Piles, Open Footing, Well | `VERIFIED` | Open for Team Contributors | `comp_substructure_v20, comp_foundations_v20` | Build dedicated reference-matched Abutment SH-1/SH-2 & Pile Cap/Pier Rebar sheets matching Desktop/Drawings/Substructure/ |
| **BOXB (RCC Box Culvert / Minor Bridge)** | 1-Cell / 2-Cell Box Barrel, Wing Walls, Curtain Walls, Haunches | `VERIFIED` | Open for Team Contributors | `comp_superstructure_v23` | Add dedicated reference-matched Box Culvert GAD + RF sheet generator |

---

## 3. Team Contributions Log (Who Improved What)

| ID | Date | Contributor | Bridge | Scope | Status | Summary & Files |
|---|---|---|---|---|---|---|
| `C-007` | 2026-12-16 | Ded_Sayani | `ALL` | DRAFTSMAN_V3_11_COMPONENTS | `VERIFIED` | Shifted bridge-gfc-suite to v3.0 Draftsman Step-by-Step Component Architecture (CMP-01..11, SOPs 00..11, IRC:112 0-deficit auto-sizer, single-polyline 135-deg stirrups, unified draftsman_orchestrator.py, 17/17 PASS) (`draftsman_components/`, `component_drafting_sops/`, `scripts/draftsman_orchestrator.py`, `00_SKILL_SOUL.md`) |
| `C-006` | 2026-12-16 | Ded Sayani (Antigravity) | `ALL_41_SHEETS` | FULL_LIBRARY_v2.6 | `VERIFIED` | K-299 exhaustive 1-to-1 reference gap closure across all 35 modules/41 sheets + K-300 dual-mode rebar law (SP:34 two-line + 100% full visible tangential dots + zero hatch in rebar views); 41/41 350 DPI QA PASS (0 DXF err, 0 loose LINEs, 100% BBS parity) + 3272 HD sub-crops. (`sheet_templates_lib/sheet_cad_engine.py`, `sheet_templates_lib/sht_*.py`, `precautions/*.md`) |
| `C-005` | 2026-12-16 | Ded Sayani (Antigravity) | `PSCI+TBEAM+STEEL_COMPOSITE` | ALL_41_STANDARDIZED_SHEETS | `VERIFIED` | Built & visually verified at 350 DPI all 35 self-descriptive parametric Python sheet templates emitting 41/41 standardized sheets (246 artifacts: .dxf + .lsp + _WHITE.pdf + _WHITE.png + _DARK.png + .ai_guide.json, 0 DXF errors, 0 loose LINEs, 100% BBS mark parity) backed by 3,361/3,361 pixel-audited HD sub-crops. (`00_SKILL_SOUL.md`, `01_MASTER_INDEX.md`, `SKILL.md`, `sheet_templates_lib/SHEET_LIBRARY_REGISTRY.json`) |
| `C-004` | 2026-12-16 | Ded Sayani (v2.3 Audit) | `ALL` | ALL_COMPONENTS_AND_DOCS_V23 | `VERIFIED` | 229-file skill cleanup + 324-subcrop visual precision upgrade across all 5 modular CAD generators, sheet composer, universal 350 DPI sub-crop auditor, styles, rules, and docs (v2.3). (`components_lib/cad_primitives.py`, `components_lib/comp_gad_views.py`, `components_lib/comp_superstructure.py`, `components_lib/comp_deck_diaphragm_bearings.py`) |
| `C-003` | 2026-12-15 | Kapil Dev & Ded Sayani | `PSCI` | ALL_10_SUPERSTRUCTURE_SHEETS_VARIABLE_WIRING | `VERIFIED` | Deep visual 8-part sub-crop research across all 10 HD PSC Superstructure sheets (01_BEARING_FORCE..10_RF_DETAILS_OF_L-GIRDER) with complete cross-sheet variable wiring & 75+ bar-mark dynamic sizing engine (Dia, Nos, Spacing, Cut-Length) (`knowledge_base/PSC_SUPERSTRUCTURE_10SHEETS_COMPLETE_VARIABLE_AND_REBAR_BINDING_RESEARCH.md`, `templates/psc_superstructure_10sheets_variable_wiring.json`) |
| `C-002` | 2026-12-15 | Kapil Dev & Ded Sayani (Core) | `PSCI` | 5-Sheet Reference-Matched PSC Superstructure Suite + 15 Reference Drawings Learned | `IMPROVING` | Studied all 15 reference PDFs in Desktop/Drawings (with 40 2x2 sub-zoom crops), saved 7 structured reference learning docs into learned_references/, added P-PSCI-04 precaution, and built 5-sheet build_psc_superstructure_ref_suite.py (SH01 L-Girder, SH02 Cable Profile, SH03 Deck Slab, SH04 End Block, SH05 Cross Girders). (`scripts/build_psc_superstructure_ref_suite.py`, `learned_references/INDEX.md`, `precautions/BRIDGE_PSCI_GIRDER.md`) |
| `C-001` | 2026-12-15 | Kapil Dev & Ded Sayani (Core) | `ALL / PSCI` | Skill v2.1 Core Architecture (1:1 mm Model Space, Live <> Dims, 3D X-Ray, Precautions, Verified Codes, PDF/DXF Learner) | `VERIFIED` | Upgraded cad_primitives.py & build_gad_elevation_only.py to TRUE 1:1 mm Model Space with live <> associative dims (DIMSCALE, DIMLFAC=1.0, DIMTMOVE=2), fixed 409mm->40-50mm expansion joint, added 3D-to-2D shape parity & render_3d_model_view.py 4-view X-Ray, created precautions/, verified_codes/, and learned_references/. (`components_lib/cad_primitives.py`, `scripts/build_gad_elevation_only.py`, `scripts/render_3d_model_view.py`, `scripts/learn_from_reference_drawing.py`) |

---

## 4. Verified Reusable Python Codes (`verified_codes/` — CODES ONLY, ZERO PNG/DXF)

| Code ID | Python Path | View Types | Bridge Types | Verified Date |
|---|---|---|---|---|
| `run_v2_complete_suite_v23` | `scripts/run_v2_complete_suite.py` | `ALL_GFC_SHEETS, DESIGN_REPORT, BOQ_ESTIMATE, 4_GATE_QA` | `ALL` | 2026-12-16 |
| `gad_elevation_only_v21` | `scripts/build_gad_elevation_only.py` | `GAD_ELEVATION_ONLY` | `PSCI, TBEAM, SLAB, BOX, SPLATE, SBOX, MIXED` | 2026-12-15 |
| `cad_primitives_v23` | `components_lib/cad_primitives.py` | `ALL` | `ALL` | 2026-12-16 |
| `comp_gad_views_v23` | `components_lib/comp_gad_views.py` | `GAD_ELEVATION, GAD_PLAN, GAD_SECTION` | `PSCI, TBEAM, SLAB, BOX, SPLATE, SBOX, BOXB, MIXED` | 2026-12-16 |
| `comp_superstructure_v23` | `components_lib/comp_superstructure.py` | `GIRDER_XSEC, GIRDER_LONG_REBAR, STEEL_PLATE_GIRDER, BOX_CULVERT_BARREL` | `PSCI, TBEAM, SLAB, BOX, SPLATE, SBOX, BOXB` | 2026-12-16 |
| `comp_deck_diaphragm_bearings_v23` | `components_lib/comp_deck_diaphragm_bearings.py` | `DECK_SLAB_REBAR, DIAPHRAGM_REBAR, BEARING_PEDESTAL` | `ALL` | 2026-12-16 |
| `comp_substructure_v23` | `components_lib/comp_substructure.py` | `PIER_ELEV_REBAR, PIER_CAP_XSEC, ABUTMENT_REBAR` | `ALL` | 2026-12-16 |
| `comp_foundations_v23` | `components_lib/comp_foundations.py` | `PILE_CAP_PLAN_SEC, BORED_PILE_REBAR, OPEN_FOOTING_REBAR, WELL_CAISSON` | `ALL` | 2026-12-16 |
| `component_sheet_composer_v23` | `scripts/component_sheet_composer.py` | `SINGLE_COMPONENT_SHEET, COMBINED_MULTI_VIEW_SHEET` | `ALL` | 2026-12-16 |
| `render_3d_model_view_v21` | `scripts/render_3d_model_view.py` | `3D_INSPECTION, COMPONENT_4VIEW_XRAY` | `ALL` | 2026-12-15 |
| `superstructure_reinf_sheet_v21` | `scripts/build_superstructure_reinf_sheet.py` | `SUPERSTRUCTURE_REINF_A1, GIRDER_LONG_REBAR, DECK_XSEC, GIRDER_ENLARGED_BB_CC` | `PSCI, TBEAM` | 2026-12-15 |
| `psc_ref_superstructure_suite_v22` | `scripts/build_psc_superstructure_ref_suite.py` | `RF_L_GIRDER, CABLE_PROFILE_SH1, RF_DECK_SLAB, END_BLOCK_SH2, RF_CROSS_GIRDERS` | `PSCI` | 2026-12-15 |
| `professional_gad_2sheet_v10` | `scripts/build_professional_gad_2sheet.py` | `GAD_SH1_ELEV_PLAN_GIRDER, GAD_SH2_SEC11_DETAILA_NOTES` | `PSCI, TBEAM, SLAB, SPLATE, SBOX, MIXED` | 2026-12-15 |
| `professional_gad_3sheet_v10` | `scripts/build_professional_gad_3sheet.py` | `GAD_SH1_ELEVATION_SPLIT_PLAN, GAD_SH2_CROSS_SECTIONS_GIRDER_PROFILES, GAD_SH3_DETAILS_A_B_NOTES` | `ALL, MIXED, PSCI, SPLATE, TBEAM, BOX` | 2026-12-15 |
| `rcc_tgirder_complete_gfc_v10` | `scripts/build_rcc_tgirder_complete_gfc.py` | `TB01_GAD_DETAILX, TB02_DIMS_LIFTING_LUG, TB03_MAIN_GIRDER_REBAR_01_13A_BBS, TB04_END_DIAPHRAGM_1_11A_JACK_MESH_BBS, TB05_DECK_1_15_NJ_BARRIER_PEDESTAL_575_MESH_BBS` | `TBEAM, RCC_T_GIRDER, MIXED` | 2026-12-15 |
| `composite_steel_complete_gfc_v10` | `scripts/build_composite_steel_complete_gfc.py` | `CS01_STEEL_GAD_STEPPED_PEDESTAL, CS02_STEEL_CROSS_SECTION_JACKING, CS03_PILE_1200_AND_PILE_CAP_1_8, CS04_WALL_ABUTMENT_30BAR_CORNER_29_30, CS05_PIER_CAP_6LEG_PEDESTAL_3L_MESH` | `SPLATE, STEEL_COMPOSITE, MIXED, PILE_FOUNDATION` | 2026-12-15 |
| `hd_view_8x_subcrop_auditor_v23` | `scripts/hd_view_8x_subcrop_auditor.py` | `HD_350DPI_VIEW_CROPS, 8X_16X_SUBCROPS` | `ALL` | 2026-12-16 |
| `sheet_cad_engine_v26` | `sheet_templates_lib/sheet_cad_engine.py` | `ALL_STANDARDIZED_SHEETS` | `ALL` | 2026-12-16 |
| `surgical_hd_crop_v24` | `scripts/surgical_hd_crop.py` | `SURGICAL_ULTRA_HD_CROPS` | `ALL` | 2026-12-16 |
| `sht_psc_igirder_gad_sh01_v26` | `sheet_templates_lib/sht_psc_igirder_gad_sh01_elevation_plan_girder_xsec_open_or_pile.py` | `GAD, Longitudinal Elevation, Split Half-Top/Half-Bottom Plan` | `PSCI` | 2026-12-16 |
| `sht_psc_igirder_gad_sh02_v26` | `sheet_templates_lib/sht_psc_igirder_gad_sh02_transverse_sec_detail_a_notes_open_or_pile.py` | `GAD, Transverse Section 1-1 (1:60), Enlarged Detail 'A' (1:40 Seat, Bearing, Corbel, 600mm Filter Media)` | `PSCI` | 2026-12-16 |
| `sht_psc_igirder_sub_sh03_v26` | `sheet_templates_lib/sht_psc_igirder_sub_sh03_abutment_dimensions_cap_footing_stoppers_open_or_pile.py` | `SUBSTRUCTURE_DIMENSIONS, Transverse & Longitudinal Abutment Elevations, Abutment Cap Plan w/ Stoppers & Pedestals` | `PSCI` | 2026-12-16 |
| `sht_psc_igirder_sub_sh04_v26` | `sheet_templates_lib/sht_psc_igirder_sub_sh04_abutment_reinf_sh01_footing_shaft_cap_dirtwall_pedestal.py` | `SUBSTRUCTURE_REINFORCEMENT, Section A-A (f1..f7, s1..s4+32Dia Spacer, c1..c5, d1..d8), Footing Reinf Plan` | `PSCI` | 2026-12-16 |
| `sht_psc_igirder_sub_sh05_v26` | `sheet_templates_lib/sht_psc_igirder_sub_sh05_abutment_reinf_sh02_returnwall_stoppers_meshes_anchorage.py` | `SUBSTRUCTURE_REINFORCEMENT, Cantilever Return Wall (r1..r11 + EARTH/OTHER FACE), Seismic Stoppers (Ts1..Ts4, Ls1..Ls4)` | `PSCI` | 2026-12-16 |
| `sht_psc_igirder_sup_sh01_v26` | `sheet_templates_lib/sht_psc_igirder_sup_sh01_bearing_articulation_plan_and_sls_uls_force_tables.py` | `BEARINGS_AND_REACTIONS, Spherical Bearing Articulation Plan (FX/LG/TG/FR), SLS & ULS Reaction Envelopes` | `PSCI` | 2026-12-16 |
| `sht_psc_igirder_sup_sh02_v26` | `sheet_templates_lib/sht_psc_igirder_sup_sh02_pt_cable_profile_sh01_elevation_plan_ordinates_elongation.py` | `PRESTRESSING, 19T13 Parabolic PT Cable Half-Elevation & Half-Plan, End/Mid Duct Sections` | `PSCI` | 2026-12-16 |
| `sht_psc_igirder_sup_sh03_v26` | `sheet_templates_lib/sht_psc_igirder_sup_sh03_pt_cable_profile_sh02_endblock_anchorage_spirals_mesh_m1.py` | `PRESTRESSING_REINFORCEMENT, End-Block Anchorage Zone (1..5), 20Dia 280 OD x 540 Helical Spirals (SP20)` | `PSCI` | 2026-12-16 |
| `sht_psc_igirder_sup_sh04_v26` | `sheet_templates_lib/sht_psc_igirder_sup_sh04_longitudinal_girder_dimensions_elevation_plans_sections.py` | `SUPERSTRUCTURE_DIMENSIONS, Precast L-Girder Full Elevation & Plan, Sections 2-2 (Support), 3-3 (Diaphragm), 4-4 (Mid-Span) at 1:25` | `PSCI` | 2026-12-16 |
| `sht_psc_igirder_sup_sh05_v26` | `sheet_templates_lib/sht_psc_igirder_sup_sh05_superstructure_dimensions_sh01_transverse_secs_and_plan.py` | `SUPERSTRUCTURE_DIMENSIONS, Longitudinal Section 1-1, Full Framing Plan w/ CL OF JACK & Spouts @ 5000 c/c` | `PSCI` | 2026-12-16 |
| `sht_psc_igirder_sup_sh06_v26` | `sheet_templates_lib/sht_psc_igirder_sup_sh06_superstructure_dimensions_sh02_exp_joint_jacking_spout_details.py` | `SUPERSTRUCTURE_DIMENSIONS, Transverse Sections 1-1 (Mid) & 2-2 (Support), Detail 'X' (8 End-Block Flare Lines & Consistent ds Slab)` | `PSCI` | 2026-12-16 |
| `sht_psc_igirder_sup_sh07_v26` | `sheet_templates_lib/sht_psc_igirder_sup_sh07_deck_slab_reinf_plans_sections_lap_diagram_bbs.py` | `SUPERSTRUCTURE_REINFORCEMENT, Deck Slab Sections A-A..E-E (d1..d8, CB1..CB2), Top & Bottom Half Plans` | `PSCI` | 2026-12-16 |
| `sht_psc_igirder_sup_sh08_v26` | `sheet_templates_lib/sht_psc_igirder_sup_sh08_end_cross_girder_reinf_jack_mesh_m2_web_dowels_bbs.py` | `SUPERSTRUCTURE_REINFORCEMENT, End Cross-Girder Elevation w/ Jacks (c1..c6), 400mm Sec A-A w/ 32Dia Spacers` | `PSCI` | 2026-12-16 |
| `sht_psc_igirder_sup_sh09_v26` | `sheet_templates_lib/sht_psc_igirder_sup_sh09_intermediate_cross_girder_reinf_web_dowels_bbs.py` | `SUPERSTRUCTURE_REINFORCEMENT, Intermediate Cross-Girder Elevation (i1..i5), 300mm Sec D-D w/ 32Dia Spacers` | `PSCI` | 2026-12-16 |
| `sht_psc_igirder_sup_sh10_v26` | `sheet_templates_lib/sht_psc_igirder_sup_sh10_precast_lgirder_reinf_4zone_sections_mesh_m1_bbs.py` | `SUPERSTRUCTURE_REINFORCEMENT, True L_gir/2 Half-Elevation (a1..k1a), Web & Bulb Plans (1200mm k1a/k1 Lap)` | `PSCI` | 2026-12-16 |
| `sht_rcc_tgirder_sh01_v26` | `sheet_templates_lib/sht_rcc_tgirder_sh01_general_arrangement_skew_or_square_detail_x_end_thickening.py` | `GAD, Skew/Square Sectional Elevation A-A, Skew Parallelogram Top Plan` | `TBEAM` | 2026-12-16 |
| `sht_rcc_tgirder_sh02_v26` | `sheet_templates_lib/sht_rcc_tgirder_sh02_main_girder_dimension_details_1to6_flare_zero_kink_haunch.py` | `SUPERSTRUCTURE_DIMENSIONS, 1:50 Girder Elevation & Skew-Cheek Plan, 1:20 Mid-Span Sec B-B & End-Block Sec C-C (1:6 975mm Web Flare & Zero-Kink 1:2.5 100->35mm Top Haunch)` | `TBEAM` | 2026-12-16 |
| `sht_rcc_tgirder_sh03_v26` | `sheet_templates_lib/sht_rcc_tgirder_sh03_main_girder_reinforcement_curtailment_crossed_x_mesh_bbs.py` | `SUPERSTRUCTURE_REINFORCEMENT, Girder Reinf Elevation w/ 1200mm Splayed Curtailments 2a/2b, Bottom Bulb Plan` | `TBEAM` | 2026-12-16 |
| `sht_rcc_tgirder_sh04_v26` | `sheet_templates_lib/sht_rcc_tgirder_sh04_precast_girder_strand_lifting_lugs_and_metal_saddle_detail.py` | `PRECAST_ERECTION, 1:50 Girder Lifting Elevation & Plan, 1:12 Enlarged Crossed-X 4x12.7mm Strand Loop w/ Rigid Metal Saddle, 180mm Crown & 250+250mm Tails` | `TBEAM` | 2026-12-16 |
| `sht_rcc_tgirder_sh05_v26` | `sheet_templates_lib/sht_rcc_tgirder_sh05_end_cross_girder_diaphragm_reinf_web_dowels_jack_mesh_bbs.py` | `SUPERSTRUCTURE_REINFORCEMENT, Stepped End Cross-Girder Elevation (1..11a), Section A-A` | `TBEAM` | 2026-12-16 |
| `sht_rcc_tgirder_sh06_v26` | `sheet_templates_lib/sht_rcc_tgirder_sh06_deck_slab_half_top_bottom_plan_nj_crash_barrier_reinf_bbs.py` | `SUPERSTRUCTURE_REINFORCEMENT, Longitudinal Sec A-A & Split Half-Top/Half-Bottom Plan, Transverse Sec B-B` | `TBEAM` | 2026-12-16 |
| `sht_rcc_tgirder_sh07_v26` | `sheet_templates_lib/sht_rcc_tgirder_sh07_elastomeric_bearing_laminates_and_serpentine_pedestal_meshes.py` | `BEARINGS_AND_PEDESTALS, IRC:83 Part-II 350x500x68 Elastomeric Bearing Plan & 1:5 Sec X-X (4x5mm Steel Laminates), 575x575 Bearing Pedestal & 425x425 Jack Serpentine Meshes (1:7)` | `TBEAM` | 2026-12-16 |
| `sht_rcc_tgirder_sh08_modular_v26` | `sheet_templates_lib/sht_rcc_tgirder_sh08_modular_3_4_5_girder_superstructure_gad_and_camber_table.py` | `MODULAR_SUPERSTRUCTURE_GAD, Longitudinal Sec A-A & Top Plan, Split Half-Support / Half-Mid Transverse Sec B-B` | `TBEAM` | 2026-12-16 |
| `sht_rcc_tgirder_sh09_major_bridge_v26` | `sheet_templates_lib/sht_rcc_tgirder_sh09_multispan_major_bridge_gad_with_borelogs_and_wall_piers.py` | `MAJOR_BRIDGE_GAD, Multi-Span (11x24.60m = 270.60m) Elevation w/ BH-01..BH-12 Borelogs & GL/Chainage Band, Twin Proposed+Existing Bridge Plan` | `TBEAM` | 2026-12-16 |
| `sht_steel_composite_sh01_v26` | `sheet_templates_lib/sht_steel_composite_sh01_gad_elevation_field_splices_stepped_pier_pedestal.py` | `GAD, Section 1-1 Equal-Span (3x36m) Composite Bridge, Section 2-2 Unequal-Span (25+36m) Bridge w/ dH=500mm Stepped Pier Pedestal` | `STEEL_COMPOSITE` | 2026-12-16 |
| `sht_steel_composite_sh02_v26` | `sheet_templates_lib/sht_steel_composite_sh02_deck_slab_and_nj_crash_barrier_19mark_reinf_bbs.py` | `SUPERSTRUCTURE_REINFORCEMENT, Composite M35 Deck Slab over Steel Flanges & 3x22Diax150 Shear Studs (Sec B-B), Split Half-Top/Half-Bottom Deck Plan` | `STEEL_COMPOSITE` | 2026-12-16 |
| `sht_steel_composite_sh03_v26` | `sheet_templates_lib/sht_steel_composite_sh03_transverse_sections_bolted_end_cross_girder_kbracing.py` | `STEELWORK_AND_CROSS_FRAMES, Section 4-4 (At Abutment) & Section 5-5 (At Pier) for Split 50mm Gap Main+Service & Single Main Decks, 1:25 Bolted Solid-Web End Cross-Girder (3x9 Bolts + CL JACK @ 700)` | `STEEL_COMPOSITE` | 2026-12-16 |
| `sht_steel_composite_sh04_v26` | `sheet_templates_lib/sht_steel_composite_sh04_top_plan_girder_framing_and_approach_slabs.py` | `FRAMING_PLAN, Full 60m Widening Corridor Top Plan & Steel Girder/Cross-Frame/Splice Framing (USA1..USA2 & DSA1..DSA2), 3500mm RCC Approach Slabs` | `STEEL_COMPOSITE` | 2026-12-16 |
| `sht_steel_composite_sh05_v26` | `sheet_templates_lib/sht_steel_composite_sh05_foundation_pile_group_layout_plan_and_notes.py` | `FOUNDATION_LAYOUT, Corridor Bored-Pile Foundation Plan (PG1 3x4=12, PG2 2x4=8, PG3 3x6=18 Split, PG4 2x6=12 Split), 300x300 Corner Haunches` | `STEEL_COMPOSITE` | 2026-12-16 |
| `sht_steel_composite_sh06_v26` | `sheet_templates_lib/sht_steel_composite_sh06_wall_abutment_pile_cap_concrete_dimensions_detail_y.py` | `SUBSTRUCTURE_DIMENSIONS, Wall Abutment Section A-A (1200 Stem, 1650x600 Cap, 300 Dirt Wall), Front Elevation B-B` | `STEEL_COMPOSITE` | 2026-12-16 |
| `sht_steel_composite_sh07_v26` | `sheet_templates_lib/sht_steel_composite_sh07_abutment_bored_pile_and_pile_cap_reinf_single_or_split_bbs.py` | `FOUNDATION_REINFORCEMENT, Abutment Pile Cap Elevations L-L & T-T, 1.2m Dia Bored Pile Reinf (c_bar_vert Inward Hooks 6, Circular Rings 7/8) & 1:25 24-Dot Sec C-C` | `STEEL_COMPOSITE` | 2026-12-16 |
| `sht_steel_composite_sh08_v26` | `sheet_templates_lib/sht_steel_composite_sh08_wall_abutment_30bar_stem_cap_corbel_returnwall_reinf_bbs.py` | `SUBSTRUCTURE_REINFORCEMENT, Dedicated SH-09 ('shaft_and_return_wall': Shaft 1..6, Stepped T-T, Flat-Top Return Wall 22..28, Outer-to-Outer 45-Deg Corners 29/30 & 1:25 LVL G/H Links — 17-Mark BBS) OR Dedicated SH-10 ('cap_dirtwall_corbel_pedestal': Dirt Wall 7..12, 6-Leg Hex Cap 13..16, Enlarged Detail 'Y' Corbel 17..19, 600x600 Mesh 21 & 700 Pedestal — 16-Mark BBS)` | `STEEL_COMPOSITE` | 2026-12-16 |
| `sht_steel_composite_sh09_v26` | `sheet_templates_lib/sht_steel_composite_sh09_pier_bored_pile_and_pile_cap_reinf_single_or_split_bbs.py` | `FOUNDATION_REINFORCEMENT, Pier 5100mm Pile Cap Elevations L-L & T-T, 1.2m Dia Bored Pile Reinf & 1:25 24-Dot Sec C-C` | `STEEL_COMPOSITE` | 2026-12-16 |
| `sht_steel_composite_sh10_v26` | `sheet_templates_lib/sht_steel_composite_sh10_wall_pier_shaft_semicircular_cutwater_reinf_single_or_split_bbs.py` | `SUBSTRUCTURE_REINFORCEMENT, Wall Pier Elevations L-L & T-T + Sections B-B & A-A (Monolithic 20050mm Split Cap w/ Stepped D-Shaped Half-Stadium Piers), 36-Seg R=600mm Cutwaters w/ 11 Nose Dots & Stadium/Half-Stadium Binders` | `STEEL_COMPOSITE` | 2026-12-16 |
| `sht_steel_composite_sh11_v26` | `sheet_templates_lib/sht_steel_composite_sh11_tapered_pier_cap_6leg_stirrup_and_twin_pedestal_reinf_bbs.py` | `SUBSTRUCTURE_REINFORCEMENT, 1:50 Elevation L-L + Pier Cap Dim & Reinf Plans (Hidden Stadium Pier, Circular Hatched Bearings & X-Crossed Jacks), 1:20 6-Leg Hexagonal Tapered Stirrup Cross-Sec (19 Top, 11 Bot, 5+5 Side Dots Strictly Inside, 9850mm Cut Len)` | `STEEL_COMPOSITE` | 2026-12-16 |

---

## 5. Active Precautions Bank (`precautions/` — Read Before Drawing!)

- [BRIDGE_MIXED_MULTISPAN_AND_SPECIAL.md](precautions/BRIDGE_MIXED_MULTISPAN_AND_SPECIAL.md)
- [BRIDGE_PSCI_GIRDER.md](precautions/BRIDGE_PSCI_GIRDER.md)
- [BRIDGE_STEEL_PLATE_AND_COMPOSITE.md](precautions/BRIDGE_STEEL_PLATE_AND_COMPOSITE.md)
- [BRIDGE_TBEAM_AND_RCC_SLAB.md](precautions/BRIDGE_TBEAM_AND_RCC_SLAB.md)
- [GLOBAL_CAD_AND_DIMENSION_PRECAUTIONS.md](precautions/GLOBAL_CAD_AND_DIMENSION_PRECAUTIONS.md)
- [VIEW_GAD_ELEVATION.md](precautions/VIEW_GAD_ELEVATION.md)
- [VIEW_SUBSTRUCTURE_AND_FOUNDATION.md](precautions/VIEW_SUBSTRUCTURE_AND_FOUNDATION.md)
- [VIEW_SUPERSTRUCTURE_XSEC.md](precautions/VIEW_SUPERSTRUCTURE_XSEC.md)

---

## 6. Learned Consultant Reference Drawings (`learned_references/`)

| Ref ID | Bridge Type | Drawing Kind | Learning File |
|---|---|---|---|
| `ref_psci_15sheets_1089img` | `PSCI` | `COMPLETE_GFC_SET` | [ref_psci_15sheets_1089img.md](learned_references/ref_psci_15sheets_1089img.md) |
| `ref_rcc_tgirder_11dxf_1000img` | `TBEAM` | `COMPLETE_GFC_SET` | [ref_rcc_tgirder_11dxf_1000img.md](learned_references/ref_rcc_tgirder_11dxf_1000img.md) |
| `ref_composite_steel_15dxf_1272img` | `SPLATE` | `COMPLETE_GFC_SET` | [ref_composite_steel_15dxf_1272img.md](learned_references/ref_composite_steel_15dxf_1272img.md) |
