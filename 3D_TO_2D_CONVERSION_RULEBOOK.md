# 3D-to-2D Bridge Drawing Conversion Rulebook (`v1.0`)
**Permanent Reference Specification for `bridge-gfc-suite v4.0` (3D-First Component BIM Architecture)**

> **Standards Synthesized:** `ISO 3766:2003`, `ISO 128-3`, `SP:34-1987`, `IS:2502`, `IRC:112-2020`, `IRC:78-2014`, `ACI 315 / SP-66`, `Tekla Structures` / `Allplan Bridge` 3D-to-2D Extraction Rules, `OpenCASCADE` (`HLRBRep_Algo` + `BRepAlgoAPI_Section`) Best Practices, and `41` Audited Indian Bridge Consultant Reference Sheets (`K-280..K-306`).

---

## Law 1 — Formal `ViewSpec` Contract (Universal Explicit Plane-Cut & Component Ownership — `K-307`)
Every 2D view extracted from a 3D Bridge Model MUST declare:
1. `view_type`: `GA_ELEVATION` | `GA_PLAN` | `GA_SECTION` | `REBAR_ELEVATION` | `REBAR_PLAN` | `REBAR_SECTION` | `DETAIL_BLOWUP` | `AUXILIARY_SKEW`
2. **Universal Explicit Cut-Plane (`plane_origin, cut_normal, right_dir, look_dir, depth_mm` — `K-307`):**
   - **EVERY view (including Slab/Footing/Pile Cap Top & Bottom Mat Plans!) is sliced from an explicitly defined 3D Cut Plane + Look Direction + Depth!**
   - Example: Deck Slab cut horizontally at `Z = Z_deck_mid`: looking **UP (`+Z`, depth `120 mm`)** -> Top Mat Plan (`D3/D4` only); looking **DOWN (`-Z`, depth `120 mm`)** -> Bottom Mat Plan (`D1/D2` only).
   - **Rebar Cross-Section:** Cut at `X = x_cut`, `front = 0 mm`, `back = 150 mm` (nearest in-plane stirrup ONLY; background concrete OFF).
   - **Girder Rebar Elevation:** Cut/clipped within `[y_g - b_bulb/2 - 50, y_g + b_bulb/2 + 50]` (isolates 1 girder cleanly).
   - **GA Section 1-1:** Exact cut at `X_cut` + background strictly filtered to nearest Pier Cap/Shaft & Bearings.
   - **GA Plan:** Two-Pass X-Ray (Top Deck/Barriers/Approaches = Solid `CONC_CUT`; Below-Deck Girders/Substructure/Foundations = Dashed `CONC_HIDDEN`).
3. **Strict Component Ownership & 100% Clean Removability (`K-307`):**
   - Every 3D solid, 3D rebar, and EVERY derived 2D entity (concrete outline, rebar line, dot, range arrow, callout, dimension, BBS row) MUST carry its exact `component_id` owner (`GIRDER`, `DECK`, `DIAPHRAGM`, `BARRIER`, `PIER_CAP`, `PIER_SHAFT`, `ABUTMENT`, `FOUNDATION`, `PILES`, etc.) via component-prefixed AutoCAD layers (`<COMP>__CONC_CUT`, `<COMP>__REBAR_MAIN`, `<COMP>__ANNO`) and/or named component groups/blocks, so removing ANY component leaves **ZERO orphan lines**!
4. **Default Output Mode (`K-307`):** Pure `1:1 mm` AutoCAD ModelSpace 2D Views (`.DXF` + `.LSP` + `_WHITE.pdf/.png`) by default; optional `--pack-sheet` wraps views onto an ISO A1 Consultant Sheet.
5. `scale` (`SP:34`): Sections MUST be `>= 2×` larger scale than Plans/Elevations (`GAD 1:100–200`, `Rebar Elev/Plan 1:50–75`, `Rebar Sections 1:15–25`, `Details 1:10–15`).
6. `hatch_mode` (`K-300`): **GA / Concrete-Only Dimension Sections = HATCH ON** (`AR-CONC`/`ANSI31`); **ALL Rebar Views = ZERO CONCRETE HATCHING (100% OFF)**.

---

## Law 2 — 3D Concrete-to-2D Vector Extraction (`OpenCASCADE`)
1. **3D Clip BEFORE HLR** for partial views, break-outs, and enlarged details, capping cut edges with CAD break-line zigzags (`—/\—`).
2. **3-Class Edge Extraction:**
   - `BRepAlgoAPI_Section` (with `SetApproximation(True)`) -> `CONC_CUT` (closed loops verified for GA hatching).
   - `HLRBRep_Algo -> VCompound + OutLineVCompound` -> `CONC_EDGE`.
   - `HLRBRep_Algo -> HCompound + OutLineHCompound` -> `CONC_HIDDEN` (suppressed in Rebar Sections except critical hidden steps/flares).
   - **Omit `Rg1LineVCompound`** (smooth tangent edges) to keep circular columns & stadium piers clean.
3. **Zero Loose `LINE`s:** Deduplicate coincident edges (`tol = 1.0 mm`), drop slivers (`< 1.5 mm`), emit ONLY native `LWPOLYLINE` / `ARC` / `CIRCLE` in `.DXF` and `.LSP`.

---

## Law 3 — The 4-Case Mathematical 3D Rebar-to-2D Projection Matrix
Let `n` = unit view normal, `b` = unit bar segment direction, `a` = unit array distribution direction:
- **CASE A (`|b·n| >= 0.70` — Piercing Bars):** **SHOW ALL DOTS FULLY VISIBLE (`K-300B`)!** Exact 3D segment-plane intersection `(u, v)` -> filled `rebar_dot` strictly tangential to enclosing stirrup/mat line. **NEVER use 2-line range-arrow shortcut!**
- **CASE B (`|b·n| < 0.30` AND `|a·n| < 0.30` — In-Plane Bar + In-Plane Array):** **SP:34 Two-Line Method (`K-280 / K-300A`)!** Draw ONLY **1 Representative Bar** (thick clean `LWPOLYLINE`) + **Thin Distribution Arrow Line with Perpendicular Limit Ticks `|<———●———>|`** + **Exact Crossing Dot `●`** + **Outside Callout via narrow-arrow leader**. Chain multi-zone arrays end-to-end.
- **CASE C (`|b·n| < 0.30` AND `|a·n| >= 0.70` — In-Plane Bar + Normal-to-Sheet Array):** **Single Superimposed Profile + Single Label (`K-280 Rule 4`)!** Draw ONLY 1 clean thick `LWPOLYLINE` (nearest to cut plane within `cut_depth`) + NO range arrow line; call out full count & spacing in one label.
- **CASE D (Identical Stacked / Curtailed / Multi-Mat Disambiguation):** Mark curtailed/identical bars with **`45°` slash tick** or **`135°` end bend kick**; split Slab/Footing/Pile Cap Top & Bottom mats into separate plans.
- **CASE E (PSC Tendons — `ISO 3766`):** Extra-thick long-chain double-dashed `PHANTOM2` (`— · · —`) numbered `C1..Cn` + anchor cones + 3D-sampled `(X, Y, Z)` cable ordinate table.
- **CASE F (Skew `> 5°` & Curved — `ISO 128-3 / ACI 315`):** Provide (1) Developed Elevation along centerline `X`, (2) Normal Cross-Section perpendicular to girders, and (3) Auxiliary Skew Section parallel to support skew line (+ acute-corner torsional hairpins).
- **CASE G (Helical Spirals):** Concentric circle in Plan/Section; true projected wave or zone zig-zag + `|<---●--->|` pitch range arrow in Elevation.

---

## Law 4 — Monochrome White-Plot Lineweight Hierarchy (`ISO 3766 + K-285`)
- **`$LWDISPLAY = 0`**, **ZERO `ACI 2` (yellow)**, **ZERO neon colors**.
- **Rebar Views:** `REBAR_MAIN = 0.35 mm` > `REBAR_STIR/SEC = 0.28 mm` (constant thickness, never bloated by `dia`) > `CONC_CUT = 0.18–0.22 mm` > `CONC_EDGE = 0.15 mm` > `DIM/LEADER/RANGE_ARROW = 0.13 mm`; `CONC_HATCH = FORBIDDEN (0)`.
- **GA / Concrete-Only Views:** `CONC_CUT = 0.40 mm` > `CONC_EDGE = 0.20 mm` > `CONC_HIDDEN = 0.15 mm` > `DIM/LEADER = 0.13 mm` > `CONC_HATCH = 0.09 mm`.
- **PSC Tendons:** `PT_CABLE = 0.40 mm` (`PHANTOM2`).

---

## Law 5 — 4-Zone Zero-Crossing Annotation Corridors (Paper-mm Standardized)
- **Zone 0 (Inside Concrete):** Concrete outlines, rebar lines/dots, centerlines, and crossing dot `●` ONLY — ZERO crammed text!
- **Zone 1 (`+5..15 mm` paper outside concrete):** Circular BBS Mark Bubbles (`○`) + callout text, auto-spaced by 1D collision packer (`min pitch >= 5.5 mm` paper), leaders landing directly on exact bar legs/crossing dots.
- **Zone 2 (`+16..34 mm` paper outside concrete):** Live associative `1:1 mm` `DIMENSION` chains (`<>`, inner sub-chain closing to outer overall total), zero extension lines slicing through Zone 1 bubbles.
- **Zone 3 (`+36..48 mm` paper):** Oval Grid Bubbles (`A1`, `P1`, `A2`), bold Section-Cut Arrows (`A-A`, `B-B`), and View Title + Scale Bar.

---

## Law 6 — Symbol Discipline & 3-Way Parity (`3D ↔ 2D ↔ BBS`)
- Circular Bubble (`○`) = **ONLY scheduled BBS / Steel Piece Marks**. Non-scheduled features use dimensions/plain leaders. Grid lines use Oval Bubbles.
- **100% 3-Way Parity:** `3D Model Bars ↔ 2D View Callouts ↔ IS:2502 Vector BBS ↔ 3D Concrete BOQ`.

---

## Law 7 — Per-Component 3D-to-2D Standard View Matrix (`3D-CMP-01..08`)
- **`3D-CMP-01` (RCC T-Beam + Deck + Diaph + NJ Barrier):** Mid `Sec A-A (1:30)`, Enlarged NJ+Girder `Detail X (1:14)`, End-Block `Sec B-B (1:14)`, Girder Rebar Elev (`1:50` SP:34), Split Deck Top/Bot Plans (`1:50`), Diaphragm Elev/Sec (`1:25`).
- **`3D-CMP-02` (PSC I-Girder + PT Cables + End-Block + Deck):** Cable Elev (`1:50`), Rebar Elev (`1:50` SP:34), End-Block Bursting & Spiral View (`1:15`), Mid/Quarter/End Secs (`1:20`), Cable `(X,Y,Z)` Table.
- **`3D-CMP-03` (Composite Steel Plate Girder + RCC Deck):** Steel Elev w/ Stiffeners/Splices (`1:50`), Framing Plan (`1:50`), X-Sec (`1:25`), Splice Detail (`1:10`), Shear Stud + Deck Rebar Sec (`1:20`).
- **`3D-CMP-04` (RCC Box Culvert `1–4` Cell / Solid Slab):** Barrel X-Sec w/ Haunches (`1:25`), Long. Sec (`1:50`), Split Top/Bot Plans (`1:50`), Haunch Corner Detail (`1:10`).
- **`3D-CMP-05` (Pier Circular/Stadium + Tapered Cap + Pedestals):** Front & Side Elev (`1:40` SP:34), Shaft Plan (`1:20`), Cap Plan & Cantilever Sec (`1:25`), Pedestal Serpentine Mesh Detail (`1:10`).
- **`3D-CMP-06` (Wall/Counterfort Abutment + Return Walls + Approach):** Long. Sec (`1:35`), Rear Elev (`1:50`), Plan (`1:40`), Dirt-Wall/Corbel Detail (`1:15`).
- **`3D-CMP-07` (Open Raft OR `NxM` Bored Piles + Pile Cap):** Split Bot/Top Mat Plan (`1:40`), Long/Trans Cut Secs (`1:30`), Pile Elev & Helix Plan (`1:20`), Inward-Hook Pile-Cap Detail (`1:15`, `75mm` cover).
- **`3D-CMP-08` (Full 3D Bridge Assembly GAD):** HLR Long. Elev w/ Hydraulics (`1:100–200`), 2-Pass X-Ray Framing & Foundation Plan (`1:100–200`), 3D-Sliced `Sec 1-1` w/ Background Pier (`1:50`), Auxiliary Skew View (if `skew > 5°`).

---

## Law 8 — Mandatory 4-Gate Automated QA Pipeline
1. **3D Gate:** `protrusions == 0`, `clashes == 0`, `IRC:112 deficit == 0`, `min_cover >= cover_spec`.
2. **2D CAD Gate:** `dxf_errors == 0`, `loose_lines == 0`, `aci2 == 0`, `$LWDISPLAY == 0`, balanced `.lsp`.
3. **2D Layout & 3-Way Parity Gate:** Zero text/bubble bbox collisions + `100%` `3D ↔ 2D ↔ BBS ↔ BOQ` parity.
4. **Visual Gate:** `300–350 DPI` `_WHITE.png` + high-res junction crop Vision audit before delivery.
