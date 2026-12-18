# Bridge GFC Suite — Master Precautions Index (`precautions/INDEX.md`)

> **MANDATORY PRE-FLIGHT & AUTO-EVOLUTION RULE (`v2.3`):**
> Before generating ANY 2D bridge drawing (`.dxf` / `.lsp`), the skill **MUST**:
> 1. Read `GLOBAL_CAD_AND_DIMENSION_PRECAUTIONS.md`.
> 2. Read the **View-Type Precaution File** for the view being drawn (e.g. `VIEW_GAD_ELEVATION.md`).
> 3. Read the **Bridge-Type Precaution File(s)** matching the project's span type(s) (e.g. `BRIDGE_PSCI_GIRDER.md`, `BRIDGE_TBEAM_AND_RCC_SLAB.md`, `BRIDGE_STEEL_PLATE_AND_COMPOSITE.md`).
> 4. After EVERY PNG/Sub-Crop Vision Audit OR real AutoCAD inspection, whenever ANY new visual, geometric, code, or CAD defect is spotted, **immediately record it** via:
>    `python scripts/skill_evolver.py add-precaution --file <TARGET_FILE.md> --code-prefix P-AUTO --title "..." --problem "..." --prevention "..."`
>    so the skill **automatically upgrades itself** and NEVER repeats that mistake!

---

## 1. Universal CAD, Dimension, CTB & 3D↔2D Parity Precautions (ALWAYS READ)

| File | Scope | Key Guardrails |
|---|---|---|
| [GLOBAL_CAD_AND_DIMENSION_PRECAUTIONS.md](GLOBAL_CAD_AND_DIMENSION_PRECAUTIONS.md) | All DXF/LSP drawings | True `1:1 mm` Model Space, live `<>` associative dims (`DIMSCALE=sc`, `DIMLFAC=1.0`, `DIMTMOVE=2`), Native `LWPOLYLINE`+`DIMENSION`+`LEADER` only, Scheduled-only circular bubbles, 350 DPI 8x Sub-Crop Vision Gate, Crisp Dark/White SHX `ax.patches` CTB, Scale-aware BBox, `<= 12.0 m` stock bar laps, `0` leaks |

---

## 2. View-Type Precaution Files (Read Matching View Before Drawing)

| View Type | Precaution File | Covers |
|---|---|---|
| **GAD Longitudinal Elevation & Split Plan** | [VIEW_GAD_ELEVATION.md](VIEW_GAD_ELEVATION.md) | `40–60 mm` Expansion Joint, Per-Support River Bed & 3D Scour Envelope, Concentric Abutment `e=0` + Corbel + Approach Slab, Pier Shaft strictly below Cap, Per-Support Pile Toes, Complete Split Plan, Zero Default Stone Pitching |
| **Superstructure Cross-Section & Girder/Deck Rebar** | [VIEW_SUPERSTRUCTURE_XSEC.md](VIEW_SUPERSTRUCTURE_XSEC.md) | Exact bulb/splay/haunch/wearing coat/NJ barrier, `135°` closed stirrup hooks, Multi-layer `G1/G1A/G2` dots without stirrup-leg clash, True `4L` web stirrups + `G5` bulb link, `XG4` deep cross-girder skin bars, `(A-100)x(B-100)` serpentine pedestal mesh, Per-span `D3` stock-lapped bars |
| **Substructure & Foundation (Pier / Abutment / Pile Cap / Footing)** | [VIEW_SUBSTRUCTURE_AND_FOUNDATION.md](VIEW_SUBSTRUCTURE_AND_FOUNDATION.md) | IRC:78 `150 + D/2` overhang & `3.0D` pitch, **Inward** pile-head anchorage L-hooks (zero concrete protrusion!), Distinct `PF/AF` & `PP/AP` marks, Separate `PF3/PF4` 2-way top mat & `shape="67"` circular spirals, 6-leg pier cap `Section B-B`, Vertical Dirt Wall + Approach Corbel + Multi-View Abutment Suite |

---

## 3. Bridge-Type Precaution Files (Read ALL Matching Span Types Before Drawing)

| Bridge / Span Type | Precaution File | Covers |
|---|---|---|
| **PSC I-Girder (`PSCI`)** | [BRIDGE_PSCI_GIRDER.md](BRIDGE_PSCI_GIRDER.md) | 451/451 pixel-verified 5-sheet superstructure & 638/638 GAD/abutment rules, 3-zone end blocks, `280 OD x 60` spirals, `M1/m1/m2` meshes, single-source parity guards |
| **RCC T-Beam & Solid Slab (`TBEAM`, `SLAB`)** | [BRIDGE_TBEAM_AND_RCC_SLAB.md](BRIDGE_TBEAM_AND_RCC_SLAB.md) | 1,000/1,000 pixel-verified 11-DXF T-Girder rules (`1:6` web flare, `1:2.5` haunch, `01..13a` rebar + `32φ` spacer + `4x12.7mm` lifting lug, `1..11a` diaphragm, `1..15` deck & `575x575` mesh) |
| **Steel Plate / Steel Box / Composite / Truss (`SPLATE`, `SBOX`, `TRUSS`)** | [BRIDGE_STEEL_PLATE_AND_COMPOSITE.md](BRIDGE_STEEL_PLATE_AND_COMPOSITE.md) | 1,272/1,272 pixel-verified 15-DXF Composite Steel & Pile/Abutment/Pier rules (`STEEL_MAIN` ACI 140, stepped pier pedestals `ΔH=|D2-D1|`, bolted end jacking cross-girders `CL JACK@700`, 30-bar wall abutment, 6-leg tapered pier cap) |
| **Mixed Multi-Span & Box Culvert / Box Girder (`MIXED`, `BOX`, `BOXB`)** | [BRIDGE_MIXED_MULTISPAN_AND_SPECIAL.md](BRIDGE_MIXED_MULTISPAN_AND_SPECIAL.md) | Stepped transition pier cap / differential pedestals with dual bearing seats, dissimilar depth clearance, box culvert `300x300` corner haunches & earth cushion |

---

## 4. Auto-Upgrade Log (Managed Automatically by `scripts/skill_evolver.py`)
- `2026-12-15`: Initialized complete `precautions/` architecture from real AutoCAD & Vision audits (`1:1 mm` Model Space, live `<>` dims, `40–50 mm` expansion joint, 3D↔2D shape parity, `150 + D/2` pile cap overhang verification).
- `2026-12-15`: Added `451/451` PSC Superstructure (`P-PSCI-05`), `638/638` GAD/Abutment, `1,000/1,000` RCC T-Girder (`P-TBEAM-03`), and `1,272/1,272` Composite Steel (`P-STEEL-03`) pixel-verified precautions (`3,361` reference sub-crops).
- `2026-12-15`: Consolidated duplicate `BRIDGE_TBEAM.md` / `BRIDGE_STEEL_COMPOSITE.md` into canonical bridge precaution files and added `P-GLOB-14`, `P-GAD-05`, `P-SUP-04`, `P-SUB-04`, `P-SUB-05` from 324-image 8-sheet GFC 350-DPI 8x sub-crop audit (`v2.3`).
- `2026-12-16`: Added `P-GLB-01` to `GLOBAL_CAD_AND_DIMENSION_PRECAUTIONS.md` — Template-Pack-First Stop-and-Ask Gate & 3-Span Stress Test (K-304)
- `2026-12-16`: Added `P-GLB-02` to `GLOBAL_CAD_AND_DIMENSION_PRECAUTIONS.md` — Single Continuous LWPOLYLINE 135-deg Seismic Stirrup (Zero Detached Crossing Hook Segments)
