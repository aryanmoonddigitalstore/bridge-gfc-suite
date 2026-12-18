# Bridge Type Guide: Steel Truss Bridge (`truss`, Through & Deck)
**Code Reference:** IRC:24-2010 | IRC:22-2015 | IS:800-2007 | IRC:6-2017 | Bridge Code: `truss`

## 1. Applicability & Span Domain
- **Usual Span Range:** `30.0 m` to `150.0 m` per span (`eco = 60.0 m`, simply supported `cont = false`).
- **Truss Configurations (`tsub`):** `warren` (cleanest, minimal joint gussets), `pratt`, `howe`, `k`.
- **Arrangements (`tdeck`):**
  - **`through` (Through Truss):** Bottom chord & cross-girder deck floor sit AT the bottom just above bearings; top chord & diagonal web members rise *above* road deck with overhead Portal Frame & lateral sway bracing! **Best when vertical headroom (`availVC`) above HFL or railway ROB (`5.5–6.5m`) is severely restricted**, because floor construction depth below deck surface is only `~1.1–1.5 m`!
  - **`deck` (Deck Truss):** Truss structure sits *below* deck slab (deep overall soffit `~7–12 m`, leaving road deck completely open overhead — good for very deep mountain gorges/valleys with unlimited vertical clearance).
- **When to Switch Away:** Spans `< 28 m` (`splate`/`psci` far cheaper); spans `> 150 m` (switch to `arch`/`extra`/`cs`).

## 2. Geometry & Proportioning Rules
- **Overall Chord-to-Chord Depth:** `L / 8` typical (`rSS = 8`), `Dmin = 5.0 m` (`60m` River Warren benchmark: 10 panels × `6.0 m`, depth `7.5–8.75 m`, truss planes c/c `bt = 8.90 m` for `8.50 m` deck).
- **Clearances & Portal Headroom:** Inside Through Truss, vertical portal clearance above carriageway MUST exceed `5.50 m` (IRC:5 standard vertical road clearance), and lateral clearance between outer truss plane and crash barrier kerb edge prevents snagging.
- **Deck Floor System:** Stringers (longitudinal) -> Cross-Girders at panel nodes -> Concrete deck `ds = 220 mm` + `65 mm` WC -> Bottom lateral K/X-bracing + Top lateral sway bracing + End Inclined Portal Frames.

## 3. IRC Governing Clauses & Design Checks
- **IRC:24 Steel Truss Member Buckling:** Top chord compression buckling (`KL/r <= 145` for main members), diagonal web compression/tension reversal under Class 70R moving envelope, gusset plate tear-out & HSFG bolt group shear (`IS:800`), bottom chord tension fatigue.
- **Deflection Check:** Stringent `<= L/600` (live load, no impact) plus check minimum economical chord depth (`L/8` vs `goal: "depth"`).

## 4. Substructure, Bearings & Foundation Pairing
- **Bearings (`IRC:83`):** Twin heavy **POT-PTFE (`pot_ptfe`)** or **Spherical (`spherical`)** bearings aligned directly under left & right truss end posts (`pin`/`rocker` fixed at A1, `guided sliding` at A2 — never elastomeric for >40 m heavy steel truss!).
- **Substructure Economy:** Lightweight steel (~35–40% of PSC mass) + single long `60–100 m` clear span eliminates risky in-stream piers over boulders or deep scour channels! Pairs with `well` or `pile12`/`pile15` on major rivers.
