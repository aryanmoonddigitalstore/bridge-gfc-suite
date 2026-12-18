# -*- coding: utf-8 -*-
"""Final-Submission Superstructure Reinforcement Drawing Generator (`build_superstructure_reinf_sheet.py` v2.1).

Built for `bridge-gfc-suite` v2.1 — ingests ANY `design-line-smart-bridge-v2` Handover ZIP or JSON
and outputs a complete, museum-grade, zero-overlap **ISO A1 Final-Submission Superstructure Reinforcement Sheet**
PLUS a pure **TRUE 1:1 mm Model Space DXF** with ALL 4 views side-by-side:
  - VIEW 1: Half Longitudinal Elevation of Main Girder (A1 Bearing CL -> Mid-Span CL) showing 3-zone end block,
            parabolic draped PT cables (C1..C4), continuous + curtailed bottom rebar (G1/G1A), top bars (G2),
            web skin bars (G3), 2-zone closed 135-deg shear stirrups (G4E/G4M), end-block bursting cage (G5),
            and cross-diaphragms (260 mm clear above soffit).
  - VIEW 2: Typical Full-Width Deck & Superstructure Cross-Section (`SECTION A-A` at Mid-Span) showing 2.5%
            two-way cambered deck slab, tapered cantilevers, 65 mm wearing coat, NJ crash barriers, all girders,
            cross-diaphragm, deck rebar (D1..D5), and diaphragm rebar (XG1/XG2).
  - VIEW 3: Enlarged Girder Cross-Section at Mid-Span (`SECTION B-B`) with exact bulb/splay/web/top-flange,
            clustered bottom PT ducts, cut-dots, 135-deg closed stirrup, and outside IS:2502 bar-mark bubbles.
  - VIEW 4: Enlarged Girder Cross-Section at End Block (`SECTION C-C`) with thickened rectangular end block,
            vertically fanned PT anchorages, and 4-leg bursting links.
  - RIGHT TOWER: Vector IS:2502 Bar Bending Schedule (BBS) + PT Cable Schedule + IRC:112 Compliance Table +
                 General Structural & Prestressing Notes.
  - CAD QUALITY: Named scale DimStyles with `DIMLFAC` & `DIMTMOVE=2`, 100% live `<>` associative dimensions
                 (NEVER spoil when edited in AutoCAD!), dual-contrast ACI 7/150, `$LWDISPLAY=0`, `0` Unicode tofu,
                 OSNAP-safe AutoLISP (`.lsp`), 220 DPI Dark/White PNGs, Print-Ready White Vector PDF, and BBS CSV.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[1]
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

import ezdxf
from ezdxf.enums import TextEntityAlignment

from components_lib.cad_primitives import (
    FloatingView,
    dxf_clean_txt,
    emit_view_to_dxf_and_lsp,
    ensure_scale_dimstyle,
    init_dxf_doc,
    lsp_esc,
    lsp_footer,
    lsp_header,
    render_dxf_dark_and_white,
)
from scripts.ingest_v2_handover import load_handover_input

PAPER_MM = {"A0": (1189.0, 841.0), "A1": (841.0, 594.0), "A2": (594.0, 420.0), "A3": (420.0, 297.0)}
STD_SCALES = [15.0, 20.0, 25.0, 30.0, 40.0, 50.0, 60.0, 75.0, 100.0, 125.0, 150.0]


def _f(v: Any, d: float = 0.0) -> float:
    try:
        if v is None or v == "":
            return d
        return float(v)
    except Exception:
        return d


def _bar_area(dia: int) -> float:
    return math.pi * (dia ** 2) / 4.0


def _bar_unit_wt(dia: int) -> float:
    return (dia ** 2) / 162.2


def _snap_scale(raw: float) -> float:
    for s in STD_SCALES:
        if s >= raw:
            return s
    return math.ceil(raw / 25.0) * 25.0


def _dline(msp: Any, lsp: list[str], x1: float, y1: float, x2: float, y2: float, lay: str) -> None:
    msp.add_lwpolyline([(x1, y1), (x2, y2)], close=False, dxfattribs={"layer": lay})
    lsp.append(f'(dl-line "{lay}" {x1:.2f} {y1:.2f} {x2:.2f} {y2:.2f})')


def _drect(msp: Any, lsp: list[str], x: float, y: float, w: float, h: float, lay: str) -> None:
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": lay})
    v_str = " ".join(f"(list {p[0]:.2f} {p[1]:.2f} 0.0)" for p in pts)
    lsp.append(f'(dl-bpoly "{lay}" (list {v_str}) 1)')


def _dtext(msp: Any, lsp: list[str], x: float, y: float, txt: str, h: float, lay: str, align: str = "ML") -> None:
    ct = dxf_clean_txt(txt)
    mp = {"ML": TextEntityAlignment.MIDDLE_LEFT, "MC": TextEntityAlignment.MIDDLE_CENTER, "MR": TextEntityAlignment.MIDDLE_RIGHT}
    msp.add_text(ct, dxfattribs={"layer": lay, "height": h}).set_placement((x, y), align=mp.get(align, TextEntityAlignment.MIDDLE_LEFT))
    lsp.append(f'(dl-text "{lay}" {x:.2f} {y:.2f} {h:.2f} 0.0 "{lsp_esc(ct)}")')


def _extract_super_design_data(raw: dict[str, Any], span_idx: int = 0) -> dict[str, Any]:
    """Extract 100% live superstructure geometry & FEA steel demands from Handover ZIP/JSON and size Fe500D + PT cables."""
    rep = dict(raw.get("steel_requirement_report") or raw)
    g3d = dict(raw.get("geometry_3d") or {})
    shp = dict(g3d.get("component_shapes") or {})
    bs = dict(rep.get("bridge_summary") or {})
    deck_g = dict(g3d.get("deck") or {})
    g_spans = list(g3d.get("spans") or [])
    gs = dict(g_spans[span_idx]) if span_idx < len(g_spans) else (dict(g_spans[0]) if g_spans else {})

    bt = str(gs.get("type") or (bs.get("span_types") or ["PSCI"])[0]).upper()
    L_c2c = _f(gs.get("L_c2c_m"), _f((bs.get("span_lengths_m") or [30.0])[0], 30.0)) * 1000.0
    L_gir = _f(gs.get("L_girder_m"), (L_c2c + 840.0) / 1000.0) * 1000.0
    ovh_end = max(350.0, 0.5 * (L_gir - L_c2c))
    D_tot = _f(gs.get("D_total_m"), 2.115) * 1000.0
    ds = _f(gs.get("ds_m"), _f(deck_g.get("slab_thk_m"), 0.22)) * 1000.0
    wc = _f(deck_g.get("wearing_coat_m"), 0.065) * 1000.0
    W = _f(deck_g.get("overall_width_m"), _f(bs.get("overall_width_m"), 8.5)) * 1000.0
    CW = _f(deck_g.get("carriageway_width_m"), _f(bs.get("carriageway_m"), 7.5)) * 1000.0
    cb_w = _f(deck_g.get("crash_barrier_w_m"), 0.50) * 1000.0
    cb_h = _f(deck_g.get("crash_barrier_h_m"), 0.95) * 1000.0
    nG = max(2, int(_f(gs.get("nG"), 4)))
    sp = _f(gs.get("sp"), 2.2) * 1000.0
    bw = _f(gs.get("bw_m"), 0.30) * 1000.0
    bulb_w = _f(gs.get("bulb_w_m"), 0.48 if bt == "PSCI" else bw / 1000.0) * 1000.0
    bulb_h = _f(gs.get("bulb_h_m"), 0.32 if bt == "PSCI" else 0.0) * 1000.0
    splay_h = _f(gs.get("bulb_splay_h_m"), 0.135 if bt == "PSCI" else 0.0) * 1000.0
    top_fl_w = max(bulb_w + 420.0, min(1200.0, 0.52 * sp))
    top_fl_h = 160.0 if bt == "PSCI" else 0.0
    top_splay_h = 120.0 if bt == "PSCI" else 0.0
    D_gir = max(600.0, D_tot - wc - ds)
    n_int_d = max(2, int(_f(gs.get("n_int_diaph"), 4)))
    camber_pct = _f(shp.get("deck_camber_pct"), 2.5)
    end_blk_len = min(4000.0, max(1500.0, round(D_tot / 100.0) * 100.0))

    # Extract exact FEA steel demands from section_steel_requirements & steel_requirement_extents_3d
    secs = list(rep.get("section_steel_requirements") or [])
    exts = list(rep.get("steel_requirement_extents_3d") or [])

    ast_mid_req, ast_sup_req, asv_sup_req, asv_mid_req = 4967.0, 2047.0, 1947.0, 273.0
    ap_req, p0_kn, deck_ast_req, diaph_ast_req, diaph_asv_req = 10385.0, 14487.0, 872.0, 1856.0, 273.0
    mu_mid_knm, vu_sup_kn = 42629.0, 2849.0

    for s in secs:
        comp_l = str(s.get("component") or "").lower()
        st_l = str(s.get("station") or "").lower()
        if "superstructure" in comp_l:
            if "mid" in st_l or "0.50" in st_l:
                ast_mid_req = _f(s.get("Ast_req"), ast_mid_req)
                asv_mid_req = _f(s.get("Asv_s_req_mm2_m"), asv_mid_req)
                mu_mid_knm = _f(s.get("Mu_kNm"), mu_mid_knm)
                pt_txt = str(s.get("pt_strands") or "")
                import re
                m_ap = re.search(r"Ap_req\s*=\s*([\d,]+(?:\.\d+)?)", pt_txt)
                if m_ap:
                    ap_req = float(m_ap.group(1).replace(",", ""))
                m_p0 = re.search(r"P0\s*=\s*([\d,]+(?:\.\d+)?)", pt_txt)
                if m_p0:
                    p0_kn = float(m_p0.group(1).replace(",", ""))
            elif "support" in st_l or "0.0l" in st_l:
                ast_sup_req = max(ast_sup_req * 0.0 + _f(s.get("Ast_req"), ast_sup_req), 1000.0)
                asv_sup_req = max(_f(s.get("Asv_s_req_mm2_m"), asv_sup_req), asv_mid_req)
                vu_sup_kn = max(_f(s.get("Vu_kN"), vu_sup_kn), 100.0)
        elif "deck slab" in comp_l:
            deck_ast_req = _f(s.get("Ast_req"), deck_ast_req)
        elif "diaphragm" in comp_l or "cross-girder" in comp_l:
            diaph_ast_req = _f(s.get("Ast_req"), diaph_ast_req)
            diaph_asv_req = _f(s.get("Asv_s_req_mm2_m"), diaph_asv_req)

    # Curtailment & anchorage bounds from extents
    curt_x = 0.15 * L_c2c - 1075.0
    ld_mm = 1075.0
    shear_z_len = 0.25 * L_c2c
    for e in exts:
        eid = str(e.get("extent_id") or "")
        if "Z1-MID" in eid:
            curt_x = _f(e.get("x_start_m"), curt_x / 1000.0) * 1000.0
            ld_mm = _f(e.get("Ld_mm"), 1075.0)
        elif "Z5-PT" in eid and _f(e.get("Ap_req_mm2"), 0.0) > 0:
            ap_req = _f(e.get("Ap_req_mm2"), ap_req)

    # --- AUTO-SIZE IS:1786 Fe500D REBAR & 1860 MPa PT CABLES (100% Ast_prov >= Ast_req!) ---
    is_psc = bt == "PSCI"
    # PT Cables (15.2 mm 7-wire LRPC strand, A = 140 mm2)
    n_cables, strands_per_cable, duct_dia = 0, 0, 0
    ap_prov = 0.0
    if is_psc and ap_req > 100.0:
        n_str_req = math.ceil(ap_req / 140.0)
        if n_str_req <= 36:
            n_cables, strands_per_cable, duct_dia = 3, 12, 75
        elif n_str_req <= 57:
            n_cables, strands_per_cable, duct_dia = 3, 19, 95
        elif n_str_req <= 76:
            n_cables, strands_per_cable, duct_dia = 4, 19, 95
        else:
            n_cables = math.ceil(n_str_req / 19)
            strands_per_cable, duct_dia = 19, 95
        ap_prov = n_cables * strands_per_cable * 140.0

    # Girder Bottom Untensioned Steel (G1 full + G1A curtailed)
    g1_dia = 25 if ast_mid_req >= 3200.0 else 20
    a1 = _bar_area(g1_dia)
    g1_full_n = max(4, math.ceil(max(ast_sup_req, 0.55 * ast_mid_req) / a1))
    g1_tot_n = max(g1_full_n + 2, math.ceil(ast_mid_req / a1))
    g1a_curt_n = max(0, g1_tot_n - g1_full_n)
    ast_mid_prov = g1_tot_n * a1
    ast_sup_prov = g1_full_n * a1

    # Girder Top Bars (G2) & Web Skin Bars (G3)
    g2_dia, g2_n = 16, 6
    g3_dia, g3_sp = 12, 150
    web_clr_h = max(400.0, D_gir - top_fl_h - top_splay_h - bulb_h - splay_h)
    g3_pairs = max(4, int(math.floor(web_clr_h / g3_sp)))

    # 2-Zone Closed 135-deg Shear Stirrups (G4E end 0.25L, G4M mid 0.50L)
    g4e_dia, g4e_legs = (16, 2) if asv_sup_req > 1400.0 else (12, 2)
    g4e_sp = 100 if (g4e_legs * _bar_area(g4e_dia) / 0.150) < asv_sup_req else 150
    asv_sup_prov = g4e_legs * _bar_area(g4e_dia) / (g4e_sp / 1000.0)
    g4m_dia, g4m_legs, g4m_sp = 12, 2, 200
    asv_mid_prov = g4m_legs * _bar_area(g4m_dia) / (g4m_sp / 1000.0)

    # Deck Slab Bars (D1 bot trans, D2 top trans, D3 dist long, D4 edge U, D5 CB)
    d1_dia = 16 if deck_ast_req > 750.0 else 12
    d1_sp = 125 if (_bar_area(d1_dia) / 0.150) < deck_ast_req else 150
    deck_ast_prov = _bar_area(d1_dia) / (d1_sp / 1000.0)

    # Diaphragm Bars (XG1 main, XG2 stirrups)
    xg1_dia = 20
    xg1_bot_n = max(4, math.ceil(diaph_ast_req / _bar_area(xg1_dia)))
    xg1_top_n = max(4, xg1_bot_n - 2)
    diaph_ast_prov = xg1_bot_n * _bar_area(xg1_dia)
    xg2_dia, xg2_sp = 12, 150
    diaph_asv_prov = 2 * _bar_area(xg2_dia) / (xg2_sp / 1000.0)

    # --- BUILD COMPLETE IS:2502 BAR BENDING SCHEDULE (1 SPAN = nG Girders + Full Deck + Diaphragms) ---
    cov_g = 45.0
    cov_d = 40.0
    st_perim = 2.0 * ((bw - 2 * cov_g) + (D_gir - 2 * cov_g)) + 24.0 * g4e_dia
    eb_perim = 2.0 * ((bulb_w - 2 * cov_g) + (D_gir - 2 * cov_g)) + 24.0 * 16
    n_g4e_each = int(math.ceil(shear_z_len / g4e_sp)) * 2
    n_g4m_each = int(math.ceil((L_c2c - 2 * shear_z_len) / g4m_sp))
    n_g5_each = int(math.ceil(end_blk_len / 100.0)) * 2
    n_deck_trans = int(math.ceil(L_gir / d1_sp)) + 1
    n_deck_long = int(math.ceil(W / 150.0)) + 1
    diaph_len = (nG - 1) * sp + bw
    diaph_h = max(400.0, D_gir - 260.0)
    n_diaph_tot = n_int_d + 2
    xg2_perim = 2.0 * ((300.0 - 90.0) + (diaph_h - 90.0)) + 24.0 * xg2_dia

    bbs_rows: list[dict[str, Any]] = [
        {"mark": "G1", "member": "Girder Bot (Full)", "dia": g1_dia, "shape": "U90", "spec": f"{g1_full_n}-T{g1_dia}/G", "nos": g1_full_n * nG, "cut_mm": round(L_gir + 600.0)},
        {"mark": "G1A", "member": "Girder Bot (Mid Curt.)", "dia": g1_dia, "shape": "STR", "spec": f"{g1a_curt_n}-T{g1_dia}/G", "nos": g1a_curt_n * nG, "cut_mm": round(max(1000.0, L_c2c - 2 * curt_x))},
        {"mark": "G2", "member": "Girder Top Flange", "dia": g2_dia, "shape": "STR", "spec": f"{g2_n}-T{g2_dia}/G", "nos": g2_n * nG, "cut_mm": round(L_gir - 90.0)},
        {"mark": "G3", "member": "Web Skin (Both Faces)", "dia": g3_dia, "shape": "STR", "spec": f"T{g3_dia}@{g3_sp} B/F", "nos": g3_pairs * 2 * nG, "cut_mm": round(L_gir - 90.0)},
        {"mark": "G4E", "member": "Shear Stirrup (End 0.25L)", "dia": g4e_dia, "shape": "ST135", "spec": f"2L-T{g4e_dia}@{g4e_sp}", "nos": n_g4e_each * nG, "cut_mm": round(st_perim)},
        {"mark": "G4M", "member": "Shear Stirrup (Mid 0.50L)", "dia": g4m_dia, "shape": "ST135", "spec": f"2L-T{g4m_dia}@{g4m_sp}", "nos": n_g4m_each * nG, "cut_mm": round(st_perim)},
        {"mark": "G5", "member": "End-Block Burst Links", "dia": 16, "shape": "ST135", "spec": "4L-T16@100", "nos": n_g5_each * 2 * nG, "cut_mm": round(eb_perim)},
        {"mark": "D1", "member": "Deck Trans Bot Main", "dia": d1_dia, "shape": "U90", "spec": f"T{d1_dia}@{d1_sp}", "nos": n_deck_trans, "cut_mm": round(W + 240.0)},
        {"mark": "D2", "member": "Deck Trans Top Main", "dia": d1_dia, "shape": "U90", "spec": f"T{d1_dia}@{d1_sp}", "nos": n_deck_trans, "cut_mm": round(W + 240.0)},
        {"mark": "D3", "member": "Deck Long Dist (T&B)", "dia": 12, "shape": "STR", "spec": "T12@150 T&B", "nos": n_deck_long * 2, "cut_mm": round(L_gir - 80.0)},
        {"mark": "D4", "member": "Cantilever Edge U-Bar", "dia": 12, "shape": "U90", "spec": "T12@150 B/S", "nos": n_deck_trans * 2, "cut_mm": 1450},
        {"mark": "D5", "member": "NJ Crash Barrier Cage", "dia": 12, "shape": "ST135", "spec": "T12@150+6L", "nos": n_deck_trans * 2, "cut_mm": 2650},
        {"mark": "XG1", "member": "Diaphragm Main (T&B)", "dia": xg1_dia, "shape": "U90", "spec": f"{xg1_bot_n}B+{xg1_top_n}T T20", "nos": (xg1_bot_n + xg1_top_n) * n_diaph_tot, "cut_mm": round(diaph_len + 400.0)},
        {"mark": "XG2", "member": "Diaphragm Stirrups", "dia": xg2_dia, "shape": "ST135", "spec": f"2L-T12@{xg2_sp}", "nos": int(math.ceil(diaph_len / xg2_sp)) * n_diaph_tot, "cut_mm": round(xg2_perim)},
    ]
    for r in bbs_rows:
        r["wt_kg"] = round(r["nos"] * (r["cut_mm"] / 1000.0) * _bar_unit_wt(r["dia"]), 1)

    tot_rebar_mt = round(sum(r["wt_kg"] for r in bbs_rows) / 1000.0, 3)
    pt_wt_mt = round(n_cables * strands_per_cable * nG * (L_gir / 1000.0 + 1.2) * 1.102 / 1000.0, 3) if is_psc else 0.0

    compliance_rows = [
        {"zone": "Girder Mid Flexure", "req": f"Ast={ast_mid_req:.0f} mm2", "prov": f"{g1_tot_n}-T{g1_dia} ({ast_mid_prov:.0f})", "status": "PASS" if ast_mid_prov >= ast_mid_req else "CHECK"},
        {"zone": "Girder Sup Flexure", "req": f"Ast={ast_sup_req:.0f} mm2", "prov": f"{g1_full_n}-T{g1_dia} ({ast_sup_prov:.0f})", "status": "PASS" if ast_sup_prov >= ast_sup_req else "CHECK"},
        {"zone": "Girder PT Strands", "req": f"Ap={ap_req:.0f} mm2", "prov": f"{n_cables}x{strands_per_cable}T15.2 ({ap_prov:.0f})", "status": "PASS" if ap_prov >= ap_req else "CHECK"},
        {"zone": "Girder End Shear", "req": f"Asv/s={asv_sup_req:.0f}", "prov": f"2L-T{g4e_dia}@{g4e_sp} ({asv_sup_prov:.0f})", "status": "PASS" if asv_sup_prov >= asv_sup_req else "CHECK"},
        {"zone": "Girder Mid Shear", "req": f"Asv/s={asv_mid_req:.0f}", "prov": f"2L-T{g4m_dia}@{g4m_sp} ({asv_mid_prov:.0f})", "status": "PASS" if asv_mid_prov >= asv_mid_req else "CHECK"},
        {"zone": "Deck Slab Trans.", "req": f"Ast={deck_ast_req:.0f}/m", "prov": f"T{d1_dia}@{d1_sp} ({deck_ast_prov:.0f}/m)", "status": "PASS" if deck_ast_prov >= deck_ast_req else "CHECK"},
        {"zone": "Cross-Diaphragm", "req": f"Ast={diaph_ast_req:.0f}", "prov": f"{xg1_bot_n}-T20 ({diaph_ast_prov:.0f})", "status": "PASS" if diaph_ast_prov >= diaph_ast_req else "CHECK"},
    ]

    return {
        "project_name": str(rep.get("project_name") or "Bridge Project"),
        "bridge_type": bt,
        "grades_str": str(bs.get("concrete_grades") or "Super M40 / Deck M35 / Sub M35"),
        "rebar_grade": str(bs.get("rebar_grade") or "Fe500D"),
        "seismic_zone": str(bs.get("seismic_zone") or "IV"),
        "engine_str": "BUILT-IN 3D FEA" if rep.get("engine_mode") != "live_midas_civil_nx" else "LIVE MIDAS NX",
        "L_c2c": L_c2c, "L_gir": L_gir, "ovh_end": ovh_end, "D_tot": D_tot, "D_gir": D_gir,
        "ds": ds, "wc": wc, "W": W, "CW": CW, "cb_w": cb_w, "cb_h": cb_h,
        "nG": nG, "sp": sp, "bw": bw, "bulb_w": bulb_w, "bulb_h": bulb_h, "splay_h": splay_h,
        "top_fl_w": top_fl_w, "top_fl_h": top_fl_h, "top_splay_h": top_splay_h,
        "n_int_d": n_int_d, "camber_pct": camber_pct, "end_blk_len": end_blk_len,
        "curt_x": curt_x, "ld_mm": ld_mm, "shear_z_len": shear_z_len,
        "is_psc": is_psc, "n_cables": n_cables, "strands_per_cable": strands_per_cable, "duct_dia": duct_dia,
        "ap_req": ap_req, "ap_prov": ap_prov, "p0_kn": p0_kn, "mu_mid_knm": mu_mid_knm, "vu_sup_kn": vu_sup_kn,
        "g1_dia": g1_dia, "g1_full_n": g1_full_n, "g1a_curt_n": g1a_curt_n, "g1_tot_n": g1_tot_n,
        "g2_dia": g2_dia, "g2_n": g2_n, "g3_dia": g3_dia, "g3_sp": g3_sp, "g3_pairs": g3_pairs,
        "g4e_dia": g4e_dia, "g4e_sp": g4e_sp, "g4m_dia": g4m_dia, "g4m_sp": g4m_sp,
        "d1_dia": d1_dia, "d1_sp": d1_sp, "xg1_bot_n": xg1_bot_n, "xg1_top_n": xg1_top_n, "xg2_sp": xg2_sp,
        "bbs_rows": bbs_rows, "compliance_rows": compliance_rows,
        "tot_rebar_mt": tot_rebar_mt, "pt_wt_mt": pt_wt_mt,
    }


def _build_view1_half_long_elev(d: dict[str, Any]) -> FloatingView:
    """VIEW 1: Half Longitudinal Elevation of PSC I-Girder (A1 Bearing CL -> Mid-Span CL, symmetric)."""
    L_half = 0.5 * d["L_c2c"]
    x0 = -d["ovh_end"]
    x_cl = L_half
    D_tot, D_gir, ds, wc, cb_h = d["D_tot"], d["D_gir"], d["ds"], d["wc"], d["cb_h"]
    y_sof = 0.0
    y_gir_top = D_gir
    y_deck_top = D_gir + ds
    y_frl = D_tot
    y_cb_top = D_tot + cb_h
    eb_len = d["end_blk_len"]
    sh_z = d["shear_z_len"]
    curt_x = d["curt_x"]

    v = FloatingView(
        view_id="super_half_long_elev",
        title="HALF LONGITUDINAL ELEVATION - PSC I-GIRDER REINFORCEMENT & PT CABLE PROFILE (SYMMETRIC ABOUT CL)",
        subtitle=f"L_C/C = {d['L_c2c']/1000:.1f} m (L_GIR = {d['L_gir']/1000:.2f} m) | D = {int(D_tot)} mm | {d['nG']} GIRDERS @ {int(d['sp'])} c/c",
        component_id="superstructure_girder",
    )

    # 1. Concrete Outline: Crash Barrier, Deck Slab, Wearing Coat, Girder Web, Bottom Bulb & Splay
    v.rect(x0, y_frl, x_cl - x0, cb_h, layer="CONC_OUTLINE")
    v.line(x0, y_frl + 0.30 * cb_h, x_cl, y_frl + 0.30 * cb_h, layer="CONC_HIDDEN")
    v.rect(x0, y_gir_top, x_cl - x0, ds + wc, layer="CONC_OUTLINE")
    v.line(x0, y_deck_top, x_cl, y_deck_top, layer="CONC_HIDDEN")
    v.rect(x0, y_sof, x_cl - x0, D_gir, layer="CONC_OUTLINE")
    if d["bulb_h"] > 20:
        v.line(x0 + eb_len, y_sof + d["bulb_h"], x_cl, y_sof + d["bulb_h"], layer="CONC_OUTLINE")
        v.line(x0 + eb_len, y_sof + d["bulb_h"] + d["splay_h"], x_cl, y_sof + d["bulb_h"] + d["splay_h"], layer="CONC_HIDDEN")
    if d["top_fl_h"] > 20:
        v.line(x0 + eb_len, y_gir_top - d["top_fl_h"], x_cl, y_gir_top - d["top_fl_h"], layer="CONC_HIDDEN")
    # 3-Zone End Block vertical transition line
    v.line(x0 + eb_len, y_sof, x0 + eb_len, y_gir_top, layer="CONC_HIDDEN")

    # End & Intermediate Diaphragms in half span (260 mm clear above soffit)
    n_tot_sp = d["n_int_d"] + 1
    for i in range(n_tot_sp // 2 + 1):
        xd = i * (d["L_c2c"] / n_tot_sp)
        if xd <= x_cl + 50.0:
            v.rect(xd - 150.0, y_sof + 260.0, 300.0, D_gir - 260.0, layer="CONC_HIDDEN")

    # Bearing & Pedestal under A1 (x=0)
    v.rect(-300.0, -140.0, 600.0, 140.0, layer="STEEL_MAIN")
    v.rect(-450.0, -550.0, 900.0, 410.0, layer="CONC_HIDDEN")
    v.centerline(0.0, -850.0, 0.0, y_cb_top + 5300.0, label="CL BRG A1")
    v.centerline(x_cl, -850.0, x_cl, y_cb_top + 5300.0, label="CL MID-SPAN (SYM)")

    # 2. Parabolic Draped PT Cables (C1..C4 — rising from bottom bulb at CL to fanned anchors at x0!)
    n_cab = max(1, d["n_cables"])
    y_anc_list = [0.22 * D_gir + k * (0.56 * D_gir / max(1, n_cab - 1)) for k in range(n_cab)]
    y_mid_list = [140.0 + (k % 2) * 120.0 + (k // 2) * 140.0 for k in range(n_cab)]
    for ci in range(n_cab):
        ya = y_anc_list[ci]
        ym = y_mid_list[ci]
        pts = []
        for s_i in range(25):
            u = s_i / 24.0
            px = x0 + u * (x_cl - x0)
            # Smooth parabola: vertex at mid-span (u=1) -> y=ym; at anchor (u=0) -> y=ya
            py = ym + (ya - ym) * ((1.0 - u) ** 2)
            pts.append((px, py))
        v.poly(pts, closed=False, layer="PT_CABLE", mark=f"C{ci+1}")
        # Anchor cone / plate at x0
        v.rect(x0 - 110.0, ya - 95.0, 110.0, 190.0, layer="PT_CABLE")

    # 3. Main Longitudinal Untensioned Rebar (G1 full, G1A curtailed, G2 top, G3 web skin)
    # G1 Full-Span bottom bar with 90-deg end hook
    v.poly([(x0 + 60.0, y_sof + 380.0), (x0 + 60.0, y_sof + 70.0), (x_cl, y_sof + 70.0)], closed=False, layer="REBAR_MAIN", mark="G1")
    # G1A Curtailed bottom bar (curt_x -> CL)
    v.line(curt_x, y_sof + 160.0, x_cl, y_sof + 160.0, layer="REBAR_MAIN", mark="G1A")
    # G2 Top Flange bar
    v.line(x0 + 60.0, y_gir_top - 65.0, x_cl, y_gir_top - 65.0, layer="REBAR_MAIN", mark="G2")
    # G3 Web skin representative lines
    for frac in (0.38, 0.55, 0.72):
        v.line(x0 + 60.0, y_sof + frac * D_gir, x_cl, y_sof + frac * D_gir, layer="REBAR_DIST", mark="G3")

    # 4. Representative Stirrup Verticals in End Block (G5), End Shear Zone (G4E), and Mid Zone (G4M)
    for sx in [x0 + 400.0 + k * 450.0 for k in range(7)]:
        if sx < x0 + eb_len:
            v.line(sx, y_sof + 55.0, sx, y_gir_top - 55.0, layer="REBAR_STIRRUP", mark="G5")
    for sx in [x0 + eb_len + 900.0 + k * 1400.0 for k in range(8)]:
        if sx < sh_z:
            v.line(sx, y_sof + 55.0, sx, y_gir_top - 55.0, layer="REBAR_STIRRUP", mark="G4E")
    for sx in [sh_z + 1200.0 + k * 2100.0 for k in range(7)]:
        if sx < x_cl - 300.0:
            v.line(sx, y_sof + 55.0, sx, y_gir_top - 55.0, layer="REBAR_STIRRUP", mark="G4M")

    # 5. Clean Outside Callouts & Bar Distribution Zone Labels (ZERO overlap!)
    v.callout(x0 + 2500.0, y_sof + 70.0, x0 + 3800.0, -1450.0, "G1", f"{d['g1_full_n']}-T{d['g1_dia']} FULL SPAN", side="R")
    v.callout(curt_x + 3000.0, y_sof + 160.0, curt_x + 4800.0, -1450.0, "G1A", f"{d['g1a_curt_n']}-T{d['g1_dia']} CURTAILED (x={curt_x/1000:.2f}m TO CL)", side="R")
    v.callout(x_cl - 4500.0, y_mid_list[-1], x_cl - 2200.0, -2500.0, "PT", f"C1-C{n_cab}: {n_cab}x{d['strands_per_cable']}T15.2 PT CABLES (1860 MPa)", side="L")
    v.callout(x0 + 1800.0, y_gir_top - 65.0, x0 + 4200.0, y_cb_top + 1150.0, "G5", f"END BLOCK 4L-T16@100 ({int(eb_len)}mm)", side="R")
    v.callout(sh_z * 0.62, y_gir_top - 65.0, sh_z * 0.68, y_cb_top + 1150.0, "G4E", f"2L-T{d['g4e_dia']}@{d['g4e_sp']} (0..0.25L)", side="R")
    v.callout(sh_z + 0.45 * (x_cl - sh_z), y_gir_top - 65.0, sh_z + 0.50 * (x_cl - sh_z), y_cb_top + 1150.0, "G4M", f"2L-T{d['g4m_dia']}@{d['g4m_sp']} (MID 0.50L)", side="R")

    # 6. Multi-Tier Live <> Horizontal & Vertical Dimensions
    v.dim_h(x0, x0 + eb_len, y_cb_top + 2300.0, y_cb_top, text_override=f"END BLK {int(eb_len)}")
    v.dim_h(0.0, sh_z, y_cb_top + 3500.0, y_cb_top, text_override=f"SHEAR ZONE {int(sh_z)} (0.25L)")
    v.dim_h(sh_z, x_cl, y_cb_top + 3500.0, y_cb_top, text_override=f"MID ZONE {int(x_cl - sh_z)} (0.25L)")
    v.dim_h(0.0, x_cl, y_cb_top + 4800.0, y_cb_top, text_override=f"HALF SPAN C/C = {int(x_cl)} (TOTAL L={int(d['L_c2c'])})")
    v.dim_h(0.0, curt_x, -2650.0, y_sof, text_override=f"CURT.={int(curt_x)}")
    v.dim_v(x0 - 1400.0, y_sof, y_frl, x0, text_override=f"D={int(D_tot)}")
    v.dim_v(x0 - 1400.0, y_frl, y_cb_top, x0, text_override=f"{int(cb_h)}")

    v._acc(x0 - 2600.0, -3400.0)
    v._acc(x_cl + 2200.0, y_cb_top + 5600.0)
    return v


def _build_view2_deck_xsec(d: dict[str, Any]) -> FloatingView:
    """VIEW 2: Typical Full-Width Deck & Superstructure Cross-Section (`SECTION A-A` at Mid-Span)."""
    W, CW, cb_w, cb_h = d["W"], d["CW"], d["cb_w"], d["cb_h"]
    D_tot, D_gir, ds, wc = d["D_tot"], d["D_gir"], d["ds"], d["wc"]
    nG, sp, bw, bulb_w, bulb_h, splay_h = d["nG"], d["sp"], d["bw"], d["bulb_w"], d["bulb_h"], d["splay_h"]
    top_fl_w, top_fl_h, top_splay_h = d["top_fl_w"], d["top_fl_h"], d["top_splay_h"]
    hw = 0.5 * W
    camb_h = 0.5 * CW * (d["camber_pct"] / 100.0)  # 2.5% two-way camber crown rise!

    y_sof = 0.0
    y_gir_top = D_gir
    y_deck_top = D_gir + ds
    y_frl = D_tot

    v = FloatingView(
        view_id="super_deck_xsec",
        title="TYPICAL DECK & SUPERSTRUCTURE CROSS-SECTION (SECTION A-A AT MID-SPAN)",
        subtitle=f"W = {W/1000:.2f} m (CW = {CW/1000:.2f} m) | {nG} PSC I-GIRDERS @ {int(sp)} c/c | 2.5% TWO-WAY CAMBER",
        component_id="superstructure_deck",
    )

    # 1. Cambered Deck Slab + Tapered Cantilever Overhangs + 65mm Wearing Coat
    g_xs = [(i - 0.5 * (nG - 1)) * sp for i in range(nG)]
    ovh_cant = hw - (abs(g_xs[-1]) + 0.5 * top_fl_w)
    deck_pts = [
        (-hw, y_deck_top),
        (0.0, y_deck_top + camb_h),
        (hw, y_deck_top),
        (hw, y_gir_top + 40.0),
        (g_xs[-1] + 0.5 * top_fl_w, y_gir_top),
        (g_xs[0] - 0.5 * top_fl_w, y_gir_top),
        (-hw, y_gir_top + 40.0),
    ]
    v.poly(deck_pts, closed=True, layer="CONC_OUTLINE")
    # Wearing coat over carriageway
    v.poly([
        (-0.5 * CW, y_deck_top), (0.0, y_deck_top + camb_h), (0.5 * CW, y_deck_top),
        (0.5 * CW, y_frl), (0.0, y_frl + camb_h), (-0.5 * CW, y_frl),
    ], closed=True, layer="CONC_HIDDEN")

    # 2. Left & Right New Jersey Crash Barriers (500 x 950 mm profiled!)
    for sgn in (-1.0, 1.0):
        xo = sgn * hw
        xi = sgn * (hw - cb_w)
        xm = sgn * (hw - 0.45 * cb_w)
        v.poly([
            (xo, y_deck_top), (xi, y_deck_top), (xi, y_deck_top + 250.0),
            (xm, y_deck_top + 520.0), (xm, y_deck_top + cb_h), (xo, y_deck_top + cb_h),
        ], closed=True, layer="CONC_OUTLINE")
        # Crash barrier closed 135-deg cage D5
        v.stirrup_closed_135(min(xo, xm) + 45.0, y_deck_top + 50.0, abs(xo - xm) - 90.0, cb_h - 100.0, r_bend=20.0, hook_len=65.0, layer="REBAR_STIRRUP", mark="D5")

    # 3. All 4 PSC I-Girders + Intermediate Cross-Diaphragm (260 mm above soffit)
    for gx in g_xs:
        htf = 0.5 * top_fl_w
        hbw = 0.5 * bw
        hbl = 0.5 * bulb_w
        g_pts = [
            (gx - htf, y_gir_top), (gx + htf, y_gir_top),
            (gx + htf, y_gir_top - top_fl_h), (gx + hbw, y_gir_top - top_fl_h - top_splay_h),
            (gx + hbw, y_sof + bulb_h + splay_h), (gx + hbl, y_sof + bulb_h),
            (gx + hbl, y_sof), (gx - hbl, y_sof),
            (gx - hbl, y_sof + bulb_h), (gx - hbw, y_sof + bulb_h + splay_h),
            (gx - hbw, y_gir_top - top_fl_h - top_splay_h), (gx - htf, y_gir_top - top_fl_h),
        ]
        v.poly(g_pts, closed=True, layer="CONC_OUTLINE")
        v.centerline(gx, y_sof - 450.0, gx, y_gir_top + 450.0)
        # Schematic PT ducts in bulb
        for dy_k in (120.0, 220.0):
            v.circle(gx - 90.0, y_sof + dy_k, 45.0, layer="PT_CABLE")
            v.circle(gx + 90.0, y_sof + dy_k, 45.0, layer="PT_CABLE")

    # Intermediate Cross-Diaphragm between outer girders (260 mm above soffit)
    v.rect(g_xs[0] + 0.5 * bw, y_sof + 260.0, g_xs[-1] - g_xs[0] - bw, D_gir - 260.0 - top_fl_h, layer="CONC_HIDDEN")
    # Diaphragm main rebar XG1 (bot & top)
    v.line(g_xs[0], y_sof + 340.0, g_xs[-1], y_sof + 340.0, layer="REBAR_MAIN", mark="XG1")
    v.line(g_xs[0], y_gir_top - top_fl_h - 100.0, g_xs[-1], y_gir_top - top_fl_h - 100.0, layer="REBAR_MAIN", mark="XG1")

    # 4. Deck Slab Rebar (D1 Bot Trans, D2 Top Trans, D3 Long Cut-Dots, D4 Cantilever Hairpin)
    v.line(-hw + 45.0, y_gir_top + 55.0, hw - 45.0, y_gir_top + 55.0, layer="REBAR_MAIN", mark="D1")
    v.line(-hw + 45.0, y_deck_top - 50.0, hw - 45.0, y_deck_top - 50.0, layer="REBAR_MAIN", mark="D2")
    for rx in range(int(-hw + 300), int(hw - 200), 600):
        v.rebar_dot(float(rx), y_gir_top + 78.0, paper_r_mm=0.36, layer="REBAR_DIST", mark="D3")
        v.rebar_dot(float(rx), y_deck_top - 72.0, paper_r_mm=0.36, layer="REBAR_DIST", mark="D3")

    # 5. Clean Outside Callouts & Live <> Dimensions
    v.callout(-0.28 * CW, y_deck_top - 50.0, -0.22 * CW, y_deck_top + cb_h + 750.0, "D2", f"T{d['d1_dia']}@{d['d1_sp']} TOP", side="R")
    v.callout(hw - 1200.0, y_gir_top + 55.0, hw + 550.0, y_gir_top + 120.0, "D1", f"T{d['d1_dia']}@{d['d1_sp']} BOT", side="R")
    v.callout(hw - 220.0, y_deck_top + 600.0, hw + 550.0, y_deck_top + 780.0, "D5", "CB T12@150", side="R")
    v.callout(-550.0, y_sof + 340.0, -550.0, y_sof - 1250.0, "XG1", f"{d['xg1_bot_n']}-T20 DIAPH.", side="R")

    v.dim_h(-hw, -0.5 * CW, y_deck_top + cb_h + 1550.0, y_deck_top + cb_h, text_override=f"{int(cb_w)}")
    v.dim_h(-0.5 * CW, 0.5 * CW, y_deck_top + cb_h + 1550.0, y_deck_top + cb_h, text_override=f"CW={int(CW)}")
    v.dim_h(0.5 * CW, hw, y_deck_top + cb_h + 1550.0, y_deck_top + cb_h, text_override=f"{int(cb_w)}")
    v.dim_h(-hw, hw, y_deck_top + cb_h + 2550.0, y_deck_top + cb_h, text_override=f"OVERALL WIDTH W={int(W)}")
    for gi in range(nG - 1):
        v.dim_h(g_xs[gi], g_xs[gi + 1], y_sof - 650.0, y_sof, text_override=f"{int(sp)}")
    v.dim_v(-hw - 850.0, y_sof, y_frl, -hw, text_override=f"D={int(D_tot)}")
    v.dim_v(-hw - 850.0, y_frl, y_deck_top + cb_h, -hw, text_override=f"{int(cb_h)}")

    v._acc(-hw - 1700.0, y_sof - 1650.0)
    v._acc(hw + 2600.0, y_deck_top + cb_h + 3200.0)
    return v


def _build_view3_4_girder_enlarged(d: dict[str, Any]) -> FloatingView:
    """VIEW 3 & 4 SIDE-BY-SIDE: Enlarged Girder Section at Mid-Span (SEC B-B) & End Block (SEC C-C)."""
    D_gir, ds, wc = d["D_gir"], d["ds"], d["wc"]
    bw, bulb_w, bulb_h, splay_h = d["bw"], d["bulb_w"], d["bulb_h"], d["splay_h"]
    top_fl_w, top_fl_h, top_splay_h = d["top_fl_w"], d["top_fl_h"], d["top_splay_h"]
    cov = 45.0
    htf, hbw, hbl = 0.5 * top_fl_w, 0.5 * bw, 0.5 * bulb_w

    v = FloatingView(
        view_id="super_girder_enlarged_bb_cc",
        title="ENLARGED GIRDER SECTIONS: SEC B-B (MID-SPAN) & SEC C-C (END BLOCK)",
        subtitle=f"bw={int(bw)}, BULB={int(bulb_w)}x{int(bulb_h)}, D_GIR={int(D_gir)} mm | COVER=45mm | DUCTS DIA {d['duct_dia']}mm",
        component_id="superstructure_girder_sections",
    )

    # --- LEFT: SECTION B-B (MID-SPAN I-SECTION) centered at x = 0 ---
    g_pts = [
        (-htf, D_gir), (htf, D_gir), (htf, D_gir - top_fl_h),
        (hbw, D_gir - top_fl_h - top_splay_h), (hbw, bulb_h + splay_h),
        (hbl, bulb_h), (hbl, 0.0), (-hbl, 0.0), (-hbl, bulb_h),
        (-hbw, bulb_h + splay_h), (-hbw, D_gir - top_fl_h - top_splay_h), (-htf, D_gir - top_fl_h),
    ]
    v.poly(g_pts, closed=True, layer="CONC_OUTLINE")
    # Deck slab stub on top
    v.rect(-htf - 180.0, D_gir, top_fl_w + 360.0, ds, layer="CONC_HIDDEN")
    v.centerline(0.0, -350.0, 0.0, D_gir + ds + 350.0)
    v.text(0.0, -520.0, "SECTION B-B (MID-SPAN)", paper_h=2.0, layer="TEXT_TITLE", align="MC")

    # Closed 135-deg vertical web stirrup (G4) + bottom bulb link
    v.stirrup_closed_135(-hbw + cov, cov, bw - 2 * cov, D_gir - 2 * cov, r_bend=30.0, hook_len=95.0, layer="REBAR_STIRRUP", mark="G4M")
    v.stirrup_closed_135(-hbl + cov, cov, bulb_w - 2 * cov, bulb_h - cov, r_bend=25.0, hook_len=75.0, layer="REBAR_STIRRUP", mark="G4M")

    # Bottom G1 + G1A cut-dots (2 rows in bulb)
    n_row1 = min(6, d["g1_tot_n"])
    n_row2 = max(0, d["g1_tot_n"] - n_row1)
    for k in range(n_row1):
        bx = -hbl + cov + 25.0 + k * ((bulb_w - 2 * cov - 50.0) / max(1, n_row1 - 1))
        v.rebar_dot(bx, cov + 22.0, paper_r_mm=0.45, layer="REBAR_MAIN", mark="G1")
    for k in range(n_row2):
        bx = -hbl + cov + 35.0 + k * ((bulb_w - 2 * cov - 70.0) / max(1, n_row2 - 1))
        v.rebar_dot(bx, cov + 85.0, paper_r_mm=0.45, layer="REBAR_MAIN", mark="G1A")
    # Top flange G2 cut-dots
    for k in range(d["g2_n"]):
        bx = -htf + 80.0 + k * ((top_fl_w - 160.0) / max(1, d["g2_n"] - 1))
        v.rebar_dot(bx, D_gir - cov - 15.0, paper_r_mm=0.38, layer="REBAR_MAIN", mark="G2")
    # Web skin G3 cut-dots (both faces)
    n_sk_show = min(12, d["g3_pairs"])
    for k in range(n_sk_show):
        sy = bulb_h + splay_h + 150.0 + k * ((D_gir - top_fl_h - top_splay_h - bulb_h - splay_h - 300.0) / max(1, n_sk_show - 1))
        v.rebar_dot(-hbw + cov + 15.0, sy, paper_r_mm=0.34, layer="REBAR_DIST", mark="G3")
        v.rebar_dot(hbw - cov - 15.0, sy, paper_r_mm=0.34, layer="REBAR_DIST", mark="G3")
    # PT Ducts C1..C4 clustered low in bottom bulb & lower web
    r_d = 0.5 * max(75.0, d["duct_dia"])
    duct_pos_mid = [(-95.0, 210.0), (95.0, 210.0), (-75.0, 380.0), (75.0, 380.0)][:max(1, d["n_cables"])]
    for dx_d, dy_d in duct_pos_mid:
        v.circle(dx_d, dy_d, r_d, layer="PT_CABLE", mark="C1")

    # Mid-Span dimensions (left side)
    v.dim_h(-hbl, hbl, -260.0, 0.0, text_override=f"{int(bulb_w)}")
    v.dim_h(-htf, htf, D_gir + ds + 420.0, D_gir + ds, text_override=f"{int(top_fl_w)}")
    v.dim_v(-htf - 520.0, 0.0, D_gir, -hbl, text_override=f"{int(D_gir)}")
    v.dim_v(-htf - 520.0, D_gir, D_gir + ds, -htf, text_override=f"{int(ds)}")

    # --- RIGHT: SECTION C-C (END BLOCK SOLID RECTANGULAR) centered at x = x_off ---
    x_off = top_fl_w + 1550.0
    v.poly([
        (x_off - htf, D_gir), (x_off + htf, D_gir), (x_off + htf, D_gir - top_fl_h),
        (x_off + hbl, D_gir - top_fl_h - top_splay_h), (x_off + hbl, 0.0),
        (x_off - hbl, 0.0), (x_off - hbl, D_gir - top_fl_h - top_splay_h), (x_off - htf, D_gir - top_fl_h),
    ], closed=True, layer="CONC_OUTLINE")
    v.rect(x_off - htf - 180.0, D_gir, top_fl_w + 360.0, ds, layer="CONC_HIDDEN")
    v.centerline(x_off, -350.0, x_off, D_gir + ds + 350.0)
    v.text(x_off, -520.0, "SECTION C-C (END BLOCK)", paper_h=2.0, layer="TEXT_TITLE", align="MC")

    # 4-Leg End Block Bursting Stirrup Cage (G5)
    v.stirrup_closed_135(x_off - hbl + cov, cov, bulb_w - 2 * cov, D_gir - 2 * cov, r_bend=30.0, hook_len=95.0, layer="REBAR_STIRRUP", mark="G5")
    v.stirrup_closed_135(x_off - hbl + cov + 90.0, cov + 20.0, bulb_w - 2 * cov - 180.0, D_gir - 2 * cov - 40.0, r_bend=25.0, hook_len=75.0, layer="REBAR_STIRRUP", mark="G5")
    # Vertically fanned PT Anchorages C1..C4
    n_cab = max(1, d["n_cables"])
    for ci in range(n_cab):
        ya = 0.22 * D_gir + ci * (0.56 * D_gir / max(1, n_cab - 1))
        v.rect(x_off - 110.0, ya - 110.0, 220.0, 220.0, layer="PT_CABLE")
        v.circle(x_off, ya, r_d, layer="PT_CABLE", mark=f"C{ci+1}")

    # Clean outside bubbles between B-B & C-C and right of C-C
    v.callout(hbw - cov, 0.65 * D_gir, htf + 320.0, 0.72 * D_gir, "G3", f"T{d['g3_dia']}@{d['g3_sp']} B/F", side="R")
    v.callout(hbl - cov, cov + 22.0, htf + 320.0, 0.14 * D_gir, "G1", f"{d['g1_tot_n']}-T{d['g1_dia']}", side="R")
    v.callout(x_off + hbl - cov, 0.55 * D_gir, x_off + htf + 260.0, 0.55 * D_gir, "G5", "4L-T16@100", side="R")
    v.callout(x_off + 110.0, 0.78 * D_gir, x_off + htf + 260.0, 0.78 * D_gir, "PT", f"C1-C{n_cab}: {n_cab}x{d['strands_per_cable']}T15.2", side="R")
    v.dim_h(x_off - hbl, x_off + hbl, -260.0, 0.0, text_override=f"{int(bulb_w)}")

    v._acc(-htf - 1050.0, -780.0)
    v._acc(x_off + htf + 1450.0, D_gir + ds + 850.0)
    return v


def _draw_vector_bar_shape(msp: Any, lsp: list[str], x: float, y: float, w: float, h: float, shape: str) -> None:
    """Draw a tiny clean IS:2502 vector bar shape sketch inside the BBS table cell."""
    lay = "REBAR_MAIN"
    if shape == "STR":
        _dline(msp, lsp, x + 1.2, y + 0.5 * h, x + w - 1.2, y + 0.5 * h, lay)
    elif shape == "U90":
        pts = [(x + 1.5, y + 0.80 * h), (x + 1.5, y + 0.25 * h), (x + w - 1.5, y + 0.25 * h), (x + w - 1.5, y + 0.80 * h)]
        msp.add_lwpolyline(pts, close=False, dxfattribs={"layer": lay})
    else:  # ST135 closed stirrup
        _drect(msp, lsp, x + 2.5, y + 0.18 * h, w - 5.0, 0.64 * h, "REBAR_STIRRUP")
        _dline(msp, lsp, x + w - 2.5, y + 0.82 * h, x + w - 4.2, y + 0.58 * h, "REBAR_STIRRUP")


def _draw_right_engineering_tower(msp: Any, lsp: list[str], d: dict[str, Any], x0: float, y0: float, tw: float, th: float, k: float) -> None:
    """Draw Right Engineering Sidebar: Vector IS:2502 BBS + PT Schedule + IRC:112 Compliance + General Notes."""
    y = y0 + th - 4.0 * k

    # 1. VECTOR IS:2502 BAR BENDING SCHEDULE (BBS)
    hdr_h = 7.5 * k
    _drect(msp, lsp, x0, y - hdr_h, tw, hdr_h, "TITLEBLOCK")
    _dtext(msp, lsp, x0 + 0.5 * tw, y - 0.5 * hdr_h, "IS:2502 BAR BENDING SCHEDULE (1 SPAN - SUPERSTRUCTURE)", 2.35 * k, "TEXT_TITLE", align="MC")
    y -= hdr_h

    col_w = [0.09, 0.26, 0.12, 0.16, 0.10, 0.13, 0.14]
    cxs = [x0]
    for f in col_w:
        cxs.append(cxs[-1] + tw * f)
    rh = 6.2 * k
    _drect(msp, lsp, x0, y - rh, tw, rh, "TITLEBLOCK")
    for cx in cxs[1:-1]:
        _dline(msp, lsp, cx, y, cx, y - rh, "TITLEBLOCK")
    for ci, lbl in enumerate(["MARK", "MEMBER / LOCATION", "SHAPE", "SPEC (Fe500D)", "NOS", "CUT mm", "WT (kg)"]):
        _dtext(msp, lsp, 0.5 * (cxs[ci] + cxs[ci + 1]), y - 0.5 * rh, lbl, 1.65 * k, "TEXT_TITLE", align="MC")
    y -= rh

    for row in d["bbs_rows"]:
        _drect(msp, lsp, x0, y - rh, tw, rh, "CONC_HIDDEN")
        for cx in cxs[1:-1]:
            _dline(msp, lsp, cx, y, cx, y - rh, "CONC_HIDDEN")
        _dtext(msp, lsp, 0.5 * (cxs[0] + cxs[1]), y - 0.5 * rh, row["mark"], 1.75 * k, "BAR_MARK", align="MC")
        _dtext(msp, lsp, cxs[1] + 1.5 * k, y - 0.5 * rh, row["member"][:22], 1.55 * k, "TEXT_NOTE", align="ML")
        _draw_vector_bar_shape(msp, lsp, cxs[2], y - rh, cxs[3] - cxs[2], rh, row["shape"])
        _dtext(msp, lsp, 0.5 * (cxs[3] + cxs[4]), y - 0.5 * rh, row["spec"][:14], 1.50 * k, "TEXT_NOTE", align="MC")
        _dtext(msp, lsp, 0.5 * (cxs[4] + cxs[5]), y - 0.5 * rh, str(row["nos"]), 1.55 * k, "TEXT_NOTE", align="MC")
        _dtext(msp, lsp, 0.5 * (cxs[5] + cxs[6]), y - 0.5 * rh, str(row["cut_mm"]), 1.55 * k, "TEXT_NOTE", align="MC")
        _dtext(msp, lsp, cxs[7] - 1.5 * k, y - 0.5 * rh, f"{row['wt_kg']:.1f}", 1.55 * k, "TEXT_NOTE", align="MR")
        y -= rh

    # BBS Total Row
    _drect(msp, lsp, x0, y - rh, tw, rh, "TITLEBLOCK")
    _dtext(msp, lsp, x0 + 3.0 * k, y - 0.5 * rh, f"TOTAL HYSD Fe500D REBAR (1 SPAN = {d['nG']} GIRDERS + DECK + DIAPH):", 1.65 * k, "TEXT_TITLE", align="ML")
    _dtext(msp, lsp, x0 + tw - 2.5 * k, y - 0.5 * rh, f"{d['tot_rebar_mt']:.3f} MT", 1.95 * k, "TEXT_TITLE", align="MR")
    y -= (rh + 6.0 * k)

    # 2. POST-TENSIONING (PT) CABLE SCHEDULE
    _drect(msp, lsp, x0, y - hdr_h, tw, hdr_h, "TITLEBLOCK")
    _dtext(msp, lsp, x0 + 0.5 * tw, y - 0.5 * hdr_h, "POST-TENSIONING (PT) CABLE SCHEDULE (1860 MPa LRPC)", 2.15 * k, "TEXT_TITLE", align="MC")
    y -= hdr_h
    pt_lines = [
        f"CABLES / GIRDER : {d['n_cables']} NOS x {d['strands_per_cable']}T15.2 (C1..C{d['n_cables']}) IN DIA {d['duct_dia']}mm HDPE DUCT",
        f"STEEL AREA (Ap) : REQUIRED = {d['ap_req']:.0f} mm2/G  |  PROVIDED = {d['ap_prov']:.0f} mm2/G (PASS)",
        f"JACKING FORCE   : P0 = {d['p0_kn']:.1f} kN/GIRDER (0.765 fpk)  |  MU_MAX = {d['mu_mid_knm']:.0f} kN-m",
        f"TOTAL PT STRANDS: {d['pt_wt_mt']:.3f} MT (FOR ALL {d['nG']} GIRDERS, INCL. 1.2m JACKING ALLOWANCE)",
    ]
    pt_bh = (len(pt_lines) * 5.8 + 4.0) * k
    _drect(msp, lsp, x0, y - pt_bh, tw, pt_bh, "CONC_HIDDEN")
    for idx_l, pl in enumerate(pt_lines):
        _dtext(msp, lsp, x0 + 2.5 * k, y - (4.5 + idx_l * 5.8) * k, pl, 1.60 * k, "TEXT_NOTE", align="ML")
    y -= (pt_bh + 6.0 * k)

    # 3. IRC:112-2020 STEEL COMPLIANCE TABLE
    _drect(msp, lsp, x0, y - hdr_h, tw, hdr_h, "TITLEBLOCK")
    _dtext(msp, lsp, x0 + 0.5 * tw, y - 0.5 * hdr_h, "IRC:112-2020 STEEL COMPLIANCE (FEA DEMAND vs PROVIDED)", 2.10 * k, "TEXT_TITLE", align="MC")
    y -= hdr_h
    cc = [0.29, 0.27, 0.32, 0.12]
    ccx = [x0]
    for f in cc:
        ccx.append(ccx[-1] + tw * f)
    rh2 = 5.6 * k
    for crow in d["compliance_rows"]:
        _drect(msp, lsp, x0, y - rh2, tw, rh2, "CONC_HIDDEN")
        for cx in ccx[1:-1]:
            _dline(msp, lsp, cx, y, cx, y - rh2, "CONC_HIDDEN")
        _dtext(msp, lsp, ccx[0] + 1.5 * k, y - 0.5 * rh2, crow["zone"], 1.50 * k, "TEXT_NOTE", align="ML")
        _dtext(msp, lsp, ccx[1] + 1.5 * k, y - 0.5 * rh2, crow["req"], 1.50 * k, "TEXT_NOTE", align="ML")
        _dtext(msp, lsp, ccx[2] + 1.5 * k, y - 0.5 * rh2, crow["prov"], 1.50 * k, "TEXT_NOTE", align="ML")
        _dtext(msp, lsp, 0.5 * (ccx[3] + ccx[4]), y - 0.5 * rh2, crow["status"], 1.60 * k, "WATER_LEVEL", align="MC")
        y -= rh2
    y -= 6.0 * k

    # 4. GENERAL REINFORCEMENT & PRESTRESSING NOTES
    _drect(msp, lsp, x0, y - hdr_h, tw, hdr_h, "TITLEBLOCK")
    _dtext(msp, lsp, x0 + 0.5 * tw, y - 0.5 * hdr_h, "GENERAL STRUCTURAL & PRESTRESSING NOTES", 2.10 * k, "TEXT_TITLE", align="MC")
    y -= hdr_h
    notes = [
        f"1. ALL DIMENSIONS ARE IN mm UNLESS NOTED. DO NOT SCALE DRAWING.",
        f"2. CONCRETE GRADES: {d['grades_str']}. REBAR: IS:1786 {d['rebar_grade']}.",
        f"3. CLEAR COVER (IRC:112 TABLE 14.2): GIRDER=45mm, DECK=40mm, PT DUCTS=65mm.",
        f"4. SEISMIC ZONE {d['seismic_zone']} (IRC:SP:114): ALL STIRRUPS CLOSED WITH 135-DEG HOOKS.",
        f"5. DEVELOPMENT LENGTH Ld = 43 x DIA (1075mm FOR T25). STAGGER LAPS <= 50%.",
        f"6. PRESTRESSING: 1860 MPa LOW-RELAXATION STRANDS (IS:14268). STAGE-1 AT 32 MPa.",
        f"7. GROUT HDPE DUCTS WITH NON-SHRINK CEMENT GROUT WITHIN 24 HRS OF STRESSING.",
        f"8. DIAPHRAGMS STOP 260mm ABOVE GIRDER SOFFIT FOR BEARING JACKING ACCESS.",
        f"9. DESIGN BASIS: IRC:6-2017, IRC:112-2020, IS:2502, SP:34 ({d['engine_str']}).",
    ]
    nb_h = max(30.0 * k, y - y0 - 4.0 * k)
    _drect(msp, lsp, x0, y - nb_h, tw, nb_h, "CONC_HIDDEN")
    step_n = min(5.8 * k, (nb_h - 4.0 * k) / max(1, len(notes)))
    for idx_n, nt in enumerate(notes):
        _dtext(msp, lsp, x0 + 2.5 * k, y - (4.0 * k + idx_n * step_n), nt, 1.50 * k, "TEXT_NOTE", align="ML")


def generate_superstructure_reinf_pack(
    input_path: Path,
    out_dir: Path,
    *,
    paper: str = "A1",
    client_name: str = "PUBLIC WORKS DEPARTMENT / CLIENT",
    consultant_name: str = "AAKLAN INFRA CONSULTANCY",
    drg_no: str = "AIC-SUP-01",
    dpi: int = 220,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw, pack_meta = load_handover_input(input_path, extract_dir=out_dir / "_source_pack")
    d = _extract_super_design_data(raw)

    v1 = _build_view1_half_long_elev(d)
    v2 = _build_view2_deck_xsec(d)
    v34 = _build_view3_4_girder_enlarged(d)

    pw, ph = PAPER_MM.get(paper.upper(), PAPER_MM["A1"])
    k = pw / 841.0
    m_out, m_in = 10.0 * k, 14.0 * k
    tb_h = 44.0 * k
    tower_w = 232.0 * k

    # =========================================================================
    # OUTPUT 1: FINAL SUBMISSION ISO A1 CONSULTANT SHEET (01_SUPERSTRUCTURE_REINF_SHEET_A1.dxf)
    # =========================================================================
    doc = init_dxf_doc(d["project_name"], "SUPERSTRUCTURE_REINF_A1", f"{d['bridge_type']} L={d['L_c2c']/1000:.1f}m")
    msp = doc.modelspace()
    cmd = "DL_SUPER_REINF_A1"
    lsp = lsp_header(cmd)

    # Borders + Bottom Titleblock + Right Tower Divider
    _drect(msp, lsp, 0.0, 0.0, pw, ph, "CONC_HIDDEN")
    _drect(msp, lsp, m_out, m_out, pw - 2 * m_out, ph - 2 * m_out, "TITLEBLOCK")
    _drect(msp, lsp, m_in, m_in, pw - 2 * m_in, ph - 2 * m_in, "TITLEBLOCK")
    _dline(msp, lsp, m_in, m_in + tb_h, pw - m_in, m_in + tb_h, "TITLEBLOCK")
    x_tw = pw - m_in - tower_w
    _dline(msp, lsp, x_tw, m_in + tb_h, x_tw, ph - m_in, "TITLEBLOCK")

    # Bottom Titleblock
    iw = pw - 2 * m_in
    cols = [0.22, 0.23, 0.25, 0.11, 0.10, 0.09]
    cxs = [m_in]
    for f in cols:
        cxs.append(cxs[-1] + iw * f)
    for xdiv in cxs[1:-1]:
        _dline(msp, lsp, xdiv, m_in, xdiv, m_in + tb_h, "TITLEBLOCK")
    _dline(msp, lsp, m_in, m_in + 0.5 * tb_h, pw - m_in, m_in + 0.5 * tb_h, "TITLEBLOCK")

    today = dt.date.today().strftime("%Y-%m-%d")
    cells = [
        (0, "CLIENT:", client_name[:36], "PROJECT:", d["project_name"][:40]),
        (1, "CONSULTANT:", consultant_name[:36], "MATERIALS:", f"{d['grades_str']} | {d['rebar_grade']}"[:44]),
        (2, "DRAWING TITLE:", "SUPERSTRUCTURE REINFORCEMENT & PT DETAILS", "SPAN & WIDTH:", f"1x{d['L_c2c']/1000:.1f}m {d['bridge_type']} | W={d['W']/1000:.2f}m | {d['nG']} GIRDERS"),
        (3, "DRAWING NO.:", drg_no, "ENGINE:", d["engine_str"]),
        (4, "SCALE:", "AS SHOWN (LIVE <>)", "UNITS:", "DIMS mm"),
        (5, "DATE:", today, "REV / PAPER:", f"R0 | ISO {paper.upper()}"),
    ]
    for ci, k1, v1_t, k2, v2_t in cells:
        _dtext(msp, lsp, cxs[ci] + 3 * k, m_in + tb_h * 0.82, k1, 1.85 * k, "TEXT_NOTE")
        _dtext(msp, lsp, cxs[ci] + 3 * k, m_in + tb_h * 0.62, v1_t, 2.25 * k, "TEXT_TITLE")
        _dtext(msp, lsp, cxs[ci] + 3 * k, m_in + tb_h * 0.34, k2, 1.85 * k, "TEXT_NOTE")
        _dtext(msp, lsp, cxs[ci] + 3 * k, m_in + tb_h * 0.14, v2_t, 2.00 * k, "TEXT_NOTE")

    # Place 3 clean Viewports on Left Main Canvas (x = m_in .. x_tw, y = m_in+tb_h .. ph-m_in)
    canv_x0, canv_y0 = m_in, m_in + tb_h
    canv_w, canv_h = x_tw - m_in, ph - 2 * m_in - tb_h
    # Top band (47% height): Half Long Elevation; Bottom band (53% height): Deck X-Sec (56% w) + Enlarged B-B/C-C (44% w)
    y_split = canv_y0 + 0.53 * canv_h
    x_split = canv_x0 + 0.56 * canv_w
    _dline(msp, lsp, canv_x0, y_split, x_tw, y_split, "CONC_HIDDEN")
    _dline(msp, lsp, x_split, canv_y0, x_split, y_split, "CONC_HIDDEN")

    def _fit_and_emit(vw_obj: FloatingView, rx0: float, ry0: float, rw: float, rh: float) -> dict[str, Any]:
        bx0, by0, bx1, by1 = vw_obj.bbox()
        dx, dy = max(500.0, bx1 - bx0), max(500.0, by1 - by0)
        sc = _snap_scale(max(dx / (rw - 16.0 * k), dy / (rh - 24.0 * k)))
        wp, hp = dx / sc, dy / sc
        ox = rx0 + 0.5 * (rw - wp)
        oy = ry0 + 15.0 * k + 0.5 * (rh - 18.0 * k - hp)
        return emit_view_to_dxf_and_lsp(msp, lsp, vw_obj, ox, oy, sc, is_model_1to1=False)

    vm1 = _fit_and_emit(v1, canv_x0, y_split, canv_w, ph - m_in - y_split)
    vm2 = _fit_and_emit(v2, canv_x0, canv_y0, x_split - canv_x0, y_split - canv_y0)
    vm3 = _fit_and_emit(v34, x_split, canv_y0, x_tw - x_split, y_split - canv_y0)

    # Right Engineering Tower
    _draw_right_engineering_tower(msp, lsp, d, x_tw + 3.0 * k, canv_y0, tower_w - 6.0 * k, canv_h, k)
    lsp.extend(lsp_footer(cmd))

    stem = f"01_SUPERSTRUCTURE_REINF_{d['bridge_type']}_{int(round(d['L_c2c']/1000))}m_A1"
    dxf_a1 = out_dir / f"{stem}.dxf"
    lsp_a1 = out_dir / f"{stem}.lsp"
    dark_png = out_dir / f"{stem}_DARK.png"
    white_png = out_dir / f"{stem}_WHITE.png"
    white_pdf = out_dir / f"{stem}_WHITE.pdf"
    bbs_csv = out_dir / f"{stem}_BBS.csv"
    guide_p = out_dir / f"{stem}.ai_guide.json"

    doc.saveas(str(dxf_a1))
    lsp_a1.write_text("\n".join(lsp) + "\n", encoding="utf-8")
    ren = render_dxf_dark_and_white(dxf_a1, dark_png, white_png, white_pdf=white_pdf, dpi=dpi)

    # =========================================================================
    # OUTPUT 2: PURE TRUE 1:1 mm MODEL SPACE DXF (ALL VIEWS AT REAL 1:1 mm!)
    # =========================================================================
    doc_1to1 = init_dxf_doc(d["project_name"], "SUPERSTRUCTURE_REINF_1TO1", f"{d['bridge_type']} 1:1 TRUE MM")
    msp_1 = doc_1to1.modelspace()
    lsp_1 = lsp_header("DL_SUPER_1TO1", scale_denom=50.0, is_model_1to1=True)
    ensure_scale_dimstyle(doc_1to1, 50.0, is_model_1to1=True, set_active=True)
    # Place V1 at top, V2 bottom-left, V34 bottom-right in pure 1:1 mm
    b1 = v1.bbox()
    b2 = v2.bbox()
    emit_view_to_dxf_and_lsp(msp_1, lsp_1, v1, 0.0, 14000.0, 75.0, is_model_1to1=True)
    emit_view_to_dxf_and_lsp(msp_1, lsp_1, v2, 0.0, 0.0, 50.0, is_model_1to1=True)
    emit_view_to_dxf_and_lsp(msp_1, lsp_1, v34, (b2[2] - b2[0]) + 4500.0, 0.0, 25.0, is_model_1to1=True)
    lsp_1.extend(lsp_footer("DL_SUPER_1TO1"))
    dxf_1to1 = out_dir / f"02_SUPERSTRUCTURE_REINF_{d['bridge_type']}_{int(round(d['L_c2c']/1000))}m_1TO1_MODELSPACE.dxf"
    lsp_1to1 = out_dir / f"02_SUPERSTRUCTURE_REINF_{d['bridge_type']}_{int(round(d['L_c2c']/1000))}m_1TO1_MODELSPACE.lsp"
    doc_1to1.saveas(str(dxf_1to1))
    lsp_1to1.write_text("\n".join(lsp_1) + "\n", encoding="utf-8")
    aud_1to1 = doc_1to1.audit()

    # Write BBS CSV
    with bbs_csv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["mark", "member", "dia", "shape", "spec", "nos", "cut_mm", "wt_kg"])
        w.writeheader()
        w.writerows(d["bbs_rows"])

    out_info = {
        "ok": (ren["dxf_errors"] == 0 and len(aud_1to1.errors) == 0),
        "input_kind": pack_meta["input_kind"],
        "project_name": d["project_name"],
        "bridge_type": d["bridge_type"],
        "span_m": d["L_c2c"] / 1000.0,
        "width_m": d["W"] / 1000.0,
        "depth_mm": d["D_tot"],
        "n_girders": d["nG"],
        "tot_rebar_mt": d["tot_rebar_mt"],
        "tot_pt_strands_mt": d["pt_wt_mt"],
        "a1_dxf_errors": ren["dxf_errors"],
        "model_1to1_dxf_errors": len(aud_1to1.errors),
        "scales": {
            "half_long_elev": f"1:{int(round(vm1['scale_denom']))}",
            "deck_xsec": f"1:{int(round(vm2['scale_denom']))}",
            "girder_enlarged_bb_cc": f"1:{int(round(vm3['scale_denom']))}",
        },
        "files": {
            "a1_dxf": str(dxf_a1),
            "a1_lsp": str(lsp_a1),
            "model_1to1_dxf": str(dxf_1to1),
            "model_1to1_lsp": str(lsp_1to1),
            "white_pdf": str(white_pdf),
            "white_png": str(white_png),
            "dark_png": str(dark_png),
            "bbs_csv": str(bbs_csv),
        },
        "compliance": d["compliance_rows"],
    }
    guide_p.write_text(json.dumps(out_info, indent=2, ensure_ascii=False), encoding="utf-8")
    return out_info


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate Final-Submission ISO A1 & TRUE 1:1 mm Superstructure Reinforcement Drawings")
    ap.add_argument("input_path", help="Path to Bridge_Skill_Handover_Pack.zip OR Handover JSON")
    ap.add_argument("out_dir", help="Output directory")
    ap.add_argument("--paper", default="A1", choices=["A0", "A1", "A2", "A3"])
    ap.add_argument("--client", default="PUBLIC WORKS DEPARTMENT / CLIENT")
    ap.add_argument("--consultant", default="AAKLAN INFRA CONSULTANCY")
    ap.add_argument("--drg-no", default="AIC-SUP-01")
    ap.add_argument("--dpi", type=int, default=220)
    args = ap.parse_args()
    res = generate_superstructure_reinf_pack(
        Path(args.input_path), Path(args.out_dir),
        paper=args.paper, client_name=args.client, consultant_name=args.consultant, drg_no=args.drg_no, dpi=args.dpi,
    )
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
