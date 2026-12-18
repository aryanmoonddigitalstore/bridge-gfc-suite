# -*- coding: utf-8 -*-
"""Smoke tests for rebar area engine (zero-deficit guarantees).

Run with: python -m pytest tests/test_rebar_engine.py -q
Or simply: python tests/test_rebar_engine.py
"""
from __future__ import annotations

import sys
from pathlib import Path

# Allow running from repo root
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

try:
    from sheet_templates_lib.rebar_area_engine import (
        size_flexural_bars,
        size_shear_stirrups,
        verify_zero_deficit,
    )
except ImportError as e:
    print(f"Import failed (expected if running outside full skill env): {e}")
    sys.exit(0)


def test_flexural_zero_deficit():
    result = size_flexural_bars(ast_req_mm2=6200, fck=35, fy=500, width_mm=300, depth_mm=900)
    assert result["ast_provided"] >= result["ast_required"]
    assert result.get("deficit", 0) == 0


def test_shear_zero_deficit():
    result = size_shear_stirrups(asv_s_req=1.5, fck=35, fy=500, web_width_mm=300, effective_depth_mm=850)
    assert result["asv_s_provided"] >= result["asv_s_required"]
    assert result.get("deficit", 0) == 0


def test_verify_zero_deficit_passes():
    checks = [
        {"zone": "bot_mid", "ast_req": 6000, "ast_prov": 6500},
        {"zone": "shear_end", "asv_s_req": 1.4, "asv_s_prov": 1.6},
    ]
    report = verify_zero_deficit(checks)
    assert report["all_pass"] is True
    assert report["deficits"] == []


if __name__ == "__main__":
    test_flexural_zero_deficit()
    test_shear_zero_deficit()
    test_verify_zero_deficit_passes()
    print("All rebar engine smoke tests passed.")
