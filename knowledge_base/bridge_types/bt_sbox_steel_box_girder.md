# Bridge Type Guide: Composite Steel Box / Tub Girder (`sbox`)
**Code Reference:** IRC:22-2015 | IRC:24-2010 | IS:800-2007 | IRC:6-2017 | Bridge Code: `sbox`

## 1. Applicability & Span Domain
- **Usual Span Range:** `40.0 m` to `150.0 m` per span (`eco = 70.0 m`).
- **Best Use Cases:** Horizontally curved urban expressways (`curveRadius > 0`), wide decks needing high torsional stiffness with minimal structural depth (`L/D = 24–28`), Skewed ROBs/flyovers `35–85 m`, Zone IV/V viaducts where both light seismic mass AND ultra-shallow depth govern (`Expressway 45m` preset).
- **When to Switch Away:** Short straight spans `< 35 m` (`splate` or `psci` is cheaper per MT of fabricated steel); ultra-long spans `> 150 m` (switch to `extra` or `cs`).

## 2. Geometry & Proportioning Rules
- **Span-to-Depth Ratios (`L/D`):** `24` simply supported; `28` continuous; `Dmin = 1.60 m`.
- **Trapezoidal Twin-Web Steel Tub Geometry:**
  - Typically `2` wide trapezoidal steel U-tub girders (`nG = 2`, wide bottom flange plate `bfb ~ 2.4–3.2 m` stiffened longitudinally by T/U-ribs against compression buckling, twin inclined steel webs `tw = 14–20 mm`, twin top flanges `bft ~ 450–600 mm` welded to bottom shear studs under deck concrete haunches).
  - Deck Slab `ds = 250 mm` (`M40`), poured over top flanges creating a **closed steel-concrete composite box cell** in finished service stage!
  - Internal K-diaphragms / ring frames inside each tub keep cross-section distortion zero; external cross-braces connect adjacent tubs over supports and third-points.

## 3. IRC Governing Clauses & Design Checks
- **Top-Flange Temporary Lateral Bracing:** While open tub carries wet deck slab (`CS1`), horizontal top-flange plan truss bracing MUST turn open U-tub into a pseudo-closed box against torsional/LTB buckling!
- **Bottom Flange Plate Buckling in Negative Moment Zones (Continuous):** Over intermediate piers in `cont: true`, bottom flange carries high longitudinal compression (`IRC:24` / `IS:800` stiffened plate buckling); requires longitudinal stiffeners or bottom concrete infill (`double composite`).
- **Torsion + Warping + Curved Centrifugal Force:** Twin/closed box excels when `curveRadius < 500 m` or `skewDeg > 20°`.

## 4. Substructure, Bearings & Foundation Pairing
- **Bearings (`IRC:83`):** Twin **`pot_ptfe` or `spherical`** bearings aligned under box webs to eliminate overturning lift under sharp curves/eccentric Class 70R.
- **Piers:** Sleek `hammer` or `multi` piers; lighter superstructure than `box` cuts Zone IV/V seismic forces substantially.
