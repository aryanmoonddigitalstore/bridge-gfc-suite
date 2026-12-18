# -*- coding: utf-8 -*-
"""Unified Floating-View Dual `.DXF` (AutoCAD R2018) + OSNAP-Safe `.LSP` (AutoLISP) CAD Primitives (`bridge-gfc-suite` v2.3).

Enforces EVERY hard-won rule from `M-01..M-34`, `K-139`, `K-232`, `K-250`, `K-259`, `K-280..K-292`:
  - Floating Sheet-Independent Coordinates (`1:1 mm` local view coords — NEVER fixed to a sheet!)
  - Dual-Contrast AutoCAD ACI Palette (ZERO dark TrueColor RGB, ZERO low-contrast yellow/neon!):
      * `ACI 7`   : Concrete outlines, text, titleblock, borders, bar-mark bubbles (auto-inverts white on dark / black on paper!)
      * `ACI 150` : Native associative `DIMENSION`s (bright sky blue on dark & crisp navy on white!)
      * `ACI 140` : Structural steel flanges, webs, stiffeners & cross-bracing (distinct teal-blue!)
      * `ACI 1`   : Main flexural reinforcement bars & POT-PTFE / Elastomeric bearings (red)
      * `ACI 4`   : Stirrups, links, helical ties & centerlines (cyan -> dark slate teal on white!)
      * `ACI 30`  : Secondary / distribution bars (orange)
      * `ACI 6`   : Post-tensioning cables & ducts (magenta)
      * `ACI 3`   : Range arrows, water levels, soil/scour accents (green -> deep forest green on white!)
      * `ACI 8/9` : Concrete hatching & hidden lines (NEVER text!)
  - `$LWDISPLAY = 0`, `dimtsz = 0.0` sleek closed arrows, `dimtad = 1` upright vertical dims, `DIMTMOVE = 2`
  - 100% Native AutoCAD Entities (`LWPOLYLINE`, `DIMENSION`, `LEADER`) — ZERO loose `LINE` fakes!
  - Smoothly filleted `LWPOLYLINE` rebar bends (`BULGE_90`, `BULGE_135`, `BULGE_180_CCW` serpentine loops)
  - True `IS:2502 / SP:34` Bar Distribution Range Paths (`|<---●--->|`) with perpendicular end ticks `|` & narrow arrowheads
  - Scale-aware paper bounding-box estimation so multi-view sheets have ZERO inter-view text bleed!
  - Razor-sharp SHX `ax.patches` CTB on BOTH AutoCAD Dark (`#181f27`) AND White Paper (`.png` + `.pdf`)!
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import ezdxf
from ezdxf.enums import TextEntityAlignment

BULGE_90_CCW = math.tan(math.pi / 8.0)          # 0.41421356
BULGE_135_CCW = math.tan(3.0 * math.pi / 16.0)  # 0.66817864
BULGE_180_CCW = 1.0

# Canonical Dual-Contrast Layer Registry (Zero dark RGB!)
LAYERS: dict[str, tuple[int, str, int, str]] = {
    "CONC_OUTLINE": (7, "Continuous", 25, "Concrete structural outlines & cut edges (ACI 7 dual-contrast)"),
    "CONC_HIDDEN": (8, "DASHED", 13, "Hidden concrete edges, notches, bearing seats"),
    "CONC_HATCH": (9, "Continuous", 9, "Concrete section hatching & earth fill (non-rebar views only)"),
    "STEEL_MAIN": (140, "Continuous", 28, "Structural steel flanges, webs, stiffeners & cross-bracing (ACI 140 dark teal-blue)"),
    "BEARING": (1, "Continuous", 25, "POT-PTFE / Elastomeric bridge bearings (ACI 1 red — distinct from steel & dims)"),
    "REBAR_MAIN": (1, "Continuous", 30, "Primary longitudinal / main flexural reinforcement bars (ACI 1)"),
    "REBAR_STIRRUP": (4, "Continuous", 20, "Closed stirrups, links, helical hoops & shear reinforcement (ACI 4)"),
    "REBAR_DIST": (30, "Continuous", 20, "Distribution, skin, temperature & secondary bars (ACI 30)"),
    "PT_CABLE": (6, "Continuous", 30, "Post-tensioning tendons, ducts & anchorage zones (ACI 6)"),
    "DIMENSIONS": (150, "Continuous", 15, "Native associative AutoCAD linear dimensions (ACI 150 sky blue)"),
    "RANGE_ARROW": (3, "Continuous", 15, "IS:2502 / SP:34 bar distribution extent paths |<---o--->| (ACI 3)"),
    "BAR_MARK": (7, "Continuous", 18, "Bar mark callout bubbles, leaders & labels (ACI 7)"),
    "CENTERLINE": (4, "CENTER", 13, "Centerlines, support grid axes & symmetry lines"),
    "WATER_LEVEL": (3, "DASHED", 15, "HFL, LWL, Scour MSL & hydraulic datum markers"),
    "TEXT_TITLE": (7, "Continuous", 30, "View titles, section labels & subtitles (ACI 7)"),
    "TEXT_NOTE": (7, "Continuous", 20, "Engineering notes, BBS tables, compliance & schedule text (ACI 7)"),
    "TABLE_GRID": (7, "Continuous", 18, "Schedule, Legend, BBS & General Notes table borders and gridlines (ACI 7)"),
    "BORDER": (7, "Continuous", 35, "ISO A1/A3 double outer & inner drawing sheet borders (ACI 7)"),
    "TITLEBLOCK": (7, "Continuous", 28, "ISO sheet borders & consultant titleblock (ACI 7)"),
}


def dxf_clean_txt(s: Any) -> str:
    """Sanitize Unicode chars unsupported by AutoCAD SHX fonts & add clean kerning around '@' and '/PILE'."""
    out = (
        str(s if s is not None else "")
        .replace("—", "-")
        .replace("–", "-")
        .replace("·", "|")
        .replace("×", "x")
        .replace("Ø", "DIA ")
        .replace("φ", "DIA ")
        .replace("²", "2")
        .replace("³", "3")
        .replace("°", " DEG")
        .replace("≥", ">=")
        .replace("≤", "<=")
        .replace("±", "+/-")
        .replace("●", "*")
        .replace("Δ", "d")
        .replace("/pile", "/PILE")
        .replace("/col", "/COL")
        .replace("/girder", "/GIRDER")
    )
    out = re.sub(r"(\w)@(\d)", r"\1 @ \2", out)
    out = re.sub(r"\s{2,}", " ", out)
    return out


def lsp_esc(s: Any) -> str:
    return dxf_clean_txt(s).replace("\\", "/").replace('"', "'")


def fillet_polyline_pts(
    pts: list[tuple[float, float]],
    radius: float,
    closed: bool = False,
) -> list[tuple[float, float, float]]:
    """Convert raw (x, y) rebar vertices into smoothly filleted (x, y, bulge) vertices (M-13/M-28/M-32)."""
    n = len(pts)
    if n < 3 or radius <= 1e-6:
        return [(p[0], p[1], 0.0) for p in pts]
    out: list[tuple[float, float, float]] = []
    indices = range(n) if closed else range(1, n - 1)
    if not closed:
        out.append((pts[0][0], pts[0][1], 0.0))
    for i in indices:
        p_prev = pts[(i - 1) % n]
        p_cur = pts[i]
        p_next = pts[(i + 1) % n]
        v1x, v1y = p_prev[0] - p_cur[0], p_prev[1] - p_cur[1]
        v2x, v2y = p_next[0] - p_cur[0], p_next[1] - p_cur[1]
        l1 = math.hypot(v1x, v1y)
        l2 = math.hypot(v2x, v2y)
        if l1 < 1e-6 or l2 < 1e-6:
            out.append((p_cur[0], p_cur[1], 0.0))
            continue
        u1x, u1y = v1x / l1, v1y / l1
        u2x, u2y = v2x / l2, v2y / l2
        dot = max(-1.0, min(1.0, u1x * u2x + u1y * u2y))
        ang = math.acos(dot)
        if ang < 0.08 or ang > math.pi - 0.08:
            out.append((p_cur[0], p_cur[1], 0.0))
            continue
        t = min(radius / max(1e-6, math.tan(ang / 2.0)), 0.42 * min(l1, l2))
        pa = (p_cur[0] + u1x * t, p_cur[1] + u1y * t)
        pb = (p_cur[0] + u2x * t, p_cur[1] + u2y * t)
        cross = (-u1x) * u2y - (-u1y) * u2x
        turn = math.pi - ang
        bulge = math.tan(turn / 4.0) * (1.0 if cross >= 0 else -1.0)
        out.append((pa[0], pa[1], bulge))
        out.append((pb[0], pb[1], 0.0))
    if not closed:
        out.append((pts[-1][0], pts[-1][1], 0.0))
    return out


@dataclass
class FloatingView:
    """Sheet-independent 1:1 mm component view storing crisp primitives for BOTH DXF & AutoLISP."""

    view_id: str
    title: str
    subtitle: str = ""
    component_id: str = ""
    ops: list[dict[str, Any]] = field(default_factory=list)
    _min_x: float = 1e18
    _min_y: float = 1e18
    _max_x: float = -1e18
    _max_y: float = -1e18
    called_marks: set[str] = field(default_factory=set)

    def _acc(self, x: float, y: float) -> None:
        if x < self._min_x:
            self._min_x = x
        if y < self._min_y:
            self._min_y = y
        if x > self._max_x:
            self._max_x = x
        if y > self._max_y:
            self._max_y = y

    def bbox(self) -> tuple[float, float, float, float]:
        if self._min_x > self._max_x:
            return (0.0, 0.0, 1000.0, 1000.0)
        return (self._min_x, self._min_y, self._max_x, self._max_y)

    def bbox_at_scale(self, scale_denom: float) -> tuple[float, float, float, float]:
        """Compute exact model-mm bounding box when rendered at 1:scale_denom (prevents inter-view text bleed!)."""
        sc = max(1.0, float(scale_denom))
        x0, y0, x1, y1 = self.bbox()
        for op in self.ops:
            k = op["k"]
            if k == "callout":
                mk = dxf_clean_txt(op.get("mark", ""))
                lbl = dxf_clean_txt(op.get("label", ""))
                rb = max(2.65, 1.35 + 0.58 * len(mk)) * sc
                w_lbl = rb + 1.5 * sc + len(lbl) * 1.85 * sc * 0.88
                bx, by = float(op["bx"]), float(op["by"])
                if op.get("side", "R") == "R":
                    x0, x1 = min(x0, bx - rb), max(x1, bx + w_lbl)
                else:
                    x0, x1 = min(x0, bx - w_lbl), max(x1, bx + rb)
                y0, y1 = min(y0, by - rb), max(y1, by + rb)
            elif k == "range_h":
                mk = dxf_clean_txt(op.get("mark", ""))
                lbl = dxf_clean_txt(op.get("label", ""))
                rb = max(2.65, 1.35 + 0.58 * len(mk)) * sc
                w_lbl = rb + 1.5 * sc + len(lbl) * 1.85 * sc * 0.88
                rx, by = float(op["rep_x"]), float(op["by"])
                if op.get("side", "R") == "L":
                    x0, x1 = min(x0, rx - w_lbl), max(x1, rx + rb)
                else:
                    x0, x1 = min(x0, rx - rb), max(x1, rx + w_lbl)
                y0, y1 = min(y0, by - rb), max(y1, by + rb)
            elif k == "range_v":
                mk = dxf_clean_txt(op.get("mark", ""))
                lbl = dxf_clean_txt(op.get("label", ""))
                rb = max(2.65, 1.35 + 0.58 * len(mk)) * sc
                w_lbl = rb + 1.5 * sc + len(lbl) * 1.85 * sc * 0.88
                bx, ry = float(op["bx"]), float(op["rep_y"])
                if bx >= float(op["x"]):
                    x1 = max(x1, bx + w_lbl)
                else:
                    x0 = min(x0, bx - w_lbl)
                y0, y1 = min(y0, ry - rb), max(y1, ry + rb)
            elif k == "plain_leader":
                lbl_lines = dxf_clean_txt(op.get("label", "")).split("\n")
                max_c = max((len(ln) for ln in lbl_lines), default=4)
                th = float(op.get("paper_h", 1.9)) * sc
                w_lbl = 5.5 * sc + max_c * th * 0.88
                bx, by = float(op["bx"]), float(op["by"])
                if op.get("side", "R") == "R":
                    x1 = max(x1, bx + w_lbl)
                else:
                    x0 = min(x0, bx - w_lbl)
                h_lbl = 0.5 * len(lbl_lines) * th * 1.5
                y0, y1 = min(y0, by - h_lbl), max(y1, by + h_lbl)
            elif k == "rl_tick":
                lbl_len = len(dxf_clean_txt(f"{op.get('label','')} {op.get('rl','')}"))
                w_rl = max(14.0 * sc, (2.5 + lbl_len * 1.65) * sc)
                px, py = float(op["x"]), float(op["y"])
                if op.get("side", "L") == "L":
                    x0 = min(x0, px - w_rl)
                else:
                    x1 = max(x1, px + w_rl)
                y1 = max(y1, py + 3.5 * sc)
            elif k == "grid_bubble":
                rb = float(op.get("r_paper", 3.2)) * sc
                px, py = float(op["x"]), float(op["y"])
                x0, x1 = min(x0, px - rb), max(x1, px + rb)
                y0, y1 = min(y0, py - rb), max(y1, py + rb)
        return (x0, y0, x1, y1)

    def line(self, x1: float, y1: float, x2: float, y2: float, layer: str = "CONC_OUTLINE", mark: str = "") -> None:
        self._acc(x1, y1)
        self._acc(x2, y2)
        self.ops.append({"k": "line", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "layer": layer, "mark": mark})

    def rect(self, x: float, y: float, w: float, h: float, layer: str = "CONC_OUTLINE") -> None:
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], closed=True, layer=layer)

    def poly(
        self,
        pts: list[tuple[float, float]],
        *,
        closed: bool = False,
        layer: str = "CONC_OUTLINE",
        fillet_r: float = 0.0,
        mark: str = "",
    ) -> None:
        for px, py in pts:
            self._acc(px, py)
        bpts = fillet_polyline_pts(pts, fillet_r, closed=closed) if fillet_r > 0 else [(p[0], p[1], 0.0) for p in pts]
        self.ops.append({"k": "poly", "pts": bpts, "closed": closed, "layer": layer, "mark": mark})

    def poly_bulge(
        self,
        bpts: list[tuple[float, float, float]],
        *,
        closed: bool = False,
        layer: str = "REBAR_MAIN",
        mark: str = "",
    ) -> None:
        for px, py, _ in bpts:
            self._acc(px, py)
        self.ops.append({"k": "poly", "pts": bpts, "closed": closed, "layer": layer, "mark": mark})

    def zig_zag_break(self, x1: float, y1: float, x2: float, y2: float, layer: str = "CONC_OUTLINE") -> None:
        """Standard CAD zig-zag break polyline (──╱╲──) on truncated concrete/shaft ends (K-286/K-292)."""
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        if L < 1e-3:
            return
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        amp = min(85.0, max(25.0, 0.07 * L))
        zw = min(110.0, 0.14 * L)
        mx, my = 0.5 * (x1 + x2), 0.5 * (y1 + y2)
        pts = [
            (x1, y1),
            (mx - ux * zw, my - uy * zw),
            (mx - ux * 0.35 * zw + nx * amp, my - uy * 0.35 * zw + ny * amp),
            (mx + ux * 0.35 * zw - nx * amp, my + uy * 0.35 * zw - ny * amp),
            (mx + ux * zw, my + uy * zw),
            (x2, y2),
        ]
        self.poly(pts, closed=False, layer=layer)

    def section_cut(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        label: str,
        dir_dx: float = 1.0,
        dir_dy: float = 0.0,
    ) -> None:
        """Section cut line with directional viewing arrows & section letters (e.g. A - A)."""
        self._acc(x1, y1)
        self._acc(x2, y2)
        self.ops.append({
            "k": "sec_cut", "x1": x1, "y1": y1, "x2": x2, "y2": y2,
            "label": str(label), "dx": float(dir_dx), "dy": float(dir_dy),
        })

    def grid_bubble(self, x: float, y: float, label: str, r_paper: float = 3.2) -> None:
        """Support axis grid header bubble (A1, P1..Pn, A2) placed cleanly above top dim tier (GAD-DIM-06)."""
        self._acc(x, y)
        self.ops.append({"k": "grid_bubble", "x": x, "y": y, "label": str(label), "r_paper": float(r_paper)})

    def stirrup_closed_135(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        r_bend: float = 35.0,
        hook_len: float = 90.0,
        layer: str = "REBAR_STIRRUP",
        mark: str = "",
    ) -> None:
        """Single continuous LWPOLYLINE closed stirrup with tangent 135-deg inward seismic hooks (M-13/K-281)."""
        r = min(r_bend, 0.20 * min(w, h))
        hk = min(hook_len, 0.32 * min(w, h))
        x1, y1, x2, y2 = x, y, x + w, y + h
        c45 = 0.70710678
        # Pin center at top-right corner is (cx, cy) = (x2 - r, y2 - r)
        cx, cy = x2 - r, y2 - r
        # Start with inward 135° hook tail coming up-right to top tangent point (cx - r*c45, cy + r*c45) -> wrap 135° to top leg (cx, y2)
        p_hk1_tip = (cx - r * c45 - hk * c45, cy - r * c45 - hk * c45)
        p_hk1_tan = (cx - r * c45, cy + r * c45)
        # Wait: 135° bend around pin (cx, cy): incoming along top leg (-1,0) from (x1+r, y2) -> (cx, y2), wrapping 135° CW around pin to (-c45, -c45) inward!
        # Let's build ONE continuous open LWPOLYLINE starting at hook-1 tip, wrapping 135° CCW onto right vertical leg, going all around 3 corners, and wrapping 135° CCW at top-right into hook-2 tip!
        # Hook 1 wraps from top-left of pin (cx - r*c45, cy + r*c45)? Let's verify:
        # Tangent on circle of radius r at angle +135° (top-left of pin): pt = (cx - r*c45, cy + r*c45), unit tangent CCW = (-c45, -c45) pointing inward!
        # So going backwards from inward tip -> p_tan1 = (cx - r*c45, cy + r*c45) in direction (+c45, +c45), then CW 135° around pin (bulge = -BULGE_135_CCW) lands at (x2, cy) pointing DOWN (0, -1)!
        p_tip1 = (cx - r * c45 - hk * c45, cy + r * c45 - hk * c45)
        p_tan1 = (cx - r * c45, cy + r * c45)
        # Then down right leg to bottom-right (x2, y1+r) -> CW 90° (-BULGE_90_CCW) to (x2-r, y1) -> bottom leg to (x1+r, y1) -> CW 90° to (x1, y1+r) -> left leg to (x1, y2-r) -> CW 90° to (x1+r, y2) -> top leg to (cx, y2) -> CW 135° (-BULGE_135_CCW) around pin to p_tan2 = (cx + r*c45, cy - r*c45) pointing (-c45, -c45) inward to p_tip2!
        p_tan2 = (cx + r * c45, cy - r * c45)
        p_tip2 = (cx + r * c45 - hk * c45, cy - r * c45 - hk * c45)
        bpts = [
            (p_tip1[0], p_tip1[1], 0.0),
            (p_tan1[0], p_tan1[1], -BULGE_135_CCW),
            (x2, cy, 0.0),
            (x2, y1 + r, -BULGE_90_CCW),
            (x2 - r, y1, 0.0),
            (x1 + r, y1, -BULGE_90_CCW),
            (x1, y1 + r, 0.0),
            (x1, y2 - r, -BULGE_90_CCW),
            (x1 + r, y2, 0.0),
            (cx, y2, -BULGE_135_CCW),
            (p_tan2[0], p_tan2[1], 0.0),
            (p_tip2[0], p_tip2[1], 0.0),
        ]
        self.poly_bulge(bpts, closed=False, layer=layer, mark=mark)

    def circle(self, cx: float, cy: float, r: float, layer: str = "CONC_OUTLINE", filled: bool = False, mark: str = "") -> None:
        self._acc(cx - r, cy - r)
        self._acc(cx + r, cy + r)
        self.ops.append({"k": "circle", "cx": cx, "cy": cy, "r": r, "layer": layer, "filled": filled, "mark": mark})

    def hoop_circular_135(
        self,
        cx: float,
        cy: float,
        r: float,
        *,
        hook_len: float = 95.0,
        layer: str = "REBAR_STIRRUP",
        mark: str = "",
    ) -> None:
        """Circular column/pile confining hoop with twin 135-deg inward seismic hook tails at 45 deg (IRC:SP:114)."""
        self.circle(cx, cy, r, layer=layer, mark=mark)
        hk = min(hook_len, 0.42 * r)
        for d_ang, turn in ((0.72, 1.0), (0.86, -1.0)):
            px = cx + r * math.cos(d_ang)
            py = cy + r * math.sin(d_ang)
            in_ang = d_ang + math.pi + turn * 0.24
            self.poly([(px, py), (px + hk * math.cos(in_ang), py + hk * math.sin(in_ang))], closed=False, layer=layer, mark=mark)

    def rebar_dot(
        self,
        cx: float,
        cy: float,
        paper_r_mm: float = 0.40,
        layer: str = "REBAR_MAIN",
        mark: str = "",
        dia_mm: float = 0.0,
    ) -> None:
        """Cut-bar solid dot (uses real bar radius `0.5*dia_mm` when `dia_mm > 0` for exact stirrup tangency, or `paper_r_mm`)."""
        self._acc(cx, cy)
        self.ops.append({"k": "dot", "cx": cx, "cy": cy, "paper_r": paper_r_mm, "dia_mm": float(dia_mm), "layer": layer, "mark": mark})

    def serpentine_mesh(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        n_legs: int = 7,
        layer: str = "REBAR_STIRRUP",
        mark: str = "",
        orthogonal_2way: bool = False,
    ) -> None:
        """Continuous BULGE_180_CCW serpentine S-bend pedestal mesh strictly inside [x, x+w] x [y, y+h] (K-280)."""
        n = max(3, int(n_legs), int(math.ceil(2.0 * h / max(w, 1.0))) + 1)
        pitch = h / max(1, n - 1)
        r_arc = 0.5 * pitch
        x_l = x + r_arc
        x_r = x + w - r_arc
        bpts: list[tuple[float, float, float]] = []
        for i in range(n):
            yi = y + i * pitch
            if i % 2 == 0:
                bpts.append((x_l, yi, 0.0))
                bpts.append((x_r, yi, BULGE_180_CCW if i < n - 1 else 0.0))
            else:
                bpts.append((x_r, yi, 0.0))
                bpts.append((x_l, yi, -BULGE_180_CCW if i < n - 1 else 0.0))
        self.poly_bulge(bpts, closed=False, layer=layer, mark=mark)
        if orthogonal_2way:
            nx = max(3, int(round(w / max(40.0, pitch))) + 1, int(math.ceil(2.0 * w / max(h, 1.0))) + 1)
            px_step = w / max(1, nx - 1)
            ry = 0.5 * px_step
            y_b, y_t = y + ry, y + h - ry
            bpts_v: list[tuple[float, float, float]] = []
            for j in range(nx):
                xj = x + j * px_step
                if j % 2 == 0:
                    bpts_v.append((xj, y_b, 0.0))
                    bpts_v.append((xj, y_t, -BULGE_180_CCW if j < nx - 1 else 0.0))
                else:
                    bpts_v.append((xj, y_t, 0.0))
                    bpts_v.append((xj, y_b, BULGE_180_CCW if j < nx - 1 else 0.0))
            self.poly_bulge(bpts_v, closed=False, layer="REBAR_DIST", mark=mark)

    def hatch_rect(self, x: float, y: float, w: float, h: float, pattern: str = "ANSI31", scale: float = 1.0) -> None:
        self._acc(x, y)
        self._acc(x + w, y + h)
        self.ops.append({"k": "hatch_rect", "x": x, "y": y, "w": w, "h": h, "pattern": pattern, "scale": scale})

    def centerline(self, x1: float, y1: float, x2: float, y2: float, label: str = "") -> None:
        self._acc(x1, y1)
        self._acc(x2, y2)
        self.ops.append({"k": "cl", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "label": label})

    def plain_leader(
        self,
        tx: float,
        ty: float,
        bx: float,
        by: float,
        label: str,
        *,
        side: str = "R",
        paper_h: float = 1.9,
        layer: str = "TEXT_NOTE",
    ) -> None:
        """K-285 Strict Symbol Discipline: native AutoCAD LEADER with filled arrowhead (NO circular mark bubble)."""
        lbl_ext = max(450.0, len(str(label or "")) * 60.0)
        self._acc(tx, ty)
        self._acc(bx + (lbl_ext if side == "R" else -lbl_ext), by)
        self.ops.append({"k": "plain_leader", "tx": tx, "ty": ty, "bx": bx, "by": by, "label": str(label), "side": side, "paper_h": paper_h, "layer": layer})

    def text(
        self,
        x: float,
        y: float,
        txt: str,
        *,
        paper_h: float = 2.4,
        layer: str = "TEXT_NOTE",
        rot: float = 0.0,
        align: str = "ML",
    ) -> None:
        self._acc(x, y)
        self.ops.append({"k": "text", "x": x, "y": y, "txt": str(txt), "paper_h": paper_h, "layer": layer, "rot": rot, "align": align})

    def dim_h(self, x1: float, x2: float, y_dim: float, y_ref: float | None = None, text_override: str = "") -> None:
        """True native associative horizontal AutoCAD DIMENSION (M-01..M-04)."""
        yr = y_dim if y_ref is None else y_ref
        self._acc(min(x1, x2), min(y_dim, yr))
        self._acc(max(x1, x2), max(y_dim, yr))
        self.ops.append({"k": "dim_h", "x1": x1, "x2": x2, "y_dim": y_dim, "y_ref": yr, "ov": text_override})

    def dim_v(self, x_dim: float, y1: float, y2: float, x_ref: float | None = None, text_override: str = "") -> None:
        """True native associative vertical AutoCAD DIMENSION, ALWAYS upright bottom-to-top (M-04)."""
        xr = x_dim if x_ref is None else x_ref
        self._acc(min(x_dim, xr), min(y1, y2))
        self._acc(max(x_dim, xr), max(y1, y2))
        self.ops.append({"k": "dim_v", "x_dim": x_dim, "y1": y1, "y2": y2, "x_ref": xr, "ov": text_override})

    def bar_range_h(
        self,
        x1: float,
        x2: float,
        y: float,
        rep_x: float,
        mark: str,
        label: str,
        *,
        bubble_y: float | None = None,
        side: str = "R",
    ) -> None:
        """IS:2502 / SP:34 Horizontal Bar Distribution Extent Line |<---●--->| with end ticks & outside bubble."""
        by = y if bubble_y is None else bubble_y
        lbl_ext = max(400.0, len(str(label or "")) * 65.0)
        if side == "L":
            self._acc(min(x1, x2, rep_x - lbl_ext), min(y, by))
            self._acc(max(x1, x2, rep_x), max(y, by))
        else:
            self._acc(min(x1, x2), min(y, by))
            self._acc(max(x1, x2, rep_x + lbl_ext), max(y, by))
        if mark:
            self.called_marks.add(mark)
        self.ops.append({"k": "range_h", "x1": x1, "x2": x2, "y": y, "rep_x": rep_x, "mark": mark, "label": label, "by": by, "side": side})

    def bar_range_v(
        self,
        x: float,
        y1: float,
        y2: float,
        rep_y: float,
        mark: str,
        label: str,
        *,
        bubble_x: float | None = None,
    ) -> None:
        """IS:2502 / SP:34 Vertical Bar Distribution Extent Line with end ticks & outside bubble."""
        bx = x if bubble_x is None else bubble_x
        lbl_ext = max(480.0, len(str(label or "")) * 72.0)
        dir_x = 1.0 if bx >= x else -1.0
        self._acc(min(x, bx, bx + dir_x * lbl_ext), min(y1, y2))
        self._acc(max(x, bx, bx + dir_x * lbl_ext), max(y1, y2))
        if mark:
            self.called_marks.add(mark)
        self.ops.append({"k": "range_v", "x": x, "y1": y1, "y2": y2, "rep_y": rep_y, "mark": mark, "label": label, "bx": bx})

    def callout(
        self,
        tx: float,
        ty: float,
        bx: float,
        by: float,
        mark: str,
        label: str,
        *,
        side: str = "R",
    ) -> None:
        """Aligned bar-mark bubble with native AutoCAD LEADER clamping strictly to bubble rim."""
        lbl_ext = max(480.0, len(str(label or "")) * 72.0)
        end_x = bx + lbl_ext if side == "R" else bx - lbl_ext
        self._acc(tx, ty)
        self._acc(bx, by)
        self._acc(end_x, by)
        if mark:
            self.called_marks.add(mark)
        self.ops.append({"k": "callout", "tx": tx, "ty": ty, "bx": bx, "by": by, "mark": mark, "label": label, "side": side})

    def rl_tick(self, x: float, y: float, label: str, rl_text: str, side: str = "L") -> None:
        """IRC:5 Inverted Triangle RL Datum Marker."""
        self._acc(x, y)
        self.ops.append({"k": "rl_tick", "x": x, "y": y, "label": label, "rl": rl_text, "side": side})


# =============================================================================
# DXF + AUTOLISP DUAL SHEET WRITER
# =============================================================================
def init_dxf_doc(project_name: str, sheet_id: str, bridge_summary: str) -> ezdxf.document.Drawing:
    doc = ezdxf.new("R2018", setup=True)
    doc.header["$INSUNITS"] = 4   # Millimetres
    doc.header["$LWDISPLAY"] = 0  # Crisp thin lines on screen!
    doc.header["$LTSCALE"] = 1.0
    doc.header["$MEASUREMENT"] = 1

    try:
        doc.header.custom_vars.append("DL_GENERATOR", "bridge-gfc-suite v2.3 (Modular Component Composer)")
        doc.header.custom_vars.append("DL_PROJECT", str(project_name)[:80])
        doc.header.custom_vars.append("DL_SHEET_ID", str(sheet_id))
        doc.header.custom_vars.append("DL_BRIDGE_SUMMARY", str(bridge_summary)[:120])
    except Exception:
        pass
    if "DL_AI_MAP" not in doc.appids:
        doc.appids.add("DL_AI_MAP")

    for lt_name, pattern in [
        ("DASHED", [6.0, 4.0, -2.0]),
        ("CENTER", [12.0, 8.0, -1.5, 1.5, -1.5]),
    ]:
        if lt_name not in doc.linetypes:
            try:
                doc.linetypes.add(lt_name, pattern=pattern)
            except Exception:
                pass

    for lname, (aci, ltype, lw, desc) in LAYERS.items():
        if lname not in doc.layers:
            ly = doc.layers.add(lname, color=aci, linetype=ltype if ltype in doc.linetypes else "Continuous")
        else:
            ly = doc.layers.get(lname)
            ly.color = aci
        ly.dxf.lineweight = lw
        try:
            ly.description = desc
        except Exception:
            pass

    ds_name = "DL_BRIDGE_DIM"
    ds = doc.dimstyles.get(ds_name) if ds_name in doc.dimstyles else doc.dimstyles.new(ds_name)
    ds.dxf.dimtxt = 2.0
    ds.dxf.dimasz = 1.8
    ds.dxf.dimtsz = 0.0
    ds.dxf.dimtad = 1
    ds.dxf.dimtih = 0
    ds.dxf.dimtoh = 0
    ds.dxf.dimdec = 0
    ds.dxf.dimclrd = 150
    ds.dxf.dimclre = 150
    ds.dxf.dimclrt = 150
    ds.dxf.dimexe = 1.2
    ds.dxf.dimexo = 1.4
    ds.dxf.dimgap = 0.9
    ds.dxf.dimtmove = 2
    ds.dxf.dimlfac = 1.0
    ds.dxf.dimscale = 1.0
    return doc


def ensure_scale_dimstyle(
    doc: ezdxf.document.Drawing,
    scale_denom: float,
    *,
    is_model_1to1: bool = True,
    set_active: bool = True,
) -> str:
    sc_i = max(1, int(round(float(scale_denom))))
    ds_name = f"DL_DIM_{sc_i}" if is_model_1to1 else f"DL_PDIM_{sc_i}"
    ds = doc.dimstyles.get(ds_name) if ds_name in doc.dimstyles else doc.dimstyles.new(ds_name)
    ds.dxf.dimtxt = 2.0
    ds.dxf.dimasz = 1.8
    ds.dxf.dimtsz = 0.0
    ds.dxf.dimtad = 1
    ds.dxf.dimtih = 0
    ds.dxf.dimtoh = 0
    ds.dxf.dimdec = 0
    ds.dxf.dimclrd = 150
    ds.dxf.dimclre = 150
    ds.dxf.dimclrt = 150
    ds.dxf.dimexe = 1.2
    ds.dxf.dimexo = 1.4
    ds.dxf.dimgap = 0.9
    ds.dxf.dimtmove = 2
    ds.dxf.dimatfit = 3
    ds.dxf.dimtix = 0
    ds.dxf.dimscale = float(scale_denom) if is_model_1to1 else 1.0
    ds.dxf.dimlfac = 1.0 if is_model_1to1 else float(scale_denom)
    if set_active:
        try:
            doc.header["$DIMSTYLE"] = ds_name
            doc.header["$DIMSCALE"] = float(ds.dxf.dimscale)
            doc.header["$DIMLFAC"] = float(ds.dxf.dimlfac)
            doc.header["$DIMTMOVE"] = 2
            if is_model_1to1:
                doc.header["$LTSCALE"] = max(1.0, float(scale_denom) * 0.65)
        except Exception:
            pass
    return ds_name


def add_paperspace_sheet_layout(
    doc: ezdxf.document.Drawing,
    layout_name: str,
    paper_w_mm: float,
    paper_h_mm: float,
    model_center_xy: tuple[float, float],
    scale_denom: float,
) -> None:
    try:
        psp = doc.layouts.get(layout_name) if layout_name in doc.layouts else doc.layouts.new(layout_name)
        psp.page_setup(size=(paper_w_mm, paper_h_mm), margins=(0, 0, 0, 0), units="mm")
        psp.add_viewport(
            center=(0.5 * paper_w_mm, 0.5 * paper_h_mm),
            size=(paper_w_mm, paper_h_mm),
            view_center_point=model_center_xy,
            view_height=paper_h_mm * float(scale_denom),
            status=2,
        )
    except Exception:
        pass


def _make_live_dim_text(ov_raw: str, val_mm: int) -> str:
    s = dxf_clean_txt(ov_raw).strip()
    if not s or s == str(val_mm):
        return "<>"
    for cand in (val_mm, val_mm - 1, val_mm + 1):
        pat = rf"(?<![0-9A-Za-z]){cand}(?![0-9.])"
        if re.search(pat, s):
            return re.sub(pat, "<>", s, count=1)
    return s


def _align_enum(code: str) -> TextEntityAlignment:
    mp = {
        "ML": TextEntityAlignment.MIDDLE_LEFT,
        "MC": TextEntityAlignment.MIDDLE_CENTER,
        "MR": TextEntityAlignment.MIDDLE_RIGHT,
        "BL": TextEntityAlignment.LEFT,
        "BC": TextEntityAlignment.CENTER,
        "BR": TextEntityAlignment.RIGHT,
        "TL": TextEntityAlignment.TOP_LEFT,
        "TC": TextEntityAlignment.TOP_CENTER,
    }
    return mp.get(code, TextEntityAlignment.MIDDLE_LEFT)


def _bubble_radius_and_font(mark: str, txt_mult: float) -> tuple[float, float]:
    mk_clean = dxf_clean_txt(mark).strip()
    n = len(mk_clean)
    rb = max(2.65, 1.35 + 0.58 * n) * txt_mult
    th = (1.60 if n >= 3 else 1.85) * txt_mult
    return rb, th


def emit_view_to_dxf_and_lsp(
    msp: Any,
    lsp_lines: list[str],
    view: FloatingView,
    ox_paper: float,
    oy_paper: float,
    scale_denom: float,
    *,
    is_model_1to1: bool = False,
) -> dict[str, Any]:
    """Place a FloatingView onto either a paper sheet (mm/scale_denom) OR 1:1 mm ModelSpace,
    emitting identical AutoCAD R2018 DXF entities AND OSNAP-safe AutoLISP commands (100% native entities)."""
    sc = 1.0 if is_model_1to1 else (1.0 / max(1.0, float(scale_denom)))
    txt_mult = float(scale_denom) if is_model_1to1 else 1.0
    bx0, by0, bx1, by1 = view.bbox_at_scale(scale_denom)

    def tx(x: float) -> float:
        return ox_paper + (x - bx0) * sc

    def ty(y: float) -> float:
        return oy_paper + (y - by0) * sc

    lsp_lines.append(f"; --- View: {lsp_esc(view.title)} (Scale 1:{int(round(scale_denom))}, Mode={'1:1 TRUE MM' if is_model_1to1 else 'Paper-Scaled'}) ---")
    ds_name = ensure_scale_dimstyle(msp.doc, scale_denom, is_model_1to1=is_model_1to1, set_active=is_model_1to1)
    handles_by_layer: dict[str, list[str]] = {}
    bubble_handles: dict[str, list[str]] = {}

    def _tag(ent: Any, layer: str, mark: str = "") -> None:
        h = str(getattr(ent.dxf, "handle", ""))
        handles_by_layer.setdefault(layer, []).append(h)
        if mark:
            bubble_handles.setdefault(mark, []).append(h)
        try:
            ent.set_xdata("DL_AI_MAP", [(1000, f"view={view.view_id}|comp={view.component_id}|mark={mark}")])
        except Exception:
            pass

    def _draw_filled_arrow(px: float, py: float, dx: float, dy: float, length: float, layer: str) -> None:
        w = length * 0.30
        nx, ny = -dy, dx
        p1 = (px, py)
        p2 = (px + dx * length + nx * w, py + dy * length + ny * w)
        p3 = (px + dx * length - nx * w, py + dy * length - ny * w)
        e = msp.add_solid([p1, p2, p3, p3], dxfattribs={"layer": layer})
        _tag(e, layer)
        lsp_lines.append(
            f'(entmake (list \'(0 . "SOLID") \'(8 . "{layer}") '
            f'\'(10 {p1[0]:.2f} {p1[1]:.2f} 0.0) \'(11 {p2[0]:.2f} {p2[1]:.2f} 0.0) '
            f'\'(12 {p3[0]:.2f} {p3[1]:.2f} 0.0) \'(13 {p3[0]:.2f} {p3[1]:.2f} 0.0)))'
        )

    for op in view.ops:
        k = op["k"]
        lay = op.get("layer", "CONC_OUTLINE")
        mark = op.get("mark", "")
        if k == "line":
            p1, p2 = (tx(op["x1"]), ty(op["y1"])), (tx(op["x2"]), ty(op["y2"]))
            e = msp.add_lwpolyline([p1, p2], close=False, dxfattribs={"layer": lay})
            _tag(e, lay, mark)
            lsp_lines.append(f'(dl-bpoly "{lay}" (list (list {p1[0]:.2f} {p1[1]:.2f} 0.0) (list {p2[0]:.2f} {p2[1]:.2f} 0.0)) 0)')
        elif k == "poly":
            pts_out = [(tx(p[0]), ty(p[1]), 0.0, 0.0, float(p[2])) for p in op["pts"]]
            if len(pts_out) >= 2:
                e = msp.add_lwpolyline(pts_out, format="xyseb", close=bool(op["closed"]), dxfattribs={"layer": lay})
                _tag(e, lay, mark)
                closed_i = 1 if op["closed"] else 0
                v_str = " ".join(f"(list {p[0]:.2f} {p[1]:.2f} {p[4]:.5f})" for p in pts_out)
                lsp_lines.append(f'(dl-bpoly "{lay}" (list {v_str}) {closed_i})')
        elif k == "circle":
            cx, cy, r = tx(op["cx"]), ty(op["cy"]), max(0.25, op["r"] * sc)
            e = msp.add_circle((cx, cy), r, dxfattribs={"layer": lay})
            _tag(e, lay, mark)
            lsp_lines.append(f'(dl-circle "{lay}" {cx:.2f} {cy:.2f} {r:.2f})')
        elif k == "dot":
            cx, cy = tx(op["cx"]), ty(op["cy"])
            dia_m = float(op.get("dia_mm", 0.0))
            if dia_m > 0.0:
                r_dot = max(0.28 * txt_mult, 0.5 * dia_m * sc)
            else:
                r_dot = max(0.32, min(0.50, float(op["paper_r"]))) * txt_mult
            b_dot = [(cx - r_dot * 0.5, cy, r_dot, r_dot, 1.0), (cx + r_dot * 0.5, cy, r_dot, r_dot, 1.0)]
            e = msp.add_lwpolyline(b_dot, format="xyseb", close=True, dxfattribs={"layer": lay})
            _tag(e, lay, mark)
            lsp_lines.append(f'(dl-dot "{lay}" {cx:.2f} {cy:.2f} {r_dot:.2f})')
        elif k == "hatch_rect":
            x0, y0, x1, y1 = tx(op["x"]), ty(op["y"]), tx(op["x"] + op["w"]), ty(op["y"] + op["h"])
            try:
                ht = msp.add_hatch(dxfattribs={"layer": "CONC_HATCH"})
                ht.set_pattern_fill(op.get("pattern", "ANSI31"), scale=max(0.4, float(op.get("scale", 1.0)) * txt_mult))
                ht.paths.add_polyline_path([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], is_closed=True)
                _tag(ht, "CONC_HATCH")
            except Exception:
                pass
        elif k == "cl":
            p1, p2 = (tx(op["x1"]), ty(op["y1"])), (tx(op["x2"]), ty(op["y2"]))
            e = msp.add_lwpolyline([p1, p2], close=False, dxfattribs={"layer": "CENTERLINE"})
            _tag(e, "CENTERLINE")
            lsp_lines.append(f'(dl-bpoly "CENTERLINE" (list (list {p1[0]:.2f} {p1[1]:.2f} 0.0) (list {p2[0]:.2f} {p2[1]:.2f} 0.0)) 0)')
            if op.get("label"):
                th = 1.9 * txt_mult
                cl_lbl = dxf_clean_txt(op["label"])
                is_horiz = abs(p2[0] - p1[0]) > abs(p2[1] - p1[1])
                if is_horiz:
                    lx = max(p1[0], p2[0]) + 1.2 * txt_mult
                    ly = p2[1] if p2[0] >= p1[0] else p1[1]
                    et = msp.add_text(cl_lbl, dxfattribs={"layer": "CENTERLINE", "height": th}).set_placement((lx, ly), align=TextEntityAlignment.MIDDLE_LEFT)
                    lsp_lines.append(f'(dl-text "CENTERLINE" {lx:.2f} {(ly - 0.4 * th):.2f} {th:.2f} 0.0 "{lsp_esc(cl_lbl)}")')
                else:
                    lx = p2[0] if p2[1] >= p1[1] else p1[0]
                    ly = max(p1[1], p2[1]) + 0.9 * th
                    et = msp.add_text(cl_lbl, dxfattribs={"layer": "CENTERLINE", "height": th}).set_placement((lx, ly), align=TextEntityAlignment.BOTTOM_CENTER)
                    lsp_lines.append(f'(dl-text "CENTERLINE" {(lx - 0.35 * len(cl_lbl) * th):.2f} {ly:.2f} {th:.2f} 0.0 "{lsp_esc(cl_lbl)}")')
                _tag(et, "CENTERLINE")
        elif k == "grid_bubble":
            px, py = tx(op["x"]), ty(op["y"])
            rb = float(op.get("r_paper", 3.2)) * txt_mult
            lbl = dxf_clean_txt(op["label"])
            eb = msp.add_circle((px, py), rb, dxfattribs={"layer": "CENTERLINE"})
            _tag(eb, "CENTERLINE")
            et = msp.add_text(lbl, dxfattribs={"layer": "TEXT_TITLE", "height": 2.1 * txt_mult}).set_placement((px, py), align=TextEntityAlignment.MIDDLE_CENTER)
            _tag(et, "TEXT_TITLE")
            lsp_lines.append(f'(dl-circle "CENTERLINE" {px:.2f} {py:.2f} {rb:.2f})')
            lsp_lines.append(f'(dl-text "TEXT_TITLE" {(px - 0.35 * len(lbl) * 2.1 * txt_mult):.2f} {(py - 1.0 * txt_mult):.2f} {(2.1 * txt_mult):.2f} 0.0 "{lsp_esc(lbl)}")')
        elif k == "sec_cut":
            p1, p2 = (tx(op["x1"]), ty(op["y1"])), (tx(op["x2"]), ty(op["y2"]))
            msp.add_lwpolyline([p1, p2], close=False, dxfattribs={"layer": "CENTERLINE"})
            lsp_lines.append(f'(dl-bpoly "CENTERLINE" (list (list {p1[0]:.2f} {p1[1]:.2f} 0.0) (list {p2[0]:.2f} {p2[1]:.2f} 0.0)) 0)')
            dx, dy = float(op["dx"]), float(op["dy"])
            dl = max(1e-6, math.hypot(dx, dy))
            ux, uy = dx / dl, dy / dl
            leg = 4.2 * txt_mult
            arr = 2.0 * txt_mult
            lbl = dxf_clean_txt(op["label"])
            for pt in (p1, p2):
                tip = (pt[0] + ux * leg, pt[1] + uy * leg)
                msp.add_lwpolyline([pt, tip], close=False, dxfattribs={"layer": "TEXT_TITLE"})
                lsp_lines.append(f'(dl-bpoly "TEXT_TITLE" (list (list {pt[0]:.2f} {pt[1]:.2f} 0.0) (list {tip[0]:.2f} {tip[1]:.2f} 0.0)) 0)')
                _draw_filled_arrow(tip[0], tip[1], -ux, -uy, arr, "TEXT_TITLE")
                msp.add_text(lbl, dxfattribs={"layer": "TEXT_TITLE", "height": 2.2 * txt_mult}).set_placement(
                    (tip[0] + ux * 1.8 * txt_mult, tip[1] + uy * 1.8 * txt_mult), align=TextEntityAlignment.MIDDLE_CENTER
                )
        elif k == "text":
            px, py = tx(op["x"]), ty(op["y"])
            th = float(op["paper_h"]) * txt_mult
            ct = dxf_clean_txt(op["txt"])
            et = msp.add_text(ct, dxfattribs={"layer": lay, "height": th, "rotation": float(op["rot"])}).set_placement((px, py), align=_align_enum(op["align"]))
            _tag(et, lay)
            lsp_lines.append(f'(dl-text "{lay}" {px:.2f} {py:.2f} {th:.2f} {float(op["rot"]):.1f} "{lsp_esc(ct)}")')
        elif k == "dim_h":
            x1, x2, yd, yr = tx(op["x1"]), tx(op["x2"]), ty(op["y_dim"]), ty(op["y_ref"])
            val_mm = int(round(abs(op["x2"] - op["x1"])))
            live_txt = _make_live_dim_text(op["ov"], val_mm)
            if abs(x2 - x1) > 0.5:
                dim = msp.add_linear_dim(
                    base=(0.5 * (x1 + x2), yd), p1=(x1, yr), p2=(x2, yr),
                    angle=0, dimstyle=ds_name, text=live_txt, dxfattribs={"layer": "DIMENSIONS"},
                )
                dim.render()
                _tag(dim.dimension, "DIMENSIONS")
                lsp_lines.append(f'(dl-dim-h {x1:.2f} {yr:.2f} {x2:.2f} {yr:.2f} {yd:.2f} "{lsp_esc(live_txt)}")')
        elif k == "dim_v":
            xd, y1, y2, xr = tx(op["x_dim"]), ty(op["y1"]), ty(op["y2"]), tx(op["x_ref"])
            val_mm = int(round(abs(op["y2"] - op["y1"])))
            live_txt = _make_live_dim_text(op["ov"], val_mm)
            if abs(y2 - y1) > 0.5:
                dim = msp.add_linear_dim(
                    base=(xd, 0.5 * (y1 + y2)), p1=(xr, y1), p2=(xr, y2),
                    angle=90, dimstyle=ds_name, text=live_txt, dxfattribs={"layer": "DIMENSIONS"},
                )
                dim.render()
                _tag(dim.dimension, "DIMENSIONS")
                lsp_lines.append(f'(dl-dim-v {xr:.2f} {y1:.2f} {xr:.2f} {y2:.2f} {xd:.2f} "{lsp_esc(live_txt)}")')
        elif k == "range_h":
            x1, x2, y, rx, by = tx(op["x1"]), tx(op["x2"]), ty(op["y"]), tx(op["rep_x"]), ty(op["by"])
            tick = 1.6 * txt_mult
            arr = 1.8 * txt_mult
            msp.add_lwpolyline([(x1, y), (x2, y)], close=False, dxfattribs={"layer": "RANGE_ARROW"})
            msp.add_lwpolyline([(x1, y - tick), (x1, y + tick)], close=False, dxfattribs={"layer": "RANGE_ARROW"})
            msp.add_lwpolyline([(x2, y - tick), (x2, y + tick)], close=False, dxfattribs={"layer": "RANGE_ARROW"})
            _draw_filled_arrow(x1, y, 1.0, 0.0, arr, "RANGE_ARROW")
            _draw_filled_arrow(x2, y, -1.0, 0.0, arr, "RANGE_ARROW")
            rd = 0.65 * txt_mult
            msp.add_lwpolyline([(rx - rd * 0.5, y, rd, rd, 1.0), (rx + rd * 0.5, y, rd, rd, 1.0)], format="xyseb", close=True, dxfattribs={"layer": "RANGE_ARROW"})
            rb, mk_th = _bubble_radius_and_font(mark, txt_mult)
            if abs(by - y) > rb:
                dir_y = 1.0 if by > y else -1.0
                el = msp.add_leader([(rx, y + dir_y * rd), (rx, by - dir_y * rb)], dimstyle=ds_name, override={"dimasz": 1.25 * txt_mult}, dxfattribs={"layer": "BAR_MARK"})
                _tag(el, "BAR_MARK", mark)
                eb = msp.add_circle((rx, by), rb, dxfattribs={"layer": "BAR_MARK"})
                _tag(eb, "BAR_MARK", mark)
                msp.add_text(dxf_clean_txt(mark), dxfattribs={"layer": "BAR_MARK", "height": mk_th}).set_placement((rx, by), align=TextEntityAlignment.MIDDLE_CENTER)
                side_rh = op.get("side", "R")
                al_rh = TextEntityAlignment.MIDDLE_RIGHT if side_rh == "L" else TextEntityAlignment.MIDDLE_LEFT
                lx_rh = (rx - rb - 1.3 * txt_mult) if side_rh == "L" else (rx + rb + 1.3 * txt_mult)
                msp.add_text(dxf_clean_txt(op["label"]), dxfattribs={"layer": "BAR_MARK", "height": 1.85 * txt_mult}).set_placement((lx_rh, by), align=al_rh)
                rim_y = by - dir_y * rb
                lsp_lines.append(f'(dl-range-h {x1:.2f} {x2:.2f} {y:.2f} {tick:.2f} {rx:.2f} {by:.2f} {rim_y:.2f} {rb:.2f} "{lsp_esc(mark)}" "{lsp_esc(op["label"])}")')
            else:
                lsp_lines.append(f'(dl-bpoly "RANGE_ARROW" (list (list {x1:.2f} {y:.2f} 0.0) (list {x2:.2f} {y2 if "y2" in op else y:.2f} 0.0)) 0)')
        elif k == "range_v":
            x, y1, y2, ry, bx = tx(op["x"]), ty(op["y1"]), ty(op["y2"]), ty(op["rep_y"]), tx(op["bx"])
            tick = 1.6 * txt_mult
            arr = 1.8 * txt_mult
            msp.add_lwpolyline([(x, y1), (x, y2)], close=False, dxfattribs={"layer": "RANGE_ARROW"})
            msp.add_lwpolyline([(x - tick, y1), (x + tick, y1)], close=False, dxfattribs={"layer": "RANGE_ARROW"})
            msp.add_lwpolyline([(x - tick, y2), (x + tick, y2)], close=False, dxfattribs={"layer": "RANGE_ARROW"})
            _draw_filled_arrow(x, y1, 0.0, 1.0, arr, "RANGE_ARROW")
            _draw_filled_arrow(x, y2, 0.0, -1.0, arr, "RANGE_ARROW")
            rd = 0.65 * txt_mult
            msp.add_lwpolyline([(x - rd * 0.5, ry, rd, rd, 1.0), (x + rd * 0.5, ry, rd, rd, 1.0)], format="xyseb", close=True, dxfattribs={"layer": "RANGE_ARROW"})
            rb, mk_th = _bubble_radius_and_font(mark, txt_mult)
            if abs(bx - x) > rb:
                dir_x = 1.0 if bx > x else -1.0
                rim_x = bx - dir_x * rb
                el = msp.add_leader([(x + dir_x * rd, ry), (rim_x, ry)], dimstyle=ds_name, override={"dimasz": 1.25 * txt_mult}, dxfattribs={"layer": "BAR_MARK"})
                _tag(el, "BAR_MARK", mark)
                eb = msp.add_circle((bx, ry), rb, dxfattribs={"layer": "BAR_MARK"})
                _tag(eb, "BAR_MARK", mark)
                msp.add_text(dxf_clean_txt(mark), dxfattribs={"layer": "BAR_MARK", "height": mk_th}).set_placement((bx, ry), align=TextEntityAlignment.MIDDLE_CENTER)
                al = TextEntityAlignment.MIDDLE_LEFT if dir_x > 0 else TextEntityAlignment.MIDDLE_RIGHT
                lbl_x = bx + dir_x * (rb + 1.3 * txt_mult)
                msp.add_text(dxf_clean_txt(op["label"]), dxfattribs={"layer": "BAR_MARK", "height": 1.85 * txt_mult}).set_placement((lbl_x, ry), align=al)
                lsp_lx = lbl_x if dir_x > 0 else (lbl_x - len(dxf_clean_txt(op["label"])) * 1.45 * txt_mult)
                lsp_lines.append(f'(dl-range-v {x:.2f} {y1:.2f} {y2:.2f} {tick:.2f} {ry:.2f} {bx:.2f} {rim_x:.2f} {rb:.2f} {lsp_lx:.2f} "{lsp_esc(mark)}" "{lsp_esc(op["label"])}")')
            else:
                lsp_lines.append(f'(dl-bpoly "RANGE_ARROW" (list (list {x:.2f} {y1:.2f} 0.0) (list {x:.2f} {y2:.2f} 0.0)) 0)')
        elif k == "callout":
            px, py, bx, by = tx(op["tx"]), ty(op["ty"]), tx(op["bx"]), ty(op["by"])
            rb, mk_th = _bubble_radius_and_font(mark, txt_mult)
            side = op.get("side", "R")
            rim_x = bx - rb if side == "R" else bx + rb
            el = msp.add_leader([(px, py), (rim_x, by)], dimstyle=ds_name, override={"dimasz": 1.35 * txt_mult}, dxfattribs={"layer": "BAR_MARK"})
            _tag(el, "BAR_MARK", mark)
            eb = msp.add_circle((bx, by), rb, dxfattribs={"layer": "BAR_MARK"})
            _tag(eb, "BAR_MARK", mark)
            msp.add_text(dxf_clean_txt(mark), dxfattribs={"layer": "BAR_MARK", "height": mk_th}).set_placement((bx, by), align=TextEntityAlignment.MIDDLE_CENTER)
            lbl_x = (bx + rb + 1.3 * txt_mult) if side == "R" else (bx - rb - 1.3 * txt_mult)
            al = TextEntityAlignment.MIDDLE_LEFT if side == "R" else TextEntityAlignment.MIDDLE_RIGHT
            msp.add_text(dxf_clean_txt(op["label"]), dxfattribs={"layer": "BAR_MARK", "height": 1.85 * txt_mult}).set_placement((lbl_x, by), align=al)
            lsp_lx = lbl_x if side == "R" else (lbl_x - len(dxf_clean_txt(op["label"])) * 1.45 * txt_mult)
            lsp_lines.append(f'(dl-callout {px:.2f} {py:.2f} {bx:.2f} {by:.2f} {rim_x:.2f} {rb:.2f} {lsp_lx:.2f} "{lsp_esc(mark)}" "{lsp_esc(op["label"])}")')
        elif k == "plain_leader":
            px, py, bx, by = tx(op["tx"]), ty(op["ty"]), tx(op["bx"]), ty(op["by"])
            side = op.get("side", "R")
            dx_l = 4.0 * txt_mult if side == "R" else -4.0 * txt_mult
            el = msp.add_leader([(px, py), (bx, by), (bx + dx_l, by)], dimstyle=ds_name, override={"dimasz": 1.55 * txt_mult}, dxfattribs={"layer": lay})
            _tag(el, lay)
            al = TextEntityAlignment.MIDDLE_LEFT if side == "R" else TextEntityAlignment.MIDDLE_RIGHT
            th = float(op.get("paper_h", 1.9)) * txt_mult
            lines_l = str(op["label"]).split("\n")
            lsp_lines.append(f'(dl-leader "{lay}" {px:.2f} {py:.2f} {bx:.2f} {by:.2f})')
            lsp_lines.append(f'(dl-bpoly "{lay}" (list (list {bx:.2f} {by:.2f} 0.0) (list {(bx + dx_l):.2f} {by:.2f} 0.0)) 0)')
            for li, ln_t in enumerate(lines_l):
                yt = by + (0.5 * (len(lines_l) - 1) - li) * (th * 1.45)
                tx_l = bx + dx_l + (1.2 * txt_mult if side == "R" else -1.2 * txt_mult)
                msp.add_text(dxf_clean_txt(ln_t), dxfattribs={"layer": lay, "height": th}).set_placement((tx_l, yt), align=al)
                lsp_tx = tx_l if side == "R" else (tx_l - len(dxf_clean_txt(ln_t)) * 0.78 * th)
                lsp_lines.append(f'(dl-text "{lay}" {lsp_tx:.2f} {(yt - 0.4 * th):.2f} {th:.2f} 0.0 "{lsp_esc(ln_t)}")')
        elif k == "rl_tick":
            px, py = tx(op["x"]), ty(op["y"])
            s = 1.8 * txt_mult
            dir_s = -1.0 if op.get("side", "L") == "L" else 1.0
            msp.add_lwpolyline([(px, py), (px - s, py + s * 1.3), (px + s, py + s * 1.3)], close=True, dxfattribs={"layer": "WATER_LEVEL"})
            msp.add_lwpolyline([(px, py), (px + dir_s * 14.0 * txt_mult, py)], close=False, dxfattribs={"layer": "WATER_LEVEL"})
            al = TextEntityAlignment.BOTTOM_RIGHT if dir_s < 0 else TextEntityAlignment.BOTTOM_LEFT
            rl_str = dxf_clean_txt(f"{op['label']} {op['rl']}")
            msp.add_text(rl_str, dxfattribs={"layer": "TEXT_NOTE", "height": 1.8 * txt_mult}).set_placement((px + dir_s * 2.0 * txt_mult, py + 0.8 * txt_mult), align=al)
            lsp_lines.append(f'(dl-bpoly "WATER_LEVEL" (list (list {px:.2f} {py:.2f} 0.0) (list {(px + dir_s * 14.0 * txt_mult):.2f} {py:.2f} 0.0)) 0)')

    # View Title + Exact 1.05x Underline as LWPOLYLINE (K-281/K-286) + Automatic View Scale in Subtitle!
    vw_p = (bx1 - bx0) * sc
    title_x = ox_paper + 0.5 * vw_p
    title_y = oy_paper - 8.0 * txt_mult
    th = 3.0 * txt_mult
    clean_title = dxf_clean_txt(view.title)
    msp.add_text(clean_title, dxfattribs={"layer": "TEXT_TITLE", "height": th}).set_placement((title_x, title_y), align=TextEntityAlignment.MIDDLE_CENTER)
    w_est = len(clean_title) * th * 0.84
    msp.add_lwpolyline([(title_x - 0.5 * w_est, title_y - th * 0.85), (title_x + 0.5 * w_est, title_y - th * 0.85)], close=False, dxfattribs={"layer": "TEXT_TITLE"})
    raw_sub = dxf_clean_txt(view.subtitle).strip()
    sc_lbl = f"SCALE 1:{int(round(scale_denom))}"
    if not raw_sub:
        sub_txt = sc_lbl
    elif "SCALE" not in raw_sub.upper():
        sub_txt = f"{raw_sub} | {sc_lbl}"
    else:
        sub_txt = raw_sub
    msp.add_text(sub_txt, dxfattribs={"layer": "TEXT_NOTE", "height": 1.95 * txt_mult}).set_placement((title_x, title_y - th * 1.65), align=TextEntityAlignment.MIDDLE_CENTER)
    lsp_lines.append(f'(dl-text "TEXT_TITLE" {(title_x - 0.36 * len(clean_title) * th):.2f} {(title_y - 0.4 * th):.2f} {th:.2f} 0.0 "{lsp_esc(clean_title)}")')
    lsp_lines.append(f'(dl-bpoly "TEXT_TITLE" (list (list {(title_x - 0.5 * w_est):.2f} {(title_y - th * 0.85):.2f} 0.0) (list {(title_x + 0.5 * w_est):.2f} {(title_y - th * 0.85):.2f} 0.0)) 0)')
    lsp_lines.append(f'(dl-text "TEXT_NOTE" {(title_x - 0.36 * len(sub_txt) * 1.95 * txt_mult):.2f} {(title_y - th * 1.85):.2f} {(1.95 * txt_mult):.2f} 0.0 "{lsp_esc(sub_txt)}")')

    return {
        "view_id": view.view_id,
        "title": view.title,
        "component_id": view.component_id,
        "scale_denom": float(scale_denom),
        "paper_bbox": [round(ox_paper, 2), round(oy_paper, 2), round(ox_paper + vw_p, 2), round(oy_paper + (by1 - by0) * sc, 2)],
        "called_marks": sorted(view.called_marks),
        "bubble_handles": bubble_handles,
        "entity_counts": {ly: len(hs) for ly, hs in handles_by_layer.items()},
    }


def lsp_header(cmd_name: str, *, scale_denom: float = 1.0, is_model_1to1: bool = False) -> list[str]:
    """OSNAP-safe AutoLISP header with dual-contrast layers, 100% LWPOLYLINE/DIMLINEAR/LEADER helpers."""
    dsc = float(scale_denom) if is_model_1to1 else 1.0
    dlf = 1.0 if is_model_1to1 else float(scale_denom)
    ltsc = max(1.0, dsc * 0.65)
    lines = [
        f"; AutoCAD R2018 AutoLISP Script generated by bridge-gfc-suite v2.3",
        f"; Command: {cmd_name}  (OSNAP-Safe, {'TRUE 1:1 mm Model Space' if is_model_1to1 else 'Paper-Scaled'}, DIMSCALE={dsc:.1f}, DIMLFAC={dlf:.1f}, LWDISPLAY=0)",
        f"(defun c:{cmd_name} ( / oldos oldcm)",
        '  (setq oldos (getvar "OSMODE") oldcm (getvar "CMDECHO"))',
        '  (setvar "CMDECHO" 0) (setvar "OSMODE" 0) (setvar "LWDISPLAY" 0)',
        f'  (setvar "DIMSCALE" {dsc:.2f}) (setvar "DIMLFAC" {dlf:.2f}) (setvar "DIMTMOVE" 2)',
        '  (setvar "DIMTXT" 2.0) (setvar "DIMASZ" 1.8) (setvar "DIMTSZ" 0.0) (setvar "DIMTAD" 1)',
        '  (setvar "DIMTIH" 0) (setvar "DIMTOH" 0) (setvar "DIMDEC" 0) (setvar "DIMEXE" 1.2) (setvar "DIMEXO" 1.4)',
        '  (setvar "DIMCLRD" 150) (setvar "DIMCLRE" 150) (setvar "DIMCLRT" 150)',
        f'  (setvar "LTSCALE" {ltsc:.2f})',
    ]
    for lname, (aci, _lt, _lw, _desc) in LAYERS.items():
        lines.append(f'  (if (not (tblsearch "LAYER" "{lname}")) (command "_.-LAYER" "_N" "{lname}" "_C" "{aci}" "{lname}" ""))')
    lines.extend([
        '  (defun dl-circle (ly cx cy r) (entmake (list \'(0 . "CIRCLE") (cons 8 ly) (list 10 cx cy 0.0) (cons 40 r))))',
        '  (defun dl-dot (ly cx cy r) (entmake (list \'(0 . "CIRCLE") (cons 8 ly) (list 10 cx cy 0.0) (cons 40 r))))',
        '  (defun dl-text (ly x y h rot s) (entmake (list \'(0 . "TEXT") (cons 8 ly) (list 10 x y 0.0) (cons 40 h) (cons 50 (* rot (/ pi 180.0))) (cons 1 s))))',
        '  (defun dl-bpoly (ly pts cl / lst)',
        '    (setq lst (list \'(0 . "LWPOLYLINE") \'(100 . "AcDbEntity") (cons 8 ly) \'(100 . "AcDbPolyline") (cons 90 (length pts)) (cons 70 cl)))',
        '    (foreach p pts (setq lst (append lst (list (list 10 (car p) (cadr p)) (cons 42 (caddr p))))))',
        '    (entmake lst))',
        '  (defun dl-line (ly x1 y1 x2 y2) (dl-bpoly ly (list (list x1 y1 0.0) (list x2 y2 0.0)) 0))',
        '  (defun dl-dim-h (x1 y1 x2 y2 yd txt) (setvar "CLAYER" "DIMENSIONS") (command "_.DIMLINEAR" (list x1 y1) (list x2 y2) "_T" txt (list (* 0.5 (+ x1 x2)) yd)))',
        '  (defun dl-dim-v (x1 y1 x2 y2 xd txt) (setvar "CLAYER" "DIMENSIONS") (command "_.DIMLINEAR" (list x1 y1) (list x2 y2) "_T" txt (list xd (* 0.5 (+ y1 y2)))))',
        '  (defun dl-leader (ly x1 y1 x2 y2) (setvar "CLAYER" ly) (command "_.LEADER" (list x1 y1) (list x2 y2) "" "" "_N"))',
        '  (defun dl-callout (tx ty bx by rx rb lx mk lbl) (dl-leader "BAR_MARK" tx ty rx by) (dl-circle "BAR_MARK" bx by rb) (dl-text "BAR_MARK" (- bx (* 0.55 rb)) (- by (* 0.35 rb)) (* 0.65 rb) 0.0 mk) (dl-text "BAR_MARK" lx (- by (* 0.35 rb)) (* 0.68 rb) 0.0 lbl))',
        '  (defun dl-range-h (x1 x2 y tk rx by rmy rb mk lbl) (dl-bpoly "RANGE_ARROW" (list (list x1 y 0.0) (list x2 y 0.0)) 0) (dl-bpoly "RANGE_ARROW" (list (list x1 (- y tk) 0.0) (list x1 (+ y tk) 0.0)) 0) (dl-bpoly "RANGE_ARROW" (list (list x2 (- y tk) 0.0) (list x2 (+ y tk) 0.0)) 0) (dl-dot "RANGE_ARROW" rx y (* 0.25 rb)) (dl-leader "BAR_MARK" rx y rx rmy) (dl-circle "BAR_MARK" rx by rb) (dl-text "BAR_MARK" (- rx (* 0.55 rb)) (- by (* 0.35 rb)) (* 0.65 rb) 0.0 mk) (dl-text "BAR_MARK" (+ rx rb 1.3) (- by (* 0.35 rb)) (* 0.68 rb) 0.0 lbl))',
        '  (defun dl-range-v (x y1 y2 tk ry bx rmx rb lx mk lbl) (dl-bpoly "RANGE_ARROW" (list (list x y1 0.0) (list x y2 0.0)) 0) (dl-bpoly "RANGE_ARROW" (list (list (- x tk) y1 0.0) (list (+ x tk) y1 0.0)) 0) (dl-bpoly "RANGE_ARROW" (list (list (- x tk) y2 0.0) (list (+ x tk) y2 0.0)) 0) (dl-dot "RANGE_ARROW" x ry (* 0.25 rb)) (dl-leader "BAR_MARK" x ry rmx ry) (dl-circle "BAR_MARK" bx ry rb) (dl-text "BAR_MARK" (- bx (* 0.55 rb)) (- ry (* 0.35 rb)) (* 0.65 rb) 0.0 mk) (dl-text "BAR_MARK" lx (- ry (* 0.35 rb)) (* 0.68 rb) 0.0 lbl))',
    ])
    return lines


def lsp_footer(cmd_name: str) -> list[str]:
    return [
        '  (command "_.ZOOM" "_E")',
        '  (setvar "OSMODE" oldos) (setvar "CMDECHO" oldcm)',
        f'  (princ "\\n[bridge-gfc-suite v2.3] {cmd_name} generated cleanly.") (princ))',
        f'(c:{cmd_name})',
    ]


def render_dxf_dark_and_white(
    dxf_path: Path,
    dark_png: Path,
    white_png: Path,
    white_pdf: Path | None = None,
    dpi: int = 200,
) -> dict[str, Any]:
    """Render DXF at razor-sharp high-res in BOTH AutoCAD Dark (#181f27) AND White Paper (K-286/K-292)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.colors as mcolors
    import matplotlib.pyplot as plt
    from ezdxf.addons.drawing import Frontend, RenderContext
    from ezdxf.addons.drawing.config import BackgroundPolicy, ColorPolicy, Configuration
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend

    doc = ezdxf.readfile(str(dxf_path))
    aud = doc.audit()
    msp = doc.modelspace()

    def _plot(out_p: Path, dark: bool) -> None:
        fig = plt.figure(figsize=(16.54, 11.69), dpi=dpi)
        ax = fig.add_axes([0, 0, 1, 1])
        ctx = RenderContext(doc)
        cfg = Configuration(
            background_policy=BackgroundPolicy.CUSTOM if dark else BackgroundPolicy.WHITE,
            custom_bg_color="#181f27" if dark else "#ffffff",
            color_policy=ColorPolicy.COLOR,
            min_lineweight=0.40,
            lineweight_scaling=1.0,
        )
        out = MatplotlibBackend(ax)
        Frontend(ctx, out, config=cfg).draw_layout(msp, finalize=True)

        if dark:
            # Ensure ALL ACI 7 dark/black strokes AND SHX PathPatch glyphs render bright white on #181f27!
            def _ctb_dark(r: float, g: float, b: float) -> tuple[float, float, float, float]:
                if abs(r - g) < 0.06 and abs(g - b) < 0.06 and r < 0.65:
                    return (0.94, 0.96, 0.99, 1.0)
                return (r, g, b, 1.0)

            for col in ax.collections:
                ec = col.get_edgecolor()
                if len(ec):
                    for idx_c in range(len(ec)):
                        ec[idx_c] = _ctb_dark(float(ec[idx_c][0]), float(ec[idx_c][1]), float(ec[idx_c][2]))
                    col.set_edgecolor(ec)
                fc = col.get_facecolor()
                if len(fc):
                    for idx_c in range(len(fc)):
                        if float(fc[idx_c][3]) > 0.05:
                            fc[idx_c] = _ctb_dark(float(fc[idx_c][0]), float(fc[idx_c][1]), float(fc[idx_c][2]))
                    col.set_facecolor(fc)
            for ln in ax.lines:
                r, g, b = mcolors.to_rgb(ln.get_color())
                nr, ng, nb, _ = _ctb_dark(r, g, b)
                ln.set_color((nr, ng, nb))
            for pat in ax.patches:
                ec = pat.get_edgecolor()
                if ec is not None and len(ec) >= 3 and (len(ec) < 4 or ec[3] > 0.05):
                    pat.set_edgecolor(_ctb_dark(float(ec[0]), float(ec[1]), float(ec[2])))
                fc = pat.get_facecolor()
                if fc is not None and len(fc) >= 3 and (len(fc) < 4 or fc[3] > 0.05):
                    pat.set_facecolor(_ctb_dark(float(fc[0]), float(fc[1]), float(fc[2])))
        else:
            # K-285/K-292 High-Contrast White-Plot CTB: crisp ink-black strokes & NEVER bloat SHX text patches!
            def _ctb_white(r: float, g: float, b: float) -> tuple[float, float, float, float]:
                if abs(r - g) < 0.06 and abs(g - b) < 0.06:
                    if r > 0.72:
                        return (0.05, 0.05, 0.05, 1.0)
                    if r > 0.35:
                        return (0.14, 0.14, 0.14, 1.0)
                    return (0.04, 0.04, 0.04, 1.0)
                if r < 0.22 and 0.38 < g < 0.70 and b > 0.80:  # ACI 150 sky blue -> crisp royal navy
                    return (0.0, 0.24, 0.58, 1.0)
                if r < 0.25 and g > 0.70 and b > 0.70:  # neon cyan -> dark slate teal
                    return (0.0, 0.36, 0.45, 1.0)
                if r < 0.25 and g > 0.70 and b < 0.30:  # neon lime green -> deep forest green
                    return (0.0, 0.42, 0.12, 1.0)
                if r > 0.70 and g > 0.70 and b < 0.30:  # bright yellow -> dark amber
                    return (0.55, 0.35, 0.0, 1.0)
                return (r, g, b, 1.0)

            for col in ax.collections:
                ec = col.get_edgecolor()
                if len(ec):
                    for idx_c in range(len(ec)):
                        ec[idx_c] = _ctb_white(float(ec[idx_c][0]), float(ec[idx_c][1]), float(ec[idx_c][2]))
                    col.set_edgecolor(ec)
                fc = col.get_facecolor()
                has_fill = False
                if len(fc):
                    for idx_c in range(len(fc)):
                        if float(fc[idx_c][3]) > 0.05:
                            has_fill = True
                            fc[idx_c] = _ctb_white(float(fc[idx_c][0]), float(fc[idx_c][1]), float(fc[idx_c][2]))
                    col.set_facecolor(fc)
                lws = col.get_linewidths()
                if len(lws) and not has_fill:
                    col.set_linewidths([max(0.55, float(w)) for w in lws])
            for ln in ax.lines:
                r, g, b = mcolors.to_rgb(ln.get_color())
                nr, ng, nb, _ = _ctb_white(r, g, b)
                ln.set_color((nr, ng, nb))
                ln.set_linewidth(max(0.55, float(ln.get_linewidth())))
            for pat in ax.patches:
                fc = pat.get_facecolor()
                is_filled = fc is not None and len(fc) >= 3 and (len(fc) < 4 or fc[3] > 0.05)
                if is_filled:
                    pat.set_facecolor(_ctb_white(float(fc[0]), float(fc[1]), float(fc[2])))
                    # Do NOT inflate stroke width on filled SHX text PathPatches (prevents digit smudging!)
                    ec = pat.get_edgecolor()
                    if ec is not None and len(ec) >= 3 and (len(ec) < 4 or ec[3] > 0.05):
                        pat.set_edgecolor(_ctb_white(float(ec[0]), float(ec[1]), float(ec[2])))
                    pat.set_linewidth(min(0.18, float(pat.get_linewidth() or 0.12)))
                else:
                    ec = pat.get_edgecolor()
                    if ec is not None and len(ec) >= 3 and (len(ec) < 4 or ec[3] > 0.05):
                        pat.set_edgecolor(_ctb_white(float(ec[0]), float(ec[1]), float(ec[2])))
                        pat.set_linewidth(max(0.50, float(pat.get_linewidth())))

        fig.set_size_inches(16.54, 11.69)
        ax.set_position([0, 0, 1, 1])
        fig.savefig(str(out_p), dpi=dpi, facecolor="#181f27" if dark else "#ffffff")
        if (not dark) and white_pdf is not None:
            fig.savefig(str(white_pdf), facecolor="#ffffff")
        plt.close(fig)

    _plot(dark_png, True)
    _plot(white_png, False)
    return {
        "dxf_errors": len(aud.errors),
        "dxf_fixes": len(aud.fixes),
        "dark_png": str(dark_png),
        "white_png": str(white_png),
        "white_pdf": str(white_pdf) if white_pdf else "",
    }
