# View Precaution File: Substructure & Foundations (`VIEW_SUBSTRUCTURE_AND_FOUNDATION.md`)

> **Read BEFORE generating ANY Pier, Abutment, Pile Cap, Open Footing, or Well Caisson drawing.**

---

## P-SUB-01: Separate Pier vs Abutment Foundation Geometry & Steel (NEVER Mix!)
- **Real Problem Caught (2026-12-15):** Early parser mixed Pile Cap mat steel (`mm²/m`) with per-pile vertical shaft steel (`mm²/pile`), and merged Pier P1 (`12×Ø1000 L=17.3m`) with Abutment A1/A2 (`15×Ø1000 L=25.0m`).
- **Mandatory Prevention:**
  1. Always keep Pier (`P1-PILE-*`) and Abutment (`ABUT-PILE-*`) pile diameters, counts, lengths, cap thicknesses, and steel extents **100% separate**.
  2. Never mix `Pile Cap` mat reinforcement with `Bored Pile` shaft vertical bars + spiral/helical links.

## P-SUB-02: IRC:78-2014 Cl. 709 Mandatory Pile & Pile Cap Geometry Rules
- **Mandatory Prevention:**
  1. Minimum pile c/c spacing: `3.0D` in soil (`2.5D` ONLY in end-bearing rock).
  2. Minimum clear overhang beyond outer pile face: **`150 mm`** → outer pile CL to cap face `>= max(D/2 + 150 mm, 0.625D)` rounded up to `50 mm` (`650 mm` for `Ø1000`, `750 mm` for `Ø1200`).
  3. Minimum pile cap depth: `tc >= max(1500 mm, 1.5D)`.
  4. Pile head concrete embedment into pile cap: `75 mm` (shown dashed); clear cover to rebar in earth-contact piles/caps: `75 mm`; PCC levelling course below cap: `150 mm` M15 projecting `150 mm` all around.

## P-SUB-03: Stepped Transition Pier Caps (Mixed-Depth Multi-Span Bridges)
- **Mandatory Prevention:** When adjacent spans have different soffit/bearing depths (`|z_seat_L - z_seat_R| >= 50 mm`), ALWAYS draw a true stepped pier cap or differential pedestal profile with dual seat RLs, independent left/right pedestal heights (`>= 150 mm` clear longitudinal gap across Pier CL), and twin bearings at exact `±pier_twin_offset_m`.

## P-SUB-04: Pier Cap 6-Leg Stirrups, Practical Column Bar Pitch, Monolithic Abutment Corbel & Multi-View Completeness (`K-292` Subcrop Audit)
- **Real Problems Caught Across `SH04_PIER` & `SH05_ABUTMENT` 8x Subcrops (2026-12-15):**
  1. Pier `PC4` & `P3` SP:34 range lines floated `350–380 mm` outside concrete in empty air; `hinge_z = 1200 mm` (`53.5% H`) caused top & bottom hoop bands to collide at mid-column; `Section B-B` was an empty box missing 4 inner stirrup legs (`6L`), longitudinal dots (`PC1/PC3/PC5`), and twin pedestals/bearings; `Section C-C` crammed `58-T20` (`37 mm` clear gap!) with `(P3)` leader overwriting horizontal `CENTERLINE`; and `PC4` BBS multiplied outer `2300 mm` cap width by 3 loops!
  2. Abutment polygon connected Dirt Wall top `(0, top)` diagonally to rear cap overhang `(-450, st_h+cap_h)`, erasing the rear cap shelf and `320x300` Approach Corbel and leaving the `3500x300` Approach Slab floating `100 mm` in mid-air; `ANSI37` hatch inside rebar view overwrote black vertical filter-media text; `(A5)` & `(A3)` leaders landed in blank concrete and crossed `(A2)`; and `SH05` had only 1 view (>65% blank sheet)!
- **Mandatory Prevention:**
  1. Place all SP:34 `|<---●--->|` range lines **inside** concrete physically intersecting 1 representative bar at `●`; enforce `>= 40 mm` clear bar gap (`T25/T32` in `Ø1200` columns); draw all `6` legs (`1` outer + `2` inner closed loops with true width cut-lengths!) + tangential `PC1/PC3/PC5` dots + twin pedestals in Pier Cap `Section B-B`; add Pier Cap Plan view; and offset `(P3)` callout off `y = 0` with `135 deg` seismic hoop hooks (`shape_code = "67"`).
  2. Draw true vertical Dirt Wall + `320x300` `45 deg` Approach Corbel Bracket supporting the Approach Slab (`25 mm` joint), zero concrete hatching in rebar views (closed dashed filter-media outline + outside `plain_leader` + sloped `Ø100` weep holes), offset lapped `A1`/`A4` bars, include Cap/Corbel/Pedestal/Approach-Slab rebar, and include **Abutment Front Elevation + Cap & U-Return Wing Plan (`300x300` `45 deg` corner haunch bars)**!

## P-SUB-05: Inward Pile-Head Anchorage Hooks, Distinct `PF/AF` Bar Marks & Buildable 2-Way Pile-Cap BBS (`K-292` Subcrop Audit)
- **Real Problems Caught Across `SH06` Pier & Abutment Pile Foundation 8x Subcrops (2026-12-15):**
  1. Outer pile vertical bars (`PP1`) splayed `280 mm` **outward** across a `150 mm` pile cap overhang, piercing **`55 mm` outside the pile cap concrete into soil**!
  2. `F1/F2` plan range arrows floated `420 mm` outside concrete while representative bars on `x=0, y=0` collided with pile crosshairs; Abutment `3x3` piles in `8500 mm` transverse cap width left an undimensioned `750 mm` cantilever overhang; truncated piles lacked zig-zag break lines & pier/abutment starter stubs; `F1` bottom mat collided with `75 mm` pile head embedment.
  3. BBS averaged `F3` top mat (`0.5*(cap_W + cap_L)` — `2,250 mm` too short for `13.3 m`!), emitted `41,200 mm` single-bar `F5` perimeter binders, drew circular pile spiral `PP2` as rectangular box `"51"` labeled `"2L-"`, and reused Pier marks `F1..PP2` & Pier compliance numbers verbatim on Abutment!
- **Mandatory Prevention:**
  1. **ALWAYS bend perimeter pile anchorage L-hooks INWARD** toward pile/cap interior (`shape_code = "11"`), NEVER outward toward cap side faces!
  2. Auto-size transverse pile count `nt` so outer pile overhang matches IRC:78 `150..300 mm` (`edge c/c = 0.5D + 150 mm`) and emit full 2-tier sub-chain dimensions (`edge + pitches + edge = CAP W / CAP L`).
  3. Seat bottom mat `35 mm` clear above `75 mm` dashed pile-head embedment, trim `150 mm` M15 PCC around piles, draw zig-zag break lines on truncated piles + Pier/Abutment starter stub & dowels on top of cap, and place `F1/F2` representative bars & `|<---●--->|` range arrows inside clear bays off `x=0, y=0`.
  4. Use distinct prefixes (`PF1..PF5, PP1, PP2` for Pier vs `AF1..AF5, AP1, AP2` for Abutment), separate `Top Long (PF3/AF3)` and `Top Trans (PF4/AF4)` inverted U-bars (`shape_code = "38"`), split side binders (`PF5/AF5`) into `<= 12.0 m` lapped bars, and set circular pile spirals to `shape_code = "67"` (never `"51"` or `"2L-"`).
