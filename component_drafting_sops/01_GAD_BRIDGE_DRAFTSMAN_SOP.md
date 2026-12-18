# Component Drafting SOP #01 — Universal Any-Span Bridge GAD (`CMP-01`)

> **Builder Module:** `draftsman_components/cmp_01_gad_bridge.py` (`build_cmp_01_gad_bridge`)
> **Supported Types:** `SLAB`, `BOXB`, `TBEAM`, `PSCI`, `SPLATE` (`1..12` spans of ANY random length!)
> **Reference samples:** Professional consultant GADs (e.g. 45 m PSC I-Girder — Design Line Consultancy style, Jammu PWD).

## 1. Variable Map (Expanded for Professional Consultant Quality)
| Parameter | Spec Key | Default / Rule | Effect on Drawing |
|---|---|---|---|
| Bridge Type | `bridge_type` | `"TBEAM"` or `"PSCI"` | Selects girder profile (T-beam webs or PSC I-girder with mid/support sections) |
| Spans List (m) | `spans_m` | `[18.0]` or `[45.0]` | Exact spans, piers, abutments, auto-scale (prefer 1:200 for long spans) |
| Carriageway / Overall Width | `carriageway_mm`, `overall_width_mm` | `7500`, `8400` | Sets plan width, crash barriers, approach slab |
| Foundation Mode | `foundation_type` | `"open_raft"` or `"bored_pile"` | Open footing + PCC OR piles |
| Stone Pitching / Filter Media | `show_stone_pitching` | `True` for river bridges | Hatching + 600 mm filter media behind abutments when True |
| Hydraulic Levels (m) | `frl_m`, `cap_top_m`, `gl_m`, `fdn_m` | Exact RLs from handover | Callout triangles on elevation (FRL, CAP TOP, G.L., FDN) |
| Expansion Joint | `ej_gap_mm` | `40` | 40 mm exp. joint at both ends with callouts |
| Approach Slab | `approach_slab_thk_mm` | `300` | Shown in elevation & detail with joint filler |
| PSC Girder Depth | `psc_girder_depth_mm` | `2800` (for ~40-45 m) | Used for elevation profile & cross-sections |
| Bearing Type | `bearing_type` | `"spherical"` for PSC | Spherical bearings (IRC:83 Part III) in section & detail |
| Skew Angle (deg) | `skew_deg` | `0.0` | Annotated if >0 |

## 2. Senior Draftsman Step-by-Step Sequence (Professional Style)
1. **Auto-Scale Solver:** Prefer **1:200** for elevation & plan on long spans (≥30 m). Use 1:50 or 1:75 for enlarged sections/details.

2. **View 1 — Longitudinal Elevation (Top):**
   - Precast PSC Girder (or T-beam) with clear span + exp. joint gaps.
   - 40 mm expansion joints at both ends with "Ç OF EXP. JOINT" and "Ç OF BRG." dimensions.
   - RCC Crash Barriers (typ.).
   - Approach slab + 100 mm levelling course.
   - Abutment stem, return walls, filter media / stone pitching hatching.
   - Exact RL callouts: F.R.L., CAP TOP LVL., G.L., FDN.
   - Dimension chains: C/C of exp. gap, C/C of brg., overall length.

3. **View 2 — Plan (Half Top / Half Bottom or Split):**
   - Half top plan: carriageway, crash barriers, approach slab, joints.
   - Half bottom plan: abutment, return walls, retaining walls, pile/footing layout.
   - Stone pitching / filter media hatching where applicable.
   - North arrow, section arrows (1-1).

4. **View 3 — Typical Transverse Section 1-1:**
   - 2.5% camber both sides.
   - PSC I-girders (or T-beams) with deck slab, wearing course.
   - Crash barriers, drip course, drainage spouts.
   - Overall width, carriageway width dimensions.

5. **Additional Professional Views (when PSC):**
   - Cross-sections of PSC Girder **at Support** and **at Mid-Span** (scale 1:50).
   - Detail 'A' (approach slab + expansion joint + spherical bearing + filter media) at 1:75.

6. **Right Tower:**
   - Legend (F.R.L., H.F.L., G.L., LBL, MSL, FDN, BRG, FX/FR, LHS/RHS, etc.).
   - Full professional notes block (see `references/PSC_GAD_STANDARD_NOTES.md`).
   - Consultant title block (Design Line / Aaklan style).

7. **4-Gate QA:** 0 DXF errors, 0 loose LINEs, balanced LSP, zero deficit, visual inspection of levels, joints, and hatching.

## 3. Mandatory Professional Features (from Sample Drawings)
- Expansion joints always shown with 40 mm gap and bituminous filler callout.
- Spherical bearings for PSC bridges (IRC:83-2018 Part III).
- Approach slab with 10 mm joint filler and sealing compound.
- Filter media (600 mm) + weep holes behind abutments.
- Exact level callouts with downward triangles.
- Cross-sections of girder at support (thicker) and mid-span.
- Comprehensive notes covering IRC:6, IRC:112, IS:1786, clear covers, concrete grades, seismic zone, etc.
