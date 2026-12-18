# -*- coding: utf-8 -*-
"""Draftsman Step-by-Step Component Builders (`bridge-gfc-suite` v3.0 — `K-305`).

Primary production engine: every component reads handover/project variables, runs IRC:112 `Ast_req / Asv_req`
auto-sizing (`0 DEFICIT`), draws ONLY active components & bars with single-polyline `135-deg` hooks and
dual-mode `K-300` detailing, and emits native `1:1 mm` `.dxf` + `.lsp` + `350 DPI` `_WHITE.pdf/.png`.
"""
from __future__ import annotations

import importlib
import json
from pathlib import Path
from typing import Any

REGISTRY_PATH = Path(__file__).resolve().parent / "DRAFTSMAN_COMPONENTS_REGISTRY.json"


def load_components_registry() -> dict[str, Any]:
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def build_draftsman_component(
    component_id: str,
    spec: dict[str, Any],
    out_dir: str | Path,
    stem: str = "",
    *,
    dpi: int = 300,
) -> dict[str, Any]:
    reg = load_components_registry()
    cid = str(component_id).strip().upper()
    entry = next((c for c in reg["active_components"] if c["component_id"] == cid), None)
    if not entry:
        raise ValueError(f"Unknown or unbuilt Draftsman component_id '{cid}'. Check DRAFTSMAN_COMPONENTS_REGISTRY.json.")
    mod_path = entry["module"].replace("/", ".").removesuffix(".py")
    mod = importlib.import_module(mod_path)
    fn = getattr(mod, entry["entry_function"])
    out_stem = stem.strip() or f"{cid}_{entry['entry_function'].removeprefix('build_')}"
    return fn(spec, Path(out_dir), out_stem, dpi=dpi)
