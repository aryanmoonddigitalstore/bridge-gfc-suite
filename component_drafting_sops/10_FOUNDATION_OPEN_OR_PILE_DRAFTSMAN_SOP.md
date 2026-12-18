# Component Drafting SOP #10 — Dynamic Foundation: Open/Raft OR Bored Pile & Pile Cap (`CMP-10`)

> **Builder Module:** `draftsman_components/cmp_10_foundation_open_or_pile.py` (`build_cmp_10_foundation_open_or_pile`)
> **Supported Types:** `SLAB`, `TBEAM`, `PSCI`, `SPLATE`

## 1. Variable Map
| Parameter | Spec Key | Default / Rule | Structural Role |
|---|---|---|---|
| Foundation Mode | `foundation_type` | `"bored_pile"` OR `"open_raft"` | Switches full sheet between NxM Bored Pile+Cap OR Open/Raft Footing! |
| Pile Grid (`bored_pile`) | `n_pile_rows`, `n_pile_cols`, `pile_dia_mm`, `pile_len_mm`, `pile_spacing_x_mm`, `pile_spacing_y_mm`, `cap_depth_mm` | `2`, `3`, `1200`, `22000`, `3600`, `3600`, `1800` | Dynamically computes `L_cap x B_cap x D_cap`, pile coordinates & BBS for ALL piles! |
| Open Footing (`open_raft`) | `ftg_len_mm`, `ftg_width_mm`, `ftg_depth_mm`, `pcc_thk_mm` | `11800`, `5400`, `1200`, `150` | Any isolated/raft dimensions + 150mm M15 PCC levelling course |
| Steel `Ast` Zones | `ast_cap_bot_x/y`, `ast_cap_top`, `ast_pile_vert_mm2` / `ast_ftg_bot_x/y`, `ast_ftg_top` | Handover / IRC:112 / IRC:78 | Sizes `PC1..PC4`, `PL1`, `PL2` OR `F1..F4` with `0 DEFICIT`! |

## 2. Senior Draftsman Step-by-Step Sequence
1. **IRC:112 / IRC:78 Sizing (`0 DEFICIT`):** Auto-size cap/footing mats (`size_slab_spacing_bars`) & bored pile main steel (`size_circular_column_bars`, `min_pct=0.004`); hard-abort on any deficit.
2. **Bored Pile Mode:**
   - **View 1 (Pile Cap Plan — Top-Left):** Exact `n_rows x n_cols` dashed pile circles, live C/C spacing chains, `K-300A` range arrows for `PC1` & `PC2`.
   - **View 2 (Cap & Pile Elevation — Bottom-Left):** `150mm` PCC, piles with double S-wave `pile_wave_break`, **inward `90°` bent `PL1` hooks** anchored inside cap (`K-280`), `PC1/PC3/PC4`.
   - **View 3 (`1:25` Sec C-C — Bottom-Center):** ALL `PL1` vertical bar dots 100% visible & tangential inside circular `PL2` ring (`K-300B`)!
3. **Open/Raft Mode:** Plan (`K-300A` `F1/F2` range arrows) + Cross-Section (`U-bars` + ALL visible dots `K-300B` + `150mm` PCC + chairs `F4`).
4. **Right Tower:** Compliance Table + Vector IS:2502 BBS (`100%` parity) + IRC:78 Notes + Titleblock.
