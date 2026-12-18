# Component Drafting SOP #05 — Post-Tensioned PSC I-Girder (`CMP-05`)

> **Builder Module:** `draftsman_components/cmp_05_psc_i_girder.py` (`build_cmp_05_psc_i_girder`)
> **Supported Types:** `PSCI` (ANY `22.0..52.0 m` post-tensioned girder span)

## 1. Variable Map
| Parameter | Spec Key | Default / Rule | Structural Role |
|---|---|---|---|
| C/C Span & Girder Depth | `L_cc_mm`, `D_girder_mm` | `35000`, `round(L_eff/16/50)*50` | Drives half-span cable profile, anchorage heights & auto-scale |
| PT Cables & Strands | `n_cables`, `cable_type` | `4` (`3..6`), `"19T13 (1860 MPa)"` | Generates exact parabolic trajectories `C1..Cn` & `L/8` ordinate table |
| End-Block Bursting | `spiral_dia_mm`, `anchor_sp_mm` | `20`, auto from `D_girder` | Draws `SP20` bursting helices + end-block mesh `M1` |
| Untensioned Steel `Ast/Asv` | `ast_bot_mm2`, `ast_top_mm2`, `asv_s_end_req`, `asv_s_mid_req` | Handover / IRC:112 | Sizes `P1` (Bot), `P2` (Top), `P3` (End Stirrup), `P4` (Mid Stirrup) with `0 DEFICIT` |

## 2. Senior Draftsman Step-by-Step Sequence
1. **IRC:112 Sizing & Parabolic Cable Math:** Size untensioned bars `P1..P4` (`verify_zero_deficit`) and compute exact parabolic `y(x)` ordinates at `0, L/8, L/4, 3L/8, L/2` for each cable `C1..Cn` with minimum concrete cover & duct spacing.
2. **View 1 (Half-Span Cable Profile & Rebar Elevation — Top-Left):** Draw I-girder outline, bearing C/L, end-block transition, all parabolic cable centerlines `C1..Cn`, `SP20` spirals at anchorages, `P1/P2` longitudinal polylines, `K-300A` `|<---●--->|` range arrows for `P3`/`P4`, and associative dimension chains.
3. **View 2 & View 3 (`1:20` Mid-Span & End-Block Cross-Sections — Bottom-Left):** Draw flared I-section & rectangular end-block with `135°` single-polyline stirrups (`P-GLB-02`), exact circular PT duct holes, and ALL `P1/P2` untensioned rebar dots 100% visible (`K-300B`).
4. **Right Tower:** Cable Ordinate Table (`x` vs `y` in mm) + IRC:112 Untensioned Steel Compliance Table + Vector IS:2502 BBS (`100%` parity) + PT Stressing Notes + Titleblock.
