# -*- coding: utf-8 -*-
"""Standardized Consultant Sheet Template Library (`sheet_templates_lib` v2.5 — 35 Modules / 41 Standardized Sheets).

Every sheet module in this package:
1. Has a self-descriptive filename showing exact bridge type, sheet role, views, and adaptable options (`K-293` / `K-295`).
2. Takes 100% parametric variable inputs (`params: dict`).
3. Emits BOTH native `1:1 mm` AutoCAD `.dxf` AND native AutoLISP `.lsp` (`0` loose `LINE`s, live `<>` `DIMENSION`s, native `LEADER`s) + `350 DPI` plots.
4. Enforces 100% 1-to-1 bidirectional BBS mark parity (`View Callouts <-> Vector-Shape BBS Table`) on all reinforcement sheets.
5. Supports dynamic structural adaptations (`open_raft <-> bored_pile`, `1-span <-> multi-span`, `skew <-> square`, `3/4/5-girder`, `single <-> split 50mm gap`).
"""
from __future__ import annotations

import importlib
import json
from pathlib import Path
from typing import Any

REGISTRY_PATH = Path(__file__).resolve().parent / "SHEET_LIBRARY_REGISTRY.json"


def load_sheet_library_registry() -> dict[str, Any]:
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def build_standardized_sheet(
    sheet_template_id: str,
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "",
    dpi: int = 350,
) -> dict[str, Any]:
    """Dispatches any of the 35 standardized sheet templates by `sheet_template_id`."""
    reg = load_sheet_library_registry()
    for entry in reg.get("sheets", []):
        if entry["sheet_template_id"] == sheet_template_id:
            mod_name = "sheet_templates_lib." + Path(entry["file"]).stem
            mod = importlib.import_module(mod_name)
            fn = getattr(mod, entry["entry_function"])
            kwargs: dict[str, Any] = {"out_dir": out_dir, "dpi": dpi}
            if stem:
                kwargs["stem"] = stem
            return fn(params or {}, **kwargs)
    raise KeyError(f"Unknown sheet_template_id: {sheet_template_id!r}")
