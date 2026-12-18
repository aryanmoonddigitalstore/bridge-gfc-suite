# Component Drafting SOP #04 — RCC Multi-Cell Box Culvert (`CMP-04`)

> **Builder Module:** `draftsman_components/cmp_04_rcc_box_culvert.py` (`build_cmp_04_rcc_box_culvert`)
> **Supported Types:** `BOXB` (ANY `1..4` cells, `2.0..10.0 m` clear vent width/height)

## 1. Variable Map
| Parameter | Spec Key | Default / Rule | Structural Role |
|---|---|---|---|
| Number of Cells | `n_cells` | `2` (`1..4`) | Generates exact intermediate walls (`n_cells - 1`) & overall box width |
| Clear Vent Size | `clear_span_mm`, `clear_height_mm` | `4000`, `3500` | Drives barrel geometry, auto-scale & bending moments |
| Member Thicknesses | `t_top_mm`, `t_bot_mm`, `t_wall_mm` | `450`, `500`, `400` | Drives outer/inner face cover boundaries & `d_eff` |
| Corner Haunch | `haunch_mm` | `300` (`45°`) | Creates exact `45°` internal corner chamfers + diagonal haunch bar `B5` |
| Barrel Length | `barrel_len_mm` | `12000` | Longitudinal distribution count & BBS quantity |
| Flexural `Ast` Zones | `ast_top_bot_mm2_m`, `ast_outer_mm2_m`, `ast_wall_mm2_m`, `ast_dist_mm2_m` | Handover / auto | Sizes `B1` (Inner Main), `B2` (Outer Closed Frame), `B3` (Int. Wall), `B4` (Long. Dist), `B5` (Haunch) |

## 2. Senior Draftsman Step-by-Step Sequence
1. **IRC:112 Sizing (`0 DEFICIT`):** Size `B1, B2, B3, B4` via `size_slab_spacing_bars()` + corner haunch `B5` (`T16@150`); hard-abort on any deficit.
2. **View 1 (Box Barrel Cross-Section — Top-Left):** Draw exact multi-cell concrete polygon with `45°` haunches & `150mm` PCC (ZERO hatching in rebar view!), outer closed bars `B2`, inner slab/wall bars `B1`, intermediate wall bars `B3` (skipped cleanly if `n_cells == 1`!), `45°` corner haunch bars `B5`, and ALL longitudinal distribution dots `B4` 100% visible & tangential (`K-300B`)!
3. **View 2 (Longitudinal Barrel Elevation/Plan — Bottom-Left):** Draw full `barrel_len_mm` with `K-300A` `|<---●--->|` range arrows & live dimensions.
4. **Right Tower:** Compliance Table + Vector IS:2502 BBS (`100%` parity — `B3` omitted from BBS if `n_cells == 1`!) + Notes + Titleblock.
