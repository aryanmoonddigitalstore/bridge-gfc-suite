# Bridge-Type Precaution File: RCC T-Beam & Solid Slab Bridges (`BRIDGE_TBEAM_AND_RCC_SLAB.md`)

> **Read BEFORE generating ANY RCC T-Beam (`TBEAM`) or RCC Solid Slab (`SLAB`) bridge drawing.**

---

## P-TBEAM-01: Monolithic Deck-to-Web Haunches & Cantilever Taper
- **Mandatory Prevention:**
  1. Draw `150×150 mm` (or `200×200 mm`) 45° fillet haunches at the junction of every T-Beam web soffit and deck slab underside.
  2. Taper the outer deck cantilever soffit from full deck thickness (`220–250 mm`) at outer girder web to `180–200 mm` at outer edge under the NJ crash barrier (`deck_overhang_profile = "tapered_camber"`).

## P-TBEAM-02: Main Flexural Bar Curtailment & Support Shear Stirrups
- **Mandatory Prevention:**
  1. Main bottom tension bars (`Ast_req` midspan) run in 2–3 layers with `>= 40 mm` clear cover and minimum vertical spacer gap `max(bar_dia, 25 mm)`. Curtail upper layers per IRC:112 development length `Ld` beyond theoretical cutoff with `45/135 deg` bent-up curtailment ticks and explicit cutoff dimensions.
  2. Close-space 2-leg/4-leg `135°` closed shear stirrups (`100–125 mm c/c`) near supports (`0.0L..0.25L`) relaxing to `175–200 mm c/c` at midspan strictly matching `Asv/s` zones.
  3. On RCC Solid Slab bridges (`SLAB`), keep bottom main longitudinal bars on outermost layer (smallest cover `40 mm`) with single normal-distribution callout in Longitudinal Section (never a floating range arrow below soffit!) and transverse distribution bars directly above them.

## P-TBEAM-03: 1,000-Image Pixel-Verified RCC T-Girder Detailing Rules (`K-287` — 2026-12-15)
- **Source:** `knowledge_base/RCC_T_GIRDER_11DXF_1000IMG_COMPLETE_RESEARCH.md` & `templates/rcc_t_girder_11dxf_variable_wiring.json` (`1,000 / 1,000` HD sub-crops audited, 0 skipped).
- **Exact Flare & Haunch Continuity:** `L_flare = 3 * (B_bf - b_w_mid)` (`1:6` horizontal taper); top haunch end drop `h_th_end = h_th_mid * (B_tf - B_bf) / (B_tf - b_w_mid)` (`1:2.5` constant slope, zero kink); deck end thickening haunch `L_deck_haunch = 3 * (t_deck_end - t_deck)` (`1:3` slope).
- **Main Girder Rebar (`01`–`13a`):** Tier 1 (`01`) + Tier 2 (`02`, `2a`, `2b` curtailed with `1200 mm` splay, separated by `32φ spacer @ 1000 c/c`), crossed-X bulb confinement (`05/5a`), `2L/4L` `135°`-hooked shear stirrups (`10/10a/11` projecting into deck), inverted-X top-flange confinement (`12/12a`), `180°` top-flange U-ties (`13/13a`), `450×450` 2-layer `Ø8` bearing mesh, and `4×12.7mm` strand lifting lug with rigid metal saddle (`180 mm` crown, `250 mm` bottom L-tails @ `200 mm` above soffit).
- **End Diaphragm (`1`–`11a`) & Deck (`1`–`15`):** `1900 mm` through-web dowel projection, `9b` open C-bars inside main girder webs, `100t` jacking pads (`300×225` 2-layer `Ø8` mesh), deck half-top (dashed) / half-bottom (solid) plan with `600 mm` staggered laps (`max 50%`), two-piece NJ crash barrier stirrups (`15`) anchored into deck bottom mat + `13` tangent longitudinal dots (`14`), and `650×800` pedestal (`150 mm` IRC:83 margin) with `575×575` `Ø8` serpentine bursting mesh (`R_bend = 37.5 mm`).
- **Parametric Width Guard:** Always compute `W = (N_g - 1)*sp_g + 2*L_cant` (`14,750 mm` for 5 girders @ `2650` + `2×2075`) — never copy legacy unstretched dimensions.

## P-TBEAM-04: `v2.6` 1-to-1 Reference Gap Closure Across All 11 RCC T-Girder Sheets (`K-299` / `K-300`, 2026-12-16)
- **True Cantilever Taper & Sloping Haunch Corners (`sh01` / `sh02` / `sh08`):** Distinguish true `350 mm` end-diaphragm edge vs `300 -> 200 mm` mid-span cantilever taper, compute haunch intersections along exact `y_sof(x)` slopes (zero flat-rectangle approximations), and split the center girder cleanly along `C/L BRIDGE` for odd `n_girders` (`3G`, `5G`) in half-support / half-mid transverse sections!
- **End Thickening & Cross-Girder Fidelity (`sh05`):** Bend Bar `(2)` UP cleanly inside the `400 mm` end thickening, run full-height `9b` open C-bars inside main girder webs, replace Unicode `(▲)` with ASCII `SOLID TRIANGLE` in Note 4, and route Outer Beam `(5)/(7)` elbows clear below the `1900` dimension line.
- **Deck Slab & NJ Crash Barrier (`sh06`):** Enforce true `800 / 500 mm` two-piece NJ scissor lap splice (`15`), `13` full visible tangential longitudinal dots (`14`), generous `dy_aa = 10200` vertical clearance between `Sec A-A` and `Plan`, and clear bottom titleblock margin on `Sec D-D` / `NJ Barrier`.
- **Elastomeric Bearing & Multi-Span GAD (`sh07` / `sh09`):** Draw `1:2` `Detail S` steel-elastomer laminate stack (`5mm` plates + `12mm` elastomer layers + `6mm` outer covers), true end abutments (not fake piers) on multi-span major bridge GADs, and clear `PROPOSED / EXISTING BRIDGE` plan titles above `15000 C/C` dimensions.
