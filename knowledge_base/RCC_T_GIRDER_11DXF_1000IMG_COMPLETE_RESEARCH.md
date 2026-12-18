# RCC T-Girder Bridge — Complete 11-DXF / 1,000-Image HD Pixel-Verified Engineering & Rebar Research (`v2.3`)

**Audit Provenance:** **1,000 / 1,000 HD sub-crops visually inspected (ZERO skipped)** across 17 parallel vision subagents (`B01`–`B17`, 2026-12-15) from the 11-DXF RCC T-Girder Reference Corpus (`27` Vector PDF pages · `80` HD view crops · `1,000` 8x/16x HD sub-crops).

---

## 1. Skew Precast/Composite RCC I/T-Girder Bridge Family (`001`–`007`, 26° Skew, 4-Girder, `W = 12.00 m`)

### 1.1 General Arrangement (`001 General Arrangements.dxf` — 80/80 imgs)
- **Skew & Longitudinal Geometry:** `skew = 26°` (`cos(26°) = 0.898794`).
  - `L_exp_sk = 19,582 mm` (`17,600 / cos 26°`), `L_brg_sk = 18,024 mm` (`16,200 / cos 26°`), `d_exp_brg_sk = 779 mm` (`700 / cos 26°`), `half_gap = 20 mm` (`40 mm` total exp. joint gap).
  - `L_girder = 19,024 mm` (`500` end overhang + `18,024` c/c bearing + `500` overhang).
  - Longitudinal segmentation: `500 + 1278` (solid end-block `1778 mm`) + `975` (exact `1:6` web flare) + `13,518` (prismatic midspan) + `975 + 1278 + 500 = 19,024 mm`.
- **Transverse Geometry:** `W = 12,000 mm` (`450` CB + `11,100` CW + `450` CB), `nG = 4`, `sp_g = 3,000 mm` c/c, `L_cant = 1,500 mm` each side, unidirectional `2.5%` crossfall.
- **Superstructure Depths:** `t_deck = 210 mm` (cast-in-situ M35), `D_girder = 1,590 mm` (precast M35), `D_total = 1,800 mm`. Girder soffits step down by `sp_g × 0.025 = 75 mm` per girder; End Diaphragm soffit steps `75 mm (TYP.)` at mid-bay.
- **Detail 'X' (Cantilever Tip & Drip Groove, 1:25):** Outer edge `245 mm` deep, `25 mm` soffit step-up, `325 mm` thickened soffit (`150` + `25` semicircular drip groove + `150`).
- **Deck End Thickening (`SEC D-D` & `E-E`, 1:25):** `t_deck_end = 400 mm` for `530 + 300 = 830 mm (SQ.)` (end diaphragm `300 mm`), tapering over `570 mm (SQ.)` at exact **1:3** slope (`3 × (400 - 210) = 570 mm`) to `210 mm` regular slab (`1,400 mm` total).
- **Drainage Spouts:** 3 nos. on low side @ `5,000 mm c/c` (`779 + 4012 + 5000 + 5000 + 4012 + 779 = 19,582 mm`).
- **Jacking Locations:** **6 jacks (`100t` capacity)** at `800 mm` from girder CLs (2 per bay), etched on cross girders & abutment caps.
- **Concrete Grades:** Precast Girder M35, Deck & Cross Girder M35, Crash Barrier M40. Cast girder Day 0 → place on permanent bearings after 21 days or `35 MPa`.

### 1.2 Longitudinal Girder Dimension Details (`002 Dimension Details.dxf` — 48/48 imgs)
- **Exact Parametric Continuity Across `975 mm` Flare:**
  - `B_tf = 800 mm` (top sloped `2.5%` → left edge `140 mm`, CL `150 mm`, right edge `160 mm`).
  - `b_w_mid = 300 mm`, `B_bf = b_w_end = 625 mm`, `L_flare = 3 × (625 - 300) = 975 mm` (exact `1:6` horizontal flare).
  - Top haunch constant `1:2.5` slope: midspan `h_th_mid = 100 mm` over `250 mm`, end-block `h_th_end = 35 mm` over `87.5 mm` (`100 × 175 / 500 = 35.0 mm` — zero kink!).
  - Bottom bulb: `625 mm` wide × `250 mm` vertical leg + `150 mm` chamfer (`h_web_mid = 940 mm`, `h_web_end = 1,405 mm`).
  - Monolithic precast cross-girder cheek stubs (`87.5 mm` each side matching `800 mm` top flange envelope).

### 1.3 Main Girder Complete Rebar Schedule (`003 Reinforcement Details.dxf` — 56/56 imgs)
- **Grades & Cover:** M35, Fe500D (IS:1786-2008), Clear Cover `40 mm`, Moderate exposure, Anchorage `36φ` (IRC:112 Cl. 15.2.3), `32φ` spacer bars `@ 1000 c/c`.
- **All Bar Marks (`01`–`13a` + Mesh + Lifting Hook):**
  - **`01` (`6-T32`, full span, `400` U-returns):** Bottom Tier 1 (`72+80+83+155+83+80+72 = 625 mm`, CL `72 mm` from soffit).
  - **`02` (`2-T32`, full span, `400` U-returns):** Bottom Tier 2 outermost pair (`64 mm` vertical c/c above Tier 1 via `32φ` spacer).
  - **`2a` (`2-T32`):** Tier 2 innermost pair, full zone `6,759 mm` from CL Symm + `1,200 mm` sloped curtailment tail into flare.
  - **`2b` (`2-T32`):** Tier 2 intermediate pair, full zone `4,506 mm` from CL Symm + `1,200 mm` sloped curtailment tail.
  - **`05` / `5a` (`T10 @ 200` / `100 c/c`):** Crossed-X bottom-bulb confinement stirrups (midspan / `975 mm` flare).
  - **`06` / `6a` (`6-T10` / `6-T12`):** Top flange upper bars (midspan / end L-bars, `1,000 mm` splayed lap).
  - **`07` / `7a` (`2+2-T10`):** Top flange lower/haunch bars (`1,000 mm` splayed lap).
  - **`08` / `09` (`T10 @ 200 EF`):** Side-face longitudinal bars (`09` in end-block `1278` + flare `975` + `1500 mm` X-lap with `08`).
  - **`10` (`2L-T10 @ 200`), `10a` (`2L-T16 @ 100` inner flare), `11` (`2L-T16 @ 100` outer end-block + variable-width flare):** Closed vertical shear stirrups with **`135°` seismic hooks** projecting into deck slab.
  - **`12` / `12a` (`T10 @ 200` / `100 c/c`):** Inverted crossed-X top-flange confinement stirrups.
  - **`13` / `13a` (`T10 @ 200` / `100 c/c`):** Horizontal `180°`-hooked top-flange U-ties.
  - **`8 DIA MESH TYPE-A`:** `450 × 450 mm` (`37.5 + 5@75 + 37.5`), **2 layers** continuous serpentine mesh above bearing pedestal.

### 1.4 Lifting Lugs (`004 Girder with Lifting Lugs.dxf` — 144/144 imgs)
- **Location:** Centered at `500 mm` from each girder end (directly on `C/L OF BRG./DIAPH.`).
- **Specification:** **`4 NOS. 12.7 mm DIA STRAND`** per loop + **`RIGID METAL SADDLE FOR LIFTING`** at top `180°` crown (`180 mm` protrusion above top flange).
- **Anchorage:** Crossed-X legs descending to `200 mm` above soffit, bending `90°` outward into `250 mm` horizontal anchorage tails each side.

### 1.5 End Diaphragm / Cross Girder (`005 Cross Girder.dxf` — 80/80 imgs)
- **Complete Schedule (`1`–`11a`, M35, Fe500D):**
  - Top: **`1`** (`3-T32`, full-width inverted-U, `150` hooks), **`2`** (`2-T32`, ext. bay L-bar), **`3`** (`2-T32`, central bay straight).
  - Bottom (`62 mm` soffit to CL; Layer 2 `230 mm` above): **`5`** (`3-T20`, ext. bay L-bar, `400` up-bend, `1900 mm` through-web dowel), **`6`** (`3-T20`, central bay), **`7`** (`2-T20`, ext. bay L2), **`8`** (`2-T20`, central bay L2). *(Note 7: adjust 5 & 6 locally to avoid fouling anchorages.)*
  - Stirrups & Side-Face: **`9`** (`2L-T16 @ 125`, ext. bays), **`10`** (`2L-T16 @ 125`, central bay), **`9a`** (`4 nos. 2L-T12` in `400 mm` end zones beside each girder face), **`9b`** (`4 nos. 2L-T12` open C-bars with `400` legs inside main girder webs), **`11` / `11a`** (`4-T12 EF` equally spaced).
- **Jacking Mesh (`100t` jacks @ `1500 c/c`):** **`8φ` 2-layer serpentine mesh**, `300 × 225 mm` @ `75 c/c` (`37.5 mm` edge offset).

### 1.6 Deck Slab & Crash Barrier (`006 Deck Slab.dxf` — 96/96 imgs)
- **Half-Top (dashed) / Half-Bottom (solid) Plan Convention** + **Complete 15-Bar Schedule (`LAST BARMARK 15`):**
  - **`1` / `1a` / `2` (`T12 @ 110 c/c`):** Transverse top / extra cantilever+`1000 mm` top / bottom bars (`100` end hooks; **`600 mm` staggered laps**, max 50% at a section; `Lap = K × 40d`, `K = 1.0/1.15/1.40/1.50`).
  - **`3` (`2×4-T10`)**, **`4` (`T10 @ 200` top U-bar, `200` legs)**, **`5` (`T10 @ 200` bot, `15,800 mm`)**, **`6`/`6a` (`T8 @ 200` V-haunch bars `700`/`VARIES`)**.
  - **`7`/`7a`/`7b` (`3-T16` each side, max spacing `150 mm`)**: Cantilever/barrier edge longitudinal bars.
  - **`8` (`T10 @ 200`, `3000 mm` end extra top)**, **`9` (`T10 @ 200`, `4000 mm` midspan extra top)**, **`10`/`11` (`2-T16` each side at exp. joint recess)**, **`12` (`T12 @ 200` bent soffit haunch bar)**, **`13` (`11-T12` bot transverse in thickened end zone)**.
  - **Crash Barrier (M40, 1:25):** **`14`** (`13–18 nos. T12` longitudinal along outer & inner NJ faces), **`15`** (`T12 @ 150 c/c` two-piece NJ stirrup/anchorage U-bar passing through construction joint into deck bottom mat; `800/500` lap on sloped face).

### 1.7 Elastomeric Bearing & Pedestal Mesh (`007 Bearing Pedestal Details.dxf` — 224/224 imgs)
- **Pedestal & Bearing Plan:** Concrete Pedestal **`650 × 800 mm`** (`150 mm` IRC:83 Part II clear margin all around **`350 × 500 × 68 mm`** Chloroprene Elastomeric Bearing).
- **Laminates:** M.S. plates **`338 × 488 × 5 mm`** (IS:226), `6 mm` side/top/bot elastomer cover, `12 mm` internal elastomer layers (`6 + 4×5 + 3×12 + 6 = 68 mm`).
- **IRC:83 Part II Spec:** Chloroprene (C.R.), Hardness `60±5 IRHD`, Tensile `≥17 MPa`, Elongation `≥400%`, Comp. set `≤35%`, `0.8 ≤ G ≤ 1.2 MPa`, Adhesion `≥7 kN/m`, Green Epoxy Resin Mortar bedding `6–25 mm`.
- **Serpentine `Ø8` Bursting Meshes (`R_bend = 37.5 mm`, `75 c/c`, `25 mm` edge cover):**
  - **Jack Mesh:** `425 × 425 mm` (`25 + 5@75 + 25`, 6 legs/dir).
  - **Bearing Pedestal Mesh:** `575 × 575 mm` (`25 + 7@75 + 25`, 8 legs/dir, `L_cut ≈ 5,025 mm/dir`).

---

## 2. Modular 3 / 4 / 5-Girder RCC T-Beam GAD Family (`9003/TES/GAD/001` — 216/216 imgs)

| Parameter | 3-Girder GAD (`B14`) | 4-Girder GAD (`B15`) | 5-Girder GAD (`B16`) |
|---|---|---|---|
| **Overall Width `W` / `CW`** | `8,600 / 7,500 mm` | `12,100 / 11,000 mm` | `14,750 / 13,650 mm` *(true; source DXF had unstretched 12100 dim!)* |
| **Crash Barrier Edge** | `550 mm` (`50 + 500`, `H=900`) | `550 mm` (`50 + 500`, `H=900`) | `550 mm` (`50 + 500`, `H=900`) |
| **Girder Spacing `sp_g`** | `2,500 mm` (`2` bays) | `2,650 mm` (`3` bays) | `2,650 mm` (`4` bays) |
| **Cantilever `L_cant`** | `1,800 mm` (`1,250` inside CB) | `2,075 mm` (`1,525` inside CB) | `2,075 mm` (`1,525` inside CB) |
| **Span `L_span` / `L_eff`** | `19.05 m / 18.45 m` | `19.05 m / 18.45 m` | `19.05 m / 18.45 m` |
| **Depth `D` / Slab `t_slab`** | `2.00 m / 250 mm` (`M30`) | `2.00 m / 250 mm` (`M30`) | `2.00 m / 250 mm` (`M30`) |
| **Web `bw` / Bulb `bf_bot`** | `325 / 625 mm` (`900+900` flare) | `325 / 625 mm` (`900+900` flare) | `325 / 625 mm` (`900+900` flare) |
| **Top Haunches (Mid / End)** | `300×150` / `150×75 mm` | `300×150` / `150×75 mm` | `300×150` / `150×75 mm` |
| **Cantilever End Thickening** | `350 mm` (`900+900` taper to `300`) | `350 mm` (`900+900` taper to `300`) | `350 mm` (`900+900` taper to `300`) |
| **Cross Girders (2 End + 1 Mid)** | `325 mm` thk, `250 mm` soffit clr. | `325 mm` thk, `250 mm` soffit clr. | `325 mm` thk, `250 mm` soffit clr. |
| **DL Camber `Δ1 (L/2)` / `Δ2 (L/4)`** | `9 mm / 6 mm` | `9 mm / 6 mm` | `9 mm / 6 mm` |

---

## 3. Multi-Span Major Bridge GAD Pattern (`GAD Plan and Elevations.dxf` — 56/56 imgs)
- **Layout:** `11 spans × 24.60 m = 270.60 m` (`A1..P10..A2`), `FRL 47.500`, `HFL 43.300`, `GL 38.840..41.800`, twin `12.0 m` Proposed + Existing bridges @ `15.0 m c/c` (`3.0 m` median gap + `MEDIAN RETAINING WALL`).
- **Geotechnical & Substructure:** Bore-logs `BH-01..BH-12` drawn directly under every support in Elevation; wall-type piers (`1200 mm` thk, semi-circular cutwater/easewater) on sloped open footings (`600+1000=1600 mm` deep) socketed **min `1.5 m`** into weathered sandstone with `M15 PCC` trench fill; seismic arrestors on pier caps; drainage spouts @ `5000 c/c`; weep holes @ `1000 c/c` staggered; IRC:78 Appendix-6 filter media.

---

## 4. Mathematical Tangential Dot Placement & Three-Mode Deck Crossfall Rules
- **Exact Tangential Rebar Dot Math (Zero Floating Dots / Zero Stirrup Clash):**
  - Enclosing stirrup inner face: `x_st_in = x_face + n * (cover + d_st)`.
  - Longitudinal bar center strictly tangent inside stirrup corner/leg: `x_bar = x_face + n * (cover + d_st + 0.5 * d_bar)` (e.g. `40 + 16 + 16 = 72.0 mm` for `c=40, d_st=16, d_main=32`).
  - Vertical tier c/c with `d_sp` horizontal spacer bar: `Δy_tier = d_main + d_sp` (`64.0 mm` for `32φ` main + `32φ` spacer).
  - Non-uniform 6-bar bulb row (`bw_bot`, `bw_mid`): outer pair tangent inside bulb loop `05/5a`, inner pair tangent inside web stirrup `10/10a` (`|x - (±0.5*st_w)| >= d_st + 0.5*d_main` — NEVER colliding with descending web stirrup legs!), middle pair at exact midpoint `(x_out + x_in)/2`.
- **Three-Mode Deck Crossfall (`deck_camber_type`, default `2.5%`):**
  1. `two_way` (crowned at `x = 0`): `y_top(x) = y_crown - s * |x|`; stepped pedestals peak at center girders; drainage spouts on BOTH gutters (`±(CW/2 - 180)`).
  2. `one_way_left` (slopes down toward `-W/2`): `y_top(x) = y_ref + s * x`; pedestals step UP left-to-right so all girders stay constant depth and bearings sit horizontally level; drainage spouts on LOW LEFT gutter only.
  3. `one_way_right` (slopes down toward `+W/2`): `y_top(x) = y_ref - s * x`; pedestals step UP right-to-left; drainage spouts on LOW RIGHT gutter only.
