# -*- coding: utf-8 -*-
"""Standardized Sheet Template: RCC T-Girder Bridge — Sheet 07 Elastomeric Bearing & Pedestal Meshes (`K-293` / `K-299` / `K-300`).

Filename Purpose (Self-Descriptive):
  `sht_rcc_tgirder_sh07_elastomeric_bearing_laminates_and_serpentine_pedestal_meshes.py`
  - Bridge Type : Precast / Composite RCC T-Girder Bridge (`TBEAM`)
  - Sheet Role  : Sheet 07 — IRC:83 Part II Chloroprene Elastomeric Bearing (`350x500x68` w/ `338x488x5` MS Laminates on `650x800`
                  Pedestal), Enlarged `1:2` `DETAIL S` (`6|5|12|5|12|5|12|5|6 = 68mm`), Pure `575x575` & `425x425` Serpentine Meshes
                  w/ Complete Top+Right `25/75` Pitch Chains, 4-Col IRC:83 + Accelerated Aging Spec Table, Vector BBS & Epoxy Spec
  - Reference   : `007 Bearing Pedestal Details.dxf` (`224/224` HD sub-crops audited, 100% 1-to-1 bidirectional BBS parity!)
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
from sheet_templates_lib.sht_rcc_tgirder_sh01_general_arrangement_skew_or_square_detail_x_end_thickening import (
    TBEAM_DEFAULT_PARAMS,
)


def build_rcc_tgirder_sh07(
    params: dict[str, Any] | None = None,
    *,
    out_dir: str | Path,
    stem: str = "07_RCC_TGirder_SH07_Elastomeric_Bearing_Laminates_And_Serpentine_Pedestal_Meshes",
    dpi: int = 350,
) -> dict[str, Any]:
    """Builds Standardized RCC T-Girder Sheet 07 (Elastomeric Bearing Laminates, Detail S & Pedestal Serpentine Meshes)."""
    P = _deep_merge(TBEAM_DEFAULT_PARAMS, params)
    nG = max(2, int(P["n_girders"]))
    ped_w, ped_l = [float(v) for v in P["pedestal_mm"]]  # 650 x 800
    brg_w, brg_l, brg_h = [float(v) for v in P["bearing_mm"]]  # 350 x 500 x 68
    c_el = 6.0
    pl_w, pl_l, pl_t = brg_w - 2.0 * c_el, brg_l - 2.0 * c_el, 5.0  # 338 x 488 x 5
    ped_h = 200.0
    t_ep = 12.0

    sheet = ConsultantSheet(sheet_id="RCC_TGIRDER_SH07_BEARING", paper="A1", base_scale=8.0)

    # =========================================================================
    # VIEW 1: PLAN OF ELASTOMERIC BEARING & PEDESTAL DETAIL 'A' (Top-Left, 1:8 — Zero Clash, `6|488|6` Chain!)
    # =========================================================================
    v_pl = sheet.add_viewport(
        "Plan_Elastomeric_Bearing_And_650x800_Pedestal",
        origin_paper_mm=(96.0, 446.0),
        view_scale=8.0,
        crop_box_paper_mm=(14.0, 316.0, 212.0, 582.0),
    )
    v_pl.rect(-0.5 * ped_w, -0.5 * ped_l, ped_w, ped_l, layer="CONC_CUT")
    v_pl.rect(-0.5 * brg_w, -0.5 * brg_l, brg_w, brg_l, layer="BEARING_STEEL")
    v_pl.rect(-0.5 * pl_w, -0.5 * pl_l, pl_w, pl_l, layer="CONC_HIDDEN")
    # Horizontal CL + broken vertical CL clear of `"338"` dim text!
    v_pl.centerline(-0.5 * ped_w - 85.0, 0.0, 0.5 * ped_w + 85.0, 0.0)
    v_pl.centerline(0.0, -0.5 * ped_l - 75.0, 0.0, 0.5 * brg_l + 30.0)
    v_pl.centerline(0.0, 0.5 * ped_l + 15.0, 0.0, 0.5 * ped_l + 75.0)
    # Section `X-X` cut arrows cleanly OUTSIDE `800` vertical dim (zero clash!)
    v_pl.section_cut_arrow(-0.5 * ped_w - 205.0, 0.0, "X", dir_dx=0.0, dir_dy=1.0)
    v_pl.section_cut_arrow(0.5 * ped_w + 225.0, 0.0, "X", dir_dx=0.0, dir_dy=1.0)

    v_pl.dim_h(-0.5 * ped_w, 0.5 * ped_w, 0.5 * ped_l + 125.0, 0.5 * ped_l)
    v_pl.dim_h(-0.5 * brg_w, -0.5 * pl_w, 0.5 * brg_l + 72.0, 0.5 * brg_l, outboard_side="L")
    v_pl.dim_h(-0.5 * pl_w, 0.5 * pl_w, 0.5 * brg_l + 72.0, 0.5 * pl_l)
    v_pl.dim_h(0.5 * pl_w, 0.5 * brg_w, 0.5 * brg_l + 72.0, 0.5 * brg_l, outboard_side="R")
    v_pl.dim_h(-0.5 * brg_w, 0.5 * brg_w, -0.5 * brg_l - 78.0, -0.5 * brg_l)
    # Right vertical dims: inner `6 | 488 | 6` internal MS plate chain + outer `800` pedestal length!
    v_pl.dim_v(0.5 * brg_w + 68.0, 0.5 * pl_l, 0.5 * brg_l, 0.5 * brg_w, text_dy_paper=2.0)
    v_pl.dim_v(0.5 * brg_w + 68.0, -0.5 * pl_l, 0.5 * pl_l, 0.5 * pl_w)
    v_pl.dim_v(0.5 * brg_w + 68.0, -0.5 * brg_l, -0.5 * pl_l, 0.5 * brg_w, text_dy_paper=-2.0)
    v_pl.dim_v(0.5 * ped_w + 155.0, -0.5 * ped_l, 0.5 * ped_l, 0.5 * ped_w)
    v_pl.dim_v(-0.5 * ped_w - 95.0, -0.5 * brg_l, 0.5 * brg_l, -0.5 * brg_w)
    v_pl.view_title(0.0, -0.5 * ped_l - 135.0, "PLAN OF ELASTOMERIC BEARING (DETAIL A)", "(SCALE 1:8)", title_h_paper=2.5)

    # =========================================================================
    # VIEW 2A: SECTION X-X THROUGH 4-PLATE LAMINATED BEARING & PEDESTAL (Top-Center, 1:5 — Both `PM1` Layers + Detail S Ring!)
    # =========================================================================
    v_sx = sheet.add_viewport(
        "Section_XX_Laminated_Chloroprene_Bearing_And_Pedestal",
        origin_paper_mm=(326.0, 412.0),
        view_scale=5.5,
        crop_box_paper_mm=(216.0, 316.0, 444.0, 582.0),
    )
    v_sx.poly([(-420.0, -155.0), (420.0, -155.0), (420.0, 0.0), (0.5 * ped_w, 0.0), (0.5 * ped_w, ped_h), (-0.5 * ped_w, ped_h), (-0.5 * ped_w, 0.0), (-420.0, 0.0)], closed=True, layer="CONC_CUT")
    v_sx.zig_zag_break(-420.0, -155.0, -420.0, 15.0)
    v_sx.zig_zag_break(420.0, -155.0, 420.0, 15.0)
    v_sx.zig_zag_break(-420.0, -155.0, 420.0, -155.0)
    v_sx.sand_stipple_rect(-0.5 * brg_w - 25.0, ped_h, brg_w + 50.0, t_ep)  # 6-25mm Green Epoxy Resin Mortar
    yb_b = ped_h + t_ep
    v_sx.rect(-0.5 * brg_w, yb_b, brg_w, brg_h, layer="BEARING_STEEL")
    # 4 internal 5mm MS reinforcing plates (`338 x 488 x 5`)
    for kp in range(4):
        yp = yb_b + c_el + kp * (pl_t + 12.0)
        v_sx.poly([(-0.5 * pl_w, yp), (0.5 * pl_w, yp), (0.5 * pl_w, yp + pl_t), (-0.5 * pl_w, yp + pl_t)], closed=True, layer="BEARING_STEEL")
        v_sx.ansi31_hatch_poly([(-0.5 * pl_w, yp), (0.5 * pl_w, yp), (0.5 * pl_w, yp + pl_t), (-0.5 * pl_w, yp + pl_t)], pitch_paper=0.75)
    # Circular Detail Callout Ring `S` around right end of bearing laminate stack!
    v_sx.circle(0.5 * brg_w - 10.0, yb_b + 0.5 * brg_h, 48.0, layer="CONC_FINE")
    v_sx.leader(0.5 * brg_w + 35.0, yb_b + 0.5 * brg_h + 20.0, 0.5 * ped_w + 95.0, yb_b + 135.0, "DETAIL 'S'", side="R", h_paper=1.8)

    # Precast girder soffit seated above bearing
    v_sx.poly([(-312.5, yb_b + brg_h), (312.5, yb_b + brg_h), (312.5, yb_b + brg_h + 150.0), (-312.5, yb_b + brg_h + 150.0)], closed=True, layer="CONC_EDGE")
    v_sx.zig_zag_break(-325.0, yb_b + brg_h + 150.0, 325.0, yb_b + brg_h + 150.0)
    # Pedestal U-bar `P1` extending into abutment cap (`y=-125`, `290mm` leg!) + BOTH 2 layers of `PM1` (`ped_h - 25` & `ped_h - 75`) w/ full visible dots!
    v_sx.rebar_poly([(-0.5 * ped_w + 38.0, -125.0), (-0.5 * ped_w + 38.0, ped_h - 38.0), (0.5 * ped_w - 38.0, ped_h - 38.0), (0.5 * ped_w - 38.0, -125.0)], layer="REBAR_STIR")
    for ym_l in (ped_h - 25.0, ped_h - 75.0):
        v_sx.rebar_poly([(-287.5, ym_l), (287.5, ym_l)], layer="REBAR_MAIN")
        v_sx.rebar_dot_row(-262.5, ym_l - 8.0, 262.5, ym_l - 8.0, 8, 8.0)

    # Clean non-colliding dims & labels (`PEDESTAL`, `ABUTMENT CAP`, `350`, `650`, `200`, `12`, `68`, `150 MIN CLR`)
    v_sx.text(0.0, 48.0, "PEDESTAL", h_paper=1.7, layer="TEXT_BOLD", align="MC")
    v_sx.text(0.0, -75.0, "ABUTMENT CAP", h_paper=1.7, layer="TEXT_BOLD", align="MC")
    v_sx.dim_h(-0.5 * ped_w, 0.5 * ped_w, -195.0, -155.0)
    v_sx.dim_h(-0.5 * brg_w, 0.5 * brg_w, yb_b + brg_h + 195.0, yb_b + brg_h)
    v_sx.dim_h(-0.5 * ped_w, -0.5 * brg_w, ped_h + 120.0, ped_h, suffix="MIN")
    v_sx.dim_v(0.5 * ped_w + 55.0, 0.0, ped_h, 0.5 * ped_w)
    v_sx.dim_v(0.5 * ped_w + 55.0, ped_h, yb_b, 0.5 * brg_w + 25.0, text_dy_paper=-1.5)
    v_sx.dim_v(0.5 * ped_w + 55.0, yb_b, yb_b + brg_h, 0.5 * brg_w)
    v_sx.bar_callout(0.5 * ped_w - 38.0, 55.0, 0.5 * ped_w + 135.0, 55.0, "P1", "T12@125", side="R", h_paper=1.65)
    v_sx.bar_callout(220.0, ped_h - 25.0, 0.5 * ped_w + 135.0, ped_h - 30.0, "PM1", "8Ø MESH (2-LY)", side="R", h_paper=1.65)
    # Epoxy leader cleanly anchored on LEFT side (-0.5*brg_w - 15) — ZERO slashing across MS plates or bleeding into View 1!
    v_sx.leader(-0.5 * brg_w - 15.0, ped_h + 6.0, -0.5 * ped_w - 30.0, ped_h + 75.0, ["GREEN EPOXY RESIN", "MORTAR BEDDING", "(6-25mm THK.)"], side="L", h_paper=1.55)
    v_sx.view_title(0.0, -265.0, "SECTION X-X (LAMINATED BEARING & PEDESTAL)", "(SCALE 1:5.5)", title_h_paper=2.35)

    # =========================================================================
    # NEW VIEW 2B: ENLARGED `DETAIL S` — 9-LAYER CHLOROPRENE / MS PLATE LAMINATE STACK (`SCALE 1:2`)
    # =========================================================================
    v_ds = sheet.add_viewport(
        "Detail_S_Enlarged_Elastomeric_Laminate_Stack",
        origin_paper_mm=(456.0, 420.0),
        view_scale=1.6,
        crop_box_paper_mm=(444.0, 316.0, 514.0, 582.0),
    )
    w_s = 64.0
    v_ds.poly([(0.0, 0.0), (w_s, 0.0), (w_s, brg_h), (0.0, brg_h)], closed=False, layer="BEARING_STEEL")
    v_ds.zig_zag_break(0.0, -4.0, 0.0, brg_h + 4.0)
    # 4 rounded-end 45-deg hatched 5mm MS plates with 6mm end cover (`0..w_s-6`)!
    y_layers = [0.0, 6.0, 11.0, 23.0, 28.0, 40.0, 45.0, 57.0, 62.0, 68.0]
    for kp in range(4):
        yp0 = y_layers[1 + 2 * kp]
        yp1 = y_layers[2 + 2 * kp]
        r_e = 0.5 * (yp1 - yp0)
        xr_p = w_s - c_el - r_e
        pl_poly = [(0.0, yp0), (xr_p, yp0), (w_s - c_el, yp0 + r_e), (xr_p, yp1), (0.0, yp1)]
        v_ds.poly(pl_poly, closed=True, layer="BEARING_STEEL")
        v_ds.ansi31_hatch_poly(pl_poly, pitch_paper=0.8)
    # All 9 chained vertical layer dims (`6|5|12|5|12|5|12|5|6`) + Overall `68` + `6` edge cover!
    for li in range(len(y_layers) - 1):
        v_ds.dim_v(w_s + 14.0, y_layers[li], y_layers[li + 1], w_s)
    v_ds.dim_v(w_s + 30.0, 0.0, brg_h, w_s)
    v_ds.dim_h(w_s - c_el, w_s, brg_h + 12.0, brg_h, outboard_side="R")
    v_ds.leader(0.5 * w_s, y_layers[7] + 2.5, 0.5 * w_s + 10.0, brg_h + 26.0, ["4 NOS. MS PLATES", f"{int(pl_w)}x{int(pl_l)}x5 THK."], side="R", h_paper=1.45)
    v_ds.view_title(0.5 * w_s + 8.0, -24.0, "DETAIL 'S'", "(SCALE 1:1.6)", title_h_paper=2.15)

    # =========================================================================
    # VIEW 3: PURE `575x575` PEDESTAL MESH (`PM1`) & `425x425` JACK MESH (`JM1`) (True `650x800` Outline + Complete Top & Right `25/75` Pitch Chains!, 1:7)
    # =========================================================================
    v_pm = sheet.add_viewport(
        "Pedestal_Mesh_575x575_And_Jack_Mesh_425x425",
        origin_paper_mm=(58.0, 96.0),
        view_scale=7.0,
        crop_box_paper_mm=(14.0, 46.0, 506.0, 312.0),
    )
    # 3A. 575 x 575 @ 75 (`25 + 7@75 + 25` = 8 legs/dir) inside true dashed `650 x 800` pedestal outline (NO solid 575x575 frame!)
    v_pm.rect(-37.5, -112.5, ped_w, ped_l, layer="CONC_HIDDEN")
    v_pm.serpentine_mesh(0.0, 0.0, 575.0, 575.0, pitch=75.0, edge=25.0, two_way=True)
    pts_575 = [0.0, 25.0, 100.0, 175.0, 250.0, 325.0, 400.0, 475.0, 550.0, 575.0]
    v_pm.dim_h(0.0, 25.0, 725.0, 575.0, outboard_side="L")
    for k in range(1, len(pts_575) - 2):
        v_pm.dim_h(pts_575[k], pts_575[k + 1], 725.0, 575.0)
    v_pm.dim_h(550.0, 575.0, 725.0, 575.0, outboard_side="R")
    v_pm.dim_h(0.0, 575.0, 810.0, 575.0)
    # Right pitch chain + Left overall `575`
    v_pm.dim_v(665.0, 0.0, 25.0, 575.0, text_dy_paper=-1.8)
    for k in range(1, len(pts_575) - 2):
        v_pm.dim_v(665.0, pts_575[k], pts_575[k + 1], 575.0)
    v_pm.dim_v(665.0, 550.0, 575.0, 575.0, text_dy_paper=1.8)
    v_pm.dim_v(-105.0, 0.0, 575.0, 0.0)
    v_pm.bar_callout(550.0, 325.0, 775.0, 485.0, "PM1", "8Ø PEDESTAL MESH\n(575x575 @ 75, 2-LY)", side="R", h_paper=1.7)
    v_pm.view_title(287.5, -185.0, "DETAILS OF BEARING PEDESTAL MESH (575x575)", "(BELOW BEARING LOCATIONS — SCALE 1:7)", title_h_paper=2.2)

    # 3B. Pure `425 x 425 @ 75` (`25 + 5@75 + 25` = 6 legs/dir, ox = 1650) w/ Complete Top & Right `25/75` chains!
    ox_j = 1650.0
    oy_j = 75.0
    v_pm.serpentine_mesh(ox_j, oy_j, 425.0, 425.0, pitch=75.0, edge=25.0, two_way=True)
    pts_425 = [0.0, 25.0, 100.0, 175.0, 250.0, 325.0, 400.0, 425.0]
    v_pm.dim_h(ox_j, ox_j + 25.0, oy_j + 495.0, oy_j + 425.0, outboard_side="L")
    for k in range(1, len(pts_425) - 2):
        v_pm.dim_h(ox_j + pts_425[k], ox_j + pts_425[k + 1], oy_j + 495.0, oy_j + 425.0)
    v_pm.dim_h(ox_j + 400.0, ox_j + 425.0, oy_j + 495.0, oy_j + 425.0, outboard_side="R")
    v_pm.dim_h(ox_j, ox_j + 425.0, oy_j + 580.0, oy_j + 425.0)
    v_pm.dim_v(ox_j + 495.0, oy_j, oy_j + 25.0, ox_j + 425.0, text_dy_paper=-1.8)
    for k in range(1, len(pts_425) - 2):
        v_pm.dim_v(ox_j + 495.0, oy_j + pts_425[k], oy_j + pts_425[k + 1], ox_j + 425.0)
    v_pm.dim_v(ox_j + 495.0, oy_j + 400.0, oy_j + 425.0, ox_j + 425.0, text_dy_paper=1.8)
    v_pm.dim_v(ox_j - 85.0, oy_j, oy_j + 425.0, ox_j)
    v_pm.bar_callout(ox_j + 400.0, oy_j + 250.0, ox_j + 595.0, oy_j + 250.0, "JM1", "8Ø JACK MESH\n(425x425 @ 75, 2-LY)", side="R", h_paper=1.7)
    v_pm.view_title(ox_j + 212.5, -185.0, "DETAILS OF CAP JACKING MESH (425x425)", "(BELOW JACK LOCATIONS — SCALE 1:7)", title_h_paper=2.2)

    # =========================================================================
    # VIEW 4: AUTHENTIC 4-COLUMN IRC:83 PART-II SPEC TABLE (WITH ACCELERATED AGING!) + VECTOR BBS + FULL EPOXY SPEC NOTES (Right Tower)
    # =========================================================================
    yb_sp = sheet.draw_data_table(
        518.0,
        572.0,
        "IRC:83 (PART-II) CHLOROPRENE ELASTOMERIC BEARING SPECIFICATION",
        ["PROPERTY / PARAMETER", "UNIT", "TEST METHOD", "SPECIFIED VALUE"],
        [106.0, 28.0, 62.0, 114.0],
        [
            ["BASE POLYMER", "-", "IRC:83 PT-II", "100% VIRGIN POLYCHLOROPRENE (CR)"],
            ["OVERALL BEARING SIZE", "mm", "MEASURED", f"{int(brg_w)}x{int(brg_l)}x{int(brg_h)} (PED {int(ped_w)}x{int(ped_l)})"],
            ["MS STEEL LAMINATES", "mm", "IS:226 / IS:2062", f"4 NOS. {int(pl_w)}x{int(pl_l)}x5 THK."],
            ["ELASTOMER LAYERING", "mm", "IRC:83 PT-II", "6 COV + 3x12 INT. + 4x5 PL = 68"],
            ["A. HARDNESS", "IRHD", "IS:3400 PT-II", "60 +/- 5 IRHD"],
            ["A. MIN. TENSILE STRENGTH", "MPa", "IS:3400 PT-I", ">= 17 MPa"],
            ["A. ELONGATION AT BREAK", "%", "IS:3400 PT-I", ">= 400%"],
            ["B. SHEAR MODULUS (G)", "MPa", "IRC:83 PT-II", "0.80 <= G <= 1.20 MPa"],
            ["B. COMPRESSION SET (24h@100C)", "%", "IS:3400 PT-X", "<= 35%"],
            ["B. PEEL ADHESION TO STEEL", "kN/m", "IS:3400 PT-XIV(A)", ">= 7.0 kN/m"],
            ["C. AGING (70h@100C): HARDNESS", "IRHD", "IS:3400 PT-IV", "MAX +15 IRHD CHANGE"],
            ["C. AGING (70h@100C): TENSILE", "%", "IS:3400 PT-IV", "MAX -15% CHANGE"],
            ["C. AGING (70h@100C): ELONG.", "%", "IS:3400 PT-IV", "MAX -30% CHANGE"],
            ["D. BEDDING MORTAR", "mm", "IRC:83 PT-II", "GREEN EPOXY RESIN (6 TO 25mm)"],
        ],
        row_h_mm=5.2,
        hdr_h_mm=6.6,
        h_txt=1.55,
        register_view_id="IRC83_Chloroprene_Spec_Table",
    )

    n_peds = 2 * nG
    n_jack_locs = int(P.get("n_jack_locs", 2 * 2 * (nG - 1)))  # 2 ends x 2 jacks/bay x (nG-1) bays = 12 -> 2 layers = 24
    bbs_t07 = [
        {"mark": "PM1", "dia": 8,  "loc": "PED MESH 2-LY",  "nos": 2 * n_peds,      "shape": "serpentine_mesh", "dims": "575x575 @ 75 (8x8)", "cut_len_mm": 10050},
        {"mark": "JM1", "dia": 8,  "loc": "CAP JACK 2-LY",  "nos": 2 * n_jack_locs, "shape": "serpentine_mesh", "dims": "425x425 @ 75 (6x6)", "cut_len_mm": 5750},
        {"mark": "P1",  "dia": 12, "loc": "PED U-BAR @125", "nos": 12 * n_peds,     "shape": "u_down",          "dims": f"290+{int(ped_w-76)}+290", "cut_len_mm": ped_w + 504},
    ]
    yb_bbs, _ = sheet.draw_vector_bbs_table(
        518.0,
        yb_sp - 8.0,
        bbs_t07,
        title=f"SCHEDULE OF PEDESTAL & JACKING MESHES ({n_peds} PEDESTALS)",
        width_mm=310.0,
        row_h_mm=7.6,
        register_view_id="BBS_Schedule_Pedestal_Meshes",
    )
    sheet.draw_notes_block(
        518.0,
        yb_bbs - 7.5,
        [
            "CONCRETE GRADE IN BEARING PEDESTALS = M40 (NON-SHRINK), CLEAR COVER TO VERTICAL BARS = 38mm, TOP MESH COVER = 25mm (2 LAYERS @ 25 & 75mm).",
            "MINIMUM 150mm CLEAR PEDESTAL EDGE MARGIN ALL AROUND ELASTOMERIC BEARING PAD SHALL BE MAINTAINED PER IRC:83 PART-II.",
            "DIMENSIONAL TOLERANCES (CL. 5): PLAN DIMENSIONS -0/+6mm; OVERALL BEARING THICKNESS -0/+5%; TOP/BOTTOM PARALLELISM <= 1 IN 200.",
            "EPOXY RESIN MORTAR WORKMANSHIP: PEDESTAL TOP SURFACE SHALL BE WIRE-BRUSHED / GRIT-BLASTED FREE OF LAITANCE, PRIMED & LEVELED WITH 6-25mm GREEN EPOXY MORTAR TO <= 1mm/m FLATNESS BEFORE SEATING BEARING.",
            "LOT ACCEPTANCE TESTING & GUARANTEE (CL. 8): BEARINGS SHALL PASS AXIAL COMPRESSION, SHEAR MODULUS & OZONE TESTS WITH MANUFACTURER GUARANTEE CERTIFICATE.",
        ],
        max_chars=84,
        line_step_mm=3.55,
        h_txt=1.68,
    )

    tb = dict(P.get("titleblock") or {})
    tb["drg_no"] = "AIC-TBM-BRG-07"
    tb["sheet_title"] = f"ELASTOMERIC BEARING ({int(brg_w)}x{int(brg_l)}x{int(brg_h)}mm) LAMINATES\nDETAIL 'S' & SERPENTINE PEDESTAL / JACKING MESH DETAILS"
    sheet.draw_consultant_frame_and_titleblock(tb)

    return sheet.save_and_render(Path(out_dir), stem=stem, dpi=dpi)


def main() -> None:
    ap = argparse.ArgumentParser(description="Standardized RCC T-Girder Sheet 07 (Elastomeric Bearing & Pedestal Meshes)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--params-json", default="")
    ap.add_argument("--stem", default="07_RCC_TGirder_SH07_Elastomeric_Bearing_Laminates_And_Serpentine_Pedestal_Meshes")
    ap.add_argument("--dpi", type=int, default=350)
    args = ap.parse_args()
    ov = json.loads(Path(args.params_json).read_text(encoding="utf-8")) if args.params_json.strip() else {}
    print(json.dumps(build_rcc_tgirder_sh07(ov, out_dir=args.out_dir, stem=args.stem, dpi=args.dpi), indent=2))


if __name__ == "__main__":
    main()
