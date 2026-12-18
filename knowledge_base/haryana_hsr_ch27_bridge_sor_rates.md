# Haryana PWD Schedule of Rates — Chapter 15 & Chapter 27 Bridge Works (`haryana_hsr_ch27`)

**Scope:** Canonical Haryana PWD B&R / HSR Bridge & Foundation Schedule of Rates (`--sor haryana_hsr_ch27`) wired into `scripts/build_v2_report_and_estimate.py` and overridable via `learning/CUSTOM_SOR_RATES.json` (`python scripts/skill_evolver.py add-sor-rate ...`).

| Item Key | HSR Code | Description | Unit | Base Rate (INR) | MoRTH / Code Ref |
|---|---|---|---|---:|---|
| `excavation` | `HSR-15.1` | Earthwork in excavation for bridge foundations incl. shoring, dewatering & dressing | `cum` | `285.00` | HSR Ch.15 / MoRTH 304 |
| `pcc_m15` | `HSR-15.8.1` | Plain Cement Concrete M15 levelling course (150 mm) under foundations & approach slabs | `cum` | `5,480.00` | HSR Ch.15 / MoRTH 1700 |
| `rcc_fnd` | `HSR-15.8.8` | RCC M35 grade in pile caps / open foundations complete with formwork (excl. steel) | `cum` | `7,650.00` | HSR Ch.15 / MoRTH 2100 |
| `pile_1000` | `HSR-27.04A` | Bored cast-in-situ RCC piles Dia 1000 mm in M35 concrete via rotary rig & tremie (excl. cage) | `rm` | `12,800.00` | HSR Ch.27 / MoRTH 1100 |
| `pile_1200` | `HSR-27.04B` | Bored cast-in-situ RCC piles Dia 1200 mm in M35 concrete via rotary rig & tremie (excl. cage) | `rm` | `16,900.00` | HSR Ch.27 / MoRTH 1100 |
| `pile_1500` | `HSR-27.04C` | Bored cast-in-situ RCC piles Dia 1500 mm in M35 concrete via rotary rig & tremie (excl. cage) | `rm` | `23,800.00` | HSR Ch.27 / MoRTH 1100 |
| `well_conc` | `HSR-27.06` | RCC M35 grade in well foundation curb, steining, bottom plug & well cap incl. sinking | `cum` | `10,400.00` | HSR Ch.27 / MoRTH 1200 |
| `pile_test` | `HSR-27.08` | Pile Integrity Testing (100% PIT) & Initial Vertical/Lateral Pile Load Test (IS:2911 Pt.4) | `Nos` | `1,65,000.00` | MoRTH Cl.1117 |
| `rcc_sub` | `HSR-27.10` | RCC M35 grade in substructure (piers, pier caps, abutment stem, dirt/return walls, pedestals) | `cum` | `8,150.00` | HSR Ch.27 / MoRTH 2200 |
| `backfill` | `HSR-4.32` | Granular sandy/gravel backfilling behind abutments & return walls in 150 mm compacted layers | `cum` | `890.00` | HSR Ch.4 / MoRTH 305 |
| `filter_media` | `HSR-27.14` | 600 mm thick graded stone aggregate filter media behind abutments & return walls | `cum` | `2,150.00` | HSR Ch.27 / MoRTH 2504 |
| `weep_hole` | `HSR-27.18` | Providing & fixing Dia 100 mm PVC weep holes @ 1.0 m c/c staggered with geotextile filter | `rm` | `360.00` | MoRTH Cl.2206 |
| `rcc_super` | `HSR-27.28` | RCC M35/M40 grade in superstructure (T-beam/slab/deck/diaphragms/box culvert) excl. steel | `cum` | `9,450.00` | HSR Ch.27 / MoRTH 2300 |
| `psc_super` | `HSR-27.30` | PSC M45/M50 grade in post-tensioned I-girders / box girders incl. formwork & launching | `cum` | `12,800.00` | HSR Ch.27 / MoRTH 1800 |
| `rebar_hysd` | `HSR-27.38` | Supplying, cutting, bending & placing HYSD Fe500D TMT reinforcement bars (IS:1786) | `MT` | `74,800.00` | HSR Ch.27 / MoRTH 1600 |
| `pt_strands` | `HSR-27.39` | HT Low-Relaxation 15.2 mm 7-ply LRPC Strands (1860 MPa) with HDPE ducts, stressing & grouting | `MT` | `1,78,000.00` | HSR Ch.27 / MoRTH 1800 |
| `steel_fab` | `HSR-27.41` | Supplying, fabricating (SAW), NDT, blasting, epoxy painting & launching Structural Steel E350 | `MT` | `1,28,500.00` | HSR Ch.27 / MoRTH 1900 |
| `brg_elast` | `HSR-27.45` | Supplying, testing & fixing Elastomeric Bearings (IRC:83 Pt.II) complete on epoxy pad | `Nos` | `38,500.00` | MoRTH Cl.2005 |
| `brg_pot` | `HSR-27.46` | Supplying, testing & fixing POT-PTFE / Spherical Bearings (IRC:83 Pt.III, FX/LG/TG/FR) | `Nos` | `1,68,000.00` | MoRTH Cl.2006 |
| `exp_joint` | `HSR-27.48` | Supplying & fixing Strip Seal Elastomeric Expansion Joint (up to 80 mm movement, IRC:SP:69) | `rm` | `15,200.00` | MoRTH Cl.2607 |
| `crash_barrier` | `HSR-27.50` | RCC M40 grade IRC:5 New Jersey Crash Barrier incl. steel shuttering & curing (excl. steel) | `rm` | `5,250.00` | MoRTH Cl.811 |
| `wearing_coat` | `HSR-27.52` | 65 mm thick Composite Wearing Coat (25 mm Mastic Asphalt + 40 mm BC) over waterproofing | `sqm` | `1,490.00` | MoRTH Cl.2702 |
| `waterproofing` | `HSR-27.53` | 4.5 mm thick APP Torch-On / Polymeric Waterproofing Membrane over shot-blasted deck | `sqm` | `620.00` | MoRTH Cl.2702 |
| `drain_spout` | `HSR-27.54` | Dia 100 mm CI/GI Drainage Spouts with grating trap & downspout pipe | `Nos` | `2,950.00` | MoRTH Cl.2705 |
| `approach_slab` | `HSR-27.56` | RCC M35 Approach Slab (3.5 m x 300 mm) complete with formwork (excl. steel) | `cum` | `8,350.00` | MoRTH Cl.2704 |
| `load_test` | `HSR-27.58` | Full-Scale Bridge Superstructure Proof Load Test (IRC:SP:51-2015) incl. report | `Nos` | `4,25,000.00` | IRC:SP:51 |
| `road_furniture` | `HSR-27.60` | Bridge Name Board, Reflective Studs, Chevrons, Road Marking & Safety Furniture | `LS` | `1,45,000.00` | MoRTH Cl.800 |
