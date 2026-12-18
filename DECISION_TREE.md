# Decision Tree — What to Run for Any Bridge Request

Read `VERSION.md` (current v3.1) and `00_SKILL_SOUL_EN.md` first.

## 1. User gives a handover ZIP / JSON or basic parameters
→ Run component availability check:
```bash
python -B scripts/draftsman_orchestrator.py --handover <file> --check-only
# or
python -B scripts/draftsman_orchestrator.py --bridge-type TBEAM --spans "19.5,22.0,19.5" --foundation bored_pile --check-only
```

## 2. Result is READY
→ Generate drawings:
```bash
# Full multi-component set
python -B scripts/draftsman_orchestrator.py --handover <file> --out-dir <OUT> --dpi 300

# Only specific components
python -B scripts/draftsman_orchestrator.py --bridge-type TBEAM --spans "18.0" --only "CMP-02,CMP-06" --out-dir <OUT>

# Complete suite (drawings + report + BOQ + QA)
python -B scripts/run_v2_complete_suite.py <Handover.zip> <OUT> --paper A1 --sor haryana_hsr_ch27
```

## 3. Result is COMPONENT_SOP_MISSING_STOP_AND_ASK
→ STOP. Do not draw.
Tell the user the exact missing component (CMP-12..15) and point them to the starter template:
- `templates/CMP12_STARTER_SOP.md`
- `draftsman_components/cmp_12_well_caisson.py` (skeleton)

Ask them to approve building the permanent SOP + builder before proceeding.

## 4. Preferred future path (v4.0)
When 3D model is available, prefer the OpenCASCADE plane-cut engine described in `3D_TO_2D_CONVERSION_RULEBOOK.md`.
Current 2D draftsman components remain the reliable fallback.

## 5. After any generation
Always run visual audit:
```bash
python -B scripts/hd_view_8x_subcrop_auditor.py <OUT> --dpi 350 --grid 8
```
And visually inspect the `_WHITE.png` files.
