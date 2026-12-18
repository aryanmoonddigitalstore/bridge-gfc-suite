# `bridge-gfc-suite` (`v3.1`) — 60-Second Quickstart for Any AI Agent

> **Single source of truth:** Read `VERSION.md` first. Current version is **v3.1**.
> Also read `00_SKILL_SOUL_EN.md`, `DECISION_TREE.md`, and `SKILL.md`.

This folder is **100% self-contained**. Any AI engineering/coding runtime can generate submission-grade Indian IRC/IS/MoRTH bridge GFC drawings (`.dxf` + `.lsp` + `_WHITE.png/.pdf`), Final Design Calculation Reports (`.docx` + `.pdf`), and Master-BBS-Synced BOQ Estimates (`.xlsx` + `.pdf`).

---

## 1. Install Python Dependencies (One-Time, Python 3.10+)
```bash
pip install -r "<SKILL_DIR>/requirements.txt"
python -B "<SKILL_DIR>/scripts/skill_evolver.py" health-check
python -m pytest tests/test_rebar_engine.py -q   # optional smoke tests
```

## 2. Fast Start
1. Read `VERSION.md` + `00_SKILL_SOUL_EN.md` + `DECISION_TREE.md`.
2. Run the component check:
   ```bash
   python -B scripts/draftsman_orchestrator.py --check-only ...
   ```
3. If READY, generate. If STOP-AND-ASK, use the starter in `templates/CMP12_STARTER_SOP.md`.

See `SKILL.md` for full CLI examples and quality gates.

**Preferred future path:** `3D_PREFERRED_PATH.md` + `3D_TO_2D_CONVERSION_RULEBOOK.md`.
