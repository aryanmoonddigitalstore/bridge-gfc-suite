# Component Drafting SOP #09 — Wall/Cantilever Abutment, Dirt Wall, Corbel & Return Walls (`CMP-09`)

> **Builder Module:** `draftsman_components/cmp_09_abutment_and_return_wall.py` (`build_cmp_09_abutment_and_return_wall`)
> **Supported Types:** `SLAB`, `TBEAM`, `PSCI`, `SPLATE` (ANY `3.0..12.0 m` wall height)

## 1. Variable Map
| Parameter | Spec Key | Default / Rule | Structural Role |
|---|---|---|---|
| Stem & Wall Geometry | `abutment_height_mm`, `stem_thk_mm`, `wall_len_mm` | `6200`, `1100`, `11200` | Sets wall elevation, cross-section & earth pressure reinforcement |
| Cap, Dirt Wall & Corbel | `cap_depth_mm`, `cap_width_mm`, `dirt_wall_height_mm`, `dirt_wall_thk_mm`, `corbel_w_mm`, `corbel_h_mm` | `800`, `1850`, `1850`, `350`, `300`, `300` | True stepped profile with bearing seat & approach slab corbel |
| Steel `Ast` Zones | `ast_earth_face_mm2_m`, `ast_front_face_mm2_m`, `ast_dist_mm2_m`, `ast_dirt_wall_mm2_m` | Handover / IRC:112 / IRC:78 | Sizes `A1` (Earth Face Z-bar), `A2` (Front Face), `A3` (Horiz. Dist), `D1` (Dirt Wall), `C1` (Corbel) |
| Conditional Toggles | `include_return_walls`, `return_wall_len_mm`, `include_stoppers` | `True/False`, `3600`, `True/False` | `RW1` (Return Walls) & `ST1` (Stoppers) drawn & scheduled ONLY when `True`! |

## 2. Senior Draftsman Step-by-Step Sequence
1. **IRC:112 / IRC:78 Sizing (`0 DEFICIT`):** Size `A1, A2, A3, D1` (and conditional `RW1`) via `size_slab_spacing_bars()`; hard-abort on any deficit.
2. **View 1 (Typical Cross-Section — Left):** Draw complete stepped profile (ZERO hatching) + `EARTH FACE` & `FRONT FACE` badges + `A1/A2/D1/C1` polylines + ALL `A3` horizontal distribution dots 100% visible & tangential on BOTH faces (`K-300B`)!
3. **View 2 (Plan at Seat Level — Top-Center):** Draw wall cap, dirt wall, conditional return walls (`RW1`), conditional stoppers (`ST1`), and `K-300A` range arrows.
4. **View 3 (Front Elevation — Bottom-Center):** Overall `L_wall x H_total` elevation with `K-300A` range arrow & live dimensions.
5. **Right Tower:** Compliance Table + Vector IS:2502 BBS (`100%` parity) + Weep Hole / Filter Media Notes + Titleblock.
