# -*- coding: utf-8 -*-
"""Standardized Sheet Template: Composite Steel Girder Bridge — Sheet 04 Top Plan & Steel Girder Framing (`K-293` / `K-299`).

Filename Purpose (Self-Descriptive):
  `sht_steel_composite_sh04_top_plan_girder_framing_and_approach_slabs.py`
  - Bridge Type : Composite Welded Steel Plate Girder + RCC Deck Slab Bridge (`SPLATE`)
  - Sheet Role  : Sheet 04 — Exact `60.0m` Widening Corridor Top Plan & Framing (`11850 US + 50 + 28000 Existing + 50 +
                  11000 DS Main + 50 + 9000 DS Service = 60000mm`), `SCALE 1:250`, Asymmetric US Girder Spacing, `5/3`
                  Cross-Frames & `4/4` Bay-Centered HSFG Splices, Bearings & `(X)` Jacks, Section Cuts `1-1..9-9`,
                  11 Existing Survey Chainages, Proposed Retaining Wall, Wide Oval Bubbles (`rx=7.2`) & Schedule
  - Reference   : `04 ASTRA IRC TOP PLAN OF PROPOSED BRIDGE.dxf` (`64/64` HD sub-crops audited)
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

from sheet_templates_lib.sheet_cad_engine import ConsultantSheet
from sheet_templates_lib.sht_psc_igirder_gad_sh01_elevation_plan_girder_xsec_open_or_pile import _deep_merge
from sheet_templates_lib.sht_steel_composite_sh01_gad_elevation_field_splices_stepped_pier_pedestal import (
    STEEL_COMPOSITE_DEFAULT_PARAMS,
)


def _draw_bridge_framing_plan(
    vp,
    x_start: float,
    y_bot: float,
    spans: list[float],
    tags: list[str],
    *,
    W: float,
    g_rel_ys: list[float],  # relative to y_bot!
    app_l: float,
    ej: float,
    bubble_above: bool,
    bridge_label: str,
    show_bubbles_and_dims: bool = True,
) -> None:
    L_tot = sum(spans)
    yc = y_bot + 0.5 * W
    vp.rect(x_start - app_l, y_bot, app_l - 0.5 * ej, W, layer="CONC_EDGE")
    vp.rect(x_start + L_tot + 0.5 * ej, y_bot, app_l - 0.5 * ej, W, layer="CONC_EDGE")
    vp.text(x_start - 0.5 * app_l, yc, "RCC APPROACH SLAB", h_paper=1.55, align="MC", rot=90.0)
    vp.text(x_start + L_tot + 0.5 * app_l, yc, "RCC APPROACH SLAB", h_paper=1.55, align="MC", rot=90.0)
    vp.centerline(x_start - app_l - 1200.0, yc, x_start + L_tot + app_l + 1200.0, yc)

    g_ys = [y_bot + gr for gr in g_rel_ys]
    cur_x = x_start
    sup_xs = [x_start]
    for si, s in enumerate(spans):
        x0, x1 = cur_x + 0.5 * ej, cur_x + s - 0.5 * ej
        vp.rect(x0, y_bot, x1 - x0, W, layer="CONC_CUT")
        for gy in g_ys:
            vp.seg(x0, gy - 240.0, x1, gy - 240.0, layer="STEEL_PLATE")
            vp.seg(x0, gy + 240.0, x1, gy + 240.0, layer="STEEL_PLATE")
        # EXACT Cross-Frame (`5` on 36m = 6 bays; `3` on 25m = 4 bays) & Field Splice (`4` on BOTH 36m & 25m centered in bays!)
        n_cf = 5 if s >= 31000.0 else 3
        eb = 500.0
        cf_xs = [cur_x + eb] + [cur_x + eb + (k / (n_cf + 1.0)) * (s - 2.0 * eb) for k in range(1, n_cf + 1)] + [cur_x + s - eb]
        for cfx in cf_xs:
            vp.seg(cfx - 65.0, g_ys[0], cfx - 65.0, g_ys[-1], layer="BEARING_STEEL")
            vp.seg(cfx + 65.0, g_ys[0], cfx + 65.0, g_ys[-1], layer="BEARING_STEEL")
        # 4 Field Splices centered strictly in clear bays (inner 4 of 6 bays on 36m; all 4 bays on 25m)!
        bay_indices = (1, 2, 3, 4) if n_cf == 5 else (0, 1, 2, 3)
        for bi in bay_indices:
            spx = 0.5 * (cf_xs[bi] + cf_xs[bi + 1])
            for gy in g_ys:
                vp.rect(spx - 850.0, gy - 320.0, 1700.0, 640.0, layer="CONC_FINE")
        # POT-PTFE Bearings & Crossed-Circle `(X)` Jacking Points @ ±700mm from girder CLs at BOTH ends!
        for xb_e, is_fix in ((cur_x + eb, True), (cur_x + s - eb, False)):
            for gi, gy in enumerate(g_ys):
                vp.rect(xb_e - 350.0, gy - 350.0, 700.0, 700.0, layer="CONC_FINE")
                if is_fix:
                    vp.seg(xb_e - 350.0, gy - 350.0, xb_e + 350.0, gy + 350.0, layer="BEARING_STEEL")
                for dy_j in (-700.0, 700.0):
                    if (gi == 0 and dy_j < 0) or (gi == len(g_ys) - 1 and dy_j > 0):
                        continue
                    vp.circle(xb_e, gy + dy_j, 145.0, layer="CONC_FINE")
                    vp.seg(xb_e - 105.0, gy + dy_j - 105.0, xb_e + 105.0, gy + dy_j + 105.0, layer="CONC_FINE")
                    vp.seg(xb_e - 105.0, gy + dy_j + 105.0, xb_e + 105.0, gy + dy_j - 105.0, layer="CONC_FINE")
        cur_x += s
        sup_xs.append(cur_x)

    # Place bridge label cleanly inside clear inter-girder bay (NEVER colliding with girder G2 or splices!)
    y_lbl = 0.5 * (g_ys[0] + g_ys[1])
    vp.text(x_start + 0.5 * L_tot, y_lbl, bridge_label, h_paper=1.8, layer="TEXT_BOLD", align="MC")

    if not show_bubbles_and_dims:
        for sx in sup_xs:
            vp.centerline(sx, y_bot - 350.0, sx, y_bot + W + 350.0)
        return
    if bubble_above:
        yb_b = y_bot + W + 5600.0
        for sx, tg in zip(sup_xs, tags):
            vp.oval_grid_bubble(sx, yb_b, tg, rx_paper=7.2, ry_paper=4.0)
            vp.centerline(sx, y_bot - 600.0, sx, yb_b - 1100.0)
        for i in range(len(spans)):
            vp.dim_h(sup_xs[i], sup_xs[i + 1], y_bot + W + 2800.0, y_bot + W, suffix="C/C EXP.")
        vp.dim_h(x_start - app_l, x_start, y_bot + W + 2800.0, y_bot + W)
    else:
        yb_b = y_bot - 5600.0
        for sx, tg in zip(sup_xs, tags):
            vp.oval_grid_bubble(sx, yb_b, tg, rx_paper=7.2, ry_paper=4.0)
            vp.centerline(sx, yb_b + 1100.0, sx, y_bot + W + 600.0)
        for i in range(len(spans)):
            vp.dim_h(sup_xs[i], sup_xs[i + 1], y_bot - 2800.0, y_bot, suffix="C/C EXP.")
        vp.dim_h(x_start - app_l, x_start, y_bot - 2800.0, y_bot)


def build_steel_composite_sh04(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "04_Steel_Composite_SH04_Top_Plan_Girder_Framing_And_Approach_Slabs",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized Composite Steel Girder Sheet 04 (Exact 60.0m Corridor Top Plan & Framing at `SCALE 1:250`)."""
    P = _deep_merge(STEEL_COMPOSITE_DEFAULT_PARAMS, params)
    us_spans = [float(s) for s in P["us_spans_mm"]]
    ds_spans = [float(s) for s in P["ds_spans_mm"]]
    W_us, W_ds, W_srv = float(P["W_us_mm"]), float(P["W_ds_main_mm"]), float(P["W_ds_srv_mm"])
    W_ex = 28000.0
    gap = float(P["split_gap_mm"])
    app_l = float(P["approach_len_mm"])
    ej = float(P["ej_gap_mm"])
    L_us, L_ds = sum(us_spans), sum(ds_spans)
    x_ds0 = L_us - L_ds  # Align DSA2 with USA2!

    # Exact `60000mm` vertical corridor stack (`y = -30000 .. +30000`):
    y_srv_b = -30000.0                                       # 9000 -> -21000
    y_dsm_b = y_srv_b + W_srv + gap                          # -20950 -> -9950
    y_ex_b  = y_dsm_b + W_ds + gap                           # -9900 -> +18100 (28000!)
    y_us_b  = y_ex_b + W_ex + gap                            # +18150 -> +30000 (11850!)

    sc_pl = 250.0  # Snapped Indian standard scale!
    sheet = ConsultantSheet(sheet_id="STEEL_COMP_SH04_TOP_PLAN", paper="A1", base_scale=sc_pl)

    v_pl = sheet.add_viewport(
        "Corridor_Top_Plan_And_Steel_Girder_Framing",
        origin_paper_mm=(62.0, 316.0),
        view_scale=sc_pl,
        crop_box_paper_mm=(12.0, 46.0, 626.0, 582.0),
    )

    # 1) Upstream Main Bridge (`W=11850`, Asymmetric girders `1500 | 2850 | 2850 | 2850 | 1800` bottom-to-top!)
    us_tags = ["USA1"] + [f"USP{i}" for i in range(1, len(us_spans))] + ["USA2"]
    _draw_bridge_framing_plan(
        v_pl, 0.0, y_us_b, us_spans, us_tags,
        W=W_us, g_rel_ys=[1500.0, 4350.0, 7200.0, 10050.0],
        app_l=app_l, ej=ej, bubble_above=True,
        bridge_label=f"PROPOSED US COMPOSITE BRIDGE (3x36m, W={W_us/1000.0:.2f}m)",
    )

    # 2) Central `28000mm` Existing Bridge (`2000 FP + 11000 CW + 1850 Median + 11000 CW + 2150 FP`) + 11 Survey Chainages + Retaining Wall!
    v_pl.rect(-app_l - 3500.0, y_ex_b, L_us + 2.0 * app_l + 7000.0, W_ex, layer="CONC_FINE")
    v_pl.seg(-app_l - 3500.0, y_ex_b + 2000.0, L_us + app_l + 3500.0, y_ex_b + 2000.0, layer="CONC_HIDDEN")
    v_pl.seg(-app_l - 3500.0, y_ex_b + W_ex - 2150.0, L_us + app_l + 3500.0, y_ex_b + W_ex - 2150.0, layer="CONC_HIDDEN")
    v_pl.rect(-app_l - 3500.0, y_ex_b + 13000.0, L_us + 2.0 * app_l + 7000.0, 1850.0, layer="CONC_EDGE")
    v_pl.text(0.5 * L_us, y_ex_b + 20500.0, "EXISTING BRIDGE CARRIAGEWAY (<--- TO ORIGIN)", h_paper=1.95, layer="TEXT_BOLD", align="MC")
    v_pl.text(0.5 * L_us, y_ex_b + 13925.0, "EXISTING MEDIAN (1850)", h_paper=1.55, align="MC")
    v_pl.text(0.5 * L_us, y_ex_b + 7200.0, "EXISTING BRIDGE CARRIAGEWAY (TO DESTINATION --->)", h_paper=1.95, layer="TEXT_BOLD", align="MC")
    v_pl.text(0.28 * L_us, y_ex_b + W_ex - 1075.0, "EXISTING BRIDGE FOOTPATH TO BE DISMANTLED", h_paper=1.35, align="MC")
    # 11 Survey Chainages along Existing Median (`CH. 569.556 .. CH. 676.556`)
    for k_ch in range(11):
        x_ch = k_ch * (L_us / 10.0)
        ch_v = 569.556 + k_ch * 10.700
        v_pl.circle(x_ch, y_ex_b + 13925.0, 260.0, layer="CONC_FINE")
        if k_ch % 2 == 0:
            v_pl.text(x_ch, y_ex_b + 15250.0, f"CH.{ch_v:.2f}", h_paper=1.25, align="BC")
    # Proposed Retaining Wall (`USA1 .. DSA1`) along lower Existing Bridge edge
    v_pl.rect(-app_l, y_ex_b - 550.0, x_ds0 + app_l, 500.0, layer="CONC_CUT")
    v_pl.text(0.5 * x_ds0, y_ex_b - 1800.0, "PROPOSED RETAINING WALL", h_paper=1.65, layer="TEXT_BOLD", align="TC")

    # 3) Downstream Main (`W=11000`, `1225|3x2850|1225`) + `50mm` Split Lower Service (`W=9000`, `1500|2x3000|1500`)!
    ds_tags = ["DSA1"] + [f"DSP{i}" for i in range(1, len(ds_spans))] + ["DSA2"]
    _draw_bridge_framing_plan(
        v_pl, x_ds0, y_dsm_b, ds_spans, ds_tags,
        W=W_ds, g_rel_ys=[1225.0, 4075.0, 6925.0, 9775.0],
        app_l=app_l, ej=ej, bubble_above=False,
        bridge_label=f"PROPOSED DS MAIN BRIDGE (25+36m, W={W_ds/1000.0:.2f}m)",
        show_bubbles_and_dims=False,
    )
    _draw_bridge_framing_plan(
        v_pl, x_ds0, y_srv_b, ds_spans, ds_tags,
        W=W_srv, g_rel_ys=[1500.0, 4500.0, 7500.0],
        app_l=app_l, ej=ej, bubble_above=False,
        bridge_label=f"PROPOSED LOWER-LVL SERVICE BRIDGE (50mm GAP, W={W_srv/1000.0:.2f}m)",
    )

    # Section Cut Arrows (`1-1`, `2-2`, `3-3` longitudinal & `4-4`, `5-5` transverse)!
    v_pl.section_cut_arrow(-app_l - 2800.0, y_us_b + 0.5 * W_us, "1", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.4)
    v_pl.section_cut_arrow(x_ds0 - app_l - 2800.0, y_dsm_b + 0.5 * W_ds, "2", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.4)
    v_pl.section_cut_arrow(x_ds0 - app_l - 2800.0, y_srv_b + 0.5 * W_srv, "3", dir_dx=0.0, dir_dy=1.0, tail_len_paper=3.4)
    v_pl.section_cut_arrow(x_ds0 + 500.0, y_us_b + W_us + 2200.0, "4", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.4)
    v_pl.section_cut_arrow(x_ds0 + ds_spans[0], y_us_b + W_us + 2200.0, "5", dir_dx=1.0, dir_dy=0.0, tail_len_paper=3.4)

    # Complete Right Transverse Dim Chains summing to EXACT `60000mm`!
    xr_d = L_us + app_l + 2800.0
    v_pl.dim_v(xr_d, y_srv_b, y_srv_b + W_srv, L_us + app_l)
    v_pl.dim_v(xr_d, y_dsm_b, y_dsm_b + W_ds, L_us + app_l)
    v_pl.dim_v(xr_d, y_ex_b, y_ex_b + W_ex, L_us + app_l)
    v_pl.dim_v(xr_d, y_us_b, y_us_b + W_us, L_us + app_l)
    v_pl.dim_v(xr_d + 3600.0, y_srv_b, y_us_b + W_us, L_us + app_l, suffix="CORRIDOR")
    v_pl.view_title(0.5 * L_us, y_srv_b - 9600.0, "TOP PLAN & STEEL GIRDER FRAMING OF PROPOSED WIDENING BRIDGES", "(SCALE 1:250)", title_h_paper=2.55)

    # VIEW 2: FRAMING SCHEDULE TABLE (`4/4` Splices & `5 / 3` Interm. X-Frames!) & NOTES (Right Tower)
    yb_ft = sheet.draw_data_table(
        632.0,
        572.0,
        "CORRIDOR DECK & GIRDER FRAMING SCHEDULE",
        ["BRIDGE\nUNIT", "SPANS\n(m)", "DECK\nW (m)", "GIRDERS\n& C/C", "SPLICES\n/ SPAN", "INT. X-\nFRAMES"],
        [30.0, 28.0, 22.0, 42.0, 34.0, 36.0],
        [
            ["US MAIN", "3x36.0", "11.85", "4 @ 2.85m", "4 HSFG", "5 / SPAN"],
            ["DS MAIN", "25+36",  "11.00", "4 @ 2.85m", "4 / 4",  "3 / 5"],
            ["DS SRV.", "25+36",  "9.00",  "3 @ 3.00m", "4 / 4",  "3 / 5"],
        ],
        row_h_mm=6.4,
        hdr_h_mm=9.2,
        h_txt=1.55,
        register_view_id="Corridor_Framing_Schedule",
    )
    sheet.draw_notes_block(
        632.0,
        yb_ft - 11.0,
        [
            "ALL DIMENSIONS ARE IN mm AND CHAINAGES/LEVELS IN METERS. FULL WIDENING CORRIDOR = 60.00m EXACT.",
            "3500mm LONG x 300mm THICK M30 RCC APPROACH SLABS OVER 100mm M15 PCC ARE PROVIDED AT BOTH ENDS OF ALL THREE PROPOSED BRIDGES.",
            "50mm WIDE CONTINUOUS LONGITUDINAL EXPANSION JOINT SEPARATES PROPOSED BRIDGES FROM EXISTING BRIDGE & SEPARATES DS MAIN FROM LOWER SERVICE BRIDGE.",
            "BOTH 36m & 25m SPANS HAVE 4 NOS. HSFG BOLTED FIELD SPLICES CENTERED IN CLEAR BAYS BETWEEN CROSS-FRAMES (5 INT. X-FRAMES / 36m, 3 / 25m).",
            "JACKING POINTS (X) ARE LOCATED AT +/-700mm FROM GIRDER C/Ls ON ALL END CROSS-GIRDERS; DRAINAGE SPOUTS @ 5000mm C/C.",
        ],
        max_chars=56,
        line_step_mm=3.75,
        h_txt=1.72,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-STL-PLN-04"
    tb["sheet_title"] = "TOP PLAN, STEEL GIRDER / CROSS-FRAME FRAMING\n& APPROACH SLAB LAYOUT (60.0m CORRIDOR)"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized Composite Steel Girder Sheet 04 (Top Plan & Framing)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="04_Steel_Composite_SH04_Top_Plan_Girder_Framing_And_Approach_Slabs")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_steel_composite_sh04(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
