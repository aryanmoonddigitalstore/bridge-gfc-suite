# Rebar View-Visibility Intelligence Matrix (`K-308`)
**The 3-Tier Structural Rebar Visibility Law for `bridge-gfc-suite v4.0` (3D-to-2D Engine)**

> **Core Engineering Principle (Kapil Sir — `K-308`, 2026-12-16):**
> *"Showing rebar in a 2D bridge drawing is NEVER decided by 3D cut-plane geometry alone — it is decided by **Construction-Pour & Structural-Role Intelligence** (`IStructE Standard Method of Detailing`, `SP:34`, `ACI 315`, `IRC:112 / IRC:78`, `MoRTH`)."*

---

## 1. The 3-Tier Rebar Visibility Law (Applied Mathematically to EVERY 2D View)

| Tier | Classification | 2D Graphics Rule | Annotation & BBS Rule |
|---|---|---|---|
| **TIER 1** | **`PRIMARY_OWNED`** *(Subject of this view)* | **Bold High-Contrast Pen** (`0.35 / 0.30 mm`); full Law-3 4-Case Projection (ALL Dots / SP:34 `|<---●--->|` / Crisp Profile / `45°` Slashes). | **Circular BBS Mark Bubble (`○`)** + Scheduled in this view's `IS:2502` BBS. |
| **TIER 2** | **`INTERFACE_ANCHORAGE`** *(Construction-joint starters / crossing bars at a junction)* | **Subordinate Muted Reference Pen** (`0.15 mm` light slate/dashed) — visually recedes behind Tier 1 so steel-fixer sees joint clearance without confusion. | **Plain Text Reference Note ONLY** (e.g., `DECK MATS (REF. DECK DRG)`, `PL1 PILE STARTERS 90° INWARD`). **NEVER circular BBS bubble & NEVER double-counted in BBS!** |
| **TIER 3** | **`SUPPRESSED_OTHER_SCOPE`** *(Other components or opposite mat faces)* | **100% HIDDEN (`0` rebar lines, `0` dots, `0` callouts!)** — Concrete outlines of neighboring parts stay visible (`CONC_CUT` / `CONC_HIDDEN` dashed) purely as geometric context. | **100% OMITTED** from this view and its BBS. |

---

## 2. Master Per-View Rebar Visibility Matrix (All 24 Standard Indian Bridge Views)

| # | `view_role` ID | Concrete Shown (Context) | **TIER 1: `PRIMARY_OWNED`** (Bold + BBS Bubble) | **TIER 2: `INTERFACE_ANCHORAGE`** (Muted Ref Note, No BBS) | **TIER 3: `SUPPRESSED`** (0 Rebar Drawn!) |
|---|---|---|---|---|---|
| 1 | `GAD_CONCRETE_ONLY` | Full Bridge Solids (HATCH ON) | *(NONE — 0 Rebar!)* | *(NONE)* | **ALL Rebars (100%)** |
| 2 | `SUPER_ASSEMBLY_XSEC` | All Girders + Deck + Barriers + WC (dashed) | `GIRDER` + `DECK` + `BARRIER` *(Assembly coordination cut!)* | *(None)* | `DIAPHRAGM` (unless cut at diaph), Substructure |
| 3 | `GIRDER_ELEV` | Target Girder + Deck Soffit + End/Mid Diaphragms | **`GIRDER` ONLY** (`G1, G1A, G2, G3, S1, S2, S2B`) | *(None — keeps girder elevation razor clean!)* | **`DECK` (`D1..D5`)**, **`DIAPHRAGM` (`CG1..CG4`)**, **`BARRIER`** |
| 4 | `GIRDER_XSEC_MID` | Target Girder + Local Deck Strip | **`GIRDER` ONLY** (`G1, G1A, G2, G3, S2, S2B`) | `DECK` (`D1..D4` local slab bars above girder — muted ref!) | `BARRIER`, `DIAPHRAGM`, other girders |
| 5 | `GIRDER_XSEC_END` | Target End-Block + Local Deck Strip | **`GIRDER` ONLY** (`G1, G2, G3, S1` — `G1A` auto-absent!) | `DECK` (`D1..D4` local slab bars — muted ref!) | `BARRIER`, `DIAPHRAGM`, `G1A` |
| 6 | `DECK_TOP_PLAN` | Deck Slab + NJ Barrier Seats (`Z-Cut UP`) | **`DECK:TOP_MAT` ONLY** (`D3` Top Trans, `D4` Top Long, `D5` Edge U) | `BARRIER` (`CB1` starter dots at edges — muted ref!) | **`DECK:BOT_MAT` (`D1, D2`)**, **`GIRDER`**, **`DIAPHRAGM`** |
| 7 | `DECK_BOT_PLAN` | Deck Slab + Hidden Dashed Girders & Diaphragms (`Z-Cut DOWN`) | **`DECK:BOT_MAT` ONLY** (`D1` Bot Trans, `D2` Bot Long) | *(None — girders/diaph shown as dashed concrete ONLY!)* | **`DECK:TOP_MAT` (`D3, D4`)**, **`GIRDER` (`G2, S1, S2`)**, **`DIAPHRAGM`**, **`BARRIER`** |
| 8 | `DECK_XSEC` | Full Width Cambered Deck + Girder Haunches + Barriers | **`DECK` ONLY** (`D1, D2, D3, D4, D5`) | `GIRDER` (`S2` stirrup top leg into deck) + `BARRIER` (`CB1` foot anchors) | Lower girder web/bulb (`G1, G1A, G3, S2B`), `CB2` upper barrier |
| 9 | `BARRIER_DETAIL` | Enlarged `1:10` NJ Barrier + Cantilever Tip | **`BARRIER` ONLY** (`CB1` Cover-Offset Loop, `CB2` Long) | **`DECK` (`D1..D5` cantilever bars — muted ref proving anchor clearance!)** | `GIRDER`, `DIAPHRAGM` |
| 10 | `DIAPHRAGM_ELEV` | Diaphragm + Girder Web Sections + Deck Soffit | **`DIAPHRAGM` ONLY** (`CG1, CG2, CG3, CG4`, cond. `JM` Jacking Mesh) | `GIRDER` (`G1, G1A` dots at bottom bulb — muted ref proving clearance!) | `DECK`, `BARRIER`, `G3`, `S2` |
| 11 | `DIAPHRAGM_XSEC` | Diaphragm Slice + Local Deck Soffit | **`DIAPHRAGM` ONLY** (`CG1, CG2, CG3, CG4`) | *(None)* | `GIRDER`, `DECK`, `BARRIER` |
| 12 | `PSC_CABLE_ELEV` | PSC Girder + End-Block + Anchor Cones | **`PT_TENDONS` (`C1..Cn`)** + `END_SPIRALS` (`SP20`) | *(None — keeps cable geometry 100% uncluttered!)* | Untensioned `P1..P4` rebar, `DECK`, `DIAPHRAGM` |
| 13 | `PSC_REBAR_ELEV` | PSC Girder + End-Block (dashed cable envelope) | **`GIRDER` Untensioned Rebar** (`P1, P2, P3, P4`, end mesh `M1`) | `PT_TENDONS` (dashed reference centerlines only!) | `DECK`, `DIAPHRAGM`, `BARRIER` |
| 14 | `PSC_ENDBLOCK_DETAIL` | Enlarged `1:15` End-Block + Trumpets | **`END_BLOCK`** (`SP20` Spirals, Splitting `U/L-Bars`, End Stirrups) | `PT_TENDONS` (ducts/trumpets ref!) | Mid-span bars, `DECK` |
| 15 | `STEEL_GIRDER_ELEV` | Steel Web/Flanges/Stiffeners/Splices/Studs | **Structural Steel Pieces + Bolts + Shear Studs** | *(None)* | Composite `DECK` rebar (separate Deck Rebar view!) |
| 16 | `BOX_BARREL_XSEC` | Multi-Cell Box + `45°` Haunches + `150mm` PCC | **`BOX_BARREL`** (`B1` Inner, `B2` Outer, `B3` Int Wall, `B4` Long Dots, `B5` Haunch) | *(None)* | Wing/Return walls, Approach slab |
| 17 | `PIER_CAP_ELEV` | Tapered Pier Cap + Top of Shaft + Pedestals | **`PIER_CAP`** (`PC1` Top, `PC2` Sloped Bot, `PC3` Stirrups, `PC4` Side) | **`PIER_SHAFT` (`PS1` vertical starters entering cap `Ld`!)** + `PEDESTAL` starters | Lower pier shaft ties, Footing/Piles, Superstructure |
| 18 | `PIER_SHAFT_ELEV` | Pier Columns/Wall + Cap Soffit + Footing Top | **`PIER_SHAFT`** (`PS1` Verticals, `PS2` Confining Hoops/Spirals, Lap Zone) | `FOUNDATION` starter dowels at base + `PIER_CAP` soffit line | `PIER_CAP` bars, Footing mats |
| 19 | `PIER_SHAFT_PLAN` | Horizontal Cut through Pier Shaft (`1:20`) | **`PIER_SHAFT`** (`PS1` ALL Vertical Dots + `PS2` Closed Hoop/Spiral + Links) | *(None)* | `PIER_CAP`, `FOUNDATION` |
| 20 | `PEDESTAL_DETAIL` | Enlarged `1:10` Bearing Pedestal + Cap Top | **`PEDESTAL`** (`BP1` 4-Layer Serpentine Mesh + Vert Starters) | `PIER_CAP` top mat bars (muted ref!) | Bearing, Girder, Pier Shaft |
| 21 | `ABUTMENT_XSEC` | Stem + Cap + Dirt Wall + `300×300` Corbel + Footing Top | **`ABUTMENT`** (`A1` Earth Face, `A2` Front Face, `A3` Horiz Dots, `DW1` Dirt Wall, `C1` Corbel) | **`FOUNDATION` (`F-starters` into stem)** + `APPROACH` dowel bar | `RETURN_WALL` main mats (separate view!), Footing bottom mat |
| 22 | `PILE_CAP_BOT_PLAN` | Pile Cap + Dashed Pile Circles (`Z-Cut DOWN`) | **`PILE_CAP:BOT_MAT`** (Banded Bottom X/Y Mats over pile lines!) | `PILES` (`PL1` pile head circle positions — muted ref!) | **`PILE_CAP:TOP_MAT`**, `PIER_SHAFT`, `PIER_CAP` |
| 23 | `PILE_CAP_XSEC` | Pile Cap + Upper Pile Stubs + `150mm` PCC | **`PILE_CAP`** (Bot/Top Mats, Side Face, Shear Links) | **`PILES` (`PL1` bent `90°` INWARD hooks anchored in cap!)** + `PIER_SHAFT` starters | Deep pile shaft below break wave, Pier Cap |
| 24 | `PILE_XSEC_AND_ELEV` | Bored Pile Shaft + `150mm` Cap Embedment | **`PILES`** (`PL1` Verticals + `PL2` Helical Spiral + Master Stiffener Rings) | `PILE_CAP` bottom mat line (ref only!) | `PILE_CAP` full mats, Pier |

---

## 3. Hard Non-Negotiable Rules Enforced by `core_3d/rebar_visibility_rules.py`
1. **Zero Cross-Component Rebar Leakage:** A `GIRDER_ELEV` MUST NEVER display `DECK` or `DIAPHRAGM` rebar callouts; a `DECK_BOT_PLAN` MUST NEVER display `GIRDER` `G2`/`S1`/`S2` bars!
2. **Zero Opposite-Mat Leakage:** A `DECK_TOP_PLAN` or `PILE_CAP_TOP_PLAN` MUST NEVER display Bottom-Mat bars, and vice versa — enforced BOTH by `K-307` Cut-Plane Depth AND by `rebar_visibility_rules.py` (`sub_tag` check)!
3. **Zero BBS Double-Counting on Tier-2 Interface Bars:** Tier-2 (`INTERFACE_ANCHORAGE`) bars provide essential joint-clearance visibility on enlarged details (`BARRIER_DETAIL`, `GIRDER_XSEC`, `PIER_CAP_ELEV`, `PILE_CAP_XSEC`), ALWAYS rendered in muted reference style with plain `"REF."` notes — NEVER circular BBS mark bubbles and NEVER counted twice in total steel weight!
4. **Full Concrete Context Preserved:** Suppressing a neighboring component's *rebars* (Tier 3) does **NOT** hide its *concrete outline* — dashed girders below a deck slab or diaphragm outlines on a girder elevation stay visible so the site engineer immediately sees every support, haunch, and joint!
