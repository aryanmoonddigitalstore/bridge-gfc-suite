# Component Drafting SOP #08 — Wall/Stadium OR Circular Pier & Tapered Pier Cap (`CMP-08`)

> **Builder Module:** `draftsman_components/cmp_08_pier_and_cap.py` (`build_cmp_08_pier_and_cap`)
> **Supported Types:** `SLAB`, `TBEAM`, `PSCI`, `SPLATE`

## 1. Variable Map
| Parameter | Spec Key | Default / Rule | Structural Role |
|---|---|---|---|
| Pier Style | `pier_style` | `"circular_columns"` OR `"wall_stadium"` | Switches dynamically between `1..4` circular columns OR semicircular cutwater wall! |
| Shaft Dimensions | `n_cols`, `pier_dia_mm` / `wall_len_mm`, `wall_thk_mm`, `pier_height_mm` | `2`, `1200` / `7200`, `1200`, `5500` | Drives elevation geometry, shaft section & vertical steel ring/face layout |
| Tapered Pier Cap | `cap_len_mm`, `cap_width_mm`, `cap_depth_max_mm`, `cap_depth_tip_mm` | `9800`, `2200`, `1400`, `750` | Exact tapered hammerhead/cantilever profile (never rectangular approximation!) |
| Steel `Ast/Asv` | `ast_cap_top_mm2`, `ast_cap_bot_mm2`, `asv_s_cap_req`, `ast_shaft_vert_mm2` | Handover / IRC:112 / IRC:78 | Sizes `PC1` (Cap Top), `PC2` (Cap Bot), `PC3` (Cap Stirrups), `PS1` (Shaft Vert), `PS2` (Ties/Spiral) |
| Seismic Stoppers | `include_stoppers` | `True/False` | Conditional `ST1` stoppers on cap top — omitted cleanly when `False`! |

## 2. Senior Draftsman Step-by-Step Sequence
1. **IRC:112 / IRC:78 Sizing (`0 DEFICIT`):** Auto-size `PC1, PC2, PC3` and `PS1` (`size_circular_column_bars` for circular columns OR `size_slab_spacing_bars` for stadium wall); verify `0 DEFICIT`.
2. **View 1 (Transverse Elevation — Top-Left):** Draw shaft (`n_cols` columns OR wall) + tapered pier cap + optional stoppers (`ST1`) + cover-locked `PC1`/`PC2` polylines + `K-300A` range arrows for `PC3` & `PS2`.
3. **View 2 (`1:25` Pier Cap Cross-Section — Bottom-Left):** Single-polyline `135°` outer/inner stirrups (`P-GLB-02`) + ALL `PC1`/`PC2` tangential dots (`K-300B`).
4. **View 3 (`1:25` / `1:50` Pier Shaft Cross-Section — Bottom-Center):** Circular ring OR stadium outline with ALL `PS1` vertical bar dots 100% visible & tangential (`K-300B`)!
5. **Right Tower:** Compliance Table + Vector IS:2502 BBS (`100%` parity) + Notes + Titleblock.
