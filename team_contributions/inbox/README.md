# Staging Inbox (`team_contributions/inbox/`)

Drop experimental or work-in-progress `.py` drawing scripts here using naming format:
`<YYYYMMDD>_<yourname>_<bridge>_<view>.py`

Once verified (`0` DXF errors + AutoCAD `DIST`/live `<>` check + Vision Audit PASS):
1. Move/promote clean `.py` code into `scripts/` or `components_lib/`.
2. Register it via `python scripts/skill_evolver.py register-verified-code ...`.
3. Log your contribution & rebuild the master dashboard via `python scripts/team_sync_indexer.py log ...` and `python scripts/team_sync_indexer.py rebuild`.
