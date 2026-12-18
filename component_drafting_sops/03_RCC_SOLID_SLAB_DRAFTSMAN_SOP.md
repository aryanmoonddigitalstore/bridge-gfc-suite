# Component Drafting SOP #03 — RCC Solid Slab Superstructure (`CMP-03`)

> **Builder Module:** `draftsman_components/cmp_03_rcc_solid_slab.py` (`build_cmp_03_rcc_solid_slab`)
> **Supported Types:** `SLAB` (ANY `4.0..15.0 m` minor / canal / VR bridge span)

## 1. Variable Map
| Parameter | Spec Key | Default / Rule | Structural Role |
|---|---|---|---|
| C/C & Clear Span | `L_cc_mm`, `ej_gap_mm` | `8500`, `40` | `L_slab = L_cc - ej_gap`, auto-scale (`1:40/50/75`) |
| Slab Thickness | `D_slab_mm` | `max(450, round(L_cc/12/25)*25)` | Drives `d_eff`, shear capacity & clear cover envelope |
| Overall Width | `overall_width_mm` | `8500` | Sets plan width & distribution bar cut length |
| Concrete / Steel / Cover | `fck_mpa`, `fy_mpa`, `cover_mm` | `30`, `500`, `40` | Governs `IRC:112 Ast_min` and bar-area auto-sizing |
| Bottom Main / Dist `Ast` | `ast_bot_main_mm2_m`, `ast_bot_dist_mm2_m` | Handover / IRC auto-est | Sizes `S1` (Main Longitudinal) & `S2` (Transverse Dist) with `0 DEFICIT` |
| Top Mat `Ast` | `ast_top_main_mm2_m`, `ast_top_dist_mm2_m` | Handover / `>= Ast_min` | Sizes `S3` (Top Longitudinal) & `S4` (Top Dist) |
| Edge Stiffening / Links | `include_shear_links` | `True/False` | Conditional shear links (`S5`) omitted cleanly when `False` |

## 2. Senior Draftsman Step-by-Step Sequence
1. **IRC:112 Bar-Area Auto-Sizing (`0 DEFICIT`):** Run `size_slab_spacing_bars()` for `S1, S2, S3, S4` and verify `verify_zero_deficit()["all_pass"] == True`.
2. **View 1 (Longitudinal Section — Top-Left):** Draw slab concrete outline (ZERO hatching), bearings/support lines, `S1` bottom U-bar + `S3` top bar polylines, and ALL `S2`/`S4` transverse distribution bars as 100% visible tangential dots (`K-300B`).
3. **View 2 (Bottom & Top Reinforcement Plan — Bottom-Left):** Draw slab footprint with `K-300A` SP:34 `|<---●--->|` range arrows for `S1` & `S2` (and `S3`/`S4`), clean exterior callouts & associative dimension chains.
4. **Right Tower:** IRC:112 Steel Area Compliance Table (`Req vs Prov`, `D/C <= 1.00 PASS`) + Vector IS:2502 BBS (`100%` parity) + Notes + Titleblock.
