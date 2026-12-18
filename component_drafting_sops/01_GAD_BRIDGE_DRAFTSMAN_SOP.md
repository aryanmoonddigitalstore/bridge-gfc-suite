# Component Drafting SOP #01 — Universal Any-Span Bridge GAD (`CMP-01`)

> **Builder Module:** `draftsman_components/cmp_01_gad_bridge.py` (`build_cmp_01_gad_bridge`)
> **Supported Types:** `SLAB`, `BOXB`, `TBEAM`, `PSCI`, `SPLATE` (`1..12` spans of ANY random length!)

## 1. Variable Map
| Parameter | Spec Key | Default / Rule | Effect on Drawing |
|---|---|---|---|
| Bridge Type | `bridge_type` | `"TBEAM"` | Selects girder/slab/box superstructure depth & cross-section profile |
| Spans List (m) | `spans_m` | `[18.0, 18.0]` | Generates exact number of spans, piers (`len-1`), abutments (`2`) & auto-scale |
| Carriageway / Overall Width | `carriageway_mm`, `overall_width_mm` | `7500`, `cw + 1000` | Sets split plan width & transverse Section 1-1 carriageway + crash barriers |
| Foundation Mode | `foundation_type` | `"open_raft"` or `"bored_pile"` | Draws open footing + PCC OR bored piles with double S-wave break & pile caps |
| Stone Pitching Toggle | `show_stone_pitching` | `False` (`True` only if requested) | Strictly honors client/handover flag — ZERO stone pitching drawn when `False`! |
| Hydraulic Levels (m) | `frl_m`, `hfl_m`, `obl_m`, `fl_m` | Handover / site RLs | Places exact RL callout triangles, water level dashes & founding depth |
| Skew Angle (deg) | `skew_deg` | `0.0` | Annotated on plan, notes & titleblock |

## 2. Senior Draftsman Step-by-Step Sequence
1. **Auto-Scale Solver:** Compute total bridge length `L_total = sum(spans_m) * 1000` and choose standard IRC scale (`1:100 / 1:150 / 1:200 / 1:250 / 1:300`) so the entire elevation fits the A1 left zone cleanly.
2. **View 1 (Longitudinal Elevation — Top-Left):** Draw abutment stems, intermediate piers (`n_spans - 1`), foundation units (`open_raft` OR `bored_pile` with wave breaks), superstructure spans with expansion joints, conditional stone pitching embankments (ONLY when `show_stone_pitching=True`), HFL/OBL/FRL level markers, and full span + overall associative `<>` dimension chains.
3. **View 2 (Half-Top / Half-Foundation Split Plan — Bottom-Left):** Upper half shows carriageway + crash barrier/footpath + joints; lower half shows footings OR pile grids + pier/abutment stems with C/L grids.
4. **View 3 (Typical Transverse Cross-Section 1-1 — Bottom-Center):** Shows `2.5%` bi-directional camber, wearing coat (`65mm`), girder/slab/steel webs, crash barriers, and carriageway/overall width dimensions.
5. **Right Tower:** Design & Hydraulic Data Table (`Spans`, `Type`, `Foundation`, `FRL/HFL/OBL/FL`, `Seismic Zone`, `Live Load Class 70R/A`) + General Notes + Consultant Titleblock.
6. **4-Gate QA:** `0` DXF errors, `0` loose `LINE`s, `0` `ACI 2` yellow, `$LWDISPLAY=0`, balanced `.lsp`.
