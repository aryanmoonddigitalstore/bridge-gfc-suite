# 00_SKILL_SOUL_EN.md — English Authoritative Summary of the Skill Soul

> **Mandatory:** Always read this English summary together with `00_SKILL_SOUL.md` and `01_MASTER_INDEX.md` before any work. Link both in every response.

## Core Principles (Never Break)

1. **Quality over speed** — Every drawing must meet real NHAI/PWD/IRC consultancy standard. No schematic, half-empty, or generic drawings.

2. **Draftsman component architecture (v3.1 / K-305)** — Build bridge component-by-component (`CMP-01` to `CMP-11`). Only active components and active bars are drawn. Optional elements are 100% omitted when toggled off.

3. **Zero-deficit IRC sizing** — Always run `rebar_area_engine.py` so `Ast_provided >= max(Ast_req, Ast_min)` and `Asv/s_provided >= max(Asv/s_req, Asv/s_min)`. Hard-abort on any deficit. Compliance table is mandatory on every sheet.

4. **Single continuous LWPOLYLINE 135° stirrups** (`P-GLB-02`) — One polyline per closed stirrup. Dual native output: 1:1 mm `.DXF` + editable `.LSP` + high-DPI `_WHITE.pdf/.png`.

5. **Missing-component Stop-and-Ask Gate** — If user requests `CMP-12` (Well Caisson), `CMP-13` (PSC Box), `CMP-14` (Truss/Arch/Steel Box), or `CMP-15` (Cable-Stayed/Extradosed/Suspension), stop immediately and ask to build the permanent SOP + builder first. Never improvise.

6. **Rebar detailing rules (K-300)** — Elevation/Plan: one representative bar + range arrow. Cross-section: ALL dots fully visible and tangential. Zero concrete hatching in rebar views. Zero bars outside concrete. Zero loose LINE entities.

7. **Monochrome consultant white-plot** — Jet-black lineweight hierarchy, `$LWDISPLAY=0`, no yellow ACI 2, 100% bidirectional BBS parity.

8. **Mandatory visual audit** — Always inspect `_WHITE.png` and high-res junction crops before delivery.

## Handover-First Decisions
- Check component availability first (`draftsman_orchestrator.py --check-only`).
- Size steel from Ast/Asv requirements.
- Auto-scale to standard IRC scales.
- Use real shapes (camber, inward-normal barriers, tapered caps, inward pile hooks, etc.).
- Single source of truth for titleblock, BBS, report, and BOQ.

This English summary is the authoritative quick reference for AI agents. The full Hindi Soul remains the detailed philosophical source.
