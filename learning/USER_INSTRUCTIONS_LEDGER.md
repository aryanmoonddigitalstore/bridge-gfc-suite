# Bridge GFC Suite (`v2.0`) — Durable User Instructions & Engineering Rules Ledger

> **Purpose:** Every permanent instruction, drafting rule, component proportion rule, bar naming standard, or report/estimate preference given by the Engineer/User is stored here so the skill NEVER repeats a mistake and permanently improves across projects.
> Managed automatically via `scripts/skill_evolver.py record-instruction`.

---

## Core Locked Engineering & CAD Standards (Pre-Loaded From Verified Bridge Production)

1. **U-001 (Zero Invented Rebar From Design App — Demand-Driven Sizing):**
   `design-line-smart-bridge-v2` outputs pure required steel cross-sectional area (`Ast_req` in `mm²` / `mm²/m`, `Asv/s` in `mm²/m`, `Ap_req` in `mm²`, Zones `Z1–Z5`). This skill deterministically selects economical Indian `IS:1786` Fe500D/Fe550D bar diameters & spacings (`10, 12, 16, 20, 25, 28, 32 mm`) so `Ast_provided >= max(Ast_req, Ast_min)` and `Asv/s_provided >= Asv/s_req` in EVERY zone, with `0.0 mm` concrete cover protrusion.

2. **U-002 (Modular Component-First Build → Sheet Composition):**
   Real bridges have hundreds of permutations (12 superstructure types × single/multi/mixed 2+ types × pier/abutment/wing/foundation variants). ALWAYS generate each required component independently using its own 100% variable-driven program (`components_lib/comp_*.py` -> standalone `1:1 mm` `.dxf` + `.lsp` + `bbs.json`), verify zero defects, and then COMBINE them onto ISO A1 / A3 Consultant Sheets (`scripts/component_sheet_composer.py`) per project requirement.

3. **U-003 (Dual Output: AutoCAD R2018 `.DXF` + OSNAP-Safe `.LSP` + Self-Describing `ai_guide.json`):**
   Every generated drawing MUST produce: (a) native AutoCAD R2018 `.dxf` (`$LWDISPLAY=0`, `ACI 7` auto-inverting concrete/text/titleblock, `ACI 150` sky-blue native associative `DIMENSION` with closed arrows `dimtsz=0.0` & upright vertical dims `dimtad=1`, `ACI 1` red main bars, `ACI 4/30` stirrups, `ACI 6` PT cables, ZERO dark TrueColor RGB!), (b) OSNAP-safe AutoLISP `.lsp` (`(setvar "OSMODE" 0)` restored on exit, native `DIMLINEAR`), and (c) self-describing `.ai_guide.json` sidecar + DXF `$CUSTOMPROPERTY` metadata so any AI can cleanly modify the DXF later.

4. **U-004 (Collision-Free Unified Global Bar Marks & Tangential Rebar Placement):**
   - Bored Piles: `PP1` (verticals), `PP2` (helical/lateral links)
   - Pile Cap / Footing: `F1`–`F7` (`F1/F2` bot mat, `F3/F4` top mat, `F5` side face, `F6` chairs/links, `F7` starter dowels)
   - Pier Shaft: `P1`–`P7` (outer/inner verticals, 3-zone ties, seismic `135°` plastic-hinge hoops at top & bottom `15%` height)
   - Pier Cap / Stepped Transition Cap: `PC1`–`PC9` (`PC1A/B` top L1, `PC2` top L2, `PC3` bot soffit, `PC4A/B` stirrups, `PC5` skin, `PC6` bearing mesh, `PC7` pedestals, `PC8/PC9` step-riser hangers & U-bars)
   - Abutment & Wings: `A1`–`A8` (earth-face main tension, front face, horiz. dist., dirt wall, cap, shear links, wing walls)
   - Superstructure Girder: `G1`–`G8` (bot main with curtailment, top hanger/hogging, web stirrups end/mid zones, side skin, end-block bursting)
   - Deck Slab & Barrier: `D1`–`D8` (transverse main, long. distribution, cantilever top, overlapping `d2`/`d4` end bars, `d8` edge hairpin, crash barrier)
   - Cross-Girder / Diaphragm: `XG1`–`XG5`
   - Every cut-bar dot MUST sit strictly tangential inside its enclosing stirrup (`r_dot = 0.35–0.45 mm` paper). Every distribution path arrow MUST have perpendicular boundary ticks `|`, filled arrowheads `<--->`, and solid representative dot `●`.

5. **U-005 (Exact `IRC:78-2014` Pile Cap & Substructure Proportions):**
   - Soil bored pile spacing = `3.0 × Dp` (`3.60 m` for `Ø1.2 m`, `3.00 m` for `Ø1.0 m`, `4.50 m` for `Ø1.5 m`; Rock = `2.5 × Dp`).
   - Clear outer pile-cap edge beyond pile outer face `>= 150 mm` -> `Cap Dim = (n - 1) × s + Dp + 2 × 150 mm`.
   - Pile cap thickness `tc >= max(1.5 × Dp, 1.0 m)`; clear cover `75 mm`; pile embedment into cap `75 mm`.
   - Abutment backfill: `600 mm` filter media, `Ø100 mm` PVC weep holes `@ 1000 mm c/c` staggered, `3500 × 300 mm` RCC approach slab on `150 mm` M15 PCC.

6. **U-006 (Slab-Like Structure & Component Dimensioning Discipline):**
   - Every slab, cap, wall, and footing view MUST display clean multi-tier outside associative native `DIMENSION` chains (Tier 1: bay/step/overhang/clear spans; Tier 2: total width/length/depth; Vertical: slab thickness, haunch, wearing coat, clear cover, RLs) with zero overlapping text and zero leaders crossing dimension lines.
   - Deck Slab camber MUST explicitly reflect `two_way` (crown), `one_way_left`, or `one_way_right` crossfall (`2.5%`).

7. **U-007 (100% Cross-Document Quantity Reconciliation & Neutral Branding):**
   Concrete (`m³`), HYSD Rebar (`MT` from `00_MASTER_DRAWING_BBS.json`), PT Strands (`MT`), Structural Steel (`MT`), and Bearings (`Nos`) MUST match 1:1 across 2D Drawings, Final Design Report (`.docx`/`.pdf`), and Detailed Estimate/BOQ (`.xlsx`/`.pdf`). Always use neutral consultancy branding (`Aaklan Infra Consultancy` or user-supplied client/consultant titleblock — NEVER leak reference names or SDO government identity).

8. **U-008 (Mandatory Pre-Delivery Visual Audit):**
   Before delivering drawings to the user, ALWAYS render BOTH AutoCAD Dark (`#212830`) and White Paper verification PNGs at high DPI and inspect them visually for zero text overlap, zero concrete-to-rebar protrusion, and 100% bar-mark parity.

9. **U-009 (Floating Sheet-Independent Component Templates & Pre-Known Variable Relations — Kapil Sir, 2026-12-15):**
   Every bridge component template (`templates/component_templates_kb.json` + `components_lib/comp_*.py`) MUST live in pure floating `1:1 mm` local coordinates (NEVER glued to a fixed paper sheet!), and MUST explicitly encode: (a) every variable & mathematical relation between variables (e.g., `cap_L = (n-1)*3.0*Dp + Dp + 2*150`, `L_eff = L_c2c - 2*e_brg`, `st_w = bw - 2*cov`, `cut_length = concrete_dim - 2*cov + IS2502_hooks`), (b) every individual rebar's exact `IS:2502` shape code, bend radius, hook, tangential cut-dot position, and distribution range arrow `|<---●--->|`, and (c) multi-tier associative outside dimensions & callout labels — so any permutation of bridge components can be generated independently first and combined onto ISO A1/A3 sheets dynamically per project requirement.

10. **U-010 (Lightweight Complete Handover `.ZIP` Pack — 3D `.OBJ/.MTL` + Element Shape/Size Catalog + Steel Extents — NO 3D DXF & NO Pre-Rendered Views — Kapil Sir, 2026-12-15):**
    The export from `design-line-smart-bridge-v2` to `bridge-gfc-suite v2.0` is a single lightweight `.zip` (`POST /api/midas/steel-report/skill-zip`) containing: (a) lightweight named-group 3D `.OBJ` + `.MTL` model + semantic `Bridge_3D_Elements_Shape_and_Size.json` (NO heavy 3D DXF and NO pre-rendered multi-angle PNGs — the skill takes ANY angle or close-up on demand using `scripts/render_3d_model_view.py`!), (b) `steel_requirement_extents_3d` specifying WHERE steel is required AND UP TO WHAT EXACT EXTENT (`x/y/z`, curtailment, shear zones, plastic hinge heights, pile scour fixity depth, cover, `Ld`), (c) IRC concrete/foundation fix report (`concrete_dimension_advisory`), and (d) complete MIDAS or Native 3D FEA testing reports (HTML, 11-sheet Excel, Markdown brief, Raw FEA JSON, 2D shape SVGs).
