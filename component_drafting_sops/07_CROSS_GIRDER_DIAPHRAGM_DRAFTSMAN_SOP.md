# Component Drafting SOP #07 — End & Intermediate Cross-Girder / Diaphragm (`CMP-07`)

> **Builder Module:** `draftsman_components/cmp_07_cross_girder_diaphragm.py` (`build_cmp_07_cross_girder_diaphragm`)
> **Supported Types:** `TBEAM`, `PSCI` (ANY `3..6` girders & girder spacing)

## 1. Variable Map
| Parameter | Spec Key | Default / Rule | Structural Role |
|---|---|---|---|
| Diaphragm Role | `diaphragm_role` | `"end_jacking"` OR `"intermediate"` | Controls depth, jacking seat clearance & conditional serpentine `JM` mesh! |
| Girders & Spacing | `n_girders`, `girder_spacing_mm` | `4`, `2650` | Computes total clear bay width & multi-span continuous bar length |
| Width & Depth | `b_diaph_mm`, `D_diaph_mm` | `300`, `1250` (end) / `1000` (int) | Sets concrete outline, `d_eff`, & single-polyline `135°` stirrup loop |
| Steel `Ast/Asv` | `ast_bot_mm2`, `ast_top_mm2`, `asv_s_req` | Handover / IRC:112 | Sizes `CG1` (Bot), `CG2` (Top), `CG3` (Closed Stirrups) with `0 DEFICIT` |
| Jacking Mesh Toggle | `include_jacking_mesh` | `True` (end) / `False` (int) | Draws strictly contained 2-way `serpentine_mesh` `JM` ONLY at end jacking zones! |

## 2. Senior Draftsman Step-by-Step Sequence
1. **IRC:112 Sizing (`0 DEFICIT`):** Run `size_flexural_bars()` for `CG1, CG2`, `size_shear_stirrups()` for `CG3`, verify `0 DEFICIT`.
2. **View 1 (Transverse Elevation Across All Girders — Top-Left):** Draw all `n_girders` webs + diaphragm bays, continuous top/bottom bars `CG1`/`CG2`, `K-300A` `|<---●--->|` range arrow for `CG3`, and conditional jacking points (`JM`) if `include_jacking_mesh=True`.
3. **View 2 (`1:20` Diaphragm Cross-Section — Bottom-Left):** Single-polyline `135°` closed stirrup `CG3` (`P-GLB-02`) + ALL `CG1`/`CG2` tangential dots (`K-300B`) + conditional `JM` serpentine jacking mesh detail (`1:10`) when enabled.
4. **Right Tower:** Compliance Table + Vector IS:2502 BBS (`100%` parity — `JM` omitted when `False`!) + Notes + Titleblock.
