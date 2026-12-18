# Draftsman Component Drafting SOP Index (`bridge-gfc-suite` v3.0 — `K-305`)

> **Core Architecture:** Instead of copying rigid fixed-span templates, `bridge-gfc-suite v3.0` drafts every bridge **component-by-component** exactly like a Senior Bridge Draftsman:
> 1. Every dimension & steel requirement comes from handover/user variables (`spec`).
> 2. `rebar_area_engine.py` auto-sizes bars/stirrups/spacing against `IRC:112-2020 / IS:1786 / IRC:78` with **`0 DEFICIT`**.
> 3. Only active components & active bars are drawn (optional elements skipped completely when OFF — zero dead rows in BBS!).
> 4. Every sheet outputs synchronized **`1:1 mm` `.DXF` + editable `.LSP` + `300/350 DPI` `_WHITE.pdf/.png`** with **1 single continuous `LWPOLYLINE` per `135°` stirrup (`P-GLB-02`)**, dual-mode **`K-300A/B`** detailing, and **`100%` bidirectional BBS parity**.
> 5. Unbuilt exotic components (`CMP-12..15`) trigger the mandatory **Missing-Component Stop-and-Ask Gate (`K-304` + `K-305`)**.

---

## Active Component SOPs (`CMP-01` .. `CMP-11`)

| Component ID | SOP Document | Python Builder Module | Bridge Types | Key Flexibility & Toggles |
|---|---|---|---|---|
| **CMP-01** | [01_GAD_BRIDGE_DRAFTSMAN_SOP.md](01_GAD_BRIDGE_DRAFTSMAN_SOP.md) | `draftsman_components/cmp_01_gad_bridge.py` | `SLAB, BOXB, TBEAM, PSCI, SPLATE` | `1..12` random spans, `open_raft / bored_pile`, `show_stone_pitching` ON/OFF, skew |
| **CMP-02** | [02_RCC_T_GIRDER_DRAFTSMAN_SOP.md](02_RCC_T_GIRDER_DRAFTSMAN_SOP.md) | `draftsman_components/cmp_02_rcc_t_girder.py` | `TBEAM` | `10..30m` span, conditional curtailment `B1A`, conditional skin `B3`, `2L/4L` stirrups, conditional lugs `L1` |
| **CMP-03** | [03_RCC_SOLID_SLAB_DRAFTSMAN_SOP.md](03_RCC_SOLID_SLAB_DRAFTSMAN_SOP.md) | `draftsman_components/cmp_03_rcc_solid_slab.py` | `SLAB` | `4..15m` span, bottom/top/dist mats (`S1..S4`), edge beams, conditional shear links |
| **CMP-04** | [04_RCC_BOX_CULVERT_DRAFTSMAN_SOP.md](04_RCC_BOX_CULVERT_DRAFTSMAN_SOP.md) | `draftsman_components/cmp_04_rcc_box_culvert.py` | `BOXB` | `1..4` cells, `2..10m` vent, `45°` corner haunches, outer/inner closed frames, conditional cut-off walls |
| **CMP-05** | [05_PSC_I_GIRDER_DRAFTSMAN_SOP.md](05_PSC_I_GIRDER_DRAFTSMAN_SOP.md) | `draftsman_components/cmp_05_psc_i_girder.py` | `PSCI` | `22..52m` span, `3..6` parabolic PT cables + ordinate table, `SP20` spirals, `Ast/Asv` untensioned rebar |
| **CMP-06** | [06_DECK_SLAB_AND_CRASH_BARRIER_DRAFTSMAN_SOP.md](06_DECK_SLAB_AND_CRASH_BARRIER_DRAFTSMAN_SOP.md) | `draftsman_components/cmp_06_deck_and_barrier.py` | `TBEAM, PSCI, SPLATE` | `7.5..22m` width, `2.5%` camber, `Ast` trans/long mats, conditional inward-normal M40 NJ crash barrier |
| **CMP-07** | [07_CROSS_GIRDER_DIAPHRAGM_DRAFTSMAN_SOP.md](07_CROSS_GIRDER_DIAPHRAGM_DRAFTSMAN_SOP.md) | `draftsman_components/cmp_07_cross_girder_diaphragm.py` | `TBEAM, PSCI` | `3..6` girders, `diaphragm_role='end_jacking' | 'intermediate'`, conditional serpentine `JM` jacking mesh |
| **CMP-08** | [08_PIER_AND_CAP_DRAFTSMAN_SOP.md](08_PIER_AND_CAP_DRAFTSMAN_SOP.md) | `draftsman_components/cmp_08_pier_and_cap.py` | `SLAB, TBEAM, PSCI, SPLATE` | `pier_style='wall_stadium' | 'circular_columns'` (`1..4` cols), tapered cap, conditional stoppers `ST1` |
| **CMP-09** | [09_ABUTMENT_AND_RETURN_WALL_DRAFTSMAN_SOP.md](09_ABUTMENT_AND_RETURN_WALL_DRAFTSMAN_SOP.md) | `draftsman_components/cmp_09_abutment_and_return_wall.py` | `SLAB, TBEAM, PSCI, SPLATE` | `3..12m` stem height, earth/front face `Ast`, dirt wall, `300x300` corbel, conditional return walls `RW1` & stoppers `ST1` |
| **CMP-10** | [10_FOUNDATION_OPEN_OR_PILE_DRAFTSMAN_SOP.md](10_FOUNDATION_OPEN_OR_PILE_DRAFTSMAN_SOP.md) | `draftsman_components/cmp_10_foundation_open_or_pile.py` | `SLAB, TBEAM, PSCI, SPLATE` | `open_raft` (any `LxBxD`) OR `bored_pile` (any `NxM` grid, `Ø800..1500`, inward `90°` hooks, `1:25` Sec C-C) |
| **CMP-11** | [11_COMPOSITE_STEEL_GIRDER_DRAFTSMAN_SOP.md](11_COMPOSITE_STEEL_GIRDER_DRAFTSMAN_SOP.md) | `draftsman_components/cmp_11_composite_steel_girder.py` | `SPLATE` | `18..50m` span, welded plates, conditional HSFG field splices (`>14m`), shear studs, K-bracing, pre-camber |

## Planned Stop-and-Ask Components (`CMP-12` .. `CMP-15`)
- **CMP-12:** Well Caisson Foundation (`well_caisson`) -> **STOP & ASK USER** to create SOP before drafting!
- **CMP-13:** PSC Box Girder (`BOX`, `PSC_BOX`) -> **STOP & ASK USER** to create SOP before drafting!
- **CMP-14:** Steel Truss / Bowstring Arch / Steel Box (`TRUSS`, `ARCH`, `SBOX`) -> **STOP & ASK USER** to create SOP before drafting!
- **CMP-15:** Cable-Stayed / Extradosed / Suspension (`CS`, `EXTRA`, `SUSP`) -> **STOP & ASK USER** to create SOP before drafting!
