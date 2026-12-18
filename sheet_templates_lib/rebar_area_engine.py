# -*- coding: utf-8 -*-
"""IRC:112-2020 / IS:1786 / IRC:78 Parametric Bar-Area Auto-Sizer, Cover-Locked Coordinate Solver & Zero-Deficit Compliance Engine.

Used by Draftsman Step-by-Step Component Builders & Standardized Sheet Templates to guarantee:
  1. EVERY flexural, shear, side-face & slab rebar zone is sized dynamically from actual `Ast_req` / `Asv/s_req`
     (NEVER copied blindly from a fixed reference span!).
  2. `Ast_provided >= max(Ast_req, Ast_min)` and `Asv/s_provided >= max(Asv/s_req, Asv/s_min)` with `0 DEFICIT`.
  3. Exact clear spacing (`>= max(dia, 40 mm)`) and exact multi-layer `(x_mm, y_mm)` dot coordinates strictly
     inside the closed stirrup inner bend radius (`0` bar-outside-concrete by mathematical construction!).
  4. Conditional bar generation: skips curtailment bars, side-face skin bars (`d_web <= 750 mm`), or extra
     stirrup legs automatically whenever structural demand does not require them.
"""
from __future__ import annotations

import math
from typing import Any

STD_DIAS = (10, 12, 16, 20, 25, 28, 32)
STD_PITCHES = (200, 175, 150, 125, 100, 90, 75)

# IRC:112-2020 Table 6.5 (f_ctm in MPa by concrete grade fck)
FCTM_BY_FCK = {25: 2.6, 30: 2.9, 35: 3.2, 40: 3.5, 45: 3.8, 50: 4.1, 55: 4.2, 60: 4.4}
# IRC:112 Ld / d ratios (Fe-500D / Fe-550D tension anchorage, rounded to clean design factors)
LD_FACTOR_FE500D = {25: 57, 30: 51, 35: 47, 40: 43, 45: 40, 50: 38, 55: 36, 60: 34}


def bar_area_mm2(dia_mm: int | float) -> float:
    return math.pi * 0.25 * (float(dia_mm) ** 2)


def bar_unit_wt_kg_m(dia_mm: int | float) -> float:
    return (float(dia_mm) ** 2) / 162.2


def fctm_mpa(fck_mpa: int | float) -> float:
    g = min(FCTM_BY_FCK.keys(), key=lambda k: abs(k - float(fck_mpa)))
    return FCTM_BY_FCK[g]


def ld_mm(dia_mm: int, fck_mpa: int = 35, fy_mpa: int = 500) -> int:
    g = min(LD_FACTOR_FE500D.keys(), key=lambda k: abs(k - int(fck_mpa)))
    fac = LD_FACTOR_FE500D[g] * (float(fy_mpa) / 500.0)
    return int(math.ceil((dia_mm * fac) / 25.0) * 25)


def irc112_ast_min_beam_mm2(b_t_mm: float, d_eff_mm: float, fck_mpa: int = 35, fy_mpa: int = 500) -> float:
    """IRC:112-2020 Cl. 16.5.1.1: As,min = max(0.26 * (fctm/fyk) * bt * d, 0.0013 * bt * d)."""
    a1 = 0.26 * (fctm_mpa(fck_mpa) / float(fy_mpa)) * float(b_t_mm) * float(d_eff_mm)
    a2 = 0.0013 * float(b_t_mm) * float(d_eff_mm)
    return round(max(a1, a2), 1)


def irc112_asv_s_min_mm2_per_mm(b_w_mm: float, fck_mpa: int = 35, fy_mpa: int = 500) -> float:
    """IRC:112-2020 Cl. 16.5.2: rho_w,min = 0.072 * sqrt(fck) / fyk -> Asv/s >= rho_w,min * bw."""
    rho_min = 0.072 * math.sqrt(float(fck_mpa)) / float(fy_mpa)
    return round(rho_min * float(b_w_mm), 4)


def compute_layer_dot_coordinates(
    n_total: int,
    dia_mm: int,
    x_inner_left: float,
    x_inner_right: float,
    y_first_layer_center: float,
    layer_step_dy: float,
    *,
    direction_up: bool = True,
    min_clear_gap_mm: float = 40.0,
) -> list[dict[str, Any]]:
    """Compute exact cover-locked, stirrup-tangential multi-layer bar coordinates `(x, y)` strictly inside concrete.

    Returns list of layer dicts: `[{"layer": 1, "y": ..., "xs": [...], "count": ...}, ...]`.
    """
    inner_span = max(float(dia_mm), float(x_inner_right) - float(x_inner_left))
    min_pitch = float(dia_mm) + max(float(dia_mm), float(min_clear_gap_mm))
    max_per_layer = max(2, int(math.floor(inner_span / min_pitch)) + 1)

    remaining = int(n_total)
    layers: list[dict[str, Any]] = []
    layer_idx = 0
    while remaining > 0:
        cnt = min(remaining, max_per_layer)
        # Keep symmetric count on upper layers when remaining allows clean split
        if remaining > max_per_layer and (remaining - cnt) == 1 and cnt > 2:
            cnt -= 1
        y_ly = float(y_first_layer_center) + (layer_idx * abs(float(layer_step_dy)) * (1.0 if direction_up else -1.0))
        if cnt == 1:
            xs = [0.5 * (x_inner_left + x_inner_right)]
        else:
            step_x = (x_inner_right - x_inner_left) / float(cnt - 1)
            xs = [round(x_inner_left + i * step_x, 2) for i in range(cnt)]
        layers.append({
            "layer": layer_idx + 1,
            "y": round(y_ly, 2),
            "xs": xs,
            "count": cnt,
            "clear_gap_mm": round(((x_inner_right - x_inner_left) / max(1, cnt - 1)) - dia_mm, 1) if cnt > 1 else inner_span,
        })
        remaining -= cnt
        layer_idx += 1
    return layers


def size_flexural_bars(
    zone_name: str,
    ast_req_mm2: float,
    b_zone_mm: float,
    d_eff_mm: float,
    cover_mm: float = 40.0,
    stirrup_dia_mm: int = 12,
    fck_mpa: int = 35,
    fy_mpa: int = 500,
    preferred_dias: tuple[int, ...] = (25, 28, 32, 20, 16),
    min_nos: int = 4,
    allow_curtailment: bool = False,
    ast_support_mm2: float = 0.0,
) -> dict[str, Any]:
    """Deterministically size main flexural bars from `Ast_req` + `IRC:112 Ast_min`, with exact layer fit & optional curtailment."""
    ast_min = irc112_ast_min_beam_mm2(b_zone_mm, d_eff_mm, fck_mpa, fy_mpa)
    gov_ast = max(float(ast_req_mm2), ast_min, 200.0)
    usable_w = max(120.0, float(b_zone_mm) - 2.0 * (float(cover_mm) + float(stirrup_dia_mm)))

    best: dict[str, Any] | None = None
    for d in preferred_dias:
        a1 = bar_area_mm2(d)
        nos = max(int(min_nos), int(math.ceil(gov_ast / a1)))
        if nos > 3 and nos % 2 == 1:
            nos += 1
        eff_span = max(float(d), usable_w - float(d))
        min_pitch = float(d) + max(float(d), 40.0)
        max_per_layer = max(2, int(math.floor(eff_span / min_pitch)) + 1)
        n_layers = int(math.ceil(nos / max_per_layer))
        prov = nos * a1
        # Prefer <= 2 layers, economical excess steel, and practical bar count
        layer_pen = 0.0 if n_layers <= 2 else (n_layers - 2) * 8000.0
        excess_pen = prov - gov_ast
        score = layer_pen + excess_pen + 25.0 * nos + (300.0 if d == 32 and nos <= 6 else 0.0)
        cand = {
            "zone": zone_name,
            "dia_mm": int(d),
            "nos_total": int(nos),
            "max_per_layer": int(max_per_layer),
            "layers_count": int(n_layers),
            "ast_req_mm2": round(float(ast_req_mm2), 1),
            "ast_min_mm2": round(ast_min, 1),
            "ast_gov_mm2": round(gov_ast, 1),
            "ast_prov_mm2": round(prov, 1),
            "dc_ratio": round(gov_ast / max(1.0, prov), 3),
            "status": "PASS" if prov >= gov_ast * 0.999 else "DEFICIT",
            "_score": score,
        }
        if best is None or cand["_score"] < best["_score"]:
            best = cand

    assert best is not None
    best.pop("_score", None)

    # Smart conditional curtailment: ONLY split into Full + Curtailed if curtailment genuinely applies!
    d_sel = best["dia_mm"]
    a1_sel = bar_area_mm2(d_sel)
    n_tot = best["nos_total"]
    n_full = n_tot
    n_curt = 0
    if allow_curtailment and n_tot >= 6 and ast_support_mm2 > 0.0 and ast_support_mm2 < 0.72 * gov_ast:
        # IRC:112 Cl. 16.5.1.2: at least 1/3 (practically >= 40-50%) continuous to support
        min_full_req = max(float(ast_support_mm2), 0.45 * gov_ast, ast_min)
        n_full_calc = max(4, int(math.ceil(min_full_req / a1_sel)))
        if n_full_calc % 2 == 1:
            n_full_calc += 1
        if n_tot - n_full_calc >= 2:
            n_full = n_full_calc
            n_curt = n_tot - n_full

    best["nos_full"] = int(n_full)
    best["nos_curtailed"] = int(n_curt)
    best["has_curtailment"] = n_curt > 0
    best["label_total"] = f"{n_tot}-T{d_sel}" + (f" ({best['layers_count']}L)" if best["layers_count"] > 1 else " (1L)")
    best["label_full"] = f"{n_full}-T{d_sel} FULL"
    best["label_curtailed"] = f"{n_curt}-T{d_sel} CURT." if n_curt > 0 else "NOT REQUIRED"
    return best


def size_shear_stirrups(
    zone_name: str,
    asv_s_req_mm2_per_mm: float,
    b_web_mm: float,
    d_eff_mm: float,
    fck_mpa: int = 35,
    fy_mpa: int = 500,
    preferred_dias: tuple[int, ...] = (10, 12, 16),
    max_legs: int = 4,
) -> dict[str, Any]:
    """Deterministically size vertical shear stirrups (`2L / 4L / 6L`, dia, pitch) from `Asv/s_req` + `IRC:112 Cl. 16.5.2`."""
    asv_min = irc112_asv_s_min_mm2_per_mm(b_web_mm, fck_mpa, fy_mpa)
    gov = max(float(asv_s_req_mm2_per_mm), asv_min, 0.25)
    # IRC:112 max longitudinal spacing <= min(0.75 * d_eff, 300 mm), practical bridge cap 200 mm
    max_spc = min(200, int(math.floor((0.75 * float(d_eff_mm)) / 25.0) * 25))
    max_spc = max(100, max_spc)

    leg_options = [2]
    if max_legs >= 4 and b_web_mm >= 280.0:
        leg_options.append(4)
    if max_legs >= 6 and b_web_mm >= 480.0:
        leg_options.append(6)

    best: dict[str, Any] | None = None
    for legs in leg_options:
        for d in preferred_dias:
            asv_1 = legs * bar_area_mm2(d)
            for spc in STD_PITCHES:
                if spc > max_spc or spc < 90:
                    continue
                prov = asv_1 / float(spc)
                if prov >= gov * 0.999:
                    # Prefer 125..175mm practical pitch & avoid congestion; prefer 2L if comfortable, upgrade to 4L cleanly if needed
                    congestion_pen = 0.0 if 125 <= spc <= 175 else (0.25 if spc == 200 else 0.45)
                    leg_pen = 0.0 if legs == 2 else 0.12 * (legs - 2)
                    score = (prov - gov) + congestion_pen + leg_pen
                    cand = {
                        "zone": zone_name,
                        "legs": int(legs),
                        "dia_mm": int(d),
                        "spacing_mm": int(spc),
                        "asv_s_req": round(float(asv_s_req_mm2_per_mm), 3),
                        "asv_s_min": round(asv_min, 3),
                        "asv_s_gov": round(gov, 3),
                        "asv_s_prov": round(prov, 3),
                        "dc_ratio": round(gov / max(1e-6, prov), 3),
                        "status": "PASS",
                        "label": f"{legs}L-T{d}@{spc} c/c",
                        "_score": score,
                    }
                    if best is None or cand["_score"] < best["_score"]:
                        best = cand

    if best is None:
        # Fallback heavy shear
        legs = leg_options[-1]
        d = 16
        spc = 75
        prov = legs * bar_area_mm2(d) / float(spc)
        best = {
            "zone": zone_name,
            "legs": int(legs),
            "dia_mm": d,
            "spacing_mm": spc,
            "asv_s_req": round(float(asv_s_req_mm2_per_mm), 3),
            "asv_s_min": round(asv_min, 3),
            "asv_s_gov": round(gov, 3),
            "asv_s_prov": round(prov, 3),
            "dc_ratio": round(gov / max(1e-6, prov), 3),
            "status": "PASS" if prov >= gov * 0.999 else "DEFICIT",
            "label": f"{legs}L-T{d}@{spc} c/c",
        }
    else:
        best.pop("_score", None)
    return best


def size_side_face_skin_bars(
    d_web_clear_mm: float,
    b_web_mm: float,
    d_total_mm: float,
) -> dict[str, Any]:
    """IRC:112-2020 Cl. 16.5.1.3 / IS:456: Side-face reinforcement REQUIRED ONLY when clear web depth > 750 mm."""
    if float(d_web_clear_mm) <= 750.0:
        return {
            "zone": "Side-Face Skin Web",
            "required": False,
            "dia_mm": 0,
            "pairs": 0,
            "nos_total": 0,
            "spacing_mm": 0,
            "ast_req_mm2": 0.0,
            "ast_prov_mm2": 0.0,
            "dc_ratio": 0.0,
            "status": "SKIPPED (D_web<=750mm)",
            "label": "NOT REQUIRED",
        }
    # 0.1% of web area distributed equally on both faces, max vertical spacing <= 250 mm
    ast_req_total = round(0.001 * float(b_web_mm) * float(d_total_mm), 1)
    pairs = max(2, int(math.ceil(float(d_web_clear_mm) / 250.0)) - 1)
    spc = int(round(float(d_web_clear_mm) / float(pairs + 1) / 5.0) * 5)
    dia = 12
    while (2 * pairs * bar_area_mm2(dia)) < ast_req_total and dia < 20:
        dia = 16 if dia == 12 else 20
    prov = round(2 * pairs * bar_area_mm2(dia), 1)
    return {
        "zone": "Side-Face Skin Web",
        "required": True,
        "dia_mm": int(dia),
        "pairs": int(pairs),
        "nos_total": int(2 * pairs),
        "spacing_mm": int(spc),
        "ast_req_mm2": ast_req_total,
        "ast_prov_mm2": prov,
        "dc_ratio": round(ast_req_total / max(1.0, prov), 3),
        "status": "PASS" if prov >= ast_req_total * 0.999 else "DEFICIT",
        "label": f"{pairs}x2-T{dia}@{spc} c/c (E.F.)",
    }


def size_slab_spacing_bars(
    zone_name: str,
    ast_req_mm2_per_m: float,
    h_slab_mm: float,
    fck_mpa: int = 35,
    fy_mpa: int = 500,
    preferred_dias: tuple[int, ...] = (12, 16, 20, 10),
) -> dict[str, Any]:
    """Deterministically size slab/mat spacing bars per meter (`Ast_prov >= max(Ast_req, Ast_min)`)."""
    d_eff = max(120.0, float(h_slab_mm) - 48.0)
    ast_min = irc112_ast_min_beam_mm2(1000.0, d_eff, fck_mpa, fy_mpa)
    gov = max(float(ast_req_mm2_per_m), ast_min, 250.0)
    best: dict[str, Any] | None = None
    for d in preferred_dias:
        a1 = bar_area_mm2(d)
        for spc in STD_PITCHES:
            if spc > 200 or spc < 90:
                continue
            prov = a1 * (1000.0 / float(spc))
            if prov >= gov * 0.999:
                pen = 0.0 if 100 <= spc <= 175 else 140.0
                score = (prov - gov) + pen
                cand = {
                    "zone": zone_name,
                    "dia_mm": int(d),
                    "spacing_mm": int(spc),
                    "ast_req_mm2_m": round(float(ast_req_mm2_per_m), 1),
                    "ast_min_mm2_m": round(ast_min, 1),
                    "ast_gov_mm2_m": round(gov, 1),
                    "ast_prov_mm2_m": round(prov, 1),
                    "dc_ratio": round(gov / max(1.0, prov), 3),
                    "status": "PASS",
                    "label": f"T{d}@{spc} c/c",
                    "_score": score,
                }
                if best is None or cand["_score"] < best["_score"]:
                    best = cand
    assert best is not None
    best.pop("_score", None)
    return best


def verify_zero_deficit(compliance_items: list[dict[str, Any]]) -> dict[str, Any]:
    """Hard QA Gate: returns `all_pass=True` ONLY if EVERY active structural zone has `0 DEFICIT`."""
    deficits = [c for c in compliance_items if str(c.get("status", "")).upper() == "DEFICIT"]
    return {
        "all_pass": len(deficits) == 0,
        "zones_checked": len(compliance_items),
        "deficit_count": len(deficits),
        "deficits": deficits,
    }


def size_circular_column_bars(
    zone_name: str,
    ast_req_mm2: float,
    col_dia_mm: float,
    cover_mm: float = 50.0,
    min_pct: float = 0.004,
    preferred_dias: tuple[int, ...] = (25, 20, 28, 32, 16),
    min_nos: int = 8,
) -> dict[str, Any]:
    """IRC:112 / IRC:78 Circular Pier / Bored Pile longitudinal bar ring auto-sizer (`0 DEFICIT`, even count >= 8)."""
    ag = math.pi * 0.25 * (float(col_dia_mm) ** 2)
    ast_min = round(min_pct * ag, 1)
    gov = max(float(ast_req_mm2), ast_min, 1200.0)
    ring_dia = max(200.0, float(col_dia_mm) - 2.0 * (float(cover_mm) + 12.0 + 16.0))
    ring_circ = math.pi * ring_dia

    best: dict[str, Any] | None = None
    for d in preferred_dias:
        a1 = bar_area_mm2(d)
        nos = max(int(min_nos), int(math.ceil(gov / a1)))
        if nos % 2 == 1:
            nos += 1
        clear_arc = (ring_circ / float(nos)) - float(d)
        if clear_arc < max(float(d), 50.0) and d != preferred_dias[-1]:
            continue
        prov = nos * a1
        # Prefer 12..32 bars with comfortable clear spacing & economical steel
        score = (prov - gov) + 15.0 * nos + (0.0 if 10 <= nos <= 32 else 2500.0)
        cand = {
            "zone": zone_name,
            "dia_mm": int(d),
            "nos_total": int(nos),
            "ring_radius_mm": round(0.5 * ring_dia, 1),
            "clear_arc_gap_mm": round(clear_arc, 1),
            "ast_req_mm2": round(float(ast_req_mm2), 1),
            "ast_min_mm2": ast_min,
            "ast_gov_mm2": round(gov, 1),
            "ast_prov_mm2": round(prov, 1),
            "dc_ratio": round(gov / max(1.0, prov), 3),
            "status": "PASS" if prov >= gov * 0.999 else "DEFICIT",
            "label": f"{nos}-T{d} EQ. SPACED",
            "_score": score,
        }
        if best is None or cand["_score"] < best["_score"]:
            best = cand
    assert best is not None
    best.pop("_score", None)
    return best
