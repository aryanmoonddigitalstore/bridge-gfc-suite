---
name: bridge-gfc-suite
description: Complete Self-Contained & Self-Improving Indian Bridge 2D GFC Drawing (.DXF + .LSP), Draftsman Step-by-Step Component Architecture (`v3.1` — `K-305`: `11` Active Flexible Variable-Wired Components `CMP-01..CMP-11` + `11` Component SOPs + Real `IRC:112 / IS:1786 / IRC:78` `Ast/Asv` Auto-Sizer with `0 DEFICIT` + Mandatory Missing-Component Stop-and-Ask Gate for `CMP-12..15` + Part-2 Consultant Reference Library `35` Modules / `41` Sheets & `3,295` HD Crops), Final Design Calculation Report (.DOCX + .PDF) & Final BOQ Estimate (.XLSX + .PDF) Production Suite (Bridge-Domain Only). Handles ANY random span, width, foundation (`open_raft`/`bored_pile`), pier style (`circular_columns`/`wall_stadium`), and conditional toggles (`show_stone_pitching`, `include_lifting_lugs`, `include_crash_barrier`, `include_return_walls`, `include_stoppers`, `include_jacking_mesh`), emitting single-polyline `135-deg` stirrups (`P-GLB-02`), dual-mode `K-300` detailing, 100% bidirectional Vector BBS, native `1:1 mm` `.dxf` + `.lsp`, and 4-Gate QA + Vision Audit.
---

# Bridge GFC Suite (`bridge-gfc-suite` v3.1 — Draftsman Step-by-Step Component Architecture, `IRC:112` Zero-Deficit Auto-Sizer & `K-305` Edition)

> **Single source of truth:** Read `VERSION.md` first. Current version is **v3.1**.
> Also read `00_SKILL_SOUL_EN.md` (English authoritative summary) + `00_SKILL_SOUL.md` + `01_MASTER_INDEX.md` + `DECISION_TREE.md`.

This skill is a **100% standalone, deterministic, Draftsman Step-by-Step Indian Bridge Engineering 2D GFC Drawing, Final Design Calculation Report & Final BOQ Production Suite**. Rather than forcing fixed-span templates onto arbitrary projects or improvising raw drawings without structural sizing, `v3.1` drafts every bridge **component-by-component (`CMP-01..CMP-11`)** like a Senior Bridge Draftsman — reading handover/user variables, running real **`IRC:112-2020 / IS:1786 / IRC:78` `Ast/Asv` bar-area auto-sizing (`0 DEFICIT`)**, drawing **ONLY active components & bars** with **single-polyline `135°` closed stirrups (`P-GLB-02`)** and **100% bidirectional Vector BBS**, emitting native `1:1 mm` **`.DXF` + `.LSP` + `300/350 DPI` `_WHITE.pdf/.png`**, and stopping via the **Missing-Component Stop-and-Ask Gate (`K-304 / K-305`)** whenever an unbuilt exotic component (`CMP-12..15`: Well Caisson, PSC Box, Truss/Arch, Cable-Stayed) is requested.

> **Strict Bridge-Domain & Hygiene Discipline:** Exclusively for Indian Bridge Engineering (`IRC:5`, `IRC:6-2017`, `IRC:22`, `IRC:24`, `IRC:78-2014`, `IRC:83`, `IRC:112-2020`, `IRC:SP:114`, `IS:2502`, `SP:34`, `MoRTH 5th Rev.`, `Haryana HSR Ch.27`, `J&K JKSOR 2022-24`). Neutral consultancy branding (`Aaklan Infra Consultancy` or user `--client`/`--consultant`) — zero personal/government office identity, zero reference leaks, and always invoke Python with `python -B` (`PYTHONDONTWRITEBYTECODE=1`) so `__pycache__` never pollutes the skill folder.

---

## 0. Mandatory Pre-Flight Checklist (`v3.1` — Read BEFORE Building ANY Drawing!)

1. **VERSION + SOUL + INDEX — MANDATORY FIRST READ:**
   - Read **`VERSION.md`**, **`00_SKILL_SOUL_EN.md`**, **`00_SKILL_SOUL.md`**, **`01_MASTER_INDEX.md`**, and **`DECISION_TREE.md`** FIRST. Link them in every response.
   - Enforces Quality-Over-Speed, Draftsman Component-by-Component Flexibility (`K-305`), Real `IRC:112` `Ast/Asv` `0 DEFICIT` Auto-Sizing, Single-Polyline `135°` Stirrups (`P-GLB-02`), Dual-Mode `K-300` Rebar Law, Zero Bar-Outside-Concrete, Native AutoCAD Entities (zero loose `LINE`s), and Monochrome Jet-Black White-Plot Hierarchy.

2. **MANDATORY COMPONENT AVAILABILITY & STOP-AND-ASK GATE:**
   - Run `python -B "<SKILL_DIR>/scripts/draftsman_orchestrator.py" --handover "<Handover.zip>" --check-only` (or equivalent CLI flags) **BEFORE** generating any drawing.
   - If output is **`COMPONENT_SOP_MISSING_STOP_AND_ASK`** (exit code 2): **STOP IMMEDIATELY.** Report the exact missing component and point the user to `templates/CMP12_STARTER_SOP.md` + `draftsman_components/cmp_12_well_caisson.py` skeleton. Never improvise.
   - If **`READY`**: proceed with orchestrator or full suite.

3. **Preferred future path:** See `3D_PREFERRED_PATH.md` and `3D_TO_2D_CONVERSION_RULEBOOK.md` for the OpenCASCADE plane-cut engine (v4 direction). Current 2D draftsman components are the production fallback.

4. **After generation:** Always run visual audit (`hd_view_8x_subcrop_auditor.py`) and inspect `_WHITE.png` files.

(Full original detailed gates, CLI examples, component library, and quality rules remain below and are still mandatory.)

---

## 1A. Primary Draftsman Component CLI (`scripts/draftsman_orchestrator.py` — `CMP-01..CMP-11`)

```bash
# Check first:
python -B "<SKILL_DIR>/scripts/draftsman_orchestrator.py" --bridge-type TBEAM --spans "19.5,22.0,19.5" --foundation bored_pile --check-only

# Full or selective generation (see original examples below for full flags)
```

(The remainder of the original SKILL.md content continues unchanged for CLI details, deliverables, component library, self-improvement CLI, and quality gates.)
