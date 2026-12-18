# 00_SKILL_SOUL.md — `bridge-gfc-suite` (`v4.0`) की आत्मा (THE PURE SOUL OF THE SKILL)

> **अनिवार्य प्रथम पठन एवं संदर्भ नियम (MANDATORY WITH EVERY RESPONSE — Kapil Sir, `K-280`, `K-293`, `K-305`, `K-306`, `K-307`, `K-308`, `K-309..K-313`, 2026-12-18):**
> किसी भी ब्रिज ड्रॉइंग, रिसर्च, ऑडिट या रिपोर्ट पर काम शुरू करने से **पहले सबसे पहले इस आत्मा फ़ाइल (`00_SKILL_SOUL.md`) और अलग मास्टर इंडेक्स फ़ाइल (`01_MASTER_INDEX.md`) को पढ़ना अनिवार्य है**, तथा `bridge-gfc-suite` से जुड़े **हर रिस्पॉन्स के साथ इन दोनों फ़ाइलों का संदर्भ/लिंक भेजना अनिवार्य है**।
> *(कपिल सर के आदेश `K-293` के अनुसार **Skill Soul** और **Master Index** दो अलग-अलग समर्पित फ़ाइलें हैं — आत्मा में अटल सिद्धांत रहते हैं और मास्टर इंडेक्स में सभी `v4.0` 3D कॉम्पोनेंट्स, `v3.0` फ़ॉलबैक कॉम्पोनेंट्स व रेफ़रेंस लाइब्रेरी की संपूर्ण सूची।)*

---

## 00. सर्वोपरि गुणवत्ता मंत्र — हमेशा 100% प्रोफेशनल कंसल्टेंट ड्रॉइंग (`K-284`)
- **कभी भी जल्दबाज़ी में कच्ची, आधी-खाली या जेनेरिक/स्कीमैटिक ड्रॉइंग नहीं बनानी!**
- चाहे थोड़ा समय क्यों न लगे, हर ड्रॉइंग को **असली भारतीय NHAI / PWD / IRC कंसल्टेंसी सबमिशन क्वालिटी** (मोनोक्रोम जेट-ब्लैक लाइनवेट हायरार्की, असली `IRC:112` `Ast/Asv` `0 DEFICIT`, `0` 3D B-Rep Protrusions (`BRepClass3d_SolidClassifier`), `0` 3D Bar-to-Bar Clashes, `1` एकल सतत `LWPOLYLINE` प्रति `135°` स्टिरप (`P-GLB-02`), प्रोग्रामैटिक `SP:34` `|<——●——>|` Array-Path + `45°` झुके Dog-Leg Callout Leaders, नेटिव `DIMENSION` + `LEADER`, 100% 3-Way `3D ↔ 2D ↔ BBS` पैरिटी, और विज़न ऑडिट पास) पर ही बनाना और डिलीवर करना है।

---

## 0A. `v4.0` प्राथमिक आर्किटेक्चर — 3D-First Open-Source Component BIM → Universal 2D Views (`K-306 / K-307 / K-308 / K-312`)
- **मूल सत्य (क्यों 3D-First Component BIM सर्वश्रेष्ठ है):**
  - 2D में हर व्यू को अलग-अलग कोड करने पर स्पैन, स्क्यू, टेपर या कर्टेलमेंट बदलते ही व्यू आपस में mismatch हो जाते हैं या सरिये कंक्रीट से बाहर निकल आते हैं।
  - **`bridge-gfc-suite v4.0` का अटल नियम:** हर ब्रिज कॉम्पोनेंट का मानक टेम्पलेट **100% ओपन-सोर्स `OpenCASCADE` (`OCP`/`build123d`) 3D B-Rep Concrete Solid + `Shapely` Host-Face Cover-Cage 3D Rebar (`core_3d/rebar_engine_3d.py`)** में बनता है, और उसी एकल 3D सत्य से **`core_3d/view_extractor_2d.py`** कोई भी 2D व्यू (`Elevation`, `Plan`, `Cross-Section`, `Z-Cut Top/Bot Mat Plan`, `Enlarged Detail`, `Skew Section`) गणितीय रूप से काटकर निकालता है!
- **अटल 6-सूत्री `v4.0` अनुशासन (NEVER BREAK!):**
  1. **Host-Face Cover-Cage, `BRepClass3d_SolidClassifier` 0-Outside & 0-Clash 3D QA (`K-306 / K-312`):** कभी Hardcoded `(X,Y,Z)` से सरिये न बनाएँ। कंक्रीट के असली पॉलीगॉन को `Shapely` से `Clear Cover` अंदर ऑफ़सेट करें, लेयर प्रायोरिटी से नेस्ट करें, तथा `OpenCASCADE BRepClass3d_SolidClassifier` + `cKDTree` वेरिफ़ायर से **`outside_solid_vertices == 0` (`protrusions_3d == 0`) और `clashes_3d == 0`** पास करना अनिवार्य है।
  2. **Pure `1:1 mm` ModelSpace 2D Views Default (`K-307` Point 1):** डिफ़ॉल्ट आउटपुट बिना शीट बॉर्डर के साफ़-सुथरे `1:1 mm` AutoCAD ModelSpace Views (`.DXF` + `.LSP` + `300 DPI _WHITE.pdf/.png`) हैं ताकि AutoCAD में सीधे किसी भी ड्राइंग में पेस्ट/XREF हो सकें; A1 Consultant Sheet केवल `--pack-sheet` माँगने पर पैक होगी।
  3. **Universal Explicit Cut-Plane Law + Nearest-Station Taper Rule + `22°` Feature-Edge Projection (`K-307 / K-312`):** हर 2D व्यू एक स्पष्ट **3D Cut Plane + Look Direction + Cut Depth** से कटेगा; टेपर ज़ोन के क्रॉस-सेक्शन में **Nearest-Station Rule** लागू होगा ताकि एक ही स्टिरप मार्क (`a3` आदि) की 2–3 घोस्ट लाइनें न बनें; और प्रोजेक्शन में कोप्लैनर ट्रायंगल `X` लाइनें हटाकर केवल वास्तविक क्रीज़/फ़ीचर एजेज़ (`>= 22°`) ही दिखेंगी।
  4. **Strict Component Ownership & 100% Clean Removability (`K-307` Point 3):** हर 3D सॉलिड, 3D रीबार और हर 2D एंटिटी अपने `component_id` से ओन्ड होगी — AutoCAD में **दोनों** व्यवस्थाएँ अनिवार्य हैं: **(a) Component-Prefixed Layers (`<COMP>__CONC_CUT`, `<COMP>__REBAR_MAIN`, `<COMP>__ANNO`, `<COMP>__DIM`)** तथा **(b) Named AutoCAD Block (`<VIEW_ID>__<COMP>`)**। किसी भी कॉम्पोनेंट को हटाने पर **शून्य अनाथ लाइन (`leaked == []`)** बचनी चाहिए।
  5. **3-Tier Structural Rebar View-Visibility Intelligence (`K-308` — `REBAR_VIEW_VISIBILITY_MATRIX.md` & `core_3d/rebar_visibility_rules.py`):**
     - **Tier 1 (`PRIMARY_OWNED`):** उस व्यू का मुख्य कॉम्पोनेंट — बोल्ड लाइनवेट, पूर्ण Law-3 / SP:34 प्रोजेक्शन, गोलाकार BBS बबल (`○`), और BBS में शामिल।
     - **Tier 2 (`INTERFACE_ANCHORAGE`):** केवल जॉइंट/जंक्शन डिटेल में अंदर आने वाले डाउल/स्टार्टर — हल्के ग्रे डैश्ड (`REBAR_REF`) + प्लेन `"REF."` टेक्स्ट नोट (कभी गोलाकार BBS बबल नहीं और कभी BBS में डबल-काउंट नहीं!)।
     - **Tier 3 (`SUPPRESSED_OTHER_SCOPE`):** दूसरे कॉम्पोनेंट या विपरीत स्लैब फेस के सरिये 100% छिपे (`0` भीड़!), केवल उनकी कंक्रीट आउटलाइन सपोर्ट संदर्भ के लिए दिखे।
  6. **Fallback & Missing-Component/Variant Stop-and-Ask Discipline (`K-304 / K-305 / K-313`):**
     - जो 3D कॉम्पोनेंट्स और शेप वेरिएंट्स `components_3d/` में HD-सत्यापित हो चुके हैं, उनके लिए **हमेशा `v4.0` 3D-First इंजन** ही चलेगा।
     - किसी भी ऐसे नए कॉम्पोनेंट या **नए Shape Variant** पर जिसकी HD-सत्यापित 3D Rebar Recipe अभी लाइब्रेरी में नहीं बनी है (`CMP-12..15` या अनबिल्ट वेरिएंट जैसे `Spill-Through Abutment` / `Well Caisson`), **`STOP & ASK`** गेट अनिवार्य है — कभी तुक्के से जेनेरिक/गलत सरिया न बनाएँ!

---

## 0B. मास्टर सिस्टम आर्किटेक्चर — "Aaklan CIM" App + "Aaklan Drafter" Skill, 2-Way MIDAS सत्यापन, हाइब्रिड मल्टी-स्पैन/फाउंडेशन, Dual-Span Pier & Multi-Shape Variants (`K-313`)
1. **`App = "Aaklan CIM"` (`~1–2s` Live 3D Concrete + PT Cables) ↔ `AI + Skill = "Aaklan Drafter"` (3D Rebar + 2D GFC):**
   - डिज़ाइन ऐप (`design-line-smart-bridge-v2`) लाइव प्रिव्यू में `~1–2 सेकंड` के भीतर **100% कंसल्टेंट-प्रोफ़ाइल 3D Concrete B-Rep Solids + 3D Parabolic PT Ducts** बनाएगा (असली गर्डर टॉप-फ़्लैंज/स्प्ले/टेपर, `400mm` डेक एंड-लिप, टेपर्ड राफ़्ट, `850->450` टेपर्ड रिटर्न वॉल्स, `45°` डर्ट-वॉल कॉर्बेल, कैम्बर-मैच्ड पेडेस्टल्स व स्टॉपर्स) और **Enriched CIM Handover** (`Bridge_3D_Model.step`, `parametric_dimensions.json`, `steel_demand_zones.json`, `standard_cut_planes.json`) देगा।
   - `bridge-gfc-suite` स्किल उस पर HD-सत्यापित 3D Rebar बनाकर `BRepClass3d_SolidClassifier` (`0` प्रोट्रूज़न) + `IRC:112` Level-2 (`0 DEFICIT`) पास करेगी और सीधे MIDAS Drafter-स्तरीय `1:1 mm` AutoCAD `.DXF/.LSP/.PDF` शीट्स निकालेगी।
2. **`2-Way Closed-Loop MIDAS Civil NX + 3D Rebar Verification`:**
   - MIDAS FEA मेश में `5,000` अलग-अलग 3D बार रॉड्स नहीं जाते, **सिवाय सटीक 3D PT Tendon Coordinates (`Cable-1..N`) के** जो सीधे MIDAS में जाकर 6-लॉस व `CS1..CS5` स्ट्रेस सॉल्व करते हैं।
   - 3D Rebar बनने के बाद उसका **वास्तविक Multi-Layer `Z-Centroid (d_eff)`**, ज़ोन-वार वास्तविक स्टिरप `Asv/s`, वास्तविक बार डाया/स्पेसिंग से **`IRC:112` Crack Width (`w_k`)**, और पियर का वास्तविक 3D `(y_i, z_i, A_si)` **`P - M_L - M_T` Interaction** वापस फाइनल डिज़ाइन वेरिफ़ायर में फीड होगा।
3. **`Plug-and-Socket Modular LEGO Bridge Graph` (Mixed Multi-Span & Mixed Foundations):**
   - ब्रिज एक यूनिफ़ॉर्म ब्लॉक नहीं, बल्कि **`spans[0..N-1]` + `supports[0..N]` (`A1, P1..Pn, A2`) ग्राफ़** होगा जहाँ हर स्पैन का अलग ब्रिज टाइप (`PSC`, `T-Beam`, `Steel Composite`, `Slab`) और हर सपोर्ट की अलग फाउंडेशन (`Open Raft`, `Single Pile Cap`, `Split Pile Cap`, `Well`) मानकीकृत **3D Top/Bottom Interface Sockets** से जुड़ सकेगी, तथा एक जैसे ग्रुप्स के लिए **Smart Sheet Deduplication (`×N NOS.`)** और कुल BOQ में 100% वास्तविक जोड़ होगा।
4. **`Dual-Span Pier Socket (left_span_end + right_span_end)`:**
   - हर इंटरमीडिएट पियर **एक साथ 2 स्पैन्स** को सपोर्ट करता है — इसलिए Pier Cap का Top Socket हमेशा Dual-Span डेटा लेगा: `(a)` **Twin Bearing Lines (`-e_L`, `+e_R`) + Exp. Gap -> Min Cap Width `W_cap`**, `(b)` एक ही कैप के बाएँ और दाएँ आधे हिस्से पर **अलग-अलग गर्डर/पेडेस्टल/स्टॉपर संख्या** (उदा. बाएँ `3` PSC बनाम दाएँ `4` T-Beam पेडेस्टल्स), `(c)` गहराई में `> 150 mm` अंतर होने पर **Stepped Pier Cap (`RL_Left != RL_Right`) + Step-Corner Closing L/U/Z Rebar**, `(d)` **One-Span-Loaded Unbalanced Eccentric Moment + Fixed/Free Bearing Force Routing**, `(e)` **Simply-Supported (`2` lines) बनाम Continuous (`1` line) / Integral मोड**, और `(f)` साझा स्क्यू कोण `θ_pier`।
5. **`Plug-Compatible Multi-Shape Component Variant Registry` (`Socket Same, Variant Swappable + Paired Concrete & Rebar Topology`):**
   - किसी भी एक कॉम्पोनेंट (`PIER_SHAFT`, `PIER_CAP`, `ABUTMENT`, `RETURN_WALL`, `FOUNDATION`) की कई अलग-अलग शेप्स हो सकती हैं (जैसे Circular Multi-Col / Cutwater Wall / Hollow Pier; Hammerhead / Portal / Curved / Stepped Cap; Solid Wall / Counterfort / Spill-Through Abutment; Raft-Supported / Flying Cantilever / Splayed Wing Wall; Open Raft / Single Pile Cap / Split Pile Cap / Well)।
   - **अटल नियम:** बाहरी Top/Bottom Sockets समान रहेंगे ताकि कोई भी शेप वेरिएंट बिना पड़ोसी पार्ट्स तोड़े प्लग हो सके, **परंतु कंक्रीट की शेप कभी अकेले नहीं बदलेगी** — हर Shape Variant रजिस्ट्री में अपने **Paired 3D Concrete B-Rep + उस शेप के असली लोड-पाथ से बंधी HD-Verified 3D Rebar Topology + समर्पित 2D Cut Planes + Design Check** के साथ एक पूर्ण कैप्सूल के रूप में रहेगा!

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

---

## 0C. 41-Sheet Vision Concrete & Bar Parity + AI-vs-Code Contract (`K-314`, 2026-12-18)

1. **41-Sheet Ground-Truth Parity (`knowledge_base/COMPLETE_41SHEET_CONCRETE_AND_BAR_RESEARCH.md`):**
   - **Precast & Cast-in-Situ RCC T/I-Girder:** दोनों में `625 mm` बॉटम बल्ब (`250+150`) + `1:6` लॉंगिट्यूडिनल फ़्लेयर होता है; Precast (`SH-01..04`) में `800×150` टॉप फ़्लैंज + `26°` स्क्यू पर **Square Girder Ends**, जबकि Cast-in-Situ (`SH-08..10`) में `300×150`/`150×75` टॉप हंच; Unidirectional `2.5%` क्रॉसफ़ॉल और `250 mm` मिनिमम डायफ़्राम क्लियरेंस।
   - **PSC Superstructure (`02_PSC_Sup`, 75 Marks):** `D=2800 mm` तीन स्टेप्ड समान-गहराई गर्डर (`+75 mm` सेंटर), **0 PT हॉरिज़ॉन्टल प्लान स्प्ले** (`Z=±200 / 0`, `150 mm` इनवर्टेड-T पॉकेट तक फ़्लैट-पैराबोला-टैंजेंट), केवल `1` Int XG (`300 mm`, `0.50L`, `z_sof+250`), End XG `400 mm` (बिन कॉन्टिलीवर विंग व बिना नकली जैक ब्लॉक), `SP20 = 280 OD × 540 L` (9 टर्न `@60`), मार्क `5 = 2L-25Ø` बर्स्टिंग स्टिरप्स, तथा `c1/c1a, i1/i1a` स्लैब के अंदर टॉप हॉगिंग बार।
   - **Composite Steel & Split Substructure (`04_Composite_Steel`, 15 Sheets):** लेवल स्टील टॉप फ़्लैंज पर ट्रेपेज़ॉइडल कंक्रीट हंच + बोल्टेड सॉलिड-वेब End XG (`±700` जैक स्टिफ़नर) + `50 mm EXP. GAP` स्वतंत्र **Split Pile Caps (ZERO टाई-बीम, NO टॉप चैंफ़र, `50 mm` एम्बेडमेंट, `100 mm` PCC)** + Wall Pier Cap **केवल X में टेपर** (`DSP1` फ़्लैट कैप + स्टेप्ड पेडेस्टल, `2000×1000` कंबाइंड पेडेस्टल, POT/PTFE पर ZERO स्टॉपर्स)।
   - **Abutment & Open Raft (`01_PSC_GAD_Sub`, 56 Marks):** `40 mm` EJ, `100` वर्टिकल फ्रंट + `600×600` रियर-ओनली हांच, ट्रिम्ड `300×300` कॉर्बेल, बॉक्स-U फुल-डेप्थ स्लोप्ड-राफ़्ट रिटर्न वॉल (`300×300` हांच), `0 mm` कॉलर 2-वे राफ़्ट + `Ls1..Ls4` (`1200 mm` लॉन्ग स्टॉपर्स DW से फ़्लश)।
2. **Explicit AI vs Deterministic Code Matrix (`knowledge_base/AI_VS_CODE_RESPONSIBILITY_MATRIX.md`):**
   - **AI + Vision:** ब्रीफ़/PDF समझना, वेरिएंट/सॉकेट व निर्माण मोड चुनना, Stop-and-Ask गेट (`VARIANT_RECIPE_MISSING_STOP_AND_ASK`), और Gate-5 `300 DPI _WHITE.png` पिक्सल ऑडिट।
   - **Deterministic Code:** IRC:6/112/78/22 FEA व 2-वे रीबार जांच (`POST /api/verify-3d-rebar`), OpenCASCADE B-Rep 3D सॉलिड + `.STEP`/`.OBJ`, Cover-Cage 3D रीबार व `IS:2502` BBS, `BRepClass3d` `0`-प्रोट्रूज़न + `cKDTree` `0`-क्लैश + `2D` टेक्स्ट कोलिजन `0` + शुद्ध `LWPOLYLINE` (`0` loose `LINE`s)।
3. **अनिवार्य लिंक व अपग्रेड नियम:** सक्रिय निर्देशों के लिए [KAPIL_SIR_INSTRUCTIONS.md](file:///C:/Users/LAPTOP%20PC/.gemini/config/memory/KAPIL_SIR_INSTRUCTIONS.md), [COMPLETE_41SHEET_CONCRETE_AND_BAR_RESEARCH.md](file:///C:/Users/LAPTOP%20PC/.gemini/config/skills/bridge-gfc-suite/knowledge_base/COMPLETE_41SHEET_CONCRETE_AND_BAR_RESEARCH.md), व [AI_VS_CODE_RESPONSIBILITY_MATRIX.md](file:///C:/Users/LAPTOP%20PC/.gemini/config/skills/bridge-gfc-suite/knowledge_base/AI_VS_CODE_RESPONSIBILITY_MATRIX.md) का अनुसरण करें। (`design-line-smart-bridge-v2` ऐप हमेशा लोकल रहता है — केवल `bridge-gfc-suite` रिपो GitHub पर पुश करें)।
