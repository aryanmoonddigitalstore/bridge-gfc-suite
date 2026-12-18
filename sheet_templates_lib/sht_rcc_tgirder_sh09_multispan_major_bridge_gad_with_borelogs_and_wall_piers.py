# -*- coding: utf-8 -*-
"""Standardized Sheet Template: Multi-Span Major Girder Bridge GAD with Borehole Logs & Twin Carriageways (`K-293` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_rcc_tgirder_sh09_multispan_major_bridge_gad_with_borelogs_and_wall_piers.py`
  - Bridge Type : Multi-Span Major RCC T-Girder / PSC Girder Bridge (`A1 .. P1..Pn-1 .. A2`)
  - Sheet Role  : Sheet 11 — Complete Multi-Span Major Bridge GAD (`11 x 24.60m = 270.60m` default), True End RCC
                  Abutments w/ Approach Slabs/Filter Media/Embankment Pitching, Variable Rock-Socketed Founding Levels
                  (`34.050..37.740`) & Hatched Borehole Logs (`BH-01..BH-12`), Tall Uncluttered GL/Chainage Bands,
                  Fully Populated Half-Top + Half-Bottom Twin Parallel Plan w/ Stadium Cutwaters & Pitching Aprons,
                  Twin-Bridge `SECTION 1-1` (`1:150`) + `PART ELEVATION` (`1:150`), Variable SBC Table & 8 Complete Notes
  - Reference   : `GAD Plan and Elevations.dxf` (`56/56` HD sub-crops audited)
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


MULTISPAN_MAJOR_GAD_DEFAULTS: dict[str, Any] = {
    "n_spans": 11,
    "span_c2c_mm": 24600.0,
    "ej_gap_mm": 40.0,
    "approach_len_mm": 3500.0,
    "W_proposed_mm": 12000.0,
    "W_existing_mm": 12000.0,
    "show_existing_twin_bridge": True,
    "c2c_twin_bridges_mm": 15000.0,
    "D_super_mm": 2100.0,
    "cb_h_mm": 950.0,
    "pier_wall_t_mm": 1250.0,
    "pier_wall_len_mm": 6250.0,  # 625 + 5000 + 625 stadium
    "footing_w_mm": 6000.0,      # 2375 + 1250 + 2375
    "footing_h_mm": 1900.0,      # 1000 vertical + 900 sloped
    "rock_socket_mm": 1500.0,
    "start_chainage_m": 145658.700,
    "frl_m": 47.500,
    "hfl_m": 43.300,
    "gl_supports_m":       [38.840, 39.050, 39.240, 39.440, 39.630, 39.820, 40.040, 40.240, 40.430, 40.620, 40.950, 41.800],
    "founding_levels_m":   [34.050, 34.050, 34.420, 34.800, 35.150, 35.480, 35.850, 36.120, 36.450, 36.820, 37.200, 37.740],
    "sbc_t_per_m2":        [55,     62,     68,     74,     82,     88,     95,     102,    108,    114,    119,    49],
    "titleblock": {
        "client": "CHIEF ENGINEER / EXECUTIVE ENGINEER\nHIGHWAY & MAJOR BRIDGES DIVISION",
        "project": "CONSTRUCTION OF 11 x 24.60m MULTI-SPAN MAJOR\nRCC / PSC GIRDER BRIDGE (PARALLEL 2-LANE)",
        "consultant": "AAKLAN INFRA CONSULTANCY",
        "consultant_sub": "CIVIL & STRUCTURAL BRIDGE CONSULTANTS\nHISAR, HARYANA | aakalaninfra.com",
        "status": "GOOD FOR CONSTRUCTION",
        "rev": "R0",
        "date": "DECEMBER 2026",
        "drawn_by": "CAD",
        "designed_by": "ENG",
        "checked_by": "SR. ENG",
        "approved_by": "PRINCIPAL",
    },
}


def build_multispan_major_bridge_gad(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "11_RCC_TGirder_MultiSpan_Major_Bridge_GAD_With_Borelogs_And_WallPiers",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized Sheet 11 (Multi-Span Major Bridge GAD with Borehole Logs, Twin Parallel Plan, Sec 1-1 & Part Elev)."""
    P = _deep_merge(MULTISPAN_MAJOR_GAD_DEFAULTS, params)
    n_sp = max(2, int(P["n_spans"]))
    sp_len = float(P["span_c2c_mm"])
    L_tot = n_sp * sp_len
    W_pr = float(P["W_proposed_mm"])
    W_ex = float(P["W_existing_mm"])
    show_twin = bool(P.get("show_existing_twin_bridge", True))
    c2c_tw = float(P["c2c_twin_bridges_mm"])
    D_sup = float(P["D_super_mm"])
    cb_h = float(P["cb_h_mm"])
    pw_t, pw_l = float(P["pier_wall_t_mm"]), float(P["pier_wall_len_mm"])
    ft_w, ft_h = float(P["footing_w_mm"]), float(P["footing_h_mm"])
    sock_h = float(P["rock_socket_mm"])
    frl = float(P["frl_m"])
    hfl = float(P["hfl_m"])
    ch0 = float(P["start_chainage_m"])
    gl_raw = [float(v) for v in (P.get("gl_supports_m") or [39.5])]
    fl_raw = [float(v) for v in (P.get("founding_levels_m") or [35.0])]
    sbc_raw = [float(v) for v in (P.get("sbc_t_per_m2") or [75.0])]
    gls = [gl_raw[min(i, len(gl_raw) - 1)] for i in range(n_sp + 1)]
    fls = [fl_raw[min(i, len(fl_raw) - 1)] for i in range(n_sp + 1)]
    sbcs = [sbc_raw[min(i, len(sbc_raw) - 1)] for i in range(n_sp + 1)]

    sc_main = 600.0 if L_tot <= 290000.0 else math.ceil((L_tot + 28000.0) / 500.0 / 50.0) * 50.0
    sheet = ConsultantSheet(sheet_id="MAJOR_MULTISPAN_BRIDGE_GAD", paper="A1", base_scale=sc_main)

    # =========================================================================
    # VIEW 1: MULTI-SPAN LONGITUDINAL ELEVATION (True End Abutments, Variable Founding Levels, Hatched Borelogs, Tall GL/CH Bands!)
    # =========================================================================
    v_el = sheet.add_viewport(
        "MultiSpan_Longitudinal_Elevation_With_Borelogs",
        origin_paper_mm=(68.0, 520.0),
        view_scale=sc_main,
        crop_box_paper_mm=(12.0, 366.0, 622.0, 582.0),
    )
    y_frl = 0.0
    y_hfl = (hfl - frl) * 1000.0
    sup_xs = [i * sp_len for i in range(n_sp + 1)]
    gl_pts = [(sup_xs[i], (gls[i] - frl) * 1000.0) for i in range(n_sp + 1)]
    v_el.poly([(-14000.0, y_frl), (-3500.0, y_frl), (2500.0, gl_pts[0][1])] + gl_pts + [(L_tot - 2500.0, gl_pts[-1][1]), (L_tot + 3500.0, y_frl), (L_tot + 14000.0, y_frl)], closed=False, layer="CONC_EDGE")
    v_el.earth_ground_symbol(0.35 * L_tot, gl_pts[min(4, len(gl_pts) - 1)][1], w_paper=4.8)
    # HFL stopping cleanly inside channel embankments + 3-dash water ripples + Span 6 labels (ZERO BH-12/P5 clash!)
    v_el.centerline(1800.0, y_hfl, L_tot - 1800.0, y_hfl)
    x_sp6 = (5.5 if n_sp >= 6 else 0.5 * n_sp) * sp_len
    v_el.text(x_sp6, y_hfl + v_el.p(1.1), f"HFL {hfl:.3f}", h_paper=1.85, layer="TEXT_BOLD", align="BC")
    for k_r, rw_l in ((1, 3.6), (2, 2.4), (3, 1.3)):
        v_el.seg(x_sp6 - v_el.p(rw_l), y_hfl - v_el.p(0.9 * k_r), x_sp6 + v_el.p(rw_l), y_hfl - v_el.p(0.9 * k_r), layer="DIM_ANNO")
    v_el.text(x_sp6, y_frl + cb_h + v_el.p(1.4), f"FRL {frl:.3f}", h_paper=1.85, layer="TEXT_BOLD", align="BC")
    ch_mid = ch0 + 0.5 * L_tot / 1000.0
    v_el.centerline(0.5 * L_tot, min(p[1] for p in gl_pts) - 5500.0, 0.5 * L_tot, cb_h + v_el.p(18.5))
    v_el.text(0.5 * L_tot, cb_h + v_el.p(19.2), f"C/L OF BRIDGE (CH. {int(ch_mid//1000)}+{ch_mid%1000:07.3f})", h_paper=1.7, layer="TEXT_BOLD", align="BC")
    # Approach direction arrows
    v_el.text(-8500.0, cb_h + v_el.p(4.0), "<--- APPROACH ROAD", h_paper=1.55, layer="TEXT_BOLD", align="MC")
    v_el.text(L_tot + 8500.0, cb_h + v_el.p(4.0), "APPROACH ROAD --->", h_paper=1.55, layer="TEXT_BOLD", align="MC")

    # Superstructure spans + Approach Slabs (`3500`) + `40 EXP. GAP (TYP.)` + Bearing ticks!
    ej_h = 0.5 * float(P["ej_gap_mm"])
    for si in range(n_sp):
        x0, x1 = sup_xs[si] + ej_h, sup_xs[si + 1] - ej_h
        v_el.rect(x0, -D_sup, x1 - x0, D_sup, layer="CONC_CUT")
        v_el.rect(x0, 0.0, x1 - x0, cb_h, layer="CONC_FINE")
        v_el.dim_h(sup_xs[si], sup_xs[si + 1], cb_h + v_el.p(5.2), cb_h)
        if si == 0:
            v_el.text(0.5 * (x0 + x1), -0.5 * D_sup, "RCC T-GIRDER", h_paper=1.35, align="MC")
    app_l = float(P["approach_len_mm"])
    v_el.rect(-app_l - 800.0, -300.0, app_l, 300.0, layer="CONC_CUT")
    v_el.rect(L_tot + 800.0, -300.0, app_l, 300.0, layer="CONC_CUT")

    # Supports: TRUE END RCC ABUTMENTS (`i == 0` / `i == n_sp`) + Wall Piers (`P1..Pn-1`) w/ Variable Founding Levels & Hatched Strata Borelogs!
    for i, sx in enumerate(sup_xs):
        lbl = "A1" if i == 0 else ("A2" if i == n_sp else f"P{i}")
        y_gl = gl_pts[i][1]
        y_fd = (fls[i] - frl) * 1000.0
        y_cap_b = -D_sup - 220.0
        v_el.oval_grid_bubble(sx, cb_h + v_el.p(13.0), lbl, rx_paper=3.8, ry_paper=2.5)
        v_el.centerline(sx, y_fd - v_el.p(3.5), sx, cb_h + v_el.p(10.5))
        # Bearing tick under girder ends
        v_el.rect(sx - 450.0, -D_sup - 220.0, 900.0, 220.0, layer="BEARING_STEEL")

        if i == 0 or i == n_sp:
            # TRUE END RCC ABUTMENT (stem + dirt wall + approach bracket + 600mm hatched filter media + 1:1.5 stone pitching + PCC rock trench!)
            sgn_a = -1.0 if i == 0 else 1.0
            v_el.poly([
                (sx - sgn_a * 750.0, y_cap_b), (sx + sgn_a * 1150.0, y_cap_b),
                (sx + sgn_a * 1150.0, 0.0), (sx + sgn_a * 750.0, 0.0),
                (sx + sgn_a * 750.0, y_cap_b + 200.0), (sx - sgn_a * 750.0, y_cap_b + 200.0),
            ], closed=True, layer="CONC_CUT")
            v_el.poly([
                (sx - sgn_a * 550.0, y_fd + ft_h), (sx + sgn_a * 950.0, y_fd + ft_h),
                (sx + sgn_a * 750.0, y_cap_b), (sx - sgn_a * 550.0, y_cap_b),
            ], closed=True, layer="CONC_CUT")
            # Hatched 600mm Filter Media + Retaining Wall behind abutment
            fm_p = [(sx + sgn_a * 950.0, y_fd + ft_h), (sx + sgn_a * 1750.0, y_fd + ft_h), (sx + sgn_a * 1750.0, -300.0), (sx + sgn_a * 1150.0, -300.0)]
            v_el.poly(fm_p, closed=True, layer="CONC_FINE")
            v_el.ansi31_hatch_poly(fm_p, pitch_paper=1.0)
            # Sloped Open Footing + Trapezoidal M15 PCC Rock Trench
            v_el.poly([
                (sx - 0.5 * ft_w, y_fd), (sx + 0.5 * ft_w, y_fd),
                (sx + 0.5 * ft_w, y_fd + 1000.0), (sx + 1050.0, y_fd + ft_h),
                (sx - 1050.0, y_fd + ft_h), (sx - 0.5 * ft_w, y_fd + 1000.0),
            ], closed=True, layer="CONC_CUT")
            v_el.sand_stipple_rect(sx - 0.5 * ft_w - 300.0, y_fd - 300.0, ft_w + 600.0, 300.0)
        else:
            # Wall Pier + Pier Cap + Sloped Open Footing + PCC Rock Trench!
            v_el.rect(sx - 1100.0, y_cap_b - 950.0, 2200.0, 950.0, layer="CONC_CUT")
            v_el.rect(sx - 0.5 * pw_t, y_fd + ft_h, pw_t, (y_cap_b - 950.0) - (y_fd + ft_h), layer="CONC_CUT")
            v_el.poly([
                (sx - 0.5 * ft_w, y_fd), (sx + 0.5 * ft_w, y_fd),
                (sx + 0.5 * ft_w, y_fd + 1000.0), (sx + 0.5 * pw_t + 250.0, y_fd + ft_h),
                (sx - 0.5 * pw_t - 250.0, y_fd + ft_h), (sx - 0.5 * ft_w, y_fd + 1000.0),
            ], closed=True, layer="CONC_CUT")
            v_el.sand_stipple_rect(sx - 0.5 * ft_w - 300.0, y_fd - 300.0, ft_w + 600.0, 300.0)

        # Hatched Strata Borehole Log `BH-01..BH-12` (clear of HFL on A2!)
        bx = sx + 0.5 * ft_w + v_el.p(1.2)
        bw_bh = v_el.p(1.7)
        bh_d = v_el.p(11.0)
        v_el.rect(bx, y_gl - bh_d, bw_bh, bh_d, layer="CONC_FINE")
        y_rk = y_gl - 0.45 * bh_d
        v_el.seg(bx, y_rk, bx + bw_bh, y_rk, layer="CONC_EDGE")
        v_el.ansi31_hatch_poly([(bx, y_gl - bh_d), (bx + bw_bh, y_gl - bh_d), (bx + bw_bh, y_rk), (bx, y_rk)], pitch_paper=0.9)
        y_lbl_bh = y_gl - bh_d - v_el.p(1.4) if i == n_sp else (y_gl + v_el.p(0.9))
        v_el.text(bx + 0.5 * bw_bh, y_lbl_bh, f"BH-{i+1:02d}", h_paper=1.35, layer="TEXT_BOLD", align="TC" if i == n_sp else "BC")

    # TALL UNCLUTTERED GL (`13.5mm`) & 3-DECIMAL CHAINAGE (`21.5mm`) DATUM BANDS + 7.5mm TITLE GAP!
    yb_band = min((f - frl) * 1000.0 for f in fls) - v_el.p(10.0)
    rh_gl = v_el.p(13.5)
    rh_ch = v_el.p(21.5)
    xl_hdr = -v_el.p(26.0)
    xr_hdr = L_tot + v_el.p(12.0)
    v_el.rect(xl_hdr, yb_band - rh_gl - rh_ch, xr_hdr - xl_hdr, rh_gl + rh_ch, layer="TITLE_GRID")
    v_el.seg(xl_hdr, yb_band - rh_gl, xr_hdr, yb_band - rh_gl, layer="TITLE_GRID")
    v_el.seg(-v_el.p(4.0), yb_band - rh_gl - rh_ch, -v_el.p(4.0), yb_band, layer="TITLE_GRID")
    v_el.text(0.5 * (xl_hdr - v_el.p(4.0)), yb_band - 0.5 * rh_gl, "GROUND RL (m)", h_paper=1.6, layer="TEXT_BOLD", align="MC")
    v_el.text(0.5 * (xl_hdr - v_el.p(4.0)), yb_band - rh_gl - 0.5 * rh_ch, "CHAINAGE (m)", h_paper=1.6, layer="TEXT_BOLD", align="MC")
    for i, sx in enumerate(sup_xs):
        ch_i = ch0 + sx / 1000.0
        km = int(ch_i // 1000.0)
        rem = ch_i - km * 1000.0
        v_el.seg(sx, yb_band - rh_gl - rh_ch, sx, yb_band, layer="HATCH_FINE")
        v_el.text(sx - v_el.p(1.4), yb_band - 0.5 * rh_gl, f"{gls[i]:.3f}", h_paper=1.45, align="MC", rot=90.0)
        v_el.text(sx - v_el.p(1.4), yb_band - rh_gl - 0.5 * rh_ch, f"{km}+{rem:07.3f}", h_paper=1.35, align="MC", rot=90.0)

    v_el.view_title(0.5 * L_tot, yb_band - rh_gl - rh_ch - v_el.p(7.5), f"ELEVATION ({n_sp} x {sp_len/1000.0:.2f}m = {L_tot/1000.0:.2f}m)", f"(SCALE 1:{int(sc_main)})", title_h_paper=2.6)

    # =========================================================================
    # VIEW 2: FULLY POPULATED SPLIT HALF-TOP (`A1..P5`) / HALF-BOTTOM (`P6..A2`) TWIN PARALLEL PLAN!
    # =========================================================================
    v_pl = sheet.add_viewport(
        "Split_Plan_Twin_Parallel_Proposed_And_Existing_Bridges",
        origin_paper_mm=(68.0, 276.0),
        view_scale=sc_main,
        crop_box_paper_mm=(12.0, 186.0, 622.0, 362.0),
    )
    yc_pr = 0.5 * c2c_tw if show_twin else 0.0
    yc_ex = -0.5 * c2c_tw if show_twin else 0.0
    # Extended approach road edges w/ break lines
    for yc_b, w_b in (((yc_pr, W_pr), (yc_ex, W_ex)) if show_twin else ((yc_pr, W_pr),)):
        v_pl.rect(0.0, yc_b - 0.5 * w_b, L_tot, w_b, layer="CONC_CUT" if yc_b >= 0 else "CONC_EDGE")
        v_pl.rect(-app_l, yc_b - 0.5 * w_b, app_l, w_b, layer="CONC_FINE")
        v_pl.rect(L_tot, yc_b - 0.5 * w_b, app_l, w_b, layer="CONC_FINE")
        v_pl.seg(-app_l - 6500.0, yc_b - 0.5 * w_b, -app_l, yc_b - 0.5 * w_b, layer="CONC_EDGE")
        v_pl.seg(-app_l - 6500.0, yc_b + 0.5 * w_b, -app_l, yc_b + 0.5 * w_b, layer="CONC_EDGE")
        v_pl.seg(L_tot + app_l, yc_b - 0.5 * w_b, L_tot + app_l + 6500.0, yc_b - 0.5 * w_b, layer="CONC_EDGE")
        v_pl.seg(L_tot + app_l, yc_b + 0.5 * w_b, L_tot + app_l + 6500.0, yc_b + 0.5 * w_b, layer="CONC_EDGE")
        # POPULATE HALF-TOP PLAN (`0 .. 0.5*L_tot`): 4 longitudinal girders + cross diaphragms + drainage spouts!
        for gy_o in (-4200.0, -1400.0, 1400.0, 4200.0):
            v_pl.seg(0.0, yc_b + gy_o, 0.5 * L_tot, yc_b + gy_o, layer="CONC_HIDDEN")
        for si in range(n_sp):
            if sup_xs[si + 1] <= 0.5 * L_tot + sp_len * 0.5:
                xm_s = 0.5 * (sup_xs[si] + sup_xs[si + 1])
                v_pl.seg(xm_s, yc_b - 0.42 * w_b, xm_s, yc_b + 0.42 * w_b, layer="CONC_HIDDEN")
                for dx_sp in (-6000.0, 0.0, 6000.0):
                    v_pl.circle(xm_s + dx_sp, yc_b + 0.42 * w_b, 220.0, layer="CONC_FINE")

    if show_twin:
        gap_med = c2c_tw - 0.5 * (W_pr + W_ex)
        if gap_med > 200.0:
            v_pl.rect(-app_l, -0.5 * gap_med, app_l, gap_med, layer="CONC_CUT")
            v_pl.rect(L_tot, -0.5 * gap_med, app_l, gap_med, layer="CONC_CUT")
            v_pl.text(-0.5 * app_l, 0.0, "MEDIAN WALL", h_paper=1.2, align="MC", rot=90.0)
        v_pl.dim_v(-12500.0, yc_pr - 0.5 * W_pr, yc_pr + 0.5 * W_pr, 0.0)
        v_pl.dim_v(-12500.0, yc_ex - 0.5 * W_ex, yc_ex + 0.5 * W_ex, 0.0)
        v_pl.dim_v(L_tot + 11000.0, yc_ex, yc_pr, L_tot)

    # HALF-BOTTOM PLAN (`0.5*L_tot .. L_tot`): Stadium semicircular cutwaters (`R=625`) + hipped footing diagonals + outer dotted PCC trench on BOTH Proposed & Existing!
    v_pl.centerline(0.5 * L_tot, yc_pr + 0.5 * W_pr + v_pl.p(7.5), 0.5 * L_tot, yc_ex - 0.5 * W_ex - v_pl.p(7.5))
    for i, sx in enumerate(sup_xs):
        lbl = "A1" if i == 0 else ("A2" if i == n_sp else f"P{i}")
        v_pl.oval_grid_bubble(sx, yc_pr + 0.5 * W_pr + v_pl.p(6.8), lbl, rx_paper=3.4, ry_paper=2.1)
        if sx >= 0.5 * L_tot - 1.0 and 0 < i < n_sp:
            for yc_b in ((yc_pr, yc_ex) if show_twin else (yc_pr,)):
                # Outer dotted PCC trench + Hipped Footing w/ 4 corner diagonals!
                fw_y = pw_l + 4750.0
                v_pl.rect(sx - 0.5 * ft_w - 400.0, yc_b - 0.5 * fw_y - 400.0, ft_w + 800.0, fw_y + 800.0, layer="CONC_HIDDEN")
                v_pl.rect(sx - 0.5 * ft_w, yc_b - 0.5 * fw_y, ft_w, fw_y, layer="CONC_EDGE")
                # Stadium Wall Pier with semicircular R=625 cutwaters!
                r_cw = 0.5 * pw_t
                h_str = 0.5 * pw_l - r_cw
                pts_st = []
                for k in range(13):
                    a = math.radians(180.0 * k / 12.0)
                    pts_st.append((sx + r_cw * math.cos(a), yc_b + h_str + r_cw * math.sin(a)))
                for k in range(13):
                    a = math.radians(180.0 + 180.0 * k / 12.0)
                    pts_st.append((sx + r_cw * math.cos(a), yc_b - h_str + r_cw * math.sin(a)))
                v_pl.poly(pts_st, closed=True, layer="CONC_CUT")
                for sgnx in (-1.0, 1.0):
                    for sgny in (-1.0, 1.0):
                        v_pl.seg(sx + sgnx * 0.5 * ft_w, yc_b + sgny * 0.5 * fw_y, sx + sgnx * r_cw, yc_b + sgny * h_str, layer="CONC_FINE")

    # Section `1-1` Cut Arrows on BOTH bridges + Hatched `300mm THK. STONE PITCHING` Quadrant Aprons on BOTH top & bottom edges at A1 & A2!
    x_sec1 = sup_xs[min(3, n_sp - 1)]
    v_pl.section_cut_arrow(x_sec1, yc_pr + 0.5 * W_pr + v_pl.p(3.2), "1", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.4)
    v_pl.section_cut_arrow(x_sec1, yc_ex - 0.5 * W_ex - v_pl.p(3.2), "1", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.4)
    r_cone = 7800.0
    for sgn_x, x_ab in ((-1.0, 0.0), (1.0, L_tot)):
        for sgn_y, y_edge in ((1.0, yc_pr + 0.5 * W_pr), (-1.0, yc_ex - 0.5 * W_ex)):
            arc_c = [(x_ab + sgn_x * r_cone * math.cos(math.radians(90.0 * k / 12.0)), y_edge + sgn_y * r_cone * math.sin(math.radians(90.0 * k / 12.0))) for k in range(13)]
            cone_p = [(x_ab, y_edge)] + arc_c
            v_pl.poly(cone_p, closed=True, layer="CONC_FINE")
            v_pl.ansi31_hatch_poly(cone_p, pitch_paper=1.5)

    v_pl.text(0.25 * L_tot, yc_ex - 0.5 * W_ex - v_pl.p(6.0), "HALF TOP PLAN <---", h_paper=1.95, layer="TEXT_BOLD", align="TC")
    v_pl.text(0.75 * L_tot, yc_ex - 0.5 * W_ex - v_pl.p(6.0), "---> HALF BOTTOM PLAN (PIERS & FOOTINGS)", h_paper=1.95, layer="TEXT_BOLD", align="TC")
    v_pl.view_title(0.5 * L_tot, yc_ex - 0.5 * W_ex - v_pl.p(10.5), "GENERAL ARRANGEMENT PLAN", f"(SCALE 1:{int(sc_main)})", title_h_paper=2.6)

    # =========================================================================
    # VIEW 3A: TWIN-BRIDGE `SECTION 1-1` (`1:150` — Proposed + Existing, True Bulb Girders on Bearings/Pedestals, Tapered Pier Cap, Cutwater Pier, `1000+900=1900` Footing!)
    # & NEW VIEW 3B: `PART ELEVATION` (`1:150` — `2200` Cap, `1250` Pier, `6000` Footing, `1900` Depth, `PCC FILLING`!)
    # =========================================================================
    v_pr = sheet.add_viewport(
        "Section_1_1_Twin_Bridges_And_Part_Elevation",
        origin_paper_mm=(162.0, 148.0),
        view_scale=150.0,
        crop_box_paper_mm=(12.0, 46.0, 622.0, 184.0),
    )

    def _draw_bridge_xsec(ox: float, w_b: float, is_prop: bool) -> None:
        # Deck slab + 2.5% crossfall + 65mm WC + 500mm NJ Crash Barriers!
        v_pr.poly([(ox - 0.5 * w_b, -250.0), (ox + 0.5 * w_b, -250.0), (ox + 0.5 * w_b, 0.0), (ox - 0.5 * w_b, 0.0)], closed=True, layer="CONC_CUT" if is_prop else "CONC_EDGE")
        for sgn in (-1.0, 1.0):
            xo = ox + sgn * 0.5 * w_b
            v_pr.poly([(xo, 0.0), (xo - sgn * 500.0, 0.0), (xo - sgn * 320.0, cb_h), (xo, cb_h)], closed=True, layer="CONC_CUT" if is_prop else "CONC_FINE")
        # 4 Bulb Girders (`1940` deep) seated on Bearings + Pedestals!
        for gx_o in (-4200.0, -1400.0, 1400.0, 4200.0):
            gx = ox + gx_o
            v_pr.poly([
                (gx - 312.0, -2190.0), (gx + 312.0, -2190.0), (gx + 312.0, -1940.0), (gx + 162.0, -1790.0),
                (gx + 162.0, -400.0), (gx + 400.0, -250.0), (gx - 400.0, -250.0),
                (gx - 162.0, -400.0), (gx - 162.0, -1790.0), (gx - 312.0, -1940.0),
            ], closed=True, layer="CONC_CUT" if is_prop else "CONC_EDGE")
            v_pr.rect(gx - 220.0, -2340.0, 440.0, 150.0, layer="BEARING_STEEL")
            v_pr.rect(gx - 360.0, -2640.0, 720.0, 300.0, layer="CONC_EDGE")
        # Tapered `10500` Pier Cap (`600+600`) w/ Seismic Arrestors + `625|5000|625` Cutwater Wall Pier + `11000` Sloped Footing (`1000+900=1900`) + PCC wedges!
        v_pr.poly([
            (ox - 5250.0, -2640.0), (ox - 4750.0, -2640.0), (ox - 4750.0, -2300.0), (ox - 5250.0, -2300.0),
            (ox - 5250.0, -3240.0), (ox - 3125.0, -3840.0), (ox + 3125.0, -3840.0), (ox + 5250.0, -3240.0),
            (ox + 5250.0, -2300.0), (ox + 4750.0, -2300.0), (ox + 4750.0, -2640.0), (ox + 5250.0, -2640.0),
        ], closed=True, layer="CONC_CUT" if is_prop else "CONC_EDGE")
        v_pr.rect(ox - 3125.0, -11550.0, 6250.0, 7710.0, layer="CONC_CUT" if is_prop else "CONC_EDGE")
        v_pr.seg(ox - 2500.0, -11550.0, ox - 2500.0, -3840.0, layer="CONC_FINE")
        v_pr.seg(ox + 2500.0, -11550.0, ox + 2500.0, -3840.0, layer="CONC_FINE")
        # `11000` Sloped Footing (`1000` bottom + `900` slope = `1900` total depth!) + `PCC FILLING` wedges!
        v_pr.poly([
            (ox - 5500.0, -13450.0), (ox + 5500.0, -13450.0), (ox + 5500.0, -12450.0),
            (ox + 3125.0, -11550.0), (ox - 3125.0, -11550.0), (ox - 5500.0, -12450.0),
        ], closed=True, layer="CONC_CUT" if is_prop else "CONC_EDGE")
        v_pr.sand_stipple_rect(ox - 6100.0, -13750.0, 12200.0, 300.0)
        v_pr.text(ox, 2850.0, "PROPOSED BRIDGE" if is_prop else "EXISTING BRIDGE", h_paper=1.8, layer="TEXT_BOLD", align="BC")

    _draw_bridge_xsec(0.0, W_pr, True)
    if show_twin:
        _draw_bridge_xsec(c2c_tw, W_ex, False)
        v_pr.dim_h(0.0, c2c_tw, 2100.0, cb_h, suffix="C/C")
    v_pr.seg(-7500.0, -8450.0, (c2c_tw + 7500.0 if show_twin else 7500.0), -8450.0, layer="CONC_EDGE")  # GL 39.050
    v_pr.seg(-7500.0, -11950.0, (c2c_tw + 7500.0 if show_twin else 7500.0), -11950.0, layer="CONC_HIDDEN")  # Min 1500 rock socket top
    v_pr.level_flag(-6200.0, -7600.0, -8450.0, "G.L. 39.050", h_paper=1.55)
    v_pr.level_flag(-6200.0, -7600.0, -13450.0, "F.L. 34.050", h_paper=1.55)
    v_pr.dim_h(-0.5 * W_pr, 0.5 * W_pr, 1300.0, cb_h)
    v_pr.dim_v(-6800.0, -13450.0, -12450.0, -5500.0)
    v_pr.dim_v(-6800.0, -12450.0, -11550.0, -5500.0)
    v_pr.dim_v(-7800.0, -13450.0, -11950.0, -5500.0, suffix="MIN ROCK")
    v_pr.view_title(0.5 * c2c_tw if show_twin else 0.0, -14800.0, "SECTION 1-1 (TWIN PARALLEL BRIDGES AT PIER)", "(SCALE 1:150)", title_h_paper=2.3)

    # NEW VIEW 3B: `PART ELEVATION` (`ox_pe = 33500`, `2200` Cap, `1250` Wall Pier, `2375|1250|2375 = 6000` Footing, `1000+900 = 1900`, `PCC FILLING`!)
    ox_pe = 34500.0
    v_pr.rect(ox_pe - 1100.0, -3840.0, 2200.0, 1200.0, layer="CONC_CUT")
    v_pr.rect(ox_pe - 625.0, -11550.0, 1250.0, 7710.0, layer="CONC_CUT")
    v_pr.poly([
        (ox_pe - 3000.0, -13450.0), (ox_pe + 3000.0, -13450.0), (ox_pe + 3000.0, -12450.0),
        (ox_pe + 625.0, -11550.0), (ox_pe - 625.0, -11550.0), (ox_pe - 3000.0, -12450.0),
    ], closed=True, layer="CONC_CUT")
    v_pr.sand_stipple_rect(ox_pe - 3400.0, -13750.0, 6800.0, 300.0)
    v_pr.dim_h(ox_pe - 1100.0, ox_pe + 1100.0, -2100.0, -2640.0)
    v_pr.dim_h(ox_pe - 625.0, ox_pe + 625.0, -7600.0, -7600.0)
    v_pr.dim_h(ox_pe - 3000.0, ox_pe - 625.0, -14350.0, -13450.0)
    v_pr.dim_h(ox_pe - 625.0, ox_pe + 625.0, -14350.0, -13450.0)
    v_pr.dim_h(ox_pe + 625.0, ox_pe + 3000.0, -14350.0, -13450.0)
    v_pr.dim_v(ox_pe + 3800.0, -13450.0, -12450.0, ox_pe + 3000.0)
    v_pr.dim_v(ox_pe + 3800.0, -12450.0, -11550.0, ox_pe + 3000.0)
    v_pr.view_title(ox_pe, -14800.0, "PART ELEVATION (WALL PIER)", "(SCALE 1:150)", title_h_paper=2.3)

    # =========================================================================
    # VIEW 4: VARIABLE GEOTECHNICAL SCHEDULE (`SBC 49..119 T/m²`) & COMPLETE 8-NOTE CONSULTANT SPEC (Right Column)
    # =========================================================================
    bh_rows = [
        [f"BH-{i+1:02d}", ("A1" if i == 0 else ("A2" if i == n_sp else f"P{i}")), f"{gls[i]:.3f}", f"{fls[i]:.3f}", f"{sbcs[i]:.0f} T/m2", "WEATHERED SANDSTONE"]
        for i in range(min(12, n_sp + 1))
    ]
    yb_bh = sheet.draw_data_table(
        630.0,
        572.0,
        "GEOTECHNICAL BOREHOLE & FOUNDING LEVEL SCHEDULE",
        ["BORE\nNO.", "SUPP.", "BED RL\n(m)", "FOUND.\nRL (m)", "SAFE SBC\n(T/m2)", "FOUNDING STRATA"],
        [20.0, 17.0, 24.0, 24.0, 26.0, 85.0],
        bh_rows,
        row_h_mm=5.2,
        hdr_h_mm=9.5,
        h_txt=1.55,
        register_view_id="Geotechnical_Borehole_Schedule",
    )
    sheet.draw_notes_block(
        630.0,
        yb_bh - 13.0,
        [
            "ALL DIMENSIONS ARE IN MILLIMETRES AND ALL LEVELS / CHAINAGES ARE IN METERS UNLESS OTHERWISE SPECIFIED.",
            "DESIGN LIVE LOADING: 2 LANES OF IRC CLASS 'A' OR 1 LANE OF IRC CLASS 70R (WHEELED/TRACKED) WHICHEVER PRODUCES WORST EFFECT PER IRC:6.",
            "CONCRETE GRADES (IRC:112): LEVELLING PCC = M15, OPEN FOOTINGS / PIER / ABUTMENT = M35, PIER/ABUTMENT CAP & PEDESTALS = M40, SUPERSTRUCTURE GIRDERS & DECK = M40, CRASH BARRIER = M40.",
            f"ALL OPEN FOUNDATIONS SHALL BE SOCKETED MINIMUM {sock_h/1000.0:.1f}m INTO SOUND WEATHERED ROCK WITH M15 PCC TRENCH FILLING AROUND FOOTING PERIMETER.",
            "TWIN-BRIDGE SAFETY RULE: PROPOSED BRIDGE FOUNDATION LEVEL SHALL NOT BE HIGHER THAN THE ADJACENT EXISTING BRIDGE FOUNDATION LEVEL AT ANY SUPPORT.",
            "SEISMIC ARRESTOR BLOCKS SHALL BE PROVIDED ON ALL PIER & ABUTMENT CAPS PER IRC:6 SEISMIC ZONE REQUIREMENTS.",
            "DRAINAGE SPOUTS @ 5000mm C/C, STAGGERED 100mm DIA WEEP HOLES @ 1000mm C/C & 600mm GRANULAR FILTER MEDIA BEHIND ABUTMENTS PER IRC:78 APPENDIX-6.",
            "IF ACTUAL EXCAVATED FOUNDING STRATA DIFFERS FROM BOREHOLE SCHEDULE ABOVE, IMMEDIATELY NOTIFY STRUCTURAL CONSULTANT BEFORE CONCRETING.",
        ],
        max_chars=58,
        line_step_mm=3.65,
        h_txt=1.68,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-TBM-MAJ-11"
    tb["sheet_title"] = f"MULTI-SPAN MAJOR BRIDGE GENERAL ARRANGEMENT\n({n_sp} x {sp_len/1000.0:.2f}m = {L_tot/1000.0:.2f}m) WITH BOREHOLE LOGS & TWIN PLAN"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized Sheet 11 (Multi-Span Major Bridge GAD with Borehole Logs)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="11_RCC_TGirder_MultiSpan_Major_Bridge_GAD_With_Borelogs_And_WallPiers")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_multispan_major_bridge_gad(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
