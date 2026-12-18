# 01_MASTER_INDEX.md — `bridge-gfc-suite` (`v4.0`) मास्टर इंडेक्स (3D-First BIM Engine + A1 Composer + `41`-Sheet Reference Library)

> **अनिवार्य नियम (`K-280`, `K-293`, `K-305`, `K-306`, `K-307`, `K-308`, `K-309`):**
> काम शुरू करने से पहले [00_SKILL_SOUL.md](file:///C:/Users/LAPTOP%20PC/.gemini/config/skills/bridge-gfc-suite/00_SKILL_SOUL.md) के साथ इस मास्टर इंडेक्स को पढ़ें, पहले **`v4.0` 3D-First इंजन (`core_3d/` + `components_3d/`)** को प्राथमिकता दें, और हर ब्रिज-स्किल रिस्पॉन्स में दोनों फ़ाइलों का लिंक शामिल करें।

---

## भाग 0 (प्राथमिक इंजन — `v4.0`, `K-306 / K-307 / K-308 / K-309`) — 3D-First OpenCASCADE Component BIM → Universal 2D Views & A1 Sheets

### 0.1 कोर 3D-to-2D इंजन, हैंडओवर एडैप्टर व A1 शीट कंपोज़र (`core_3d/`)
| फ़ाइल | उद्देश्य एवं मुख्य क्षमता |
| :--- | :--- |
| `3D_TO_2D_CONVERSION_RULEBOOK.md` | **अटल 8-Law 3D-to-2D नियम-पुस्तिका** (`ISO 3766`, `ISO 128-3`, `SP:34`, `IS:2502`, `IRC:112`, `Tekla/Allplan` Cut-Depth, `K-307` Plane-Cut व Component Ownership) |
| `REBAR_VIEW_VISIBILITY_MATRIX.md` | **24-व्यू 3-Tier Rebar Visibility मैट्रिक्स (`K-308`)** — किस व्यू में कौन-सा सरिया `PRIMARY` (बोल्ड+BBS), कौन-सा `INTERFACE` (म्यूटेड `REF.`), और कौन-सा `SUPPRESSED` (0 भीड़) होगा |
| `core_3d/rebar_engine_3d.py` | **Cover-Cage + 4-Primitive 3D Rebar + Zero-Clash इंजन:** `Shapely` इनवर्ड पॉलीगॉन ऑफ़सेट, `135°` सिंगल-पॉलीलाइन स्टिरप (`P-GLB-02`), `NJ` डबल-स्लोप लूप, `cKDTree` `0`-Protrusion / `0`-Clash वेरिफ़ायर, `IS:2502` BBS |
| `core_3d/rebar_visibility_rules.py` | **प्रोग्रामेटिक 3-Tier Rebar Policy इंजन (`K-308`):** `resolve_view_rebar_policy(view_role)` — सभी मानक Superstructure, Substructure, Foundation, PSC, Steel Composite व Box Culvert व्यूज़ के लिए ऑटो-क्लासिफ़ायर |
| `core_3d/view_extractor_2d.py` | **Universal Plane-Cut & Component-Owned 2D Extractor (`K-307`):** `CutPlaneSpec` (व `z_surface_fn`), `<COMP>__*` लेयर्स + `<VIEW_ID>__<COMP>` AutoCAD ब्लॉक्स, Law-3 4-Case क्लासिफ़ायर, Shapely क्लिपिंग, Nearest-Anchor स्नैप, ISO `90°` वर्टिकल डिम्स, `2D Text-Collision Gate`, Pure `1:1 mm` `.DXF` + `.LSP` + `300 DPI _WHITE.pdf/.png` |
| `core_3d/handover_adapter.py` | **Unified App-to-Skill Handover Adapter (`K-309`):** `design-line-smart-bridge-v2` (`v7.x` / `v8.0` `.ZIP` + `.STEP`) पढ़कर Level-1 Readiness Gate जाँचता है व सीधे `3D-CMP-01..07` पैरामीटर तैयार करता है |
| `core_3d/sheet_composer_a1.py` | **Layer-3 Consultant A1 (`841×594 mm`) GFC & GAD Composer (`--pack-sheet`):** Pure `1:1 mm` 3D व्यूज़ को ऑटो-स्केल कर A1 शीट (Left 72% Grid + Right 28% Tower: `IS:2502` BBS, `K-309` QA Box, `IRC:112` `Ld/Lap` टेबल, General Notes, Titleblock) तथा 3D-Massing-to-GAD (`HFL/LWL/Bed/Scour/RL` + `--show-stone-pitching` टॉगल) बनाता है |

### 0.2 `v4.0` 3D Component Templates (`components_3d/` — सभी 7 मुख्य ब्रिज कॉम्पोनेंट ACTIVE & 0-CLASH VERIFIED!)
| ID | मॉड्यूल (`components_3d/`) | स्थिति | दायरा व HD रेफ़रेंस-सत्यापित क्षमता (`K-309`) |
| :-: | :--- | :-: | :--- |
| **`3D-CMP-01`** | `cmp3d_01_tbeam_slab.py` | **ACTIVE & VERIFIED** | **RCC T-Beam + Integral 2.5% Cambered Deck + Diaphragms + M40 NJ Barriers:** ANY स्पैन (`12m..26m`), चौड़ाई, गर्डर संख्या, **`0°..25°` Skew**, `0` Protrusion, `0` Clash, `0` Text Collisions, `7` Pure `1:1 mm` Views + `.STEP` |
| **`3D-CMP-02`** | `cmp3d_02_psc_igirder.py` | **ACTIVE & VERIFIED** | **Precast PSC I-Girder + Parabolic PT Tendons + End-Block Bursting Spirals (`SP20`) + Shear-Key Loops (`02_PSC_Sup` HD Ref):** 6-स्टेशन लॉफ़्टेड I-गर्डर + `2..6` पैराबोलिक HDPE डक्ट्स + `3` Pure `1:1 mm` Views |
| **`3D-CMP-03`** | `cmp3d_03_steel_composite.py` | **ACTIVE & VERIFIED** | **Composite Steel Plate I-Girder + Web Stiffeners + K-Bracing + Ø22 Shear Studs + Cambered RCC Deck (`04_Composite_Steel` HD Ref):** स्ट्रक्चरल स्टील MT + रीबार BBS + `2` Pure `1:1 mm` Views |
| **`3D-CMP-04`** | `cmp3d_04_box_culvert.py` | **ACTIVE & VERIFIED** | **Parametric `1..4`-Cell Monolithic RCC Box Culvert + `300×300` `45°` Corner Haunches + Portal Frame & `45°` Diagonal Haunch Bars:** `0` Clash + `2` Pure `1:1 mm` Views |
| **`3D-CMP-05`** | `cmp3d_05_pier_cap.py` | **ACTIVE & VERIFIED** | **Circular (`1..4` Cols) / Wall Cutwater Pier + Tapered Hammerhead Pier Cap (6-Leg Stirrups) + Pedestal Meshes (`04_Composite_Steel` HD Ref):** `0` Clash + `3` Pure `1:1 mm` Views |
| **`3D-CMP-06`** | `cmp3d_06_abutment.py` | **ACTIVE & VERIFIED** | **Wall Abutment Stem + Chamfered Cap + Dirt Wall + `45°` Approach Corbel (`D8 = 8b` Diagonal!) + Sloped Return Wings (`01_PSC_GAD_Sub` HD Ref):** `0` Clash + `2` Pure `1:1 mm` Views |
| **`3D-CMP-07`** | `cmp3d_07_foundation.py` | **ACTIVE & VERIFIED** | **Dual-Mode Foundation (`pile_cap` `NxM` Bored Piles @ `3.0D` w/ 1000mm anchored dowels & 2-zone hoops OR `open_footing` Tapered Raft w/ sloped top mat & U-chairs):** `0` Clash + `2` Views each |
| **`CLI E2E`** | `scripts/run_v4_from_handover.py` | **ACTIVE & VERIFIED** | **One-Command App Handover `.ZIP` → Full 3D-First Bridge Suite:** Level-1 Gate + `3D-CMP-01..07` + Level-2 `0`-Clash QA + Unified `IS:2502` BBS `.CSV` + Optional `--pack-sheet` Layer-3 A1 GFC & GAD Sheets! |

---

## भाग 1 (फ़ॉलबैक 2D इंजन — `v3.0`, `K-305`) — Draftsman 2D Component Builders (`draftsman_components/` + `component_drafting_sops/`)

> **कब उपयोग करें:** जब कोई कॉम्पोनेंट (`CMP-01..CMP-11`) अभी `components_3d/` (`v4.0`) में न बना हो (जैसे अभी Pier, Abutment, Foundation, PSC, Steel, Box के लिए), या तुरंत पूर्ण A1 शीट पैक चाहिए हो।

- **ऑर्केस्ट्रेटर व रजिस्ट्री:** `scripts/draftsman_orchestrator.py` + `draftsman_components/DRAFTSMAN_COMPONENTS_REGISTRY.json` (`CMP-01..11` सक्रिय; `CMP-12..15` Stop-and-Ask Gate!)
- **सक्रिय `v3.0` बिल्डर्स (`CMP-01..11`):**
  - `CMP-01` (`cmp_01_gad_bridge.py`), `CMP-02` (`cmp_02_rcc_t_girder.py`), `CMP-03` (`cmp_03_rcc_solid_slab.py`), `CMP-04` (`cmp_04_rcc_box_culvert.py`), `CMP-05` (`cmp_05_psc_i_girder.py`), `CMP-06` (`cmp_06_deck_and_barrier.py`), `CMP-07` (`cmp_07_cross_girder_diaphragm.py`), `CMP-08` (`cmp_08_pier_and_cap.py`), `CMP-09` (`cmp_09_abutment_and_return_wall.py`), `CMP-10` (`cmp_10_foundation_open_or_pile.py`), `CMP-11` (`cmp_11_composite_steel_girder.py`)
- **साझा `IRC:112` व CAD इंजन:** `sheet_templates_lib/rebar_area_engine.py` (`0 DEFICIT` ऑटो-साइज़र) और `sheet_templates_lib/sheet_cad_engine.py` (A1 शीट + Vector BBS + `P-GLB-02` `135°` स्टिरप)

---

## भाग 2 (पार्ट-2 रेफ़रेंस लाइब्रेरी एवं सहायक फ़ोल्डर) — `sheet_templates_lib/` (`41` रेफ़रेंस शीट्स) व `reference_hd_crops/` (`3,295` HD क्रॉप्स)

| श्रेणी | पाथ (`bridge-gfc-suite/` के सापेक्ष) | उद्देश्य |
| :--- | :--- | :--- |
| **1. आत्मा व इंडेक्स** | `00_SKILL_SOUL.md`, `01_MASTER_INDEX.md`, `SKILL.md` | `v4.0` मुख्य गाइड व Pre-Flight नियम |
| **2. 3D-First कोर (`v4.0`)** | `core_3d/`, `components_3d/`, `3D_TO_2D_CONVERSION_RULEBOOK.md`, `REBAR_VIEW_VISIBILITY_MATRIX.md`, `scripts/test_v4_cmp3d_01_stress.py` | **प्राथमिक `v4.0` 3D-to-2D BIM इंजन** |
| **3. 2D ड्राफ्ट्समैन फ़ॉलबैक (`v3.0`)** | `draftsman_components/`, `component_drafting_sops/`, `scripts/draftsman_orchestrator.py` | अनबिल्ट 3D कॉम्पोनेंट्स हेतु `v3.0` 2D फ़ॉलबैक + SOP संदर्भ |
| **4. रेफ़रेंस शीट्स (`PACK-01..04`)** | `sheet_templates_lib/` (`35` `sht_*.py`, `TEMPLATE_PACKS_REGISTRY.json`, `SHEET_LIBRARY_REGISTRY.json`) | `41` पिक्सल-सत्यापित भारतीय कंसल्टेंट रेफ़रेंस शीट्स |
| **5. रिपोर्ट, BOQ, ऑडिट व इवॉल्वर** | `scripts/run_v2_complete_suite.py`, `ingest_v2_handover.py`, `build_v2_report_and_estimate.py`, `hd_view_8x_subcrop_auditor.py`, `surgical_hd_crop.py`, `skill_evolver.py` | Design Report (`.DOCX/.PDF`), BOQ (`.XLSX/.PDF`), 8× Vision ऑडिट व हेल्थ-चेक |
| **6. प्रिकॉशन्स व नॉलेज बेस** | `precautions/` (`9` फ़ाइलें), `knowledge_base/` (`25` फ़ाइलें), `templates/`, `rules/`, `styles/`, `learning/`, `verified_codes/` | IRC कोड नियम, HSR/JKSOR दरें, व लाइव AutoCAD से सीखी सावधानियाँ |
| **7. रेफ़रेंस HD क्रॉप्स (`3,295`)** | `reference_hd_crops/` (`01_PSC_GAD_Sub`, `02_PSC_Sup`, `03_RCC_TGirder`, `04_Composite_Steel`) | चारों रेफ़रेंस सुइट्स के पिक्सल-सत्यापित HD क्रॉप्ड इमेजेज़ |
| **8. पब्लिक GitHub रिपो (`K-309`)** | `https://github.com/aryanmoonddigitalstore/bridge-gfc-suite` | पूर्ण स्किल का सार्वजनिक वर्ज़न-कंट्रोल्ड स्रोत |
