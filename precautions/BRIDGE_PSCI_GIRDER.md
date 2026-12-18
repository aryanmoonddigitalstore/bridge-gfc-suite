# Bridge-Type Precaution File: PSC I-Girder Bridges (`BRIDGE_PSCI_GIRDER.md`)

> **Read BEFORE generating ANY PSC I-Girder (`PSCI`) bridge drawing (GAD, Cross-Section, Girder/Cable Profile, Diaphragms).**

---

## P-PSCI-01: 3-Zone End-Block Flare, Bottom Bulb & Splay Geometry
- **Mandatory Prevention:**
  1. Show exact bottom bulb (`bulb_h_m`, typically `300–320 mm`) AND bulb splay (`bulb_splay_h_m`, typically `135 mm`) cleanly along full girder length.
  2. When `psc_girder_profile = "3zone"`, show dashed vertical end-block transition lines (`1500 mm` from girder ends) where web thickens to full bulb width for anchorage bursting zone.
  3. Cross-diaphragms (end & intermediate) MUST stop `260 mm` clear above girder soffit (never flush with bottom bulb!).

## P-PSCI-02: Post-Tensioned Strands vs Untensioned Skin/Shear Rebar
- **Mandatory Prevention:**
  1. Primary flexure is carried by draped `1860 MPa` 7-wire low-relaxation strands (`Ap_req` from Handover JSON); untensioned longitudinal rebar provides IRC:112 minimum/skin steel (`Ast_req`) and shear stirrups (`Asv/s`, cover `45 mm`).
  2. Always show parabolic tendon profile with anchor blocks/recesses at girder ends and clear burst-zone reinforcement cages.

## P-PSCI-03: Bearings & Expansion Joints on PSC I-Girder Spans
- **Mandatory Prevention:**
  1. Spans `>= 22 m` use **POT-PTFE bearings** (twin bearings on interior piers at `±pier_twin_offset_m`, e.g. `±450 mm`), seated on chamfered M40 pedestals (`pedestal_chamfer = true`).
  2. Expansion joint gap at abutment dirt wall = **`40–50 mm`** strip-seal joint (NEVER > 60 mm for standard 25–35m spans!).

## P-PSCI-04: Follow NHAI / Consultant Multi-Sheet PSC Superstructure Reference Standard
- **Real Problem Caught (2026-12-15):** Cramming L-Girder, Cable Profile, End Block, Deck Slab, and Cross Girders into a single boxed sheet misses critical site-construction details (web/bottom-flange plans, 4-zone sections A-A..D-D, projecting e1..e3 deck shear connectors, serpentine m1/M1/m2 meshes, 20T helical spirals, x/y/z cable ordinate table, elongation table, deck d6/d7/d8 exp-joint hairpins, and IRC:112 lap-zone diagram).
- **Mandatory Prevention:** For Final Submission PSC I-Girder Superstructure drawings, ALWAYS produce dedicated, breathing, zero-internal-box consultant sheets: (1) RF Details of L-Girder (Half Elev + Web Plan + Bot Flange Plan + Mesh m1 + Sections A-A..D-D + Schedule a1..k1a), (2) Cable Profile SH-1 (Elev + Plan +/-Z flare + End/Mid views + Full x/y/z Ordinate Table + Stressing/Elongation Table), (3) End Block SH-2 (View at Support + Sec A-A/B-B/C-C + 12mm Mesh M1 + 20mm Spiral + Bond Lap Table), (4) RF Details of Deck Slab (Sec A-A..E-E + Top/Bot Half Plans + d1..d8 + Lap Zone Diagram), and (5) End & Int Cross Girders (Elev + Dowel Details 1/2 + Mesh m2 + Sec A-A/D-D + c1..c6/i1..i5).


### P-PSCI-05 — 451/451 HD Pack Pixel-Verified Cross-Sheet Parity & Exact Geometry Guards (2026-12-15)
- **Single-Source Span & Grade Guard:** Never reproduce consultant copy-paste errors observed in the 45-m HD pack (`SH-10` drafting `19750 mm` half-length for a `45 m` title block; `SH-06 Detail "X"` writing `220 mm` vs `230 mm` slab; `SH-01` M45 vs `SH-02/06` M50/M40 vs `SH-10` M40/Fe-415). Every sheet pulls `L_gir`, `ds`, `fck_gir`, `fck_deck`, `fy` from one master handover JSON.
- **Bar-Mark Consistency:** Always emit `i1` (never numeral typo `11`) from the single schedule dictionary; enforce `h1` curtailment at `L_end_blk + L_taper + 600` (not full span), `k1a/k1` `600+600=1200 mm` overlap at taper end, and `j3` starting after solid End Block (`x = L_end_blk`).
- **Exact Spiral & Mesh Geometry:** For `19T13` anchorages, `20 Ø Spiral` = `280 mm` OD × `60 mm` pitch × `9` turns (`540 mm`); `M1` bursting mesh (`12 Ø`, 3 layers @ `700/800/900 mm` from pocket) cutout pitches must sum arithmetically to `y_cables`; `m1` bearing mesh (`8 Ø`, `675×675 @ 75`, 2 layers) uses 2 orthogonal 10-leg continuous serpentine bars (`R = 37.5 mm` 180° hairpins + 180° corner hooks); `m2` jacking mesh (`8 Ø` MS S250) sits in 2 layers at `20 mm` & `100 mm` from end cross-girder outer face.
- **Vision Batching Hygiene:** When auditing dense PNG sub-crops, if a raw PNG triggers HTTP 400 `INVALID_ARGUMENT`, re-encode to clean standard RGB JPEG (`quality=95`) in a scratch folder and split into batches of `<= 12` images per subagent.

### P-PSCI-06 — `v2.6` 1-to-1 Reference Gap Closure: `C1` Piecewise-Smooth PT Cables, Full Visible Deck Dots & Unhatched Cross-Girder Rebar Views (`K-299` / `K-300`, 2026-12-16)
- **Exact `C1` Piecewise-Smooth PT Cable Trajectory (`sup_sh02`):** Model draped cables as true `C1` piecewise-smooth parabolic arcs (`y(x) = y_min + (y_end - y_min) * ((x_t - x) / x_t)^2` for `x <= x_t`, horizontal tangent `y = y_min` for `x > x_t`) matching the exact tabulated `(x, y, z)` ordinate schedule and `0` slope kink at tangent points.
- **Deck Slab Full Visible Dots (`sup_sh07`) & Unhatched Cross-Girders (`sup_sh08` / `sup_sh09`):** Draw ALL cut transverse/longitudinal dots (`d1, d2, d3, d4`) 100% fully visible and tangential per `K-300B` in Sections A-A..E-E, and strictly strip all `ansi31_hatch_poly` concrete hatching from End & Intermediate Cross-Girder reinforcement elevations and sections (`K-300A`).
- **Abutment Substructure Labels (`sub_sh04` / `sub_sh05`):** Keep `ABUT. CAP TOP LVL.`, `EARTH FACE`, and return-wall `r9/r10` callouts strictly clear of concrete edges and dimension chains, with full visible tangential face dots in shaft/return cross-sections.
