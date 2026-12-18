# View Precaution File: GAD Longitudinal Elevation (`VIEW_GAD_ELEVATION.md`)

> **Read BEFORE generating ANY Bridge GAD Longitudinal Elevation drawing.**

---

## P-GAD-01: Expansion Joint Gap Between Main Deck Slab / Girder End and Dirt Wall MUST Be `40–60 mm` (NEVER `400+ mm`!)
- **Real Problem Caught (2026-12-15, AutoCAD Screenshot Measurement):** When Abutment Stem was thick (`1218 mm`), `cap_back_proj_m` was computed as `stemThk/2 + 0.57 = 1179 mm`, pushing the Dirt Wall front face to `829 mm` behind bearing CL while the Girder ended at `420 mm` — creating an unrealistic **`409 mm` open gap** between Main Deck Slab and Dirt Wall!
- **Mandatory Prevention:**
  1. Lock Dirt Wall **front face** strictly at **`x_deck_end ± ej_gap`** where `ej_gap = 40..60 mm` (standard `40 mm` strip-seal joint for spans ≤ 35m; `50–60 mm` for longer spans).
  2. Dirt Wall thickness = `350 mm` (default), top RL = `FRL - Wearing Coat` (`65 mm`).
  3. On the backfill face of the Dirt Wall, draw the **`320 × 300 mm` 45° chamfered Approach Corbel Bracket** (`abut_approach_corbel = true`).
  4. Approach Slab (`300 mm` thick × `3500 mm` long + `150 mm` M15 PCC below) rests directly on the Dirt Wall Corbel Bracket with its **top flush with Road FRL**!
  5. Show an explicit `40mm EXP. JOINT` callout cleanly above the A1 joint.

## P-GAD-02: IRC:78 Pile Cap Edge Margin (`150 + D/2` from Outer Pile Center to Pile Cap Outer Face)
- **Real Problem Caught (2026-12-15, Engineering Audit):** Need to guarantee and visually prove that every pile cap obeys **IRC:78 Cl. 709.5.3**: minimum clear overhang beyond outer pile face = `150 mm` (`edge_m >= D/2 + 150 mm`, e.g., `650 mm` for `Ø1000` pile, `750 mm` for `Ø1200` pile).
- **Mandatory Prevention:**
  1. Enforce `cap_w = max(cap_w_input, (n_long - 1) * pitch_long + 2 * max(0.5*Dp + 150, 0.625*Dp))`.
  2. Explicitly dimension `650` (outer pile CL to pile cap edge) on Pier P1 AND print `EDGE=650=D/2+150` in the pile group summary note.

## P-GAD-03: Zero Overlapping Text on Pier Shaft, Crash Barrier & Left RL Rail
- **Real Problem Caught (2026-12-15, Vision Audit 1 & 2):**
  1. Placing horizontal dim `PIER CAP 2300` across the Pier P1 shaft crossed vertical column lines.
  2. Placing `950` Crash Barrier dim on Tier-1 right vertical stack collided with `D=2115` below it.
  3. Top RL rail dropped `FRL / DECK TOP` when spacing filter skipped close levels.
- **Mandatory Prevention:**
  1. Place `PIER CAP` & `PIER SHAFT DIA` labels in wide-open Span 1 white space on the **left side of Pier P1** with crisp horizontal leaders (zero crossing with shaft or HFL).
  2. Always stagger `950` Crash Barrier dim onto **Tier-2** (`xr_v2`) alongside `TOTAL H`, keeping Tier-1 (`xr_v1`) exclusively for `D`, `Cap`, `Stem`, `Pile Cap`, `Pile L`.
  3. `FRL / DECK TOP` is **ALWAYS** the first mandatory tick on the Left IRC:5 RL Datum Rail (`y_frl` sorted descending).
  4. Place circular Grid Bubbles (`A1`, `P1`, `A2`) cleanly **above** all 3 top horizontal dimension tiers.

## P-GAD-04: Match 3D Component Shape Profiles in 2D Elevation
- **Mandatory Prevention:** Read `geometry_3d.component_shapes` and draw exact matching profiles:
  - `pier_cap_profile`: `"curved"` (concave curved underside fillet) vs `"chamfered"` vs `"flat"`.
  - `abut_cap_profile`: `"curved"` (concave curved underside fillet) vs `"chamfered"` vs `"flat"`.
  - `wing_top_profile` & `return_wall_bottom`: `"sloped"` (sloping parapet top & sloping underside) vs `"full_depth"`.
  - `pier_col_collar`: `250 mm` base collar at pile cap top.
  - `pedestal_chamfer` & `abut_seismic_stoppers` & `psc_girder_profile="3zone"`.

## P-GAD-05: Per-Support River Bed Profile, 3D Connected Scour Envelope & Per-Support Pile Toes (`K-292` Subcrop Audit)
- **Real Problem Caught (2026-12-15, `01_SH01_GAD` Subcrop Audit):** Flattening `GL/BED`, `SCOUR MSL`, `fnd_top_rl_m`, and `founding_toe_rl_m` across the whole bridge to `lvls[0]` (Abutment A1 bank level `106.512 m`) plotted `HFL 105.248 m` **1.26 m underground**, drew Pier Shafts overlapping *inside* Pier Caps, left a `330 mm` air gap below girder soffits, and chopped `4.3 m` off Pier `P1/P2` piles!
- **Mandatory Prevention:**
  1. ALWAYS plot `GL/BED` and `SCOUR MSL` as multi-vertex polylines interpolating each support's true `gl_m` (`A1 bank -> P1 channel bed -> P2 channel bed -> A2 bank`) and `scour_rl_m` (`1.27 d_sm` at abutments -> `2.00 d_sm` at interior piers).
  2. Seat every girder soffit flush onto its Bearing (`BEARING` layer `ACI 1`) + Pedestal (`0.0 mm` vertical air gap!), draw concentric Abutment Stems (`e = 0.000` at support CL) with Dirt Wall + `320x300` Approach Corbel + `3500x300` Approach Slab, draw Pier Shafts strictly from `fnd_top_rl_m` up to `y_cap_bot`, and extend each support's piles to its own `founding_toe_rl_m`.
  3. In Split Plan (`Half Sectional Plan`), ALWAYS draw true double-line girder webs, all end & intermediate diaphragms, bearing pads, pier caps, abutment stems/return walls, and full pile-cap + bored-pile footprints (`1:1` horizontally aligned below Elevation when space permits, with zero text crossed by dashed lines).
  4. **Zero Default Stone Pitching:** Never draw stone/boulder pitching on embankments or quarter-cones unless `show_stone_pitching = true` is explicitly requested.
  5. **IRC:5 Footpath Curb-to-Curb Order:** When footpaths are active, always follow `Outer 500 Railing -> 1500 Raised Footpath -> Inner 500 NJ Crash Barrier -> Carriageway`.
