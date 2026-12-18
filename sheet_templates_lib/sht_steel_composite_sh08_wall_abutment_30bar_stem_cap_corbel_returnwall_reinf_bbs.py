# -*- coding: utf-8 -*-
"""Standardized Sheet Template: Wall Abutment 30-Bar Reinforcement — Dedicated SH-09 (Shaft/Return/Corners) & SH-10 (Cap/DirtWall/Corbel 'Y'/Pedestal) (`K-293` / `K-299` / `K-300`).

Filename Purpose (Self-Descriptive):
  `sht_steel_composite_sh08_wall_abutment_30bar_stem_cap_corbel_returnwall_reinf_bbs.py`
  - Bridge Type : Composite Steel / Girder Bridge Wall-Type Abutment (`Single` or `Split 50mm Gap`)
  - Sheet Role  : TWO genuinely distinct multi-view consultant sheets (ZERO clone bug!):
      * `sheet_variant="shaft_and_return_wall"`        -> Sheet 09 (17-Mark Schedule: `1, 1a, 2, 2a, 3, 4, 5, 6, 22..30` — Shaft, Stepped T-T, Flat-Top Return Wall, Sec 2-2, Outer-to-Outer 45-deg Corners `29/30`, & 3-Part `1:25` LVL G/H Links!)
      * `sheet_variant="cap_dirtwall_corbel_pedestal"` -> Sheet 10 (16-Mark Schedule: `7..21a` — Dirt Wall `7..12`, 6-Leg Hexagonal Cap Stirrup `16`, Cap `13..15`, Enlarged Corbel `Detail 'Y'` `17..19`, `600x600` Mesh `21`, & Enlarged `700` Pedestal Sec E-E/Plan!)
  - v2.6 Upgrades (`K-299` + `K-300`):
      * Eliminated SH-09/SH-10 clone bug; roomy `7.4..7.6mm` BBS rows & 100% 1-to-1 bidirectional mark parity per sheet!
      * Fixed Bar `7` bevel protrusion (`c_bar_vert` `[` + `9` `c_bar_vert_left` `]` inside cap core); true 6-sided hexagonal outer stirrup `16` + 2 inner closed loops!
      * Fixed Return Wall flat-top rectangle (`ZERO` air protrusion), outer-to-outer `29/30` 45-deg corner bars, Bar `12` directly below `11` at dirt-wall top, centered `xp0 = -350` pedestal!
      * Enforced `K-300A` SP:34 `|<---o--->|` range arrows + `K-300B` full visible tangential dots (`13`=12, `14`=13, `15`=2+2, `18`=2, `22`=4, `6`=10 at end faces) + ZERO concrete hatching in rebar views!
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
from sheet_templates_lib.sht_steel_composite_sh07_abutment_bored_pile_and_pile_cap_reinf_single_or_split_bbs import (
    _draw_broken_pcc_between_piles,
)


def _draw_crossed_jack(vp: Any, cx: float, cy: float, r: float = 110.0) -> None:
    vp.circle(cx, cy, r, layer="CONC_FINE")
    d = 0.707 * r
    vp.seg(cx - d, cy - d, cx + d, cy + d, layer="CONC_FINE")
    vp.seg(cx - d, cy + d, cx + d, cy - d, layer="CONC_FINE")


def _build_sh09_shaft_and_return(P: dict[str, Any], *, out_dir: str | Path, stem: str, dpi: int) -> dict[str, Any]:
    """Dedicated Sheet 09: Wall Abutment Shaft (`1..6`), Stepped T-T, Flat-Top Return Wall (`22..28`), 45-Deg Corners (`29, 30`), & 3-Part LVL G/H Links."""
    split = bool(P.get("split_50mm_gap", True))
    stem_t, cap_w, cap_h = float(P["abut_stem_t_mm"]), float(P["abut_cap_w_mm"]), float(P["abut_cap_h_mm"])
    dw_t, rw_t = float(P["dirt_wall_t_mm"]), float(P["return_wall_t_mm"])
    hc, dp, sp = float(P["pile_cap_h_mm"]), float(P["pile_dia_mm"]), float(P["pile_pitch_mm"])
    W_srv, W_dsm, gap = float(P["W_ds_srv_mm"]), float(P["W_ds_main_mm"]), float(P["split_gap_mm"])
    cap_l = 8700.0
    h_srv, h_main = 2925.0, 4690.0  # 1765mm step between Service DSA1 & Main DSA2
    rw_l, rw_h = 3750.0, 5850.0
    c = 50.0

    sheet = ConsultantSheet(sheet_id="STEEL_COMP_ABUT_SH09_SHAFT_RET", paper="A1", base_scale=60.0)

    # =========================================================================
    # VIEW 1: DIMENSIONAL ELEVATIONS L-L & STEPPED T-T (Top-Left, Scale 1:125)
    # =========================================================================
    v_el = sheet.add_viewport(
        "Dimensional_Elevations_LL_And_Stepped_TT",
        origin_paper_mm=(50.0, 465.0),
        view_scale=125.0,
        crop_box_paper_mm=(12.0, 365.0, 292.0, 582.0),
    )
    # 1A) L-L Elevation (ox = 0)
    l_xs = [-sp, 0.0, sp]
    v_el.rect(-0.5 * cap_l, -hc, cap_l, hc, layer="CONC_CUT")
    _draw_broken_pcc_between_piles(v_el, -0.5 * cap_l - 150.0, 0.5 * cap_l + 150.0, -hc - 100.0, 100.0, l_xs, dp)
    for px in l_xs:
        v_el.rect(px - 0.5 * dp, -hc - 1800.0, dp, 1800.0, layer="CONC_EDGE")
        v_el.pile_wave_break(px, -hc - 1250.0, dp)
    v_el.rect(-0.5 * stem_t, 0.0, stem_t, h_main, layer="CONC_CUT")
    # Flat-top return wall & approach slab behind dirt wall
    v_el.rect(-0.5 * stem_t - rw_l, 0.0, rw_l, h_main + cap_h + 2100.0, layer="CONC_EDGE")
    v_el.poly([
        (-0.5 * stem_t, h_main), (0.5 * stem_t, h_main), (0.5 * cap_w, h_main + 300.0),
        (0.5 * cap_w, h_main + cap_h), (-0.5 * cap_w, h_main + cap_h), (-0.5 * cap_w, h_main + 300.0),
    ], closed=True, layer="CONC_CUT")
    v_el.rect(-0.5 * cap_w, h_main + cap_h, dw_t, 2100.0, layer="CONC_CUT")
    v_el.rect(-0.5 * cap_w - 3500.0, h_main + cap_h + 1800.0, 3500.0, 300.0, layer="CONC_HIDDEN")
    v_el.dim_h(-0.5 * cap_l, 0.5 * cap_l, -hc - 2200.0, -hc)
    v_el.dim_v(-0.5 * cap_l - 650.0, 0.0, h_main, -0.5 * stem_t)
    v_el.view_title(0.0, -hc - 3050.0, "ELEVATION ALONG L-L", "(SCALE 1:125)", title_h_paper=2.0)

    # 1B) Stepped Split Elevation T-T (ox = 17500)
    ox_tt = 16200.0
    w_tot = W_srv + gap + W_dsm
    x0 = ox_tt - 0.5 * w_tot
    p_tt = [x0 + 750.0, x0 + 4350.0, x0 + 7950.0, x0 + W_srv + gap + 2500.0, x0 + W_srv + gap + 6100.0, x0 + W_srv + gap + 9700.0]
    v_el.rect(x0, -hc, W_srv, hc, layer="CONC_CUT")
    v_el.rect(x0 + W_srv + gap, -hc, W_dsm, hc, layer="CONC_CUT")
    _draw_broken_pcc_between_piles(v_el, x0 - 150.0, x0 + W_srv + 150.0, -hc - 100.0, 100.0, p_tt[:3], dp)
    _draw_broken_pcc_between_piles(v_el, x0 + W_srv + gap - 150.0, x0 + w_tot + 150.0, -hc - 100.0, 100.0, p_tt[3:], dp)
    for px in p_tt:
        v_el.rect(px - 0.5 * dp, -hc - 1800.0, dp, 1800.0, layer="CONC_EDGE")
        v_el.pile_wave_break(px, -hc - 1250.0, dp)
    # Stepped shafts: DSA1 (9000, h_srv=2925) + 50mm gap + DSA2 (11000, h_main=4690)
    v_el.rect(x0, 0.0, W_srv, h_srv, layer="CONC_CUT")
    v_el.rect(x0, h_srv, W_srv, cap_h, layer="CONC_EDGE")
    v_el.rect(x0 + W_srv + gap, 0.0, W_dsm, h_main, layer="CONC_CUT")
    v_el.rect(x0 + W_srv + gap, h_main, W_dsm, cap_h, layer="CONC_EDGE")
    v_el.dim_h(x0, x0 + W_srv, h_main + cap_h + 750.0, h_srv + cap_h)
    v_el.dim_h(x0 + W_srv + gap, x0 + w_tot, h_main + cap_h + 750.0, h_main + cap_h)
    v_el.dim_v(x0 + w_tot + 650.0, 0.0, h_main, x0 + w_tot)
    v_el.dim_v(x0 - 650.0, 0.0, h_srv, x0)
    v_el.text(x0 + 0.5 * W_srv, h_srv + cap_h + 1500.0, "STEP = 1765", h_paper=1.6, layer="TEXT_BOLD", align="BC")
    v_el.section_cut_arrow(x0 + W_srv + 0.5 * gap, h_main + cap_h + 1500.0, "A", dir_dx=0.0, dir_dy=-1.0, tail_len_paper=3.2, scale_mult=0.72)
    v_el.view_title(ox_tt, -hc - 3050.0, "STEPPED ELEVATION ALONG T-T (DSA1/DSA2)", "(SCALE 1:125)", title_h_paper=2.0)

    # =========================================================================
    # VIEW 2: WALL ABUTMENT SHAFT R/F (SEC B-B) & SHAFT PLAN / SEC A-A (Top-Center, 1:50 & 1:75)
    # =========================================================================
    v_sh = sheet.add_viewport(
        "Wall_Abutment_Shaft_Section_BB_Reinf",
        origin_paper_mm=(345.0, 425.0),
        view_scale=50.0,
        crop_box_paper_mm=(294.0, 355.0, 422.0, 582.0),
    )
    v_sh.rect(-1400.0, -950.0, 2800.0, 950.0, layer="CONC_CUT")
    v_sh.rect(-0.5 * stem_t, 0.0, stem_t, h_main, layer="CONC_CUT")
    v_sh.poly([
        (-0.5 * stem_t, h_main), (0.5 * stem_t, h_main), (0.5 * cap_w, h_main + 300.0),
        (0.5 * cap_w, h_main + cap_h), (-0.5 * cap_w, h_main + cap_h), (-0.5 * cap_w, h_main + 300.0),
    ], closed=True, layer="CONC_CUT")
    # Z-bars `1`/`1a` (Earth face: 300 outward in pile cap + 90-deg inward into cap top) & `2`/`2a` (Outer face)
    v_sh.rebar_poly([
        (-0.5 * stem_t + c - 300.0, -820.0), (-0.5 * stem_t + c, -820.0),
        (-0.5 * stem_t + c, h_main + cap_h - 80.0), (-0.5 * stem_t + c + 350.0, h_main + cap_h - 80.0),
    ])
    v_sh.rebar_poly([
        (0.5 * stem_t - c + 300.0, -820.0), (0.5 * stem_t - c, -820.0),
        (0.5 * stem_t - c, h_main + cap_h - 80.0), (0.5 * stem_t - c - 350.0, h_main + cap_h - 80.0),
    ])
    # FULL visible tangential horizontal dots `3` (EF) & `4` (OF) (`K-300B`!)
    d3 = v_sh.rebar_dot_row(-0.5 * stem_t + c + 24.0, 220.0, -0.5 * stem_t + c + 24.0, h_main - 200.0, 16, 16.0)
    d4 = v_sh.rebar_dot_row(0.5 * stem_t - c - 24.0, 220.0, 0.5 * stem_t - c - 24.0, h_main - 200.0, 16, 16.0)
    # Cross-links `5` (180-deg hooks @ 400 V) w/ K-300A range arrow
    v_sh.rebar_poly([(-0.5 * stem_t + c, 2400.0), (0.5 * stem_t - c, 2400.0)], layer="REBAR_STIR")
    v_sh.range_arrow(
        (0.0, 400.0), (0.0, h_main - 300.0),
        cross_pt=(0.0, 2400.0),
        mark="5", desc="T10 LINKS\n@400V STG",
        elbow_pt=(0.5 * stem_t + 480.0, 2100.0), side="R", h_paper=1.55,
    )
    v_sh.bar_callout(-0.5 * stem_t + c, 3650.0, -0.5 * stem_t - 480.0, 3850.0, "1", "T25 MAIN EF", side="L", h_paper=1.55)
    v_sh.bar_callout(-0.5 * stem_t + c, 2750.0, -0.5 * stem_t - 480.0, 2850.0, "1a", "T25 SRV EF", side="L", h_paper=1.55)
    v_sh.bar_callout(0.5 * stem_t - c, 3650.0, 0.5 * stem_t + 480.0, 3850.0, "2", "T16 MAIN OF", side="R", h_paper=1.55)
    v_sh.bar_callout(0.5 * stem_t - c, 2950.0, 0.5 * stem_t + 480.0, 3050.0, "2a", "T16 SRV OF", side="R", h_paper=1.55)
    v_sh.bar_callout(d3[4][0], d3[4][1], -0.5 * stem_t - 480.0, 1300.0, "3", "T16@120 EF", side="L", h_paper=1.55)
    v_sh.bar_callout(d4[4][0], d4[4][1], 0.5 * stem_t + 480.0, 1100.0, "4", "T16@120 OF", side="R", h_paper=1.55)
    v_sh.dim_h(-0.5 * stem_t, 0.5 * stem_t, h_main + cap_h + 380.0, h_main + cap_h)
    v_sh.view_title(0.0, -1450.0, "SHAFT R/F (SEC B-B)", "(SCALE 1:50)", title_h_paper=2.0)

    # --- 2B) SHAFT REINF. PLAN (`SEC X-X` w/ ALL 10 End-Face Dots `(6)` strictly inside border!) & STEPPED SEC A-A ---
    v_pl = sheet.add_viewport(
        "Shaft_Reinf_Plan_And_Stepped_Sec_AA",
        origin_paper_mm=(478.0, 515.0),
        view_scale=100.0,
        crop_box_paper_mm=(424.0, 355.0, 558.0, 582.0),
    )
    # Horizontal Shaft Plan (ox=0, length 9600 shown w/ left 500mm return wall & 300x300 chamfer + right 50mm gap face!)
    w_pl = 9600.0
    v_pl.poly([
        (-0.5 * w_pl, -0.5 * stem_t), (0.5 * w_pl, -0.5 * stem_t), (0.5 * w_pl, 0.5 * stem_t),
        (-0.5 * w_pl + 800.0, 0.5 * stem_t), (-0.5 * w_pl + 500.0, 0.5 * stem_t + 300.0),
        (-0.5 * w_pl + 500.0, 0.5 * stem_t + 1600.0), (-0.5 * w_pl, 0.5 * stem_t + 1600.0),
    ], closed=True, layer="CONC_CUT")
    v_pl.rebar_poly([(-0.5 * w_pl + c, -0.5 * stem_t + c), (0.5 * w_pl - c, -0.5 * stem_t + c)])
    v_pl.rebar_poly([(-0.5 * w_pl + c, 0.5 * stem_t - c), (0.5 * w_pl - c, 0.5 * stem_t - c)])
    # ALL 10 end-face dots `(6)` (5 per end face!) strictly inside concrete border!
    p6_r = v_pl.rebar_dot_row(0.5 * w_pl - c - 24.0, -0.5 * stem_t + c + 80.0, 0.5 * w_pl - c - 24.0, 0.5 * stem_t - c - 80.0, 5, 20.0)
    v_pl.rebar_dot_row(-0.5 * w_pl + c + 24.0, -0.5 * stem_t + c + 80.0, -0.5 * w_pl + c + 24.0, 0.5 * stem_t - c - 80.0, 5, 20.0)
    v_pl.rebar_dot_row(-0.5 * w_pl + 650.0, -0.5 * stem_t + c + 22.0, 0.5 * w_pl - 450.0, -0.5 * stem_t + c + 22.0, 14, 25.0)
    v_pl.rebar_dot_row(-0.5 * w_pl + 950.0, 0.5 * stem_t - c - 22.0, 0.5 * w_pl - 450.0, 0.5 * stem_t - c - 22.0, 14, 16.0)
    v_pl.bar_callout(p6_r[2][0], p6_r[2][1], 0.5 * w_pl - 350.0, 0.5 * stem_t + 850.0, "6", "10-T20 END FACE", side="L", h_paper=1.55)
    v_pl.view_title(0.0, -0.5 * stem_t - 950.0, "SHAFT PLAN (SEC X-X)", "(SCALE 1:100)", title_h_paper=1.95)

    # Stepped Longitudinal Shaft R/F (Section A-A below Plan, dy = -9200)
    dy_a = -10200.0
    v_pl.rect(-5600.0, dy_a, 4600.0, h_srv, layer="CONC_CUT")
    v_pl.rect(-850.0, dy_a, 5800.0, h_main, layer="CONC_CUT")
    v_pl.rebar_poly([(-5520.0, dy_a + 1400.0), (-1080.0, dy_a + 1400.0)])
    v_pl.rebar_poly([(-770.0, dy_a + 2300.0), (4870.0, dy_a + 2300.0)])
    v_pl.rebar_poly([(-3300.0, dy_a + 80.0), (-3300.0, dy_a + h_srv - 80.0)])
    v_pl.rebar_poly([(2100.0, dy_a + 80.0), (2100.0, dy_a + h_main - 80.0)])
    v_pl.range_arrow((-5500.0, dy_a + 800.0), (-1100.0, dy_a + 800.0), cross_pt=(-3300.0, dy_a + 800.0))
    v_pl.range_arrow((-750.0, dy_a + 1000.0), (4850.0, dy_a + 1000.0), cross_pt=(2100.0, dy_a + 1000.0))
    v_pl.text(-3300.0, dy_a + h_srv + 350.0, "DSA1 (2925)", h_paper=1.5, layer="TEXT_STD", align="BC")
    v_pl.text(2100.0, dy_a + h_main + 350.0, "DSA2 (4690)", h_paper=1.5, layer="TEXT_STD", align="BC")
    v_pl.view_title(-300.0, dy_a - 950.0, "SECTION A-A (STEPPED SHAFT R/F)", "(SCALE 1:100)", title_h_paper=1.95)

    # =========================================================================
    # VIEW 3: FLAT-TOP RETURN WALL R/F (`22..28`) + SECTION 2-2 (Bottom-Left, 1:50)
    # =========================================================================
    v_rw = sheet.add_viewport(
        "Return_Wall_FlatTop_Reinf_And_Sec_22",
        origin_paper_mm=(62.0, 92.0),
        view_scale=50.0,
        crop_box_paper_mm=(12.0, 46.0, 298.0, 355.0),
    )
    # FLAT-TOP rectangular Return Wall (`3750 x 5850` — ZERO sloping air protrusion!) + Shaft junction block left (`-1200..0`)
    v_rw.rect(-1200.0, 0.0, 1200.0, rw_h, layer="CONC_HIDDEN")
    v_rw.rect(0.0, 0.0, rw_l, rw_h, layer="CONC_CUT")
    v_rw.rect(-1200.0, -750.0, rw_l + 1200.0, 750.0, layer="CONC_EDGE")  # Pile cap base
    # 22: 4-T20 top horizontal U-bar inside flat top!
    v_rw.rebar_poly([(c, rw_h - 360.0), (c, rw_h - c), (rw_l - c, rw_h - c), (rw_l - c, rw_h - 360.0)])
    # 23: Free-end vertical (`4-T12`)
    v_rw.rebar_poly([(rw_l - c - 24.0, -450.0), (rw_l - c - 24.0, rw_h - c - 24.0)])
    # 28: Junction vertical (`4-T12`)
    v_rw.rebar_poly([(c + 24.0, -450.0), (c + 24.0, rw_h - c - 24.0)])
    # 24 (EF vert solid) & 25 (OF vert dashed) + K-300A range arrows!
    v_rw.rebar_poly([(1200.0, -520.0), (1200.0, rw_h - c - 24.0)])
    v_rw.rebar_poly([(2450.0, -520.0), (2450.0, rw_h - c - 24.0)], dashed=True)
    v_rw.range_arrow((120.0, 1150.0), (rw_l - 120.0, 1150.0), cross_pt=(1200.0, 1150.0), mark="24", desc="T12@100 EF", elbow_pt=(rw_l + 480.0, 1150.0), side="R", h_paper=1.55)
    v_rw.range_arrow((120.0, 1850.0), (rw_l - 120.0, 1850.0), cross_pt=(2450.0, 1850.0), mark="25", desc="T12@100 OF", elbow_pt=(rw_l + 480.0, 1950.0), side="R", h_paper=1.55)
    # 26 (EF horiz solid anchoring 1100mm into shaft) & 27 (OF horiz dashed) + K-300A range arrows!
    v_rw.rebar_poly([(-1100.0, 3950.0), (rw_l - c, 3950.0)])
    v_rw.rebar_poly([(-1100.0, 3050.0), (rw_l - c, 3050.0)], dashed=True)
    v_rw.range_arrow((1800.0, 120.0), (1800.0, rw_h - 150.0), cross_pt=(1800.0, 3950.0), mark="26", desc="T16@150 EF", elbow_pt=(rw_l + 480.0, 3950.0), side="R", h_paper=1.55)
    v_rw.range_arrow((2950.0, 120.0), (2950.0, rw_h - 150.0), cross_pt=(2950.0, 3050.0), mark="27", desc="T16@150 OF", elbow_pt=(rw_l + 480.0, 3050.0), side="R", h_paper=1.55)
    v_rw.bar_callout(1800.0, rw_h - c, 1950.0, rw_h + 450.0, "22", "4-T20 TOP", side="R", h_paper=1.55)
    v_rw.bar_callout(rw_l - c - 24.0, 4850.0, rw_l + 480.0, 4950.0, "23", "4-T12 END", side="R", h_paper=1.55)
    v_rw.bar_callout(c + 24.0, 5200.0, -750.0, rw_h + 450.0, "28", "4-T12 JCT", side="L", h_paper=1.55)
    v_rw.dim_h(0.0, rw_l, rw_h + 950.0, rw_h)
    v_rw.dim_v(-1650.0, 0.0, rw_h, -1200.0)
    v_rw.section_cut_arrow(2100.0, -1000.0, "2", dir_dx=-1.0, dir_dy=0.0, tail_len_paper=3.0, scale_mult=0.72)
    v_rw.section_cut_arrow(2100.0, rw_h + 300.0, "2", dir_dx=-1.0, dir_dy=0.0, tail_len_paper=3.0, scale_mult=0.72)
    v_rw.view_title(0.5 * rw_l, -1450.0, "R/F DETAILS OF 500mm RETURN WALL", "(SCALE 1:50)", title_h_paper=2.0)

    # --- 3B) SECTION 2-2 (Return Wall X-Sec `500mm` thick, right of Elev at ox = 8600) ---
    ox_22 = 8550.0
    v_rw.rect(ox_22 - 900.0, -750.0, 1800.0, 750.0, layer="CONC_EDGE")
    v_rw.rect(ox_22 - 0.5 * rw_t, 0.0, rw_t, rw_h, layer="CONC_CUT")
    # 24 & 25 verticals hooking LEFT into pile cap!
    v_rw.rebar_poly([(ox_22 - 0.5 * rw_t + c - 350.0, -620.0), (ox_22 - 0.5 * rw_t + c, -620.0), (ox_22 - 0.5 * rw_t + c, rw_h - c)])
    v_rw.rebar_poly([(ox_22 + 0.5 * rw_t - c - 350.0, -520.0), (ox_22 + 0.5 * rw_t - c, -520.0), (ox_22 + 0.5 * rw_t - c, rw_h - c)])
    # 4 FULL visible top dots `(22)` + FULL visible horizontal dots `(26)` & `(27)` (`K-300B`!)
    v_rw.rebar_dot_row(ox_22 - 0.5 * rw_t + c + 24.0, rw_h - c - 24.0, ox_22 + 0.5 * rw_t - c - 24.0, rw_h - c - 24.0, 4, 20.0)
    v_rw.rebar_dot_row(ox_22 - 0.5 * rw_t + c + 24.0, 260.0, ox_22 - 0.5 * rw_t + c + 24.0, rw_h - 260.0, 18, 16.0)
    v_rw.rebar_dot_row(ox_22 + 0.5 * rw_t - c - 24.0, 260.0, ox_22 + 0.5 * rw_t - c - 24.0, rw_h - 260.0, 18, 16.0)
    v_rw.dim_h(ox_22 - 0.5 * rw_t, ox_22 + 0.5 * rw_t, rw_h + 380.0, rw_h)
    v_rw.view_title(ox_22, -1450.0, "SECTION 2-2", "(SCALE 1:50)", title_h_paper=2.0)

    # =========================================================================
    # VIEW 4: BOTH `1:40` OUTER-TO-OUTER 45-DEG CORNERS (`29`, `30`) + 3-PART `1:25` LVL G/H LINKS (Bottom-Center)
    # =========================================================================
    v_cn = sheet.add_viewport(
        "ReEntrant_45Deg_Corner_Junctions_1to40",
        origin_paper_mm=(308.0, 198.0),
        view_scale=40.0,
        crop_box_paper_mm=(298.0, 140.0, 445.0, 352.0),
    )
    # 1) Stem (1200) to Return Wall (500) w/ 300x300 chamfer & Bar `29` routed OUTER-FACE TO OUTER-FACE (`600 -> 45° -> 600`!)
    oy1 = 1950.0
    v_cn.poly([
        (0.0, oy1), (2500.0, oy1), (2500.0, oy1 + 500.0), (1500.0, oy1 + 500.0),
        (1200.0, oy1 + 800.0), (1200.0, oy1 + 2400.0), (0.0, oy1 + 2400.0),
    ], closed=True, layer="CONC_CUT")
    # Outer-face to outer-face 45-deg haunch bar `29` (along chamfer outer face + 600mm legs into outer faces of wall & return)
    v_cn.rebar_poly([
        (2150.0, oy1 + c + 20.0), (1550.0, oy1 + c + 20.0),
        (c + 20.0, oy1 + 1600.0), (c + 20.0, oy1 + 2200.0),
    ])
    # Also inner chamfer reinforcement line along 300x300 chamfer
    v_cn.rebar_poly([(2150.0, oy1 + 440.0), (1470.0, oy1 + 440.0), (1140.0, oy1 + 770.0), (1140.0, oy1 + 1450.0)], layer="REBAR_STIR")
    v_cn.bar_callout(800.0, oy1 + 840.0, 1650.0, oy1 + 1450.0, "29", "T12@150 45-DEG\nOUTER-TO-OUTER", side="R", h_paper=1.55)
    v_cn.dim_h(1200.0, 1500.0, oy1 + 1020.0, oy1 + 800.0, outboard_side="R")

    # 2) Dirt Wall (300) to Return Wall (500) w/ 1500mm anchor & Bar `30` routed OUTER-FACE TO OUTER-FACE!
    oy2 = -1550.0
    v_cn.poly([
        (0.0, oy2), (2500.0, oy2), (2500.0, oy2 + 500.0), (500.0, oy2 + 500.0),
        (300.0, oy2 + 700.0), (300.0, oy2 + 2100.0), (0.0, oy2 + 2100.0),
    ], closed=True, layer="CONC_CUT")
    v_cn.rebar_poly([
        (1750.0, oy2 + c + 20.0), (1150.0, oy2 + c + 20.0),
        (c + 20.0, oy2 + 1200.0), (c + 20.0, oy2 + 1800.0),
    ])
    v_cn.bar_callout(600.0, oy2 + 640.0, 1350.0, oy2 + 1250.0, "30", "T12@150 DIRT-RET\n45-DEG CORNER", side="R", h_paper=1.55)
    v_cn.view_title(1250.0, oy2 - 650.0, "45-DEG CORNER HAUNCHES", "(SCALE 1:40)", title_h_paper=1.95)

    # --- 4B) 3-PART `1:25` STAGGERED LINKS (`LVL. G`, `LVL. H`, `PART ELEVATION @ 400V`) ---
    v_lk = sheet.add_viewport(
        "Staggered_Links_LVL_G_H_And_Part_Elev",
        origin_paper_mm=(452.0, 265.0),
        view_scale=25.0,
        crop_box_paper_mm=(446.0, 46.0, 558.0, 352.0),
    )
    for idx_l, (yl_0, lbl_l, shift) in enumerate(((1250.0, "PLAN AT LVL. G", 0), (-350.0, "PLAN AT LVL. H", 1))):
        v_lk.rect(0.0, yl_0, 2200.0, stem_t, layer="CONC_CUT")
        xs_v = [200.0 + k * 250.0 for k in range(8)]
        for k, xv in enumerate(xs_v):
            v_lk.rebar_dot(xv, yl_0 + c + 22.0, 25.0)
            v_lk.rebar_dot(xv, yl_0 + stem_t - c - 22.0, 16.0)
            if (k % 2) == shift:
                # 180-deg hooked cross-link `(5)` terminating right on vertical bars!
                v_lk.rebar_poly([(xv + 22.0, yl_0 + c + 120.0), (xv + 22.0, yl_0 + c), (xv - 22.0, yl_0 + c), (xv - 22.0, yl_0 + stem_t - c), (xv + 22.0, yl_0 + stem_t - c), (xv + 22.0, yl_0 + stem_t - c - 120.0)], layer="REBAR_STIR")
        v_lk.text(1100.0, yl_0 - 240.0, lbl_l, h_paper=1.65, layer="TEXT_BOLD", align="TC")
    # PART ELEVATION showing 400mm vertical stagger between LVL. G & LVL. H
    yp_e = -2450.0
    v_lk.rect(0.0, yp_e, 2200.0, 1400.0, layer="CONC_CUT")
    for k in range(8):
        xv = 200.0 + k * 250.0
        v_lk.rebar_poly([(xv, yp_e + 60.0), (xv, yp_e + 1340.0)])
        ylk = yp_e + (320.0 if (k % 2 == 0) else 720.0)
        v_lk.rebar_dot(xv, ylk, 16.0, ringed=True)
        v_lk.rebar_dot(xv, ylk + 400.0 if ylk + 400.0 < yp_e + 1300.0 else ylk - 400.0, 16.0, ringed=True)
    v_lk.dim_v(-220.0, yp_e + 320.0, yp_e + 720.0, 200.0)
    v_lk.text(1100.0, yp_e - 260.0, "PART ELEVATION (LINKS @ 400 V)", h_paper=1.65, layer="TEXT_BOLD", align="TC")
    v_lk.view_title(1100.0, yp_e - 680.0, "STAGGERED LINKS (MARK 5)", "(SCALE 1:25)", title_h_paper=1.95)

    # Boxed LEGEND:- cleanly tucked at bottom of corner column (X=302..442, Y=50..132)
    lx0, ly0, lw, lh = 304.0, 52.0, 136.0, 32.0
    sheet.paper_rect(lx0, ly0, lw, lh, layer="CONC_EDGE")
    sheet.paper_text(lx0 + 4.0, ly0 + lh - 4.8, "LEGEND:-", h_mm=2.0, layer="TEXT_BOLD", align="ML")
    sheet.paper_poly([(lx0 + 4.0, ly0 + 19.5), (lx0 + 22.0, ly0 + 19.5)], layer="REBAR_MAIN")
    sheet.paper_text(lx0 + 25.0, ly0 + 19.5, "EARTH FACE (EF) / NEAR FACE R/F", h_mm=1.65, layer="TEXT_STD", align="ML")
    sheet.paper_poly([(lx0 + 4.0, ly0 + 12.5), (lx0 + 22.0, ly0 + 12.5)], layer="REBAR_HIDDEN")
    sheet.paper_text(lx0 + 25.0, ly0 + 12.5, "OUTER FACE (OF) / FAR FACE R/F", h_mm=1.65, layer="TEXT_STD", align="ML")
    sheet.paper_poly([(lx0 + 4.0, ly0 + 5.5), (lx0 + 22.0, ly0 + 5.5)], layer="REBAR_STIR")
    sheet.paper_text(lx0 + 25.0, ly0 + 5.5, "STAGGERED 180-DEG CROSS LINKS", h_mm=1.65, layer="TEXT_STD", align="ML")

    # =========================================================================
    # VIEW 5: DEDICATED 17-MARK SHAFT + RETURN WALL VECTOR BBS + NOTES (Right Tower)
    # =========================================================================
    bbs_09 = [
        {"mark": "1",   "dia": 25, "loc": "STEM EF MAIN",  "nos": 80,  "shape": "z_bar_ef",          "dims": "300+5150+350",  "cut_len_mm": 5800},
        {"mark": "1a",  "dia": 25, "loc": "STEM EF SRV",   "nos": 60,  "shape": "z_bar_ef",          "dims": "300+3400+350",  "cut_len_mm": 4050},
        {"mark": "2",   "dia": 16, "loc": "STEM OF MAIN",  "nos": 80,  "shape": "z_bar_of",          "dims": "300+5150+350",  "cut_len_mm": 5800},
        {"mark": "2a",  "dia": 16, "loc": "STEM OF SRV",   "nos": 60,  "shape": "z_bar_of",          "dims": "300+3400+350",  "cut_len_mm": 4050},
        {"mark": "3",   "dia": 16, "loc": "STEM HORIZ EF", "nos": 64,  "shape": "u_up",              "dims": "400+10900+400", "cut_len_mm": 11700},
        {"mark": "4",   "dia": 16, "loc": "STEM HORIZ OF", "nos": 64,  "shape": "u_down",            "dims": "400+10900+400", "cut_len_mm": 11700},
        {"mark": "5",   "dia": 10, "loc": "LINKS 250x400", "nos": 320, "shape": "link_180_both",     "dims": "120+1100+120",  "cut_len_mm": 1340},
        {"mark": "6",   "dia": 20, "loc": "END FACE VERT", "nos": 20,  "shape": "l_up",              "dims": "300+5100",      "cut_len_mm": 5400},
        {"mark": "22",  "dia": 20, "loc": "RET TOP 4 NOS", "nos": 8,   "shape": "u_down",            "dims": "360+3650+360",  "cut_len_mm": 4370},
        {"mark": "23",  "dia": 12, "loc": "RET FREE END",  "nos": 8,   "shape": "l_up",              "dims": "300+5750",      "cut_len_mm": 6050},
        {"mark": "24",  "dia": 12, "loc": "RET VERT EF",   "nos": 76,  "shape": "l_up",              "dims": "350+6150",      "cut_len_mm": 6500},
        {"mark": "25",  "dia": 12, "loc": "RET VERT OF",   "nos": 76,  "shape": "l_up",              "dims": "350+6150",      "cut_len_mm": 6500},
        {"mark": "26",  "dia": 16, "loc": "RET HORIZ EF",  "nos": 80,  "shape": "u_up",              "dims": "1100+3650+250", "cut_len_mm": 5000},
        {"mark": "27",  "dia": 16, "loc": "RET HORIZ OF",  "nos": 80,  "shape": "u_down",            "dims": "1100+3650+250", "cut_len_mm": 5000},
        {"mark": "28",  "dia": 12, "loc": "RET JCT 4 NOS", "nos": 8,   "shape": "l_up",              "dims": "300+6150",      "cut_len_mm": 6450},
        {"mark": "29",  "dia": 12, "loc": "45D STEM-RET",  "nos": 64,  "shape": "corner_haunch_45",  "dims": "600+1550+600",  "cut_len_mm": 2750},
        {"mark": "30",  "dia": 12, "loc": "45D DIRT-RET",  "nos": 36,  "shape": "corner_haunch_45",  "dims": "600+1150+600",  "cut_len_mm": 2350},
    ]

    yb_bbs, _ = sheet.draw_vector_bbs_table(
        564.0,
        575.0,
        bbs_09,
        title="SCHEDULE OF WALL ABUTMENT SHAFT & RETURN WALL (SH-1)",
        width_mm=263.0,
        row_h_mm=7.3,
        register_view_id="BBS_Schedule_Wall_Abutment_SH09",
    )
    sheet.draw_notes_block(
        564.0,
        yb_bbs - 7.5,
        [
            "CONCRETE GRADE = M35 IN WALL SHAFT & RETURN WALLS; REBAR = Fe-500 (IS:1786); CLEAR COVER = 50mm.",
            "SHAFT VERTICAL Z-BARS (1, 1a, 2, 2a) BEND 300mm OUTWARD AT PILE CAP & 90-DEG INWARD AT ABUTMENT CAP TOP.",
            "PROVIDE 10mm DIA 180-DEG CROSS-LINKS (MARK 5) STAGGERED AT LVL. G & LVL. H @ 400mm VERTICAL PITCH.",
            "45-DEG CORNER HAUNCH BARS (29, 30) RUN OUTER-FACE TO OUTER-FACE WITH 600mm STRAIGHT ANCHOR LEGS.",
            "RETURN WALL HORIZONTAL BARS (26, 27) SHALL ANCHOR 1100mm MINIMUM INTO ABUTMENT SHAFT WALL.",
            "FOR ABUTMENT CAP, DIRT WALL, CORBEL 'Y' & PEDESTAL REINFORCEMENT (MARKS 7..21a), REFER TO SHEET 10.",
        ],
        max_chars=74,
        line_step_mm=3.55,
        h_txt=1.72,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-STL-ABT-09"
    tb["sheet_title"] = "WALL ABUTMENT REINFORCEMENT DETAILS (SHEET 1 OF 2)\nSHAFT, STEPPED T-T, RETURN WALL, 45-DEG CORNERS & LINKS"
    sheet.draw_consultant_frame_and_titleblock(tb)
    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def _build_sh10_cap_corbel_pedestal(P: dict[str, Any], *, out_dir: str | Path, stem: str, dpi: int) -> dict[str, Any]:
    """Dedicated Sheet 10: Abutment Cap (`13..16` True 6-Leg Hex Stirrup), Dirt Wall (`7..12`), Corbel `Detail 'Y'` (`17..19`), & Pedestal (`20..21a`)."""
    stem_t, cap_w, cap_h = float(P["abut_stem_t_mm"]), float(P["abut_cap_w_mm"]), float(P["abut_cap_h_mm"])
    dw_t = float(P["dirt_wall_t_mm"])
    W_srv, W_dsm, gap = float(P["W_ds_srv_mm"]), float(P["W_ds_main_mm"]), float(P["split_gap_mm"])
    h_dw = 2450.0
    c = 50.0

    sheet = ConsultantSheet(sheet_id="STEEL_COMP_ABUT_SH10_CAP_CORBEL", paper="A1", base_scale=60.0)

    # =========================================================================
    # VIEW 1: ELEVATION L-L & FULL CAP PLAN w/ 7 PEDESTALS + 12 CROSSED-X JACKS (Top-Left, 1:100)
    # =========================================================================
    v_g10 = sheet.add_viewport(
        "Abutment_Cap_Elev_LL_And_Full_Cap_Plan",
        origin_paper_mm=(132.0, 515.0),
        view_scale=100.0,
        crop_box_paper_mm=(12.0, 355.0, 255.0, 582.0),
    )
    w_tot = W_srv + gap + W_dsm
    # Full Cap Plan (horizontal: 20050mm wide x 1650mm deep)
    x0 = -0.5 * w_tot
    v_g10.rect(x0, -0.5 * cap_w, W_srv, cap_w, layer="CONC_CUT")
    v_g10.rect(x0 + W_srv + gap, -0.5 * cap_w, W_dsm, cap_w, layer="CONC_CUT")
    v_g10.rect(x0, 0.5 * cap_w - dw_t, W_srv, dw_t, layer="CONC_EDGE")
    v_g10.rect(x0 + W_srv + gap, 0.5 * cap_w - dw_t, W_dsm, dw_t, layer="CONC_EDGE")
    # 7 Pedestals (3 SRV + 4 MAIN) & 12 Crossed-X Jacks!
    ped_xs = [x0 + 1800.0, x0 + 4500.0, x0 + 7200.0, x0 + W_srv + gap + 1500.0, x0 + W_srv + gap + 4350.0, x0 + W_srv + gap + 7200.0, x0 + W_srv + gap + 9750.0]
    for px in ped_xs:
        v_g10.rect(px - 350.0, -350.0, 700.0, 700.0, layer="CONC_EDGE")
        v_g10.circle(px, 0.0, 220.0, layer="BEARING_STEEL")
    for idx_j, px in enumerate(ped_xs):
        for dx_j in (-700.0, 700.0):
            jx = px + dx_j
            if (x0 + 350.0 < jx < x0 + W_srv - 350.0) or (x0 + W_srv + gap + 350.0 < jx < x0 + w_tot - 350.0):
                if idx_j in (0, 2, 3, 6) or dx_j > 0:
                    _draw_crossed_jack(v_g10, jx, 0.0, 140.0)
    v_g10.dim_h(x0, x0 + W_srv, 0.5 * cap_w + 850.0, 0.5 * cap_w)
    v_g10.dim_h(x0 + W_srv + gap, x0 + w_tot, 0.5 * cap_w + 850.0, 0.5 * cap_w)
    v_g10.dim_v(x0 - 850.0, -0.5 * cap_w, 0.5 * cap_w, x0)
    v_g10.view_title(0.0, -0.5 * cap_w - 1100.0, "PLAN AT ABUTMENT CAP & JACK LOCATIONS", "(SCALE 1:100, 7 PEDESTALS + JACKS)", title_h_paper=1.95)

    # Dimensional Elevation L-L below Plan (`dy = -8400`)
    dy_l = -8400.0
    v_g10.poly([
        (-0.5 * stem_t, dy_l - 1200.0), (0.5 * stem_t, dy_l - 1200.0), (0.5 * stem_t, dy_l),
        (0.5 * cap_w, dy_l + 300.0), (0.5 * cap_w, dy_l + cap_h), (-0.5 * cap_w, dy_l + cap_h),
        (-0.5 * cap_w, dy_l + 300.0), (-0.5 * stem_t, dy_l),
    ], closed=True, layer="CONC_CUT")
    xw_g = -0.5 * cap_w
    v_g10.poly([
        (xw_g, dy_l + cap_h), (xw_g + dw_t, dy_l + cap_h), (xw_g + dw_t, dy_l + cap_h + h_dw),
        (xw_g, dy_l + cap_h + h_dw), (xw_g, dy_l + cap_h + h_dw - 300.0),
        (xw_g - 200.0, dy_l + cap_h + h_dw - 300.0), (xw_g - 200.0, dy_l + cap_h + h_dw - 480.0),
        (xw_g, dy_l + cap_h + h_dw - 600.0),
    ], closed=True, layer="CONC_CUT")
    v_g10.rect(-350.0, dy_l + cap_h, 700.0, 240.0, layer="CONC_CUT")
    v_g10.dim_h(-0.5 * cap_w, 0.5 * cap_w, dy_l + cap_h + h_dw + 650.0, dy_l + cap_h)
    v_g10.dim_v(0.5 * cap_w + 650.0, dy_l, dy_l + cap_h, 0.5 * cap_w)
    v_g10.dim_v(0.5 * cap_w + 1500.0, dy_l + cap_h, dy_l + cap_h + h_dw, xw_g + dw_t)
    v_g10.view_title(0.0, dy_l - 2100.0, "ELEVATION ALONG L-L (CAP & DIRT WALL)", "(SCALE 1:100)", title_h_paper=1.95)

    # =========================================================================
    # VIEW 2: ENLARGED DIRT WALL (`7..12`) & ABUTMENT CAP (`13..16`) R/F (Top-Center, 1:25!)
    # =========================================================================
    v_cp = sheet.add_viewport(
        "DirtWall_And_Abutment_Cap_Reinf_1to25",
        origin_paper_mm=(345.0, 412.0),
        view_scale=25.0,
        crop_box_paper_mm=(258.0, 338.0, 434.0, 582.0),
    )
    # Tapered 1650x600 Cap (300 vert + 300 bevel to 1200 stem) + 300 Dirt Wall + 200x(180+120) Corbel + Centered 700 Pedestal (`xp0=-350`)
    v_cp.poly([
        (-0.5 * stem_t, -420.0), (0.5 * stem_t, -420.0), (0.5 * stem_t, 0.0),
        (0.5 * cap_w, 300.0), (0.5 * cap_w, cap_h), (-0.5 * cap_w, cap_h),
        (-0.5 * cap_w, 300.0), (-0.5 * stem_t, 0.0),
    ], closed=True, layer="CONC_CUT")
    v_cp.zig_zag_break(-0.5 * stem_t - 120.0, -420.0, 0.5 * stem_t + 120.0, -420.0, amp_paper=1.0)
    xw = -0.5 * cap_w  # -825.0
    yc_c = cap_h + h_dw - 300.0
    v_cp.poly([
        (xw, cap_h), (xw + dw_t, cap_h), (xw + dw_t, cap_h + h_dw), (xw, cap_h + h_dw),
        (xw, yc_c), (xw - 200.0, yc_c), (xw - 200.0, yc_c - 180.0), (xw, yc_c - 300.0),
    ], closed=True, layer="CONC_CUT")
    # Centered 700x240 pedestal (`xp0 = -350.0`!)
    xp0 = -350.0
    v_cp.rect(xp0, cap_h, 700.0, 240.0, layer="CONC_CUT")
    # Detail 'Y' callout ring around corbel!
    v_cp.circle(xw - 45.0, yc_c - 140.0, 330.0, layer="CONC_FINE")
    v_cp.text(xw - 260.0, yc_c + 240.0, "DETAIL 'Y'", h_paper=1.55, layer="TEXT_BOLD", align="BR")

    # TRUE 6-Legged Tapered Cap Stirrup `(16)`: Outer 6-sided bevel hexagon + 2 inner closed 135-deg loops (= exact 6 vertical legs!)
    v_cp.poly([
        (-775.0, 550.0), (775.0, 550.0), (775.0, 320.0),
        (550.0, 50.0), (-550.0, 50.0), (-775.0, 320.0),
    ], closed=True, layer="REBAR_STIR")
    v_cp.rebar_stirrup_135(-550.0, 50.0, 370.0, 500.0)
    v_cp.rebar_stirrup_135(180.0, 50.0, 370.0, 500.0)

    # EXACT FULL Visible Dots (`K-300B`!): (13)=12 top dots, (14)=13 bot dots, (15)=2L+2R taper dots strictly INSIDE outer hexagon!
    p13 = v_cp.rebar_dot_row(-750.0, 530.0, 750.0, 530.0, 12, 12.0)
    p14 = v_cp.rebar_dot_row(-525.0, 70.0, 525.0, 70.0, 13, 12.0)
    for sx in (-1.0, 1.0):
        v_cp.rebar_dot(sx * 635.0, 185.0, 12.0)  # 15 lower bevel dot strictly inside hex
        v_cp.rebar_dot(sx * 725.0, 295.0, 12.0)  # 15 upper bevel dot strictly inside hex

    # Dirt Wall `(7)` rear vert (`c_bar_vert` `[` — FIXED bevel protrusion! bends inward inside cap core!) & `(9)` front vert (`c_bar_vert_left` `]`)
    v_cp.rebar_poly([
        (xw + c + 160.0, cap_h + h_dw - c), (xw + c, cap_h + h_dw - c),
        (xw + c, 340.0), (-535.0, 110.0), (-300.0, 110.0),
    ])
    v_cp.rebar_poly([
        (xw + dw_t - c - 160.0, cap_h + h_dw - c), (xw + dw_t - c, cap_h + h_dw - c),
        (xw + dw_t - c, 110.0), (xw + dw_t - c - 220.0, 110.0),
    ])
    # Full visible dirt-wall horizontal dots `(8)` EF & `(10)` OF (`K-300B`!)
    d8 = v_cp.rebar_dot_row(xw + c + 18.0, cap_h + 150.0, xw + c + 18.0, cap_h + h_dw - 220.0, 12, 10.0)
    d10 = v_cp.rebar_dot_row(xw + dw_t - c - 18.0, cap_h + 150.0, xw + dw_t - c - 18.0, cap_h + h_dw - 220.0, 12, 10.0)
    # `(11)` = 3 top dots & `(12)` = 3 dots DIRECTLY UNDER `(11)` at dirt-wall top (FIXED!)
    p11 = v_cp.rebar_dot_row(xw + 68.0, cap_h + h_dw - 68.0, xw + dw_t - 68.0, cap_h + h_dw - 68.0, 3, 12.0)
    p12 = v_cp.rebar_dot_row(xw + 68.0, cap_h + h_dw - 140.0, xw + dw_t - 68.0, cap_h + h_dw - 140.0, 3, 12.0)

    # Corbel schematic inside main section (enlarged in View 3A `DETAIL 'Y'`)
    v_cp.rebar_poly([(xw + dw_t - c, yc_c - 38.0), (xw - 162.0, yc_c - 38.0), (xw - 162.0, yc_c - 155.0), (xw + dw_t - c, yc_c - 270.0)], layer="REBAR_STIR")
    v_cp.rebar_dot(xw - 145.0, yc_c - 54.0, 12.0)
    v_cp.rebar_dot(xw - 145.0, yc_c - 140.0, 12.0)

    # Pedestal `(20)` inv-U, `(21)` 2 mesh layers, `(21a)` closed tie (ZERO stray dot!)
    v_cp.rebar_poly([(xp0 + 45.0, cap_h - 260.0), (xp0 + 45.0, cap_h + 195.0), (xp0 + 655.0, cap_h + 195.0), (xp0 + 655.0, cap_h - 260.0)])
    v_cp.rebar_poly([(xp0 + 50.0, cap_h + 220.0), (xp0 + 650.0, cap_h + 220.0)], layer="REBAR_STIR")
    v_cp.rebar_poly([(xp0 + 50.0, cap_h + 140.0), (xp0 + 650.0, cap_h + 140.0)], layer="REBAR_STIR")
    v_cp.rebar_poly([(xp0 + 45.0, cap_h + 95.0), (xp0 + 655.0, cap_h + 95.0)], layer="REBAR_STIR")

    # Crisp exterior callouts (zero clutter!)
    v_cp.bar_callout(xw + c, cap_h + 1250.0, xw - 380.0, cap_h + 1300.0, "7", "T16@150", side="L", h_paper=1.55)
    v_cp.bar_callout(d8[3][0], d8[3][1], xw - 380.0, cap_h + 720.0, "8", "T10@150", side="L", h_paper=1.55)
    v_cp.bar_callout(xw + dw_t - c, cap_h + 1450.0, xw + dw_t + 300.0, cap_h + 1500.0, "9", "T12@150", side="R", h_paper=1.55)
    v_cp.bar_callout(d10[5][0], d10[5][1], xw + dw_t + 300.0, cap_h + 1050.0, "10", "T10@150", side="R", h_paper=1.55)
    v_cp.bar_callout(p11[2][0], p11[2][1], xw + dw_t + 300.0, cap_h + h_dw + 120.0, "11", "3-T12 TOP", side="R", h_paper=1.55)
    v_cp.bar_callout(p12[2][0], p12[2][1], xw + dw_t + 300.0, cap_h + h_dw - 260.0, "12", "3-T12 SUB", side="R", h_paper=1.55)
    v_cp.bar_callout(p13[-2][0], p13[-2][1], 0.5 * cap_w + 260.0, cap_h + 80.0, "13", "12-T12 TOP", side="R", h_paper=1.55)
    v_cp.bar_callout(p14[-1][0], p14[-1][1], 0.5 * cap_w + 260.0, -180.0, "14", "13-T12 BOT", side="R", h_paper=1.55)
    v_cp.bar_callout(725.0, 295.0, 0.5 * cap_w + 260.0, 260.0, "15", "2x2-T12 TAPER", side="R", h_paper=1.55)
    v_cp.bar_callout(550.0, 420.0, 0.5 * cap_w + 260.0, 520.0, "16", "6L-T12@150", side="R", h_paper=1.55)
    v_cp.view_title(0.0, -820.0, "DIRT WALL & ABUTMENT CAP R/F", "(SCALE 1:25)", title_h_paper=2.0)

    # =========================================================================
    # VIEW 3: ENLARGED `DETAIL AT 'Y'` (1:15) & `600x600 DETAILS OF MESH` (1:20) (Top-Right of Main)
    # =========================================================================
    v_dy = sheet.add_viewport(
        "Enlarged_Corbel_DetailY_And_Mesh_Details",
        origin_paper_mm=(492.0, 522.0),
        view_scale=15.0,
        crop_box_paper_mm=(436.0, 338.0, 558.0, 582.0),
    )
    # Enlarged Corbel Detail 'Y' (200 projection x 180 vert + 120 bevel = 300 deep; 300 dirt wall!)
    v_dy.poly([
        (0.0, 220.0), (300.0, 220.0), (300.0, -520.0), (0.0, -520.0),
        (0.0, -300.0), (-200.0, -180.0), (-200.0, 0.0), (0.0, 0.0),
    ], closed=True, layer="CONC_CUT")
    v_dy.zig_zag_break(-30.0, 220.0, 330.0, 220.0, amp_paper=0.9)
    v_dy.zig_zag_break(-30.0, -520.0, 330.0, -520.0, amp_paper=0.9)
    # True trapezoid loop `(17)` w/ 135-deg anchor tail + `2` corner dots `(18)` + `2` rows closed horizontal ties `(19)`!
    v_dy.rebar_poly([
        (250.0, -35.0), (-165.0, -35.0), (-165.0, -152.0), (250.0, -285.0), (250.0, -35.0), (180.0, -105.0),
    ], layer="REBAR_STIR")
    v_dy.rebar_dot(-148.0, -52.0, 12.0)  # 18 top tip
    v_dy.rebar_dot(-148.0, -138.0, 12.0)  # 18 bot tip
    v_dy.rebar_poly([(-165.0, -95.0), (250.0, -95.0)], layer="REBAR_STIR")  # 19 row 1
    v_dy.rebar_poly([(-165.0, -145.0), (250.0, -145.0)], layer="REBAR_STIR")  # 19 row 2
    v_dy.dim_h(-200.0, 0.0, 110.0, 0.0)
    v_dy.dim_v(-330.0, -180.0, 0.0, -200.0)
    v_dy.dim_v(-330.0, -300.0, -180.0, -200.0)
    v_dy.bar_callout(-165.0, -35.0, 380.0, 80.0, "17", "T12@100\nTRAP LOOP", side="R", h_paper=1.5)
    v_dy.bar_callout(-148.0, -52.0, 380.0, -110.0, "18", "2-T12 TIP", side="R", h_paper=1.5)
    v_dy.bar_callout(40.0, -145.0, 380.0, -290.0, "19", "2R T10@300", side="R", h_paper=1.5)
    v_dy.view_title(50.0, -680.0, "DETAIL AT 'Y' (CORBEL)", "(SCALE 1:15)", title_h_paper=1.95)

    # 600x600 DETAILS OF MESH (`21`: 8 DIA @ 75, 37.5 edge) below Detail 'Y' (dy = -2150)
    dy_ms = -2050.0
    v_dy.rect(-300.0, dy_ms, 600.0, 600.0, layer="CONC_FINE")
    v_dy.serpentine_mesh(-300.0, dy_ms, 600.0, 600.0, pitch=75.0, edge=37.5, two_way=True)
    v_dy.dim_h(-300.0, 300.0, dy_ms + 720.0, dy_ms + 600.0)
    v_dy.dim_h(-300.0, -262.5, dy_ms - 140.0, dy_ms, outboard_side="L")
    v_dy.dim_h(-262.5, -187.5, dy_ms - 140.0, dy_ms, outboard_side="R")
    v_dy.dim_v(-430.0, dy_ms, dy_ms + 600.0, -300.0)
    v_dy.oval_grid_bubble(0.0, dy_ms + 920.0, "L", rx_paper=3.2, ry_paper=2.4)
    v_dy.bar_callout(300.0, dy_ms + 300.0, 420.0, dy_ms + 300.0, "21", "8@75 MESH\n(2 LAYERS)", side="R", h_paper=1.5)
    v_dy.view_title(0.0, dy_ms - 360.0, "DETAILS OF MESH (600x600)", "(SCALE 1:15)", title_h_paper=1.95)

    # =========================================================================
    # VIEW 4: CAP REINF. PLAN + STEPPED T-T (w/ 10 CL JACK ARROWS) + SEC A-A (Bottom-Left, 1:100)
    # =========================================================================
    v_bt = sheet.add_viewport(
        "Cap_Reinf_Plan_Stepped_TT_And_Sec_AA",
        origin_paper_mm=(175.0, 265.0),
        view_scale=100.0,
        crop_box_paper_mm=(12.0, 46.0, 344.0, 334.0),
    )
    # 4A) Cap Reinf. Plan (y = 0)
    v_bt.rect(x0, -0.5 * cap_w, W_srv, cap_w, layer="CONC_CUT")
    v_bt.rect(x0 + W_srv + gap, -0.5 * cap_w, W_dsm, cap_w, layer="CONC_CUT")
    for wx, ws in ((x0, W_srv), (x0 + W_srv + gap, W_dsm)):
        v_bt.rebar_poly([(wx + c, 320.0), (wx + ws - c, 320.0)], dashed=True)  # 13 top
        v_bt.rebar_poly([(wx + c, -320.0), (wx + ws - c, -320.0)])  # 14 bot
        v_bt.rebar_poly([(wx + 0.5 * ws, -0.5 * cap_w + c), (wx + 0.5 * ws, 0.5 * cap_w - c)], layer="REBAR_STIR")  # 16
        v_bt.range_arrow((wx + c, 0.0), (wx + ws - c, 0.0), cross_pt=(wx + 0.5 * ws, 0.0))
    v_bt.text(0.0, 0.5 * cap_w + 420.0, "13 (TOP DASHED), 14 (BOT SOLID), 16 (6L STIRRUPS @ 150 c/c)", h_paper=1.6, layer="TEXT_STD", align="BC")
    v_bt.view_title(0.0, -0.5 * cap_w - 750.0, "REINF. PLAN OF ABUTMENT CAP", "(SCALE 1:100)", title_h_paper=1.95)

    # 4B) Stepped Elevation T-T w/ 10 Upward CL JACK Arrows (dy = -7500)
    dy_tt = -7500.0
    v_bt.rect(x0, dy_tt, W_srv, cap_h, layer="CONC_CUT")
    v_bt.rect(x0 + W_srv + gap, dy_tt + 1200.0, W_dsm, cap_h, layer="CONC_CUT")
    for px in ped_xs[:3]:
        v_bt.rect(px - 350.0, dy_tt + cap_h, 700.0, 240.0, layer="CONC_EDGE")
    for px in ped_xs[3:]:
        v_bt.rect(px - 350.0, dy_tt + 1200.0 + cap_h, 700.0, 240.0, layer="CONC_EDGE")
    # 10 upward CL JACK arrows along cap soffit!
    jk_xs = [x0 + 1100.0, x0 + 2500.0, x0 + 3800.0, x0 + 5200.0, x0 + 6500.0,
             x0 + W_srv + gap + 2200.0, x0 + W_srv + gap + 3650.0, x0 + W_srv + gap + 5050.0,
             x0 + W_srv + gap + 6500.0, x0 + W_srv + gap + 9050.0]
    for jx in jk_xs:
        yb_j = dy_tt if jx < x0 + W_srv else (dy_tt + 1200.0)
        v_bt.seg(jx, yb_j - 650.0, jx, yb_j, layer="DIM_ANNO")
        v_bt.filled_poly([(jx, yb_j), (jx - 110.0, yb_j - 240.0), (jx + 110.0, yb_j - 240.0)], layer="ANNO_FILL")
    v_bt.text(0.0, dy_tt - 950.0, "UPWARD ARROWS INDICATE 10 NOS C/L JACK LOCATIONS @ 700mm FROM C/L BEARING", h_paper=1.55, layer="TEXT_BOLD", align="TC")
    v_bt.view_title(0.0, dy_tt - 1650.0, "STEPPED ELEVATION T-T (CAP & JACKS)", "(SCALE 1:100)", title_h_paper=1.95)

    # 4C) Section A-A Cap Longitudinal R/F (dy = -14800)
    dy_aa = -14800.0
    for wx, ws, y_off in ((x0, W_srv, 0.0), (x0 + W_srv + gap, W_dsm, 1200.0)):
        v_bt.rect(wx, dy_aa + y_off, ws, cap_h, layer="CONC_CUT")
        v_bt.rebar_poly([(wx + c, dy_aa + y_off + 150.0), (wx + c, dy_aa + y_off + cap_h - c), (wx + ws - c, dy_aa + y_off + cap_h - c), (wx + ws - c, dy_aa + y_off + 150.0)])
        v_bt.rebar_poly([(wx + c + 25.0, dy_aa + y_off + cap_h - 150.0), (wx + c + 25.0, dy_aa + y_off + c), (wx + ws - c - 25.0, dy_aa + y_off + c), (wx + ws - c - 25.0, dy_aa + y_off + cap_h - 150.0)])
        v_bt.rebar_poly([(wx + 0.5 * ws, dy_aa + y_off + c), (wx + 0.5 * ws, dy_aa + y_off + cap_h - c)], layer="REBAR_STIR")
    v_bt.view_title(0.0, dy_aa - 850.0, "SECTION A-A (CAP LONGITUDINAL R/F)", "(SCALE 1:100)", title_h_paper=1.95)

    # =========================================================================
    # VIEW 5: ENLARGED `700x700` PEDESTAL SECTION E-E & PLAN (Bottom-Center, 1:15!)
    # =========================================================================
    v_pd = sheet.add_viewport(
        "Enlarged_Pedestal_Section_EE_And_Plan_1to15",
        origin_paper_mm=(450.0, 245.0),
        view_scale=15.0,
        crop_box_paper_mm=(348.0, 46.0, 558.0, 334.0),
    )
    # 5A) Section E-E (700 wide x H=240, 2 mesh layers @ 20 & 100mm from top, full visible cross-wire dots per K-300B!)
    v_pd.rect(-550.0, -320.0, 1100.0, 320.0, layer="CONC_EDGE")
    v_pd.rect(-350.0, 0.0, 700.0, 240.0, layer="CONC_CUT")
    v_pd.rebar_poly([(-305.0, -260.0), (-305.0, 195.0), (305.0, 195.0), (305.0, -260.0)])  # 20 inv-U
    v_pd.rebar_poly([(-305.0, 95.0), (305.0, 95.0)], layer="REBAR_STIR")  # 21a tie
    for ym in (220.0, 140.0):
        v_pd.rebar_poly([(-300.0, ym), (300.0, ym)], layer="REBAR_STIR")
        v_pd.rebar_dot_row(-262.5, ym - 12.0, 262.5, ym - 12.0, 8, 8.0)  # FULL visible cross-wire dots!
    v_pd.dim_h(-350.0, 350.0, 360.0, 240.0)
    v_pd.dim_v(-460.0, 0.0, 240.0, -350.0, suffix=" (H=VARIES)")
    v_pd.dim_v(460.0, 220.0, 240.0, 300.0)
    v_pd.dim_v(460.0, 140.0, 220.0, 300.0)
    v_pd.bar_callout(-305.0, 195.0, -420.0, 420.0, "20", "T12@75 PED U", side="L", h_paper=1.55)
    v_pd.bar_callout(305.0, 95.0, 520.0, 60.0, "21a", "T10@125\nCLOSED TIE", side="R", h_paper=1.55)
    v_pd.view_title(0.0, -480.0, "SECTION E-E (PEDESTAL 700x700)", "(SCALE 1:15)", title_h_paper=1.95)

    # 5B) Pedestal Plan below Section E-E (dy = -1650)
    dy_pp = -1750.0
    v_pd.rect(-350.0, dy_pp - 350.0, 700.0, 700.0, layer="CONC_CUT")
    v_pd.circle(0.0, dy_pp, 220.0, layer="BEARING_STEEL")
    v_pd.rebar_poly([(-305.0, dy_pp - 120.0), (305.0, dy_pp - 120.0)])
    v_pd.rebar_poly([(120.0, dy_pp - 305.0), (120.0, dy_pp + 305.0)])
    v_pd.range_arrow((-140.0, dy_pp - 305.0), (-140.0, dy_pp + 305.0), cross_pt=(-140.0, dy_pp - 120.0))
    v_pd.range_arrow((-305.0, dy_pp + 140.0), (305.0, dy_pp + 140.0), cross_pt=(120.0, dy_pp + 140.0))
    v_pd.dim_h(-350.0, 350.0, dy_pp + 470.0, dy_pp + 350.0)
    v_pd.dim_v(-470.0, dy_pp - 350.0, dy_pp + 350.0, -350.0)
    v_pd.section_cut_arrow(-440.0, dy_pp, "E", dir_dx=0.0, dir_dy=1.0, tail_len_paper=2.8, scale_mult=0.7)
    v_pd.section_cut_arrow(440.0, dy_pp, "E", dir_dx=0.0, dir_dy=1.0, tail_len_paper=2.8, scale_mult=0.7)
    v_pd.view_title(0.0, dy_pp - 580.0, "PLAN OF PEDESTAL", "(SCALE 1:15)", title_h_paper=1.95)

    # =========================================================================
    # VIEW 6: DEDICATED 16-MARK CAP, DIRT WALL, CORBEL 'Y' & PEDESTAL BBS (Right Tower)
    # =========================================================================
    bbs_10 = [
        {"mark": "7",   "dia": 16, "loc": "DIRT REAR @150", "nos": 132, "shape": "c_bar_vert",            "dims": "160+2890+235",       "cut_len_mm": 3285},
        {"mark": "8",   "dia": 10, "loc": "DIRT HORIZ EF",  "nos": 34,  "shape": "u_down",                "dims": "1500+10900+1500",    "cut_len_mm": 13900},
        {"mark": "9",   "dia": 12, "loc": "DIRT FRNT @150", "nos": 132, "shape": "c_bar_vert_left",       "dims": "160+2890+220",       "cut_len_mm": 3270},
        {"mark": "10",  "dia": 10, "loc": "DIRT HORIZ OF",  "nos": 34,  "shape": "u_up",                  "dims": "1500+10900+1500",    "cut_len_mm": 13900},
        {"mark": "11",  "dia": 12, "loc": "DIRT TOP 3 NOS", "nos": 6,   "shape": "straight",              "dims": "10900",              "cut_len_mm": 10900},
        {"mark": "12",  "dia": 12, "loc": "DIRT SUB 3 NOS", "nos": 6,   "shape": "straight",              "dims": "10900",              "cut_len_mm": 10900},
        {"mark": "13",  "dia": 12, "loc": "CAP TOP 12 NOS", "nos": 24,  "shape": "u_down",                "dims": "350+10900+350",      "cut_len_mm": 11600},
        {"mark": "14",  "dia": 12, "loc": "CAP BOT 13 NOS", "nos": 26,  "shape": "u_up",                  "dims": "350+10900+350",      "cut_len_mm": 11600},
        {"mark": "15",  "dia": 12, "loc": "CAP TAPER 2x2",  "nos": 8,   "shape": "straight",              "dims": "10900",              "cut_len_mm": 10900},
        {"mark": "16",  "dia": 12, "loc": "6L CAP @150",    "nos": 134, "shape": "stirrup_6leg_taper",    "dims": "1550/1100 x 500 (6L)","cut_len_mm": 7280},
        {"mark": "17",  "dia": 12, "loc": "CORBEL @100",    "nos": 198, "shape": "corbel_trapezoid_loop", "dims": "415x250 TRAP+135D",  "cut_len_mm": 1520},
        {"mark": "18",  "dia": 12, "loc": "CORBEL TIP 2N",  "nos": 4,   "shape": "straight",              "dims": "10900",              "cut_len_mm": 10900},
        {"mark": "19",  "dia": 10, "loc": "CORB TIE 2R@300","nos": 132, "shape": "closed_stirrup_135",    "dims": "415x140",            "cut_len_mm": 1240},
        {"mark": "20",  "dia": 12, "loc": "PED U-BAR @75",  "nos": 126, "shape": "u_down",                "dims": "455+610+455",        "cut_len_mm": 1520},
        {"mark": "21",  "dia": 8,  "loc": "PED MESH 2-LYR", "nos": 14,  "shape": "serpentine_mesh",       "dims": "600x600 @ 75",       "cut_len_mm": 10250},
        {"mark": "21a", "dia": 10, "loc": "PED TIE @125",   "nos": 14,  "shape": "closed_stirrup_135",    "dims": "610x610",            "cut_len_mm": 2580},
    ]

    yb_bbs, _ = sheet.draw_vector_bbs_table(
        564.0,
        575.0,
        bbs_10,
        title="SCHEDULE OF ABUTMENT CAP, DIRT WALL & PEDESTAL (SH-2)",
        width_mm=263.0,
        row_h_mm=7.5,
        register_view_id="BBS_Schedule_Wall_Abutment_SH10",
    )
    sheet.draw_notes_block(
        564.0,
        yb_bbs - 7.5,
        [
            "CONCRETE GRADE: ABUTMENT CAP & DIRT WALL = M35, PEDESTALS = M40 (NON-SHRINK); REBAR = Fe-500; COVER = 50mm.",
            "6-LEG TAPERED CAP STIRRUP (16) COMPRISES 1 OUTER 6-SIDED HEXAGONAL LOOP + 2 INNER CLOSED 135-DEG STIRRUPS.",
            "DIRT WALL HORIZONTAL BARS (8, 10) ANCHOR 1500mm INTO RETURN WALLS; BAR (12) SITS DIRECTLY BELOW TOP BAR (11).",
            "CORBEL DETAIL 'Y' HAS 12mm TRAPEZOIDAL LOOPS (17) @ 100 c/c, 2 CORNER BARS (18) & 2 ROWS OF TIES (19).",
            "PEDESTAL HEIGHT H VARIES AS PER FRL & CROSSFALL; PROVIDE 2 LAYERS OF 8mm @ 75 SERPENTINE MESH (21) AT 20/100mm.",
            "FOR WALL ABUTMENT SHAFT, RETURN WALL & 45-DEG CORNER REINFORCEMENT (MARKS 1..6, 22..30), REFER TO SHEET 09.",
        ],
        max_chars=74,
        line_step_mm=3.55,
        h_txt=1.72,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-STL-ABT-10"
    tb["sheet_title"] = "WALL ABUTMENT REINFORCEMENT DETAILS (SHEET 2 OF 2)\nCAP (6-LEG STIRRUP), DIRT WALL, CORBEL 'Y' & PEDESTAL"
    sheet.draw_consultant_frame_and_titleblock(tb)
    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def build_steel_composite_sh08(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized Wall Abutment 30-Bar Reinforcement Sheet (Dedicated SH-09 Shaft/Return OR SH-10 Cap/DirtWall/Corbel/Pedestal)."""
    P = _deep_merge(STEEL_COMPOSITE_DEFAULT_PARAMS, params)
    variant = str(P.get("sheet_variant", "shaft_and_return_wall")).lower()
    is_sh10 = "cap" in variant or "corbel" in variant
    if not stem:
        stem = ("10_Steel_Composite_SH10_Abutment_Cap_DirtWall_CorbelY_Pedestal_30Bar_Reinf_BBS" if is_sh10
                else "09_Steel_Composite_SH09_Wall_Abutment_Shaft_ReturnWall_45DegCorner_30Bar_Reinf_BBS")
    if is_sh10:
        return _build_sh10_cap_corbel_pedestal(P, out_dir=out_dir, stem=stem, dpi=dpi)
    return _build_sh09_shaft_and_return(P, out_dir=out_dir, stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized Wall Abutment 30-Bar Reinforcement (SH-09 Shaft/Return or SH-10 Cap/Corbel)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--variant", default="shaft_and_return_wall", choices=["shaft_and_return_wall", "cap_dirtwall_corbel_pedestal"])
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    if "sheet_variant" not in ov:
        ov["sheet_variant"] = args.variant
    print(json.dumps(build_steel_composite_sh08(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
