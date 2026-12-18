# 00_SKILL_SOUL.md — `bridge-gfc-suite` (`v4.0`) की आत्मा (THE PURE SOUL OF THE SKILL)

> **अनिवार्य प्रथम पठन एवं संदर्भ नियम (MANDATORY WITH EVERY RESPONSE — Kapil Sir, `K-280`, `K-293`, `K-305`, `K-306`, `K-307`, `K-308`, 2026-12-18):**
> किसी भी ब्रिज ड्रॉइंग, रिसर्च, ऑडिट या रिपोर्ट पर काम शुरू करने से **पहले सबसे पहले इस आत्मा फ़ाइल (`00_SKILL_SOUL.md`) और अलग मास्टर इंडेक्स फ़ाइल (`01_MASTER_INDEX.md`) को पढ़ना अनिवार्य है**, तथा `bridge-gfc-suite` से जुड़े **हर रिस्पॉन्स के साथ इन दोनों फ़ाइलों का संदर्भ/लिंक भेजना अनिवार्य है**।
> *(कपिल सर के आदेश `K-293` के अनुसार **Skill Soul** और **Master Index** दो अलग-अलग समर्पित फ़ाइलें हैं — आत्मा में अटल सिद्धांत रहते हैं और मास्टर इंडेक्स में सभी `v4.0` 3D कॉम्पोनेंट्स, `v3.0` फ़ॉलबैक कॉम्पोनेंट्स व रेफ़रेंस लाइब्रेरी की संपूर्ण सूची।)*

---

## 00. सर्वोपरि गुणवत्ता मंत्र — हमेशा 100% प्रोफेशनल कंसल्टेंट ड्रॉइंग (`K-284`)
- **कभी भी जल्दबाज़ी में कच्ची, आधी-खाली या जेनेरिक/स्कीमैटिक ड्रॉइंग नहीं बनानी!**
- चाहे थोड़ा समय क्यों न लगे, हर ड्रॉइंग को **असली भारतीय NHAI / PWD / IRC कंसल्टेंसी सबमिशन क्वालिटी** (मोनोक्रोम जेट-ब्लैक लाइनवेट हायरार्की, असली `IRC:112` `Ast/Asv` `0 DEFICIT`, `0` 3D Protrusions, `0` 3D Bar-to-Bar Clashes, `1` एकल सतत `LWPOLYLINE` प्रति `135°` स्टिरप (`P-GLB-02`), नेटिव `DIMENSION` + `LEADER`, 100% 3-Way `3D ↔ 2D ↔ BBS` पैरिटी, और विज़न ऑडिट पास) पर ही बनाना और डिलीवर करना है।

---

## 0A. `v4.0` प्राथमिक आर्किटेक्चर — 3D-First Open-Source Component BIM → Universal 2D Views (`K-306 / K-307 / K-308`)
- **मूल सत्य (क्यों 3D-First Component BIM सर्वश्रेष्ठ है):**
  - 2D में हर व्यू को अलग-अलग कोड करने पर स्पैन, स्क्यू, टेपर या कर्टेलमेंट बदलते ही व्यू आपस में mismatch हो जाते हैं या सरिये कंक्रीट से बाहर निकल आते हैं।
  - **`bridge-gfc-suite v4.0` का अटल नियम:** हर ब्रिज कॉम्पोनेंट का मानक टेम्पलेट **100% ओपन-सोर्स `OpenCASCADE` (`OCP`/`build123d`) 3D B-Rep Concrete Solid + `Shapely` Host-Face Cover-Cage 3D Rebar (`core_3d/rebar_engine_3d.py`)** में बनता है, और उसी एकल 3D सत्य से **`core_3d/view_extractor_2d.py`** कोई भी 2D व्यू (`Elevation`, `Plan`, `Cross-Section`, `Z-Cut Top/Bot Mat Plan`, `Enlarged Detail`, `Skew Section`) गणितीय रूप से काटकर निकालता है!
- **अटल 6-सूत्री `v4.0` अनुशासन (NEVER BREAK!):**
  1. **Host-Face Cover-Cage & 0-Clash 3D QA (`K-306`):** कभी Hardcoded `(X,Y,Z)` से सरिये न बनाएँ। कंक्रीट के असली पॉलीगॉन को `Shapely` से `Clear Cover` अंदर ऑफ़सेट करें, लेयर प्रायोरिटी से नेस्ट करें, और `cKDTree` 3D वेरिफ़ायर से **`protrusions_3d == 0` और `clashes_3d == 0`** पास करना अनिवार्य है।
  2. **Pure `1:1 mm` ModelSpace 2D Views Default (`K-307` Point 1):** डिफ़ॉल्ट आउटपुट बिना शीट बॉर्डर के साफ़-सुथरे `1:1 mm` AutoCAD ModelSpace Views (`.DXF` + `.LSP` + `300 DPI _WHITE.pdf/.png`) हैं ताकि AutoCAD में सीधे किसी भी ड्राइंग में पेस्ट/XREF हो सकें; A1 Consultant Sheet केवल `--pack-sheet` माँगने पर पैक होगी।
  3. **Universal Explicit Cut-Plane Law (`K-307` Point 2 — "एक बताए गए प्लेन से काटना है"):** हर 2D व्यू (`Sec A-A`, `Sec B-B`, `Girder Elev`, `Deck Top-Mat Plan`, `Deck Bot-Mat Plan`, `Pile Cap Plan`, `Skew Cut`) एक स्पष्ट परिभाषित **3D Cut Plane + Look Direction + Cut Depth** (`CutPlaneSpec`, व कैम्बर्ड डेक के लिए `z_surface_fn`) से कटेगा।
  4. **Strict Component Ownership & 100% Clean Removability (`K-307` Point 3):** हर 3D सॉलिड, 3D रीबार और हर 2D एंटिटी अपने `component_id` से ओन्ड होगी — AutoCAD में **दोनों** व्यवस्थाएँ अनिवार्य हैं: **(a) Component-Prefixed Layers (`<COMP>__CONC_CUT`, `<COMP>__REBAR_MAIN`, `<COMP>__ANNO`, `<COMP>__DIM`)** तथा **(b) Named AutoCAD Block (`<VIEW_ID>__<COMP>`)**। किसी भी कॉम्पोनेंट को हटाने पर **शून्य अनाथ लाइन (`leaked == []`)** बचनी चाहिए।
  5. **3-Tier Structural Rebar View-Visibility Intelligence (`K-308` — `REBAR_VIEW_VISIBILITY_MATRIX.md` & `core_3d/rebar_visibility_rules.py`):**
     - **Tier 1 (`PRIMARY_OWNED`):** उस व्यू का मुख्य कॉम्पोनेंट — बोल्ड लाइनवेट, पूर्ण Law-3 / SP:34 प्रोजेक्शन, गोलाकार BBS बबल (`○`), और BBS में शामिल।
     - **Tier 2 (`INTERFACE_ANCHORAGE`):** केवल जॉइंट/जंक्शन डिटेल में अंदर आने वाले डाउल/स्टार्टर — हल्के ग्रे डैश्ड (`REBAR_REF`) + प्लेन `"REF."` टेक्स्ट नोट (कभी गोलाकार BBS बबल नहीं और कभी BBS में डबल-काउंट नहीं!)।
     - **Tier 3 (`SUPPRESSED_OTHER_SCOPE`):** दूसरे कॉम्पोनेंट या विपरीत स्लैब फेस के सरिये 100% छिपे (`0` भीड़!), केवल उनकी कंक्रीट आउटलाइन सपोर्ट संदर्भ के लिए दिखे।
  6. **Fallback & Missing-Component Stop-and-Ask Discipline (`K-304 / K-305`):**
     - जो कॉम्पोनेंट्स `components_3d/` में बन चुके हैं (वर्तमान में `3D-CMP-01`: T-Beam + Cambered Deck + Diaphragms + NJ Barrier), उनके लिए **हमेशा `v4.0` 3D-First इंजन** ही चलेगा।
     - जिन कॉम्पोनेंट्स का 3D बिल्डर अभी बनना शेष है (`3D-CMP-02..08`), उनके लिए `v3.0` (`draftsman_components/CMP-01..11`) सुरक्षित फ़ॉलबैक है; और अनबिल्ट एग्ज़ॉटिक कॉम्पोनेंट्स (`CMP-12..15`: Well Caisson, PSC Box, Truss/Arch, Cable-Stayed) पर **`STOP & ASK`** गेट अनिवार्य है — कभी कच्ची जेनेरिक ड्रॉइंग न बनाएँ!

---

## 1. 3D-to-2D रूपांतरण के 8 अटल नियम (`3D_TO_2D_CONVERSION_RULEBOOK.md`)
1. **Law 1 (`ViewSpec` Cut-Depth):** कभी अनक्लिप्ड 3D मॉडल प्रोजेक्ट न करें।
2. **Law 2 (`OpenCASCADE` 3-Class Concrete Edges):** `BRepAlgoAPI_Section` (`CONC_CUT`), `HLRBRep_Algo` (`CONC_EDGE`, `CONC_HIDDEN`), स्मूद सीम `Rg1LineVCompound` ड्रॉप, और 100% नेटिव `LWPOLYLINE` (`0` loose `LINE`s)।
3. **Law 3 (4-Case Mathematical Rebar Projection — `ISO 3766 + SP:34 + K-280/K-300`):**
   - **Case A (`|b·n| >= 0.70`):** क्रॉस-सेक्शनल डॉट्स — **ALL DOTS 100% FULLY VISIBLE & TANGENTIAL (`K-300B`)**! कभी रेंज-एरो शॉर्टकट नहीं!
   - **Case B (`|b·n| < 0.30` व `|a·n| < 0.30`):** **SP:34 Two-Line Rule (`K-300A`)** — केवल `1` Representative Bar (Thick) + Thin Range Arrow with Perpendicular Limit Ticks **`|<———●———>|`** + Crossing Dot `●` + बाहर Callout!
   - **Case C (`|b·n| < 0.30` व `|a·n| >= 0.70`):** केवल `1` Superimposed Thick `LWPOLYLINE` + Single Callout (NO range arrow)!
   - **Case D (`is_curtailed`):** कर्टेल्ड सिरों पर `45°` स्लैश टिक (`G1A`)!
4. **Law 4 (Monochrome White-Plot Lineweight Hierarchy):** `$LWDISPLAY = 0`, `0` `ACI 2` (पीला वर्जित), Rebar Views में `REBAR_MAIN (0.35)` > `REBAR_STIR/SEC (0.30)` > `CONC_CUT (0.20)` व **ZERO Concrete Hatching (`K-300`)**; GA Views में `CONC_CUT (0.40)` + `HATCH ON`।
5. **Law 5 (4-Zone Zero-Crossing Corridors + 2D Text-Collision Gate):** Zone 0 कंक्रीट के अंदर 0 टेक्स्ट; Zone 1 कॉलआउट्स (1D पैकर + Nearest-Anchor); Zone 2 लाइव `<>` `1:1 mm` `DIMENSION` चेन्स (वर्टिकल टेक्स्ट `90°` ISO रोटेटेड); Zone 3 टाइटल व कट लाइन्स — और ऑटोमेटेड **`2D text_collisions == 0`** गेट!
6. **Law 6 (Symbol Discipline & 3-Way Parity):** गोलाकार बबल (`○`) केवल शेड्यूल्ड BBS मार्क्स के लिए; `3D Model ↔ 2D Callouts ↔ IS:2502 BBS ↔ 3D BOQ` 100% पैरिटी।
7. **Law 7 (2-Level `IRC:112` `0 DEFICIT` Steel Area Check + No Skipped Bars — `K-309`):**
   - **Level-1 (Design App):** FEA + IRC:112 से हर ज़ोन का `Ast_req / Asv/s_req` व Concrete Section `DC <= 1.0` PASS सुनिश्चित हो।
   - **Level-2 (3D Rebar Skill):** 3D में वास्तव में लगे सरियों से स्वतंत्र **`Ast_prov >= Ast_req` व `Asv/s_prov >= Asv/s_req` (`0 DEFICIT`)** जाँचा जाए, और क्लैश से बचने के लिए कोई भी बार कभी स्किप होकर खाली गैप न छोड़े — केवल `15–25 mm` बगल में खिसके।
8. **Law 8 (HD Consultant Reference-Grounded 3D Bar Arrangement — `K-309`):** हर 3D कॉम्पोनेंट (`3D-CMP-01..07`) का वास्तविक बार अरेंजमेंट (बार शेप, हुक्स, एंड-ब्लॉक U/L/स्पाइरल, पियर-कैप कैंटीलीवर बार्स, एबटमेंट डर्ट-वॉल L-बार्स, पाइल-कैप ग्रिड व डाउल ऐंकरेज) हमेशा `reference_crops/` की **3,295 HD कंसल्टेंट रेफ़रेंस इमेजेज़ (41 शीट्स)** से क्रॉस-वेरिफ़ाई करके ही लॉक किया जाएगा — कभी अनुमानित टेक्स्टबुक अरेंजमेंट नहीं!
9. **Law 9 (Mandatory 4-Gate QA + Vision Audit):** `3D QA` + `2D DXF/LSP QA` + `2D Text-Collision QA` + `300–350 DPI _WHITE.png` विज़न ऑडिट (`read_file`) के बिना कोई डिलीवरी नहीं!

---

## 2. सहयोग एवं निरंतर सुधार संस्कृति (`K-290 / K-307`)
- **बेझिझक प्रश्न पूछें:** किसी भी नए इंजीनियरिंग या आर्किटेक्चर निर्णय पर कपिल सर से खुलकर पूछकर सर्वोत्तम नई सोच बनाएँ।
- **Auto-Precaution Logging & GitHub Sync (`K-309`):** हर ऑडिट से मिली नई सावधानी को `precautions/*.md` में जोड़ें और सत्यापित अपग्रेड्स को `https://github.com/aryanmoonddigitalstore/bridge-gfc-suite` (Public) व `doforyouweb@gmail.com` Web Drive (`ZERO .zip files`) पर सिंक करें।
