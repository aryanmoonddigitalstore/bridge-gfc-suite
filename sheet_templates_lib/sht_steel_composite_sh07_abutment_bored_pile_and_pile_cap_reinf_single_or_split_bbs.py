# -*- coding: utf-8 -*-
"""Standardized Sheet Template: Abutment / Pier Bored Pile & Pile Cap Reinforcement — Single or Split 50mm Gap (`K-293` / `K-299` / `K-300`).

Filename Purpose (Self-Descriptive):
  `sht_steel_composite_sh07_abutment_bored_pile_and_pile_cap_reinf_single_or_split_bbs.py`
  - Bridge Type : Girder Bridge on `1200mm DIA @ 3D=3600` Bored Cast-in-Situ Pile Foundations
  - Sheet Role  : Shared parametric engine for 4 sheets (Abutment SH-07/SH-08 & Pier SH-11/SH-14):
      * Abutment `split_50mm_gap=False` -> Sheet 07 (`PG1` Single-Width `8700x12300`, `3x4=12` Piles — USA1 & USA2)
      * Abutment `split_50mm_gap=True`  -> Sheet 08 (`PG3` Split-Width `8700x(9000+50+11000)`, `3x6=18` Piles — DSA1 & DSA2)
      * Pier `split_50mm_gap=False`     -> Sheet 11 (`PG2` Single-Width `5100x12300`, `2x4=8` Piles — USP1 & USP2)
      * Pier `split_50mm_gap=True`      -> Sheet 14 (`PG4` Split-Width `5100x(9000+50+11000)`, `2x6=12` Piles — DSP1)
  - v2.6 Upgrades (`K-299` + `K-300`):
      * Unswapped bar marks: `(1)` Bot L-L, `(2/2A/2B)` Bot T-T, `(3)` Top L-L, `(4/4A/4B)` Top T-T, `(5/5A/5B)` 4-face Binders.
      * Zero split-cap BBS averaging: separate `2A/2B`, `4A/4B`, `5A/5B` marks for `9000` vs `11000` caps w/ 100% bidirectional parity!
      * Exact `3D=3600` asymmetric split T-T pile grid (`750|3600|3600|1050 | 50 GAP | 2500|3600|3600|1300`).
      * Added missing `PLAN AT TOP OF PILE CAP` (strictly gated abutment U-returns/chamfers vs pier stadium cutwaters) + `LEGEND:-`.
      * Dedicated `1:25` `SECTION C-C` w/ ALL `24` visible dots (`K-300B`), `300 LAP` arc dim, `c_bar_vert` top+bot inward hooks `(6)`, `circular_ring_lap` `(7)`/`(8)`.
      * Enforced `K-300A` SP:34 `|<---o--->|` range-arrows for line-drawn plan bars, `K-300B` full visible tangential dots in Sec A-A & B-B, ZERO concrete hatching in rebar views!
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


def _draw_broken_pcc_between_piles(vp: Any, x_left: float, x_right: float, y_pcc_bot: float, pcc_h: float, pile_xs: list[float], dp: float) -> None:
    """Draws 100mm PCC levelling course broken cleanly around every bored pile shaft (zero PCC inside pile shafts)."""
    xs_sorted = sorted(pile_xs)
    cur = x_left
    for px in xs_sorted:
        p_l = px - 0.5 * dp
        p_r = px + 0.5 * dp
        if p_l > cur + 10.0:
            vp.sand_stipple_rect(cur, y_pcc_bot, p_l - cur, pcc_h)
        cur = max(cur, p_r)
    if x_right > cur + 10.0:
        vp.sand_stipple_rect(cur, y_pcc_bot, x_right - cur, pcc_h)


def _stadium_pts_h(x_left: float, x_right: float, cy: float, r: float, *, n_arc: int = 24) -> list[tuple[float, float]]:
    """Horizontal stadium polygon spanning `[x_left, x_right]` with semicircular ends of radius `r`."""
    xc_l = x_left + r
    xc_r = x_right - r
    pts: list[tuple[float, float]] = []
    for k in range(n_arc + 1):
        ang = math.radians(-90.0 + 180.0 * k / n_arc)
        pts.append((xc_r + r * math.cos(ang), cy + r * math.sin(ang)))
    for k in range(n_arc + 1):
        ang = math.radians(90.0 + 180.0 * k / n_arc)
        pts.append((xc_l + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def _stadium_pts_v(cx: float, y_bot: float, y_top: float, r: float, *, n_arc: int = 24) -> list[tuple[float, float]]:
    """Vertical stadium polygon spanning `[y_bot, y_top]` with semicircular ends of radius `r`."""
    yc_b = y_bot + r
    yc_t = y_top - r
    pts: list[tuple[float, float]] = []
    for k in range(n_arc + 1):
        ang = math.radians(180.0 * k / n_arc)
        pts.append((cx + r * math.cos(ang), yc_t + r * math.sin(ang)))
    for k in range(n_arc + 1):
        ang = math.radians(180.0 + 180.0 * k / n_arc)
        pts.append((cx + r * math.cos(ang), yc_b + r * math.sin(ang)))
    return pts


def _half_stadium_pts_v(cx: float, y_bot: float, y_top: float, r: float, *, round_end: str = "B", n_arc: int = 24) -> list[tuple[float, float]]:
    """Vertical D-shaped half-stadium (round semicircular cutwater on outer end, flat square face at 50mm exp. joint)."""
    pts: list[tuple[float, float]] = []
    if round_end.upper() == "B":
        yc_b = y_bot + r
        pts.append((cx - r, y_top))
        pts.append((cx + r, y_top))
        for k in range(n_arc + 1):
            ang = math.radians(0.0 - 180.0 * k / n_arc)
            pts.append((cx + r * math.cos(ang), yc_b + r * math.sin(ang)))
    else:
        yc_t = y_top - r
        pts.append((cx + r, y_bot))
        pts.append((cx - r, y_bot))
        for k in range(n_arc + 1):
            ang = math.radians(180.0 - 180.0 * k / n_arc)
            pts.append((cx + r * math.cos(ang), yc_t + r * math.sin(ang)))
    return pts


def build_abutment_pile_and_cap_reinf(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "",
    dpi: int = 350,
    is_pier: bool = False,
) -> dict[str, Any]:
    """Shared engine for Single-Width & Split-`50mm`-Gap Abutment (`3x4`/`3x6`) or Pier (`2x4`/`2x6`) Bored Pile & Pile Cap Reinf."""
    P = _deep_merge(STEEL_COMPOSITE_DEFAULT_PARAMS, params)
    split = bool(P.get("split_50mm_gap", False))
    dp, sp, ed, hc = float(P["pile_dia_mm"]), float(P["pile_pitch_mm"]), float(P["pile_edge_mm"]), float(P["pile_cap_h_mm"])
    c_cap, c_pl = 75.0, 75.0
    pcc_h = 100.0
    n_rows_l = 2 if is_pier else 3
    cap_l = (n_rows_l - 1) * sp + 2.0 * ed  # 8700 (Abut) or 5100 (Pier)
    W_srv, W_dsm, gap = float(P["W_ds_srv_mm"]), float(P["W_ds_main_mm"]), float(P["split_gap_mm"])
    cap_w_single = 12300.0
    cap_w_tot = (W_srv + gap + W_dsm) if split else cap_w_single
    n_piles = n_rows_l * (6 if split else 4)
    pg_code = ("PG4" if split else "PG2") if is_pier else ("PG3" if split else "PG1")
    loc_tag = ("(DSP1)" if split else "(USP1 & USP2)") if is_pier else ("(DSA1 & DSA2)" if split else "(USA1 & USA2)")
    role_lbl = "PIER" if is_pier else "ABUTMENT"

    rl_top = float(P["pile_cap_top_pier_m" if is_pier else "pile_cap_top_abut_m"])
    rl_bot = rl_top - hc / 1000.0
    rl_fnd = float(P["founding_pier_m" if is_pier else "founding_abut_m"])
    L_pile_mm = round((rl_bot - rl_fnd) * 1000.0)

    # Exact 3D=3600 T-T pile offsets relative to cap_w_tot center (0.0)
    if split:
        x_s0_rel = -0.5 * cap_w_tot
        # Left 9000 cap: 750 | 3600 | 3600 | 1050 (= 9000) | 50 GAP | Right 11000 cap: 2500 | 3600 | 3600 | 1300 (= 11000)
        tt_rel = [
            x_s0_rel + 750.0,
            x_s0_rel + 750.0 + sp,
            x_s0_rel + 750.0 + 2.0 * sp,
            x_s0_rel + W_srv + gap + 2500.0,
            x_s0_rel + W_srv + gap + 2500.0 + sp,
            x_s0_rel + W_srv + gap + 2500.0 + 2.0 * sp,
        ]
    else:
        tt_rel = [-1.5 * sp + j * sp for j in range(4)]  # 750 | 3600 | 3600 | 3600 | 750 (= 12300)

    l_xs = [-0.5 * (n_rows_l - 1) * sp + i * sp for i in range(n_rows_l)]

    if not stem:
        if is_pier:
            stem = ("14_Steel_Composite_SH14_Pier_Pile_And_PileCap_Reinf_Split50mmGap_PG4_BBS" if split
                    else "11_Steel_Composite_SH11_Pier_Pile_And_PileCap_Reinf_SingleWidth_PG2_BBS")
        else:
            stem = ("08_Steel_Composite_SH08_Abutment_Pile_And_PileCap_Reinf_Split50mmGap_PG3_BBS" if split
                    else "07_Steel_Composite_SH07_Abutment_Pile_And_PileCap_Reinf_SingleWidth_PG1_BBS")

    sheet = ConsultantSheet(sheet_id=f"STEEL_COMP_{pg_code}_PILE_CAP_RF", paper="A1", base_scale=75.0)

    # =========================================================================
    # VIEW 1: ELEVATION ALONG L-L & ELEVATION ALONG T-T (Top-Left, Standard 1:100 / 1:75)
    # =========================================================================
    sc_el = 100.0 if split else 75.0
    v_ll = sheet.add_viewport(
        "Elevation_Along_LL_And_TT_PileCap",
        origin_paper_mm=(64.0 if split else 78.0, 488.0),
        view_scale=sc_el,
        crop_box_paper_mm=(12.0, 382.0, 366.0, 582.0),
    )
    # --- 1A) L-L Elevation (ox = 0) ---
    v_ll.rect(-0.5 * cap_l, -hc, cap_l, hc, layer="CONC_CUT")
    _draw_broken_pcc_between_piles(v_ll, -0.5 * cap_l - 150.0, 0.5 * cap_l + 150.0, -hc - pcc_h, pcc_h, l_xs, dp)
    v_ll.rect(-600.0, 0.0, 1200.0, 1500.0, layer="CONC_EDGE")
    v_ll.zig_zag_break(-750.0, 1500.0, 750.0, 1500.0, amp_paper=1.1)
    v_ll.centerline(0.0, -hc - 3200.0, 0.0, 1950.0)
    v_ll.oval_grid_bubble(0.0, 2250.0, "L", rx_paper=3.6, ry_paper=2.8)
    for px in l_xs:
        v_ll.rect(px - 0.5 * dp, -hc - 2800.0, dp, 2800.0, layer="CONC_EDGE")
        # 50mm dashed pile head embedment inside pile cap
        v_ll.poly([(px - 0.5 * dp, -hc), (px - 0.5 * dp, -hc + 50.0), (px + 0.5 * dp, -hc + 50.0), (px + 0.5 * dp, -hc)], closed=False, layer="CONC_HIDDEN")
        v_ll.pile_wave_break(px, -hc - 1550.0, dp)
        v_ll.centerline(px, -hc - 2950.0, px, -hc + 350.0)
    # L-L Dimensions
    y_dl1 = 420.0
    v_ll.dim_h(-0.5 * cap_l, l_xs[0], y_dl1, 0.0)
    for idx in range(len(l_xs) - 1):
        v_ll.dim_h(l_xs[idx], l_xs[idx + 1], y_dl1, 0.0)
    v_ll.dim_h(l_xs[-1], 0.5 * cap_l, y_dl1, 0.0)
    v_ll.dim_h(-0.5 * cap_l, 0.5 * cap_l, 960.0, 0.0)
    v_ll.dim_v(-0.5 * cap_l - 480.0, -hc, 0.0, -0.5 * cap_l)
    v_ll.dim_v(0.5 * cap_l + 360.0, -hc - pcc_h, -hc, 0.5 * cap_l + 150.0)
    v_ll.text(0.0, -hc - 3080.0, f"FOUNDING LVL. {rl_fnd:.3f}m", h_paper=1.7, layer="TEXT_STD", align="TC")
    v_ll.view_title(0.0, -hc - 3650.0, "ELEVATION ALONG L-L AXIS", f"(SCALE 1:{int(round(sc_el))})", title_h_paper=2.25)

    # --- 1B) T-T Elevation (ox_tt right of L-L) ---
    ox_tt = 0.5 * cap_l + 0.5 * cap_w_tot + (3200.0 if split else 2700.0)
    x_t0 = ox_tt - 0.5 * cap_w_tot
    p_tt = [ox_tt + rx for rx in tt_rel]
    if split:
        # Left 9000 Service Cap & Right 11000 Main Cap
        v_ll.rect(x_t0, -hc, W_srv, hc, layer="CONC_CUT")
        v_ll.rect(x_t0 + W_srv + gap, -hc, W_dsm, hc, layer="CONC_CUT")
        _draw_broken_pcc_between_piles(v_ll, x_t0 - 150.0, x_t0 + W_srv + 150.0, -hc - pcc_h, pcc_h, p_tt[:3], dp)
        _draw_broken_pcc_between_piles(v_ll, x_t0 + W_srv + gap - 150.0, x_t0 + cap_w_tot + 150.0, -hc - pcc_h, pcc_h, p_tt[3:], dp)
        # Flush 0mm inner faces at 50mm expansion joint!
        if is_pier:
            # Pier: 500 overhang + 8500 SRV | 50 GAP | 10775 MAIN + 225 overhang
            v_ll.rect(x_t0 + 500.0, 0.0, 8500.0, 1500.0, layer="CONC_EDGE")
            v_ll.rect(x_t0 + W_srv + gap, 0.0, 10775.0, 1500.0, layer="CONC_EDGE")
            for ksh in (1, 2, 3):
                off_c = 600.0 * (1.0 - math.cos(math.radians(22.5 * ksh)))
                v_ll.seg(x_t0 + 500.0 + off_c, 0.0, x_t0 + 500.0 + off_c, 1500.0, layer="CONC_FINE")
                v_ll.seg(x_t0 + W_srv + gap + 10775.0 - off_c, 0.0, x_t0 + W_srv + gap + 10775.0 - off_c, 1500.0, layer="CONC_FINE")
        else:
            # Abutment: flush 0mm at 50mm gap on BOTH shafts
            v_ll.rect(x_t0, 0.0, W_srv, 1500.0, layer="CONC_EDGE")
            v_ll.rect(x_t0 + W_srv + gap, 0.0, W_dsm, 1500.0, layer="CONC_EDGE")
        v_ll.zig_zag_break(x_t0 - 150.0, 1500.0, x_t0 + cap_w_tot + 150.0, 1500.0, amp_paper=1.1)
        # 50mm gap callout cleanly above overall 20050 dim!
        v_ll.leader(x_t0 + W_srv + 0.5 * gap, 600.0, x_t0 + W_srv + 0.5 * gap, 3750.0, "50mm EXP. GAP", side="R", h_paper=1.65)
        # Exact T-T sub-chain dimensions
        y_dt1 = -hc - 460.0
        # Bottom pile-pitch chain clear of pile wave breaks: place ABOVE cap (`y = 1850 / 2450`)!
        v_ll.dim_h(x_t0, p_tt[0], 1850.0, 0.0, outboard_side="L")
        v_ll.dim_h(p_tt[0], p_tt[1], 1850.0, 0.0)
        v_ll.dim_h(p_tt[1], p_tt[2], 1850.0, 0.0)
        v_ll.dim_h(p_tt[2], p_tt[3], 1850.0, 0.0)
        v_ll.dim_h(p_tt[3], p_tt[4], 1850.0, 0.0)
        v_ll.dim_h(p_tt[4], p_tt[5], 1850.0, 0.0)
        v_ll.dim_h(p_tt[5], x_t0 + cap_w_tot, 1850.0, 0.0, outboard_side="R")
        v_ll.dim_h(x_t0, x_t0 + W_srv, 2550.0, 0.0)
        v_ll.dim_h(x_t0 + W_srv + gap, x_t0 + cap_w_tot, 2550.0, 0.0)
        v_ll.dim_h(x_t0, x_t0 + cap_w_tot, 3150.0, 0.0)
    else:
        v_ll.rect(x_t0, -hc, cap_w_tot, hc, layer="CONC_CUT")
        _draw_broken_pcc_between_piles(v_ll, x_t0 - 150.0, x_t0 + cap_w_tot + 150.0, -hc - pcc_h, pcc_h, p_tt, dp)
        if is_pier:
            # 500 | 10550 | 1250 asymmetric pier shaft
            x_p0 = x_t0 + 500.0
            v_ll.rect(x_p0, 0.0, 10550.0, 1500.0, layer="CONC_EDGE")
            for ksh in (1, 2, 3):
                off_c = 600.0 * (1.0 - math.cos(math.radians(22.5 * ksh)))
                v_ll.seg(x_p0 + off_c, 0.0, x_p0 + off_c, 1500.0, layer="CONC_FINE")
                v_ll.seg(x_p0 + 10550.0 - off_c, 0.0, x_p0 + 10550.0 - off_c, 1500.0, layer="CONC_FINE")
            v_ll.seg(x_p0 + 600.0, 0.0, x_p0 + 600.0, 1500.0, layer="CONC_FINE")
            v_ll.seg(x_p0 + 9950.0, 0.0, x_p0 + 9950.0, 1500.0, layer="CONC_FINE")
        else:
            # 11850 shaft + 450 asymmetric right offset
            v_ll.rect(x_t0, 0.0, 11850.0, 1500.0, layer="CONC_EDGE")
        v_ll.zig_zag_break(x_t0 - 150.0, 1500.0, x_t0 + cap_w_tot + 150.0, 1500.0, amp_paper=1.1)
        v_ll.dim_h(x_t0, p_tt[0], 1850.0, 0.0, outboard_side="L")
        for idx in range(len(p_tt) - 1):
            v_ll.dim_h(p_tt[idx], p_tt[idx + 1], 1850.0, 0.0)
        v_ll.dim_h(p_tt[-1], x_t0 + cap_w_tot, 1850.0, 0.0, outboard_side="R")
        v_ll.dim_h(x_t0, x_t0 + cap_w_tot, 2500.0, 0.0)

    for px in p_tt:
        v_ll.rect(px - 0.5 * dp, -hc - 2800.0, dp, 2800.0, layer="CONC_EDGE")
        v_ll.poly([(px - 0.5 * dp, -hc), (px - 0.5 * dp, -hc + 50.0), (px + 0.5 * dp, -hc + 50.0), (px + 0.5 * dp, -hc)], closed=False, layer="CONC_HIDDEN")
        v_ll.pile_wave_break(px, -hc - 1550.0, dp)
        v_ll.centerline(px, -hc - 2950.0, px, -hc + 350.0)

    # 3 Datum Level Flags on right of T-T elevation
    xf_rl = x_t0 + cap_w_tot + (850.0 if split else 650.0)
    v_ll.level_flag(x_t0 + cap_w_tot, xf_rl, 0.0, f"TOP OF CAP", f"RL {rl_top:.3f}", h_paper=1.7)
    v_ll.level_flag(x_t0 + cap_w_tot, xf_rl, -hc, f"BOT OF CAP", f"RL {rl_bot:.3f}", h_paper=1.7)
    v_ll.level_flag(p_tt[-1] + 0.5 * dp, xf_rl, -hc - 2800.0, f"FOUNDING LVL", f"RL {rl_fnd:.3f}", h_paper=1.7)
    v_ll.view_title(ox_tt, -hc - 3650.0, f"ELEVATION ALONG T-T AXIS {loc_tag}", f"(SCALE 1:{int(round(sc_el))})", title_h_paper=2.25)

    # =========================================================================
    # VIEW 2A: 1200mm DIA BORED PILE VERTICAL R/F (`6`, `7`, `8`) (Top-Center, 1:50)
    # =========================================================================
    v_pl_rf = sheet.add_viewport(
        "RF_Details_Of_1200Dia_Bored_Pile",
        origin_paper_mm=(396.0, 520.0),
        view_scale=50.0,
        crop_box_paper_mm=(368.0, 382.0, 468.0, 582.0),
    )
    v_pl_rf.rect(-1050.0, -hc, 2100.0, hc, layer="CONC_CUT")
    v_pl_rf.rect(-0.5 * dp, -hc - 4400.0, dp, 4400.0, layer="CONC_CUT")
    v_pl_rf.poly([(-0.5 * dp, -hc), (-0.5 * dp, -hc + 50.0), (0.5 * dp, -hc + 50.0), (0.5 * dp, -hc)], closed=False, layer="CONC_HIDDEN")
    _draw_broken_pcc_between_piles(v_pl_rf, -1050.0, 1050.0, -hc - pcc_h, pcc_h, [0.0], dp)
    v_pl_rf.pile_wave_break(0.0, -hc - 2600.0, dp)
    # Main vertical bars `6` (`c_bar_vert`: top AND bottom inward 90-deg hooks strictly inside concrete!)
    x_m6 = 0.5 * dp - c_pl
    v_pl_rf.rebar_poly([(-x_m6 + 260.0, -hc + 1000.0), (-x_m6, -hc + 1000.0), (-x_m6, -hc - 4325.0), (-x_m6 + 260.0, -hc - 4325.0)])
    v_pl_rf.rebar_poly([(x_m6 - 260.0, -hc + 1000.0), (x_m6, -hc + 1000.0), (x_m6, -hc - 4325.0), (x_m6 - 260.0, -hc - 4325.0)])
    # Representative rings `7` (end zones: 1000 in cap + 1000 below soffit + 1000 at toe @ 100 c/c) & `8` (mid @ 150 c/c)
    for yr in (-hc + 500.0, -hc - 500.0, -hc - 3850.0):
        v_pl_rf.rebar_poly([(-x_m6, yr), (x_m6, yr)], layer="REBAR_STIR")
    v_pl_rf.rebar_poly([(-x_m6, -hc - 1800.0), (x_m6, -hc - 1800.0)], layer="REBAR_STIR")
    # K-300A SP:34 range arrows for rings `7` & `8`
    v_pl_rf.range_arrow(
        (0.0, -hc - 1000.0), (0.0, -hc + 950.0),
        cross_pt=(0.0, -hc - 500.0),
        mark="7", desc="T10@100\nEND RINGS",
        elbow_pt=(0.5 * dp + 380.0, -hc - 450.0), side="R", h_paper=1.6,
    )
    v_pl_rf.range_arrow(
        (0.0, -hc - 3350.0), (0.0, -hc - 1050.0),
        cross_pt=(0.0, -hc - 1800.0),
        mark="8", desc="T10@150\nMID RINGS",
        elbow_pt=(0.5 * dp + 380.0, -hc - 1850.0), side="R", h_paper=1.6,
    )
    v_pl_rf.range_arrow((0.0, -hc - 4300.0), (0.0, -hc - 3400.0), cross_pt=(0.0, -hc - 3850.0))
    v_pl_rf.bar_callout(x_m6, -hc - 3100.0, 0.5 * dp + 380.0, -hc - 3150.0, "6", "24-T25\nPILE MAIN", side="R", h_paper=1.6)
    # 1000 projection dim moved cleanly to RIGHT (`+0.5*dp + 280`)
    v_pl_rf.dim_v(0.5 * dp + 280.0, -hc, -hc + 1000.0, x_m6)
    v_pl_rf.dim_h(-0.5 * dp, 0.5 * dp, -hc - 4720.0, -hc - 4400.0)
    v_pl_rf.text(-0.5 * dp - 180.0, -hc - 3850.0, "1000", h_paper=1.55, layer="TEXT_STD", align="MR")
    v_pl_rf.section_cut_arrow(-0.5 * dp - 250.0, -hc - 2150.0, "C", dir_dx=0.0, dir_dy=-1.0, tail_len_paper=3.2, scale_mult=0.72)
    v_pl_rf.section_cut_arrow(0.5 * dp + 250.0, -hc - 2150.0, "C", dir_dx=0.0, dir_dy=-1.0, tail_len_paper=3.2, scale_mult=0.72)
    v_pl_rf.view_title(350.0, -hc - 5350.0, "1.2m DIA BORED PILE R/F", "(SCALE 1:50)", title_h_paper=2.1)

    # =========================================================================
    # VIEW 2B: ENLARGED PILE SECTION C-C (`1:25`, ALL 24 FULL VISIBLE DOTS!)
    # =========================================================================
    v_cc = sheet.add_viewport(
        "Pile_Section_CC_1to25",
        origin_paper_mm=(502.0, 488.0),
        view_scale=25.0,
        crop_box_paper_mm=(470.0, 382.0, 558.0, 582.0),
    )
    r_p = 0.5 * dp
    r_ring = r_p - c_pl
    v_cc.circle(0.0, 0.0, r_p, layer="CONC_CUT")
    v_cc.circle(0.0, 0.0, r_ring, layer="REBAR_STIR")
    # 300mm lap overlap arc indicator on ring
    v_cc.arc_poly(0.0, 0.0, r_ring - 16.0, 55.0, 92.0, n=12, layer="REBAR_STIR")
    # ALL 24 visible dots (`range(24)`, strictly tangential inside circular ring per K-300B!)
    r_dot_c = r_ring - 18.0
    for kb in range(24):
        ang = 2.0 * math.pi * kb / 24.0
        v_cc.rebar_dot(r_dot_c * math.cos(ang), r_dot_c * math.sin(ang), 25.0)
    v_cc.dim_h(-r_p, r_p, -r_p - 260.0, -r_p, suffix=" DIA")
    v_cc.leader(r_ring * math.cos(math.radians(73.0)), r_ring * math.sin(math.radians(73.0)), 280.0, r_p + 260.0, "300 LAP", side="R", h_paper=1.6)
    v_cc.bar_callout(r_dot_c * math.cos(math.radians(-30.0)), r_dot_c * math.sin(math.radians(-30.0)), r_p + 110.0, -350.0, "6", "24-T25", side="R", h_paper=1.55)
    v_cc.bar_callout(r_ring * math.cos(math.radians(20.0)), r_ring * math.sin(math.radians(20.0)), r_p + 110.0, 260.0, "7", "T10 RINGS", side="R", h_paper=1.55)
    v_cc.view_title(0.0, -r_p - 680.0, "SECTION C-C", "(SCALE 1:25)", title_h_paper=2.1)

    # =========================================================================
    # VIEW 3: PLAN AT TOP OF PILE CAP (`PG1..PG4`) + BOXED LEGEND (Bottom-Left, 1:100 / 1:75)
    # =========================================================================
    sc_pl = 100.0 if split else 75.0
    v_tp = sheet.add_viewport(
        "Plan_At_Top_Of_Pile_Cap",
        origin_paper_mm=(84.0, 232.0),
        view_scale=sc_pl,
        crop_box_paper_mm=(12.0, 46.0, 174.0, 378.0),
    )
    y0_t = -0.5 * cap_w_tot
    if split:
        v_tp.rect(-0.5 * cap_l, y0_t, cap_l, W_srv, layer="CONC_CUT")
        v_tp.rect(-0.5 * cap_l, y0_t + W_srv + gap, cap_l, W_dsm, layer="CONC_CUT")
        if is_pier:
            # Pier D-shaped half-stadiums: outer R=600 cutwaters, flat square faces at 50mm exp gap
            v_tp.poly(_half_stadium_pts_v(0.0, y0_t + 500.0, y0_t + W_srv, 600.0, round_end="B"), closed=True, layer="CONC_EDGE")
            v_tp.poly(_half_stadium_pts_v(0.0, y0_t + W_srv + gap, y0_t + cap_w_tot - 225.0, 600.0, round_end="T"), closed=True, layer="CONC_EDGE")
        else:
            # Abutment split: flush inner faces at 50mm gap + outer-only 500mm return walls w/ 300x300 chamfers
            v_tp.poly([
                (-600.0, y0_t), (600.0, y0_t), (600.0, y0_t + W_srv), (-600.0, y0_t + W_srv),
                (-600.0, y0_t + 800.0), (-900.0, y0_t + 500.0), (-4350.0, y0_t + 500.0), (-4350.0, y0_t),
            ], closed=True, layer="CONC_EDGE")
            yb_m = y0_t + W_srv + gap
            yt_m = y0_t + cap_w_tot
            v_tp.poly([
                (-600.0, yb_m), (600.0, yb_m), (600.0, yt_m), (-4350.0, yt_m),
                (-4350.0, yt_m - 500.0), (-900.0, yt_m - 500.0), (-600.0, yt_m - 800.0),
            ], closed=True, layer="CONC_EDGE")
    else:
        v_tp.rect(-0.5 * cap_l, y0_t, cap_l, cap_w_tot, layer="CONC_CUT")
        if is_pier:
            # Single pier: 500 | 10550 | 1250 stadium with R=600 cutwaters
            v_tp.poly(_stadium_pts_v(0.0, y0_t + 500.0, y0_t + 11050.0, 600.0), closed=True, layer="CONC_EDGE")
        else:
            # Single abutment: 11850 shaft + 450 right offset + 500mm return walls + 300x300 chamfers
            yt_a = y0_t + 11850.0
            v_tp.poly([
                (-4350.0, y0_t), (600.0, y0_t), (600.0, yt_a), (-4350.0, yt_a),
                (-4350.0, yt_a - 500.0), (-900.0, yt_a - 500.0), (-600.0, yt_a - 800.0),
                (-600.0, y0_t + 800.0), (-900.0, y0_t + 500.0), (-4350.0, y0_t + 500.0),
            ], closed=True, layer="CONC_EDGE")

    for px in l_xs:
        for py in tt_rel:
            v_tp.circle(px, py, 0.5 * dp, layer="CONC_HIDDEN")
    v_tp.centerline(-0.5 * cap_l - 650.0, 0.0, 0.5 * cap_l + 650.0, 0.0)
    v_tp.centerline(0.0, y0_t - 650.0, 0.0, -y0_t + 650.0)
    v_tp.dim_h(-0.5 * cap_l, 0.5 * cap_l, -y0_t + 700.0, -y0_t)
    v_tp.dim_v(-0.5 * cap_l - 750.0, y0_t, -y0_t, -0.5 * cap_l)
    # Section cut lines A-A (T-T cut) & B-B (L-L cut)
    v_tp.section_cut_arrow(-0.5 * cap_l - 420.0, -2200.0, "B", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.2, scale_mult=0.72)
    v_tp.section_cut_arrow(0.5 * cap_l + 420.0, -2200.0, "B", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.2, scale_mult=0.72)
    v_tp.section_cut_arrow(1400.0, y0_t - 450.0, "A", dir_dx=-1.0, dir_dy=0.0, tail_len_paper=3.2, scale_mult=0.72)
    v_tp.section_cut_arrow(1400.0, -y0_t + 450.0, "A", dir_dx=-1.0, dir_dy=0.0, tail_len_paper=3.2, scale_mult=0.72)
    v_tp.view_title(0.0, y0_t - 1350.0, f"PLAN AT TOP OF PILE CAP ({pg_code})", f"(SCALE 1:{int(round(sc_pl))})", title_h_paper=2.1)

    # Boxed LEGEND:- cleanly tucked at bottom of Plan viewport (paper coordinates!)
    lx0, ly0, lw, lh = 18.0, 50.0, 146.0, 29.0
    sheet.paper_rect(lx0, ly0, lw, lh, layer="CONC_EDGE")
    sheet.paper_text(lx0 + 4.0, ly0 + lh - 4.8, "LEGEND:-", h_mm=2.1, layer="TEXT_BOLD", align="ML")
    sheet.paper_poly([(lx0 + 4.0, ly0 + 17.5), (lx0 + 22.0, ly0 + 17.5)], layer="REBAR_MAIN")
    sheet.paper_text(lx0 + 25.0, ly0 + 17.5, "BOTTOM LAYER REINFORCEMENT (SOLID)", h_mm=1.7, layer="TEXT_STD", align="ML")
    sheet.paper_poly([(lx0 + 4.0, ly0 + 11.5), (lx0 + 22.0, ly0 + 11.5)], layer="REBAR_HIDDEN")
    sheet.paper_text(lx0 + 25.0, ly0 + 11.5, "TOP LAYER REINFORCEMENT (DASHED)", h_mm=1.7, layer="TEXT_STD", align="ML")
    sheet.paper_circle(lx0 + 13.0, ly0 + 5.5, 2.6, layer="CONC_HIDDEN")
    sheet.paper_text(lx0 + 25.0, ly0 + 5.5, f"1200mm DIA BORED PILES ({n_piles} NOS)", h_mm=1.7, layer="TEXT_STD", align="ML")

    # =========================================================================
    # VIEW 4: REINF. PLAN OF PILE CAP (Unswapped Marks 1..4 + Split 2A/2B, 4A/4B + K-300A!)
    # =========================================================================
    v_rp = sheet.add_viewport(
        "Reinforcement_Plan_Of_Pile_Cap",
        origin_paper_mm=(250.0, 224.0),
        view_scale=sc_pl,
        crop_box_paper_mm=(176.0, 46.0, 354.0, 378.0),
    )
    for px in l_xs:
        for py in tt_rel:
            v_rp.circle(px, py, 0.5 * dp, layer="CONC_FINE")

    if split:
        yb1, yt1 = y0_t, y0_t + W_srv
        yb2, yt2 = y0_t + W_srv + gap, y0_t + cap_w_tot
        v_rp.rect(-0.5 * cap_l, yb1, cap_l, W_srv, layer="CONC_CUT")
        v_rp.rect(-0.5 * cap_l, yb2, cap_l, W_dsm, layer="CONC_CUT")
        # --- LOWER 9000 CAP (SRV): 1 (Bot L-L), 3 (Top L-L), 2A (Bot T-T), 4A (Top T-T) ---
        v_rp.rebar_poly([(-0.5 * cap_l + c_cap, yb1 + 2300.0), (0.5 * cap_l - c_cap, yb1 + 2300.0)])  # 1 Bot L-L
        v_rp.rebar_poly([(-0.5 * cap_l + c_cap, yb1 + 6500.0), (0.5 * cap_l - c_cap, yb1 + 6500.0)], dashed=True)  # 3 Top L-L
        v_rp.rebar_poly([(-0.26 * cap_l, yb1 + c_cap), (-0.26 * cap_l, yt1 - c_cap)])  # 2A Bot T-T
        v_rp.rebar_poly([(0.26 * cap_l, yb1 + c_cap), (0.26 * cap_l, yt1 - c_cap)], dashed=True)  # 4A Top T-T
        v_rp.range_arrow(
            (-0.10 * cap_l, yb1 + c_cap), (-0.10 * cap_l, yt1 - c_cap),
            cross_pt=(-0.10 * cap_l, yb1 + 2300.0),
            mark="1", desc="T25@125 BOT L-L", elbow_pt=(0.5 * cap_l + 600.0, yb1 + 2300.0), side="R", h_paper=1.6,
        )
        v_rp.range_arrow(
            (0.10 * cap_l, yb1 + c_cap), (0.10 * cap_l, yt1 - c_cap),
            cross_pt=(0.10 * cap_l, yb1 + 6500.0),
            mark="3", desc="T20@150 TOP L-L", elbow_pt=(0.5 * cap_l + 600.0, yb1 + 6500.0), side="R", h_paper=1.6,
        )
        v_rp.range_arrow(
            (-0.5 * cap_l + c_cap, yb1 + 3900.0), (0.5 * cap_l - c_cap, yb1 + 3900.0),
            cross_pt=(-0.26 * cap_l, yb1 + 3900.0),
            mark="2A", desc="T25@125 BOT T-T\n(9000 CAP)", elbow_pt=(0.5 * cap_l + 600.0, yb1 + 4200.0), side="R", h_paper=1.55,
        )
        v_rp.range_arrow(
            (-0.5 * cap_l + c_cap, yb1 + 5200.0), (0.5 * cap_l - c_cap, yb1 + 5200.0),
            cross_pt=(0.26 * cap_l, yb1 + 5200.0),
            mark="4A", desc="T20@150 TOP T-T\n(9000 CAP)", elbow_pt=(-0.5 * cap_l - 650.0, yb1 + 5200.0), side="L", h_paper=1.55,
        )
        # --- UPPER 11000 CAP (MAIN): 1, 3, 2B (Bot T-T), 4B (Top T-T) stopping 75mm clear of gap! ---
        v_rp.rebar_poly([(-0.5 * cap_l + c_cap, yb2 + 2800.0), (0.5 * cap_l - c_cap, yb2 + 2800.0)])  # 1
        v_rp.rebar_poly([(-0.5 * cap_l + c_cap, yb2 + 8100.0), (0.5 * cap_l - c_cap, yb2 + 8100.0)], dashed=True)  # 3
        v_rp.rebar_poly([(-0.26 * cap_l, yb2 + c_cap), (-0.26 * cap_l, yt2 - c_cap)])  # 2B
        v_rp.rebar_poly([(0.26 * cap_l, yb2 + c_cap), (0.26 * cap_l, yt2 - c_cap)], dashed=True)  # 4B
        v_rp.range_arrow((-0.10 * cap_l, yb2 + c_cap), (-0.10 * cap_l, yt2 - c_cap), cross_pt=(-0.10 * cap_l, yb2 + 2800.0))
        v_rp.range_arrow((0.10 * cap_l, yb2 + c_cap), (0.10 * cap_l, yt2 - c_cap), cross_pt=(0.10 * cap_l, yb2 + 8100.0))
        v_rp.range_arrow(
            (-0.5 * cap_l + c_cap, yb2 + 4700.0), (0.5 * cap_l - c_cap, yb2 + 4700.0),
            cross_pt=(-0.26 * cap_l, yb2 + 4700.0),
            mark="2B", desc="T25@125 BOT T-T\n(11000 CAP)", elbow_pt=(0.5 * cap_l + 600.0, yb2 + 4700.0), side="R", h_paper=1.55,
        )
        v_rp.range_arrow(
            (-0.5 * cap_l + c_cap, yb2 + 6500.0), (0.5 * cap_l - c_cap, yb2 + 6500.0),
            cross_pt=(0.26 * cap_l, yb2 + 6500.0),
            mark="4B", desc="T20@150 TOP T-T\n(11000 CAP)", elbow_pt=(0.5 * cap_l + 600.0, yb2 + 6900.0), side="R", h_paper=1.55,
        )
        v_rp.text(0.0, yb1 + W_srv + 0.5 * gap, "50mm EXP. GAP", h_paper=1.45, layer="TEXT_BOLD", align="MC")
    else:
        v_rp.rect(-0.5 * cap_l, y0_t, cap_l, cap_w_tot, layer="CONC_CUT")
        # Unswapped Marks: (1) Bot L-L, (3) Top L-L, (2) Bot T-T, (4) Top T-T w/ K-300A SP:34 range arrows!
        v_rp.rebar_poly([(-0.5 * cap_l + c_cap, -3200.0), (0.5 * cap_l - c_cap, -3200.0)])  # 1 Bot L-L
        v_rp.rebar_poly([(-0.5 * cap_l + c_cap, 3200.0), (0.5 * cap_l - c_cap, 3200.0)], dashed=True)  # 3 Top L-L
        v_rp.rebar_poly([(-0.26 * cap_l, y0_t + c_cap), (-0.26 * cap_l, -y0_t - c_cap)])  # 2 Bot T-T
        v_rp.rebar_poly([(0.26 * cap_l, y0_t + c_cap), (0.26 * cap_l, -y0_t - c_cap)], dashed=True)  # 4 Top T-T
        v_rp.range_arrow(
            (-0.10 * cap_l, y0_t + c_cap), (-0.10 * cap_l, -y0_t - c_cap),
            cross_pt=(-0.10 * cap_l, -3200.0),
            mark="1", desc="T25@125 BOT L-L", elbow_pt=(0.5 * cap_l + 550.0, -3200.0), side="R", h_paper=1.65,
        )
        v_rp.range_arrow(
            (0.10 * cap_l, y0_t + c_cap), (0.10 * cap_l, -y0_t - c_cap),
            cross_pt=(0.10 * cap_l, 3200.0),
            mark="3", desc="T20@150 TOP L-L", elbow_pt=(0.5 * cap_l + 550.0, 3200.0), side="R", h_paper=1.65,
        )
        v_rp.range_arrow(
            (-0.5 * cap_l + c_cap, -1000.0), (0.5 * cap_l - c_cap, -1000.0),
            cross_pt=(-0.26 * cap_l, -1000.0),
            mark="2", desc="T25@125 BOT T-T", elbow_pt=(0.5 * cap_l + 550.0, -1000.0), side="R", h_paper=1.65,
        )
        v_rp.range_arrow(
            (-0.5 * cap_l + c_cap, 1100.0), (0.5 * cap_l - c_cap, 1100.0),
            cross_pt=(0.26 * cap_l, 1100.0),
            mark="4", desc="T20@150 TOP T-T", elbow_pt=(0.5 * cap_l + 550.0, 1100.0), side="R", h_paper=1.65,
        )
    v_rp.view_title(0.0, y0_t - 1350.0, f"REINF. PLAN OF PILE CAP ({pg_code})", f"(SCALE 1:{int(round(sc_pl))})", title_h_paper=2.1)

    # =========================================================================
    # VIEW 5: SECTIONS A-A (T-T Cut) & B-B (L-L Cut) (Bottom-Right, Standard 1:125 / 1:75)
    # =========================================================================
    sc_ab = 125.0 if split else 75.0
    v_ab = sheet.add_viewport(
        "Sections_AA_And_BB_PileCap_Reinforcement",
        origin_paper_mm=(456.0, 304.0),
        view_scale=sc_ab,
        crop_box_paper_mm=(356.0, 46.0, 558.0, 378.0),
    )
    # --- 5A) SECTION A-A (T-T Cut: Shows 2/2A/2B Bot U-bar, 4/4A/4B Top U-bar, FULL visible dots 1, 3, & 5/5A/5B!) ---
    if split:
        segs_aa = [(-0.5 * cap_w_tot, W_srv, "2A", "4A", "5A", tt_rel[:3]), (-0.5 * cap_w_tot + W_srv + gap, W_dsm, "2B", "4B", "5B", tt_rel[3:])]
    else:
        segs_aa = [(-0.5 * cap_w_tot, cap_w_tot, "2", "4", "5", tt_rel)]

    for wx0, w_seg, m_bt, m_tp, m_bd, p_xs_seg in segs_aa:
        v_ab.rect(wx0, -hc, w_seg, hc, layer="CONC_CUT")
        _draw_broken_pcc_between_piles(v_ab, wx0 - 150.0, wx0 + w_seg + 150.0, -hc - pcc_h, pcc_h, p_xs_seg, dp)
        # Piles + 50mm embedment + 1000mm starter cages `(6)` w/ inward hooks
        for px in p_xs_seg:
            v_ab.rect(px - 0.5 * dp, -hc - 1800.0, dp, 1800.0, layer="CONC_EDGE")
            v_ab.poly([(px - 0.5 * dp, -hc), (px - 0.5 * dp, -hc + 50.0), (px + 0.5 * dp, -hc + 50.0), (px + 0.5 * dp, -hc)], closed=False, layer="CONC_HIDDEN")
            v_ab.pile_wave_break(px, -hc - 1350.0, dp)
            v_ab.rebar_poly([(px - 0.5 * dp + c_pl + 220.0, -hc + 1000.0), (px - 0.5 * dp + c_pl, -hc + 1000.0), (px - 0.5 * dp + c_pl, -hc - 1750.0)])
            v_ab.rebar_poly([(px + 0.5 * dp - c_pl - 220.0, -hc + 1000.0), (px + 0.5 * dp - c_pl, -hc + 1000.0), (px + 0.5 * dp - c_pl, -hc - 1750.0)])
        # Bottom U-bar (`2`/`2A`/`2B`) & Top U-bar (`4`/`4A`/`4B` — FIXED right leg `-hc + 300.0`!)
        v_ab.rebar_poly([(wx0 + c_cap, -300.0), (wx0 + c_cap, -hc + c_cap), (wx0 + w_seg - c_cap, -hc + c_cap), (wx0 + w_seg - c_cap, -300.0)])
        v_ab.rebar_poly([(wx0 + c_cap + 28.0, -hc + 300.0), (wx0 + c_cap + 28.0, -c_cap), (wx0 + w_seg - c_cap - 28.0, -c_cap), (wx0 + w_seg - c_cap - 28.0, -hc + 300.0)])
        # FULL visible tangential dots (K-300B!) for perpendicular L-L bars `(1)` bot & `(3)` top!
        n_d1 = max(14, int(round((w_seg - 280.0) / (450.0 if split else 350.0))))
        n_d3 = max(12, int(round((w_seg - 280.0) / (520.0 if split else 400.0))))
        v_ab.rebar_dot_row(wx0 + c_cap + 120.0, -hc + c_cap + 28.0, wx0 + w_seg - c_cap - 120.0, -hc + c_cap + 28.0, n_d1, 25.0)
        v_ab.rebar_dot_row(wx0 + c_cap + 140.0, -c_cap - 28.0, wx0 + w_seg - c_cap - 140.0, -c_cap - 28.0, n_d3, 20.0)
        # Side-face binders (`5`/`5A`/`5B`) @ 200 c/c (7 horizontal legs + dots on BOTH vertical faces incl. 50mm gap!)
        for kb in range(1, 8):
            yb_l = -c_cap - kb * ((hc - 2.0 * c_cap) / 8.0)
            v_ab.rebar_poly([(wx0 + c_cap, yb_l), (wx0 + w_seg - c_cap, yb_l)], layer="REBAR_STIR")
            v_ab.rebar_dot(wx0 + c_cap + 20.0, yb_l, 16.0)
            v_ab.rebar_dot(wx0 + w_seg - c_cap - 20.0, yb_l, 16.0)
        # Shaft stub above cap
        sh_x0 = wx0 + (500.0 if (is_pier and wx0 < 0) else 0.0)
        sh_w = (8500.0 if (is_pier and split and wx0 < 0) else (10775.0 if (is_pier and split) else (10550.0 if is_pier else (w_seg if split else 11850.0))))
        v_ab.rect(sh_x0, 0.0, sh_w, 950.0, layer="CONC_EDGE")
        v_ab.zig_zag_break(sh_x0 - 150.0, 950.0, sh_x0 + sh_w + 150.0, 950.0, amp_paper=1.0)

    if split:
        v_ab.bar_callout(-0.5 * cap_w_tot + W_srv - c_cap - 20.0, -0.5 * hc, -0.5 * cap_w_tot + W_srv - 2800.0, 1850.0, "5A", "7-T16@200 (9000)", side="L", h_paper=1.55)
        v_ab.bar_callout(-0.5 * cap_w_tot + W_srv + gap + c_cap + 20.0, -0.5 * hc, -0.5 * cap_w_tot + W_srv + gap + 2400.0, 1850.0, "5B", "7-T16@200 (11000)", side="R", h_paper=1.55)
        v_ab.bar_callout(-0.5 * cap_w_tot + 2400.0, -hc + c_cap, -0.5 * cap_w_tot + 2400.0, -hc - 2550.0, "2A", "BOT T-T", side="L", h_paper=1.55)
        v_ab.bar_callout(0.5 * cap_w_tot - 2600.0, -hc + c_cap, 0.5 * cap_w_tot - 2600.0, -hc - 2550.0, "2B", "BOT T-T", side="R", h_paper=1.55)
        v_ab.text(0.0, 2750.0, f"{role_lbl} BARS TO BE LEFT IN POSITION WHILE CASTING PILE CAP", h_paper=1.55, layer="TEXT_BOLD", align="BC")
    else:
        v_ab.bar_callout(0.5 * cap_w_tot - c_cap - 20.0, -0.5 * hc, 0.5 * cap_w_tot + 650.0, -0.5 * hc, "5", "7-T16@200\n4-FACE BINDER", side="R", h_paper=1.6)
        v_ab.bar_callout(-2400.0, -hc + c_cap, -2800.0, -hc - 2350.0, "2", "T25@125 BOT T-T", side="L", h_paper=1.6)
        v_ab.bar_callout(2400.0, -c_cap, 2600.0, 1650.0, "4", "T20@150 TOP T-T", side="R", h_paper=1.6)
        v_ab.text(0.0, 2250.0, f"{role_lbl} BARS TO BE LEFT IN POSITION WHILE CASTING PILE CAP", h_paper=1.55, layer="TEXT_BOLD", align="BC")
    v_ab.view_title(0.0, -hc - (3350.0 if split else 3050.0), "SECTION A-A (PILE CAP T-T REINFORCEMENT)", f"(SCALE 1:{int(round(sc_ab))})", title_h_paper=2.1)

    # --- 5B) SECTION B-B (L-L Cut below Section A-A: Shows 1 Bot L-L, 3 Top L-L, FULL visible dots 2, 4, 5 & Shaft Starters!) ---
    dy_bb = -13200.0 if split else -8800.0
    v_ab.rect(-0.5 * cap_l, dy_bb - hc, cap_l, hc, layer="CONC_CUT")
    _draw_broken_pcc_between_piles(v_ab, -0.5 * cap_l - 150.0, 0.5 * cap_l + 150.0, dy_bb - hc - pcc_h, pcc_h, l_xs, dp)
    for px in l_xs:
        v_ab.rect(px - 0.5 * dp, dy_bb - hc - 1800.0, dp, 1800.0, layer="CONC_EDGE")
        v_ab.poly([(px - 0.5 * dp, dy_bb - hc), (px - 0.5 * dp, dy_bb - hc + 50.0), (px + 0.5 * dp, dy_bb - hc + 50.0), (px + 0.5 * dp, dy_bb - hc)], closed=False, layer="CONC_HIDDEN")
        v_ab.pile_wave_break(px, dy_bb - hc - 1350.0, dp)
        v_ab.rebar_poly([(px - 0.5 * dp + c_pl + 220.0, dy_bb - hc + 1000.0), (px - 0.5 * dp + c_pl, dy_bb - hc + 1000.0), (px - 0.5 * dp + c_pl, dy_bb - hc - 1750.0)])
        v_ab.rebar_poly([(px + 0.5 * dp - c_pl - 220.0, dy_bb - hc + 1000.0), (px + 0.5 * dp - c_pl, dy_bb - hc + 1000.0), (px + 0.5 * dp - c_pl, dy_bb - hc - 1750.0)])
    v_ab.rect(-600.0, dy_bb, 1200.0, 1400.0, layer="CONC_EDGE")
    v_ab.zig_zag_break(-750.0, dy_bb + 1400.0, 750.0, dy_bb + 1400.0, amp_paper=1.0)
    # Bottom U-bar `(1)` & Top U-bar `(3)`
    v_ab.rebar_poly([(-0.5 * cap_l + c_cap, dy_bb - 300.0), (-0.5 * cap_l + c_cap, dy_bb - hc + c_cap), (0.5 * cap_l - c_cap, dy_bb - hc + c_cap), (0.5 * cap_l - c_cap, dy_bb - 300.0)])
    v_ab.rebar_poly([(-0.5 * cap_l + c_cap + 28.0, dy_bb - hc + 300.0), (-0.5 * cap_l + c_cap + 28.0, dy_bb - c_cap), (0.5 * cap_l - c_cap - 28.0, dy_bb - c_cap), (0.5 * cap_l - c_cap - 28.0, dy_bb - hc + 300.0)])
    # FULL visible tangential dots (K-300B!) for perpendicular T-T bars `(2)` bot & `(4)` top + side-face binder `(5)` dots!
    n_db2 = max(12, int(round((cap_l - 280.0) / 360.0)))
    n_db4 = max(10, int(round((cap_l - 280.0) / 420.0)))
    v_ab.rebar_dot_row(-0.5 * cap_l + c_cap + 120.0, dy_bb - hc + c_cap + 28.0, 0.5 * cap_l - c_cap - 120.0, dy_bb - hc + c_cap + 28.0, n_db2, 25.0)
    v_ab.rebar_dot_row(-0.5 * cap_l + c_cap + 140.0, dy_bb - c_cap - 28.0, 0.5 * cap_l - c_cap - 140.0, dy_bb - c_cap - 28.0, n_db4, 20.0)
    for kb in range(1, 8):
        yb_l = dy_bb - c_cap - kb * ((hc - 2.0 * c_cap) / 8.0)
        v_ab.rebar_poly([(-0.5 * cap_l + c_cap, yb_l), (0.5 * cap_l - c_cap, yb_l)], layer="REBAR_STIR")
        v_ab.rebar_dot(-0.5 * cap_l + c_cap + 20.0, yb_l, 16.0)
        v_ab.rebar_dot(0.5 * cap_l - c_cap - 20.0, yb_l, 16.0)
    # Wall/Pier shaft starter bars anchored onto bottom mat
    v_ab.rebar_poly([(-850.0, dy_bb - hc + c_cap + 45.0), (-525.0, dy_bb - hc + c_cap + 45.0), (-525.0, dy_bb + 1350.0)])
    v_ab.rebar_poly([(850.0, dy_bb - hc + c_cap + 45.0), (525.0, dy_bb - hc + c_cap + 45.0), (525.0, dy_bb + 1350.0)])
    v_ab.bar_callout(0.5 * cap_l - c_cap, dy_bb - hc + c_cap, 0.5 * cap_l + (950.0 if split else 600.0), dy_bb - hc - 250.0, "1", "T25@125 BOT L-L", side="R", h_paper=1.6)
    v_ab.bar_callout(0.5 * cap_l - c_cap - 28.0, dy_bb - c_cap, 0.5 * cap_l + (950.0 if split else 600.0), dy_bb + 350.0, "3", "T20@150 TOP L-L", side="R", h_paper=1.6)
    v_ab.leader(525.0, dy_bb + 850.0, 1200.0, dy_bb + 1550.0, f"{role_lbl} SHAFT STARTERS", side="R", h_paper=1.55)
    v_ab.view_title(0.0, dy_bb - hc - 2650.0, "SECTION B-B (PILE CAP L-L & SHAFT STARTERS)", f"(SCALE 1:{int(round(sc_ab))})", title_h_paper=2.1)

    # =========================================================================
    # VIEW 6: EXACT VECTOR BBS SCHEDULE (Zero Split Averaging!) + 9 NOTES (Right Tower)
    # =========================================================================
    n_l_bot = int(math.ceil((cap_l - 150.0) / 125.0)) + 1
    n_l_top = int(math.ceil((cap_l - 150.0) / 150.0)) + 1
    n_mid_rings = int(max(20, math.ceil((L_pile_mm - 2000.0) / 150.0))) * n_piles

    if split:
        n_m1_tot = (int(math.ceil((W_srv - 150.0) / 125.0)) + 1) + (int(math.ceil((W_dsm - 150.0) / 125.0)) + 1)
        n_m3_tot = (int(math.ceil((W_srv - 150.0) / 150.0)) + 1) + (int(math.ceil((W_dsm - 150.0) / 150.0)) + 1)
        bbs_pc = [
            {"mark": "1",  "dia": 25, "loc": "CAP BOT L-L @125",  "nos": n_m1_tot,        "shape": "u_up",              "dims": f"1450+{int(cap_l-150)}+1450",  "cut_len_mm": cap_l + 2750},
            {"mark": "2A", "dia": 25, "loc": "BOT T-T 9000 CAP",  "nos": n_l_bot,         "shape": "u_up",              "dims": f"1450+{int(W_srv-150)}+1450",  "cut_len_mm": W_srv + 2750},
            {"mark": "2B", "dia": 25, "loc": "BOT T-T 11000 CAP", "nos": n_l_bot,         "shape": "u_up",              "dims": f"1450+{int(W_dsm-150)}+1450",  "cut_len_mm": W_dsm + 2750},
            {"mark": "3",  "dia": 20, "loc": "CAP TOP L-L @150",  "nos": n_m3_tot,        "shape": "u_down",            "dims": f"1450+{int(cap_l-150)}+1450",  "cut_len_mm": cap_l + 2750},
            {"mark": "4A", "dia": 20, "loc": "TOP T-T 9000 CAP",  "nos": n_l_top,         "shape": "u_down",            "dims": f"1450+{int(W_srv-150)}+1450",  "cut_len_mm": W_srv + 2750},
            {"mark": "4B", "dia": 20, "loc": "TOP T-T 11000 CAP", "nos": n_l_top,         "shape": "u_down",            "dims": f"1450+{int(W_dsm-150)}+1450",  "cut_len_mm": W_dsm + 2750},
            {"mark": "5A", "dia": 16, "loc": "BINDER 9000 @200",  "nos": 7,               "shape": "closed_stirrup_135","dims": f"{int(cap_l-150)}x{int(W_srv-150)}", "cut_len_mm": 2 * (cap_l + W_srv) - 100},
            {"mark": "5B", "dia": 16, "loc": "BINDER 11000 @200", "nos": 7,               "shape": "closed_stirrup_135","dims": f"{int(cap_l-150)}x{int(W_dsm-150)}", "cut_len_mm": 2 * (cap_l + W_dsm) - 100},
            {"mark": "6",  "dia": 25, "loc": f"PILE VERT 24x{n_piles}P", "nos": 24 * n_piles, "shape": "c_bar_vert",    "dims": f"300+{int(L_pile_mm+925)}+300","cut_len_mm": L_pile_mm + 1525},
            {"mark": "7",  "dia": 10, "loc": "PILE END @100",     "nos": 32 * n_piles,    "shape": "circular_ring_lap", "dims": "1050 DIA + 300 LAP",           "cut_len_mm": 3600},
            {"mark": "8",  "dia": 10, "loc": "PILE MID @150",     "nos": n_mid_rings,     "shape": "circular_ring_lap", "dims": "1050 DIA + 300 LAP",           "cut_len_mm": 3600},
        ]
        row_h = 7.2
    else:
        n_m1_s = int(math.ceil((cap_w_tot - 150.0) / 125.0)) + 1
        n_m3_s = int(math.ceil((cap_w_tot - 150.0) / 150.0)) + 1
        bbs_pc = [
            {"mark": "1", "dia": 25, "loc": "CAP BOT L-L @125",       "nos": n_m1_s,       "shape": "u_up",              "dims": f"1450+{int(cap_l-150)}+1450",      "cut_len_mm": cap_l + 2750},
            {"mark": "2", "dia": 25, "loc": "CAP BOT T-T @125",       "nos": n_l_bot,      "shape": "u_up",              "dims": f"1450+{int(cap_w_tot-150)}+1450",  "cut_len_mm": cap_w_tot + 2750},
            {"mark": "3", "dia": 20, "loc": "CAP TOP L-L @150",       "nos": n_m3_s,       "shape": "u_down",            "dims": f"1450+{int(cap_l-150)}+1450",      "cut_len_mm": cap_l + 2750},
            {"mark": "4", "dia": 20, "loc": "CAP TOP T-T @150",       "nos": n_l_top,      "shape": "u_down",            "dims": f"1450+{int(cap_w_tot-150)}+1450",  "cut_len_mm": cap_w_tot + 2750},
            {"mark": "5", "dia": 16, "loc": "4-FACE BINDER @200",     "nos": 7,            "shape": "closed_stirrup_135","dims": f"{int(cap_l-150)}x{int(cap_w_tot-150)}", "cut_len_mm": 2 * (cap_l + cap_w_tot) - 100},
            {"mark": "6", "dia": 25, "loc": f"PILE VERT 24x{n_piles}P", "nos": 24 * n_piles, "shape": "c_bar_vert",      "dims": f"300+{int(L_pile_mm+925)}+300",    "cut_len_mm": L_pile_mm + 1525},
            {"mark": "7", "dia": 10, "loc": "PILE END @100",          "nos": 32 * n_piles, "shape": "circular_ring_lap", "dims": "1050 DIA + 300 LAP",               "cut_len_mm": 3600},
            {"mark": "8", "dia": 10, "loc": "PILE MID @150",          "nos": n_mid_rings,  "shape": "circular_ring_lap", "dims": "1050 DIA + 300 LAP",               "cut_len_mm": 3600},
        ]
        row_h = 8.0

    yb_bbs, _ = sheet.draw_vector_bbs_table(
        564.0,
        575.0,
        bbs_pc,
        title=f"SCHEDULE OF {role_lbl} PILES & CAP ({pg_code} {loc_tag})",
        width_mm=263.0,
        row_h_mm=row_h,
        register_view_id="BBS_Schedule_Pile_And_PileCap",
    )
    notes_pc = [
        "ALL DIMENSIONS ARE IN MILLIMETRES AND LEVELS IN METRES UNLESS NOTED OTHERWISE.",
        "CONCRETE GRADE = M35 IN BORED PILES & PILE CAP; M15 IN 100mm PCC LEVELLING COURSE; REBAR = Fe-500 (IS:1786).",
        "CLEAR COVER = 75mm TO OUTERMOST REINFORCEMENT IN BOTH BORED PILES AND PILE CAP; PILE EMBEDMENT = 50mm.",
        "PILE MAIN BARS (6) SHALL PROJECT 1000mm ABOVE PILE CAP SOFFIT WITH INWARD 90-DEG HOOKS.",
        f"{role_lbl} SHAFT STARTER BARS SHALL BE TIED FIRMLY IN POSITION PRIOR TO CONCRETING PILE CAP.",
        "PILE END CONFINEMENT RINGS (7) @ 100 c/c OVER TOP 2000mm & BOTTOM 1000mm; MID RINGS (8) @ 150 c/c; 300mm WELDED/TIED LAP.",
        "SAFE PILE CAPACITY = 250T VERTICAL & 30T HORIZONTAL; VERIFY BY INITIAL & ROUTINE LOAD TESTS PER IS:2911 (PT-1/SEC-2).",
        "STAGGER ALL LAPS IN LONGITUDINAL BARS (MAX 50% AT ANY SECTION); LAP LENGTH = 52*DIA (TENSION) / 40*DIA (COMP).",
        f"APPLICABLE FOUNDATION GROUP: {pg_code} {loc_tag} - {n_piles} NOS 1200mm DIA BORED CAST-IN-SITU PILES @ 3600 c/c.",
    ]
    sheet.draw_notes_block(
        564.0,
        yb_bbs - 6.5,
        notes_pc,
        max_chars=74,
        line_step_mm=3.55,
        h_txt=1.72,
    )

    tb = dict(P.get("titleblock") or {})
    drg_tag = ("14" if split else "11") if is_pier else ("08" if split else "07")
    tb["drg_no"] = f"AIC-STL-PCF-{drg_tag}"
    sp_lbl = "SPLIT 50mm GAP" if split else "SINGLE-WIDTH"
    tb["sheet_title"] = f"{role_lbl} PILES & CAP ({pg_code} {loc_tag} - {sp_lbl})\nREINFORCEMENT DETAILS & VECTOR BBS ({n_piles} PILES)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def build_steel_composite_sh07(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "",
    dpi: int = 350,
) -> dict[str, Any]:
    return build_abutment_pile_and_cap_reinf(params, out_dir=out_dir, stem=stem, dpi=dpi, is_pier=False)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized Abutment Bored Pile & Pile Cap Reinforcement (Single PG1 or Split PG3)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--split-50mm-gap", action="store_true")
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    if args.split_50mm_gap:
        ov["split_50mm_gap"] = True
    print(json.dumps(build_steel_composite_sh07(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
