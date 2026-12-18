# Bridge GFC Suite (`bridge-gfc-suite` v3.1) — Complete Self-Contained AI Skill Transfer & Install Guide

> **Single source of truth:** Read `VERSION.md` first. Current version is **v3.1**.

The COMPLETE, self-contained, self-improving Indian Bridge Engineering GFC suite (`.DXF` + `.LSP` + reports + BOQ + reference library + precautions) — zero secrets, zero `.pyc`, 100% portable.

---

## 1. Key New Files in v3.1
- `VERSION.md` — single source of truth
- `00_SKILL_SOUL_EN.md` — English authoritative summary
- `DECISION_TREE.md` — what command to run
- `3D_PREFERRED_PATH.md` — pointer to OpenCASCADE plane-cut engine
- `templates/CMP12_STARTER_SOP.md` + `draftsman_components/cmp_12_well_caisson.py` — ready starter for missing components
- `tests/test_rebar_engine.py` — smoke tests

---

## 2. How to Install on ANY Computer (2 Minutes)

### Step 1: Copy `bridge-gfc-suite/` into Your AI Agent's Skills Directory
- Google Antigravity: `~/.gemini/config/skills/bridge-gfc-suite/`
- Codex CLI: `~/.codex/skills/bridge-gfc-suite/`
- Claude Code: `~/.claude/skills/bridge-gfc-suite/`
- Grok CLI: `~/.grok/skills/bridge-gfc-suite/`

### Step 2: Install Python Dependencies (Python 3.10+)
```bash
pip install -r "<SKILL_DIR>/requirements.txt"
```

### Step 3: Verify
```bash
python -B "<SKILL_DIR>/scripts/skill_evolver.py" health-check
```

Always start by reading `VERSION.md` and `00_SKILL_SOUL_EN.md`.
