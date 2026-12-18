# Starter SOP Template — CMP-12 Well Caisson Foundation

> **Status:** STOP-AND-ASK skeleton. Do not use for production until fully researched and verified against IRC:78 / IRC:5 and real consultant references.

## 1. Variable Map (to be completed)
| Parameter | Spec Key | Default / Rule | Notes |
|---|---|---|---|
| Caisson type | `caisson_type` | `"well"` | Open / pneumatic / etc. |
| Outer diameter | `caisson_od_mm` | TBD | |
| Steining thickness | `steining_thk_mm` | TBD | |
| Cutting edge | `cutting_edge_type` | TBD | |
| Dredge hole | `dredge_hole_mm` | TBD | |
| Concrete grade | `fck_mpa` | `M35` | |
| Reinforcement | `ast_vert_mm2`, `ast_hoop` | From IRC:78 | Zero-deficit required |

## 2. Required Views (to be defined)
- Plan of caisson
- Longitudinal section through steining
- Cutting edge detail
- Reinforcement details (elevation + sections)
- BBS

## 3. Implementation Steps
1. Research real Indian well foundation drawings (NHAI/PWD references).
2. Fill variable map and sizing rules using `rebar_area_engine.py`.
3. Implement `build_cmp_12_well_caisson` in `draftsman_components/cmp_12_well_caisson.py`.
4. Register in `DRAFTSMAN_COMPONENTS_REGISTRY.json`.
5. Run 4-Gate QA + visual audit.
6. Only then remove the Stop-and-Ask gate for this component.

**Do not improvise.** Follow the same quality bar as CMP-01..11.
