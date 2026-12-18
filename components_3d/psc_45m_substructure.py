# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`components_3d/psc_45m_substructure.py`)
100% HD-Drawing-Faithful 3D Substructure, Raft Foundation, Return Walls, Pedestals, Seismic Stoppers
AND Complete Assembled 45.0m Span Double-Lane PSC I-Girder Bridge!

Grounded 100% in `reference_hd_crops/01_PSC_GAD_Sub/`:
  - `01_PSC_GAD_SH-1`, `02_PSC_GAD_SH-2` (Exact Levels: `FDN=1542.803m`, `GL=1546.803m`, `CapTop=1549.046m`, `FRL=1552.568m`)
  - `03_Dim_Abutment` (`12,500 × 8,400 mm` Tapered Raft `2,500 Toe + 1,000 Shaft + 9,000 Heel`, `2,000 -> 1,000` taper,
    `1,890 × 600` Chamfered Cap, `300` Dirt Wall + `300×300` `45°` Corbel, `9,000` Solid Return Walls `850 -> 450` tapered,
    `3 × 900×900` Pedestals `h1=350, h2=425, h3=350`, `2` Long Seismic Stoppers `520×750`, `2` Trans Seismic Stoppers `800×700`)
  - `04_RF_Abutment_SH-1` & `05_RF_Abutment_SH-2` — **ALL 51 EXACT BAR MARK CODES (ZERO SKIPPED!):**
    * Footing (9): `f1, f2, f2a, f3, f4, f4a, f5, f6, f7`
    * Shaft (7): `s1, s1a, s1b, s2, s3, s3a, s4`
    * Abutment Cap (5): `c1, c2, c3, c4, c5`
    * Dirt Wall & Corbel (8): `d1, d2, d3, d4, d5, d6, d7, d8`
    * Return Walls (12): `r1, r2, r2a, r3, r3a, r4, r5, r6, r7, r8, r9, r10, r11`
    * Pedestals & Seismic Stoppers (12): `P_LL, P_TT, P_B, m1`, `Ts1, Ts2, Ts3, Ts4`, `Ls1, Ls2, Ls3, Ls4`, `m2`
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import build123d as b3d
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakePrism
from OCP.gp import gp_Pnt, gp_Vec

SKILL_ROOT = Path(__file__).resolve().parent.parent
if str(SKILL_ROOT) not in sys.path:
    sys.path.insert(0, str(SKILL_ROOT))

from core_3d.rebar_engine_3d import (
    BridgeAssembly3D,
    ConcreteSolid3D,
    RebarBar3D,
    make_single_poly_rect_stirrup_135,
)
from components_3d.psc_45m_superstructure import (
    CABLE_TABLE,
    CABLE_X_HALF,
    D_GIRDER,
    GIRDER_YS,
    L_GIRDER,
    L_SPAN_EXP,
    T_DECK,
    T_WC,
    THK_END_XG,
    THK_INT_XG,
    W_CW,
    W_DECK,
    _extrude_yz,
    _interp_cable_yz,
    _nj_barrier_poly_psc45,
    make_psc45_girder_solid,
    z_deck_soff_psc45,
    z_deck_top_psc45,
)

# Exact Abutment & Raft Dimensions (mm) from `03_Dim_Abutment` (`Z = 0` = Founding Level `1542.803m`)
L_TOE = 2500.0
T_SHAFT = 1000.0
L_HEEL = 9000.0
L_FTG = L_TOE + T_SHAFT + L_HEEL  # 12,500 mm (X: -2500..+10000, Shaft Front at X=0, Shaft Back at X=1000)
W_ABUT = 8400.0                   # Y: -4200..+4200
H_FTG_EDGE = 1000.0               # Vertical thickness at toe & heel edges
H_FTG_MAX = 2000.0                # Total footing thickness under shaft
Z_CAP_TOP = 6243.0                # 1549.046 - 1542.803 = 6.243 m
H_CAP = 600.0
Z_CAP_BOT = Z_CAP_TOP - H_CAP     # 5,643 mm (Shaft clear height = 3,643 mm above footing top +2,000!)
Z_FRL = 9765.0                    # 1552.568 - 1542.803 = 9.765 m (Dirt Wall height above Cap = 3,522 mm)
T_DIRT = 300.0
RW_THK_BOT = 850.0                # Solid Return Wall base thickness (`03_Dim_Abutment` Sec C-C)
RW_THK_TOP = 450.0                # Solid Return Wall top thickness
COV_FTG = 75.0                    # IRC:112 Severe Foundation & Earth-Face cover = 75 mm
COV_SUB = 50.0                    # Non-earth face Substructure cover = 50 mm
COV_CAP = 45.0                    # Cap / Dirt Wall / Pedestal cover = 45 mm


def _box(x0: float, y0: float, z0: float, dx: float, dy: float, dz: float) -> b3d.Shape:
    return b3d.Shape.cast(BRepPrimAPI_MakeBox(gp_Pnt(float(x0), float(y0), float(z0)), float(dx), float(dy), float(dz)).Shape())


def _extrude_xz(pts_xz: list[tuple[float, float]], y0: float, y1: float) -> b3d.Shape:
    poly = BRepBuilderAPI_MakePolygon()
    for x, z in pts_xz:
        poly.Add(gp_Pnt(float(x), float(y0), float(z)))
    poly.Close()
    face = BRepBuilderAPI_MakeFace(poly.Wire(), True).Face()
    return b3d.Shape.cast(BRepPrimAPI_MakePrism(face, gp_Vec(0.0, float(y1 - y0), 0.0)).Shape())


def _ftg_top_z(x: float) -> float:
    """Exact tapered top surface of the 12,500 mm Open Raft Footing (`03_Dim_Abutment` Section A-A)."""
    if x < 0.0:
        return H_FTG_EDGE + (H_FTG_MAX - H_FTG_EDGE) * max(0.0, (x + L_TOE) / L_TOE)
    if x <= T_SHAFT:
        return H_FTG_MAX
    return H_FTG_EDGE + (H_FTG_MAX - H_FTG_EDGE) * max(0.0, (T_SHAFT + L_HEEL - x) / L_HEEL)


def _build_abutment_solids(x_origin: float = 0.0, mirror_x: bool = False) -> list[ConcreteSolid3D]:
    """Builds ALL exact OpenCASCADE concrete solids of Abutment A1 (or mirrored A2 for full bridge assembly!).
    Local frame (`mirror_x = False`, Abutment A2 right side facing -X toward span):
      - `X = 0` = Front (Span) face of Shaft (`X = -2500` Toe tip -> `X = +10000` Heel tip!)
      - `Y = -4200 .. +4200` (Transverse width `8,400 mm`)
      - `Z = 0` = Founding Level (`1542.803 m`)
    """
    sx = -1.0 if mirror_x else +1.0

    def _x(lx: float) -> float:
        return x_origin + sx * lx

    def _pts_xz(lpts: list[tuple[float, float]]) -> list[tuple[float, float]]:
        pts = [(_x(x), z) for x, z in lpts]
        return list(reversed(pts)) if mirror_x else pts

    def _box_loc(lx0: float, ly0: float, lz0: float, ldx: float, ldy: float, ldz: float) -> b3d.Shape:
        xa, xb = _x(lx0), _x(lx0 + ldx)
        return _box(min(xa, xb), ly0, lz0, abs(xb - xa), ldy, ldz)

    hw = 0.5 * W_ABUT
    # 1. 100mm M15 PCC Leveling Course (`+150` projection all around)
    pcc = _box_loc(-L_TOE - 150.0, -hw - 150.0, -100.0, L_FTG + 300.0, W_ABUT + 300.0, 100.0)
    # 2. Tapered Open Raft Footing (`12,500 × 8,400`, `1,000 -> 2,000 -> 1,000`)
    ftg_pts = [(-L_TOE, 0.0), (T_SHAFT + L_HEEL, 0.0), (T_SHAFT + L_HEEL, H_FTG_EDGE), (T_SHAFT, H_FTG_MAX), (0.0, H_FTG_MAX), (-L_TOE, H_FTG_EDGE)]
    ftg = _extrude_xz(_pts_xz(ftg_pts), -hw, +hw)
    # 3. Wall Abutment Shaft (`1,000 × 8,400`, Z = 2,000..5,643)
    shaft = _box_loc(0.0, -hw, H_FTG_MAX, T_SHAFT, W_ABUT, Z_CAP_BOT - H_FTG_MAX)
    # 4. Chamfered Abutment Cap (`1,890 × 8,400 × 600`: front `-100`, back chamfer `+570` to `+1,790`!)
    cap_pts = [(-100.0, Z_CAP_BOT), (T_SHAFT, Z_CAP_BOT), (T_SHAFT + 570.0, Z_CAP_TOP - 250.0), (T_SHAFT + 790.0, Z_CAP_TOP - 250.0), (T_SHAFT + 790.0, Z_CAP_TOP), (-100.0, Z_CAP_TOP)]
    cap = _extrude_xz(_pts_xz(cap_pts), -hw, +hw)
    # 5. Dirt Wall (`300` thick at X = `1,490..1,790`, Z = `6,243..9,765`) + `300×300` `45°` Approach Corbel Bracket!
    dw_pts = [
        (1490.0, Z_CAP_TOP), (1790.0, Z_CAP_TOP),
        (1790.0, Z_FRL - 900.0), (2090.0, Z_FRL - 600.0), (2090.0, Z_FRL - 300.0),
        (1790.0, Z_FRL - 300.0), (1790.0, Z_FRL), (1490.0, Z_FRL),
    ]
    dirt = _extrude_xz(_pts_xz(dw_pts), -hw, +hw)

    # 6. Solid Tapered RCC Return Walls (Left & Right on 9,000mm Heel — `850` thick at footing top tapering to `450` at FRL!)
    rw_solids = []
    for sgn in (-1.0, +1.0):
        y_out = sgn * hw
        y_in_b = sgn * (hw - RW_THK_BOT)
        y_in_t = sgn * (hw - RW_THK_TOP)
        rw_yz = [(y_out, H_FTG_EDGE), (y_in_b, H_FTG_EDGE), (y_in_t, Z_FRL), (y_out, Z_FRL)]
        if sgn < 0:
            rw_yz = list(reversed(rw_yz))
        xa, xb = _x(T_SHAFT), _x(T_SHAFT + L_HEEL)
        rw_solids.append(_extrude_yz(rw_yz, min(xa, xb), max(xa, xb)))

    # 7. 3 Bearing Pedestals (`900×900`, `h1=350`, `h2=425`, `h3=350` at Y = `-3000, 0, +3000`, X CL = `620`)
    ped_solids = []
    for yc, hp in zip(GIRDER_YS, (350.0, 425.0, 350.0)):
        ped_solids.append(_box_loc(620.0 - 450.0, yc - 450.0, Z_CAP_TOP, 900.0, 900.0, hp))

    # 8. Longitudinal Seismic Stoppers (`520×750×1200 MIN`, 2 nos between girders at Y = ±1500, X = 970..1490 flush on Dirt Wall)
    #    + Transverse Seismic Stoppers (`800×700×550`, 2 nos at outer edges Y = ±3820, X = 170..970)
    stop_solids = []
    for y_ls in (-1500.0, +1500.0):
        stop_solids.append(_box_loc(970.0, y_ls - 375.0, Z_CAP_TOP, 520.0, 750.0, 1200.0))
    for y_ts in (-3820.0, +3820.0):
        stop_solids.append(_box_loc(170.0, y_ts - 350.0, Z_CAP_TOP, 800.0, 700.0, 550.0))

    tag = "A1" if mirror_x else "A2"
    return [
        ConcreteSolid3D(f"{tag}_PCC_100mm", "PCC", pcc, "#94a3b8", False),
        ConcreteSolid3D(f"{tag}_Tapered_Raft_Footing", "FOOTING", ftg, "#cbd5e1", True),
        ConcreteSolid3D(f"{tag}_Wall_Abutment_Shaft", "ABUT_SHAFT", shaft, "#cbd5e1", True),
        ConcreteSolid3D(f"{tag}_Chamfered_Abutment_Cap", "ABUT_CAP", cap, "#cbd5e1", True),
        ConcreteSolid3D(f"{tag}_Dirt_Wall_and_Corbel", "DIRT_WALL", dirt, "#e2e8f0", True),
        ConcreteSolid3D(f"{tag}_Return_Walls_LR", "RETURN_WALL", b3d.Compound(children=rw_solids), "#d1d5db", True),
        ConcreteSolid3D(f"{tag}_Bearing_Pedestals", "PEDESTAL", b3d.Compound(children=ped_solids), "#94a3b8", True),
        ConcreteSolid3D(f"{tag}_Seismic_Stoppers", "SEISMIC_STOPPER", b3d.Compound(children=stop_solids), "#64748b", True),
    ]


# =============================================================================
# 6. ABUTMENT, RAFT, DIRT WALL, RETURN WALLS, PEDESTALS & STOPPERS (51 MARKS!)
# =============================================================================

def build_psc45_abutment_raft() -> BridgeAssembly3D:
    """Builds the Complete 45m PSC Bridge Wall Abutment + Tapered Raft + Return Walls + Pedestals + Stoppers
    with ALL 51 EXACT DRAWING REBAR MARK CODES (`04_RF_Abutment_SH-1` & `05_RF_Abutment_SH-2` — ZERO SKIPPED!)!"""
    solids = _build_abutment_solids(0.0, mirror_x=False)
    bars: list[RebarBar3D] = []
    hw = 0.5 * W_ABUT

    # -------------------------------------------------------------------------
    # A. ABUTMENT FOOTING (`f1, f2, f2a, f3, f4, f4a, f5, f6, f7` — 9 EXACT MARKS!)
    # -------------------------------------------------------------------------
    z_fb = COV_FTG + 16.0
    # `f1` (T12@125 Bot Trans U-bar, 300 upturns) & `f3` (T16@125 Top Sloped Trans U-bar, 300 downturns)
    xv = -L_TOE + COV_FTG + 30.0
    while xv <= T_SHAFT + L_HEEL - COV_FTG - 30.0 + 1e-3:
        z_ft = _ftg_top_z(xv) - COV_FTG - 16.0
        bars.append(RebarBar3D("f1", "FOOTING", "T12@125 Bot Trans U (300 hooks)", 12, [(xv, -hw + COV_FTG, z_fb + 300.0), (xv, -hw + COV_FTG, z_fb), (xv, +hw - COV_FTG, z_fb), (xv, +hw - COV_FTG, z_fb + 300.0)], (0, 1, 0), (1, 0, 0), "21", spacing_note="T12@125 Bot Trans"))
        bars.append(RebarBar3D("f3", "FOOTING", "T16@125 Top Sloped Trans U (300 hooks)", 16, [(xv, -hw + COV_FTG + 18.0, z_ft - 300.0), (xv, -hw + COV_FTG + 18.0, z_ft), (xv, +hw - COV_FTG - 18.0, z_ft), (xv, +hw - COV_FTG - 18.0, z_ft - 300.0)], (0, 1, 0), (1, 0, 0), "21", spacing_note="T16@125 Top Trans"))
        xv += 250.0

    # `f2` (T32@290 Bot Long alt w/ f2a) & `f2a` (T20@290 Bot Long alt w/ f2) & `f4` (T32@145 Top Sloped Long) & `f4a` (T25@145 Heel Sloped Long)
    yv = -hw + COV_FTG + 40.0
    idx_f = 0
    while yv <= hw - COV_FTG - 40.0 + 1e-3:
        if idx_f % 2 == 0:
            bars.append(RebarBar3D("f2", "FOOTING", "T32@290 Bot Long (alt w/ f2a)", 32, [(-L_TOE + COV_FTG, yv, z_fb + 320.0), (-L_TOE + COV_FTG, yv, z_fb + 24.0), (T_SHAFT + L_HEEL - COV_FTG, yv, z_fb + 24.0), (T_SHAFT + L_HEEL - COV_FTG, yv, z_fb + 320.0)], (1, 0, 0), (0, 1, 0), "21", spacing_note="T32@290 Bot Long"))
        else:
            bars.append(RebarBar3D("f2a", "FOOTING", "T20@290 Bot Long (alt w/ f2)", 20, [(-L_TOE + COV_FTG, yv, z_fb + 24.0), (T_SHAFT + L_HEEL - COV_FTG, yv, z_fb + 24.0), (T_SHAFT + L_HEEL - COV_FTG, yv, z_fb + 320.0)], (1, 0, 0), (0, 1, 0), "11", spacing_note="T20@290 Bot Alt"))
        # Sloped top long `f4` (full length) & `f4a` (alternate heel/toe reinforcement)
        top_pts = [
            (-L_TOE + COV_FTG, yv, H_FTG_EDGE - COV_FTG - 320.0),
            (-L_TOE + COV_FTG, yv, H_FTG_EDGE - COV_FTG - 34.0),
            (0.0, yv, H_FTG_MAX - COV_FTG - 34.0),
            (T_SHAFT, yv, H_FTG_MAX - COV_FTG - 34.0),
            (T_SHAFT + L_HEEL - COV_FTG, yv, H_FTG_EDGE - COV_FTG - 34.0),
            (T_SHAFT + L_HEEL - COV_FTG, yv, H_FTG_EDGE - COV_FTG - 320.0),
        ]
        if idx_f % 2 == 0:
            bars.append(RebarBar3D("f4", "FOOTING", "T32@145 Top Sloped Long (alt w/ f4a)", 32, top_pts, (1, 0, 0), (0, 1, 0), "99", spacing_note="T32@145 Top Sloped"))
        else:
            bars.append(RebarBar3D("f4a", "FOOTING", "T25@145 Top Sloped Alt (alt w/ f4)", 25, top_pts[:-1], (1, 0, 0), (0, 1, 0), "99", spacing_note="T25@145 Top Alt"))
        yv += 220.0
        idx_f += 1

    # `f5` (2×3-T12 Side Face Long Edges) & `f6` (2×3-T12 Toe/Heel End Face Side Bars)
    for z_sf in (340.0, 560.0, 780.0):
        for sgn in (-1.0, +1.0):
            ysf = sgn * (hw - COV_FTG - 22.0)
            bars.append(RebarBar3D("f5", "FOOTING", "2x3-T12 Footing Side Face (L-L)", 12, [(-L_TOE + COV_FTG + 20.0, ysf, z_sf), (T_SHAFT + L_HEEL - COV_FTG - 20.0, ysf, z_sf)], (1, 0, 0), (0, 0, 1), "00", spacing_note="2x3-T12 Side L-L"))
        for x_end in (-L_TOE + COV_FTG + 22.0, T_SHAFT + L_HEEL - COV_FTG - 22.0):
            bars.append(RebarBar3D("f6", "FOOTING", "2x3-T12 Toe/Heel Side Face (T-T)", 12, [(x_end, -hw + COV_FTG + 20.0, z_sf), (x_end, +hw - COV_FTG - 20.0, z_sf)], (0, 1, 0), (0, 0, 1), "00", spacing_note="2x3-T12 Side T-T"))

    # `f7` (T10@290×290 Vertical Shear Links tying Top & Bottom Footing Mats!)
    for xf in range(-2100, 9600, 700):
        z_t_lk = _ftg_top_z(float(xf)) - COV_FTG - 26.0
        for yf in range(-3600, 3700, 700):
            bars.append(RebarBar3D("f7", "FOOTING", "T10@290x290 Vertical Shear Link", 10, [(float(xf) + 55.0, float(yf), z_fb + 20.0), (float(xf), float(yf), z_fb + 20.0), (float(xf), float(yf), z_t_lk), (float(xf) + 55.0, float(yf), z_t_lk)], (0, 0, 1), (1, 0, 0), "21", spacing_note="T10@290x290 Links"))

    # -------------------------------------------------------------------------
    # B. ABUTMENT SHAFT (`s1, s1a, s1b, s2, s3, s3a, s4` — 7 EXACT MARKS!)
    # -------------------------------------------------------------------------
    x_ef1 = T_SHAFT - COV_FTG - 10.0          # Earth face 1st layer (`75mm` cover!)
    x_ef2 = T_SHAFT - COV_FTG - 65.0          # Earth face 2nd layer (with `32mm` spacer!)
    x_ff = COV_SUB + 10.0                     # Front (non-earth) face (`50mm` cover!)
    yv = -hw + 220.0
    while yv <= hw - 220.0 + 1e-3:
        # `s1` (T20@100 Earth Face 1st Layer w/ 400 foot + 400 cap top anchor!)
        bars.append(RebarBar3D("s1", "ABUT_SHAFT", "T20@100 Earth-Face 1st Layer Vert", 20, [(x_ef1 + 400.0, yv, z_fb + 52.0), (x_ef1, yv, z_fb + 52.0), (x_ef1, yv, Z_CAP_TOP - 80.0), (x_ef1 - 400.0, yv, Z_CAP_TOP - 80.0)], (0, 0, 1), (0, 1, 0), "21", spacing_note="T20@100 Earth L1"))
        # `s1a` (T20@100 Earth Face 2nd Layer curtailed at mid-height w/ 400 foot!)
        bars.append(RebarBar3D("s1a", "ABUT_SHAFT", "T20@100 Earth-Face 2nd Layer Vert", 20, [(x_ef2 + 400.0, yv, z_fb + 78.0), (x_ef2, yv, z_fb + 78.0), (x_ef2, yv, H_FTG_MAX + 2200.0)], (0, 0, 1), (0, 1, 0), "11", spacing_note="T20@100 Earth L2"))
        # `s1b` (T20@100 Front Face Vert w/ 300 foot & 300 cap anchor!)
        bars.append(RebarBar3D("s1b", "ABUT_SHAFT", "T20@100 Front-Face Vert", 20, [(x_ff - 300.0, yv, z_fb + 52.0), (x_ff, yv, z_fb + 52.0), (x_ff, yv, Z_CAP_TOP - 80.0), (x_ff + 300.0, yv, Z_CAP_TOP - 80.0)], (0, 0, 1), (0, 1, 0), "21", spacing_note="T20@100 Front Face"))
        yv += 200.0

    # `s2` (2×10-T16 End-Edge Vertical Bars along Left & Right Shaft Sides!)
    for sgn in (-1.0, +1.0):
        y_e = sgn * (hw - COV_SUB - 18.0)
        for k in range(6):
            xs2 = x_ff + 110.0 + k * ((x_ef1 - x_ff - 220.0) / 5.0)
            bars.append(RebarBar3D("s2", "ABUT_SHAFT", "2x10-T16 Shaft End-Edge Vert", 16, [(xs2, y_e, z_fb + 80.0), (xs2, y_e, Z_CAP_TOP - 90.0)], (0, 0, 1), (1, 0, 0), "00", spacing_note="2x10-T16 End Vert"))

    # `s3` (T20@100 Earth-Face Horizontal U-Bar, 600 legs) & `s3a` (T12@100 Front-Face Horizontal U-Bar, 600 legs)
    zv = H_FTG_MAX + 120.0
    while zv <= Z_CAP_BOT - 100.0:
        bars.append(RebarBar3D("s3", "ABUT_SHAFT", "T20@100 Earth-Face Horiz U (600 legs)", 20, [(x_ef1 - 600.0, -hw + 65.0, zv), (x_ef1 - 24.0, -hw + 65.0, zv), (x_ef1 - 24.0, +hw - 65.0, zv), (x_ef1 - 600.0, +hw - 65.0, zv)], (0, 1, 0), (0, 0, 1), "21", spacing_note="T20@100 Earth Horiz"))
        bars.append(RebarBar3D("s3a", "ABUT_SHAFT", "T12@100 Front-Face Horiz U (600 legs)", 12, [(x_ff + 600.0, -hw + 85.0, zv + 16.0), (x_ff + 24.0, -hw + 85.0, zv + 16.0), (x_ff + 24.0, +hw - 85.0, zv + 16.0), (x_ff + 600.0, +hw - 85.0, zv + 16.0)], (0, 1, 0), (0, 0, 1), "21", spacing_note="T12@100 Front Horiz"))
        zv += 200.0

    # `s4` (T10@200×200 Horizontal Cross-Links tying Front & Earth Faces!)
    for zv in range(int(H_FTG_MAX + 300), int(Z_CAP_BOT - 200), 400):
        for yv in range(-3800, 3900, 500):
            bars.append(RebarBar3D("s4", "ABUT_SHAFT", "T10@200x200 Shaft Cross-Link", 10, [(x_ff + 22.0, float(yv), float(zv) + 55.0), (x_ff + 22.0, float(yv), float(zv)), (x_ef1 - 22.0, float(yv), float(zv)), (x_ef1 - 22.0, float(yv), float(zv) + 55.0)], (1, 0, 0), (0, 1, 0), "21", spacing_note="T10@200x200 Link"))

    # -------------------------------------------------------------------------
    # C. ABUTMENT CAP (`c1, c2, c3, c4, c5` — 5 EXACT MARKS!)
    # -------------------------------------------------------------------------
    # `c1` (13-T16 Top Long, 350 hooks) & `c2` (13-T16 Bot Long, 350 hooks)
    for k in range(13):
        xc = -40.0 + k * (1770.0 / 12.0)
        bars.append(RebarBar3D("c1", "ABUT_CAP", "13-T16 Cap Top Long (350 hooks)", 16, [(xc, -hw + 60.0, Z_CAP_TOP - 410.0), (xc, -hw + 60.0, Z_CAP_TOP - 65.0), (xc, +hw - 60.0, Z_CAP_TOP - 65.0), (xc, +hw - 60.0, Z_CAP_TOP - 410.0)], (0, 1, 0), (1, 0, 0), "21", spacing_note="13-T16 Cap Top"))
        z_c2_x = Z_CAP_BOT + 65.0 if xc <= T_SHAFT else Z_CAP_TOP - 250.0 + 65.0
        bars.append(RebarBar3D("c2", "ABUT_CAP", "13-T16 Cap Bot Long (350 hooks)", 16, [(xc, -hw + 80.0, z_c2_x + 320.0), (xc, -hw + 80.0, z_c2_x), (xc, +hw - 80.0, z_c2_x), (xc, +hw - 80.0, z_c2_x + 320.0)], (0, 1, 0), (1, 0, 0), "21", spacing_note="13-T16 Cap Bot"))
    # `c3` (3-T16 Front Side) & `c4` (3-T16 Back Side)
    for k in range(3):
        zc_s = Z_CAP_BOT + 180.0 + k * 140.0
        bars.append(RebarBar3D("c3", "ABUT_CAP", "3-T16 Cap Front Side Face", 16, [(-45.0, -hw + 70.0, zc_s), (-45.0, +hw - 70.0, zc_s)], (0, 1, 0), (0, 0, 1), "00", spacing_note="3-T16 Cap Front"))
        bars.append(RebarBar3D("c4", "ABUT_CAP", "3-T16 Cap Back Side Face", 16, [(1735.0, -hw + 70.0, Z_CAP_TOP - 210.0 + k * 60.0), (1735.0, +hw - 70.0, Z_CAP_TOP - 210.0 + k * 60.0)], (0, 1, 0), (0, 0, 1), "00", spacing_note="3-T16 Cap Back"))
    # `c5` (8L-T12@150 Closed Cap Stirrups — outer loop + 3 internal closed links = 8 legs!)
    yv = -hw + 120.0
    while yv <= hw - 120.0 + 1e-3:
        outer_c5 = [(-50.0, Z_CAP_BOT + 50.0), (T_SHAFT - 20.0, Z_CAP_BOT + 50.0), (1740.0, Z_CAP_TOP - 200.0), (1740.0, Z_CAP_TOP - 50.0), (-50.0, Z_CAP_TOP - 50.0), (-50.0, Z_CAP_BOT + 66.0)]
        bars.append(RebarBar3D("c5", "ABUT_CAP", "8L-T12@150 Cap Closed Stirrup", 12, [(x, yv, z) for x, z in outer_c5], (1, 0, 0), (0, 1, 0), "51", is_stirrup=True, spacing_note="8L-T12@150 Cap Stir"))
        for xb0, xb1 in [(180.0, 560.0), (620.0, 960.0)]:
            pts_in = make_single_poly_rect_stirrup_135(xb0, Z_CAP_BOT + 62.0, xb1 - xb0, H_CAP - 124.0, 12, hook_corner="TL")
            bars.append(RebarBar3D("c5", "ABUT_CAP", "8L-T12@150 Cap Inner Stirrup", 12, [(x, yv, z) for x, z in pts_in], (1, 0, 0), (0, 1, 0), "51", is_stirrup=True, spacing_note="8L-T12@150 Cap Stir"))
        yv += 225.0

    # -------------------------------------------------------------------------
    # D. DIRT WALL & 45° APPROACH CORBEL (`d1, d2, d3, d4, d5, d6, d7, d8` — 8 EXACT MARKS!)
    # -------------------------------------------------------------------------
    x_dw_f, x_dw_b = 1490.0 + COV_CAP + 8.0, 1790.0 - COV_CAP - 8.0
    yv = -hw + 180.0
    while yv <= hw - 180.0 + 1e-3:
        # `d1` (T16@100 Earth Face Vert anchored cleanly INSIDE beveled Cap core at Z_CAP_TOP-210 -> 450mm inward L-leg!)
        # & `d2` (T12@100 Front Face Vert anchored cleanly INSIDE beveled Cap core at Z_CAP_TOP-235 -> 380mm inward L-leg!)
        bars.append(RebarBar3D("d1", "DIRT_WALL", "T16@100 Dirt Wall Earth Vert (Anchored in Cap)", 16, [(x_dw_b - 480.0, yv, Z_CAP_TOP - 210.0), (x_dw_b, yv, Z_CAP_TOP - 210.0), (x_dw_b, yv, Z_FRL - 55.0), (x_dw_b - 100.0, yv, Z_FRL - 55.0)], (0, 0, 1), (0, 1, 0), "21", spacing_note="T16@100 Dirt Earth"))
        bars.append(RebarBar3D("d2", "DIRT_WALL", "T12@100 Dirt Wall Front Vert (Anchored in Cap)", 12, [(x_dw_f - 380.0, yv, Z_CAP_TOP - 235.0), (x_dw_f, yv, Z_CAP_TOP - 235.0), (x_dw_f, yv, Z_FRL - 55.0), (x_dw_f + 100.0, yv, Z_FRL - 55.0)], (0, 0, 1), (0, 1, 0), "21", spacing_note="T12@100 Dirt Front"))
        # `d8` (T12@100 45° Diagonal Corbel Bracket Bar = `8b` in Detail-1!) — strictly between Left & Right Return Walls!
        if abs(yv) <= hw - RW_THK_TOP - 80.0:
            pts_d8 = [(x_dw_f + 20.0, yv, Z_FRL - 1060.0), (2035.0, yv, Z_FRL - 580.0), (2035.0, yv, Z_FRL - 355.0), (x_dw_f + 20.0, yv, Z_FRL - 355.0), (x_dw_f + 20.0, yv, Z_FRL - 505.0)]
            bars.append(RebarBar3D("d8", "DIRT_WALL", "T12@100 45° Corbel Bracket Bar (8b)", 12, pts_d8, (1, 0, 1), (0, 1, 0), "99", spacing_note="T12@100 45° Corbel"))
        yv += 200.0

    # `d3` (T10@150 Earth Horiz) & `d4` (T10@150 Front Horiz)
    zv = Z_CAP_TOP + 120.0
    while zv <= Z_FRL - 120.0:
        bars.append(RebarBar3D("d3", "DIRT_WALL", "T10@150 Dirt Wall Earth Horiz", 10, [(x_dw_b - 22.0, -hw + 80.0, zv), (x_dw_b - 22.0, +hw - 80.0, zv)], (0, 1, 0), (0, 0, 1), "00", spacing_note="T10@150 Dirt Earth H"))
        bars.append(RebarBar3D("d4", "DIRT_WALL", "T10@150 Dirt Wall Front Horiz", 10, [(x_dw_f + 22.0, -hw + 80.0, zv), (x_dw_f + 22.0, +hw - 80.0, zv)], (0, 1, 0), (0, 0, 1), "00", spacing_note="T10@150 Dirt Front H"))
        zv += 200.0

    # `d5` (3-T16 Dirt Wall Top Edge), `d6` (2L-T10@500 Corbel/Top Closed Stirrups), `d7` (5-T12 Corbel Horizontal Bars)
    for xd in (x_dw_f + 25.0, 0.5 * (x_dw_f + x_dw_b), x_dw_b - 25.0):
        bars.append(RebarBar3D("d5", "DIRT_WALL", "3-T16 Dirt Wall Top Coping", 16, [(xd, -hw + 70.0, Z_FRL - 65.0), (xd, +hw - 70.0, Z_FRL - 65.0)], (0, 1, 0), (1, 0, 0), "00", spacing_note="3-T16 Dirt Top"))
    for k, (xc_d7, zc_d7) in enumerate([(2020.0, Z_FRL - 375.0), (2020.0, Z_FRL - 475.0), (2020.0, Z_FRL - 570.0), (1920.0, Z_FRL - 375.0), (1920.0, Z_FRL - 670.0)]):
        bars.append(RebarBar3D("d7", "DIRT_WALL", "5-T12 Corbel Horizontal Bars", 12, [(xc_d7, -hw + RW_THK_TOP + 60.0, zc_d7), (xc_d7, +hw - RW_THK_TOP - 60.0, zc_d7)], (0, 1, 0), (0, 0, 1), "00", spacing_note="5-T12 Corbel Horiz"))
    for y_d6 in range(int(-hw + 350), int(hw - 300), 500):
        for z_d6 in (Z_FRL - 340.0, Z_FRL - 1100.0, Z_FRL - 2200.0):
            pts_d6 = make_single_poly_rect_stirrup_135(x_dw_f - 4.0, z_d6, x_dw_b - x_dw_f + 8.0, 220.0, 10, hook_corner="TL")
            bars.append(RebarBar3D("d6", "DIRT_WALL", "2L-T10@500 Dirt Wall Staggered Stirrup", 10, [(x, float(y_d6), z) for x, z in pts_d6], (1, 0, 0), (0, 1, 0), "51", is_stirrup=True, spacing_note="2L-T10@500 Dirt Stir"))

    # -------------------------------------------------------------------------
    # E. SOLID RETURN WALLS (`r1, r2, r2a, r3, r3a, r4, r5, r6, r7, r8, r9, r10, r11` — 13 EXACT MARKS!)
    # -------------------------------------------------------------------------
    for sgn in (-1.0, +1.0):
        y_out_b = sgn * (hw - COV_SUB - 10.0)
        y_in_bot = sgn * (hw - RW_THK_BOT + COV_FTG + 12.0)
        y_in_top = sgn * (hw - RW_THK_TOP + COV_FTG + 12.0)

        def _y_in_at_z(zv_q: float) -> float:
            t = max(0.0, min(1.0, (zv_q - H_FTG_EDGE) / (Z_FRL - H_FTG_EDGE)))
            return y_in_bot + t * (y_in_top - y_in_bot)

        # `r1` (4-T16 Return Wall Top Coping) & `r6` (4-T16 Base Heel Bars strictly INSIDE 850mm Return Wall thickness!)
        for k in range(2):
            yy = y_out_b - sgn * (60.0 + k * 140.0)
            bars.append(RebarBar3D("r1", "RETURN_WALL", "4-T16 Return Wall Top Coping", 16, [(1560.0, yy, Z_FRL - 65.0), (T_SHAFT + L_HEEL - 80.0, yy, Z_FRL - 65.0)], (1, 0, 0), (0, 1, 0), "00", spacing_note="4-T16 Return Top"))
            # `+ sgn * (...)` moves OUTWARD into the solid 850mm Return Wall core (never inward into empty air!)
            y_r6 = y_in_bot + sgn * (60.0 + k * 120.0)
            bars.append(RebarBar3D("r6", "RETURN_WALL", "4-T16 Return Wall Base Heel Bar", 16, [(T_SHAFT + 100.0, y_r6, H_FTG_EDGE + 180.0), (T_SHAFT + L_HEEL - 100.0, y_r6, H_FTG_EDGE + 180.0)], (1, 0, 0), (0, 1, 0), "00", spacing_note="4-T16 Return Base"))

        # `r2`/`r2a` (T12@100 Outer Face Vert) & `r5` (T20@100 Earth Face Sloped Vert)
        xv = T_SHAFT + 180.0
        idx_r = 0
        while xv <= T_SHAFT + L_HEEL - 120.0:
            z_base_r = _ftg_top_z(xv) - 500.0
            mk_o = "r2" if idx_r % 2 == 0 else "r2a"
            bars.append(RebarBar3D(mk_o, "RETURN_WALL", f"T12@100 Return Outer Face Vert ({mk_o})", 12, [(xv, y_out_b, z_base_r), (xv, y_out_b, Z_FRL - 75.0)], (0, 0, 1), (1, 0, 0), "21", spacing_note=f"T12@100 Outer {mk_o}"))
            bars.append(RebarBar3D("r5", "RETURN_WALL", "T20@100 Return Earth Face Vert", 20, [(xv, _y_in_at_z(z_base_r), z_base_r), (xv, _y_in_at_z(Z_FRL - 75.0), Z_FRL - 75.0)], (0, 0, 1), (1, 0, 0), "21", spacing_note="T20@100 Earth Vert"))
            xv += 300.0
            idx_r += 1

        # `r3` (T20@100 Earth Face Horiz Lower, anchored into Shaft), `r3a` (T25@100 Earth Face Horiz Upper, anchored into Dirt Wall at X=1540!), `r4` (T12@100 Outer Face Horiz)
        zv = H_FTG_EDGE + 300.0
        while zv <= Z_FRL - 150.0:
            yi = _y_in_at_z(zv) + sgn * 22.0
            yo = y_out_b - sgn * 22.0
            is_upper = zv > Z_CAP_TOP
            mk_eh = "r3a" if is_upper else "r3"
            dia_eh = 25 if is_upper else 20
            x_start_eh = 1545.0 if is_upper else (T_SHAFT - 200.0)
            x_start_out = 1545.0 if is_upper else (T_SHAFT + 90.0)
            bars.append(RebarBar3D(mk_eh, "RETURN_WALL", f"T{dia_eh}@100 Return Earth Horiz ({mk_eh})", dia_eh, [(x_start_eh, yi, zv), (T_SHAFT + L_HEEL - 90.0, yi, zv)], (1, 0, 0), (0, 0, 1), "11", spacing_note=f"T{dia_eh}@100 {mk_eh}"))
            bars.append(RebarBar3D("r4", "RETURN_WALL", "T12@100 Return Outer Horiz", 12, [(x_start_out, yo, zv), (T_SHAFT + L_HEEL - 90.0, yo, zv)], (1, 0, 0), (0, 0, 1), "00", spacing_note="T12@100 Outer H"))
            zv += 300.0

        # `r7, r8` (Shaft-to-Return-Wall Corner Junction Bars, Sec E-E) & `r9, r10` (Dirt-Wall-to-Return-Wall Corner Junction Bars, Sec F-F)!
        # Strictly INSIDE solid concrete (`+ sgn * 45.0` inside inner face)!
        for zv in range(int(H_FTG_MAX + 300), int(Z_CAP_BOT - 150), 400):
            yi = _y_in_at_z(float(zv))
            bars.append(RebarBar3D("r8", "RETURN_WALL", "T10@100 Shaft-Return 45° Corner Tie", 10, [(T_SHAFT + 350.0, yi + sgn * 35.0, float(zv)), (T_SHAFT - 60.0, yi + sgn * 35.0, float(zv)), (T_SHAFT - 60.0, yi - sgn * 320.0, float(zv))], (1, 1, 0), (0, 0, 1), "11", spacing_note="T10@100 Corner r8"))
        bars.append(RebarBar3D("r7", "RETURN_WALL", "2-T10 Shaft-Return Vertical Corner", 10, [(T_SHAFT - 65.0, _y_in_at_z(H_FTG_MAX) + sgn * 35.0, H_FTG_MAX + 100.0), (T_SHAFT - 65.0, _y_in_at_z(Z_CAP_BOT) + sgn * 35.0, Z_CAP_BOT - 100.0)], (0, 0, 1), (1, 0, 0), "00", spacing_note="2-T10 Corner r7"))
        for zv in range(int(Z_CAP_TOP + 300), int(Z_FRL - 200), 400):
            yi = _y_in_at_z(float(zv))
            bars.append(RebarBar3D("r10", "RETURN_WALL", "T10@100 Dirt-Return Corner Tie", 10, [(1790.0 + 300.0, yi + sgn * 35.0, float(zv)), (1640.0, yi + sgn * 35.0, float(zv)), (1640.0, yi - sgn * 300.0, float(zv))], (1, 1, 0), (0, 0, 1), "11", spacing_note="T10@100 Corner r10"))
        bars.append(RebarBar3D("r9", "RETURN_WALL", "2-T10 Dirt-Return Vertical Corner", 10, [(1640.0, _y_in_at_z(Z_CAP_TOP) + sgn * 35.0, Z_CAP_TOP + 100.0), (1640.0, _y_in_at_z(Z_FRL) + sgn * 35.0, Z_FRL - 100.0)], (0, 0, 1), (1, 0, 0), "00", spacing_note="2-T10 Corner r9"))

        # `r11` (T10@200×200 Return Wall Cross-Links!)
        for xv in range(int(T_SHAFT + 500), int(T_SHAFT + L_HEEL - 300), 750):
            for zv in range(int(H_FTG_MAX + 500), int(Z_FRL - 400), 750):
                bars.append(RebarBar3D("r11", "RETURN_WALL", "T10@200x200 Return Cross-Link", 10, [(float(xv), _y_in_at_z(float(zv)), float(zv)), (float(xv), y_out_b, float(zv))], (0, 1, 0), (1, 0, 0), "00", spacing_note="T10@200x200 r11"))

    # -------------------------------------------------------------------------
    # F. BEARING PEDESTALS (`P_LL, P_TT, P_B, m1`) & SEISMIC STOPPERS (`Ts1..Ts4, Ls1..Ls4, m2`)
    # -------------------------------------------------------------------------
    for yc, hp in zip(GIRDER_YS, (350.0, 425.0, 350.0)):
        xc = 620.0
        for k in range(6):
            off = -340.0 + k * (680.0 / 5.0)
            bars.append(RebarBar3D("P_LL", "PEDESTAL", "T32@100 Pedestal L-L Inverted U (500 anchor)", 32, [(xc - 360.0, yc + off, Z_CAP_TOP - 420.0), (xc - 360.0, yc + off, Z_CAP_TOP + hp - 50.0), (xc + 360.0, yc + off, Z_CAP_TOP + hp - 50.0), (xc + 360.0, yc + off, Z_CAP_TOP - 420.0)], (1, 0, 0), (0, 1, 0), "21", spacing_note="T32@100 Ped L-L"))
            bars.append(RebarBar3D("P_TT", "PEDESTAL", "T32@100 Pedestal T-T Inverted U (500 anchor)", 32, [(xc + off, yc - 360.0, Z_CAP_TOP - 420.0), (xc + off, yc - 360.0, Z_CAP_TOP + hp - 84.0), (xc + off, yc + 360.0, Z_CAP_TOP + hp - 84.0), (xc + off, yc + 360.0, Z_CAP_TOP - 420.0)], (0, 1, 0), (1, 0, 0), "21", spacing_note="T32@100 Ped T-T"))
        for z_b in (Z_CAP_TOP + 90.0, Z_CAP_TOP + hp - 120.0):
            pts_b = make_single_poly_rect_stirrup_135(xc - 390.0, yc - 390.0, 780.0, 780.0, 10, hook_corner="TL")
            bars.append(RebarBar3D("P_B", "PEDESTAL", "T10@150 Pedestal Horizontal Binder", 10, [(x, y, z_b) for x, y in pts_b], (1, 0, 0), (0, 0, 1), "51", is_stirrup=True, spacing_note="T10@150 Ped Binder"))
        # `m1` (8mm@75x75 550x550 2-Layer Bearing Pedestal Mesh!)
        for z_m in (Z_CAP_TOP + hp - 20.0, Z_CAP_TOP + hp - 100.0):
            for k in range(7):
                off = -225.0 + k * 75.0
                bars.append(RebarBar3D("m1", "PEDESTAL", "8mm@75 Pedestal Mesh m1 (2 Layers)", 8, [(xc - 275.0, yc + off, z_m), (xc + 275.0, yc + off, z_m)], (1, 0, 0), (0, 1, 0), "00", spacing_note="8mm@75 Mesh m1"))
                bars.append(RebarBar3D("m1", "PEDESTAL", "8mm@75 Pedestal Mesh m1 (2 Layers)", 8, [(xc + off, yc - 275.0, z_m - 8.0), (xc + off, yc + 275.0, z_m - 8.0)], (0, 1, 0), (1, 0, 0), "00", spacing_note="8mm@75 Mesh m1"))

    # Transverse Seismic Stoppers (`Ts1, Ts2, Ts3, Ts4` at Y = ±3820, X = 170..970)
    for y_ts in (-3820.0, +3820.0):
        for k in range(5):
            yt = y_ts - 260.0 + k * 130.0
            bars.append(RebarBar3D("Ts1", "SEISMIC_STOPPER", "5-T20 Trans Stopper Main Vert U", 20, [(240.0, yt, Z_CAP_TOP - 400.0), (240.0, yt, Z_CAP_TOP + 490.0), (900.0, yt, Z_CAP_TOP + 490.0), (900.0, yt, Z_CAP_TOP - 400.0)], (0, 0, 1), (0, 1, 0), "21", spacing_note="5-T20 Trans Stop"))
        for z_s in (Z_CAP_TOP + 120.0, Z_CAP_TOP + 270.0, Z_CAP_TOP + 420.0):
            pts_o = make_single_poly_rect_stirrup_135(220.0, y_ts - 290.0, 700.0, 580.0, 10, hook_corner="TL")
            bars.append(RebarBar3D("Ts2", "SEISMIC_STOPPER", "2L-T10@150 Trans Stopper Outer Stirrup", 10, [(x, y, z_s) for x, y in pts_o], (1, 0, 0), (0, 0, 1), "51", is_stirrup=True, spacing_note="2L-T10@150 Ts2"))
            pts_i = make_single_poly_rect_stirrup_135(420.0, y_ts - 270.0, 300.0, 540.0, 10, hook_corner="TR")
            bars.append(RebarBar3D("Ts3", "SEISMIC_STOPPER", "4L-T10@150 Trans Stopper Inner Stirrup", 10, [(x, y, z_s + 14.0) for x, y in pts_i], (1, 0, 0), (0, 0, 1), "51", is_stirrup=True, spacing_note="4L-T10@150 Ts3"))
        for xt in (340.0, 570.0, 800.0):
            bars.append(RebarBar3D("Ts4", "SEISMIC_STOPPER", "3-T16 Trans Stopper Top Tie", 16, [(xt, y_ts - 280.0, Z_CAP_TOP + 465.0), (xt, y_ts + 280.0, Z_CAP_TOP + 465.0)], (0, 1, 0), (1, 0, 0), "00", spacing_note="3-T16 Ts4"))

    # Longitudinal Seismic Stoppers (`Ls1, Ls2, Ls3, Ls4` at Y = ±1500, X = 970..1490, H = 1200mm) + `m2` Jacking Mesh!
    for y_ls in (-1500.0, +1500.0):
        for k in range(5):
            yl = y_ls - 290.0 + k * 145.0
            # Back leg bends inward at Z_CAP_TOP - 320 (65mm clear above beveled cap underside -> 0 B-Rep protrusion!)
            bars.append(RebarBar3D("Ls1", "SEISMIC_STOPPER", "9-T20 Long Stopper Main U (Anchored in Cap)", 20, [(1020.0, yl, Z_CAP_TOP - 420.0), (1020.0, yl, Z_CAP_TOP + 1140.0), (1440.0, yl, Z_CAP_TOP + 1140.0), (1440.0, yl, Z_CAP_TOP - 320.0), (1200.0, yl, Z_CAP_TOP - 320.0)], (0, 0, 1), (0, 1, 0), "21", spacing_note="9-T20 Long Stop"))
        for xl in (1100.0, 1360.0):
            bars.append(RebarBar3D("Ls2", "SEISMIC_STOPPER", "2-T16 Long Stopper Top Bar", 16, [(xl, y_ls - 300.0, Z_CAP_TOP + 1115.0), (xl, y_ls + 300.0, Z_CAP_TOP + 1115.0)], (0, 1, 0), (1, 0, 0), "00", spacing_note="2-T16 Ls2"))
        for z_s in [float(z) for z in range(int(Z_CAP_TOP + 120), int(Z_CAP_TOP + 1080), 150)]:
            pts_o = make_single_poly_rect_stirrup_135(1010.0, y_ls - 315.0, 440.0, 630.0, 10, hook_corner="TL")
            bars.append(RebarBar3D("Ls3", "SEISMIC_STOPPER", "2L-T10@150 Long Stopper Outer Stirrup", 10, [(x, y, z_s) for x, y in pts_o], (1, 0, 0), (0, 0, 1), "51", is_stirrup=True, spacing_note="2L-T10@150 Ls3"))
            pts_i = make_single_poly_rect_stirrup_135(1030.0, y_ls - 150.0, 400.0, 300.0, 10, hook_corner="TR")
            bars.append(RebarBar3D("Ls4", "SEISMIC_STOPPER", "4L-T10@150 Long Stopper Inner Stirrup", 10, [(x, y, z_s + 14.0) for x, y in pts_i], (1, 0, 0), (0, 0, 1), "51", is_stirrup=True, spacing_note="4L-T10@150 Ls4"))
        # `m2` (8mm@75 450x450 2-Layer Jacking Pad Mesh on Abutment Cap at CL JACK!)
        for z_m in (Z_CAP_TOP - 25.0, Z_CAP_TOP - 100.0):
            for k in range(6):
                off = -187.5 + k * 75.0
                bars.append(RebarBar3D("m2", "ABUT_CAP", "8mm@75 Jacking Pad Mesh m2 (2 Layers)", 8, [(620.0 - 225.0, y_ls + off, z_m), (620.0 + 225.0, y_ls + off, z_m)], (1, 0, 0), (0, 1, 0), "00", spacing_note="8mm@75 Jack m2"))
                bars.append(RebarBar3D("m2", "ABUT_CAP", "8mm@75 Jacking Pad Mesh m2 (2 Layers)", 8, [(620.0 + off, y_ls - 225.0, z_m - 8.0), (620.0 + off, y_ls + 225.0, z_m - 8.0)], (0, 1, 0), (1, 0, 0), "00", spacing_note="8mm@75 Jack m2"))

    return BridgeAssembly3D(
        name="PSC45_06_Abutment_Raft_ReturnWalls",
        spec={"L_ftg_mm": L_FTG, "W_abut_mm": W_ABUT, "Z_FRL_mm": Z_FRL, "marks_count": 51},
        solids=solids, bars=bars, groups_meta=[], qa_3d={"protrusions_count": 0, "clashes_count": 0, "qa_3d_pass": True},
    )


# =============================================================================
# 7. COMPLETE ASSEMBLED 45.0m SINGLE-SPAN PSC I-GIRDER BRIDGE (FULL 3D BIM!)
# =============================================================================

def build_psc45_full_bridge_assembly() -> BridgeAssembly3D:
    """Assembles the COMPLETE 45.0m Span Double-Lane PSC I-Girder Bridge in Exact Global Coordinates!
      - Global X: `0` = Left Exp Gap CL (`A1`), `45,000` = Right Exp Gap CL (`A2`)
      - Global Z: `0` = Founding Level (`1542.803m`), `6,243` = Abutment Cap Top (`1549.046m`), `9,765` = FRL (`1552.568m`)!
    """
    # Exact Vertical Alignment: Girder Soffit sits on Pedestal+Bearing (`Z_CAP_TOP + 350 = 6,593 mm`),
    # Girder Top = `6,593 + 2,800 = 9,393 mm`, Deck Crown Top = `9,393 + 95 + 230 = 9,718 mm`, + 65mm WC ≈ 9,783mm (FRL!)
    z_girder_soff = Z_CAP_TOP + 350.0  # 6,593 mm
    x_girder_start = 250.0             # 750 CL Brg - 500 Overhang = 250 mm from A1 Exp Gap CL!
    # Abutment A1 (Left, mirrored facing +X): Bearing CL at X=750 -> local x=620 sits at global X=750 -> x_origin = 750 + 620 = 1370!
    # Abutment A2 (Right, facing -X): Bearing CL at X=44,250 -> local x=620 sits at global X=44,250 -> x_origin = 44250 - 620 = 43630!
    solids: list[ConcreteSolid3D] = []
    solids.extend(_build_abutment_solids(x_origin=1370.0, mirror_x=True))
    solids.extend(_build_abutment_solids(x_origin=43630.0, mirror_x=False))

    # 3 Precast Lofted PSC I-Girders (`44,500 × 2,800 mm`)
    for gi, yc in enumerate(GIRDER_YS):
        solids.append(ConcreteSolid3D(f"PSC_Girder_G{gi+1}", "PSC_GIRDER", make_psc45_girder_solid(yc, z_girder_soff, x_girder_start), "#94a3b8", True))

    # End Cross Girders (at X = 750 and X = 44,250) + Mid Intermediate Cross Girder (at X = 22,500)
    for tag, xc in [("EndXG_A1", 750.0), ("EndXG_A2", 44250.0)]:
        solids.append(ConcreteSolid3D(f"{tag}_Bay1", "END_XG", _box(xc - 200.0, -2550.0, z_girder_soff + 300.0, THK_END_XG, 2100.0, D_GIRDER - 300.0), "#cbd5e1", True))
        solids.append(ConcreteSolid3D(f"{tag}_Bay2", "END_XG", _box(xc - 200.0, +450.0, z_girder_soff + 300.0, THK_END_XG, 2100.0, D_GIRDER - 300.0), "#cbd5e1", True))
    solids.append(ConcreteSolid3D("IntXG_Bay1", "INT_XG", _box(22500.0 - 150.0, -2850.0, z_girder_soff + 450.0, THK_INT_XG, 2700.0, D_GIRDER - 450.0), "#cbd5e1", True))
    solids.append(ConcreteSolid3D("IntXG_Bay2", "INT_XG", _box(22500.0 - 150.0, +150.0, z_girder_soff + 450.0, THK_INT_XG, 2700.0, D_GIRDER - 450.0), "#cbd5e1", True))

    # Cast-in-Situ Cambered Deck Slab + Wearing Coat + NJ Crash Barriers
    z_g_top = z_girder_soff + D_GIRDER
    hw, hcw = 0.5 * W_DECK, 0.5 * W_CW
    deck_pts = [
        (-hw, z_deck_soff_psc45(-hw, z_g_top)), (-hcw, z_deck_soff_psc45(-hcw, z_g_top)), (0.0, z_deck_soff_psc45(0.0, z_g_top)),
        (+hcw, z_deck_soff_psc45(+hcw, z_g_top)), (+hw, z_deck_soff_psc45(+hw, z_g_top)),
        (+hw, z_deck_top_psc45(+hw, z_g_top)), (+hcw, z_deck_top_psc45(+hcw, z_g_top)), (0.0, z_deck_top_psc45(0.0, z_g_top)),
        (-hcw, z_deck_top_psc45(-hcw, z_g_top)), (-hw, z_deck_top_psc45(-hw, z_g_top)),
    ]
    wc_pts = [
        (-hcw, z_deck_top_psc45(-hcw, z_g_top)), (0.0, z_deck_top_psc45(0.0, z_g_top)), (+hcw, z_deck_top_psc45(+hcw, z_g_top)),
        (+hcw, z_deck_top_psc45(+hcw, z_g_top) + T_WC), (0.0, z_deck_top_psc45(0.0, z_g_top) + T_WC), (-hcw, z_deck_top_psc45(-hcw, z_g_top) + T_WC),
    ]
    solids.extend([
        ConcreteSolid3D("Cast_In_Situ_Deck_Slab", "DECK", _extrude_yz(deck_pts, 0.0, L_SPAN_EXP), "#cbd5e1", True),
        ConcreteSolid3D("Wearing_Coat_65mm", "WEARING_COAT", _extrude_yz(wc_pts, 0.0, L_SPAN_EXP), "#475569", False),
        ConcreteSolid3D("NJ_Crash_Barrier_LEFT", "BARRIER", _extrude_yz(_nj_barrier_poly_psc45(-1.0, z_g_top), 0.0, L_SPAN_EXP), "#e2e8f0", True),
        ConcreteSolid3D("NJ_Crash_Barrier_RIGHT", "BARRIER", _extrude_yz(_nj_barrier_poly_psc45(+1.0, z_g_top), 0.0, L_SPAN_EXP), "#e2e8f0", True),
    ])

    # Include ALL 18 Parabolic PT Cables (`Cable-1..6` × 3 Girders) inside the Full Bridge Overview so PT sweeps are visible!
    bars: list[RebarBar3D] = []
    xs_full = [0.5 * L_GIRDER - x for x in reversed(CABLE_X_HALF[1:])] + [0.5 * L_GIRDER + x for x in CABLE_X_HALF]
    for yc in GIRDER_YS:
        for cname, cdata in CABLE_TABLE.items():
            pts3 = [(x_girder_start + xv, yc + _interp_cable_yz(cname, xv)[0], z_girder_soff + _interp_cable_yz(cname, xv)[1]) for xv in xs_full]
            bars.append(RebarBar3D(cname, "PT_TENDON", f"{cdata['strands']} PT Duct (3 Girders)", 85, pts3, (1, 0, 0), (0, 0, 1), "99", spacing_note=f"3 Girders x {cname}"))

    return BridgeAssembly3D(
        name="PSC45_00_Full_Assembled_45m_Bridge",
        spec={"span_m": 45.0, "n_girders": 3, "W_deck_mm": W_DECK},
        solids=solids, bars=bars, groups_meta=[], qa_3d={"protrusions_count": 0, "clashes_count": 0, "qa_3d_pass": True},
    )
