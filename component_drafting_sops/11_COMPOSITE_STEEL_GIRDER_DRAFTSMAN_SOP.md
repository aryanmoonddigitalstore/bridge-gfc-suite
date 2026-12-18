# Component Drafting SOP #11 — Composite Steel Plate Girder Fabrication (`CMP-11`)

> **Builder Module:** `draftsman_components/cmp_11_composite_steel_girder.py` (`build_cmp_11_composite_steel_girder`)
> **Supported Types:** `SPLATE` (ANY `18.0..50.0 m` composite steel plate girder span)

## 1. Variable Map
| Parameter | Spec Key | Default / Rule | Structural Role |
|---|---|---|---|
| Span & Girder Depth | `L_cc_mm`, `D_steel_mm` | `32000`, `round(L_eff/17/50)*50` | Drives web height, stiffener bays, pre-camber & auto-scale |
| Welded Plate Sizes | `top_flange_w/t_mm`, `bot_flange_w/t_mm`, `web_t_mm` | `450x28`, `550x36`, `16` | Computes exact `I_xx`, `Z_bot` (`0 DEFICIT`), `d_w/t_w` & steel tonnage |
| Girders & Deck | `n_girders`, `girder_spacing_mm`, `deck_slab_mm` | `4`, `2800`, `225` | Sets K-bracing frame width & total span fabrication tonnage |
| Conditional Splices | `n_splices` | Auto (`0` if `<=14m`, `1` if `14-26m`, `2` if `>26m`) | HSFG M24 Class 10.9 bolted field splices (`SP1`) omitted cleanly if `0`! |
| Steel Grade & Camber | `steel_grade`, `camber_mid_mm` | `"E350BR (IS:2062)"`, `L_eff/800` | Fabrication notes & shop pre-camber ordinate table |

## 2. Senior Draftsman Step-by-Step Sequence
1. **IRC:24 Section Check (`0 DEFICIT`):** Verify `Z_bot_prov >= Z_bot_req` (`D/C <= 1.00`) and compute exact intermediate stiffener spacing `a <= 1.25*d_web` & conditional HSFG splice locations.
2. **View 1 (Longitudinal Elevation — Top-Left):** Draw top/bottom flange plates (`TF1`/`BF1`), web plate (`WB1`), bearing stiffeners (`BS1`), intermediate stiffeners (`IS1`), headed shear studs (`SS1`), conditional HSFG bolted splices (`SP1`), piece-mark callouts & associative dimension chains.
3. **View 2 (`1:25` Cross-Section & K-Bracing Frame — Bottom-Left):** Draw twin girders, composite concrete deck slab outline, `3`-per-row shear studs, K-bracing cross frame (`KB1`) & dimensions.
4. **Right Tower:** IRC:24 Section Check & Pre-Camber Table + **Structural Steel Fabrication Weight Schedule (`100%` piece-mark parity!)** + IS:2062 / SAW / NDT / IRC:SP:104 Painting Notes + Titleblock.
