# View Precaution File: Superstructure Cross-Section & Girder Rebar (`VIEW_SUPERSTRUCTURE_XSEC.md`)

> **Read BEFORE generating ANY Bridge Superstructure Cross-Section or Girder/Deck Rebar drawing.**

---

## P-SUP-01: Exact Concrete Outline Matching 3D Deck & Girder Parameters
- **Mandatory Prevention:**
  1. Always draw exact overall width `W`, carriageway `CW`, left/right New Jersey Crash Barriers (`500 mm` wide × `950–1075 mm` tall), `65 mm` Wearing Coat, tapered deck cantilever overhang (`deck_overhang_profile="tapered_camber"`), and `2.5%` two-way deck camber.
  2. Show exact girder spacing (`sp`), number of girders (`nG`), web width (`bw`), bottom bulb width & height + splay (`bulb_w`, `bulb_h`, `bulb_splay_h`), and cross-diaphragm depth (`260 mm` clear above girder soffit).

## P-SUP-02: IS:2502 / SP:34 Rebar Detailing & Zero Text Collisions
- **Mandatory Prevention:**
  1. Never invent steel areas — ingest `Ast_req`, `Asv/s`, `Ap_req` strictly from the design app's Handover JSON (`steel_requirement_extents_3d`).
  2. Closed stirrups MUST have smooth `135°` seismic hooks (`stirrup_closed_135()`), NEVER open 90° rectangles.
  3. All bar-mark bubbles MUST sit **outside** the concrete outline with orthogonal leaders clamped cleanly to the bubble rim (`bar_range_h`, `bar_range_v`, `callout`), and bbox MUST expand to include label text width so zero text touches sheet borders or adjacent views.
  4. Reconcile 100% of called marks with the vector IS:2502 BBS table (`0` uncalled marks, `0` steel deficits).

## P-SUP-03: Short <=3-Char Bar Bubble Marks, Clear CL Labels & Offset Diaphragm Callouts
- **Real Problem Caught (2026-12-15):** Multi-char mark like C1-C4 overflowed bubble circle, CL BRG label touched End Block dim, and centered XG1 leader crossed middle girder-spacing dim text.
- **Mandatory Prevention:** Keep circular bar-mark text <=3 chars (e.g. PT, G1, G4E, D2) with dynamic bubble radius `rb >= 3.1 mm` for 3-char marks; place CL BRG/MID labels above the topmost horizontal dim tier (and terminate bottom CL stubs above lower range bubbles); offset vertical diaphragm leaders away from x=0 dim text.

## P-SUP-04: Multi-Layer Dots, 4-Leg Web Stirrups, Crash-Barrier Slab L-Hooks & Per-Span Deck Bars (`K-292` Subcrop Audit)
- **Real Problems Caught Across `SH02` & `SH03` 8x Subcrops (2026-12-15):**
  1. In Girder Elevation, `(G1)`/`(G1A)` diagonal leaders sliced through `(G3)`/`(G3A)` stirrup range text, and 8–9 full-span `G4` skin lines cluttered the web while `(G4)` leader landed in blank concrete between bars.
  2. In Mid-Span Section `A-A`, `G1` + `G1A` were merged under `(G1)`, Mid-Span stirrup was mislabeled `(G3)` instead of `(G3A)`, `4L` stirrup drew only 2 web legs + an unscheduled bulb loop, bottom dots clashed with vertical web stirrup legs, `12-T16 (2L)` top bars were jammed into 1 row, and `bw=400` dim collided inside the web.
  3. On `SH03` Deck & Bearings: NJ Crash Barrier `D5` lacked `90 deg` inward horizontal L-hook anchorages into the deck bottom mat and lacked longitudinal dots (`D5A`); `(D4)` crossed `(D2)` leader; `2135 mm` deep Cross-Girder lacked side-face skin bars (`XG4`, mandatory when `D_XG > 750 mm` per `IRC:112 Cl. 16.5.3`); Bearing Pedestal mesh drew a 5-leg cartoon with `(BP1)` landing in blank concrete; and `D3` deck longitudinal bar used `59,910 mm` across 3 spans & expansion joints!
- **Mandatory Prevention:**
  1. Show `G4` web skin bars via SP:34 1 representative bar + vertical `|<---●--->|` range arrow (`bar_range_v`), stagger `(G1)`/`(G1A)` callouts clear of `(G3)`/`(G3A)` text, and add `45/135 deg` bent-up curtailment ticks + cutoff dims on `G1A`.
  2. In `Section A-A` (Mid-Span) & `Section B-B` (Support): draw `b_top["layers"]` and `G1`/`G1A` layers faithfully (zero clash with web stirrup legs!), draw inner 2-leg closed web stirrup whenever `legs >= 4`, schedule bottom bulb hoop explicitly (`G5`), move `bw` dim outside the web, and draw zig-zag break lines on cut deck wings.
  3. Anchor NJ Crash Barrier `D5` legs with `90 deg` horizontal L-hooks into deck slab + `D5A` longitudinal dots; add `XG4` side-face skin bars on deep cross-girders (`> 750 mm`); draw true orthogonal `(A-100)x(B-100) @ 75` serpentine pedestal mesh + vertical pedestal section with `(BP1)` landing on an actual mesh leg; and compute `D3` per-span with `<= 12.0 m` commercial stock bar laps!
