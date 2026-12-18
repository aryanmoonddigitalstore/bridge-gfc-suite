# -*- coding: utf-8 -*-
"""Standardized Sheet Template: Pier Bored Pile (`Ø1200 @ 3600`) & Pile Cap Reinf — Single or Split 50mm Gap (`K-293` / `K-295` / `K-296`).

Filename Purpose (Self-Descriptive):
  `sht_steel_composite_sh09_pier_bored_pile_and_pile_cap_reinf_single_or_split_bbs.py`
  - Bridge Type : Girder Bridge Pier on `Ø1200 @ 3D=3600` Bored Cast-in-Situ Pile Foundations
  - Sheet Role  : Sheets 11 & 14 — Pier Bored Pile & `5100mm` Pile Cap Complete `1..8` Reinforcement + Vector BBS:
      * `split_50mm_gap=False` -> Sheet 11 (`PG2` Single-Width `5100x12300`, `2x4=8` Piles — Ref `12 PIER1`)
      * `split_50mm_gap=True`  -> Sheet 14 (`PG4` Split-Width `5100x(9000+50+11000)`, `2x6=12` Piles w/ `50mm` Exp. Gap — Ref `15 PIER4`)
  - Reference   : `12 PIER1` & `15 PIER4` (`248/248` HD sub-crops audited, 100% 1-to-1 bidirectional BBS parity!)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[1]
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from sheet_templates_lib.sht_steel_composite_sh07_abutment_bored_pile_and_pile_cap_reinf_single_or_split_bbs import (
    build_abutment_pile_and_cap_reinf,
)


def build_steel_composite_sh09(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized Pier Bored Pile & Pile Cap Reinforcement Sheet (Single PG2 or Split PG4)."""
    return build_abutment_pile_and_cap_reinf(params, out_dir=out_dir, stem=stem, dpi=dpi, is_pier=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized Pier Bored Pile & Pile Cap Reinforcement (Single PG2 or Split PG4)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--split-50mm-gap", action="store_true")
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    if args.split_50mm_gap:
        ov["split_50mm_gap"] = True
    print(json.dumps(build_steel_composite_sh09(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
