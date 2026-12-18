# Global AutoCAD, DXF, Dimension & 3D↔2D Parity Precautions (`GLOBAL_CAD_AND_DIMENSION_PRECAUTIONS.md`)

> **ALWAYS READ FIRST before creating or modifying ANY bridge DXF/LSP drawing.**

---

## P-GLOB-01: TRUE `1:1 mm` Real-World Model Space — NEVER Shrink Bridge Geometry!
- **Real Problem Caught (2026-12-15, AutoCAD Inspection):** Drawing bridge geometry in Model Space divided by `scale_denom` (e.g. `1/125`) caused a `30000 mm` span to measure `240.0 mm` and a `409 mm` gap to measure `3.27 mm` in AutoCAD! Running `DIST` or `DIMLINEAR` gave scaled spoiled numbers.
- **Mandatory Prevention:**
  1. **ALWAYS** draw all bridge geometry in Model Space at **TRUE `1:1 mm`** (`is_model_1to1=True`): `30000 mm` = literally `30000.0` AutoCAD units!
  2. For single-scale sheets (e.g. GAD Elevation `1:125`), place the ISO A1 sheet border (`841 × 594 mm`) scaled UP by `scale_denom` (`125×`) around the `1:1 mm` bridge (standard Indian PWD/NHAI/STUP convention) **AND** create a genuine AutoCAD Paper Space Layout (`A1_1TO125`) with a locked `1:125` `VIEWPORT`.
  3. Set `$INSUNITS = 4` (mm), `$MEASUREMENT = 1`, `$LWDISPLAY = 0`, `$LTSCALE = scale_denom * 0.65`.

## P-GLOB-02: Native Live `<>` Associative Dimensions That NEVER Spoil When Edited!
- **Real Problem Caught (2026-12-15, AutoCAD Inspection):** Hardcoding static text overrides (`text="30000"`) AND putting formatting only in per-entity overrides without setting `DIMSCALE` on the named DimStyle caused dimensions to spoil (flip to scaled paper size or blow up/shrink arrows) whenever an engineer dragged, stretched, or edited a dimension line in AutoCAD.
- **Mandatory Prevention:**
  1. Create a named scale DimStyle `DL_DIM_<sc>` (e.g. `DL_DIM_125`) with:
     - `DIMSCALE = float(scale_denom)` (`125.0`), **`DIMLFAC = 1.0`** (true 1:1 mm!)
     - **`DIMTMOVE = 2`** (lets engineer freely move dimension text without breaking/spoiling the dimension line!)
     - `DIMTXT = 2.0`, `DIMASZ = 1.8`, `DIMTSZ = 0.0` (closed-filled arrows, NEVER ARCHTICK!), `DIMTAD = 1`, `DIMTIH = 0`, `DIMTOH = 0`, `DIMDEC = 0`, `DIMCLRD = DIMCLRE = DIMCLRT = 150` (Sky Blue ACI 150).
  2. Set document active `$DIMSTYLE = "DL_DIM_<sc>"`, `$DIMSCALE = sc`, `$DIMLFAC = 1.0`, `$DIMTMOVE = 2`.
  3. **ALWAYS** use AutoCAD's live measurement token **`<>`** (`text="<>"`, `"<> (C/C SPAN 1)"`, `"P1 CAP=<>"`, `"PILE L=<>"`, `"<> (3D)"`) — **NEVER** hardcode frozen numbers!

## P-GLOB-03: Mandatory 3D ↔ 2D Component Shape Parity (Inspect Individual Component 3D Shape First!)
- **Real Problem Caught (2026-12-15, 3D vs 2D Comparison):** 2D GAD drew plain flat rectangles for Pier Cap, Abutment Cap, and Wing Wall even though the 3D model had `pier_cap_profile="curved"`, `abut_cap_profile="curved"`, `abut_approach_corbel=true`, `pier_col_collar=true`, `wing_top_profile="sloped"`, and `return_wall_bottom="sloped"`.
- **Mandatory Prevention:**
  1. ALWAYS read `geometry_3d.component_shapes` from the Handover ZIP/JSON BEFORE drawing!
  2. Run `python scripts/render_3d_model_view.py <Handover.zip> --inspect-component A1_` (and `P1_`, `SP1_`) whenever a bridge has custom/unfamiliar shapes so the skill visually inspects each individual component's Side, End, Plan, and 3D Iso shapes BEFORE emitting 2D CAD!
  3. Mirror EVERY active 3D shape flag (`curved`/`chamfered`/`flat` caps, `320×300` 45° approach corbel, pier column base collar, chamfered pedestals, seismic stoppers, sloped/full-depth wing walls, 3-zone PSC girder end-blocks) faithfully in 2D!

## P-GLOB-04: Dual-Contrast Visibility, Zero Unicode Tofu & Zero Text Overlaps
- **Mandatory Prevention:**
  1. Never use dark TrueColor RGB or low-contrast yellow/neon text (use standard dual-contrast ACI: `CONC_OUTLINE = 7`, `DIMENSIONS = 150`, `STEEL_MAIN = 140`, `BEARING = 1`, `REBAR_MAIN = 1`, `REBAR_STIRRUP = 4`, `REBAR_DIST = 30`, `PT_CABLE = 6`, `RANGE_ARROW = 3`, `BAR_MARK = 7`, `TABLE_GRID = 7`, `BORDER = 7`, `TITLEBLOCK = 7`).
  2. Pass ALL DXF text through `dxf_clean_txt()` (replace `Ø`, `±`, `×`, `—`, `°` with ASCII `DIA `, `+/-`, `x`, `-`, ` DEG`, and space `T12@100` -> `T12 @ 100` so `@` never blobs in SHX fonts).
  3. Always verify BOTH `_DARK.png` and `_WHITE.png` via Vision Audit before delivering to the user.


## P-GLOB-06: Native AutoCAD Entities ONLY — ZERO Loose-Line Fakes in DXF or AutoLISP (`K-281`, 2026-12-15)
- **Problem:** Drawing dimensions, callout leaders, or concrete/rebar profiles out of loose disconnected `LINE` entities breaks AutoCAD editability, stretching, and BOM/property inspection.
- **Mandatory Prevention:**
  1. **Dimensions:** ALWAYS native `DIMENSION` (`msp.add_linear_dim` in DXF, `_.DIMLINEAR` in AutoLISP) with live `<>` tokens — NEVER fake dimensions with `LINE` + `TEXT`.
  2. **Callout Labels / Leaders:** ALWAYS native `LEADER` (`msp.add_leader` in DXF, `_.LEADER` in AutoLISP) — NEVER fake callout arrows with plain `LINE`.
  3. **Concrete & Rebar Geometry:** ALWAYS `LWPOLYLINE` (`msp.add_lwpolyline` in DXF, `(dl-bpoly ...)` in AutoLISP) — NEVER disconnected `LINE` segments for bars, stirrups, or concrete sections.


## P-GLOB-07: Strict Symbol Discipline, Exact Leader Landing & Zero Crossing Corridors (`K-285`, 2026-12-15)
- **Circular Bubbles Exclusively for Scheduled Items (Plus Axis Grid Headers):** Reserve circular callout bubbles (`○`) STRICTLY for scheduled items (BBS bar marks, structural steel piece marks, bolt/weld marks). *(Note: Structural support axis grid headers `A1, P1..Pn, A2` at top/bottom of vertical pier/abutment centerlines are Grid Axis Headers per `GAD-DIM-06`, NOT feature callouts).* NEVER use circular callout bubbles for non-scheduled features (haunches, chamfers, slopes, wearing coat, clearances, filter media, approach slab) — use dimensions and plain leader notes with filled arrowheads instead.
- **Exact Leader Landing:** Every callout leader MUST terminate directly on the exact bar leg, dot center, plate, tendon, or weld it describes — never in blank concrete, never between bars, and never collinear over a centerline.
- **Zero Crossing Corridors:** Keep clean layout corridors between dimension chains, section-cut lines, and text callouts so extension lines never slice through labels, bubbles, or dimension text, and sort right/left callout `by` coordinates monotonically by target `ty` so leaders NEVER cross in an `X`.

## P-GLOB-08: White-Plot Contrast, Lineweight Hierarchy & Complete GFC Right-Tower (`K-285`, 2026-12-15)
- **Ban Low-Contrast/Neon Colors on White-Plot PDFs:** NEVER use yellow, lime, or light cyan for text, table headers, or PASS/FAIL compliance status on white-plot PDFs.
- **Lineweight Hierarchy:** Heavy cut outlines > Medium reinforcement/steelwork > Thin dimensions/grids/hatching.
- **Complete GFC Right-Tower:** Every reinforcement/fabrication sheet right tower MUST carry balanced: Schedule (BBS/Steel) + Design Basis Summary + Code Compliance Check + Reference Table (IRC:112 `Ld/L0/Hook` or Bolt/Weld specs) + General Notes + Titleblock (zero dead whitespace).

## P-GLOB-09: 100% Bidirectional Reconciliation (`View ↔ Schedule ↔ Report ↔ BOQ`, `K-285`, 2026-12-15)
- Every mark called out on any view MUST exist in the schedule; every mark listed in the schedule MUST be drawn and called out on at least one view.
- Total quantities (concrete, rebar, PT steel, structural steel, bearings) MUST match identically across drawings, CSV/JSON schedules, design reports, and BOQ estimates.

## P-GLOB-10: Universal 4-Check Automated Programmatic QA Gate (`K-285`, 2026-12-15)
- Run before EVERY export: (1) `0` DXF audit errors (`$LWDISPLAY=0`, valid layers/blocks, zero leaked template strings), (2) Bidirectional mark-parity check, (3) Bounding-box collision check (dim extension lines vs text/bubbles, overlapping text boxes, overlapping rebar dots), and (4) Mathematical bar-containment check (bars strictly inside stirrup inner bend radius & concrete cover).


## P-GLOB-11: Mandatory 350 DPI View-Crop + 8x HD Sub-Crop Visual Audit Gate, White-Plot `ax.patches` Jet-Black CTB & GAD Zero-Clash Rules (`K-286` — 2026-12-15)
- **Never rely solely on full-sheet zoom:** Before final delivery of any multi-view ISO A1/A3 sheet, render at **350 DPI**, crop every distinct view, slice each view into **8 overlapping HD sub-crops (`4×2` grid, 4% overlap, clean RGB JPEG)** via `scripts/hd_view_8x_subcrop_auditor.py`, and visually audit 100% of sub-crops via parallel subagents.
- **White-Plot Jet-Black CTB (`cad_primitives.py`):** Register `BORDER`, `TABLE_GRID`, `BEARING` (ACI 1 Red), and `STEEL_MAIN` (ACI 140 Teal-Blue, distinct from `DIMENSIONS` ACI 150) in `LAYERS`. In white-plot rendering, apply high-contrast CTB remapping to **`ax.collections`, `ax.lines`, AND `ax.patches`** (where `ezdxf` renders SHX text strokes!) so ZERO text or table borders ever print faint grey or invisible.
- **GAD Zero-Clash Geometry & Annotation Rules:**
  1. Every `plain_leader` MUST include a **filled arrowhead** (never a bare line segment).
  2. PSC I-girders at supports MUST show top flange + flared end-block wider than the bearing (`>= bearing_w + 100 mm`).
  3. Composite steel girders under a cambered deck MUST include concrete top haunches (zero flange penetration into sloped slab) and elevated K-bracing clear of the center girder's bottom flange.
  4. Enclose 600mm filter media in a closed boundary polygon (zero dangling hatch stubs), draw `150 mm M15 PCC` as an explicit separate layer, use CAD zig-zag break lines on cut ends, add directional viewing arrows on all section cuts (`1-1`, `2-2`), stagger adjacent `C/L` labels, stop centerlines clear of dimension text, use `1.05×` title underlines, never hard-truncate table names, and keep titleblock status unambiguous (`FOR APPROVAL` or `GFC`, never both).


## P-GLOB-12: Mandatory Closed-Loop Auto-Precaution Logging After Every Drawing Re-Check (`K-290` — 2026-12-15)
- Whenever any drawing is re-checked (Vision Audit, HD View/Sub-Crop Audit, or user feedback) and ANY defect or engineering/drafting precaution is discovered:
  1. Fix the drawing AND the root-cause generator code;
  2. **Immediately append the discovered precaution** to the owning `precautions/*.md` file (and `00_SKILL_SOUL_AND_MASTER_INDEX.md` if global) **without waiting to be asked**;
  3. Sync updated skill files to the shared team mirror and verify `python scripts/skill_evolver.py health-check` (`issues: []`).


## P-GLOB-13: Never Run Project-Specific Hardcoded GAD Scripts on Different Bridge Configurations (`2026-12-15` Audit Finding)
- **Real Problem Caught (2026-12-15, Vision Audit on 3-Span Unequal T-Beam Pile Bridge):** Running a hardcoded 2-span Mixed PSC+Steel Open-Raft script on a 3-span (`15+30+15m`) RCC T-Beam Bored-Pile handover produced wrong span/foundation labels, and `[:36]` truncation chopped `"PIER SHAFT"` -> `"PIER S"` and `"APPROACH SLAB"` -> `"AP"`.
- **Mandatory Prevention:**
  1. Always drive multi-sheet generation 100% from normalized handover data (`scripts/run_v2_complete_suite.py` / `scripts/ingest_v2_handover.py`).
  2. Never hard-truncate Drawing Title strings mid-word: wrap onto 2 lines at clean word boundaries (`width <= 46` chars per line).
  3. Never print internal Python solver IDs (`standalone_irc_fea`, `(two_way)`) or structural steel grades (`E350`) on pure RCC/PSC bridge sheets.


## P-GLOB-14: Scale-Aware Text BBox, SHX Dark/White Glyph Sharpness & BBS `TOTAL` Row Hygiene (`K-292` 324-Subcrop Audit — 2026-12-15)
- **Real Problems Caught Across 324 HD 8x Subcrops:**
  1. Estimating callout label width with fixed model-mm (`len(label) * 68 mm`) caused `1:125` views to underestimate label width by `3.5x`, bleeding `(G4)` text into the adjacent view `V02`!
  2. In `render_dxf_dark_and_white`: omitting `ax.patches` in `if dark:` left SHX text invisible black on `#181f27`, while forcing `pat.set_linewidth(max(0.65, ...))` on filled SHX `PathPatch` glyphs in `else:` bloated `2.0 mm` blue dimension digits (`29950`, `ds=220`, `tc=1900`) into unreadable blobs!
  3. Passing `"00"` as `shape_code` on the BBS `TOTAL` summary row drew a bogus red horizontal rebar sketch inside the `TOTAL` row, and `3`-char marks (`G1A`, `PC4`, `PP1`) collided with `r = 2.6 mm` bubble rims.
  4. Commercial bar stock limit (`12,000 mm`): never emit `41,200 mm` perimeter binders or `59,910 mm` multi-span deck bars across expansion joints — split per span and include `IRC:112` staggered lap length `L0` when bar length exceeds `12.0 m`!
- **Mandatory Prevention:**
  1. Recompute paper-space view bounding boxes iteratively with exact `scale_denom` (`len(label) * 1.85 * scale_denom * 0.95`) during `_pack_views_in_viewport` so ZERO text ever bleeds across view cells.
  2. In `render_dxf_dark_and_white`, remap `ax.patches` (`facecolor` & `edgecolor`) to crisp white `#f1f5f9` in dark mode, and NEVER inflate `linewidth` (`<= 0.15 pt`) on filled SHX `PathPatch`es in white mode!
  3. Scale callout bubble radius dynamically (`rb = max(2.65, 1.35 + 0.58 * len(mark)) * txt_mult`), pass `""` for `shape_code` on `TOTAL` rows, and enforce `<= 12.0 m` commercial stock bar lapping rules in BBS schedules.

## P-GLOB-14B — Skin-Dot Mid-Height Target Lock, Opposite-Side Vertical Dim Corridor & Foundation-Bounded Split Plan (`K-290` / `K-292` Re-Check)
- **Real Problems Caught on 350 DPI Post-Render Re-Check:**
  1. Overwriting `skin_dot_target` on every iteration of `for k in range(n_skin):` anchored the skin-bar leader (`G4`, `PC5`) to the topmost dot (`k = n_skin - 1`), causing its diagonal leader to cross the upper shear-stirrup leader (`G3`/`G3A`, `PC4`).
  2. Placing vertical dimension chains on the right side (`bx_ab - 220`, `0.5*cap_W + 380`) where horizontal rebar callouts also exit caused rebar leader stems to slice across the vertical dimension line.
  3. In Split Half-Top / Half-Sectional GAD Plans (`1:300`), placing `"LOWER HALF: SECTIONAL PLAN..."` at `-0.5*W - 1950` overlapped wide pier pile caps (`13300 mm` > `8500 mm` deck width), and stacking `500` above `CW/2 = 3750` on the same left tier merged their digits.
- **Mandatory Prevention:**
  1. Always capture skin-dot leader targets at mid-height (`if k == n_skin // 2:`) and sort right-side callout bubbles strictly monotonically by target Y (`G5` bulb link above `G1A` layer-2 dots when `0.65*bulb_h > yc_2`).
  2. Always place vertical dimension chains on the **left** exterior corridor (`x_ap_l - 520`, `-0.5*cap_W - 880`) opposite the **right** rebar callout column so zero leaders ever cross a dimension line.
  3. Bound split-plan lower text & support centerlines by `y_bot_ext = min(-0.5 * W_mm, -0.5 * max_fnd_trans_mm)` and place short parapet width dims (`CB 500`) on the opposite end from `CW/2`.

## P-GLOB-15 — ISO A1 Full-Width Consultant Sheet Scale Fill, Staggered Short Vertical Dims & Windows `MAX_PATH` Subcrop Guard (`K-293` / `K-294`)
- **Real Problems Caught via 600 DPI Surgical Crops & 350 DPI Re-Check:**
  1. Copying an ISO A2 reference scale (`1:200` / `1:75`) verbatim onto a `1.414x` larger ISO A1 (`841x594 mm`) canvas left excess blank sky above the Elevation and right Notes column.
  2. Stacking adjacent short vertical dimensions (`29` + `150`, `100` + `150`, `200` + `250`, `300` + `300`) on a single vertical dimension axis caused `90-deg` rotated SHX digits to overlap.
  3. Long self-descriptive `.dxf` stems combined with nested `HD_350DPI_View_And_8x_SubCrops/<sheet>/<view>/8x_subcrops/<file>.jpg` exceeded Windows `260`-char `MAX_PATH`.
- **Mandatory Prevention:**
  1. Scale ISO A1 primary consultant views by `~1/1.33` relative to A2 (`1:150` Elevation/Plan + `1:45` Girder X-Sec on GAD SH-01; `1:60` Section 1-1 + `1:40` Detail `'A'` + `2.35 mm` Notes on GAD SH-02) with bold monochrome jet-black lineweights (`1.30–1.65 pt` cut/border, `0.42 pt` dims/hatch).
  2. For short vertical dimensions (`plotted_span_mm < 7.8 mm`, e.g., `29, 100, 150, 200, 220, 250, 300, 450`), NEVER render `90-deg` rotated digits inside the extension lines (where horizontal extension lines slice through digits); instead pass `override={"dimtih": 1, "dimtoh": 1, "dimtad": 0, "dimtmove": 2}` and an **outboard horizontal `location`** (`x_dim ± dx_outboard`, beyond `dimexe`) so digits remain 100% live associative `<>` `DIMENSION`s in crisp horizontal orientation outside the extension ticks! Draw curved quadrant-cone stone pitching with 6-vertex rounded cobble polygons (never 3-vertex triangles).
  3. Keep sub-crop directory slugs bounded (`sh_key[:24]`, `_slug[:22]`) so nested `8x_subcrops` paths stay strictly `< 220` characters on Windows.

## P-GLOB-16 — Outboard Horizontal Short-Span Vertical `DIMENSION` & Below-Cut Hatch Clearance (`K-290` / `K-293` 350 DPI Re-Check)
- **Real Problems Caught on 350 DPI View-Crop Re-Check (`SH-01` & `SH-02`):**
  1. In `ezdxf`, default `dimtih=0, dimtoh=0` rotates short vertical dimensions (`29, 100, 150, 200, 220, 250, 300`) by `90°` even when `span_paper_mm < 7.8 mm`, causing adjacent horizontal extension lines to slice directly across the digits; and passing `dimtih=1` without `location=` places the `MTEXT` slightly *inboard* of `base_x`, still between the extension lines.
  2. Placing shaft/filter-media horizontal dimensions (`600 | 1000 | 100`) above `y_sh_cut` inside the honeycomb filter-media hatch caused hexagon lines to cross `"600"`, and placing `"CRASH BARRIER"` plan leaders at `x = 5600` crossed `"5000 (TYP.)"` drainage-spout dimensions (`3500..8500`).
- **Mandatory Prevention:**
  1. In `SheetViewport.dim_v` (`sheet_cad_engine.py`), whenever `abs(y2 - y1) / view_scale < 7.8`, automatically compute `sgn_out = +1` (right dim) or `-1` (left dim) and pass `location = to_ms(x_dim + sgn_out * dx_outboard, ym + dy)` with `override={"dimtih": 1, "dimtoh": 1, "dimtad": 0, "dimtmove": 2}` — keeping all sub-chain segments on ONE laser-straight vertical dimension axis while placing horizontal digits cleanly outboard of the extension ticks!
  2. Always place shaft/wall width dimensions **below** the zig-zag section cut (`y_sh_cut - 360 mm`) outside any filter-media or concrete hatch, and place plan parapet/barrier callouts in open bays (`x = 11000 mm`) clear of drainage-spout spacing dimensions.

- **P-GLOB-17 (Split-Corridor Widening Plan Bubble Suppression, Bored-Pile `Sec C-C` Lateral Clearance & Deck `Sec A-A` Plan Headroom — `K-290` / `K-297`, 2026-12-16):**
  1. When drawing adjacent parallel decks separated by a `50 mm` split expansion gap in a corridor Top Plan (e.g. Downstream Main Carriageway + Lower-Level Service Bridge), suppress intermediate grid bubbles and span dimension chains between the two split decks (`show_bubbles_and_dims=False` on the inner deck) and draw the `DSA1..DSA2` grid bubbles and span dimensions **once** cleanly outside the outer deck so bubbles never collide with the adjacent deck slab.
  2. When placing a bored-pile cross-section (`PILE SEC C-C`) to the right of a vertical pile shaft that carries right-side bar callouts (`6, 7, 8`), offset `ox_cc >= 2.75 * D_pile` (`>= 3300 mm` for `Ø1200` at `1:45`) so callout text (`24-T25 PILE MAIN`) maintains `>= 12 mm` paper clearance from the `Sec C-C` circle and caption.
  3. When stacking a longitudinal `SECTION A-A` above a `PLAN OF DECK SLAB REINFORCEMENT` in the same `1:65` viewport, maintain `dy_aa >= 0.5 * W_deck + 3800 mm` (`>= 9800 mm` for `W=12000`) so the `SECTION A-A (SCALE 1:65)` subtitle clears the plan centerline and top callouts cleanly.

## P-GLOB-18: `K-300` Dual-Mode Rebar Drafting Law (SP:34 Two-Line `|<---o--->|` vs 100% Full Visible Tangential Dots + Zero Hatching in Rebar Views — `K-299` / `K-300`, 2026-12-16)
- **K-300A (Line-Drawn Bars in Plan / Elevation ONLY):** Draw `1` Representative Bar (`Thick Single LWPOLYLINE`, uniform moderate thickness) + Thin Distribution Path Arrow-Line (`|<---●--->|`) with **mandatory perpendicular ending limit lines (`|`)** right outside BOTH arrowheads, exact crossing dot circle (`●`/`◎`), and exterior callout leader; normal-to-sheet distribution = single label only; identical-shape bars = small `135°` end bend.
- **K-300B (CRITICAL Dot-View Exception):** Whenever a bar set appears as **cross-sectional dots (`•`)** in a view, **NEVER** hide dots behind 1-dot + range-arrow — draw **ALL cross-sectional dots 100% fully visible**, evenly spaced, and strictly tangential to the perpendicular/parallel bar line across the full variable-linked span, pointed to by direct `bar_callout` or `comb_callout`!
- **Zero Concrete Hatching in Rebar Views:** NEVER apply `ansi31_hatch_poly` or concrete fill hatching inside reinforcement views (hatching belongs strictly to non-rebar Dimension/GA sections, bearings, and existing-bridge footprints).
- **Consultant Table & Symbol Hygiene (`v2.6`):**
  1. Support `not_used: True` (`NOT USED` rows skipping scheduled-mark parity) and `star: True` (`*` footnote markers) in `draw_vector_bbs_table()`.
  2. Always break `100 mm` M15 PCC levelling courses cleanly around bored pile shafts (`_draw_broken_pcc_between_piles`) — zero PCC hatching passing through pile concrete!
  3. Size wide grid bubbles (`rx_paper = 6.8..7.2`) for 4-char labels (`USA1`, `DSA2`, `USP1`), snap all view scales to standard engineering ratios (`1:10, 1:15, 1:20, 1:25, 1:40, 1:50, 1:60, 1:75, 1:100, 1:125, 1:250`), and ban non-ASCII symbols (`▲`, `—`, `°`) from `simplex.shx` text strings (`SOLID TRIANGLE`, `-`, `DEG`).

## P-GLB-01: Template-Pack-First Stop-and-Ask Gate & 3-Span Stress Test (K-304)
- **Real Problem Caught (2026-12-16):** Improvising generic drawings for unsupported bridge/foundation types (e.g. Solid Slab, Box Culvert, PSC Box, Well Caisson) or forcing random out-of-envelope spans into a mismatched pack breaks scale, layout, and consultant detailing quality.
- **Mandatory Prevention:** ALWAYS run scripts/template_pack_matcher.py first. If status is PACK_MISSING_STOP_AND_ASK, STOP immediately and ask the user to create & register a new permanent Template Pack first; verify every pack across min/mid/max spans in its validated envelope.

## P-GLB-02: Single Continuous LWPOLYLINE 135-deg Seismic Stirrup (Zero Detached Crossing Hook Segments)
- **Real Problem Caught (2026-12-16):** rebar_stirrup_135 previously drew a chamfered closed polygon PLUS 2 detached floating segments crossing like an X inside the corner (3 separate CAD entities, visible when zoomed in AutoCAD).
- **Mandatory Prevention:** Every closed stirrup with 135-deg seismic hooks MUST be emitted as ONE single continuous LWPOLYLINE starting at Hook Tail 1 -> 135-deg circular arc -> 3 smooth 90-deg circular corner arcs -> 135-deg circular arc -> parallel Hook Tail 2 (2*R apart), zero detached segments.
