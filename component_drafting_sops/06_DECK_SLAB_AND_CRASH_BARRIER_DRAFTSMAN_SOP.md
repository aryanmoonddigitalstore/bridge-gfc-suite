# Component Drafting SOP #06 — Deck Slab & Inward-Normal M40 NJ Crash Barrier (`CMP-06`)

> **Builder Module:** `draftsman_components/cmp_06_deck_and_barrier.py` (`build_cmp_06_deck_and_barrier`)
> **Supported Types:** `TBEAM`, `PSCI`, `SPLATE` (ANY `7.5..22.0 m` deck width)

## 1. Variable Map
| Parameter | Spec Key | Default / Rule | Structural Role |
|---|---|---|---|
| Overall & Carriageway Width | `overall_width_mm`, `carriageway_mm` | `12000`, `11000` | Sets deck cross-section width, cantilever overhangs & girder layout |
| Girder Count & Spacing | `n_girders`, `girder_spacing_mm` | `4`, auto | Places girder support soffit lines & hogging zones |
| Deck Thickness & Camber | `deck_slab_mm`, `camber_pct` | `225`, `2.5` | Exact sloped top & soffit profile (never flat approximation!) |
| Flexural `Ast` Zones | `ast_trans_bot_mm2_m`, `ast_trans_top_mm2_m`, `ast_long_mm2_m` | Handover / IRC:112 | Sizes `D1` (Trans Bot), `D2` (Trans Top), `D3` (Long Dist) with `0 DEFICIT` |
| Crash Barrier Toggle | `include_crash_barrier` | `True` (`False` omits `CB1/CB2`) | Draws IRC:5 M40 NJ profile with mathematically inward-normal cover polygon (`K-299`)! |

## 2. Senior Draftsman Step-by-Step Sequence
1. **IRC:112 Sizing (`0 DEFICIT`):** Size `D1, D2, D3` via `size_slab_spacing_bars()` + conditional NJ crash barrier loop `CB1` (`T12@125`) & longitudinal `CB2` (`8-T12`).
2. **View 1 (Transverse Deck Cross-Section — Top-Left):** Draw true `2.5%` cambered deck profile + girder haunches, cover-locked `D1`/`D2` polylines, ALL `D3` longitudinal dots 100% visible (`K-300B`), and conditional M40 NJ barriers on both outer edges.
3. **View 2 (Enlarged `1:10` NJ Crash Barrier Detail — Bottom-Left, ONLY if `include_crash_barrier=True`):** Exact sloped NJ polygon + mathematically inward-normal `CB1` loop anchored into deck + ALL `CB2` longitudinal dots (`K-300B`) + live dimensions (`900/1075` height, `450` base, `175` top).
4. **Right Tower:** Compliance Table + Vector IS:2502 BBS (`100%` parity — `CB1/CB2` omitted when `include_crash_barrier=False`!) + Notes + Titleblock.
