# Bridge Drawing Scope, 3D Inspection & Saved Style Library Playbook (`v2.3`)

## 1. Strict Bridge-Engineering Scope Only (`K-142`)

`bridge-gfc-suite` is **exclusively** for **Bridge Engineering GAD, Superstructure, Substructure, Foundation, Bearing & Fabrication GFC Drawings, Design Reports & BOQ Estimates**. Never generate residential/building floor plans or non-bridge drawings with this skill.

### Canonical Bridge Drawing Components (`components_lib/PROGRAM_REGISTRY.json`)
| Component Program | Engineering Scope |
|---|---|
| `comp_gad_views` | Longitudinal Elevation (per-support river bed & scour), Double-Line Split Plan, Enlarged Pier/Bearing `DETAIL - 'B'` |
| `comp_superstructure` | RCC T-Beam, PSC I-Girder, Solid/Voided Slab, PSC Box, Multi-Cell RCC Box Culvert, Composite Steel Plate/Box/Truss/Arch |
| `comp_deck_diaphragm_bearings` | Cambered Deck Slab, IRC:5 NJ Crash Barrier (`D5`/`D5A`), End Cross-Girder (`260 mm` jack clearance), Pedestal `BP1` Mesh & `Sec I-I` |
| `comp_substructure` | Standard & Stepped Transition Pier Cap + Circular/Wall Pier Shaft (`SH05`); Concentric Abutment, Dirt Wall, `320x300` Corbel, U-Wings & Approach Slab (`SH06`) |
| `comp_foundations` | IRC:78 Pile Cap (`3.0D` pitch, `>=150 mm` clear overhang, inward `90 deg` pile hooks) + Bored Piles, Open/Raft Footing, Well Caisson |

---

## 2. Learnable & Switchable Drawing Style Library (`scripts/style_profile_manager.py`)

```bash
python -B scripts/style_profile_manager.py list
python -B scripts/style_profile_manager.py show design_line_consultant_a1
python -B scripts/style_profile_manager.py learn "<SAMPLE_PDF_OR_DXF>" --id "<style_id>" --name "<Style Name>"
python -B scripts/style_profile_manager.py set-default "<style_id>"
```

### Included Styles (100% Dual-Contrast ACI Palette, Closed-Filled Arrows, Zero Low-Contrast Yellow!)
1. **`design_line_consultant_a1`** *(Default)* — ISO A1 (`841x594 mm`), full-width 6-column bottom consultant titleblock + full K-285 Right Schedule Tower (`IS:2502` Vector BBS, Steel Fab, Compliance, Bearings, Design Basis, `IRC:112` `Ld/L0` Table & Boxed Notes).
2. **`irc_morth_right_strip_a1`** — Classic IRC / MoRTH / State PWD right-hand vertical schedule & sign-off tower (`closed_filled` arrows, circular bar-mark bubbles strictly for scheduled marks).

---

## 3. On-Demand 3D Model X-Ray & Dynamic Sheet Composition (`v2.3`)

```bash
# Inspect 3D OBJ geometry from Handover ZIP before/while detailing:
python -B scripts/render_3d_model_view.py "<HANDOVER_ZIP_OR_OBJ>" "<OUT_3D_VIEWS>" --focus all

# Run complete v2.3 GFC Suite (Components + Combined Sheets + Report + BOQ + 4-Gate QA):
python -B scripts/run_v2_complete_suite.py "<HANDOVER_ZIP_OR_JSON>" "<OUT_SUITE>" --style design_line_consultant_a1 --dpi 220

# Mandatory 350 DPI View-Crop & 8x Sub-Crop Visual Gate:
python -B scripts/hd_view_8x_subcrop_auditor.py "<OUT_SUITE>" --dpi 350 --grid 8
```
