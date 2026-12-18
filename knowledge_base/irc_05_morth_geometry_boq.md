# IRC:5-2015 Geometric Design, Hydraulic Clearances, Preliminary Sizing & MoRTH BOQ Structure

**Code Reference:** IRC:5-2015, IRC:78-2014, IRC:SP:102-2014, MoRTH Specifications for Road & Bridge Works (5th Rev)

## 1. Carriageway Widths, Crash Barriers, Footpaths & Crossfall (IRC:5-2015)
- **Clear Carriageway Width (`CW`):**
  - 1-Lane: `4.25 m` (Minor / Rural Road)
  - 2-Lane Highway: `7.50 m` (Standard NH / SH; `+ 2 x 0.50 m` IRC:5 Crash Barriers = `8.50 m` overall deck without footpaths)
  - 3-Lane: `10.50 m` (`+ 1.00 m` barriers = `11.50 m` overall)
  - 4-Lane Single Deck: `15.00 m` (`16.00 m` without median/footpath)
- **Transverse Order With Footpaths (IRC:5):** Outer `500 mm` RCC/Steel 3-Rail Pedestrian Railing -> `1500 mm` Raised Footpath (with utility ducts & inward cross-slope) -> Inner `500 mm` M40 New Jersey Crash Barrier -> Carriageway. (`1 FP = LEFT (-W/2)`, `2 FP = BOTH SIDES`, `0 FP = NONE`).
- **Cross Slope / Camber:** **`2.5%`** bidirectional (`two_way`) or unidirectional (`one_way_left` / `one_way_right`) transverse slope on carriageway.
- **Wearing Coat:** **`65 mm`** composite wearing coat (`25 mm Mastic Asphalt + 40 mm Bituminous Concrete`, or `15 mm Mastic + 2 x 25 mm AC`, `gamma = 22 kN/m^3`) over `4.5 mm` waterproofing membrane.

## 2. Vertical Clearance Above Affluxed HFL (IRC:5-2015 Cl. 106.8.2)

| Design Discharge `Q` (m^3/s) | Min Vertical Clearance (mm) | Bridge Category |
|---|---|---|
| Up to `0.3` | `150` | Culverts / minor drains |
| `> 0.3` to `3.0` | `450` | Minor culverts |
| `> 3.0` to `30.0` | `600` | Small streams |
| `> 30.0` to `300.0` | `900` | Minor / Medium bridges |
| `> 300.0` to `3000.0` | `1200` | Major bridges |
| Above `3000.0` | `1500` | Major rivers (verify navigational clearance if IWAI) |

## 3. Preliminary Economical Span-to-Depth (`L/D`) Matrix (All 12 Bridge Systems)
1. **`slab` — RCC Solid / Voided Slab:** `4 – 12 m` (`L/D ~ 14 – 18`), M30–M35, skew `<= 45 deg`.
2. **`boxb` — Cast-in-Situ Multi-Cell RCC Box Culvert:** `2 – 12 m` per cell (`L/D ~ 10 – 12`), `300x300` haunches, zero bearings.
3. **`tbeam` — RCC T-Beam & Slab:** `10 – 25 m` (`L/D ~ 11 – 14`), M35–M40, skew `<= 30 deg`.
4. **`splate` — Composite Steel Plate Girder:** `20 – 45 m` (`L/D ~ 15 – 20`), E350/Fe410WB + M35–M40 deck.
5. **`psci` — Precast PSC I-Girder Composite:** `20 – 45 m` (`L/D ~ 16 – 19`), M45–M50 + 1860 MPa LRPC strands.
6. **`sbox` — Composite Steel Box / Tub Girder:** `35 – 80 m` (`L/D ~ 20 – 25`), high torsional stiffness.
7. **`box` — Prestressed Concrete Box Girder:** `35 – 120 m` (`L/D ~ 18 – 22` constant, `16 – 35` haunched).
8. **`truss` — Open-Web Steel Truss (Warren/Pratt):** `45 – 120 m` (`L/D ~ 7 – 10`), HSFG Class 10.9 gussets.
9. **`arch` — Bowstring / Tied-Arch Bridge:** `50 – 150 m` (`rise f ~ L/5 to L/6`).
10. **`extra` — Extradosed Cable-Supported Bridge:** `100 – 200 m` (`L/D ~ 30 – 40`, pylon `H_p ~ L/8 to L/12`).
11. **`cs` — Cable-Stayed Bridge:** `150 – 500 m` (`L/D ~ 60 – 100`, pylon `H_p ~ L/4.5 to L/5.5`).
12. **`susp` — Suspension Bridge:** `> 300 m` (`sag f ~ L/9 to L/11`).

## 4. Foundation & Approach Retaining Selection (IRC:78-2014 & IRC:SP:102-2014)
- **Open Footing (`open`):** Hard stratum/rock (`SBC >= 250 kPa`) within `3.0 m` below max scour RL (`>= 2.0 m` grip in erodible soil; `>= 0.6 m` socket in sound rock).
- **Raft Foundation (`raft`):** Box culverts or wide spill-through abutments on moderate soil (`SBC 120–250 kPa`) with low scour.
- **Bored Cast-in-Situ Piles (`pile`):** Deep alluvium or high scour; `3.0D` c/c pitch in soil (`2.5D` in rock), `>= 150 mm` clear pile cap overhang beyond pile face (`edge c/c = 0.5D + 150 mm`), `tc >= 1.5D`, `75 mm` pile head embedment & cover, `150 mm` M15 PCC.
- **Well Caisson (`well`):** Major alluvial rivers (`d_sm > 10 m`, boulder strata); min grip `>= 1/3` max scour depth (IRC:78 Cl. 705.2).
- **Approach Retaining System:** `H <= 2.5 m` compacted `1V:1.5H..2H` embankment; `2.5 < H <= 5.5 m` RCC Cantilever Retaining Wall; `H > 5.5 m` Reinforced Earth (RE) Wall per IRC:SP:102-2014.

## 5. Expansion Joints & Master-BBS-Reconciled BOQ Rules
- **Movement `<= 50 mm`:** Single Strip-Seal Elastomeric Joint (`40–60 mm` gap at dirt wall / expansion pier).
- **Movement `80 – 320 mm`:** Modular Multi-Gap Strip-Seal or Finger-Plate Joint (IRC:SP:69).
- **100% Bidirectional BOQ Sync:** HYSD reinforcement (`MT`), Prestressing LRPC strands (`MT`), Structural Steel fabrication (`MT`), Concrete volumes (`m^3`), and Bearings (`Nos`) in the BOQ Estimate MUST match `00_MASTER_DRAWING_BBS.json` and the Design Report to `0.00%` discrepancy.
