# `bridge-gfc-suite` (`v2.3`) — 60-Second Quickstart for Any AI Agent

This folder is **100% self-contained**. Any AI engineering/coding runtime (**Google Antigravity**, **Claude Code**, **OpenAI Codex**, **Grok CLI**, **Cursor**, **Gemini CLI**) can read `00_SKILL_SOUL.md & 01_MASTER_INDEX.md` + `SKILL.md` and immediately generate submission-grade Indian IRC/IS/MoRTH bridge GFC drawings (`.dxf` + `.lsp` + Dark/White `.png` + `.pdf`), Final Design Calculation Reports (`.docx` + `.pdf`), and Master-BBS-Synced BOQ Estimates (`.xlsx` + `.pdf`).

---

## 1. Install Python Dependencies (One-Time, Python 3.10+)
```bash
pip install -r "<SKILL_DIR>/requirements.txt"
python -B "<SKILL_DIR>/scripts/skill_evolver.py" health-check
```

## 2. Clean `v2.3` Package Layout
```text
bridge-gfc-suite/
├── 00_SKILL_SOUL.md & 01_MASTER_INDEX.md # Read FIRST & link in every response (Soul + Master Index)
├── SKILL.md                          # Master v2.3 workflow, 7-gate pre-flight & CLI reference
├── QUICKSTART.md                     # This 60-second guide
├── INSTALL_AND_TRANSFER_GUIDE.md     # Cross-PC & multi-agent installation guide
├── 00_START_HERE_TEAM_COMMON_GUIDE.md# Shared Google Drive team collaboration protocol
├── TEAM_MASTER_INDEX.md              # Auto-generated live dashboard (`team_sync_indexer.py rebuild`)
├── requirements.txt                  # Python dependencies
├── components_lib/                   # Sheet-independent 1:1 mm FloatingView CAD builders (v2.3)
│   ├── cad_primitives.py             # LWPOLYLINE/DIMENSION/LEADER primitives & crisp Dual-CTB renderer
│   ├── comp_gad_views.py             # Universal Multi-Span / Mixed-Type GAD (Elev, Split Plan, Detail B)
│   ├── comp_superstructure.py        # T-Beam, PSC-I, Slab, Box, Box Culvert, Composite Steel/Truss/Arch
│   ├── comp_deck_diaphragm_bearings.py # Cambered Deck, NJ Barrier, Cross-Girder, Pedestal Mesh & Sec I-I
│   ├── comp_substructure.py          # Standard/Stepped Pier (`SH05`) & Concentric Abutment/Wings (`SH06`)
│   ├── comp_foundations.py           # IRC:78 Pile Cap & Bored Piles (`PF/PP`, `AF/AP`), Open/Raft, Well
│   └── PROGRAM_REGISTRY.json         # Machine-readable component registry
├── scripts/                          # 19 verified standalone Python orchestrators & tools
│   ├── run_v2_complete_suite.py      # Master 1-command Handover -> GFC + Report + BOQ + 4-Gate QA
│   ├── ingest_v2_handover.py         # Handover ZIP/JSON normalizer & IS:1786 rebar auto-sizer
│   ├── component_sheet_composer.py   # Scale-aware ISO A1/A3 composer + complete K-285 Right Tower
│   ├── build_v2_report_and_estimate.py # Reconciled Design Report (.docx/.pdf) & BOQ (.xlsx/.pdf)
│   ├── hd_view_8x_subcrop_auditor.py # Mandatory 350 DPI View-Crop + 8x/16x HD Sub-Crop Visual Gate
│   ├── render_3d_model_view.py       # On-demand 3D OBJ camera & 4-view component X-Ray inspector
│   ├── skill_evolver.py              # Self-improvement CLI (health-check, precautions, lessons, SOR)
│   └── ...                           # Specialist 1-sheet/2-sheet/3-sheet GAD & 5-sheet PSCI/TBeam/Steel suites
├── precautions/                      # 9 active global, view-wise & bridge-wise precaution checklists
├── verified_codes/                   # Registry of verified reusable .py generators (zero binaries!)
├── knowledge_base/                   # IRC:5/6/22/24/78/83/112/SP:114, HSR/JKSOR, 12 bt_*.md & 3,361-img research
├── templates/                        # Parametric variable & rebar wiring JSON schemas
├── rules/ & styles/ & references/    # Drafting rules index, dual-contrast A1 styles & handover schema
├── learned_references/               # Distilled reference drawing cards (`INDEX.md` + `catalog.json`)
├── learning/ & team_contributions/   # M-01..M-34 preflight, user ledger, custom SOR & team ledger
└── examples/                         # Ready-to-run `sample_3span_tbeam_pile_handover.json`
```

## 3. Fast Command Reference (`Always pass python -B`)
```bash
# 1. Self-test the complete v2.3 pipeline on the bundled 3-span sample handover:
python -B "<SKILL_DIR>/scripts/run_v2_complete_suite.py" \
  "<SKILL_DIR>/examples/sample_3span_tbeam_pile_handover.json" \
  "<OUT_DIR>/Sample_3Span_Suite" --paper A1 --sor haryana_hsr_ch27 --dpi 220

# 2. Run mandatory 350 DPI View-Crop & 8x Sub-Crop Visual Gate on generated sheets:
python -B "<SKILL_DIR>/scripts/hd_view_8x_subcrop_auditor.py" \
  "<OUT_DIR>/Sample_3Span_Suite" --dpi 350 --grid 8

# 3. Inspect 3D OBJ geometry from a Complete Handover .ZIP Pack:
python -B "<SKILL_DIR>/scripts/render_3d_model_view.py" "<Handover_Pack.zip>" --inspect-all --out "<OUT_DIR>/3d_xrays"

# 4. Query IRC drafting rules or saved drawing styles:
python -B "<SKILL_DIR>/scripts/drafting_rules_engine.py" rules-for tbeam gad
python -B "<SKILL_DIR>/scripts/style_profile_manager.py" list
```
