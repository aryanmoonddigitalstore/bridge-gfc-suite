# Design Line Smart Bridge (`v7.5+`) -> `bridge-gfc-suite` (`v2.3`)
## Canonical Handover JSON & ZIP Pack Specification

> **Purpose:** Defines the exact versioned JSON & `.zip` Handover Contract produced by `design-line-smart-bridge-v2` (`POST /api/midas/steel-report/json` or `Bridge_Skill_Handover_Pack.zip`) and ingested directly by `bridge-gfc-suite` (`scripts/ingest_v2_handover.py` & `scripts/run_v2_complete_suite.py`).

---

## 1. Two-Stage Engineering Responsibilities

| Stage | Module | Core Ownership |
|---|---|---|
| **Stage 1 & 2: Structural Analysis & 3D FEA** | `design-line-smart-bridge-v2` (3D Matrix FEA / Live MIDAS Civil NX) | Hydraulics & scour (`IRC:78`), 1:1 3D concrete & structural steel geometry (`geometry_3d` + `Bridge_3D_Model.obj`), moving loads (`IRC:6`), seismic (`IRC:SP:114`), support & bearing reactions (`IRC:83`), and exact required steel areas (`Ast_req`, `Asv/s`, `Ap_req`). |
| **Stage 3: GFC CAD, Design Report & BOQ** | `bridge-gfc-suite` (`v2.3` Modular Python CAD Engine) | Auto-sizes practical `IS:1786` `Fe500D`/`Fe550D` rebar (`Ast_prov >= max(Ast_req, Ast_min)`), builds 1:1 mm sheet-independent `FloatingView` components (`01_Components/`), composes ISO A1/A3 GFC sheets with vector `IS:2502` BBS (`02_Combined_GFC_Sheets/`), generates reconciled `.DOCX`/`.PDF` Design Reports (`03_Design_Report/`) & `.XLSX`/`.PDF` BOQ Estimates (`04_Estimate_BOQ/`), and enforces 4-Gate Bidirectional QA (`05_QA_Report/`). |

---

## 2. Direct Execution Pipeline (`v2.3`)

```bash
python -B scripts/run_v2_complete_suite.py "<HANDOVER_ZIP_OR_JSON>" "<OUTPUT_FOLDER>" \
  --paper A1 --style design_line_consultant_a1 --sor haryana_hsr_ch27 \
  --client "PUBLIC WORKS DEPARTMENT" --consultant "AAKLAN INFRA CONSULTANCY" --dpi 220
```

## 3. Exact Handover JSON Structure Exported by `design-line-smart-bridge-v2` (`v7.4.0`)

Endpoint in App 1: **`POST /api/midas/steel-report/json`**

Top-level JSON envelope:
```json
{
  "schema_version": "design-line-smart-bridge-v7.0-external-drawing-handover",
  "steel_requirement_report": { ... },
  "geometry_3d": { ... }
}
```

### 3.1 `steel_requirement_report` — Exact Keys & Semantics

| Path | Type | Exact Meaning & How `bridge-gfc-suite` Uses It |
|---|---|---|
| `engine_mode` | `"standalone_irc_fea" \| "live_midas_civil_nx"` | Stamp on drawing General Notes / Title Block (`Designed via 3D Matrix FEA` or `MIDAS Civil NX Verified`). |
| `project_name` | `string` | Auto-fill `TitleBlockConfig.projectName`. |
| `all_pass` / `worst_dc` | `boolean` / `number` | Display import status banner in `bridge-gfc-suite` (warn if `all_pass === false`). |
| `bridge_summary.bridge_type` | `string` | e.g. `"PSCI"`, `"TBEAM"`, `"MIXED 2-TYPE (TBEAM + SPLATE)"`, `"BOX CULVERT (2-CELL)"`. |
| `bridge_summary.is_mixed_bridge` | `boolean` | `true` when 2+ distinct superstructure types exist across spans. Triggers **Mixed-Span Drawing Pack Mode**! |
| `bridge_summary.is_heterogeneous_bridge` | `boolean` | `true` when span lengths, girder depths, or girder counts differ across spans. |
| `bridge_summary.is_continuous` | `boolean` | `true` = continuous over interior piers (requires top hogging steel over pier); `false` = simply supported with expansion joints & twin bearings. |
| `bridge_summary.num_spans` | `number` | Number of spans (`1, 2, 3, ...`). |
| `bridge_summary.span_lengths_m` | `number[]` | Exact C/C span lengths in metres, e.g. `[20.0, 35.0]` or `[45.0]`. |
| `bridge_summary.span_types` | `string[]` | Per-span bridge type codes (uppercase): `"SLAB"`, `"TBEAM"`, `"PSCI"`, `"BOX"`, `"BOXB"`, `"SPLATE"`, `"SBOX"`, `"TRUSS"`, `"ARCH"`, `"CS"`, `"EXTRA"`, `"SUSP"`. |
| `bridge_summary.total_length_m` | `number` | Total bridge length (m). |
| `bridge_summary.overall_width_m` | `number` | Total deck width `W` (m) → `deckWidth = round(W * 1000)` mm. |
| `bridge_summary.carriageway_m` | `number` | Clear carriageway `Wc` (m) → `carriagewayWidth = round(Wc * 1000)` mm. |
| `bridge_summary.skew_deg` | `number` | Skew angle in degrees (`0..45°`). |
| `bridge_summary.concrete_grades` | `string` | e.g. `"Super M45 / Deck M35 / Sub M35"`. |
| `bridge_summary.rebar_grade` | `string` | `"Fe500D"` or `"Fe550D"` → `CommonBridgeVariables.steelGrade`. |
| `bridge_summary.structural_steel_grade` | `string` | `"E250"`, `"E350"`, `"E410"`, `"E450"`. |
| `bridge_summary.seismic_zone` | `string` | `"II"`, `"III"`, `"IV"`, `"V"` → `CommonBridgeVariables.seismicZone = "ZONE-" + val`. |
| `bridge_summary.soil_sbc_kpa` | `number` | Safe Bearing Capacity (kPa) for foundation General Notes. |
| `vertical_levels_matrix[]` | `Array<object>` | Per-support (`A1`, `P1..Pn`, `A2`) RLs in metres: `chainage_m`, `frl_m`, `soffit_rl_m`, `bearing_seat_rl_m`, `gl_m`, `hfl_rl_m`, `scour_rl_m`, `fnd_top_rl_m`, `founding_toe_rl_m`, `freeboard_m`. Essential for GAD & Substructure Elevation Sheets! |
| `component_dimensions_3d[]` | `Array<object>` | Human-readable exact mm & m dimension register for all 3D components (`group`, `component`, `dimensions`, `material`, `notes`). |
| `bearing_reactions[]` | `Array<object>` | **Directly populates Sheet 10 (`BearingForceParams`)!** Per support line (`A1`, `P1 Left Seat`, `P1 Right Seat`, `A2`): `support`, `span_side`, `bridge_type`, `num_bearings`, `Fz_DL_kN`, `Fz_SIDL_kN`, `Fz_LL_kN`, `Fz_ULS_max_kN`, `Fz_ULS_min_kN`, `Fx_long_kN`, `Fy_trans_kN`, `total_line_ULS_kN`, `uplift_check`. |
| `substructure_reactions[]` | `Array<object>` | Per support (`A1`, `P1..Pn`, `A2`): `foundation_type` (`PILE`/`OPEN`/`RAFT`/`WELL`), `Fz_ULS_kN`, `Fx_ULS_kN`, `Fy_ULS_kN`, `My_base_kNm`, `Mx_base_kNm`, `foundation_reaction_summary`, `dc`, `status`. |
| `fea_3d_results.segment_mesh_audit` | `object` | Exact FEA mesh audit: `longitudinal_stations_norm` (12 non-uniform stations), `twin_bearing_ecc_m`, `spans[]`, `substructure[]` (4-seg shafts, 6-seg piles, `unconfined_scour_m`, `embedded_soil_m`). |
| `fea_3d_results.transition_pier_audit[]` | `Array<object>` | Per interior pier `P1..Pn`: `pier_name`, `is_transition`, `is_continuous`, `left_type`, `right_type`, `e_pier_m`, `step_drop_mm`, `is_stepped_cap`, `R_left_uls_kN`, `R_right_uls_kN`, `M_unbal_uls_kNm`, `brg_left`, `brg_right`, `joint_thermal_total_mm`. **Drives Stepped Transition Pier Cap drawings!** |
| `component_steel_zone_guides[]` | `Array<object>` | **PRIMARY STEEL AREA CONTRACT (K-270)!** One entry per unique structural part (`super_span_1_tbeam`, `super_span_2_splate`, `super_span_1_psci`, `rcc_deck_slab`, `cross_girder_diaphragm`, `pier_cap`, `pier_shaft`, `abutment_stem`, `foundation_cap_footing`, `bored_pile_shaft`, `box_culvert_frame`). Each contains `zones[]` (`zone: "Z1".."Z5"`, `location`, `area_required`, `area_min`, `plain_english`, `irc_clause`). |
| `section_steel_requirements[]` | `Array<object>` | **Station-by-Station Numeric Array** (best for programmatic Auto-Bar-Sizing!). Each row has: `span_index`, `component`, `station` (`Left Support (0.0L)`, `Quarter Span (0.25L)`, `Mid-Span (0.50L)`, `3/4 Span (0.75L)`, `Right Support (1.0L)`, etc.), `x_m`, `material_type` (`"RCC"`, `"PSC"`, `"Structural Steel"`), `Mu_kNm`, `Vu_kN`, `Tu_kNm`, `Pu_kN`, `Ast_req` (`number`), `Asc_req` (`number`), `Ast_min` (`number`), `Ast_unit` (`"mm²/girder"`, `"mm²/m"`, `"mm²/col"`, `"mm²/pile"`, `"mm²"`), `Asv_s_req_mm2_m` (`number`), `pt_strands` (`string \| null`), `dc`, `status`. |

---

### 3.2 `geometry_3d` — Exact Numeric 3D Dimensions (All Units in Metres — Multiply by `1000` for CAD `mm`)

```json
{
  "deck": {
    "overall_width_m": 8.5,
    "skew_support_width_m": 8.5,
    "carriageway_width_m": 7.5,
    "lanes": 2,
    "footpath_count": 0,
    "footpath_width_m": 1.5,
    "crash_barrier_w_m": 0.5,
    "crash_barrier_h_m": 1.075,
    "slab_thk_m": 0.22,
    "wearing_coat_m": 0.065,
    "D_super_m": 1.715
  },
  "spans": [
    {
      "type": "tbeam",
      "L_c2c_m": 20.0,
      "x_brg_start_m": 0.0,
      "x_brg_end_m": 19.55,
      "L_eff_brg_m": 19.55,
      "x_girder_start_m": -0.45,
      "x_girder_end_m": 19.975,
      "L_girder_m": 20.425,
      "frl_start_m": 109.5,
      "frl_end_m": 109.5,
      "D_total_m": 1.715,
      "ds_m": 0.22,
      "nG": 4,
      "sp": 2.1,
      "girder_y_m": [-3.15, -1.05, 1.05, 3.15],
      "bearing_y_m": [-3.15, -1.05, 1.05, 3.15],
      "bw_m": 0.4,
      "bulb_w_m": 0.55,
      "bulb_h_m": 0.25,
      "bulb_splay_h_m": 0.15,
      "brg_type": "elastomeric",
      "brg_h_m": 0.12,
      "n_int_diaph": 3
    }
  ],
  "tbeam_girder": {
    "num_girders": 4,
    "girder_spacing_m": 2.1,
    "cantilever_overhang_m": 1.1,
    "web_bw_m": 0.4,
    "bulb_w_m": 0.55,
    "bulb_h_m": 0.25,
    "bulb_splay_h_m": 0.15,
    "haunch_w_m": 0.2,
    "haunch_h_m": 0.1,
    "end_xg_bw_m": 0.3,
    "int_xg_bw_m": 0.25
  },
  "steel_spec": {
    "bft_m": 0.47, "tft_m": 0.024, "bfb_m": 0.7, "tfb_m": 0.016, "tw_m": 0.012, "hw_m": 1.825
  },
  "psc_box_spec": {
    "w_top_box_m": 6.0, "w_bot_box_m": 4.2, "top_slab_m": 0.25, "bot_slab_m": 0.28, "web_thk_m": 0.38, "webs": 2
  },
  "box_culvert_spec": {
    "n_cells": 2, "Lc_m": 5.0, "Hc_m": 3.0, "ts_m": 0.45, "tb_m": 0.5, "tw_m": 0.4, "cover_m": 0.5
  },
  "bearings": {
    "type": "elastomeric",
    "brg_w_m": 0.5, "brg_l_m": 0.4, "brg_h_m": 0.12,
    "ped_w_m": 0.9, "ped_l_m": 0.8, "ped_h_m": 0.25,
    "pier_twin_offset_m": 0.45, "ej_gap_m": 0.05
  },
  "piers": [
    {
      "name": "P1", "pier_type": "multi", "n_cols": 2, "col_dia_m": 1.2,
      "shaft_h_m": 6.4, "cap_w_long_m": 2.2, "cap_l_trans_m": 8.5, "cap_h_m": 1.4,
      "is_transition_pier": true, "is_stepped_cap": true, "cap_step_m": 0.46,
      "z_cap_top_left_m": 107.4, "z_cap_top_right_m": 106.94,
      "foundation": {
        "kind": "pile", "Dp": 1.2, "n_long": 2, "n_trans": 3, "n_total": 6,
        "pitch_long_m": 3.6, "pitch_trans_m": 3.6, "ovh_min_m": 0.15,
        "cap_w_long_m": 5.1, "cap_l_trans_m": 8.7, "cap_h_m": 1.8, "pile_len_m": 18.0, "embed_m": 0.075
      }
    }
  ],
  "abutments": [
    {
      "name": "A1", "abutment_type": "wall", "stem_thk_m": 0.95, "stem_h_m": 5.2,
      "seat_width_trans_m": 8.5, "cap_h_m": 0.88, "dirt_wall_thk_m": 0.35, "dirt_wall_h_m": 1.85,
      "return_wall_len_m": 3.8, "approach_slab_len_m": 3.5, "approach_slab_thk_m": 0.3,
      "foundation": { "kind": "pile", "Dp": 1.0, "n_long": 2, "n_trans": 3, "cap_h_m": 1.5, "pile_len_m": 15.0 }
    }
  ],
  "hydraulics_site": {
    "is_river": true, "hfl_rl_m": 104.0, "design_hfl_rl_m": 104.4, "lwl_rl_m": 101.0,
    "deepest_bed_rl_m": 101.5, "pier_scour_rl_m": 98.0, "abut_scour_rl_m": 99.8
  }
}
```

---

## 4. Exact Field-by-Field Mapping Into `bridge-drawing-version-2`

### 4.1 Mapping to `CommonBridgeVariables` (`src/model/bridgeSuiteParams.ts`) — For the Existing 10-Sheet PSC I-Girder Set (`psc-l-girder`)

Let `sp = geometry_3d.spans[spanIdx]` (fallback to `bridge_summary`), `dk = geometry_3d.deck`, `tg = geometry_3d.tbeam_girder`, `brg = geometry_3d.bearings`, `bs = steel_requirement_report.bridge_summary`:

| `CommonBridgeVariables` Key (mm) | Exact Conversion Formula From Handover JSON |
|---|---|
| `expJointSpan` | `Math.round((sp.L_c2c_m ?? bs.span_lengths_m[spanIdx]) * 1000)` |
| `effectiveSpan` | `Math.round((sp.L_eff_brg_m ?? (sp.L_c2c_m - 1.0)) * 1000)` |
| `girderLength` | `Math.round((sp.L_girder_m ?? (sp.L_c2c_m - 0.05)) * 1000)` |
| `bearingToExpJoint` | `Math.round(((sp.L_c2c_m - sp.L_eff_brg_m) / 2) * 1000)` (clamped `400..1000 mm`) |
| `bearingToGirderEnd` | `Math.round(((sp.L_girder_m - sp.L_eff_brg_m) / 2) * 1000)` (clamped `300..750 mm`) |
| `expJointGap` | `Math.round((brg.ej_gap_m ?? 0.05) * 1000)` |
| `endBlockLength` | `Math.round(Math.max(1500, Math.min(3000, 0.05 * sp.L_c2c_m * 1000)))` *(matches App 1's `0.05L` End-Block FEA segment!)* |
| `flareLength` | `Math.round(Math.max(1200, Math.min(2500, 0.05 * sp.L_c2c_m * 1000)))` *(matches App 1's `0.05L–0.10L` shear transition!)* |
| `endCrossGirderThick` | `Math.round((tg.end_xg_bw_m ?? 0.35) * 1000)` |
| `intCrossGirderThick` | `Math.round((tg.int_xg_bw_m ?? 0.30) * 1000)` |
| `deckWidth` | `Math.round((dk.overall_width_m ?? bs.overall_width_m) * 1000)` |
| `carriagewayWidth` | `Math.round((dk.carriageway_width_m ?? bs.carriageway_m) * 1000)` |
| `crashBarrierWidth` | `Math.round((dk.crash_barrier_w_m ?? 0.50) * 1000)` |
| `numGirders` | `sp.nG ?? tg.num_girders ?? 3` |
| `girderSpacing` | `Math.round((sp.sp ?? tg.girder_spacing_m ?? 2.8) * 1000)` |
| `deckSlabThickness` | `Math.round((sp.ds_m ?? dk.slab_thk_m ?? 0.225) * 1000)` |
| `wearingCoatThickness` | `Math.round((dk.wearing_coat_m ?? 0.065) * 1000)` |
| `girderDepth` | `Math.round(((sp.D_total_m ?? dk.D_super_m) - (sp.ds_m ?? dk.slab_thk_m ?? 0.22)) * 1000)` *(Precast girder height below deck slab)* |
| `webThickness` | `Math.round((sp.bw_m ?? tg.web_bw_m ?? 0.30) * 1000)` |
| `bottomFlangeWidth` | `Math.round((sp.bulb_w_m ?? tg.bulb_w_m ?? 0.75) * 1000)` |
| `bottomFlangeEdgeDepth` | `Math.round((sp.bulb_h_m ?? tg.bulb_h_m ?? 0.25) * 1000)` |
| `bottomFlangeHaunchDepth` | `Math.round((sp.bulb_splay_h_m ?? tg.bulb_splay_h_m ?? 0.20) * 1000)` |
| `endBlockWidth` | `Math.round((sp.bulb_w_m ?? tg.bulb_w_m ?? 0.80) * 1000)` |
| `concreteGradePrecast` | Parse `Super Mxx` from `bs.concrete_grades` (e.g. `"M45"`) |
| `concreteGradeCastInSitu` | Parse `Deck Mxx` from `bs.concrete_grades` (e.g. `"M35"`) |
| `concreteGradePedestal` | Parse `Sub Mxx` from `bs.concrete_grades` (e.g. `"M35"`) |
| `concreteGradeAbutmentCap` | Parse `Sub Mxx` from `bs.concrete_grades` (e.g. `"M35"`) |
| `steelGrade` | `bs.rebar_grade ?? "Fe500D"` |
| `seismicZone` | `"ZONE-" + (bs.seismic_zone ?? "IV")` |

### 4.2 Mapping to Sheet 10: `BearingForceParams` (`src/model/bridgeSuiteParams.ts`)

App 1's `bearing_reactions[]` gives exact per-bearing reactions for every support line (`A1`, `P1 Left Seat`, `P1 Right Seat`, `A2`):
- **SLS Vertical Max (`vMax`):** `Fz_DL_kN + Fz_SIDL_kN + Fz_LL_kN` (converted to kN or Tonnes per sheet units)
- **SLS Vertical Min (`vMin`):** `Fz_DL_kN + Fz_SIDL_kN`
- **ULS Vertical Max (`vMax`):** `Fz_ULS_max_kN`
- **ULS Vertical Min (`vMin`):** `Fz_ULS_min_kN` (flag red if `< 0` uplift!)
- **Horizontal Longitudinal (`hl`):** `Fx_long_kN`
- **Horizontal Transverse (`ht`):** `Fy_trans_kN`
- **Thermal Movement (`transLongRev`):** from `fea_3d_results.transition_pier_audit[].thermal_exp_left_mm / right_mm`!

### 4.3 Mapping to `section_steel_requirements[]` & `component_steel_zone_guides[]` → Smart Rebar Auto-Sizer (`src/model/rebarAutoSizer.ts`)

Because App 1 outputs **pure required steel cross-sectional area** (`Ast_req` in `mm²` or `mm²/m`, `Asv_s_req_mm2_m` in `mm²/m`, `Ap_req` in `mm²`) with **ZERO invented bar diameters**, **`bridge-gfc-suite` MUST implement a deterministic Rebar Auto-Sizer + Live Compliance Checker**:

1. **Standard Indian Bar Area Table (`IS:1786`):**
   - `Ø8 = 50.27 mm²`, `Ø10 = 78.54 mm²`, `Ø12 = 113.10 mm²`, `Ø16 = 201.06 mm²`, `Ø20 = 314.16 mm²`, `Ø25 = 490.87 mm²`, `Ø28 = 615.75 mm²`, `Ø32 = 804.25 mm²`.
   - `15.2 mm 7-ply 1860 MPa PT Strand = 140.0 mm²`.
2. **Count-Based Main Bars (Girder Bottom Flange, Pier Cap Top, Pier Column, Bored Pile):**
   - Given `Ast_req` (`mm²`), section width `b_avail` (`mm` inside stirrups & cover), choose preferred bar diameter `d` (e.g. `25 mm` or `32 mm` for T-beam bottom flange; `16–20 mm` for PSC skin rebar; `20–25 mm` for Pier Columns/Piles):
     - `nos = Math.max(minNos, Math.ceil(Ast_req / area(d)))`
     - Verify horizontal clear bar spacing `>= Math.max(d, 25 mm)` per layer (`IRC:112 Cl. 15.2.2`), splitting cleanly into 2 layers if single layer exceeds `b_avail`.
     - **Curtailment (T-Beam / Slab):**
       - Mid-Span (`0.50L`): full `nos_mid` satisfying `Ast_req(0.50L)`.
       - Quarter-Span (`0.25L`): `nos_qtr` satisfying `Ast_req(0.25L)` (curtail `nos_mid - nos_qtr` bars with `Ld` anchorage extension!).
       - Supports (`0.0L / 1.0L`): carry through `>= max(Ast_req(0.0L), 0.33 * nos_mid)` into bearing zone!
3. **Spacing-Based Slab / Wall / Footing Mats (`mm²/m`):**
   - Given `Ast_req_per_m` (`mm²/m`), test diameters `d ∈ [10, 12, 16, 20, 25]`:
     - `spacing_mm = Math.floor((area(d) * 1000 / Ast_req_per_m) / 5) * 5` (snap to clean `5 mm` or `10 mm` increments: e.g. `100, 125, 150, 175, 200 mm c/c`).
     - Prefer first diameter giving `100 <= spacing_mm <= 200 mm c/c` (avoid congested `< 100 mm` or sparse `> 250 mm`).
4. **Vertical Shear Stirrups / Confining Hoops (`Asv_s_req_mm2_m` in `mm²/m`):**
   - Given `Asv_s_req` (`mm²/m`) and `legs` (`2L` for narrow diaphragms, `4L` for T-Beam/PSC webs, `6L` for wide pier caps):
     - Test `d ∈ [10, 12, 16]`: `spacing_mm = Math.floor(((legs * area(d) * 1000) / Asv_s_req) / 5) * 5`.
     - Prefer `100 <= spacing_mm <= 200 mm c/c` near supports (`0.0L–0.15L`), relaxing to `150–250 mm c/c` in midspan (`0.25L–0.75L`) matching App 1's exact support vs midspan `Asv/s`!
5. **Prestressing Tendons (PSC I-Girder / Box):**
   - Extract `Ap_req` (`mm²`) from `section_steel_requirements` (`pt_strands`) or `component_steel_zone_guides` (`Z5`).
   - `total_strands = Math.ceil(Ap_req / 140.0)` → split into balanced cables (e.g., `12T15` or `19T15` ducts) matching `CableProfileParams.cables[]`!
6. **LIVE STRUCTURAL COMPLIANCE BAR (Mandatory Safety Feature in `bridge-gfc-suite`!):**
   - Once a Handover JSON is imported, **store `handoverDemands`** alongside the drawing state.
   - Whenever the engineer edits ANY bar diameter, bar count, leg count, or spacing in `bridge-gfc-suite`'s control panel, recompute `Ast_prov` and `Asv/s_prov` live and show a crisp badge next to each rebar group:
     - `✅ SAFE: Ast_prov = 7,238 mm² >= Ast_req = 6,874 mm² (+5.3%)`
     - `❌ DEFICIT: Ast_prov = 6,032 mm² < Ast_req = 6,874 mm² (-12.2% — Increase bar dia or count!)`
   - Never silently allow an under-reinforced drawing to be exported without warning!

---

## 5. Multi-Bridge & Mixed-Span Roadmap for `bridge-drawing-version-2`

Currently `bridge-drawing-version-2` has **1 complete bridge suite** (`psc-l-girder` 10-sheet set) plus an inactive `RCC_TBEAM_BRIDGE_TEMPLATE` and `RCC_BOX_CULVERT_TEMPLATE` in `src/model/bridgeTemplates.ts`. Here is the exact modular scaling architecture so the user or AI can pick ANY bridge (single-type or 2+/mixed-type):

### 5.1 Bridge Type Key Registry (1:1 Identical Between App 1 & `bridge-gfc-suite`!)

| App 1 `span_types` Code | Bridge Superstructure Family | Target Template ID in `bridge-gfc-suite` | Current Status in `bridge-gfc-suite` |
|---|---|---|---|
| `PSCI` | Precast Post-Tensioned PSC I-Girder | `psc-l-girder` (10-Sheet Suite) | **READY (Active)** — wire Handover Mapper! |
| `TBEAM` | RCC T-Beam & Cast-in-Situ Deck Slab | `rcc-tbeam-deck` (Multi-View / Multi-Sheet) | **Draft in `bridgeTemplates.ts`** — activate & upgrade to full Multi-Sheet! |
| `BOXB` | Monolithic Multi-Cell RCC Box Culvert | `rcc-box-culvert` | **Draft in `bridgeTemplates.ts`** — activate & add multi-cell support! |
| `SLAB` / `VSLAB` | RCC Solid / Voided Deck Slab | `rcc-solid-slab` | To add (Declarative / Suite) |
| `BOX` | Hollow Single/Twin-Cell PSC Box Girder | `psc-box-girder` | To add (Suite + Cable Profile) |
| `SPLATE` | Composite Structural Steel Plate Girder + RCC Deck | `steel-plate-composite` | To add (Steel Fabrication Plate/Stiffener/Studs + RCC Deck Sheet!) |
| `SBOX` | Composite Structural Steel Box Girder + RCC Deck | `steel-box-composite` | To add (Steel Tub Fabrication + RCC Deck Sheet!) |
| `TRUSS` | Through/Deck Steel Truss Bridge | `steel-truss-bridge` | To add (Truss Elevation, Chord/Gusset/Bracing + Composite Deck) |
| `ARCH` | Bowstring Tied Steel Arch Bridge | `steel-tied-arch` | To add (Parabolic Arch Rib, Hangers, Tie Girder + Deck) |
| `CS` / `EXTRA` / `SUSP` | Cable-Stayed / Extradosed / Suspension | `longspan-cable-bridge` | To add (Pylon, Stay/Main Cable, Box Deck) |

### 5.2 Substructure, Foundation & GAD Sheet Modules (Shared Across All Bridges!)
Add reusable parametric sheet families in `bridge-gfc-suite` so EVERY bridge gets a complete submission pack:
1. **`gad-elevation-plan`** — General Arrangement Drawing using `vertical_levels_matrix[]` (`FRL`, `Soffit`, `HFL`, `Design HFL`, `LWL`, `Bed`, `Pier/Abutment Scour MSL`, `Founding/Toe RL`) + all spans in elevation/plan!
2. **`pier-cap-standard`** & **`pier-cap-stepped-transition`** — When `transition_pier_audit[].is_stepped_cap === true`, automatically load the **Stepped Transition Pier Cap** sheet (`step_drop_mm`, `±e_pier` twin pedestals, two-height stirrups, and `Z5` step-riser vertical hanger bars!).
3. **`pier-shaft-col-wall`** — Multi-column circular pier (`Øcol`) or solid wall pier with cutwater, including `IRC:SP:114` top/bottom 15% plastic-hinge confining hoops.
4. **`abutment-wall-dirt-wings`** — Retaining stem (earth-face main tension `Z1`), seat cap, dirt wall (`Z4`), return/wing walls, weep holes, and approach slab.
5. **`pile-cap-and-piles`** — Strictly following **`IRC:78-2014` & `IS:2911`** (`3.0D` c/c pile pitch, `>= 150 mm` clear outer edge overhang, `tc >= 1.5D`, `75 mm` clear cover, `75 mm` pile embedment into pile cap, full longitudinal & helical cage through unconfined scour zone).
6. **`open-raft-footing`** & **`well-caisson`** — Spread/raft footing (with `150 mm` M15 PCC) or circular steining well foundation.

### 5.3 Mixed-Span / 2-Type Bridge Drawing Pack Support (e.g. `20m TBEAM + 35m SPLATE`)
When `bridge_summary.is_mixed_bridge === true`:
- Do **NOT** force all spans into a single bridge template!
- Group spans by unique signature `(bridge_type, L_m, D_m, nG)` — exactly matching App 1's `component_steel_zone_guides`:
  - **Span Group 1 (`Span 1 · 20.0m TBEAM`):** Loads `rcc-tbeam-deck` template with Span 1 variables & Span 1 `Ast_req / Asv/s`.
  - **Span Group 2 (`Span 2 · 35.0m SPLATE`):** Loads `steel-plate-composite` template with Span 2 steel plate dimensions (`bft×tft`, `hw×tw`, `bfb×tfb`), shear connectors & Span 2 Deck Slab rebar.
  - **Transition Pier (`P1`):** Loads `pier-cap-stepped-transition` with `step_drop_mm = 460 mm`, `±e_pier`, and `M_unbal_uls_kNm`!
  - **Substructure & Foundations (`A1`, `P1`, `A2`):** Loads shared Pier/Abutment/Pile Cap/Pile sheets.
  - **Unified Master BBS:** Aggregates steel tonnage across all active templates cleanly!

### 5.4 AI Template Selector & Synthesizer Role (`BridgeExpertStudioView` + `/api/ai/chat`)
When the user imports a Handover JSON into `bridge-drawing-version-2`:
1. **Known Template Match:** Immediately activates the matching template(s), maps every variable, auto-sizes bars from `Ast_req / Asv/s`, and shows a summary modal (`"Imported 45m PSC I-Girder — 30 dimensions, 10 Bearing Force rows & 18 rebar zones auto-filled (All Ast_prov >= Ast_req PASS)"`).
2. **Missing Template (User or AI Choice):** Displays a clear chooser card:
   - **Option 1:** Map to an existing template (user picks manually).
   - **Option 2:** Click **`✨ Generate Template with AI from Handover`** — sends the compact `geometry_3d` + `component_steel_zone_guides` (`Z1–Z5` with exact plain-English requirements!) into `/api/ai/chat` so the AI synthesizes a brand-new `DeclarativeBridgeTemplate` (with `size`, `dia`, `spacing`, `count` variables + SVG views + BBS + AutoLISP) tailored to that exact bridge!

---

## 6. Zero-Coupling Template & JSON Schema Sync Protocol (How Both Apps Automatically Know New Templates & The JSON Format)

A core scalability requirement of this two-app ecosystem is **zero manual re-synchronization**: adding a new bridge drawing template (hand-authored or AI-synthesized) in `bridge-drawing-version-2` MUST NEVER require editing App 1 (`design-line-smart-bridge-v2`), and `bridge-gfc-suite`'s mapper MUST NEVER need hardcoded `if/else` patches for every new template. This is achieved through **4 tightly integrated layers**:

### 6.1 Layer 1 — Universal Stable JSON Contract + Machine-Readable Schema (`handover_schema.v1.json`)
- **App 1 NEVER knows `bridge-gfc-suite`'s CAD template variable names.** App 1 always emits ONE universal, engineering-standard JSON envelope (`schema_version: "design-line-smart-bridge-v7.0-external-drawing-handover"`) describing physical bridge geometry (`m`), support reactions (`kN`), and required steel areas (`mm²` / `mm²/m`).
- **Machine-Readable Contract File (Synced in BOTH Repos):**
  - App 1 repo: `docs/handover_schema.v1.json` (also served live via **`GET /api/handover/schema`** on `http://127.0.0.1:8770/api/handover/schema`).
  - `bridge-gfc-suite` repo: `handover_schema.v1.json` (located right beside `DESIGN_LINE_TO_CAD_HANDOVER_SPEC.md`).
- **Versioning Rule (Never Break Existing Templates):**
  - Additive optional fields can be added safely under `"design-line-smart-bridge-v7.0-external-drawing-handover"`.
  - Existing keys (`span.L_c2c_m`, `deck.overall_width_m`, `Ast_req`, `Asv_s_req_mm2_m`, `Z1..Z5`) are immutable. Breaking changes require bumping `schema_version`.

### 6.2 Layer 2 — Self-Describing Templates (`supportedBridgeTypes` + `handoverBindings`) in `bridge-gfc-suite`
Every template in `bridge-drawing-version-2` — whether a built-in declarative template in `src/model/bridgeTemplates.ts` OR an AI-generated template saved in `data/custom_templates.json` — **carries its own bridge-type matcher and JSON binding map** as optional, 100% backward-compatible fields on `DeclarativeBridgeTemplate`:

```ts
export type HandoverBindingMode =
  | 'expr'               // Safe algebraic expression over handover roots (e.g. "span.L_c2c_m * 1000")
  | 'autoMainBarDia'     // Deterministic IS:1786 / IRC:112 main bar diameter from Ast_req (mm²)
  | 'autoMainBarCount'   // Deterministic main bar count ensuring Ast_prov >= Ast_req
  | 'autoSlabDia'        // Deterministic slab/wall/mat bar diameter from Ast_req (mm²/m)
  | 'autoSlabSpacing'    // Deterministic slab/wall/mat spacing (snapped to 5/10 mm c/c)
  | 'autoStirrupDia'     // Deterministic shear stirrup diameter from Asv_s_req_mm2_m
  | 'autoStirrupSpacing' // Deterministic shear stirrup spacing for `legs` (2L/4L/6L)
  | 'autoPtStrands';     // Deterministic 1860 MPa strand/cable count from Ap_req / pt_strands

export interface HandoverBindingRule {
  mode: HandoverBindingMode;
  /** Safe expression using canonical roots from handover_schema.v1.json (span.*, deck.*, tbeam_girder.*, steel_spec.*, pier.*, abutment.*, etc.) */
  source?: string;
  /** Semantic steel zone target for auto* modes */
  zone?: 'Z1' | 'Z2' | 'Z3' | 'Z4' | 'Z5';
  /** Station selector in section_steel_requirements[] */
  station?: 'Mid-Span' | 'Quarter' | 'Support' | 'Max';
  /** Optional available clear width expression (mm) for bar spacing/layer check */
  availWidthExpr?: string;
  /** Stirrup legs for autoStirrup* modes (e.g. 2, 4, 6) */
  legs?: number;
  /** Preferred Indian bar diameters (e.g. [20, 25, 28, 32] or [10, 12, 16]) */
  preferredDias?: number[];
  /** Rounding increment in mm (default 5 mm for dimensions/spacings) */
  roundToMm?: number;
  fallback?: number;
}

// Backward-compatible additions to `DeclarativeBridgeTemplate` (src/model/bridgeTemplates.ts):
export interface DeclarativeBridgeTemplate {
  // ... all existing fields (id, name, bridgeType, variables, derivedFormulas, views, bbsItems) remain unchanged ...
  /** Exact App 1 `span_types` codes this template handles (e.g. ["TBEAM"], ["PSCI"], ["SPLATE"], ["BOXB"]) */
  supportedBridgeTypes?: string[];
  /** Structural scope so Mixed-Span & Substructure drawing packs route automatically */
  componentScope?:
    | 'superstructure' | 'deck_slab' | 'cross_girder'
    | 'pier_cap' | 'pier_cap_stepped' | 'pier_shaft'
    | 'abutment' | 'pile_cap' | 'open_footing'
    | 'bored_pile' | 'well_caisson' | 'gad' | 'box_culvert';
  /** Handover contract version these bindings target */
  handoverSchemaVersion?: string;
  /** Self-describing mapping from App 1 Handover JSON -> this template's `variables[]` (ZERO AI needed at runtime!) */
  handoverBindings?: Record<string, HandoverBindingRule | string>;
}
```

**Concrete Self-Describing Example (RCC T-Beam Template — Zero AI Needed Whenever Used!):**
```json
{
  "id": "rcc-tbeam-deck",
  "supportedBridgeTypes": ["TBEAM"],
  "componentScope": "superstructure",
  "handoverSchemaVersion": "design-line-smart-bridge-v7.0-external-drawing-handover",
  "handoverBindings": {
    "spanMm":          "span.L_c2c_m * 1000",
    "deckWidthMm":     "deck.overall_width_m * 1000",
    "girderDepthMm":   "span.D_total_m * 1000",
    "webWidthMm":      "span.bw_m * 1000",
    "slabThickMm":     "span.ds_m * 1000",
    "girderCount":     "span.nG",
    "girderSpacingMm": "span.sp * 1000",
    "mainBotDia":      { "mode": "autoMainBarDia",     "zone": "Z1", "station": "Mid-Span", "availWidthExpr": "span.bw_m * 1000 - 110", "preferredDias": [25, 28, 32] },
    "mainBotNos":      { "mode": "autoMainBarCount",   "zone": "Z1", "station": "Mid-Span", "availWidthExpr": "span.bw_m * 1000 - 110", "preferredDias": [25, 28, 32] },
    "stirrupDia":      { "mode": "autoStirrupDia",     "zone": "Z2", "station": "Support",  "legs": 4, "preferredDias": [10, 12] },
    "stirrupSpcEnd":   { "mode": "autoStirrupSpacing", "zone": "Z2", "station": "Support",  "legs": 4, "preferredDias": [10, 12] },
    "stirrupSpcMid":   { "mode": "autoStirrupSpacing", "zone": "Z2", "station": "Mid-Span", "legs": 4, "preferredDias": [10, 12] }
  }
}
```
> **Why This Eliminates All Coupling:** The moment ANY new template with `supportedBridgeTypes` + `handoverBindings` is added to `bridge-gfc-suite` (in code OR in `data/custom_templates.json`), `bridge-gfc-suite`'s generic deterministic `applyHandoverBindings(handover, template, spanIdx)` engine automatically resolves it and generates 100% verified drawings **with zero AI calls and zero mapper code edits**!

### 6.3 Layer 3 — Live Template Catalog Discovery (`GET /api/templates/catalog`) Between Both Apps
Currently `bridge-drawing-version-2`'s `server.ts` serves `GET /api/templates` returning `{ ok: true, templates: readCustomTemplates() }` (only custom AI templates). Keep `GET /api/templates` untouched for backward compatibility, and add **`GET /api/templates/catalog`** returning a lightweight, unified manifest of **ALL** active templates (coded suites + built-in declarative templates + custom templates):

```json
{
  "ok": true,
  "app": "bridge-drawing-version-2",
  "handover_schema_version": "design-line-smart-bridge-v7.0-external-drawing-handover",
  "templates": [
    {
      "id": "psc-l-girder",
      "name": "PSC I-Girder Complete 10-Sheet Suite",
      "kind": "suite",
      "source": "builtin",
      "supportedBridgeTypes": ["PSCI"],
      "componentScope": "superstructure",
      "sheetCount": 10,
      "hasHandoverBindings": true
    },
    {
      "id": "rcc-tbeam-deck",
      "name": "RCC T-Beam Girder & Deck Slab",
      "kind": "declarative",
      "source": "builtin",
      "supportedBridgeTypes": ["TBEAM"],
      "componentScope": "superstructure",
      "sheetCount": 1,
      "hasHandoverBindings": true
    }
  ]
}
```
- **How App 1 Discovers New Templates Live:** When the user views Card 1B or clicks **`📐 Send to CAD Studio`** in App 1 (`http://127.0.0.1:8770`), App 1 sends a fast (`1.5s` timeout) `GET http://127.0.0.1:3000/api/templates/catalog`:
  1. Compares the bridge's `bridge_summary.span_types[]` (and stepped transition pier / substructure scopes) against `catalog.templates[].supportedBridgeTypes`.
  2. Displays an instant live readiness badge inside App 1:
     - **All matched:** `✅ CAD Studio Ready (All Bridge Types Matched) — Click to Open Drawings (Zero AI Required)`
     - **New / Unmatched type (e.g. `SPLATE`):** `⚠️ 1 Span Template Ready, 1 New Type (SPLATE) — Send JSON to CAD Studio & Generate Template Once with AI`
     - **`bridge-gfc-suite` offline / different PC:** Gracefully falls back to downloading the standard `*_MIDAS_Steel_Report.json` file with zero errors!

### 6.4 Layer 4 — Making AI-Synthesized Templates Automatically Handover-Aware ("Generate Once With AI → Reuse Forever Without AI")
Whenever a user imports a Handover JSON for a bridge type that has no template yet and invokes **`✨ Generate Template with AI`** (`POST /api/ai/chat` in `bridge-gfc-suite`):
1. `server.ts` loads `handover_schema.v1.json` (its `x-handover-binding-dictionary` roots & modes) + the imported `data/last_handover.json` (compact `geometry_3d` + `component_steel_zone_guides` `Z1–Z5`, stripping raw SVG strings to save tokens).
2. `server.ts` injects those exact canonical binding paths into the AI system prompt and requires the AI to emit **`supportedBridgeTypes`**, **`componentScope`**, **`handoverSchemaVersion`**, and **`handoverBindings`** inside the generated `DeclarativeBridgeTemplate` JSON.
3. On `POST /api/templates`, `server.ts` preserves those fields in `data/custom_templates.json`, and `GET /api/templates/catalog` immediately advertises the new template to BOTH `bridge-gfc-suite` and App 1!
4. **Result:** Every future project of that bridge type runs **100% deterministically without AI** — whether the user selects the template manually or imports a new Handover JSON from App 1!

---

## 7. Concrete Implementation Plan for the AI Agent Building `bridge-drawing-version-2`

Build these modules cleanly in order — **do not break any existing 10-sheet PSC I-Girder rendering, Crop-Compare, or AutoLISP generation**:

### Phase 1: Handover Ingestion, Self-Describing Bindings & Live Discovery (Immediate Value!)
1. **Extend `src/model/bridgeTemplates.ts`:**
   - Add the optional fields `supportedBridgeTypes`, `componentScope`, `handoverSchemaVersion`, and `handoverBindings` (`HandoverBindingRule`) to `DeclarativeBridgeTemplate`.
   - Ensure the safe recursive-descent expression evaluator supports dotted lookup expressions over handover binding roots (still zero `eval` / zero `new Function`!).
2. **Create `src/model/designLineHandover.ts`:**
   - TypeScript interfaces matching `handover_schema.v1.json` (`DesignLineHandoverPayload`).
   - `parseAndValidateHandover(json)` — validates `schema_version` and accepts either full App 1 handover JSON or raw `steel_requirement_report`.
   - `mapHandoverToBridgeSuite(handover, spanIndex = 0)` — maps to existing 10-sheet `psc-l-girder` suite (`CommonBridgeVariables`, `BearingForceParams`, `CableProfileParams`, `GirderDrawingParams`, plus `demands: SteelAreaDemandMap`).
   - `applyHandoverBindings(handover, template, spanIndex = 0)` — generic deterministic evaluator for ANY template's `handoverBindings` (works identically for built-in AND AI-generated templates, zero AI at runtime!).
   - `matchTemplatesForHandover(handover, catalog)` — groups spans by unique `(bridge_type, L_m, D_m, nG)` and matches against `supportedBridgeTypes` & `componentScope`.
3. **Create `src/model/rebarAutoSizer.ts`:**
   - Pure deterministic functions (`IS:1786` / `IRC:112`):
     - `pickMainBarsForArea(astReqMm2, availWidthMm, preferredDias?)` → `{ dia, nos, layers, astProvMm2, marginPct }`
     - `pickSlabSpacingForArea(astReqPerM, preferredDias?)` → `{ dia, spacingMm, astProvPerM, marginPct }`
     - `pickStirrupSpacingForArea(asvSReqPerM, legs, preferredDias?)` → `{ dia, legs, spacingMm, asvSProvPerM, marginPct }`
     - `evaluateTemplateCompliance(activeVars, demands)` → per-zone `PASS / DEFICIT` array (`Ast_prov` vs `Ast_req`).
4. **Update `server.ts`:**
   - Add CORS allowlist for local App 1 (`http://127.0.0.1:8770`, `http://localhost:8770`).
   - Add **`GET /api/templates/catalog`** returning unified discovery metadata for built-in suites (`psc-l-girder`), `BUILTIN_DECLARATIVE_TEMPLATES`, and `data/custom_templates.json`.
   - Add **`POST /api/handover/import`** (persists `data/last_handover.json`, returns detected `span_types` + matched/missing templates from catalog) and **`GET /api/handover/latest`**.
   - Inject `handover_schema.v1.json` (`x-handover-binding-dictionary`) + compact `last_handover.json` into **`POST /api/ai/chat`** whenever synthesizing new templates so every new AI template includes `supportedBridgeTypes` + `handoverBindings`.
5. **Update `src/App.tsx` & Control Panels:**
   - Add **`📥 Import FEA Handover (.json)`** button in header (file upload OR auto-load `?handover=latest`).
   - Add **Live Steel Compliance Strip** (`Z1..Z5`: `Required mm²` vs `Provided mm²` → `PASS` green / `DEFICIT` red) updating live on every variable edit.

### Phase 2: Activate Multi-Bridge Templates & Mixed-Span Pack Mode
1. Activate `RCC_TBEAM_BRIDGE_TEMPLATE` (`supportedBridgeTypes: ["TBEAM"]`) and `RCC_BOX_CULVERT_TEMPLATE` (`supportedBridgeTypes: ["BOXB"]`) in `BUILTIN_DECLARATIVE_TEMPLATES` (`src/model/bridgeTemplates.ts`) with full `handoverBindings`.
2. Add **Span-Group Switcher** in `TemplatesLibraryView.tsx` & header when `bridge_summary.is_mixed_bridge === true` (e.g. `[Span 1: 20m T-Beam] | [Span 2: 35m Steel Plate] | [P1: Stepped Transition Pier]`).
3. Incrementally add dedicated high-precision templates (`SPLATE`, `SBOX`, `SLAB`, `BOX`, `TRUSS`, `ARCH`) + shared Substructure/Foundation/GAD sheets (`pier-cap-stepped-transition`, `pier-shaft`, `abutment`, `pile-cap-and-piles`), each carrying its own `supportedBridgeTypes` + `handoverBindings`.

### Phase 3: Live Catalog Check & One-Click "Send to CAD Studio" in App 1 (`design-line-smart-bridge-v2`)
1. Expose **`GET /api/handover/schema`** in `app/server.py` serving `docs/handover_schema.v1.json`.
2. Add a **`📐 Send to CAD Studio`** button alongside `📥 JSON (For Drawing App)` in App 1 Card 1B that:
   - Checks `GET http://127.0.0.1:3000/api/templates/catalog` (1.5s timeout) to show live matched vs missing CAD templates right inside App 1.
   - POSTs the Handover JSON to `http://127.0.0.1:3000/api/handover/import` and provides the direct `http://127.0.0.1:3000/?handover=latest` link (with graceful offline fallback to downloading `*_MIDAS_Steel_Report.json`).

---

## 8. Non-Negotiable Engineering & CAD Drafting Rules (Both Apps)

1. **Zero Hardcoded Dimensions or Fake Bar Diameters:** Every concrete/steel dimension in `bridge-gfc-suite` must trace back to a parametric variable imported from App 1's `geometry_3d`. Never overwrite user-supplied geometry with stale defaults.
2. **Units Discipline:** App 1 stores geometry in **metres (`m`)** and steel areas in **`mm²` / `mm²/m`** and forces in **`kN` / `kN·m`**. `bridge-gfc-suite` CAD drawings operate in **millimetres (`mm`)**. Always convert explicitly (`* 1000`) and verify rounding.
3. **Strict Indian Code Compliance (`IRC:112`, `IRC:78`, `IRC:22`, `IRC:24`, `IS:2502`, `SP:34`):**
   - Clear covers: `40–45 mm` superstructure/deck, `50 mm` pier/abutment shafts, `75 mm` foundations & bored piles.
   - Bored pile spacing = `3.0D` c/c (soil), clear outer pile-cap edge overhang `>= 150 mm`, pile-cap thickness `tc >= 1.5D`, pile embedment into cap = `75 mm`.
   - Seismic hooks `135°` in plastic hinge zones (`15%` column height top & bottom per `IRC:SP:114`).
4. **Honest Safety Reporting:** If the engineer manually edits bar diameters/spacings in `bridge-gfc-suite` below App 1's `Ast_req` or `Asv/s_req`, clearly highlight **`DEFICIT`** — never mask an unsafe rebar selection as `PASS`.
5. **AutoCAD Export Hygiene:** All generated `.LSP` / `.DXF` files must remain OSNAP-safe, use native AutoCAD `DIMENSION` entities, clean layers, and 1:1 `mm` model space sync with the live SVG preview and BBS schedule.

---

*Document Version: `1.1` (Added Self-Describing `handoverBindings`, `GET /api/templates/catalog` Live Discovery, `handover_schema.v1.json`, and AI Prompt Injection Protocol — Synced across `design-line-smart-bridge-v2` `v7.4.0` & `bridge-drawing-version-2` `main` on 2026-12-15)*
