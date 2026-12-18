# 01_MASTER_INDEX.md — `bridge-gfc-suite` (`v3.0`) संपूर्ण फ़ाइल, `11` ड्राफ्ट्समैन कॉम्पोनेंट्स (`CMP-01..11`) एवं `35` रेफ़रेंस शीट टेम्पलेट्स मास्टर इंडेक्स

> **अनिवार्य नियम (`K-280`, `K-293`, `K-300`, `K-304`, `K-305`):**
> काम शुरू करने से पहले [00_SKILL_SOUL.md](file:///C:/Users/LAPTOP%20PC/.gemini/config/skills/bridge-gfc-suite/00_SKILL_SOUL.md) के साथ इस मास्टर इंडेक्स को पढ़ें, सबसे पहले **`scripts/draftsman_orchestrator.py`** से कॉम्पोनेंट उपलब्धता व Stop-and-Ask Gate जाँचें (`DRAFTSMAN_COMPONENTS_REGISTRY.json`), और हर ब्रिज-स्किल रिस्पॉन्स में दोनों फ़ाइलों का लिंक शामिल करें।

---

## भाग 0 (प्राथमिक इंजन — `v3.0`, `K-305`) — ड्राफ्ट्समैन स्टेप-बाय-स्टेप कॉम्पोनेंट इंजन (`draftsman_components/` + `component_drafting_sops/`)

> **क्यों यही प्राथमिक इंजन है (`K-305`):** किसी भी रैंडम स्पैन, चौड़ाई, ऊँचाई, स्क्यू, फाउंडेशन (`open_raft` / `bored_pile`), पियर स्टाइल (`circular_columns` / `wall_stadium`), या कंडीशनल टॉगल पर **असली `IRC:112 / IS:1786 / IRC:78` `Ast_req / Asv_req` ऑटो-साइज़िंग (`0 DEFICIT`)**, **सिंगल-पॉलीलाइन `135°` स्टिरप (`P-GLB-02`)**, **डुअल-मोड `K-300A/B` रीबार**, **100% द्वि-दिशात्मक BBS पैरिटी**, और **सिंक्रोनस `1:1 mm` `.DXF` + `.LSP` + `300/350 DPI` `_WHITE.pdf/.png`** देता है!

### सक्रिय ड्राफ्ट्समैन कॉम्पोनेंट्स (`CMP-01` .. `CMP-11` — सभी `17/17` केसेज़ + `4-Gate QA` + Vision सत्यापित!)
| ID | Python Builder (`draftsman_components/`) | Draftsman SOP (`component_drafting_sops/`) | ब्रिज टाइप्स | प्रमुख फ़्लेक्सिबिलिटी व कंडीशनल टॉगल्स |
| :-: | :--- | :--- | :--- | :--- |
| **`CMP-01`** | `cmp_01_gad_bridge.py` | `01_GAD_BRIDGE_DRAFTSMAN_SOP.md` | `SLAB, BOXB, TBEAM, PSCI, SPLATE` | `1..12` रैंडम स्पैन्स (`spans_m`/`spans_mm`), `open_raft`/`bored_pile`, `show_stone_pitching` ON/OFF, skew |
| **`CMP-02`** | `cmp_02_rcc_t_girder.py` | `02_RCC_T_GIRDER_DRAFTSMAN_SOP.md` | `TBEAM` | `10..30m` रैंडम स्पैन, कंडीशनल कर्टेलमेंट `B1A`, कंडीशनल स्किन `B3` (`d_web>750`), `2L/4L` स्टिरप्स, कंडीशनल लग्स `L1` |
| **`CMP-03`** | `cmp_03_rcc_solid_slab.py` | `03_RCC_SOLID_SLAB_DRAFTSMAN_SOP.md` | `SLAB` | `4..15m` स्पैन, `M1..M4` बॉटम/टॉप/डिस्ट मैट्स (`Ast` ऑटो-साइज़्ड), स्प्लिट प्लान + लॉंगिट्यूडिनल सेक्शन |
| **`CMP-04`** | `cmp_04_rcc_box_culvert.py` | `04_RCC_BOX_CULVERT_DRAFTSMAN_SOP.md` | `BOXB` | `1..4` सेल्स, `2..10m` वेंट, `45°` कॉर्नर हंच (`BH1`), आउटर/इनर फ़्रेम्स (`BF1/BF2`), ऑटो-स्केल |
| **`CMP-05`** | `cmp_05_psc_i_girder.py` | `05_PSC_I_GIRDER_DRAFTSMAN_SOP.md` | `PSCI` | `22..52m` स्पैन, `3..6` पैराबोलिक `19T13` PT केबल्स + `L/8` ऑर्डिनेट टेबल, `SP20` स्पाइरल्स, `Ast/Asv` रीबार |
| **`CMP-06`** | `cmp_06_deck_and_barrier.py` | `06_DECK_SLAB_AND_CRASH_BARRIER_DRAFTSMAN_SOP.md` | `TBEAM, PSCI, SPLATE` | `7.5..22m` विद्थ, `2.5%` कैम्बर, `D1..D4` मैट्स, कंडीशनल इनवर्ड-नॉर्मल M40 NJ क्रैश बैरियर (`CB1/CB2`) |
| **`CMP-07`** | `cmp_07_cross_girder_diaphragm.py` | `07_CROSS_GIRDER_DIAPHRAGM_DRAFTSMAN_SOP.md` | `TBEAM, PSCI` | `3..6` गर्डर्स, `end_jacking` बनाम `intermediate`, कंडीशनल सर्पेन्टाइन जैकिंग मेश `JM` |
| **`CMP-08`** | `cmp_08_pier_and_cap.py` | `08_PIER_AND_CAP_DRAFTSMAN_SOP.md` | `SLAB, TBEAM, PSCI, SPLATE` | `circular_columns` (`1..4` कॉल्स) बनाम `wall_stadium`, टेपर्ड कैप, कंडीशनल सीस्मिक स्टॉपर्स `ST1` |
| **`CMP-09`** | `cmp_09_abutment_and_return_wall.py` | `09_ABUTMENT_AND_RETURN_WALL_DRAFTSMAN_SOP.md` | `SLAB, TBEAM, PSCI, SPLATE` | `3..12m` ऊँचाई, अर्थ/फ्रंट फ़ेस `Ast`, डर्ट वॉल, `300×300` कॉर्बेल, कंडीशनल रिटर्न वॉल्स `RW1` व स्टॉपर्स `ST1` |
| **`CMP-10`** | `cmp_10_foundation_open_or_pile.py` | `10_FOUNDATION_OPEN_OR_PILE_DRAFTSMAN_SOP.md` | `SLAB, TBEAM, PSCI, SPLATE` | `open_raft` (`LxBxD`) बनाम `bored_pile` (`NxM` ग्रिड, `Ø800..1500`, इनवर्ड `90°` हुक्स, `1:25` Sec C-C) |
| **`CMP-11`** | `cmp_11_composite_steel_girder.py` | `11_COMPOSITE_STEEL_GIRDER_DRAFTSMAN_SOP.md` | `SPLATE` | `18..50m` स्पैन, वेल्डेड प्लेट्स, कंडीशनल HSFG फ़ील्ड स्प्लाइस (`>14m`), शियर स्टड्स, K-ब्रेसिंग, प्री-कैम्बर व स्टील शेड्यूल |

### `v3.0` कोर इंजन एवं ऑर्केस्ट्रेटर फ़ाइलें
| फ़ाइल | उद्देश्य |
| :--- | :--- |
| `scripts/draftsman_orchestrator.py` | **प्राथमिक `v3.0` CLI ऑर्केस्ट्रेटर:** Handover `.ZIP`/`.JSON` या डायरेक्ट CLI फ़्लैग्स + `--only CMP-XX` + `--overrides-json`, `K-304/K-305` Stop-and-Ask Gate, व स्वतंत्र 4-Gate QA मैनिफ़ेस्ट! |
| `draftsman_components/DRAFTSMAN_COMPONENTS_REGISTRY.json` | सक्रिय `CMP-01..11` व नियोजित Stop-and-Ask `CMP-12..15` (`Well Caisson`, `PSC Box`, `Steel Truss/Arch`, `Cable-Stayed/Extradosed`) की रजिस्ट्री |
| `draftsman_components/__init__.py` | एकीकृत `build_draftsman_component(component_id, spec, out_dir, stem)` डिस्पैचर |
| `sheet_templates_lib/rebar_area_engine.py` | **`IRC:112-2020 / IS:1786 / IRC:78` बार-एरिया ऑटो-साइज़र (`0 DEFICIT`):** `size_flexural_bars`, `size_shear_stirrups`, `size_side_face_skin_bars`, `size_slab_spacing_bars`, `size_circular_column_bars`, `compute_layer_dot_coordinates`, `verify_zero_deficit` |
| `sheet_templates_lib/sheet_cad_engine.py` | **ड्यूल `.DXF` + `.LSP` सिंगल-पॉलीलाइन CAD इंजन:** 1-पॉलीलाइन `135°` सीस्मिक स्टिरप (`P-GLB-02`), `SP:34` `|<---◎--->|` + `⌢` रेंज एरोज़, `IS:2502` वेक्टर-शेप BBS टेबल, 100% BBS मार्क-पैरिटी गेट, और `350 DPI` जेट-ब्लैक प्लॉटर |
| `component_drafting_sops/00_DRAFTSMAN_SOP_INDEX.md` | सभी `11` कॉम्पोनेंट SOPs (`01..11`) का संक्षिप्त इंडेक्स |

---

## भाग 1 (पार्ट-2 कंसल्टेंट रेफ़रेंस शीट लाइब्रेरी) — `sheet_templates_lib/` (`PACK-01..04` | `35` मॉड्यूल्स / `41` रेफ़रेंस शीट्स)

> **कब उपयोग करें:** जब किसी प्रोजेक्ट को हमारे पिक्सल-सत्यापित NHAI/PWD रेफ़रेंस ब्लूप्रिंट के हूबहू 1-से-1 बहु-शीट सेट (`PACK-01..04`) की आवश्यकता हो, या नए कॉम्पोनेंट SOPs के लिए रेफ़रेंस डिटेलिंग देखनी हो।

- **रजिस्ट्री व पैक मैचर:** `sheet_templates_lib/TEMPLATE_PACKS_REGISTRY.json` (`PACK-01..04` सक्रिय), `SHEET_LIBRARY_REGISTRY.json`, `scripts/template_pack_matcher.py`
- **Suite 1 (`PACK-01`, 5 शीट्स):** `sht_psc_igirder_gad_sh01..02`, `sht_psc_igirder_sub_sh03..05` (PSC GAD & Abutment Open/Pile)
- **Suite 2 (`PACK-02`, 10 शीट्स):** `sht_psc_igirder_sup_sh01..10` (Bearings, Parabolic PT Cables, End-Block Spirals/M1, Dimensions, Deck, Cross-Girders, Precast L-Girder)
- **Suite 3 (`PACK-03`, 11 शीट्स):** `sht_rcc_tgirder_sh01..09` (Skew/Square GAD, Main Girder Dim & Reinf, Lifting Lugs, End XG, Deck+NJ Barrier, Elastomeric Bearing, Modular 3/4/5-Girder & Multi-Span Major GAD)
- **Suite 4 (`PACK-04`, 15 शीट्स):** `sht_steel_composite_sh01..11` (Composite Steel GAD, Deck+Shear Studs, Bolted Cross-Girder & K-Bracing, Top/Foundation Plans, Wall Abutment, Single/Split Bored Pile & Pile Caps, Cutwater Wall Pier & 6-Leg Tapered Pier Cap)

---

## भाग 2 — संपूर्ण स्किल फ़ोल्डर एवं सहायक फ़ाइल इंडेक्स (`bridge-gfc-suite/`)

| श्रेणी | पाथ (`bridge-gfc-suite/` के सापेक्ष) | उद्देश्य व कब उपयोग करें |
| :--- | :--- | :--- |
| **1. आत्मा फ़ाइल** | `00_SKILL_SOUL.md` | स्किल के अटल सिद्धांत (`K-280..K-305`) — हर सेशन के आरंभ में पढ़ना व हर रिस्पॉन्स में लिंक देना अनिवार्य। |
| **2. मास्टर इंडेक्स** | `01_MASTER_INDEX.md` | **यह फ़ाइल** — `v3.0` के सभी `11` ड्राफ्ट्समैन कॉम्पोनेंट्स, SOPs, रेफ़रेंस शीट्स व सहायक फ़ाइलों का इंडेक्स। |
| **3. मुख्य गाइड्स** | `SKILL.md`, `QUICKSTART.md`, `INSTALL_AND_TRANSFER_GUIDE.md`, `00_START_HERE_TEAM_COMMON_GUIDE.md`, `TEAM_MASTER_INDEX.md` | वर्कफ़्लो, CLI कमांड्स, पोर्टेबल इंस्टॉलेशन और लाइव टीम सिंक डैशबोर्ड। |
| **4. `v3.0` ड्राफ्ट्समैन कॉम्पोनेंट्स (प्राथमिक)** | `draftsman_components/` (`DRAFTSMAN_COMPONENTS_REGISTRY.json`, `__init__.py`, `cmp_01..cmp_11`) + `component_drafting_sops/` (`00..11`) | **प्राथमिक `v3.0` इंजन (`K-305`)** — रैंडम स्पैन/टॉगल्स + `IRC:112` `Ast/Asv` `0 DEFICIT` + ड्यूल `.DXF/.LSP` + 100% BBS पैरिटी। |
| **5. मानकीकृत रेफ़रेंस शीट लाइब्रेरी (पार्ट-2)** | `sheet_templates_lib/` (`sheet_cad_engine.py`, `rebar_area_engine.py`, `35` `sht_*.py`, `TEMPLATE_PACKS_REGISTRY.json`, `SHEET_LIBRARY_REGISTRY.json`) | कोर सिंगल-पॉलीलाइन CAD + `Ast/Asv` इंजन व `41` पिक्सल-सत्यापित कंसल्टेंट रेफ़रेंस शीट टेम्पलेट्स। |
| **6. ऑर्केस्ट्रेटर, ऑडिट व रिपोर्ट स्क्रिप्ट्स** | `scripts/draftsman_orchestrator.py` (**प्राथमिक `v3.0` CLI**), `scripts/template_pack_matcher.py`, `scripts/hd_view_8x_subcrop_auditor.py`, `scripts/surgical_hd_crop.py`, `scripts/build_draftsman_component_pilot.py`, `export_clean_skill.py`, `run_v2_complete_suite.py`, `ingest_v2_handover.py`, `build_v2_report_and_estimate.py`, `render_3d_model_view.py`, `skill_evolver.py`, `team_sync_indexer.py` | कॉम्पोनेंट ऑर्केस्ट्रेशन, 4-Gate QA, `350–600 DPI` विज़न ऑडिट, डिजाइन रिपोर्ट (`.DOCX/.PDF`), BOQ (`.XLSX/.PDF`), और सेल्फ़-इवॉल्वर। |
| **7. प्रिकॉशन बैंक (`9` फ़ाइलें)** | `precautions/INDEX.md`, `GLOBAL_CAD_AND_DIMENSION_PRECAUTIONS.md` (`P-GLB-02` सहित), `VIEW_*.md`, `BRIDGE_*.md` | लाइव AutoCAD व `3,361` रेफ़रेंस सब-क्रॉप्स से सीखी गई सभी ड्राफ्टिंग सावधानियाँ। |
| **8. सत्यापित कोड्स, नॉलेज बेस व वायरिंग** | `verified_codes/`, `knowledge_base/` (`irc_05..112`, HSR/JKSOR, `12` `bt_*.md`, 4-सुइट रिसर्च), `templates/*.json`, `rules/`, `styles/`, `learning/`, `examples/` | IRC कोड संदर्भ, SOR दरें, पैरामेट्रिक वायरिंग स्कीमा, नियम व लर्निंग लेजर। |
| **9. रेफ़रेंस डॉक्यूमेंट क्रॉप्ड HD इमेजेज़ (`K-301`)** | `reference_hd_crops/INDEX.md`, `MANIFEST.json`, `01_PSC_GAD_Sub/`, `02_PSC_Sup/`, `03_RCC_TGirder/`, `04_Composite_Steel/` | चारों ब्रिज रेफ़रेंस सुइट्स (`41` शीट्स / `3,295` क्लीन नॉन-ब्लैंक HD क्रॉप्ड इमेजेज़, ZERO `.zip`/PDF)। |
