# Bridge-Type Precaution File: Steel Plate, Steel Box & Composite Bridges (`BRIDGE_STEEL_PLATE_AND_COMPOSITE.md`)

> **Read BEFORE generating ANY Steel Plate Girder (`SPLATE`), Steel Box (`SBOX`), Truss (`TRUSS`), or Composite bridge drawing.**

---

## P-STEEL-01: Distinct Structural Steel Layering & Flange/Web Geometry
- **Mandatory Prevention:**
  1. Draw all structural steel plates (`E350` / `E410` top flange, bottom flange, web, vertical stiffeners, cross-bracing) on layer `STEEL_MAIN` (distinct color from concrete `CONC_OUTLINE`).
  2. Show top flange thickness (`25–45 mm`), bottom flange thickness (`30–60 mm`), bearing stiffeners directly over every bearing line, and intermediate web stiffeners on elevation.
  3. Show headed shear studs (`Ø22 mm` rows) welded to top flange embedding cleanly into the composite RCC deck slab.

## P-STEEL-02: Bolted Field Splices, Precamber & Bearing Seat Clarity
- **Mandatory Prevention:**
  1. On spans `> 24 m`, note HSFG bolted field splice zones (`~0.25L` from supports, placed strictly at mid-bay panel centers clear of stiffeners) and parabolic dead-load precamber value (`mm`).
  2. When combined with an adjacent span of different depth, verify stepped pier cap / pedestal drop (`step_drop_mm = |D2 - D1|`) matches the exact depth difference!
  3. Enforce 100% mark parity between view callouts (`ST-TF`, `ST-BF`, `ST-WB`, `ST-STF`, `ST-XB`) and the Structural Steel Fabrication Schedule (`K-285` Pillar 3).

## P-STEEL-03: 1,272-Image Pixel-Verified Composite Steel Girder & Substructure/Pile Rules (`K-289` — 2026-12-15)
- **Source:** `knowledge_base/COMPOSITE_STEEL_GIRDER_15DXF_1272IMG_COMPLETE_RESEARCH.md` & `templates/composite_steel_girder_15dxf_variable_wiring.json` (`1,272 / 1,272` HD sub-crops audited, 0 skipped).
- **Superstructure Steel Plate Girders (`Fe410WB / E350`):** `D_steel = L_brg / 15..16.7` (`1600 mm` for `25m`, `2100 mm` for `36m`), `250 mm` M35 deck + `65 mm` AC wearing coat, `4–5` bolted field splice stations & `4–6` intermediate cross-frames per span, solid-web bolted end cross-girders (`CL JACK` @ `700 mm` from `CL BRG`), headed shear studs along all main & end cross-girder top flanges, and stepped pier pedestal `ΔH = |D2 - D1|` at unequal-span piers.
- **Split Twin-Carriageway Substructure (`50 mm EXP. GAP`):** Generate independent cages on BOTH sides of the `50 mm` gap (including full end hooks + side-face bars `(5)` on both gap faces of pile cap).
- **Abutment (30-Bar `1..30`) & Pier Cap/Pedestal (8-Bar `1..8`):** Dirt-wall horizontals `(8/10)` anchor `1500 mm` into `500 mm` return wall; inner `300×300` re-entrant corners get `45°` diagonal bars `(29/30)` (`12φ@150`, `600 mm` straight anchor); pier cap gets `6-leg` closed tapered stirrup `(4)` (`12φ@150`, 135° hooks); bearing pedestal gets `3 layers` of `8φ@75` continuous serpentine mesh `(A-100)×(B-100)` (`20 mm` top cover, `50 mm` layer spacing, `37.5 mm` edge half-pitch).
- **Pile & Pile Cap (IRC:78, `Ø1200`):** `S_pile = 3D = 3600 mm`, `e_edge = 750 mm`, `H_cap = 1.5D = 1800 mm`, `100–150 mm` M15 PCC, `75 mm` default IRC:78 pile embedment (`50 mm` in ASTRA sample), `1000 mm` pile cage anchorage, `Ld = 40d`, `L_lap = 72d` (max 50% staggered), `300 mm` circular ring lap.

## P-STEEL-04: `v2.6` 1-to-1 Reference Gap Closure Across All 15 Composite Steel & Bored-Pile Substructure Sheets (`K-299` / `K-300`, 2026-12-16)
- **Exact `60000 mm` Widening Corridor & Stepped Service Cap (`sh01` / `sh03` / `sh04` / `sh05`):** Show the `45°`-hatched `28000 mm` Existing Bridge footprint, `11` chainage stations, separate `y_cap_srv` (`1900 mm` lower than Main so piers never engulf the Service bridge), `2.5%` one-way crossfall, asymmetric US girder spacing (`1500 | 3x2850 | 1800`), `4/4` bay-centered HSFG splices, `5/3` intermediate K-bracing cross-frames, and dedicated `1:28` K-Bracing Frame detail alongside the flush-gusset End Cross-Girder!
- **Exact `3D = 3600 mm` Asymmetric Split Pile Grid & Unswapped Pile-Cap Marks (`sh05` / `sh07` / `sh09`):**
  1. Split `9000 + 50 + 11000 = 20050 mm` pile grid: **`750 | 3600 | 3600 | 1050 | [50 GAP] | 2500 | 3600 | 3600 | 1300`** (`1050 + 50 + 2500 = 3600 = 3D`!).
  2. Never swap pile-cap marks: **`(1)` = Bot L-L, `(2/2A/2B)` = Bot T-T, `(3)` = Top L-L, `(4/4A/4B)` = Top T-T, `(5/5A/5B)` = 4-Face Perimeter Binders** (including BOTH faces of `50mm` gap!). Never average `9000` & `11000` bars in split BBS — emit exact separate `2A/2B`, `4A/4B`, `5A/5B` rows!
  3. Draw ALL `24` visible dots in `1:25` `Pile Sec C-C` (`range(24)`, NOT `20`), `c_bar_vert` top+bottom inward hooks for `(6)`, `circular_ring_lap` for `(7)`/`(8)`, and note `"1000mm ABOVE PILE CAP SOFFIT"` (NOT `"ABOVE TOP MAT"`!).
- **Dedicated SH-09 vs SH-10 Wall Abutment Split & Zero Bevel Protrusion (`sh08`):**
  1. Branch cleanly into TWO distinct sheets (SH-09: Shaft `1..6` + Flat-Top Return Wall `22..28` + Outer-to-Outer 45° Corners `29/30` + 3-Part `1:25` `LVL. G/H` Links; SH-10: Dirt Wall `7..12` + 6-Leg Hex Cap `13..16` + Enlarged `Detail 'Y'` `17..19` + `600x600` Mesh `21` + Enlarged `700` Pedestal `20..21a`).
  2. Route Dirt Wall `(7)` (`c_bar_vert`) inside the cap bevel core (zero exterior protrusion), put Bar `(12)` directly under `(11)` at dirt-wall top, center pedestal at `xp0 = -350`, and route Return Wall flat-top rectangular (`ZERO` sloping air overflow)!
- **Monolithic Split Wall Pier (`sh10`) & 6-Sided Hexagonal Tapered Pier Cap (`sh11`):**
  1. Single SH-12 (`PG2`): Remove phantom `1a` (exact 4-mark BBS `1, 2, 3, 4`), `36`-seg semicircles, ALL `11` nose dots (`2x11=22`), binder `(2)` dots OUTSIDE verticals, top+bottom `300mm` inward hooks on `(3)` (`u_up`). Split SH-15 (`PG4`): ONE monolithic `20050 mm` pile cap carrying stepped D-shaped half-stadium piers (`SRV 8500 H=3300 | 50 GAP | MAIN 10775 H=5200`), `half_stadium_binder` (`2/2a`), flush-end bars (`3/3a`), stepped twin pedestals (`dH=500mm`), exact 7-mark BBS!
  2. Tapered Pier Cap SH-13 (`sh11`): **CRITICAL** — model outer stirrup `(4)` as true **6-sided bevel hexagon** `[(-1050,700), (1050,700), (1050,472), (581,50), (-581,50), (-1050,472)]` + 2 inner closed `135°` loops `[-581..-194]` & `[+194..+581]` (`cut_len = 9850 mm`!), place `5L + 5R` side dots `(3)` strictly inside the hexagon (`(-630,121)..(-1020,472)` — ZERO `37.2 mm` air protrusion!), draw `19` top `(1)` & `11` bot `(2)` full visible dots, circular 45°-hatched POT-PTFE bearings, `X`-crossed jacks, and exact `46650 mm` 3-layer pedestal mesh `(8)` cut length!
