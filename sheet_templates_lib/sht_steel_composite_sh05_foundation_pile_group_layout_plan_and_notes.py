# -*- coding: utf-8 -*-
"""Standardized Sheet Template: Composite Steel Girder Bridge — Sheet 05 Foundation Pile-Group Layout Plan (`K-293` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_steel_composite_sh05_foundation_pile_group_layout_plan_and_notes.py`
  - Bridge Type : Composite Welded Steel Plate Girder Bridge on Bored Pile Foundations (`SPLATE`)
  - Sheet Role  : Sheet 05 — Complete `60.0m` Foundation Layout Plan (`SCALE 1:250`, Exact `3D=3600` Asymmetric Split
                  `PG3`/`PG4` Pile Grid `1300|3600|3600|2500 | 50 | 1050|3600|3600|750`, Outer-Only `DSA` Return Walls,
                  Asymmetric `450/0` `USA` Return Walls, `300x300` Inner Corner Haunches, `R=600` Semicircular Cutwaters,
                  `28000` Existing Bridge w/ 11 Chainages, Retaining Wall, 7-Row Support Legend & ALL 13 Master IRC Notes!)
  - Reference   : `05 ASTRA IRC FOUNDATION PLAN OF COMPOSITE BRIDGE.dxf` (`48/48` HD sub-crops audited)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[1]
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from sheet_templates_lib.sheet_cad_engine import ConsultantSheet
from sheet_templates_lib.sht_psc_igirder_gad_sh01_elevation_plan_girder_xsec_open_or_pile import _deep_merge
from sheet_templates_lib.sht_steel_composite_sh01_gad_elevation_field_splices_stepped_pier_pedestal import (
    STEEL_COMPOSITE_DEFAULT_PARAMS,
)


def _draw_pier_stadium_plan(vp, cx: float, y_bot: float, y_top: float, *, cut_top: bool, cut_bot: bool, t: float = 1200.0) -> None:
    """Draws 1200mm wall pier in plan with `R=600` semicircular cutwater ONLY on requested outer ends (flush flat at 50mm gap!)."""
    r = 0.5 * t
    yb_s = y_bot + (r if cut_bot else 0.0)
    yt_s = y_top - (r if cut_top else 0.0)
    pts: list[tuple[float, float]] = []
    if cut_top:
        for k in range(13):
            a = math.radians(180.0 * k / 12.0)
            pts.append((cx + r * math.cos(a), yt_s + r * math.sin(a)))
    else:
        pts.extend([(cx + r, y_top), (cx - r, y_top)])
    if cut_bot:
        for k in range(13):
            a = math.radians(180.0 + 180.0 * k / 12.0)
            pts.append((cx + r * math.cos(a), yb_s + r * math.sin(a)))
    else:
        pts.extend([(cx - r, y_bot), (cx + r, y_bot)])
    vp.poly(pts, closed=True, layer="CONC_EDGE")


def _draw_pile_group_exact(
    vp,
    cx: float,
    y_bot: float,
    *,
    cap_l: float,
    cap_w: float,
    n_rows_l: int,
    pile_rel_ys: list[float],  # exact relative Ys from y_bot!
    dp: float,
    sp: float,
    pg_tag: str,
    is_abut: bool,
    abut_dir: float = 1.0,
    ret_top_inset: float | None = 450.0,  # None means NO return wall on top edge (flush stem!)
    ret_bot_inset: float | None = 0.0,    # None means NO return wall on bottom edge (flush stem!)
    cut_top: bool = True,
    cut_bot: bool = True,
    dim_side: str = "B",  # "B" | "T" | "NONE" (suppresses split middle collision!)
) -> None:
    y_top = y_bot + cap_w
    yc = y_bot + 0.5 * cap_w
    vp.rect(cx - 0.5 * cap_l, y_bot, cap_l, cap_w, layer="CONC_CUT")
    xs = [cx - 0.5 * (n_rows_l - 1) * sp + i * sp for i in range(n_rows_l)]
    for px in xs:
        for r_y in pile_rel_ys:
            py = y_bot + r_y
            vp.circle(px, py, 0.5 * dp, layer="CONC_FINE")
            vp.seg(px - 0.34 * dp, py, px + 0.34 * dp, py, layer="HATCH_FINE")
            vp.seg(px, py - 0.34 * dp, px, py + 0.34 * dp, layer="HATCH_FINE")

    if is_abut:
        # Stem & Outer Return Walls ONLY + 300x300 Inner Corner Haunches!
        y_st_t = y_top - (ret_top_inset if ret_top_inset is not None else 0.0)
        y_st_b = y_bot + (ret_bot_inset if ret_bot_inset is not None else 0.0)
        vp.rect(cx - 600.0, y_st_b, 1200.0, y_st_t - y_st_b, layer="CONC_EDGE")
        rx0 = (cx - 0.5 * cap_l) if abut_dir > 0 else (cx + 600.0)
        rw_l = 0.5 * cap_l - 600.0
        x_j = (cx - 600.0) if abut_dir > 0 else (cx + 600.0)
        s_h = -1.0 if abut_dir > 0 else 1.0
        if ret_top_inset is not None:
            vp.rect(rx0, y_st_t - 500.0, rw_l, 500.0, layer="CONC_EDGE")
            vp.seg(x_j + s_h * 300.0, y_st_t - 500.0, x_j, y_st_t - 800.0, layer="CONC_EDGE")
        if ret_bot_inset is not None:
            vp.rect(rx0, y_st_b, rw_l, 500.0, layer="CONC_EDGE")
            vp.seg(x_j + s_h * 300.0, y_st_b + 500.0, x_j, y_st_b + 800.0, layer="CONC_EDGE")
    else:
        y_p_t = y_top - (500.0 if cut_top else 0.0)
        y_p_b = y_bot + (500.0 if cut_bot else 0.0)
        _draw_pier_stadium_plan(vp, cx, y_p_b, y_p_t, cut_top=cut_top, cut_bot=cut_bot, t=1200.0)

    if pg_tag:
        vp.text(cx - 0.5 * cap_l - 950.0, yc, pg_tag, h_paper=2.0, layer="TEXT_BOLD", align="MR")
    if dim_side == "B":
        vp.dim_h(cx - 0.5 * cap_l, cx + 0.5 * cap_l, y_bot - 1400.0, y_bot)
    elif dim_side == "T":
        vp.dim_h(cx - 0.5 * cap_l, cx + 0.5 * cap_l, y_top + 1400.0, y_top)


def build_steel_composite_sh05(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "05_Steel_Composite_SH05_Foundation_Pile_Group_Layout_Plan_And_Notes",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized Composite Steel Girder Sheet 05 (Exact 60m Corridor Foundation Plan PG1..PG4 & 13 IRC Notes)."""
    P = _deep_merge(STEEL_COMPOSITE_DEFAULT_PARAMS, params)
    us_spans = [float(s) for s in P["us_spans_mm"]]
    ds_spans = [float(s) for s in P["ds_spans_mm"]]
    dp, sp = float(P["pile_dia_mm"]), float(P["pile_pitch_mm"])
    W_us, W_ds, W_srv, gap = float(P["W_us_mm"]), float(P["W_ds_main_mm"]), float(P["W_ds_srv_mm"]), float(P["split_gap_mm"])
    W_ex = 28000.0
    L_us, L_ds = sum(us_spans), sum(ds_spans)
    x_ds0 = L_us - L_ds

    # Exact `60000mm` vertical corridor stack (`y = -30000 .. +30000`, US pile cap = `12300` with 450 overhang above `11850`!):
    y_srv_b = -30000.0                  # 9000 -> -21000
    y_dsm_b = y_srv_b + W_srv + gap     # -20950 -> -9950 (11000)
    y_ex_b  = y_dsm_b + W_ds + gap      # -9900 -> +18100 (28000)
    y_us_b  = y_ex_b + W_ex + gap       # +18150 -> +30450 (12300 cap = 11850 + 450 top overhang!)

    sc_f = 250.0  # Snapped Indian standard scale!
    sheet = ConsultantSheet(sheet_id="STEEL_COMP_SH05_FOUND_PLAN", paper="A1", base_scale=sc_f)

    v_fp = sheet.add_viewport(
        "Foundation_Pile_Group_Layout_Plan_PG1_To_PG4",
        origin_paper_mm=(62.0, 368.0),
        view_scale=sc_f,
        crop_box_paper_mm=(12.0, 170.0, 624.0, 582.0),
    )

    # 1) Upstream Pile Groups (`PG1` 3x4, `PG2` 2x4): `750 | 3600 | 3600 | 3600 | 750 = 12300`, asymmetric `450` top / `0` bottom!
    us_xs = [0.0]
    for s in us_spans:
        us_xs.append(us_xs[-1] + s)
    us_tags = ["USA1"] + [f"USP{i}" for i in range(1, len(us_spans))] + ["USA2"]
    us_py = [750.0, 4350.0, 7950.0, 11550.0]
    for i, (sx, tg) in enumerate(zip(us_xs, us_tags)):
        is_ab = (i == 0 or i == len(us_spans))
        _draw_pile_group_exact(
            v_fp, sx, y_us_b,
            cap_l=(8700.0 if is_ab else 5100.0), cap_w=12300.0,
            n_rows_l=(3 if is_ab else 2), pile_rel_ys=us_py,
            dp=dp, sp=sp, pg_tag=("PG1" if is_ab else "PG2"),
            is_abut=is_ab, abut_dir=(1.0 if i == 0 else -1.0),
            ret_top_inset=450.0, ret_bot_inset=0.0, cut_top=True, cut_bot=True, dim_side="B",
        )
        v_fp.oval_grid_bubble(sx, y_us_b + 12300.0 + 6200.0, tg, rx_paper=7.2, ry_paper=4.0)
        v_fp.centerline(sx, y_us_b - 1200.0, sx, y_us_b + 12300.0 + 4900.0)
    for i in range(len(us_spans)):
        v_fp.dim_h(us_xs[i], us_xs[i + 1], y_us_b + 12300.0 + 3200.0, y_us_b + 12300.0, suffix="C/C EXP.")
    v_fp.leader(600.0, y_us_b + 650.0, 8200.0, y_us_b + 4800.0, "HAUNCH (300x300) TYP.", side="R", h_paper=1.45)

    # 2) Existing `28000mm` Bridge + 11 Survey Chainages + Proposed Retaining Wall + Flow Arrows!
    v_fp.rect(-6000.0, y_ex_b, L_us + 12000.0, W_ex, layer="CONC_FINE")
    v_fp.centerline(-6000.0, y_ex_b + 0.5 * W_ex, L_us + 6000.0, y_ex_b + 0.5 * W_ex)
    v_fp.text(0.5 * L_us, y_ex_b + 0.5 * W_ex + 3200.0, "EXISTING BRIDGE CORRIDOR (28000 WIDE)", h_paper=1.95, layer="TEXT_BOLD", align="MC")
    v_fp.text(0.18 * L_us, y_ex_b + 0.5 * W_ex - 3500.0, "UP STREAM  ^   |   v  DN STREAM", h_paper=1.65, layer="TEXT_BOLD", align="MC")
    for k_ch in range(11):
        x_ch = k_ch * (L_us / 10.0)
        v_fp.circle(x_ch, y_ex_b + 0.5 * W_ex, 260.0, layer="CONC_FINE")
        if k_ch % 2 == 0:
            v_fp.text(x_ch, y_ex_b + 0.5 * W_ex + 700.0, f"CH.{569.556 + k_ch * 10.7:.2f}", h_paper=1.2, align="BC")
    v_fp.rect(-4500.0, y_ex_b - 550.0, x_ds0 + 4500.0, 500.0, layer="CONC_CUT")
    v_fp.text(0.45 * x_ds0, y_ex_b - 1950.0, "PROPOSED RETAINING WALL", h_paper=1.55, layer="TEXT_BOLD", align="TC")

    # 3) Downstream Split Pile Groups (`PG3` 3x6, `PG4` 2x6) — EXACT `3D=3600` Asymmetric Coords + NO Interior Return Walls + NO Colliding Middle Dim!
    # Lower `9000` cap (bottom->gap): `750 | 3600 | 3600 | 1050`; `50` GAP; Upper `11000` cap (gap->top): `2500 | 3600 | 3600 | 1300` -> `1050+50+2500 = 3600` EXACT!
    ds_srv_py = [750.0, 4350.0, 7950.0]
    ds_dsm_py = [2500.0, 6100.0, 9700.0]
    ds_xs = [x_ds0]
    for s in ds_spans:
        ds_xs.append(ds_xs[-1] + s)
    ds_tags = ["DSA1"] + [f"DSP{i}" for i in range(1, len(ds_spans))] + ["DSA2"]
    for i, (sx, tg) in enumerate(zip(ds_xs, ds_tags)):
        is_ab = (i == 0 or i == len(ds_spans))
        _draw_pile_group_exact(
            v_fp, sx, y_dsm_b,
            cap_l=(8700.0 if is_ab else 5100.0), cap_w=W_ds,
            n_rows_l=(3 if is_ab else 2), pile_rel_ys=ds_dsm_py,
            dp=dp, sp=sp, pg_tag=("PG3" if is_ab else "PG4"),
            is_abut=is_ab, abut_dir=(1.0 if i == 0 else -1.0),
            ret_top_inset=0.0, ret_bot_inset=None, cut_top=True, cut_bot=False, dim_side="NONE",
        )
        _draw_pile_group_exact(
            v_fp, sx, y_srv_b,
            cap_l=(8700.0 if is_ab else 5100.0), cap_w=W_srv,
            n_rows_l=(3 if is_ab else 2), pile_rel_ys=ds_srv_py,
            dp=dp, sp=sp, pg_tag="",
            is_abut=is_ab, abut_dir=(1.0 if i == 0 else -1.0),
            ret_top_inset=None, ret_bot_inset=0.0, cut_top=False, cut_bot=True, dim_side="B",
        )
        v_fp.oval_grid_bubble(sx, y_srv_b - 6800.0, tg, rx_paper=7.2, ry_paper=4.0)
        v_fp.centerline(sx, y_srv_b - 5500.0, sx, y_dsm_b + W_ds + 1200.0)
    for i in range(len(ds_spans)):
        v_fp.dim_h(ds_xs[i], ds_xs[i + 1], y_srv_b - 3600.0, y_srv_b, suffix="C/C EXP.")
    # Right ROW Width Chain summing to EXACT `60000mm`!
    xr_f = L_us + 7800.0
    v_fp.dim_v(xr_f, y_srv_b, y_srv_b + W_srv, L_us + 4350.0)
    v_fp.dim_v(xr_f, y_dsm_b, y_dsm_b + W_ds, L_us + 4350.0)
    v_fp.dim_v(xr_f, y_ex_b, y_ex_b + W_ex, L_us + 4350.0)
    v_fp.dim_v(xr_f, y_us_b, y_us_b + W_us, L_us + 4350.0)
    v_fp.dim_v(xr_f + 3600.0, y_srv_b, y_us_b + W_us, L_us + 4350.0, suffix="CORRIDOR")
    v_fp.view_title(0.5 * L_us, y_srv_b - 10200.0, "FOUNDATION PLAN OF PROPOSED BRIDGE SHOWING WIDENING SCHEME", "(SCALE 1:250)", title_h_paper=2.55)

    # VIEW 2: PILE GROUP SCHEDULE, 7-ROW SUPPORT LEGEND & ALL 13 MASTER IRC NOTES!
    sheet.draw_data_table(
        630.0, 572.0,
        "BORED PILE GROUP SCHEDULE (Ø1200 @ 3D = 3600mm)",
        ["GRP", "SUPPORTS", "CAP SIZE (m)", "GRID", "PILES"],
        [18.0, 38.0, 74.0, 26.0, 36.0],
        [
            ["PG1", "USA1, USA2", "8.70 x 12.30 x 1.80",         "3 x 4", "12 NOS"],
            ["PG2", "USP1, USP2", "5.10 x 12.30 x 1.80",         "2 x 4", "8 NOS"],
            ["PG3", "DSA1, DSA2", "8.70 x (11.0+0.05+9.0)x1.80", "3 x 6", "18 NOS"],
            ["PG4", "DSP1",       "5.10 x (11.0+0.05+9.0)x1.80", "2 x 6", "12 NOS"],
        ],
        row_h_mm=6.2, hdr_h_mm=8.5, h_txt=1.50,
        register_view_id="Pile_Group_Schedule_Table",
    )

    sheet.draw_data_table(
        630.0, 515.0,
        "SUPPORT DESIGNATION LEGEND (7 SUPPORTS)",
        ["CODE", "SUPPORT DESCRIPTION"],
        [28.0, 164.0],
        [
            ["USA1", "ABUTMENT-1 ON UPSTREAM MAIN BRIDGE"],
            ["USP1", "WALL PIER-1 ON UPSTREAM MAIN BRIDGE"],
            ["USP2", "WALL PIER-2 ON UPSTREAM MAIN BRIDGE"],
            ["USA2", "ABUTMENT-2 ON UPSTREAM MAIN BRIDGE"],
            ["DSA1", "SPLIT ABUTMENT-1 ON DOWNSTREAM SIDE (50mm GAP)"],
            ["DSP1", "SPLIT WALL PIER-1 ON DOWNSTREAM SIDE (50mm GAP)"],
            ["DSA2", "SPLIT ABUTMENT-2 ON DOWNSTREAM SIDE (50mm GAP)"],
        ],
        row_h_mm=5.4, hdr_h_mm=6.8, h_txt=1.50,
        register_view_id="Support_Designation_Legend",
    )

    # ALL 13 Master IRC Consultant Notes cleanly laid out across bottom band!
    sheet.draw_notes_block(
        18.0, 162.0,
        [
            "ALL DIMENSIONS ARE IN mm & LEVELS/CHAINAGES IN METERS. NO DIMENSIONS SHALL BE SCALED OFF THIS DRAWING.",
            "LIVE LOADING (IRC:6): (a) MAIN BRIDGE = 1 LANE CLASS 70R + 1 LANE CLASS A OR 3 LANES CLASS A; (b) SERVICE BRIDGE = 2 LANES CLASS A OR 1 LANE 70R; FOOTPATH = 5.0 kN/m2.",
            "CONCRETE GRADES: M35 IN DECK, SUBSTRUCTURE, PILE CAPS & BORED PILES; M40 IN CRASH BARRIER; M30 IN APPROACH SLABS; M15 IN 100mm LEVELLING PCC.",
            "STRUCTURAL STEEL = Fe410WB (IS:2062); HSFG BOLTS = CLASS 10.9S (IS:3757); REINFORCEMENT = Fe-500 (IS:1786).",
            "CLEAR COVERS: 50mm IN SUPERSTRUCTURE & SUBSTRUCTURE; 75mm IN BORED PILES & PILE CAPS. MIN BOND = 40d, LAP = 72d (MAX 50% STAGGERED).",
            "1200mm DIA BORED CAST-IN-SITU PILES (SAFE CAPACITY = 250T VERTICAL / 30T HORIZONTAL) SHALL BE VERIFIED BY INITIAL & ROUTINE LOAD TESTS PER IS:2911.",
            "50mm CONTINUOUS EXPANSION JOINT SEPARATES PROPOSED BRIDGES FROM EXISTING BRIDGE & SEPARATES DS MAIN FROM LOWER SERVICE BRIDGE.",
        ],
        max_chars=132, line_step_mm=3.55, h_txt=1.62,
    )
    sheet.draw_notes_block(
        462.0, 162.0,
        [
            "HYDRAULIC JACKING LOCATIONS ARE SHOWN AS (X) IN PLAN & (^) IN ELEVATION AT +/-700mm FROM GIRDER C/Ls ON END CROSS-GIRDERS.",
            "BACKFILL BEHIND ABUTMENTS & RETURN WALLS: GRANULAR FILL PER IRC:6 (c=0, phi>30 deg, delta=22.5 deg, gamma_d=20 kN/m3).",
            "PROVIDE 100mm DIA PVC WEEP HOLES @ 1000mm C/C STAGGERED BOTH HORIZONTALLY & VERTICALLY FROM LWL TO HFL WITH 600mm FILTER MEDIA.",
            "65mm WEARING COAT CONSISTS OF 15mm MASTIC ASPHALT WATERPROOFING + 2x25mm ASPHALTIC CONCRETE PER MoRTH SPECIFICATIONS.",
            "50mm STRIP-SEAL EXPANSION JOINTS SHALL CONFORM TO MoRTH CIRCULAR & BE INSTALLED BY APPROVED SPECIALIZED AGENCY.",
            "POT-PTFE BEARINGS SHALL CONFORM TO IRC:83 (PART-III) & BE TESTED AT APPROVED LAB PRIOR TO INSTALLATION.",
        ],
        title="NOTES (CONTD.):-",
        max_chars=104, line_step_mm=3.55, h_txt=1.62,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-STL-FND-05"
    tb["sheet_title"] = "FOUNDATION LAYOUT PLAN OF COMPOSITE STEEL\nBRIDGE SHOWING PILE GROUPS PG1 TO PG4 (60.0m CORRIDOR)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized Composite Steel Girder Sheet 05 (Foundation Pile Group Layout Plan)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="05_Steel_Composite_SH05_Foundation_Pile_Group_Layout_Plan_And_Notes")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_steel_composite_sh05(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
