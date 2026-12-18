# Component Drafting SOP #02 — RCC T-Girder Main Beam (Draftsman Step-by-Step + Variable Map)

> **Philosophy (Kapil Sir's Draftsman Approach — `K-305` Pilot):**
> Instead of copying a fixed-span reference sheet, the AI follows the **EXACT step-by-step sequence of a Senior Bridge Draftsman** — taking every dimension and every steel requirement (`Ast_req`, `Asv/s_req`) directly from handover/project variables, drawing **ONLY active components and active bars** in the **EXACT required count, diameter, layers & spacing**, emitting **BOTH modular AutoLISP (`.lsp`) AND `1:1 mm` `.dxf` + `350 DPI` PNG/PDF** with `0` Ast deficit and `100%` bidirectional BBS parity!

---

## 1. Complete Variable Map (Where Every Dimension & Bar Comes From)

| Engineering Parameter | Variable Key | Default IRC Formula (If Missing) | Structural Role |
|---|---|---|---|
| Clear / C/C Span | `L_cc_mm` | User / Handover `spans_m[i]*1000` | Drives overall girder length, auto-scale, curtailment stations & shear zones |
| Expansion Joint Gap | `ej_gap_mm` | `40 mm` (IRC:SP:69 `40–60 mm`) | `L_girder = L_cc - ej_gap` |
| Bearing C/L Offset from End | `e_brg_mm` | `max(350, 0.022*L_cc)` | `L_eff = L_girder - 2*e_brg` |
| Total Girder Depth (excl. Deck) | `D_girder_mm` | `round(L_eff/11.5 / 50)*50` (`>=900 mm`) | Controls stirrup height, `d_eff`, & side-face trigger (`D_web > 750 mm`) |
| Cast-in-Situ Deck Slab Thickness | `t_deck_mm` | `220 mm` (or handover `deck_slab_mm`) | Controls top stirrup projection into deck slab |
| Mid-Span Web Width | `b_web_mm` | `300–350 mm` | Controls bottom layer width & `2L` vs `4L` stirrup selection |
| End-Zone Thickened Web Width | `b_end_mm` | `max(b_web + 200, 500 mm)` | End shear & bearing seat thickening over `L_end_zone = 0.08*L_eff` |
| Bottom Bulb Width / Height | `b_bulb_mm`, `h_bulb_mm` | `b_end_mm`, `max(220, 0.16*D_girder)` | Houses multi-layer flexural tension bars (`>=40 mm` clear gap) |
| Clear Concrete Cover | `cover_mm` | `40 mm` (Mod) / `45 mm` (Sev) / `50 mm` (V.Sev) | Mathematical inward cover boundary — **ZERO bars outside concrete!** |
| Concrete / Steel Grades | `fck_mpa`, `fy_mpa` | `M35` / `Fe-500D` (or `Fe-550D`) | Drives `IRC:112 Ast_min`, `rho_w,min`, `Ld` anchorage & lap lengths |
| **Mid-Span Bottom `Ast_req`** | `ast_bot_mid_req_mm2` | From MIDAS/FEA Handover | Drives `B1` (Full) + conditional `B1A` (Curtailed) exact `nos`, `dia`, `layers` |
| **Support Bottom `Ast_req`** | `ast_bot_sup_req_mm2` | From MIDAS/FEA Handover (`<=0.5*mid`) | Decides whether `B1A` curtailment bar is **CREATED or SKIPPED**! |
| **Top Flange / Hogging `Ast_req`** | `ast_top_req_mm2` | From MIDAS/FEA Handover | Drives `B2` exact `nos` & `dia` |
| **End-Zone Shear `Asv/s_req`** | `asv_s_end_req` | From MIDAS/FEA Handover | Drives `S1` End Stirrup exact `legs` (`2L/4L`), `dia`, `pitch` |
| **Mid-Span Shear `Asv/s_req`** | `asv_s_mid_req` | From MIDAS/FEA Handover | Drives `S2` Mid Stirrup exact `legs` (`2L/4L`), `dia`, `pitch` |
| **Optional Component Toggle** | `include_lifting_lugs` | `True` (Precast) / `False` (Cast-in-Situ) | If `False`: **COMPLETELY OMITTED** from drawing, callouts & BBS! |

---

## 2. Senior Draftsman Step-by-Step Execution Sequence

1. **STEP 1 — Structural Sizing & Conditional Component Decision (`rebar_area_engine.py`):**
   - Run `size_flexural_bars()` on Bottom (`B1` full + conditional `B1A` curtailed) & Top (`B2`).
   - Run `size_shear_stirrups()` on End Zone (`S1`) & Mid Zone (`S2`).
   - Run `size_side_face_skin_bars()` — **SKIP `B3` completely if clear web depth `<= 750 mm`!**
   - Run `verify_zero_deficit()` — **HARD ABORT if ANY zone is `DEFICIT`!**
2. **STEP 2 — Auto-Scale & View Layout Solver (Random-Span Proof!):**
   - Compute exact standard IRC Elevation scale (`1:50 / 1:75 / 1:100 / 1:125`) from `L_girder_mm` so ANY random span (`10 m .. 30 m`) fits cleanly inside the A1 Left Drawing Zone with guaranteed clearance for external dimension chains & callouts!
   - Place **View 1: Longitudinal Elevation** (Top-Left), **View 2: Section A-A (Mid-Span, `1:20`)** & **View 3: Section B-B (Near Support, `1:20`)** (Bottom-Left), **Steel Area Compliance Table (`Ast_req vs Ast_prov`)** + **Vector IS:2502 BBS Table** + **Filtered Notes** (Right Tower).
3. **STEP 3 — Concrete Outlines FIRST (Pure `LWPOLYLINE`, ZERO Hatching in Rebar Views per `K-300`):**
   - Draw full Elevation concrete outline + bearing C/Ls + end-zone thickening dashed transition lines + deck soffit line + cut flags `A-A` & `B-B`.
   - Draw exact `1:20` Mid-Span T-Girder & End-Zone Rectangular/Flared Cross-Sections.
4. **STEP 4 — Closed Stirrups (`S1`, `S2`) at Exact Cover Polygon (`K-300A` in Elevation, Full Shape in Section):**
   - In Elevation: draw **1 representative stirrup leg** per zone + SP:34 `|<---●--->|` range arrow (`S1` End Zone, `S2` Mid Zone) inside/below girder!
   - In Sections `A-A` & `B-B`: draw exact closed outer stirrup with `135°` hook + inner closed stirrup loop **ONLY IF `legs == 4`**!
5. **STEP 5 — Cover-Locked Main Longitudinal Bars (`B1`, conditional `B1A`, `B2`, conditional `B3`):**
   - In Elevation: clean single `LWPOLYLINE` bars with `90°` end anchorages inside concrete; `B1A` drawn ONLY if `has_curtailment == True` (with `45°` curtailment tick / `135°` identification bend per `K-300A`!).
   - In Sections `A-A` & `B-B`: **`K-300B` — ALL cross-sectional dots 100% FULLY VISIBLE & TANGENTIAL** inside stirrup inner bend using exact `(x, y)` coordinates from `compute_layer_dot_coordinates()`! (Mid-span shows `nos_full + nos_curtailed` dots; Support section shows `nos_full` dots!)
6. **STEP 6 — Conditional Precast Lifting Lugs (`L1`):**
   - Drawn **ONLY IF `include_lifting_lugs == True`** at `0.15 * L_girder` from each end; otherwise 0 geometry, 0 callouts, 0 BBS rows!
7. **STEP 7 — Live `<>` Dimension Chains, Steel Area Compliance Table, Vector BBS & 4-Gate QA:**
   - Emit native `DIMENSION` chains (`L_girder`, `L_eff`, `e_brg`, `D_girder`, `t_deck`, `b_web`, `b_bulb`, `L_curt`).
   - Populate Vector IS:2502 BBS strictly from the **drawn active bars only** (`100%` bidirectional parity `uncalled == []` & `unscheduled == []`).
   - Emit **modular AutoLISP `.lsp`** + `1:1 mm` **`.dxf`** + **`350 DPI` `_WHITE.pdf` & `_WHITE.png`** + zoomed visual audit crops!
