# Bridge Type Guide: Steel Tied / Bowstring Arch (`arch`)
**Code Reference:** IRC:24-2010 | IRC:22-2015 | IS:800-2007 | IRC:112-2020 | Bridge Code: `arch`

## 1. Applicability & Span Domain
- **Usual Span Range:** Single clear span **`80.0 m` to `250.0 m`** (`eco = 150.0 m`). Always single-span self-anchored tied arch (`Ls = 0`) where longitudinal horizontal tension tie (integrated inside composite deck / tie girder) balances horizontal arch thrust!
- **Best Use Cases:** Wide Railway Over Bridges (`ROBs` crossing multiple electrified tracks at heavy skew where intermediate piers are forbidden), urban landmarks, canals requiring unobstructed single span without central piers.
- **When to Switch Away:** Span `< 70 m` (`truss` or `splate`/`sbox` much more economical); multi-span continuous river crossings >250 m (`extra` or `cs`).

## 2. Geometry & Proportioning Rules
- **Rise-to-Span Ratio (`rise`):** Stage-1 provides `1 in 5`, `1 in 6` (default), `1 in 7` -> Arch Crown Rise `f = L / rise` (~`25 m` on `150 m` span). Steeper arches (`1 in 5`) lower arch rib axial compression & horizontal tie tension; flatter arches (`1 in 7`) save rib steel tonnage & wind area at cost of higher thrust.
- **Box Arch Ribs (`arch`):** Twin hollow welded steel box ribs (`b ~ 1200–1600 mm`, `t ~ 25–40 mm`, `bt = W - 1.4m` / outside crash barriers), joined overhead along crown zone by torsional K-bracing / portal struts (`headroom >= 5.5 m`!).
- **Vertical / Network Hangers + Composite Deck:** High-tensile vertical steel rods / locked-coil cables (`nH ~ 18–24` per side) suspend longitudinal box tie-girders + transverse floor cross-girders + `220–250 mm` concrete deck slab (`D ~ 1.4–2.5 m`).

## 3. IRC Governing Clauses & Design Checks
- **In-Plane & Out-of-Plane Arch Rib Buckling (`IRC:24`):** Non-linear P-Delta buckling under asymmetric Class 70R half-span loading (critical mode!), wind pressure (`33–50 m/s`) on exposed ribs, hanger snap fatigue/tension loss.
- **Tie Tension + Bending:** Horizontal tie carries huge tension (`H = w*L^2 / (8*f)`) + local deck longitudinal bending between hanger nodes. Concrete deck in composite tie girder must be checked for tensile cracking / prestressed longitudinal post-tensioning ties!
- **Foundation Advantage:** Because tie absorbs horizontal thrust internally, abutments only carry **vertical reaction + wind/seismic** (unlike true masonry/concrete fixed arches!).

## 4. Substructure, Bearings & Foundation Pairing
- **Bearings (`IRC:83`):** Heavy high-load **`pot_ptfe` or `spherical`** bearings capable of big longitudinal thermal/elastic tie elongation movements (`delta = H*L/(E*A)` + thermal).
- **Abutments:** Robust solid wall / pile cap abutments (`pile15`/`well` on soft alluvial river banks; `open`/`raft` on rock/dense strata).
