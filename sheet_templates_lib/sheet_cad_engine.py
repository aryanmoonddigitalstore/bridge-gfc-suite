# -*- coding: utf-8 -*-
"""Core Dual `.dxf` + `.lsp` Consultant Sheet CAD Engine (`sheet_cad_engine.py` v2.4).

Purpose-built for Standardized Complete Indian Highway / PWD / IRC Consultant Sheets (`K-293`):
- True `1:1 mm` Modelspace at primary sheet scale (`base_scale`), plus multi-scale detail viewports with exact native AutoCAD `DIMLFAC = view_scale / base_scale` so EVERY dimension is a 100% live associative `<>` `DIMENSION` entity!
- Synchronous emission of BOTH AutoCAD R2010 `.dxf` AND native AutoLISP `.lsp` (`LWPOLYLINE`, `_.DIMLINEAR`, `_.LEADER`, `CIRCLE`, `ARC`, `HATCH` — ZERO loose `LINE` entities!).
- Authentic NHAI/PWD Monochrome Jet-Black Lineweight Hierarchy on White-Plot PDF/PNG (`350 DPI`) + AutoCAD Dark-Canvas PNG + `.ai_guide.json` for `hd_view_8x_subcrop_auditor.py`.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Iterable

import ezdxf
from ezdxf import units

# ISO Paper Sizes (mm)
PAPER_MM: dict[str, tuple[float, float]] = {
    "A1": (841.0, 594.0),
    "A3": (420.0, 297.0),
}

# Consultant Layer Table: (ACI color for dark AutoCAD canvas, lineweight 1/100 mm, linetype, white-plot point width)
CONSULTANT_LAYERS: dict[str, tuple[int, int, str, float]] = {
    "TITLE_BORDER": (7, 35, "CONTINUOUS", 1.35),
    "TITLE_GRID":   (7, 18, "CONTINUOUS", 0.58),
    "CONC_CUT":     (7, 35, "CONTINUOUS", 1.35),
    "CONC_EDGE":    (7, 25, "CONTINUOUS", 0.95),
    "CONC_FINE":    (7, 15, "CONTINUOUS", 0.50),
    "CONC_HIDDEN":  (8, 13, "DASHED",     0.44),
    "BEARING_STEEL":(1, 20, "CONTINUOUS", 0.68),
    "STEEL_PLATE":  (140, 30, "CONTINUOUS", 1.08),
    "REBAR_MAIN":   (1, 30, "CONTINUOUS", 1.08),
    "REBAR_DASH":   (30, 25, "DASHED",    0.90),
    "REBAR_STIR":   (5, 20, "CONTINUOUS", 0.74),
    "REBAR_RANGE":  (3, 13, "CONTINUOUS", 0.40),
    "PT_CABLE":     (6, 35, "CONTINUOUS", 1.08),
    "HATCH_FINE":   (8, 9,  "CONTINUOUS", 0.34),
    "CENTER_AXIS":  (4, 13, "CENTER",     0.38),
    "DIM_ANNO":     (150, 13, "CONTINUOUS", 0.42),
    "TEXT_BOLD":    (7, 25, "CONTINUOUS", 0.90),
    "TEXT_STD":     (7, 18, "CONTINUOUS", 0.62),
    "ANNO_FILL":    (7, 18, "CONTINUOUS", 0.48),
}


def _ensure_linetypes(doc: ezdxf.document.Drawing) -> None:
    if "DASHED" not in doc.linetypes:
        doc.linetypes.add("DASHED", pattern=[6.0, 3.6, -2.4])
    if "CENTER" not in doc.linetypes:
        doc.linetypes.add("CENTER", pattern=[14.0, 8.0, -2.0, 2.0, -2.0])


def _point_in_poly(px: float, py: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / ((yj - yi) or 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def _clip_segment_to_poly(
    p1: tuple[float, float],
    p2: tuple[float, float],
    poly: list[tuple[float, float]],
) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    """Clips line segment p1->p2 against a simple polygon (convex or non-convex) by parameter t intersections."""
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    ts: list[float] = [0.0, 1.0]
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        ex, ey = bx - ax, by - ay
        denom = dx * ey - dy * ex
        if abs(denom) < 1e-10:
            continue
        t = ((ax - x1) * ey - (ay - y1) * ex) / denom
        u = ((ax - x1) * dy - (ay - y1) * dx) / denom
        if -1e-7 <= t <= 1.0 + 1e-7 and -1e-7 <= u <= 1.0 + 1e-7:
            ts.append(max(0.0, min(1.0, t)))
    ts = sorted(set(round(v, 7) for v in ts))
    out: list[tuple[tuple[float, float], tuple[float, float]]] = []
    for k in range(len(ts) - 1):
        ta, tb = ts[k], ts[k + 1]
        if tb - ta < 1e-5:
            continue
        tm = 0.5 * (ta + tb)
        mx, my = x1 + tm * dx, y1 + tm * dy
        if _point_in_poly(mx, my, poly):
            out.append(((x1 + ta * dx, y1 + ta * dy), (x1 + tb * dx, y1 + tb * dy)))
    return out


class SheetViewport:
    """Coordinate & multi-scale live-dimension adapter for one view region on a standardized ConsultantSheet."""

    def __init__(
        self,
        sheet: "ConsultantSheet",
        view_id: str,
        origin_paper_mm: tuple[float, float],
        view_scale: float,
        crop_box_paper_mm: tuple[float, float, float, float] | None = None,
    ) -> None:
        self.sheet = sheet
        self.view_id = view_id
        self.view_scale = float(view_scale)
        # Factor from real structural mm -> Modelspace mm (1.0 when view_scale == sheet.base_scale!)
        self.factor = float(sheet.base_scale) / float(view_scale)
        self.ox = float(origin_paper_mm[0]) * float(sheet.base_scale)
        self.oy = float(origin_paper_mm[1]) * float(sheet.base_scale)
        self.dimstyle = sheet.ensure_dimstyle(self.view_scale)
        self.crop_box_paper_mm = crop_box_paper_mm
        self._min_x = 1e18
        self._min_y = 1e18
        self._max_x = -1e18
        self._max_y = -1e18

    def to_ms(self, x_mm: float, y_mm: float) -> tuple[float, float]:
        mx = self.ox + float(x_mm) * self.factor
        my = self.oy + float(y_mm) * self.factor
        self._touch_ms(mx, my)
        return mx, my

    def _touch_ms(self, mx: float, my: float, pad_paper: float = 1.5) -> None:
        pad = pad_paper * self.sheet.base_scale
        self._min_x = min(self._min_x, mx - pad)
        self._min_y = min(self._min_y, my - pad)
        self._max_x = max(self._max_x, mx + pad)
        self._max_y = max(self._max_y, my + pad)

    def p(self, mm_on_paper: float) -> float:
        """Converts desired plotted paper size (mm) into local view structural coordinates (mm)."""
        return float(mm_on_paper) * self.view_scale

    def bbox_paper_mm(self) -> tuple[float, float, float, float]:
        if self.crop_box_paper_mm is not None:
            return self.crop_box_paper_mm
        bs = self.sheet.base_scale
        if self._min_x > self._max_x:
            return (0.0, 0.0, 10.0, 10.0)
        return (
            max(10.0, self._min_x / bs),
            max(41.5, self._min_y / bs),
            min(self.sheet.pw_mm - 10.0, self._max_x / bs),
            min(self.sheet.ph_mm - 8.0, self._max_y / bs),
        )

    # ---- Geometric Primitives (100% LWPOLYLINE, ZERO loose LINEs!) ----
    def poly(self, pts: Iterable[tuple[float, float]], *, closed: bool = False, layer: str = "CONC_CUT") -> None:
        ms_pts = [self.to_ms(x, y) for x, y in pts]
        self.sheet.ms_poly(ms_pts, closed=closed, layer=layer)

    def seg(self, x1: float, y1: float, x2: float, y2: float, *, layer: str = "CONC_EDGE") -> None:
        self.poly([(x1, y1), (x2, y2)], closed=False, layer=layer)

    def rect(self, x: float, y: float, w: float, h: float, *, layer: str = "CONC_CUT") -> None:
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], closed=True, layer=layer)

    def circle(self, cx: float, cy: float, r: float, *, layer: str = "CONC_FINE") -> None:
        mx, my = self.to_ms(cx, cy)
        mr = abs(float(r)) * self.factor
        self._touch_ms(mx - mr, my - mr)
        self._touch_ms(mx + mr, my + mr)
        self.sheet.ms_circle(mx, my, mr, layer=layer)

    def arc_poly(self, cx: float, cy: float, r: float, a0_deg: float, a1_deg: float, *, n: int = 32, layer: str = "CONC_EDGE") -> None:
        pts = [
            (
                cx + r * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * i / max(1, n))),
                cy + r * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * i / max(1, n))),
            )
            for i in range(n + 1)
        ]
        self.poly(pts, closed=False, layer=layer)

    def filled_poly(self, pts: list[tuple[float, float]], *, layer: str = "ANNO_FILL") -> None:
        ms_pts = [self.to_ms(x, y) for x, y in pts]
        self.sheet.ms_filled_poly(ms_pts, layer=layer)

    def centerline(self, x1: float, y1: float, x2: float, y2: float) -> None:
        self.seg(x1, y1, x2, y2, layer="CENTER_AXIS")

    def zig_zag_break(self, x1: float, y1: float, x2: float, y2: float, *, amp_paper: float = 1.4, layer: str = "CONC_FINE") -> None:
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        if L < 1e-6:
            return
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        amp = self.p(amp_paper)
        zw = min(self.p(2.2), 0.22 * L)
        xm, ym = 0.5 * (x1 + x2), 0.5 * (y1 + y2)
        pts = [
            (x1, y1),
            (xm - zw * ux, ym - zw * uy),
            (xm - 0.35 * zw * ux + amp * nx, ym - 0.35 * zw * uy + amp * ny),
            (xm + 0.35 * zw * ux - amp * nx, ym + 0.35 * zw * uy - amp * ny),
            (xm + zw * ux, ym + zw * uy),
            (x2, y2),
        ]
        self.poly(pts, closed=False, layer=layer)

    # ---- Text & Titles ----
    def text(
        self,
        x: float,
        y: float,
        s: str,
        *,
        h_paper: float = 2.1,
        layer: str = "TEXT_STD",
        align: str = "ML",
        rot: float = 0.0,
        width_factor: float = 0.88,
    ) -> None:
        mx, my = self.to_ms(x, y)
        mh = float(h_paper) * self.sheet.base_scale
        est_w = len(str(s)) * mh * width_factor * 0.82
        if abs(rot) < 15.0:
            if "C" in align:
                self._touch_ms(mx - 0.52 * est_w, my - mh)
                self._touch_ms(mx + 0.52 * est_w, my + mh)
            elif "R" in align:
                self._touch_ms(mx - est_w, my - mh)
            else:
                self._touch_ms(mx + est_w, my + mh)
        else:
            self._touch_ms(mx - mh, my - 0.52 * est_w)
            self._touch_ms(mx + mh, my + 0.52 * est_w)
        self.sheet.ms_text(mx, my, str(s), mh, layer=layer, align=align, rot=rot, width_factor=width_factor)

    def view_title(
        self,
        cx: float,
        y_top: float,
        title: str,
        scale_label: str,
        *,
        extra_subtitle: str = "",
        title_h_paper: float = 4.0,
        sub_h_paper: float = 2.3,
    ) -> None:
        """Draws authentic NHAI/PWD centered bold title with exact-width single underline + (SCALE 1:XXX)."""
        self.text(cx, y_top, title, h_paper=title_h_paper, layer="TEXT_BOLD", align="BC", width_factor=0.90)
        ul_half = 0.5 * len(title) * self.p(title_h_paper) * 0.90 * 1.08
        y_ul = y_top - self.p(0.65)
        self.seg(cx - ul_half, y_ul, cx + ul_half, y_ul, layer="CONC_CUT")
        cur_y = y_ul - self.p(title_h_paper * 0.35 + 1.0)
        if extra_subtitle:
            self.text(cx, cur_y, extra_subtitle, h_paper=title_h_paper * 0.86, layer="TEXT_BOLD", align="TC", width_factor=0.90)
            ul2 = 0.5 * len(extra_subtitle) * self.p(title_h_paper * 0.86) * 0.90 * 1.08
            y_ul2 = cur_y - self.p(title_h_paper * 0.86 + 0.65)
            self.seg(cx - ul2, y_ul2, cx + ul2, y_ul2, layer="CONC_CUT")
            cur_y = y_ul2 - self.p(1.2)
        self.text(cx, cur_y, scale_label, h_paper=sub_h_paper, layer="TEXT_STD", align="TC", width_factor=0.88)

    # ---- Native Associative Dimensions & Leaders ----
    @staticmethod
    def _live_dim_token(suffix_or_fmt: str) -> str:
        s = (suffix_or_fmt or "").strip()
        if not s:
            return ""  # AutoCAD default live measurement!
        # Normalize \\X to clean space so ezdxf white-plot never concatenates `8400DECK` while keeping live `<>`!
        s_clean = s.replace("\\X", " ").replace("\n", " ").strip()
        if "<>" in s_clean:
            return s_clean
        return f"<> {s_clean}"

    def dim_h(
        self,
        x1: float,
        x2: float,
        y_dim: float,
        y_ext1: float,
        y_ext2: float | None = None,
        *,
        suffix: str = "",
        outboard_side: str = "",
        text_dy_paper: float = 0.0,
        vertical_text: bool = False,
    ) -> None:
        ye2 = y_ext1 if y_ext2 is None else y_ext2
        p1 = self.to_ms(x1, y_ext1)
        p2 = self.to_ms(x2, ye2)
        xm = 0.5 * (x1 + x2)
        b_pt = self.to_ms(xm, y_dim)
        loc_ms: tuple[float, float] | None = None
        ov: dict[str, Any] | None = None
        if outboard_side:
            sgn = -1.0 if outboard_side.upper().startswith("L") else 1.0
            est_chars = max(3, len(str(int(round(abs(x2 - x1))))) + (len(suffix) + 1 if suffix else 0))
            x_edge = min(x1, x2) if sgn < 0 else max(x1, x2)
            dx_p = sgn * (2.6 + 0.78 * est_chars)
            loc_ms = self.to_ms(x_edge + self.p(dx_p), y_dim + self.p(text_dy_paper))
            ov = {"dimtih": 1, "dimtoh": 1, "dimtad": 0, "dimtmove": 2}
            self._touch_ms(loc_ms[0] + sgn * 2.5 * self.sheet.base_scale, loc_ms[1])
        elif vertical_text:
            loc_ms = self.to_ms(xm, y_dim + self.p(text_dy_paper))
            ov = {"dimtmove": 2, "dimtrot": 90.0}
            self._touch_ms(b_pt[0], b_pt[1] + 4.0 * self.sheet.base_scale)
        elif abs(text_dy_paper) > 1e-6:
            loc_ms = self.to_ms(xm, y_dim + self.p(text_dy_paper))
            ov = {"dimtmove": 2}
            self._touch_ms(loc_ms[0], loc_ms[1] + 2.5 * self.sheet.base_scale)
        else:
            self._touch_ms(b_pt[0], b_pt[1] + 2.5 * self.sheet.base_scale)
        self.sheet.ms_dim_linear(
            p1, p2, b_pt, angle=0.0, dimstyle=self.dimstyle,
            text=self._live_dim_token(suffix), location=loc_ms, override=ov,
        )

    def dim_v(
        self,
        x_dim: float,
        y1: float,
        y2: float,
        x_ext1: float,
        x_ext2: float | None = None,
        *,
        suffix: str = "",
        short_outboard: bool | None = None,
        text_dy_paper: float = 0.0,
    ) -> None:
        xe2 = x_ext1 if x_ext2 is None else x_ext2
        p1 = self.to_ms(x_ext1, y1)
        p2 = self.to_ms(xe2, y2)
        ym = 0.5 * (y1 + y2)
        b_pt = self.to_ms(x_dim, ym)
        txt = self._live_dim_token(suffix)
        span_paper = abs(float(y2) - float(y1)) / max(1e-6, self.view_scale)
        use_outboard = (span_paper < 7.8 or bool(suffix and span_paper < 13.0)) if short_outboard is None else bool(short_outboard)
        loc_ms: tuple[float, float] | None = None
        ov: dict[str, Any] | None = None
        if use_outboard:
            sgn_out = 1.0 if float(x_dim) >= 0.5 * (float(x_ext1) + float(xe2)) else -1.0
            est_chars = max(3, len(str(int(round(abs(y2 - y1))))) + (len(suffix) + 1 if suffix else 0))
            dx_p = sgn_out * (2.3 + 0.85 * est_chars)
            loc_ms = self.to_ms(float(x_dim) + self.p(dx_p), ym + self.p(text_dy_paper))
            ov = {"dimtih": 1, "dimtoh": 1, "dimtad": 0, "dimtmove": 2}
            self._touch_ms(loc_ms[0] + sgn_out * 3.0 * self.sheet.base_scale, loc_ms[1])
        else:
            self._touch_ms(b_pt[0] - 2.5 * self.sheet.base_scale, b_pt[1])
        self.sheet.ms_dim_linear(
            p1,
            p2,
            b_pt,
            angle=90.0,
            dimstyle=self.dimstyle,
            text=txt,
            location=loc_ms,
            override=ov,
        )

    def leader(
        self,
        tip_x: float,
        tip_y: float,
        elbow_x: float,
        elbow_y: float,
        lines: str | list[str],
        *,
        side: str = "R",
        shoulder_paper: float = 4.2,
        h_paper: float = 2.05,
    ) -> None:
        sgn = -1.0 if side.upper().startswith("L") else 1.0
        sh_x = elbow_x + sgn * self.p(shoulder_paper)
        pts_ms = [self.to_ms(tip_x, tip_y), self.to_ms(elbow_x, elbow_y), self.to_ms(sh_x, elbow_y)]
        self.sheet.ms_leader(pts_ms, dimstyle=self.dimstyle, layer="DIM_ANNO")
        row_list = [lines] if isinstance(lines, str) else list(lines)
        tx = sh_x + sgn * self.p(1.1)
        al = "MR" if sgn < 0 else "ML"
        line_step = self.p(h_paper * 1.42)
        for idx, ln in enumerate(row_list):
            self.text(tx, elbow_y - idx * line_step, ln, h_paper=h_paper, layer="TEXT_STD", align=al)

    def axis_pointer(
        self,
        axis_x: float,
        y_arrow: float,
        label: str,
        *,
        side: str = "L",
        len_paper: float = 8.0,
        h_paper: float = 2.05,
        cl_symbol: bool = False,
    ) -> None:
        """Draws horizontal pointer arrow to a vertical centerline (e.g., `C/L OF EXP. JOINT` -> axis)."""
        sgn = -1.0 if side.upper().startswith("L") else 1.0
        tail_x = axis_x + sgn * self.p(len_paper)
        pts_ms = [self.to_ms(axis_x, y_arrow), self.to_ms(tail_x, y_arrow)]
        self.sheet.ms_leader(pts_ms, dimstyle=self.dimstyle, layer="DIM_ANNO")
        tx = tail_x + sgn * self.p(1.2)
        if cl_symbol:
            # Draw clean non-overlapping C/L monogram with generous gap before label text
            if sgn > 0:
                cx_cl = tx + self.p(1.2)
                self.text(cx_cl - self.p(0.35), y_arrow + self.p(0.28), "C", h_paper=h_paper * 0.95, layer="TEXT_STD", align="MC")
                self.text(cx_cl + self.p(0.45), y_arrow - self.p(0.28), "L", h_paper=h_paper * 0.95, layer="TEXT_STD", align="MC")
                self.text(tx + self.p(3.2), y_arrow, label, h_paper=h_paper, layer="TEXT_STD", align="ML")
            else:
                self.text(tx, y_arrow, f"C/L {label}", h_paper=h_paper, layer="TEXT_STD", align="MR")
        else:
            self.text(tx, y_arrow, label, h_paper=h_paper, layer="TEXT_STD", align="MR" if sgn < 0 else "ML")

    # ---- Authentic NHAI/PWD Bridge Drafting Symbols ----
    def oval_grid_bubble(self, cx: float, cy: float, label: str, *, rx_paper: float = 5.4, ry_paper: float = 3.5) -> None:
        rx = self.p(rx_paper)
        ry = self.p(ry_paper)
        pts = [(cx + rx * math.cos(2.0 * math.pi * i / 36), cy + ry * math.sin(2.0 * math.pi * i / 36)) for i in range(36)]
        self.poly(pts, closed=True, layer="CONC_FINE")
        self.text(cx, cy, label, h_paper=3.3, layer="TEXT_BOLD", align="MC", width_factor=0.92)

    def level_flag(
        self,
        x_datum_from: float | None,
        x_flag: float,
        y_lvl: float,
        line1: str,
        line2: str = "",
        *,
        h_paper: float = 2.35,
    ) -> None:
        """Authentic NHAI solid-black inverted level triangle (`▼`) with crisp horizontal seat line."""
        tw = self.p(3.2)
        th = self.p(2.5)
        if x_datum_from is not None:
            self.seg(x_datum_from, y_lvl, x_flag + self.p(6.5), y_lvl, layer="DIM_ANNO")
        else:
            self.seg(x_flag - self.p(4.0), y_lvl, x_flag + self.p(6.5), y_lvl, layer="DIM_ANNO")
        self.filled_poly([(x_flag, y_lvl), (x_flag - 0.5 * tw, y_lvl + th), (x_flag + 0.5 * tw, y_lvl + th)], layer="ANNO_FILL")
        if line2:
            self.text(x_flag - self.p(3.2), y_lvl + th + self.p(1.0 + h_paper * 1.38), line1, h_paper=h_paper, layer="TEXT_BOLD", align="BL")
            self.text(x_flag - self.p(3.2), y_lvl + th + self.p(0.8), line2, h_paper=h_paper, layer="TEXT_BOLD", align="BL")
        else:
            self.text(x_flag - self.p(3.2), y_lvl + th + self.p(0.9), line1, h_paper=h_paper, layer="TEXT_BOLD", align="BL")

    def spherical_bearing_icon(self, cx: float, y_ped_top: float, h_brg: float, *, w_brg: float = 650.0) -> None:
        """Draws authentic multi-plate IRC:83 Spherical / POT-PTFE Bearing seated flush on pedestal."""
        t_pl = max(18.0, 0.22 * h_brg)
        t_mid = max(20.0, h_brg - 2.0 * t_pl)
        # Base masonry plate
        self.rect(cx - 0.50 * w_brg, y_ped_top, w_brg, t_pl, layer="BEARING_STEEL")
        # Central pot / sliding core (filled dark steel bar + flanges)
        self.filled_poly([
            (cx - 0.34 * w_brg, y_ped_top + t_pl),
            (cx + 0.34 * w_brg, y_ped_top + t_pl),
            (cx + 0.28 * w_brg, y_ped_top + t_pl + t_mid),
            (cx - 0.28 * w_brg, y_ped_top + t_pl + t_mid),
        ], layer="BEARING_STEEL")
        # Upper sole plate flush with girder soffit
        self.rect(cx - 0.54 * w_brg, y_ped_top + h_brg - t_pl, 1.08 * w_brg, t_pl, layer="BEARING_STEEL")

    def strip_seal_joint_boxes(self, x_ej: float, y_frl: float, ej_gap: float = 40.0, box_sz: float = 90.0) -> None:
        """Draws authentic `[☒] [☒]` twin edge-beam boxes flanking expansion joint gap."""
        half_g = 0.5 * ej_gap
        for xl in (x_ej - half_g - box_sz, x_ej + half_g):
            yb = y_frl - box_sz
            self.rect(xl, yb, box_sz, box_sz, layer="CONC_FINE")
            self.seg(xl, yb, xl + box_sz, yb + box_sz, layer="CONC_FINE")
            self.seg(xl, yb + box_sz, xl + box_sz, yb, layer="CONC_FINE")

    def earth_ground_symbol(self, cx: float, y_gl: float, *, w_paper: float = 6.5) -> None:
        """Classic Indian PWD/NHAI ground-level hatched earth symbol (`///\\\\\\`) under GL line."""
        w = self.p(w_paper)
        d = 0.32 * w
        for k in range(5):
            x0 = cx - 0.5 * w + k * (0.13 * w)
            self.seg(x0, y_gl, x0 - d, y_gl - d, layer="HATCH_FINE")
        for k in range(4):
            x0 = cx + 0.05 * w + k * (0.12 * w)
            self.seg(x0 - 0.4 * d, y_gl - 0.4 * d, x0 + 0.55 * d, y_gl - 0.95 * d, layer="HATCH_FINE")

    def section_cut_arrow(self, x: float, y: float, label: str, *, dir_dx: float = 1.0, dir_dy: float = 0.0, tail_len_paper: float = 6.5, scale_mult: float = 1.0) -> None:
        """Bold filled triangle section-direction arrow (`► 1`) matching GAD SH-1 Plan."""
        L = max(1e-6, math.hypot(dir_dx, dir_dy))
        ux, uy = dir_dx / L, dir_dy / L
        nx, ny = -uy, ux
        tl = self.p(tail_len_paper * scale_mult)
        aw = self.p(3.0 * scale_mult)
        ah = self.p(2.6 * scale_mult)
        self.seg(x, y, x + nx * tl, y + ny * tl, layer="CONC_CUT")
        tip = (x + ux * aw, y + uy * aw)
        p_base_c = (x, y)
        self.filled_poly([
            tip,
            (p_base_c[0] + 0.55 * ah * nx, p_base_c[1] + 0.55 * ah * ny),
            (p_base_c[0] - 0.55 * ah * nx, p_base_c[1] - 0.55 * ah * ny),
        ], layer="ANNO_FILL")
        self.text(tip[0] + ux * self.p(1.4 * scale_mult), tip[1] + uy * self.p(1.4 * scale_mult), label, h_paper=3.4 * scale_mult, layer="TEXT_BOLD", align="ML" if ux >= 0 else "MR")

    def ansi31_hatch_poly(self, poly_pts: list[tuple[float, float]], *, pitch_paper: float = 1.4, angle_deg: float = 45.0) -> None:
        """Clips crisp 45-deg diagonal hatch polylines inside `poly_pts` (used on seismic stoppers!)."""
        xs = [p[0] for p in poly_pts]
        ys = [p[1] for p in poly_pts]
        xmin, xmax, ymin, ymax = min(xs), max(xs), min(ys), max(ys)
        diag = math.hypot(xmax - xmin, ymax - ymin)
        cx, cy = 0.5 * (xmin + xmax), 0.5 * (ymin + ymax)
        step = max(self.p(pitch_paper), diag / 140.0)
        ang = math.radians(angle_deg)
        dx, dy = math.cos(ang), math.sin(ang)
        nx, ny = -dy, dx
        n_steps = int(diag / step) + 2
        for k in range(-n_steps, n_steps + 1):
            ox, oy = cx + k * step * nx, cy + k * step * ny
            p1 = (ox - diag * dx, oy - diag * dy)
            p2 = (ox + diag * dx, oy + diag * dy)
            for s1, s2 in _clip_segment_to_poly(p1, p2, poly_pts):
                self.seg(s1[0], s1[1], s2[0], s2[1], layer="HATCH_FINE")

    def honeycomb_filter_hatch(self, poly_pts: list[tuple[float, float]], *, hex_r_mm: float = 135.0) -> None:
        """Draws true hexagonal honeycomb granular filter media pattern clipped cleanly inside `poly_pts`."""
        xs = [p[0] for p in poly_pts]
        ys = [p[1] for p in poly_pts]
        xmin, xmax, ymin, ymax = min(xs), max(xs), min(ys), max(ys)
        r = max(hex_r_mm, self.p(1.55))
        dx_col = 1.5 * r
        dy_row = math.sqrt(3.0) * r
        seen_edges: set[tuple[int, int, int, int]] = set()
        col = 0
        x = xmin - r
        while x <= xmax + 2.0 * r:
            y_off = 0.5 * dy_row if (col % 2 == 1) else 0.0
            y = ymin - dy_row + y_off
            while y <= ymax + 2.0 * dy_row:
                verts = [(x + r * math.cos(math.pi * i / 3.0), y + r * math.sin(math.pi * i / 3.0)) for i in range(6)]
                for i in range(6):
                    a, b = verts[i], verts[(i + 1) % 6]
                    key = (
                        int(round(min(a[0], b[0]))),
                        int(round(min(a[1], b[1]))),
                        int(round(max(a[0], b[0]))),
                        int(round(max(a[1], b[1]))),
                    )
                    if key in seen_edges:
                        continue
                    seen_edges.add(key)
                    for s1, s2 in _clip_segment_to_poly(a, b, poly_pts):
                        self.seg(s1[0], s1[1], s2[0], s2[1], layer="CONC_FINE")
                y += dy_row
            x += dx_col
            col += 1

    def sand_stipple_rect(self, x: float, y: float, w: float, h: float) -> None:
        """Draws deterministic PCC levelling-course aggregate triangles & fine stipple inside `[x..x+w, y..y+h]`."""
        self.rect(x, y, w, h, layer="CONC_FINE")
        step = max(h * 1.15, self.p(1.6))
        n = max(4, min(140, int(w / step)))
        for i in range(n):
            u = (i + 0.5) / n
            cx = x + u * w
            cy = y + (0.28 + 0.44 * ((i * 37) % 7) / 6.0) * h
            sz = min(0.24 * h, self.p(0.45))
            ang = (i * 53) % 360
            tri = [
                (cx + sz * math.cos(math.radians(ang + a)), cy + sz * math.sin(math.radians(ang + a)))
                for a in (0, 125, 245)
            ]
            self.poly(tri, closed=True, layer="HATCH_FINE")
            # Companion fine sand tick
            sx2 = x + ((u + 0.37 / n) % 1.0) * w
            sy2 = y + (0.20 + 0.60 * ((i * 19 + 3) % 5) / 4.0) * h
            d = min(0.12 * h, self.p(0.22))
            self.seg(sx2 - d, sy2, sx2 + d, sy2, layer="HATCH_FINE")

    def stone_pitching_band(
        self,
        p_start: tuple[float, float],
        p_end: tuple[float, float],
        *,
        nx_down: float,
        ny_down: float,
        pitch_thk: float = 300.0,
        bed_thk: float = 150.0,
    ) -> None:
        """Draws inclined 1.5:1 stone-pitched revetment band (cobble blocks + gravel filter underbed)."""
        L = math.hypot(p_end[0] - p_start[0], p_end[1] - p_start[1])
        if L < 1e-3:
            return
        ux, uy = (p_end[0] - p_start[0]) / L, (p_end[1] - p_start[1]) / L
        nL = math.hypot(nx_down, ny_down)
        nx, ny = nx_down / nL, ny_down / nL
        p_m1 = (p_start[0] + nx * pitch_thk, p_start[1] + ny * pitch_thk)
        p_m2 = (p_end[0] + nx * pitch_thk, p_end[1] + ny * pitch_thk)
        p_b1 = (p_start[0] + nx * (pitch_thk + bed_thk), p_start[1] + ny * (pitch_thk + bed_thk))
        p_b2 = (p_end[0] + nx * (pitch_thk + bed_thk), p_end[1] + ny * (pitch_thk + bed_thk))
        self.poly([p_start, p_end, p_m2, p_m1], closed=True, layer="CONC_EDGE")
        self.poly([p_m1, p_m2, p_b2, p_b1], closed=True, layer="CONC_FINE")
        # Irregular multi-size stone cobble cells + dense granular stipple inside underbed (K-299)
        n_stones = max(8, min(56, int(L / max(pitch_thk * 1.10, self.p(1.6)))))
        for i in range(n_stones):
            jit0 = 0.05 + 0.08 * ((i * 7) % 3)
            jit1 = 0.88 + 0.05 * ((i * 11) % 3)
            s0 = (i + jit0) * L / n_stones
            s1 = (i + jit1) * L / n_stones
            sm = 0.5 * (s0 + s1)
            d_in = (0.10 + 0.06 * (i % 2)) * pitch_thk
            d_out = (0.86 - 0.06 * ((i + 1) % 2)) * pitch_thk
            cob = [
                (p_start[0] + s0 * ux + nx * (d_in + 0.16 * pitch_thk), p_start[1] + s0 * uy + ny * (d_in + 0.16 * pitch_thk)),
                (p_start[0] + (0.62 * s0 + 0.38 * s1) * ux + nx * d_in, p_start[1] + (0.62 * s0 + 0.38 * s1) * uy + ny * d_in),
                (p_start[0] + s1 * ux + nx * (d_in + 0.22 * pitch_thk), p_start[1] + s1 * uy + ny * (d_in + 0.22 * pitch_thk)),
                (p_start[0] + s1 * ux + nx * (d_out - 0.14 * pitch_thk), p_start[1] + s1 * uy + ny * (d_out - 0.14 * pitch_thk)),
                (p_start[0] + (0.35 * s0 + 0.65 * s1) * ux + nx * d_out, p_start[1] + (0.35 * s0 + 0.65 * s1) * uy + ny * d_out),
                (p_start[0] + s0 * ux + nx * (d_out - 0.18 * pitch_thk), p_start[1] + s0 * uy + ny * (d_out - 0.18 * pitch_thk)),
            ]
            self.poly(cob, closed=True, layer="HATCH_FINE")
            # Dense 2-point granular gravel stipple in filter underbed
            for sg, dg in ((0.35, 0.34), (0.72, 0.66)):
                s_g = s0 + sg * (s1 - s0)
                gx = p_start[0] + s_g * ux + nx * (pitch_thk + dg * bed_thk)
                gy = p_start[1] + s_g * uy + ny * (pitch_thk + dg * bed_thk)
                gr = 0.20 * bed_thk
                self.poly([(gx - gr, gy), (gx, gy + gr), (gx + gr, gy), (gx, gy - gr)], closed=True, layer="HATCH_FINE")

    # ---- Standardized Rebar, Arrow-Line (`|<---◎--->|`), Jump-Arc (`⌢`), Mesh & Steel Primitives (`K-280..K-295`) ----
    def rebar_poly(
        self,
        pts: list[tuple[float, float]],
        *,
        dashed: bool = False,
        closed: bool = False,
        layer: str | None = None,
        start_slash_45: bool = False,
        end_slash_45: bool = False,
    ) -> None:
        """Draws a single clean `LWPOLYLINE` representative rebar with optional 45-deg curtailment/end identification ticks."""
        lay = layer or ("REBAR_DASH" if dashed else "REBAR_MAIN")
        self.poly(pts, closed=closed, layer=lay)
        tk = self.p(0.95)
        if start_slash_45 and len(pts) >= 2:
            x0, y0 = pts[0]
            self.seg(x0 - tk, y0 - tk, x0 + tk, y0 + tk, layer=lay)
        if end_slash_45 and len(pts) >= 2:
            x1, y1 = pts[-1]
            self.seg(x1 - tk, y1 - tk, x1 + tk, y1 + tk, layer=lay)

    def rebar_stirrup_135(
        self,
        x0: float,
        y0: float,
        w: float,
        h: float,
        *,
        hook_corner: str = "TR",
        hook_len_mm: float = 110.0,
        layer: str = "REBAR_STIR",
    ) -> None:
        """Draws ONE single continuous `LWPOLYLINE` closed rectangular stirrup strictly inside `[x0..x0+w, y0..y0+h]`
        with true smooth circular corner bends (`90-deg`) and two connected parallel inward `135-deg` seismic hooks
        (ZERO detached floating segments, ZERO crossing 'X' hooks!)."""
        r = max(16.0, min(0.14 * min(w, h), 32.0))
        hl = min(hook_len_mm, 0.34 * min(w, h))
        x1, y1 = x0 + w, y0 + h

        # Corners in CLOCKWISE order: (name, center_x, center_y, a_in_deg, a_out_deg)
        corners = [
            ("TL", x0 + r, y1 - r, 180.0, 90.0),
            ("TR", x1 - r, y1 - r, 90.0, 0.0),
            ("BR", x1 - r, y0 + r, 0.0, -90.0),
            ("BL", x0 + r, y0 + r, -90.0, -180.0),
        ]
        hc = hook_corner.upper().strip()
        start_idx = next((i for i, c in enumerate(corners) if c[0] == hc), 1)  # default TR

        def _arc_cw(cx: float, cy: float, a0_deg: float, a1_deg: float, n_seg: int) -> list[tuple[float, float]]:
            return [
                (
                    cx + r * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * k / n_seg)),
                    cy + r * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * k / n_seg)),
                )
                for k in range(n_seg + 1)
            ]

        _, hcx, hcy, ha_in, ha_out = corners[start_idx]
        # Inward 45-deg core unit vector from hook corner
        ang_core = math.radians(ha_out - 135.0)
        ux, uy = math.cos(ang_core), math.sin(ang_core)

        # 1. Hook Tail 1 -> smooth 135-deg CW arc onto outgoing edge
        a_start = ha_out + 135.0
        p_t1_arc = (hcx + r * math.cos(math.radians(a_start)), hcy + r * math.sin(math.radians(a_start)))
        pts: list[tuple[float, float]] = [(p_t1_arc[0] + hl * ux, p_t1_arc[1] + hl * uy)]
        pts.extend(_arc_cw(hcx, hcy, a_start, ha_out, n_seg=9))

        # 2. Traverse remaining 3 corners clockwise with smooth 90-deg circular bends
        for step in (1, 2, 3):
            _, ccx, ccy, ca_in, ca_out = corners[(start_idx + step) % 4]
            pts.extend(_arc_cw(ccx, ccy, ca_in, ca_out, n_seg=6))

        # 3. Return to hook corner -> smooth 135-deg CW arc -> Hook Tail 2 (parallel to Tail 1, 2*r apart!)
        a_end = ha_in - 135.0
        pts.extend(_arc_cw(hcx, hcy, ha_in, a_end, n_seg=9))
        p_t2_arc = pts[-1]
        pts.append((p_t2_arc[0] + hl * ux, p_t2_arc[1] + hl * uy))

        # Emit as ONE SINGLE CONTINUOUS LWPOLYLINE entity (DXF + AutoLISP)!
        self.poly(pts, closed=False, layer=layer)

    def rebar_dot(self, cx: float, cy: float, dia_mm: float = 16.0, *, ringed: bool = False) -> None:
        """Draws solid filled circular cross-section rebar dot (`●`) + optional outer spacer ring (`◎`)."""
        r = max(0.5 * float(dia_mm), self.p(0.46))
        pts = [(cx + r * math.cos(2.0 * math.pi * i / 16), cy + r * math.sin(2.0 * math.pi * i / 16)) for i in range(16)]
        self.filled_poly(pts, layer="REBAR_MAIN")
        if ringed:
            self.circle(cx, cy, r * 1.65, layer="REBAR_STIR")

    def rebar_dot_row(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        n_bars: int,
        dia_mm: float = 16.0,
        *,
        ringed: bool = False,
    ) -> list[tuple[float, float]]:
        """Computes & draws `n_bars` evenly spaced tangential rebar dots from `(x0, y0)` to `(x1, y1)`."""
        n = max(1, int(n_bars))
        coords: list[tuple[float, float]] = []
        for i in range(n):
            u = 0.5 if n == 1 else (i / (n - 1.0))
            px = x0 + u * (x1 - x0)
            py = y0 + u * (y1 - y0)
            self.rebar_dot(px, py, dia_mm, ringed=ringed)
            coords.append((px, py))
        return coords

    def mark_bubble(self, cx: float, cy: float, mark: str, *, r_paper: float | None = None) -> float:
        """Draws scheduled circular bar/piece mark bubble `○` (RESERVED strictly for scheduled BBS/Steel items!)."""
        m = str(mark).strip()
        rp = r_paper if r_paper is not None else max(2.45, 1.32 + 0.56 * len(m))
        r = self.p(rp)
        self.circle(cx, cy, r, layer="CONC_EDGE")
        self.text(cx, cy, m, h_paper=max(1.85, min(2.25, rp * 0.80)), layer="TEXT_BOLD", align="MC", width_factor=0.86)
        self.sheet.register_called_mark(m)
        return r

    def bar_callout(
        self,
        tip_x: float,
        tip_y: float,
        elbow_x: float,
        elbow_y: float,
        mark: str,
        desc: str = "",
        *,
        side: str = "R",
        shoulder_paper: float = 3.4,
        h_paper: float = 1.95,
    ) -> None:
        """Draws native `LEADER` terminating directly on exact bar leg/dot -> circular scheduled mark bubble `○` -> exterior text."""
        sgn = -1.0 if side.upper().startswith("L") else 1.0
        sh_x = elbow_x + sgn * self.p(shoulder_paper)
        pts_ms = [self.to_ms(tip_x, tip_y), self.to_ms(elbow_x, elbow_y), self.to_ms(sh_x, elbow_y)]
        self.sheet.ms_leader(pts_ms, dimstyle=self.dimstyle, layer="DIM_ANNO")
        m = str(mark).strip()
        rp = max(2.45, 1.32 + 0.56 * len(m))
        bcx = sh_x + sgn * self.p(rp)
        self.mark_bubble(bcx, elbow_y, m, r_paper=rp)
        if desc:
            tx = bcx + sgn * self.p(rp + 1.1)
            al = "MR" if sgn < 0 else "ML"
            lines = desc.splitlines()
            step = self.p(h_paper * 1.38)
            y0_t = elbow_y + 0.5 * (len(lines) - 1) * step
            for idx, ln in enumerate(lines):
                self.text(tx, y0_t - idx * step, ln, h_paper=h_paper, layer="TEXT_STD", align=al)

    def comb_callout(
        self,
        pts: list[tuple[float, float]],
        bus_coord: float,
        elbow_x: float,
        elbow_y: float,
        mark: str,
        desc: str = "",
        *,
        bus_axis: str = "H",
        side: str = "R",
        h_paper: float = 1.95,
    ) -> None:
        """Draws authentic NHAI orthogonal comb-leader touching every bar dot in `pts` -> scheduled circular mark bubble."""
        if not pts:
            return
        if bus_axis.upper().startswith("H"):
            xs = [p[0] for p in pts]
            self.seg(min(xs), bus_coord, max(xs), bus_coord, layer="DIM_ANNO")
            for px, py in pts:
                self.seg(px, py, px, bus_coord, layer="DIM_ANNO")
                r_t = self.p(0.32)
                self.filled_poly([(px - r_t, py), (px, py + r_t), (px + r_t, py), (px, py - r_t)], layer="DIM_ANNO")
            anchor_x = max(xs) if elbow_x >= 0.5 * (min(xs) + max(xs)) else min(xs)
            self.bar_callout(anchor_x, bus_coord, elbow_x, elbow_y, mark, desc, side=side, h_paper=h_paper)
        else:
            ys = [p[1] for p in pts]
            self.seg(bus_coord, min(ys), bus_coord, max(ys), layer="DIM_ANNO")
            for px, py in pts:
                self.seg(px, py, bus_coord, py, layer="DIM_ANNO")
                r_t = self.p(0.32)
                self.filled_poly([(px - r_t, py), (px, py + r_t), (px + r_t, py), (px, py - r_t)], layer="DIM_ANNO")
            anchor_y = max(ys) if elbow_y >= 0.5 * (min(ys) + max(ys)) else min(ys)
            self.bar_callout(bus_coord, anchor_y, elbow_x, elbow_y, mark, desc, side=side, h_paper=h_paper)

    def range_arrow(
        self,
        p1: tuple[float, float],
        p2: tuple[float, float],
        *,
        cross_pt: tuple[float, float],
        mark: str = "",
        desc: str = "",
        elbow_pt: tuple[float, float] | None = None,
        side: str = "R",
        jump_pts: list[tuple[float, float]] | None = None,
        h_paper: float = 1.95,
    ) -> None:
        """Enforces ALL 7 `K-280`/`K-282` SP:34 Rebar Range Arrow-Line Rules (`|<---◎--->|` + `|` stop ticks + `⌢` jump-arcs)."""
        x1, y1 = p1
        x2, y2 = p2
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        if L < 1e-6:
            return
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux

        tk = self.p(1.45)
        self.seg(x1 - nx * tk, y1 - ny * tk, x1 + nx * tk, y1 + ny * tk, layer="REBAR_RANGE")
        self.seg(x2 - nx * tk, y2 - ny * tk, x2 + nx * tk, y2 + ny * tk, layer="REBAR_RANGE")

        aw = min(self.p(2.15), 0.24 * L)
        ah = self.p(0.55)
        self.filled_poly([(x1, y1), (x1 + ux * aw + nx * ah, y1 + uy * aw + ny * ah), (x1 + ux * aw - nx * ah, y1 + uy * aw - ny * ah)], layer="REBAR_RANGE")
        self.filled_poly([(x2, y2), (x2 - ux * aw + nx * ah, y2 - uy * aw + ny * ah), (x2 - ux * aw - nx * ah, y2 - uy * aw - ny * ah)], layer="REBAR_RANGE")

        rj = self.p(1.10)
        j_projs: list[float] = []
        for jx, jy in (jump_pts or []):
            s_proj = (jx - x1) * ux + (jy - y1) * uy
            if aw + rj < s_proj < L - aw - rj:
                j_projs.append(s_proj)
        j_projs.sort()

        cur_s = 0.0
        pts_chain: list[tuple[float, float]] = [(x1, y1)]
        for sj in j_projs:
            if sj - rj > cur_s:
                pts_chain.append((x1 + (sj - rj) * ux, y1 + (sj - rj) * uy))
                for ka in range(1, 10):
                    th = math.pi * (1.0 - ka / 10.0)
                    ca, sa = math.cos(th), math.sin(th)
                    pts_chain.append((
                        x1 + (sj + rj * ca) * ux + (rj * sa) * nx,
                        y1 + (sj + rj * ca) * uy + (rj * sa) * ny,
                    ))
                pts_chain.append((x1 + (sj + rj) * ux, y1 + (sj + rj) * uy))
                cur_s = sj + rj
        pts_chain.append((x2, y2))
        self.poly(pts_chain, closed=False, layer="REBAR_RANGE")

        cx, cy = cross_pt
        rd_in = self.p(0.58)
        self.filled_poly([(cx + rd_in * math.cos(2.0 * math.pi * i / 14), cy + rd_in * math.sin(2.0 * math.pi * i / 14)) for i in range(14)], layer="REBAR_MAIN")
        self.circle(cx, cy, self.p(1.05), layer="REBAR_RANGE")

        if mark and elbow_pt is not None:
            self.bar_callout(cx, cy, elbow_pt[0], elbow_pt[1], mark, desc, side=side, h_paper=h_paper)

    def serpentine_mesh(
        self,
        x0: float,
        y0: float,
        w: float,
        h: float,
        *,
        pitch: float = 75.0,
        edge: float = 37.5,
        two_way: bool = True,
        layer: str = "REBAR_STIR",
    ) -> None:
        """Draws strictly contained 180-deg semicircular hairpin serpentine mesh (`K-280`/`K-292` — ZERO protrusion outside concrete!)."""
        R = 0.5 * pitch
        ys: list[float] = []
        yc = y0 + edge
        while yc <= y0 + h - edge + 1e-3:
            ys.append(yc)
            yc += pitch
        # K-299 fix: hairpin loops tangent to outer mesh boundary & full-crossing open ends when edge < R
        xl_s = x0 + R
        xr_s = x0 + w - R
        x_open_l = x0 + min(edge, 0.25 * R)
        x_open_r = x0 + w - min(edge, 0.25 * R)
        if len(ys) >= 2 and xr_s > xl_s:
            pts_h: list[tuple[float, float]] = [(x_open_l, ys[0]), (xr_s, ys[0])]
            for i in range(len(ys) - 1):
                ym = 0.5 * (ys[i] + ys[i + 1])
                rr = 0.5 * (ys[i + 1] - ys[i])
                is_last = (i == len(ys) - 2)
                if i % 2 == 0:
                    for k in range(1, 11):
                        ang = math.radians(-90.0 + 180.0 * k / 10.0)
                        pts_h.append((xr_s + rr * math.cos(ang), ym + rr * math.sin(ang)))
                    pts_h.append((x_open_l if is_last else xl_s, ys[i + 1]))
                else:
                    for k in range(1, 11):
                        ang = math.radians(270.0 - 180.0 * k / 10.0)
                        pts_h.append((xl_s + rr * math.cos(ang), ym + rr * math.sin(ang)))
                    pts_h.append((x_open_r if is_last else xr_s, ys[i + 1]))
            self.poly(pts_h, closed=False, layer=layer)

        if two_way:
            xs: list[float] = []
            xc = x0 + edge
            while xc <= x0 + w - edge + 1e-3:
                xs.append(xc)
                xc += pitch
            yb_s = y0 + R
            yt_s = y0 + h - R
            y_open_b = y0 + min(edge, 0.25 * R)
            y_open_t = y0 + h - min(edge, 0.25 * R)
            if len(xs) >= 2 and yt_s > yb_s:
                pts_v: list[tuple[float, float]] = [(xs[0], y_open_b), (xs[0], yt_s)]
                for i in range(len(xs) - 1):
                    xm = 0.5 * (xs[i] + xs[i + 1])
                    rr = 0.5 * (xs[i + 1] - xs[i])
                    is_last = (i == len(xs) - 2)
                    if i % 2 == 0:
                        for k in range(1, 11):
                            ang = math.radians(180.0 - 180.0 * k / 10.0)
                            pts_v.append((xm + rr * math.cos(ang), yt_s + rr * math.sin(ang)))
                        pts_v.append((xs[i + 1], y_open_b if is_last else yb_s))
                    else:
                        for k in range(1, 11):
                            ang = math.radians(180.0 + 180.0 * k / 10.0)
                            pts_v.append((xm + rr * math.cos(ang), yb_s + rr * math.sin(ang)))
                        pts_v.append((xs[i + 1], y_open_t if is_last else yt_s))
                self.poly(pts_v, closed=False, layer=layer)

    def cl_symbol(self, cx: float, cy: float, *, h_paper: float = 2.4) -> None:
        """Draws authentic overlapped vector `C/L` centerline monogram."""
        off_x = self.p(0.28 * h_paper)
        off_y = self.p(0.22 * h_paper)
        self.text(cx - off_x, cy + off_y, "C", h_paper=h_paper, layer="TEXT_STD", align="MC")
        self.text(cx + off_x, cy - off_y, "L", h_paper=h_paper, layer="TEXT_STD", align="MC")

    def symmetry_flag(self, x: float, y: float, *, h_paper: float = 4.2) -> None:
        """Draws standard Indian/ISO symmetry twin-bar centerline flag perpendicular to vertical symmetry line."""
        bw = self.p(0.95 * h_paper)
        gap = self.p(0.28 * h_paper)
        self.seg(x - bw, y + gap, x + bw, y + gap, layer="CONC_EDGE")
        self.seg(x - bw, y - gap, x + bw, y - gap, layer="CONC_EDGE")

    def face_badge(
        self,
        cx: float,
        cy: float,
        label: str,
        *,
        w_paper: float = 22.0,
        h_paper: float = 4.4,
        vertical: bool = False,
        hatched_border: bool = False,
    ) -> None:
        """Draws authentic NHAI double-bordered `EARTH FACE` / `OTHER FACE` badge (horizontal or 90-deg vertical w/ optional hatched border)."""
        w = self.p(w_paper)
        h = self.p(h_paper)
        pad = self.p(0.95 if hatched_border else 0.65)
        bw, bh = (h, w) if vertical else (w, h)
        ox0, oy0, ow, oh = cx - 0.5 * bw - pad, cy - 0.5 * bh - pad, bw + 2.0 * pad, bh + 2.0 * pad
        ix0, iy0, iw, ih = cx - 0.5 * bw, cy - 0.5 * bh, bw, bh
        self.rect(ox0, oy0, ow, oh, layer="CONC_FINE")
        self.rect(ix0, iy0, iw, ih, layer="CONC_EDGE")
        if hatched_border:
            # 45-deg tick hatch inside the 4 narrow border strips
            step = self.p(1.4)
            n_x = max(2, int(ow / step))
            for k in range(n_x):
                xx = ox0 + (k + 0.5) * ow / n_x
                self.seg(xx - 0.4 * pad, oy0, xx + 0.4 * pad, iy0, layer="HATCH_FINE")
                self.seg(xx - 0.4 * pad, iy0 + ih, xx + 0.4 * pad, oy0 + oh, layer="HATCH_FINE")
            n_y = max(2, int(oh / step))
            for k in range(n_y):
                yy = oy0 + (k + 0.5) * oh / n_y
                self.seg(ox0, yy - 0.4 * pad, ix0, yy + 0.4 * pad, layer="HATCH_FINE")
                self.seg(ix0 + iw, yy - 0.4 * pad, ox0 + ow, yy + 0.4 * pad, layer="HATCH_FINE")
        self.text(cx, cy, label, h_paper=2.05, layer="TEXT_BOLD", align="MC", rot=(90.0 if vertical else 0.0))

    def bolted_splice(
        self,
        cx: float,
        y_bot: float,
        d_gir: float,
        *,
        plate_w: float = 560.0,
        fl_t: float = 40.0,
        n_cols: int = 4,
        n_rows: int = 7,
    ) -> None:
        """Draws HSFG bolted web & flange field splice plates on a steel plate girder."""
        pw = plate_w
        wh = max(200.0, d_gir - 2.0 * fl_t - 120.0)
        yb_w = y_bot + fl_t + 60.0
        self.rect(cx - 0.5 * pw, yb_w, pw, wh, layer="STEEL_PLATE")
        self.rect(cx - 0.58 * pw, y_bot - 14.0, 1.16 * pw, 14.0, layer="STEEL_PLATE")
        self.rect(cx - 0.58 * pw, y_bot + d_gir, 1.16 * pw, 14.0, layer="STEEL_PLATE")
        self.seg(cx, y_bot, cx, y_bot + d_gir, layer="CONC_FINE")
        rb = max(14.0, self.p(0.26))
        for ic in range(n_cols):
            bx = cx - 0.36 * pw + ic * (0.72 * pw / max(1, n_cols - 1))
            for ir in range(n_rows):
                by = yb_w + 0.09 * wh + ir * (0.82 * wh / max(1, n_rows - 1))
                self.circle(bx, by, rb, layer="CONC_FINE")

    def shear_studs(self, x0: float, x1: float, y_top: float, *, pitch: float = 250.0, h_stud: float = 150.0) -> None:
        """Draws headed shear connector studs along a composite steel top flange."""
        x = x0 + 0.5 * pitch
        hw = max(24.0, 0.22 * h_stud)
        while x <= x1 - 0.3 * pitch:
            self.seg(x, y_top, x, y_top + h_stud - 22.0, layer="BEARING_STEEL")
            self.rect(x - hw, y_top + h_stud - 22.0, 2.0 * hw, 22.0, layer="BEARING_STEEL")
            x += pitch

    def pile_wave_break(self, cx: float, y_mid: float, w_pile: float, *, gap_mm: float = 180.0, amp_mm: float = 110.0) -> None:
        """Draws authentic double-wave S-curve bored pile shaft break symbol across `cx +/- 0.55*w_pile`."""
        hw = 0.58 * w_pile
        for sgn_y in (-0.5, 0.5):
            yb = y_mid + sgn_y * gap_mm
            pts = [
                (cx - hw + (2.0 * hw) * i / 16.0, yb + amp_mm * math.sin(2.0 * math.pi * i / 16.0))
                for i in range(17)
            ]
            self.poly(pts, closed=False, layer="CONC_FINE")


class ConsultantSheet:
    """ISO A1/A3 Standardized Consultant Sheet Builder emitting synchronous `.dxf` + `.lsp` + `350 DPI` plots."""

    def __init__(self, *, sheet_id: str, paper: str = "A1", base_scale: float = 200.0) -> None:
        self.sheet_id = sheet_id
        self.paper = paper.upper()
        self.pw_mm, self.ph_mm = PAPER_MM.get(self.paper, PAPER_MM["A1"])
        self.base_scale = float(base_scale)
        self.doc = ezdxf.new("R2010", setup=True)
        self.doc.units = units.MM
        self.doc.header["$INSUNITS"] = 4
        self.doc.header["$MEASUREMENT"] = 1
        self.doc.header["$LWDISPLAY"] = 0
        self.doc.header["$MIRRTEXT"] = 0
        self.doc.header["$LTSCALE"] = self.base_scale * 0.45
        _ensure_linetypes(self.doc)
        if "GFC_SIMPLEX" not in self.doc.styles:
            self.doc.styles.add("GFC_SIMPLEX", font="simplex.shx")
        for lname, (aci, lw, ltype, _) in CONSULTANT_LAYERS.items():
            if lname not in self.doc.layers:
                self.doc.layers.add(lname, color=aci, lineweight=lw, linetype=ltype)
        self.msp = self.doc.modelspace()
        self.viewports: list[SheetViewport] = []
        self._dimstyles_made: set[str] = set()
        self.called_marks: set[str] = set()
        self.scheduled_marks: set[str] = set()
        self._lsp: list[str] = []
        self._init_lsp_header()

    def register_called_mark(self, mark: str) -> None:
        m = str(mark).strip()
        if m:
            self.called_marks.add(m)

    def register_scheduled_mark(self, mark: str) -> None:
        m = str(mark).strip()
        if m:
            self.scheduled_marks.add(m)

    def verify_bidirectional_bbs_parity(self) -> dict[str, Any]:
        """Enforces 100% 1-to-1 bidirectional mark parity (`View Callouts <-> Sheet Schedule`, `K-285`)."""
        unscheduled = sorted(self.called_marks - self.scheduled_marks)
        uncalled = sorted(self.scheduled_marks - self.called_marks)
        ok = (len(unscheduled) == 0 and len(uncalled) == 0) if (self.scheduled_marks or self.called_marks) else True
        return {
            "ok": ok,
            "scheduled_count": len(self.scheduled_marks),
            "called_count": len(self.called_marks),
            "unscheduled_view_marks": unscheduled,
            "uncalled_schedule_marks": uncalled,
        }

    def _init_lsp_header(self) -> None:
        safe_cmd = "".join(c if c.isalnum() or c == "_" else "_" for c in self.sheet_id.upper())
        self._lsp_cmd = f"GFC_{safe_cmd}"
        self._lsp.extend([
            f";;; Standardized Consultant Bridge Sheet AutoLISP ({self.sheet_id})",
            f";;; Paper: ISO {self.paper} ({self.pw_mm:.0f}x{self.ph_mm:.0f} mm) | Primary Scale 1:{int(round(self.base_scale))} | True 1:1 mm",
            "(vl-load-com)",
            "(defun _gfc-poly (pts closed lay / elst)",
            "  (setq elst (list (cons 0 \"LWPOLYLINE\") (cons 100 \"AcDbEntity\") (cons 8 lay)",
            "                   (cons 100 \"AcDbPolyline\") (cons 90 (length pts)) (cons 70 (if closed 1 0))))",
            "  (foreach p pts (setq elst (append elst (list (cons 10 p)))))",
            "  (entmakex elst)",
            ")",
            "(defun _gfc-text (pt h rot str lay halign valign / elst)",
            "  (setq elst (list (cons 0 \"TEXT\") (cons 8 lay) (cons 10 pt) (cons 40 h) (cons 1 str)",
            "                   (cons 50 rot) (cons 41 0.88) (cons 7 \"GFC_SIMPLEX\") (cons 72 halign) (cons 73 valign)",
            "                   (cons 11 pt)))",
            "  (entmakex elst)",
            ")",
            f"(defun c:{self._lsp_cmd} ( / oldos oldcm)",
            "  (setq oldos (getvar \"OSMODE\") oldcm (getvar \"CMDECHO\"))",
            "  (setvar \"CMDECHO\" 0) (setvar \"OSMODE\" 0) (setvar \"LWDISPLAY\" 0) (setvar \"MIRRTEXT\" 0)",
            "  (if (not (tblsearch \"STYLE\" \"GFC_SIMPLEX\")) (command \"_.-STYLE\" \"GFC_SIMPLEX\" \"simplex.shx\" \"0\" \"0.88\" \"0\" \"_N\" \"_N\" \"_N\"))",
        ])
        for lname, (aci, _, ltype, _) in CONSULTANT_LAYERS.items():
            self._lsp.append(f'  (command "_.-LAYER" "_M" "{lname}" "_C" "{aci}" "{lname}" "")')

    def ensure_dimstyle(self, view_scale: float) -> str:
        b_i = int(round(self.base_scale * 10))
        v_i = int(round(view_scale * 10))
        name = f"GFC_DIM_B{b_i}_V{v_i}"
        if name in self._dimstyles_made:
            return name
        lfac = float(view_scale) / float(self.base_scale)
        ds = self.doc.dimstyles.new(name)
        ds.dxf.dimtxsty = "GFC_SIMPLEX"
        ds.dxf.dimscale = self.base_scale
        ds.dxf.dimlfac = lfac
        ds.dxf.dimtxt = 2.05
        ds.dxf.dimasz = 2.15
        ds.dxf.dimexo = 0.9
        ds.dxf.dimexe = 1.1
        ds.dxf.dimgap = 0.65
        ds.dxf.dimtad = 1
        ds.dxf.dimtih = 0
        ds.dxf.dimtoh = 0
        ds.dxf.dimdec = 0
        ds.dxf.dimtmove = 2
        ds.dxf.dimclrd = 150
        ds.dxf.dimclre = 150
        ds.dxf.dimclrt = 7
        ds.set_arrows(ezdxf.ARROWS.closed_filled)
        self._dimstyles_made.add(name)
        self._lsp.extend([
            f'  (setvar "DIMSCALE" {self.base_scale:.4f})',
            f'  (setvar "DIMLFAC" {lfac:.6f})',
            '  (setvar "DIMTXT" 2.05) (setvar "DIMASZ" 2.15) (setvar "DIMDEC" 0) (setvar "DIMTAD" 1) (setvar "DIMTMOVE" 2)',
            f'  (command "_.-DIMSTYLE" "_S" "{name}")',
        ])
        return name

    def add_viewport(
        self,
        view_id: str,
        origin_paper_mm: tuple[float, float],
        *,
        view_scale: float | None = None,
        crop_box_paper_mm: tuple[float, float, float, float] | None = None,
    ) -> SheetViewport:
        vp = SheetViewport(
            self,
            view_id=view_id,
            origin_paper_mm=origin_paper_mm,
            view_scale=self.base_scale if view_scale is None else float(view_scale),
            crop_box_paper_mm=crop_box_paper_mm,
        )
        self.viewports.append(vp)
        return vp

    # ---- Low-Level Modelspace + AutoLISP Dual Writers ----
    def ms_poly(self, ms_pts: list[tuple[float, float]], *, closed: bool = False, layer: str = "CONC_CUT") -> None:
        if len(ms_pts) < 2:
            return
        self.msp.add_lwpolyline(ms_pts, close=closed, dxfattribs={"layer": layer})
        pts_s = " ".join(f"'({x:.2f} {y:.2f})" for x, y in ms_pts)
        self._lsp.append(f'  (_gfc-poly (list {pts_s}) {"T" if closed else "nil"} "{layer}")')

    def ms_circle(self, mx: float, my: float, mr: float, *, layer: str = "CONC_FINE") -> None:
        self.msp.add_circle((mx, my), mr, dxfattribs={"layer": layer})
        self._lsp.append(f'  (entmakex (list (cons 0 "CIRCLE") (cons 8 "{layer}") (cons 10 \'({mx:.2f} {my:.2f} 0.0)) (cons 40 {mr:.2f})))')

    def ms_filled_poly(self, ms_pts: list[tuple[float, float]], *, layer: str = "ANNO_FILL") -> None:
        h = self.msp.add_hatch(dxfattribs={"layer": layer})
        h.set_solid_fill()
        h.paths.add_polyline_path(ms_pts, is_closed=True)
        self.ms_poly(ms_pts, closed=True, layer=layer)

    def ms_text(
        self,
        mx: float,
        my: float,
        s: str,
        mh: float,
        *,
        layer: str = "TEXT_STD",
        align: str = "ML",
        rot: float = 0.0,
        width_factor: float = 0.88,
    ) -> None:
        clean = str(s).replace("\r", "").strip()
        # SHX-safe sanitizer (K-299 global fix): simplex.shx has no em-dash/degree glyph and DXF TEXT decodes '^X' as control chars
        for _bad, _good in (("\u2014", "-"), ("\u2013", "-"), ("\u00b0", " DEG"), ("\u2103", " DEG C"), ("^", "E"), ("\u2264", "<="), ("\u2265", ">="), ("\u00d8", "DIA "), ("\u2205", "DIA ")):
            clean = clean.replace(_bad, _good)
        clean = clean.replace("  DEG", " DEG")
        if not clean:
            return
        align_map = {
            "BL": ezdxf.enums.TextEntityAlignment.BOTTOM_LEFT,
            "BC": ezdxf.enums.TextEntityAlignment.BOTTOM_CENTER,
            "BR": ezdxf.enums.TextEntityAlignment.BOTTOM_RIGHT,
            "ML": ezdxf.enums.TextEntityAlignment.MIDDLE_LEFT,
            "MC": ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER,
            "MR": ezdxf.enums.TextEntityAlignment.MIDDLE_RIGHT,
            "TL": ezdxf.enums.TextEntityAlignment.TOP_LEFT,
            "TC": ezdxf.enums.TextEntityAlignment.TOP_CENTER,
            "TR": ezdxf.enums.TextEntityAlignment.TOP_RIGHT,
        }
        t = self.msp.add_text(
            clean,
            dxfattribs={"layer": layer, "style": "GFC_SIMPLEX", "height": mh, "rotation": rot, "width": width_factor},
        )
        t.set_placement((mx, my), align=align_map.get(align, ezdxf.enums.TextEntityAlignment.MIDDLE_LEFT))
        h_map = {"L": 0, "C": 1, "R": 2}
        v_map = {"B": 1, "M": 2, "T": 3}
        ha = h_map.get(align[-1], 0)
        va = v_map.get(align[0], 2)
        esc = clean.replace("\\", "\\\\").replace('"', '\\"')
        self._lsp.append(f'  (_gfc-text \'({mx:.2f} {my:.2f} 0.0) {mh:.2f} {math.radians(rot):.5f} "{esc}" "{layer}" {ha} {va})')

    def ms_dim_linear(
        self,
        p1: tuple[float, float],
        p2: tuple[float, float],
        base_pt: tuple[float, float],
        *,
        angle: float,
        dimstyle: str,
        text: str = "",
        location: tuple[float, float] | None = None,
        override: dict[str, Any] | None = None,
    ) -> None:
        d = self.msp.add_linear_dim(
            base=base_pt,
            p1=p1,
            p2=p2,
            angle=angle,
            dimstyle=dimstyle,
            text=text,
            location=location,
            override=override,
            dxfattribs={"layer": "DIM_ANNO"},
        )
        d.render()
        hv = "_V" if abs(angle - 90.0) < 1.0 else "_H"
        self._lsp.append(f'  (command "_.-DIMSTYLE" "_R" "{dimstyle}")')
        self._lsp.append(f'  (command "_.-LAYER" "_S" "DIM_ANNO" "")')
        if text:
            esc = text.replace("\\", "\\\\").replace('"', '\\"')
            self._lsp.append(f'  (command "_.DIMLINEAR" \'({p1[0]:.2f} {p1[1]:.2f}) \'({p2[0]:.2f} {p2[1]:.2f}) "{hv}" "_T" "{esc}" \'({base_pt[0]:.2f} {base_pt[1]:.2f}))')
        else:
            self._lsp.append(f'  (command "_.DIMLINEAR" \'({p1[0]:.2f} {p1[1]:.2f}) \'({p2[0]:.2f} {p2[1]:.2f}) "{hv}" \'({base_pt[0]:.2f} {base_pt[1]:.2f}))')

    def ms_leader(self, pts_ms: list[tuple[float, float]], *, dimstyle: str, layer: str = "DIM_ANNO") -> None:
        self.msp.add_leader(
            vertices=pts_ms,
            dimstyle=dimstyle,
            override={"dimasz": 2.1, "dimclrd": 7, "dimldrblk": ""},
            dxfattribs={"layer": layer},
        )
        p_args = " ".join(f"'({x:.2f} {y:.2f})" for x, y in pts_ms)
        self._lsp.append(f'  (command "_.-LAYER" "_S" "{layer}" "")')
        self._lsp.append(f'  (command "_.LEADER" {p_args} "" "" "_N")')

    # ---- Paper-Space Coordinate Helpers (for Borders, Legends, Notes & Full-Width Bottom Titleblock!) ----
    def paper_poly(self, pts_paper: list[tuple[float, float]], *, closed: bool = False, layer: str = "TITLE_GRID") -> None:
        bs = self.base_scale
        self.ms_poly([(x * bs, y * bs) for x, y in pts_paper], closed=closed, layer=layer)

    def paper_rect(self, x: float, y: float, w: float, h: float, *, layer: str = "TITLE_GRID") -> None:
        self.paper_poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], closed=True, layer=layer)

    def paper_text(
        self,
        x: float,
        y: float,
        s: str,
        *,
        h_mm: float = 2.2,
        layer: str = "TEXT_STD",
        align: str = "ML",
        width_factor: float = 0.86,
    ) -> None:
        bs = self.base_scale
        self.ms_text(x * bs, y * bs, s, h_mm * bs, layer=layer, align=align, width_factor=width_factor)

    def paper_circle(self, cx: float, cy: float, r: float, *, layer: str = "CONC_EDGE") -> None:
        bs = self.base_scale
        self.ms_circle(cx * bs, cy * bs, r * bs, layer=layer)

    def paper_filled_poly(self, pts_paper: list[tuple[float, float]], *, layer: str = "ANNO_FILL") -> None:
        bs = self.base_scale
        self.ms_filled_poly([(x * bs, y * bs) for x, y in pts_paper], layer=layer)

    def paper_cl_symbol(self, cx: float, cy: float, *, h_mm: float = 2.4) -> None:
        """Draws overlapped vector C/L centerline monogram in paper mm."""
        ox, oy = 0.28 * h_mm, 0.22 * h_mm
        self.paper_text(cx - ox, cy + oy, "C", h_mm=h_mm, layer="TEXT_STD", align="MC")
        self.paper_text(cx + ox, cy - oy, "L", h_mm=h_mm, layer="TEXT_STD", align="MC")

    def draw_notes_block(
        self,
        x_mm: float,
        y_top_mm: float,
        notes_items: list[str],
        *,
        title: str = "NOTES:-",
        max_chars: int = 72,
        line_step_mm: float = 3.95,
        h_txt: float = 2.05,
        register_view_id: str = "General_Notes",
    ) -> float:
        """Draws formatted consultant numbered `NOTES:-` column in paper mm and returns bottom Y (mm)."""
        self.paper_text(x_mm, y_top_mm, title, h_mm=3.3, layer="TEXT_BOLD", align="BL")
        ul_w = max(18.0, len(title) * 2.55)
        self.paper_poly([(x_mm, y_top_mm - 1.0), (x_mm + ul_w, y_top_mm - 1.0)], closed=False, layer="CONC_CUT")
        cur_y = y_top_mm - 6.4
        max_w_est = max_chars * h_txt * 0.82 + 10.0
        for idx, item in enumerate(notes_items, start=1):
            wrapped: list[str] = []
            for raw_ln in str(item).splitlines():
                cur = ""
                for w in raw_ln.split(" "):
                    if not cur:
                        cur = w
                    elif len(cur) + 1 + len(w) <= max_chars:
                        cur = f"{cur} {w}"
                    else:
                        wrapped.append(cur)
                        cur = "  " + w
                if cur:
                    wrapped.append(cur)
            self.paper_text(x_mm, cur_y, f"{idx}.", h_mm=h_txt, layer="TEXT_BOLD", align="TL")
            for li, w_ln in enumerate(wrapped):
                self.paper_text(x_mm + 6.8, cur_y - li * line_step_mm, w_ln, h_mm=h_txt, align="TL")
            cur_y -= len(wrapped) * line_step_mm + 1.85
        if register_view_id:
            self.add_viewport(
                register_view_id,
                (x_mm, max(44.0, cur_y)),
                view_scale=self.base_scale,
                crop_box_paper_mm=(max(10.0, x_mm - 3.0), max(43.0, cur_y - 2.0), min(self.pw_mm - 10.0, x_mm + max_w_est), min(self.ph_mm - 8.0, y_top_mm + 5.0)),
            )
        return cur_y

    def draw_data_table(
        self,
        x_mm: float,
        y_top_mm: float,
        title: str,
        headers: list[str],
        col_widths_mm: list[float],
        rows: list[list[Any]],
        *,
        row_h_mm: float = 5.4,
        hdr_h_mm: float = 6.8,
        h_txt: float = 1.82,
        register_view_id: str = "",
    ) -> float:
        """Draws crisp NHAI/IRC engineering table in paper coordinates (mm) and returns bottom Y (mm)."""
        tot_w = sum(col_widths_mm)
        cur_y = y_top_mm
        if title:
            self.paper_text(x_mm + 0.5 * tot_w, cur_y, title, h_mm=2.75, layer="TEXT_BOLD", align="BC")
            ul = min(0.48 * tot_w, 0.5 * len(title) * 2.75 * 0.80)
            self.paper_poly([(x_mm + 0.5 * tot_w - ul, cur_y - 0.8), (x_mm + 0.5 * tot_w + ul, cur_y - 0.8)], closed=False, layer="CONC_CUT")
            cur_y -= 2.4

        max_h_lines = max((len(str(h).splitlines()) for h in headers), default=1)
        eff_hdr_h = max(hdr_h_mm, max_h_lines * h_txt * 2.05 + 2.8)
        y_tbl_top = cur_y
        y_hdr_bot = y_tbl_top - eff_hdr_h
        y_tbl_bot = y_hdr_bot - len(rows) * row_h_mm
        self.paper_rect(x_mm, y_tbl_bot, tot_w, y_tbl_top - y_tbl_bot, layer="CONC_CUT")
        self.paper_poly([(x_mm, y_hdr_bot), (x_mm + tot_w, y_hdr_bot)], closed=False, layer="CONC_CUT")

        xc = x_mm
        for ci, (hdr, cw) in enumerate(zip(headers, col_widths_mm)):
            if ci > 0:
                self.paper_poly([(xc, y_tbl_bot), (xc, y_tbl_top)], closed=False, layer="TITLE_GRID")
            h_lines = str(hdr).splitlines()
            ym_h = 0.5 * (y_tbl_top + y_hdr_bot) + 0.5 * (len(h_lines) - 1) * (h_txt * 1.95)
            for li, hl in enumerate(h_lines):
                self.paper_text(xc + 0.5 * cw, ym_h - li * (h_txt * 1.95), hl, h_mm=h_txt, layer="TEXT_BOLD", align="MC")
            xc += cw

        for ri, row in enumerate(rows):
            yr_t = y_hdr_bot - ri * row_h_mm
            yr_b = yr_t - row_h_mm
            if ri > 0:
                self.paper_poly([(x_mm, yr_t), (x_mm + tot_w, yr_t)], closed=False, layer="TITLE_GRID")
            xc = x_mm
            for ci, cw in enumerate(col_widths_mm):
                val = str(row[ci]) if ci < len(row) else ""
                self.paper_text(xc + 0.5 * cw, 0.5 * (yr_t + yr_b), val, h_mm=h_txt, align="MC")
                xc += cw

        if register_view_id:
            self.add_viewport(
                register_view_id,
                (x_mm, max(44.0, y_tbl_bot)),
                view_scale=self.base_scale,
                crop_box_paper_mm=(max(10.0, x_mm - 2.5), max(43.0, y_tbl_bot - 2.5), min(self.pw_mm - 10.0, x_mm + tot_w + 2.5), min(self.ph_mm - 8.0, y_top_mm + 4.5)),
            )
        return y_tbl_bot

    def draw_multitier_table(
        self,
        x_mm: float,
        y_top_mm: float,
        title: str,
        col_widths_mm: list[float],
        header_tiers: list[list[tuple[str, int]]],
        rows: list[Any],
        *,
        tier_heights_mm: list[float] | None = None,
        row_h_mm: float = 4.9,
        banner_h_mm: float = 5.2,
        h_txt: float = 1.65,
        h_hdr: float = 1.60,
        register_view_id: str = "",
    ) -> float:
        """Draws multi-tier merged-header engineering table (e.g. SUP-01 3-tier Bearing Forces / IRC:112 split tables).

        - `header_tiers`: list of header rows, each a list of `(label, col_span)` tuples summing to `len(col_widths_mm)`.
        - `rows`: list of either `list[Any]` (data row) OR `{"banner": "TEXT"}` (full-width bold sub-banner row)
          OR `{"subrow": [(text, col_span), ...]}` (custom merged row).
        """
        tot_w = sum(col_widths_mm)
        n_cols = len(col_widths_mm)
        col_xs = [x_mm]
        for cw in col_widths_mm:
            col_xs.append(col_xs[-1] + cw)

        cur_y = y_top_mm
        if title:
            self.paper_text(x_mm + 0.5 * tot_w, cur_y, title, h_mm=2.65, layer="TEXT_BOLD", align="BC")
            ul = min(0.49 * tot_w, 0.5 * len(title) * 2.65 * 0.90)
            self.paper_poly([(x_mm + 0.5 * tot_w - ul, cur_y - 0.8), (x_mm + 0.5 * tot_w + ul, cur_y - 0.8)], closed=False, layer="CONC_CUT")
            cur_y -= 2.4

        y_tbl_top = cur_y
        # Compute tier heights
        t_hs: list[float] = []
        for ti, tier in enumerate(header_tiers):
            max_ln = max((len(str(lbl).splitlines()) for lbl, _ in tier), default=1)
            base_h = tier_heights_mm[ti] if (tier_heights_mm and ti < len(tier_heights_mm)) else 6.0
            t_hs.append(max(base_h, max_ln * h_hdr * 2.0 + 2.2))

        y_hdr_bot = y_tbl_top - sum(t_hs)
        row_hs = [banner_h_mm if isinstance(r, dict) and "banner" in r else row_h_mm for r in rows]
        y_tbl_bot = y_hdr_bot - sum(row_hs)

        # Outer bold frame + bottom of header band
        self.paper_rect(x_mm, y_tbl_bot, tot_w, y_tbl_top - y_tbl_bot, layer="CONC_CUT")
        self.paper_poly([(x_mm, y_hdr_bot), (x_mm + tot_w, y_hdr_bot)], closed=False, layer="CONC_CUT")

        # Draw Header Tiers with exact merged column spans
        yt_cur = y_tbl_top
        for ti, (tier, th) in enumerate(zip(header_tiers, t_hs)):
            yb_cur = yt_cur - th
            if ti > 0:
                self.paper_poly([(x_mm, yt_cur), (x_mm + tot_w, yt_cur)], closed=False, layer="TITLE_GRID")
            c_idx = 0
            for lbl, span in tier:
                c_end = min(n_cols, c_idx + max(1, int(span)))
                if c_idx > 0:
                    self.paper_poly([(col_xs[c_idx], yb_cur), (col_xs[c_idx], yt_cur)], closed=False, layer="TITLE_GRID")
                xc_m = 0.5 * (col_xs[c_idx] + col_xs[c_end])
                hlns = str(lbl).splitlines()
                ym_h = 0.5 * (yt_cur + yb_cur) + 0.5 * (len(hlns) - 1) * (h_hdr * 1.90)
                for li, hl in enumerate(hlns):
                    self.paper_text(xc_m, ym_h - li * (h_hdr * 1.90), hl, h_mm=h_hdr, layer="TEXT_BOLD", align="MC", width_factor=0.82)
                c_idx = c_end
            yt_cur = yb_cur

        # Draw Data & Banner Rows
        yr_cur = y_hdr_bot
        for ri, (row, rh) in enumerate(zip(rows, row_hs)):
            yr_t = yr_cur
            yr_b = yr_t - rh
            if ri > 0:
                lay_h = "CONC_EDGE" if (isinstance(row, dict) and "banner" in row) else "TITLE_GRID"
                self.paper_poly([(x_mm, yr_t), (x_mm + tot_w, yr_t)], closed=False, layer=lay_h)
            if isinstance(row, dict) and "banner" in row:
                self.paper_text(x_mm + 3.0, 0.5 * (yr_t + yr_b), str(row["banner"]), h_mm=h_txt + 0.12, layer="TEXT_BOLD", align="ML")
                self.paper_poly([(x_mm, yr_b), (x_mm + tot_w, yr_b)], closed=False, layer="CONC_EDGE")
            elif isinstance(row, dict) and "subrow" in row:
                c_idx = 0
                for lbl, span in row["subrow"]:
                    c_end = min(n_cols, c_idx + max(1, int(span)))
                    if c_idx > 0:
                        self.paper_poly([(col_xs[c_idx], yr_b), (col_xs[c_idx], yr_t)], closed=False, layer="TITLE_GRID")
                    self.paper_text(0.5 * (col_xs[c_idx] + col_xs[c_end]), 0.5 * (yr_t + yr_b), str(lbl), h_mm=h_txt, align="MC", width_factor=0.82)
                    c_idx = c_end
            else:
                for ci in range(n_cols):
                    if ci > 0:
                        self.paper_poly([(col_xs[ci], yr_b), (col_xs[ci], yr_t)], closed=False, layer="TITLE_GRID")
                    val = str(row[ci]) if ci < len(row) else ""
                    self.paper_text(0.5 * (col_xs[ci] + col_xs[ci + 1]), 0.5 * (yr_t + yr_b), val, h_mm=h_txt, align="MC", width_factor=0.82)
            yr_cur = yr_b

        if register_view_id:
            self.add_viewport(
                register_view_id,
                (x_mm, max(44.0, y_tbl_bot)),
                view_scale=self.base_scale,
                crop_box_paper_mm=(max(10.0, x_mm - 2.5), max(43.0, y_tbl_bot - 2.5), min(self.pw_mm - 10.0, x_mm + tot_w + 2.5), min(self.ph_mm - 8.0, y_top_mm + 4.5)),
            )
        return y_tbl_bot

    def _draw_bbs_vector_shape_cell(self, x0: float, y0: float, w: float, h: float, shape_code: str, shape_dims: str) -> None:
        """Draws true IS:2502 vector rebar shape sketch inside a BBS cell `(x0..x0+w, y0..y0+h)` in paper mm."""
        sc = (shape_code or "").strip().lower()
        if not sc:
            return
        cx = x0 + 0.5 * w
        cy = y0 + (0.58 * h if shape_dims else 0.50 * h)
        sx = 0.34 * w
        sy = 0.23 * h
        lay = "REBAR_MAIN"
        if sc in ("straight", "00", "20"):
            self.paper_poly([(cx - sx, cy), (cx + sx, cy)], closed=False, layer=lay)
        elif sc in ("u_up", "37", "u", "u_bar"):
            self.paper_poly([(cx - sx, cy + sy), (cx - sx, cy - 0.6 * sy), (cx + sx, cy - 0.6 * sy), (cx + sx, cy + sy)], closed=False, layer=lay)
        elif sc in ("u_down", "inv_u"):
            self.paper_poly([(cx - sx, cy - sy), (cx - sx, cy + 0.6 * sy), (cx + sx, cy + 0.6 * sy), (cx + sx, cy - sy)], closed=False, layer=lay)
        elif sc in ("l_up", "32", "l_bar"):
            self.paper_poly([(cx - sx, cy + sy), (cx - sx, cy - 0.6 * sy), (cx + sx, cy - 0.6 * sy)], closed=False, layer=lay)
        elif sc in ("l_down",):
            self.paper_poly([(cx - sx, cy + 0.6 * sy), (cx + sx, cy + 0.6 * sy), (cx + sx, cy - sy)], closed=False, layer=lay)
        elif sc in ("z_bar", "z"):
            self.paper_poly([(cx - sx, cy - sy), (cx - 0.55 * sx, cy - sy), (cx - 0.55 * sx, cy + sy), (cx + sx, cy + sy)], closed=False, layer=lay)
        elif sc in ("cranked", "crank"):
            self.paper_poly([(cx - sx, cy - 0.6 * sy), (cx - 0.35 * sx, cy - 0.6 * sy), (cx + 0.15 * sx, cy + 0.6 * sy), (cx + sx, cy + 0.6 * sy)], closed=False, layer=lay)
        elif sc in ("closed_stirrup_135", "51", "stirrup"):
            self.paper_rect(cx - 0.65 * sx, cy - 0.85 * sy, 1.30 * sx, 1.70 * sy, layer="REBAR_STIR")
            self.paper_poly([(cx + 0.65 * sx, cy + 0.85 * sy), (cx + 0.30 * sx, cy + 0.35 * sy)], closed=False, layer="REBAR_STIR")
        elif sc in ("stirrup_4leg", "stirrup_multi"):
            self.paper_rect(cx - 0.80 * sx, cy - 0.85 * sy, 1.60 * sx, 1.70 * sy, layer="REBAR_STIR")
            self.paper_rect(cx - 0.30 * sx, cy - 0.85 * sy, 0.60 * sx, 1.70 * sy, layer="REBAR_STIR")
        elif sc in ("stirrup_6leg_taper", "tapered_stirrup"):
            # True 6-legged tapered pier/abutment cap stirrup: outer beveled hexagon + 2 inner closed loops + 3x 135-deg seismic hooks
            self.paper_poly([
                (cx - 0.88 * sx, cy + 0.85 * sy), (cx + 0.88 * sx, cy + 0.85 * sy),
                (cx + 0.88 * sx, cy + 0.05 * sy), (cx + 0.56 * sx, cy - 0.85 * sy),
                (cx - 0.56 * sx, cy - 0.85 * sy), (cx - 0.88 * sx, cy + 0.05 * sy),
            ], closed=True, layer="REBAR_STIR")
            self.paper_poly([(cx + 0.88 * sx, cy + 0.85 * sy), (cx + 0.68 * sx, cy + 0.45 * sy)], closed=False, layer="REBAR_STIR")
            self.paper_rect(cx - 0.46 * sx, cy - 0.85 * sy, 0.36 * sx, 1.70 * sy, layer="REBAR_STIR")
            self.paper_poly([(cx - 0.10 * sx, cy + 0.85 * sy), (cx - 0.24 * sx, cy + 0.52 * sy)], closed=False, layer="REBAR_STIR")
            self.paper_rect(cx + 0.10 * sx, cy - 0.85 * sy, 0.36 * sx, 1.70 * sy, layer="REBAR_STIR")
            self.paper_poly([(cx + 0.46 * sx, cy + 0.85 * sy), (cx + 0.32 * sx, cy + 0.52 * sy)], closed=False, layer="REBAR_STIR")
        elif sc in ("stadium_binder", "racetrack_binder"):
            # Rounded-end racetrack / stadium horizontal pier binder with lap tick
            r_s = 0.72 * sy
            hx = max(0.32 * sx, 0.88 * sx - r_s)
            pts_st = []
            for k in range(0, 13):
                a = math.radians(-90.0 + 180.0 * k / 12.0)
                pts_st.append((cx + hx + r_s * math.cos(a), cy + r_s * math.sin(a)))
            for k in range(0, 13):
                a = math.radians(90.0 + 180.0 * k / 12.0)
                pts_st.append((cx - hx + r_s * math.cos(a), cy + r_s * math.sin(a)))
            self.paper_poly(pts_st, closed=True, layer="REBAR_STIR")
            self.paper_poly([(cx - 0.25 * sx, cy + r_s + 0.18 * sy), (cx + 0.25 * sx, cy + r_s + 0.18 * sy)], closed=False, layer="REBAR_STIR")
        elif sc in ("half_stadium_binder", "d_binder"):
            # D-shaped half-stadium horizontal pier binder (1 semicircular outer cutwater + 1 flat 90-deg flush end at 50mm joint)
            r_s = 0.72 * sy
            hx = max(0.32 * sx, 0.88 * sx - r_s)
            pts_hs = [(cx - 0.85 * sx, cy - r_s), (cx + hx, cy - r_s)]
            for k in range(1, 13):
                a = math.radians(-90.0 + 180.0 * k / 12.0)
                pts_hs.append((cx + hx + r_s * math.cos(a), cy + r_s * math.sin(a)))
            pts_hs.append((cx - 0.85 * sx, cy + r_s))
            self.paper_poly(pts_hs, closed=True, layer="REBAR_STIR")
            self.paper_poly([(cx - 0.85 * sx, cy + r_s), (cx - 0.60 * sx, cy + 0.35 * sy)], closed=False, layer="REBAR_STIR")
        elif sc in ("hairpin_180", "c_bar", "u_right"):
            # K-299 fix: true rounded 180-deg U-hairpin (was a pointed beak)
            r_h = 0.75 * sy
            pts_hp = [(cx + 0.70 * sx, cy + r_h), (cx - 0.45 * sx, cy + r_h)]
            for k in range(1, 12):
                a = math.radians(90.0 + 180.0 * k / 12.0)
                pts_hp.append((cx - 0.45 * sx + r_h * math.cos(a), cy + r_h * math.sin(a)))
            pts_hp += [(cx - 0.45 * sx, cy - r_h), (cx + 0.70 * sx, cy - r_h)]
            self.paper_poly(pts_hp, closed=False, layer=lay)
        elif sc in ("link_180_both",):
            r_h = 0.55 * sy
            pts_l = []
            for k in range(0, 13):
                a = math.radians(-90.0 - 180.0 * k / 12.0)
                pts_l.append((cx - 0.60 * sx + r_h * math.cos(a), cy + r_h * math.sin(a)))
            pts_l.append((cx + 0.60 * sx, cy + r_h))
            for k in range(1, 13):
                a = math.radians(90.0 - 180.0 * k / 12.0)
                pts_l.append((cx + 0.60 * sx + r_h * math.cos(a), cy + r_h * math.sin(a)))
            self.paper_poly(pts_l, closed=False, layer=lay)
        elif sc in ("l_down_left",):
            self.paper_poly([(cx - sx, cy - sy), (cx - sx, cy + 0.6 * sy), (cx + sx, cy + 0.6 * sy)], closed=False, layer=lay)
        elif sc in ("stirrup_vertical",):
            self.paper_rect(cx - 0.35 * sx, cy - 1.00 * sy, 0.70 * sx, 2.00 * sy, layer="REBAR_STIR")
            self.paper_poly([(cx + 0.35 * sx, cy + 1.00 * sy), (cx + 0.10 * sx, cy + 0.70 * sy)], closed=False, layer="REBAR_STIR")
        elif sc in ("stirrup_8leg",):
            self.paper_rect(cx - 0.85 * sx, cy - 0.85 * sy, 1.70 * sx, 1.70 * sy, layer="REBAR_STIR")
            for fx in (-0.45, 0.0, 0.45):
                self.paper_rect(cx + (fx - 0.15) * sx, cy - 0.85 * sy, 0.30 * sx, 1.70 * sy, layer="REBAR_STIR")
        elif sc in ("spiral", "helix"):
            pts_sp = [(cx - 0.75 * sx + 1.50 * sx * (i / 28.0), cy + 0.75 * sy * math.sin(2.0 * math.pi * 3.5 * i / 28.0)) for i in range(29)]
            self.paper_poly(pts_sp, closed=False, layer="REBAR_STIR")
        elif sc in ("serpentine_mesh", "mesh"):
            # K-299 fix: compact 2-way serpentine mesh icon (horizontal + vertical runs)
            sq = min(0.75 * sx, 0.95 * sy)
            self.paper_poly([
                (cx - sq, cy + sq), (cx + sq, cy + sq), (cx + sq, cy + 0.33 * sq), (cx - sq, cy + 0.33 * sq),
                (cx - sq, cy - 0.33 * sq), (cx + sq, cy - 0.33 * sq), (cx + sq, cy - sq), (cx - sq, cy - sq),
            ], closed=False, layer="REBAR_STIR")
            self.paper_poly([
                (cx - sq, cy - sq), (cx - sq, cy + sq), (cx - 0.33 * sq, cy + sq), (cx - 0.33 * sq, cy - sq),
                (cx + 0.33 * sq, cy - sq), (cx + 0.33 * sq, cy + sq), (cx + sq, cy + sq), (cx + sq, cy - sq),
            ], closed=False, layer="REBAR_STIR")
        elif sc in ("r3_loop",):
            self.paper_poly([
                (cx - 0.85 * sx, cy + 0.70 * sy), (cx - 0.85 * sx, cy - 0.40 * sy),
                (cx + 0.65 * sx, cy - 0.40 * sy), (cx + 0.85 * sx, cy - 0.40 * sy),
                (cx + 0.85 * sx, cy + 0.70 * sy), (cx + 0.45 * sx, cy + 0.70 * sy),
                (cx + 0.45 * sx, cy - 0.70 * sy),
            ], closed=False, layer=lay)
        elif sc in ("c_bar_300_500", "d1_vert_c"):
            self.paper_poly([(cx - 0.35 * sx, cy + 0.85 * sy), (cx - 0.65 * sx, cy + 0.85 * sy), (cx - 0.65 * sx, cy - 0.85 * sy), (cx + 0.35 * sx, cy - 0.85 * sy)], closed=False, layer=lay)
        elif sc in ("z_bar_300_500", "d2_vert_z"):
            self.paper_poly([(cx - 0.55 * sx, cy + 0.85 * sy), (cx, cy + 0.85 * sy), (cx, cy - 0.85 * sy), (cx + 0.65 * sx, cy - 0.85 * sy)], closed=False, layer=lay)
        elif sc in ("haunch_150_45_150",):
            self.paper_poly([(cx - 0.75 * sx, cy + 0.70 * sy), (cx - 0.35 * sx, cy + 0.70 * sy), (cx + 0.35 * sx, cy - 0.70 * sy), (cx + 0.75 * sx, cy - 0.70 * sy)], closed=False, layer=lay)
        elif sc in ("ts1_closed_tail",):
            self.paper_poly([(cx - 0.80 * sx, cy - 0.70 * sy), (cx - 0.40 * sx, cy - 0.70 * sy), (cx - 0.40 * sx, cy + 0.75 * sy), (cx + 0.40 * sx, cy + 0.75 * sy), (cx + 0.40 * sx, cy - 0.70 * sy), (cx + 0.85 * sx, cy - 0.70 * sy)], closed=False, layer=lay)
        elif sc in ("stirrup_4leg_cruciform",):
            self.paper_rect(cx - 0.75 * sx, cy - 0.35 * sy, 1.50 * sx, 0.70 * sy, layer="REBAR_STIR")
            self.paper_rect(cx - 0.30 * sx, cy - 0.85 * sy, 0.60 * sx, 1.70 * sy, layer="REBAR_STIR")
        elif sc in ("ls1_300_300",):
            self.paper_poly([(cx - 0.80 * sx, cy - 0.75 * sy), (cx - 0.40 * sx, cy - 0.75 * sy), (cx - 0.40 * sx, cy + 0.75 * sy), (cx + 0.70 * sx, cy + 0.75 * sy), (cx + 0.70 * sx, cy - 0.20 * sy)], closed=False, layer=lay)
        elif sc in ("stirrup_4leg_dual_stacked",):
            self.paper_rect(cx - 0.70 * sx, cy + 0.12 * sy, 1.40 * sx, 0.75 * sy, layer="REBAR_STIR")
            self.paper_rect(cx - 0.70 * sx, cy - 0.87 * sy, 1.40 * sx, 0.75 * sy, layer="REBAR_STIR")
        elif sc in ("cranked_left_leg",):
            self.paper_poly([(cx - 0.85 * sx, cy + 0.55 * sy), (cx - 0.85 * sx, cy - 0.65 * sy), (cx - 0.25 * sx, cy - 0.65 * sy), (cx + 0.20 * sx, cy + 0.65 * sy), (cx + 0.85 * sx, cy + 0.65 * sy)], closed=False, layer=lay)
        elif sc in ("d6a_seg",):
            self.paper_poly([(cx - 0.80 * sx, cy - 0.55 * sy), (cx - 0.80 * sx, cy + 0.15 * sy), (cx + 0.75 * sx, cy + 0.15 * sy)], closed=False, layer=lay)
            self.paper_poly([(cx - 0.08 * sx, cy - 0.30 * sy), (cx + 0.08 * sx, cy + 0.55 * sy)], closed=False, layer=lay)
            self.paper_poly([(cx + 0.08 * sx, cy - 0.30 * sy), (cx + 0.24 * sx, cy + 0.55 * sy)], closed=False, layer=lay)
        elif sc in ("g_hook_d7",):
            self.paper_poly([(cx - 0.35 * sx, cy - 0.45 * sy), (cx - 0.75 * sx, cy - 0.45 * sy), (cx - 0.75 * sx, cy + 0.70 * sy), (cx + 0.75 * sx, cy + 0.70 * sy), (cx + 0.75 * sx, cy - 0.80 * sy)], closed=False, layer=lay)
        elif sc in ("c_hairpin_d7a",):
            self.paper_poly([(cx - 0.20 * sx, cy - 0.65 * sy), (cx - 0.75 * sx, cy - 0.65 * sy), (cx - 0.75 * sx, cy + 0.65 * sy), (cx + 0.80 * sx, cy + 0.65 * sy)], closed=False, layer=lay)
        elif sc in ("pentagonal_bulb_stirrup",):
            self.paper_poly([
                (cx - 0.22 * sx, cy + 0.85 * sy), (cx - 0.22 * sx, cy + 0.35 * sy),
                (cx + 0.70 * sx, cy - 0.10 * sy), (cx + 0.70 * sx, cy - 0.80 * sy),
                (cx - 0.70 * sx, cy - 0.80 * sy), (cx - 0.70 * sx, cy - 0.10 * sy),
                (cx + 0.22 * sx, cy + 0.35 * sy), (cx + 0.22 * sx, cy + 0.85 * sy),
            ], closed=False, layer="REBAR_STIR")
        elif sc in ("crossed_shear_loop",):
            self.paper_poly([
                (cx - 0.22 * sx, cy - 0.85 * sy), (cx - 0.22 * sx, cy - 0.35 * sy),
                (cx + 0.80 * sx, cy + 0.20 * sy), (cx + 0.80 * sx, cy + 0.80 * sy),
                (cx - 0.80 * sx, cy + 0.80 * sy), (cx - 0.80 * sx, cy + 0.20 * sy),
                (cx + 0.22 * sx, cy - 0.35 * sy), (cx + 0.22 * sx, cy - 0.85 * sy),
            ], closed=False, layer="REBAR_STIR")
        elif sc in ("haunch_cap_tie",):
            self.paper_poly([
                (cx - 0.25 * sx, cy - 0.45 * sy), (cx - 0.80 * sx, cy + 0.05 * sy),
                (cx - 0.80 * sx, cy + 0.75 * sy), (cx + 0.80 * sx, cy + 0.75 * sy),
                (cx + 0.80 * sx, cy + 0.05 * sy), (cx + 0.25 * sx, cy - 0.45 * sy),
            ], closed=False, layer="REBAR_STIR")
        elif sc in ("cranked_sloped_f4",):
            self.paper_poly([(cx - 0.85 * sx, cy - 0.50 * sy), (cx - 0.85 * sx, cy + 0.10 * sy), (cx - 0.30 * sx, cy + 0.75 * sy), (cx + 0.30 * sx, cy + 0.75 * sy), (cx + 0.85 * sx, cy + 0.10 * sy), (cx + 0.85 * sx, cy - 0.50 * sy)], closed=False, layer=lay)
        elif sc in ("corner_haunch_45", "crossed_x"):
            # True outer-to-outer 45-deg corner haunch bar (_/|): horizontal anchor -> 45-deg diagonal -> vertical anchor
            self.paper_poly([(cx - 0.85 * sx, cy - 0.65 * sy), (cx - 0.25 * sx, cy - 0.65 * sy), (cx + 0.35 * sx, cy + 0.25 * sy), (cx + 0.35 * sx, cy + 0.88 * sy)], closed=False, layer=lay)
        elif sc in ("corbel_trapezoid_loop",):
            # Trapezoidal corbel stirrup loop with 45-deg bottom soffit & 135-deg tail hook (Steel SH-10 Mark 17)
            self.paper_poly([
                (cx - 0.72 * sx, cy + 0.80 * sy), (cx + 0.72 * sx, cy + 0.80 * sy),
                (cx + 0.72 * sx, cy - 0.10 * sy), (cx - 0.15 * sx, cy - 0.85 * sy),
                (cx - 0.72 * sx, cy - 0.85 * sy), (cx - 0.72 * sx, cy + 0.80 * sy),
                (cx - 0.38 * sx, cy + 0.40 * sy),
            ], closed=False, layer="REBAR_STIR")
        elif sc in ("z_bar_ef",):
            # Vertical Z-bar for wall earth-face main steel (bottom outward hook right, top inward hook left)
            self.paper_poly([(cx + 0.50 * sx, cy - 0.88 * sy), (cx, cy - 0.88 * sy), (cx, cy + 0.88 * sy), (cx - 0.50 * sx, cy + 0.88 * sy)], closed=False, layer=lay)
        elif sc in ("z_bar_of",):
            # Mirrored vertical Z-bar for wall outer-face main steel (bottom outward hook left, top inward hook right)
            self.paper_poly([(cx - 0.50 * sx, cy - 0.88 * sy), (cx, cy - 0.88 * sy), (cx, cy + 0.88 * sy), (cx + 0.50 * sx, cy + 0.88 * sy)], closed=False, layer=lay)
        elif sc in ("c_bar_vert_left",):
            # Full-height vertical open C-bar opening left (])
            self.paper_poly([(cx - 0.35 * sx, cy + 0.90 * sy), (cx + 0.45 * sx, cy + 0.90 * sy), (cx + 0.45 * sx, cy - 0.90 * sy), (cx - 0.35 * sx, cy - 0.90 * sy)], closed=False, layer=lay)
        elif sc in ("c_bar_vert",):
            # Full-height vertical open C-bar opening right (e.g. TBM SH-05 Mark 9b)
            self.paper_poly([(cx + 0.35 * sx, cy + 0.90 * sy), (cx - 0.45 * sx, cy + 0.90 * sy), (cx - 0.45 * sx, cy - 0.90 * sy), (cx + 0.35 * sx, cy - 0.90 * sy)], closed=False, layer=lay)
        elif sc in ("v_bar",):
            # Shallow wide V-bar for haunch confinement (TBM SH-06 Marks 6 & 6a)
            self.paper_poly([(cx - 0.88 * sx, cy + 0.55 * sy), (cx, cy - 0.60 * sy), (cx + 0.88 * sx, cy + 0.55 * sy)], closed=False, layer=lay)
        elif sc in ("nj_barrier_loop",):
            # Tapered NJ crash barrier closed 2-piece loop with internal 800/500 scissor overlap (SH-06 / Steel SH-02 Mark 15)
            self.paper_poly([
                (cx - 0.55 * sx, cy - 0.85 * sy), (cx + 0.65 * sx, cy - 0.85 * sy),
                (cx + 0.65 * sx, cy - 0.45 * sy), (cx + 0.12 * sx, cy + 0.25 * sy),
                (cx - 0.05 * sx, cy + 0.50 * sy),
            ], closed=False, layer="REBAR_STIR")
            self.paper_poly([
                (cx + 0.22 * sx, cy - 0.50 * sy), (cx + 0.05 * sx, cy + 0.15 * sy),
                (cx - 0.05 * sx, cy + 0.90 * sy), (cx - 0.45 * sx, cy + 0.90 * sy),
                (cx - 0.55 * sx, cy - 0.85 * sy),
            ], closed=False, layer="REBAR_STIR")
        elif sc in ("straight_tick_r",):
            self.paper_poly([(cx - sx, cy), (cx + sx, cy), (cx + 0.78 * sx, cy + 0.48 * sy)], closed=False, layer=lay)
        elif sc in ("straight_tick_both",):
            self.paper_poly([(cx - 0.78 * sx, cy + 0.48 * sy), (cx - sx, cy), (cx + sx, cy), (cx + 0.78 * sx, cy + 0.48 * sy)], closed=False, layer=lay)
        elif sc in ("l_up_tick_r",):
            self.paper_poly([(cx - sx, cy + sy), (cx - sx, cy - 0.55 * sy), (cx + sx, cy - 0.55 * sy), (cx + 0.78 * sx, cy - 0.08 * sy)], closed=False, layer=lay)
        elif sc in ("circular_ring_lap", "ring_lap", "ring", "circle_ring"):
            # True circular helical/hoop pile ring with overlapping lap tail (Suite 4 Pile Marks 7 & 8!)
            rr = min(0.68 * sx, 0.90 * sy)
            self.paper_circle(cx, cy, rr, layer="REBAR_STIR")
            pts_lap = [(cx + 1.18 * rr * math.cos(math.radians(a)), cy + 1.18 * rr * math.sin(math.radians(a))) for a in range(135, 226, 15)]
            self.paper_poly(pts_lap, closed=False, layer="REBAR_STIR")
        else:
            self.paper_poly([(cx - sx, cy), (cx + sx, cy)], closed=False, layer=lay)

        if shape_dims:
            self.paper_text(cx, y0 + 1.45, str(shape_dims), h_mm=1.42, align="MC", width_factor=0.82)

    def draw_vector_bbs_table(
        self,
        x_mm: float,
        y_top_mm: float,
        bbs_rows: list[dict[str, Any]],
        *,
        title: str = "BAR BENDING SCHEDULE (IS:2502 / IRC:112)",
        width_mm: float = 250.0,
        row_h_mm: float = 8.8,
        register_view_id: str = "Bar_Bending_Schedule",
    ) -> tuple[float, float]:
        """Draws complete consultant Vector-Shape BBS table, registers all marks for parity check, and returns `(y_bot_mm, total_kg)`."""
        base_cols = [17.0, 15.0, 38.0, 17.0, 77.0, 28.0, 24.0, 34.0]
        scale_w = width_mm / sum(base_cols)
        cws = [c * scale_w for c in base_cols]
        headers = ["BAR\nMARK", "DIA\n(mm)", "LOCATION /\nSPACING", "NOS.", "BAR SHAPE &\nBENDING DIMS (mm)", "CUT LEN\n(mm)", "UNIT WT\n(kg/m)", "TOTAL WT\n(kg)"]

        cur_y = y_top_mm
        self.paper_text(x_mm + 0.5 * width_mm, cur_y, title, h_mm=2.85, layer="TEXT_BOLD", align="BC")
        ul = min(0.48 * width_mm, 0.5 * len(title) * 2.85 * 0.80)
        self.paper_poly([(x_mm + 0.5 * width_mm - ul, cur_y - 0.85), (x_mm + 0.5 * width_mm + ul, cur_y - 0.85)], closed=False, layer="CONC_CUT")
        y_tbl_top = cur_y - 2.4
        hdr_h = 7.0
        y_hdr_bot = y_tbl_top - hdr_h
        sum_h = 6.6
        y_rows_bot = y_hdr_bot - len(bbs_rows) * row_h_mm
        y_tbl_bot = y_rows_bot - sum_h

        self.paper_rect(x_mm, y_tbl_bot, width_mm, y_tbl_top - y_tbl_bot, layer="CONC_CUT")
        self.paper_poly([(x_mm, y_hdr_bot), (x_mm + width_mm, y_hdr_bot)], closed=False, layer="CONC_CUT")
        self.paper_poly([(x_mm, y_rows_bot), (x_mm + width_mm, y_rows_bot)], closed=False, layer="CONC_CUT")

        xc = x_mm
        col_xs = [x_mm]
        for ci, (hdr, cw) in enumerate(zip(headers, cws)):
            if ci > 0:
                yb_div = y_tbl_bot if ci == len(cws) - 1 else y_rows_bot
                self.paper_poly([(xc, yb_div), (xc, y_tbl_top)], closed=False, layer="TITLE_GRID")
            hlns = hdr.splitlines()
            ym = 0.5 * (y_tbl_top + y_hdr_bot) + 0.5 * (len(hlns) - 1) * 2.15
            for li, hl in enumerate(hlns):
                self.paper_text(xc + 0.5 * cw, ym - li * 2.15, hl, h_mm=1.68, layer="TEXT_BOLD", align="MC")
            xc += cw
            col_xs.append(xc)

        total_kg = 0.0
        for ri, r in enumerate(bbs_rows):
            yr_t = y_hdr_bot - ri * row_h_mm
            yr_b = yr_t - row_h_mm
            ym = 0.5 * (yr_t + yr_b)
            if ri > 0:
                self.paper_poly([(x_mm, yr_t), (x_mm + width_mm, yr_t)], closed=False, layer="TITLE_GRID")

            mark = str(r["mark"]).strip()
            rb = min(0.36 * row_h_mm, max(2.25, 1.25 + 0.48 * len(mark)))
            if r.get("not_used"):
                self.paper_circle(col_xs[0] + 0.5 * cws[0], ym, rb, layer="CONC_EDGE")
                self.paper_text(col_xs[0] + 0.5 * cws[0], ym, mark, h_mm=1.72, layer="TEXT_BOLD", align="MC")
                self.paper_text(col_xs[4] + 0.5 * cws[4], ym, "NOT USED", h_mm=1.75, layer="TEXT_BOLD", align="MC")
                continue

            self.register_scheduled_mark(mark)
            dia = int(round(float(r["dia"])))
            nos = int(round(float(r["nos"])))
            cut_mm = float(r["cut_len_mm"])
            u_wt = round((dia * dia) / 162.2, 3)
            wt_kg = round(nos * (cut_mm / 1000.0) * u_wt, 1)
            total_kg += wt_kg

            self.paper_circle(col_xs[0] + 0.5 * cws[0], ym, rb, layer="CONC_EDGE")
            self.paper_text(col_xs[0] + 0.5 * cws[0], ym, mark, h_mm=1.72, layer="TEXT_BOLD", align="MC")
            if r.get("star"):
                self.paper_text(col_xs[0] + 0.5 * cws[0] + rb + 0.9, ym + 0.6, "*", h_mm=1.8, layer="TEXT_BOLD", align="MC")
            self.paper_text(col_xs[1] + 0.5 * cws[1], ym, f"{dia}", h_mm=1.75, align="MC")
            self.paper_text(col_xs[2] + 0.5 * cws[2], ym, str(r.get("loc", "@ 150 C/C")), h_mm=1.58, align="MC", width_factor=0.82)
            self.paper_text(col_xs[3] + 0.5 * cws[3], ym, f"{nos}", h_mm=1.75, align="MC")
            self._draw_bbs_vector_shape_cell(col_xs[4], yr_b, cws[4], row_h_mm, str(r.get("shape", "straight")), str(r.get("dims", f"{int(round(cut_mm))}")))
            self.paper_text(col_xs[5] + 0.5 * cws[5], ym, f"{int(round(cut_mm))}", h_mm=1.75, align="MC")
            self.paper_text(col_xs[6] + 0.5 * cws[6], ym, f"{u_wt:.3f}", h_mm=1.70, align="MC")
            self.paper_text(col_xs[7] + 0.5 * cws[7], ym, f"{wt_kg:.1f}", h_mm=1.75, layer="TEXT_BOLD", align="MC")

        ym_tot = 0.5 * (y_rows_bot + y_tbl_bot)
        self.paper_text(col_xs[0] + 4.0, ym_tot, f"TOTAL REINFORCEMENT WEIGHT  ({total_kg/1000.0:.3f} MT)", h_mm=1.90, layer="TEXT_BOLD", align="ML")
        self.paper_text(col_xs[7] + 0.5 * cws[7], ym_tot, f"{total_kg:.1f} kg", h_mm=1.90, layer="TEXT_BOLD", align="MC")

        if register_view_id:
            self.add_viewport(
                register_view_id,
                (x_mm, max(44.0, y_tbl_bot)),
                view_scale=self.base_scale,
                crop_box_paper_mm=(max(10.0, x_mm - 2.5), max(43.0, y_tbl_bot - 2.5), min(self.pw_mm - 10.0, x_mm + width_mm + 2.5), min(self.ph_mm - 8.0, y_top_mm + 4.5)),
            )
        return y_tbl_bot, round(total_kg, 1)

    def draw_consultant_frame_and_titleblock(self, meta: dict[str, Any]) -> None:
        """Draws authentic NHAI/PWD full-width bottom titleblock (`y = 7..41 mm`) and outer A1 border."""
        W, H = self.pw_mm, self.ph_mm
        m_left, m_bot, m_right, m_top = 10.0, 7.0, 10.0, 7.0
        x0, y0 = m_left, m_bot
        x1, y1 = W - m_right, H - m_top
        tb_h = 34.0
        yt = y0 + tb_h

        # Outer trim edge [0..W, 0..H] + Drawn sheet border [x0..x1, y0..y1]
        self.paper_rect(0.0, 0.0, W, H, layer="HATCH_FINE")
        self.paper_rect(x0, y0, x1 - x0, y1 - y0, layer="TITLE_BORDER")
        # Full-width horizontal titleblock top line
        self.paper_poly([(x0, yt), (x1, yt)], closed=False, layer="TITLE_BORDER")

        # Column X dividers across [10 .. 831] (width = 821 mm on A1)
        uw = (x1 - x0) / 821.0
        cx_rev1 = x0 + 18.0 * uw
        cx_rev2 = x0 + 40.0 * uw
        cx_cli  = x0 + 112.0 * uw
        cx_prj  = x0 + 210.0 * uw
        cx_con  = x0 + 312.0 * uw
        cx_blk  = x0 + 436.0 * uw
        cx_drn  = x0 + 596.0 * uw
        cx_drn_v = x0 + 640.0 * uw
        cx_sts  = x0 + 686.0 * uw
        cx_sts_v = x0 + 715.0 * uw

        for xv in (cx_rev1, cx_rev2, cx_cli, cx_prj, cx_con, cx_blk, cx_drn, cx_drn_v, cx_sts, cx_sts_v):
            self.paper_poly([(xv, y0), (xv, yt)], closed=False, layer="TITLE_GRID")

        # 1. Left Revision Table (6 rows)
        n_rev = 6
        rh_rev = tb_h / n_rev
        for r in range(1, n_rev):
            yr = y0 + r * rh_rev
            self.paper_poly([(x0, yr), (cx_cli, yr)], closed=False, layer="TITLE_GRID")
        self.paper_text(0.5 * (x0 + cx_rev1), y0 + 0.5 * rh_rev, "REV", h_mm=1.65, layer="TEXT_BOLD", align="MC")
        self.paper_text(0.5 * (cx_rev1 + cx_rev2), y0 + 0.5 * rh_rev, "DATE", h_mm=1.65, layer="TEXT_BOLD", align="MC")
        self.paper_text(0.5 * (cx_rev2 + cx_cli), y0 + 0.5 * rh_rev, "DESCRIPTION OF REVISIONS", h_mm=1.65, layer="TEXT_BOLD", align="MC")
        rev_no = str(meta.get("rev", "R0"))
        rev_dt = str(meta.get("date", "DECEMBER 2026"))
        self.paper_text(0.5 * (x0 + cx_rev1), y0 + 1.5 * rh_rev, rev_no, h_mm=1.65, align="MC")
        _mon = {"JANUARY": "JAN", "FEBRUARY": "FEB", "MARCH": "MAR", "APRIL": "APR", "JUNE": "JUN", "JULY": "JUL", "AUGUST": "AUG", "SEPTEMBER": "SEP", "OCTOBER": "OCT", "NOVEMBER": "NOV", "DECEMBER": "DEC"}
        rev_dt_short = rev_dt
        for _full, _abbr in _mon.items():
            rev_dt_short = rev_dt_short.replace(_full, _abbr)
        self.paper_text(0.5 * (cx_rev1 + cx_rev2), y0 + 1.5 * rh_rev, rev_dt_short, h_mm=1.50, align="MC", width_factor=0.80)
        self.paper_text(cx_rev2 + 2.0, y0 + 1.5 * rh_rev, str(meta.get("rev_desc", "GOOD FOR CONSTRUCTION")), h_mm=1.60, align="ML")

        # 2. Client / Authority Block
        self.paper_text(cx_cli + 2.5, yt - 3.2, "CLIENT / AUTHORITY :", h_mm=1.7, layer="TEXT_BOLD", align="ML")
        cli_lines = str(meta.get("client", "EXECUTIVE ENGINEER\nHIGHWAY / BRIDGE DIVISION")).splitlines()
        for i, ln in enumerate(cli_lines[:4]):
            self.paper_text(cx_cli + 4.5, yt - 9.5 - i * 4.2, ln.strip(), h_mm=2.0, layer="TEXT_BOLD", align="ML")

        # 3. Project Block
        self.paper_text(cx_prj + 2.5, yt - 3.2, "PROJECT :", h_mm=1.7, layer="TEXT_BOLD", align="ML")
        prj_lines = str(meta.get("project", "CONSTRUCTION OF PRECAST PSC I-GIRDER\nTWO-LANE BRIDGE")).splitlines()
        for i, ln in enumerate(prj_lines[:5]):
            self.paper_text(cx_prj + 3.5, yt - 8.8 - i * 3.9, ln.strip(), h_mm=1.82, align="ML")

        # 4. Consultant Block (Neutral Aaklan Infra Consultancy default)
        self.paper_text(cx_con + 2.5, yt - 3.2, "CONSULTANT :", h_mm=1.7, layer="TEXT_BOLD", align="ML")
        # Crisp vector bridge-arch diamond emblem
        lx, ly = cx_con + 13.0 * uw, y0 + 16.5
        self.paper_poly([(lx, ly + 6.0), (lx + 6.0, ly), (lx, ly - 6.0), (lx - 6.0, ly)], closed=True, layer="CONC_CUT")
        self.paper_poly([(lx - 3.5, ly - 1.5), (lx, ly + 2.8), (lx + 3.5, ly - 1.5)], closed=False, layer="CONC_CUT")
        con_name = str(meta.get("consultant", "AAKLAN INFRA CONSULTANCY"))
        con_sub = str(meta.get("consultant_sub", "CIVIL & STRUCTURAL BRIDGE CONSULTANTS\nHISAR, HARYANA | aakalaninfra.com")).splitlines()
        self.paper_text(cx_con + 23.0 * uw, yt - 10.5, con_name, h_mm=2.15, layer="TEXT_BOLD", align="ML")
        for i, ln in enumerate(con_sub[:3]):
            self.paper_text(cx_con + 23.0 * uw, yt - 15.2 - i * 3.8, ln.strip(), h_mm=1.68, align="ML")

        # 5. Drawn / Designed / Checked / Approved / Date Table (5 rows)
        rh_d = tb_h / 5.0
        d_rows = [
            ("DRAWN BY", str(meta.get("drawn_by", "CAD"))),
            ("DESIGNED BY", str(meta.get("designed_by", "ENG"))),
            ("CHECKED BY", str(meta.get("checked_by", "SR. ENG"))),
            ("APPROVED BY", str(meta.get("approved_by", "PRINCIPAL"))),
            ("DATE:", rev_dt),
        ]
        for idx, (k_lbl, v_lbl) in enumerate(d_rows):
            yr_top = yt - idx * rh_d
            if idx > 0:
                self.paper_poly([(cx_drn, yr_top), (cx_sts, yr_top)], closed=False, layer="TITLE_GRID")
            ym = yr_top - 0.5 * rh_d
            self.paper_text(cx_drn + 2.5, ym, k_lbl, h_mm=1.72, layer="TEXT_BOLD", align="ML")
            self.paper_text(0.5 * (cx_drn_v + cx_sts), ym, v_lbl, h_mm=1.80, align="MC")

        # 6. Status / Title / Drawing No. Table (3 rows: 8 + 18 + 8 = 34 mm)
        y_st_bot = yt - 8.0
        y_drg_top = y0 + 8.0
        self.paper_poly([(cx_sts, y_st_bot), (x1, y_st_bot)], closed=False, layer="TITLE_GRID")
        self.paper_poly([(cx_sts, y_drg_top), (x1, y_drg_top)], closed=False, layer="TITLE_GRID")

        self.paper_text(cx_sts + 2.5, 0.5 * (yt + y_st_bot), "STATUS", h_mm=1.8, layer="TEXT_BOLD", align="ML")
        self.paper_text(cx_sts_v - 2.0, 0.5 * (yt + y_st_bot), ":", h_mm=1.8, align="MC")
        self.paper_text(0.5 * (cx_sts_v + x1), 0.5 * (yt + y_st_bot), str(meta.get("status", "GOOD FOR CONSTRUCTION")), h_mm=1.95, layer="TEXT_BOLD", align="MC")

        self.paper_text(cx_sts + 2.5, 0.5 * (y_st_bot + y_drg_top), "TITLE", h_mm=1.8, layer="TEXT_BOLD", align="ML")
        self.paper_text(cx_sts_v - 2.0, 0.5 * (y_st_bot + y_drg_top), ":", h_mm=1.8, align="MC")
        t_lines = str(meta.get("sheet_title", "GENERAL ARRANGEMENT DRAWING\n(SPAN 1x45.0m)")).splitlines()
        yc_t = 0.5 * (y_st_bot + y_drg_top) + 0.5 * (len(t_lines) - 1) * 3.8
        for i, ln in enumerate(t_lines[:3]):
            self.paper_text(0.5 * (cx_sts_v + x1), yc_t - i * 3.8, ln.strip(), h_mm=2.05, layer="TEXT_BOLD", align="MC")

        self.paper_text(cx_sts + 2.5, 0.5 * (y0 + y_drg_top), "DRG. NO. :", h_mm=1.8, layer="TEXT_BOLD", align="ML")
        self.paper_text(0.5 * (cx_sts_v + x1), 0.5 * (y0 + y_drg_top), str(meta.get("drg_no", "AIC-PSC-GAD-01")), h_mm=2.1, layer="TEXT_BOLD", align="MC")

        # Register titleblock viewport box for 350 DPI sub-cropper!
        self.add_viewport("Bottom_Titleblock", (x0, y0), view_scale=self.base_scale, crop_box_paper_mm=(x0, y0, x1, yt + 1.5))

    def _add_paperspace_layout(self) -> None:
        lay_name = f"{self.paper}_1TO{int(round(self.base_scale))}"
        if lay_name in self.doc.layouts:
            return
        ps = self.doc.layouts.new(lay_name)
        ps.page_setup(size=(self.pw_mm, self.ph_mm), margins=(0, 0, 0, 0), units="mm")
        vp = ps.add_viewport(
            center=(0.5 * self.pw_mm, 0.5 * self.ph_mm),
            size=(self.pw_mm, self.ph_mm),
            view_center_point=(0.5 * self.pw_mm * self.base_scale, 0.5 * self.ph_mm * self.base_scale),
            view_height=self.ph_mm * self.base_scale,
        )
        vp.dxf.status = 1

    def save_and_render(
        self,
        out_dir: Path,
        stem: str,
        *,
        dpi: int = 350,
    ) -> dict[str, Any]:
        """Writes `.dxf`, `.lsp`, `.ai_guide.json`, monochrome jet-black `.pdf`/`_WHITE.png`, and `_DARK.png`."""
        out_dir.mkdir(parents=True, exist_ok=True)
        self._add_paperspace_layout()

        dxf_path = out_dir / f"{stem}.dxf"
        lsp_path = out_dir / f"{stem}.lsp"
        guide_path = out_dir / f"{stem}.ai_guide.json"
        white_png = out_dir / f"{stem}_WHITE.png"
        dark_png = out_dir / f"{stem}_DARK.png"
        white_pdf = out_dir / f"{stem}_WHITE.pdf"

        self.doc.saveas(dxf_path)

        # Finalize AutoLISP & assert balanced parentheses
        lsp_body = "\n".join(
            self._lsp
            + [
                '  (command "_.ZOOM" "_E")',
                '  (setvar "OSMODE" oldos) (setvar "CMDECHO" oldcm)',
                f'  (princ "\\nLoaded & built {self.sheet_id} via c:{self._lsp_cmd}")',
                "  (princ)",
                ")",
                f'(princ "\\nType {self._lsp_cmd} to generate {self.sheet_id}.")',
                "(princ)",
                "",
            ]
        )
        # Check parentheses balance outside string literals
        depth = 0
        in_str = False
        esc = False
        for ch in lsp_body:
            if esc:
                esc = False
                continue
            if ch == "\\":
                esc = True
                continue
            if ch == '"':
                in_str = not in_str
                continue
            if not in_str:
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
        if depth != 0:
            raise ValueError(f"Unbalanced AutoLISP parentheses (depth={depth}) in {lsp_path.name}")
        lsp_path.write_text(lsp_body, encoding="utf-8")

        # Audit DXF (0 errors, 0 loose LINEs in modelspace) + Bidirectional BBS Mark-Parity Check (`K-285`)
        aud = self.doc.audit()
        loose_lines = sum(1 for e in self.msp if e.dxftype() == "LINE")
        parity = self.verify_bidirectional_bbs_parity()
        if not parity["ok"]:
            raise ValueError(
                f"Bidirectional BBS mark-parity failure in {self.sheet_id}: "
                f"unscheduled_view_marks={parity['unscheduled_view_marks']}, "
                f"uncalled_schedule_marks={parity['uncalled_schedule_marks']}"
            )

        # Write `.ai_guide.json` for `hd_view_8x_subcrop_auditor.py`
        views_meta = []
        for idx, vp in enumerate(self.viewports, start=1):
            bx0, by0, bx1, by1 = vp.bbox_paper_mm()
            views_meta.append({
                "index": idx,
                "view_id": vp.view_id,
                "scale": f"1:{int(round(vp.view_scale))}",
                "paper_bbox_mm": [round(bx0, 2), round(by0, 2), round(bx1, 2), round(by1, 2)],
            })
        guide_obj = {
            "sheet_id": self.sheet_id,
            "sheet_kind": "full_width_consultant",
            "paper": self.paper,
            "paper_mm": [self.pw_mm, self.ph_mm],
            "paper_size_mm": [self.pw_mm, self.ph_mm],
            "base_scale": self.base_scale,
            "views": views_meta,
        }
        guide_path.write_text(json.dumps(guide_obj, indent=2), encoding="utf-8")

        # Render 350 DPI Monochrome Jet-Black Consultant White-Plot PDF + PNG & Dark-Canvas PNG
        self._render_plots(dxf_path, white_png, dark_png, white_pdf, dpi=dpi)

        return {
            "ok": len(aud.errors) == 0 and loose_lines == 0 and parity["ok"],
            "sheet_id": self.sheet_id,
            "dxf": str(dxf_path),
            "lsp": str(lsp_path),
            "lsp_command": self._lsp_cmd,
            "white_pdf": str(white_pdf),
            "white_png": str(white_png),
            "dark_png": str(dark_png),
            "ai_guide": str(guide_path),
            "dxf_audit_errors": len(aud.errors),
            "loose_line_entities": loose_lines,
            "bbs_parity": parity,
        }

    def _render_plots(self, dxf_path: Path, white_png: Path, dark_png: Path, white_pdf: Path, *, dpi: int = 350) -> None:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from ezdxf.addons.drawing import Frontend, RenderContext
        from ezdxf.addons.drawing.config import Configuration, LineweightPolicy
        from ezdxf.addons.drawing.matplotlib import MatplotlibBackend

        doc = ezdxf.readfile(dxf_path)
        msp = doc.modelspace()
        bs = self.base_scale
        W_ms, H_ms = self.pw_mm * bs, self.ph_mm * bs
        fig_w_in = self.pw_mm / 25.4
        fig_h_in = self.ph_mm / 25.4

        for is_dark in (False, True):
            bg = "#141a22" if is_dark else "#ffffff"
            fig = plt.figure(figsize=(fig_w_in, fig_h_in), dpi=dpi, facecolor=bg)
            ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], facecolor=bg)
            ax.set_axis_off()
            ctx = RenderContext(doc)
            cfg = Configuration.defaults().with_changes(
                lineweight_policy=LineweightPolicy.ABSOLUTE,
                min_lineweight=0.08,
                lineweight_scaling=0.55,
            )
            out_b = MatplotlibBackend(ax)
            Frontend(ctx, out_b, config=cfg).draw_layout(msp, finalize=True)

            # Layer-specific jet-black consultant lineweight hierarchy (crisp at both full-sheet & 600 DPI zoom!)
            ink = "#f1f5f9" if is_dark else "#05080d"
            for col in ax.collections:
                if not is_dark:
                    col.set_edgecolor(ink)
                    try:
                        fcs = col.get_facecolor()
                        if fcs is not None and len(fcs) > 0 and fcs[0][3] > 0.05:
                            col.set_facecolor(ink)
                    except Exception:
                        pass
                    lws = col.get_linewidths()
                    if len(lws):
                        col.set_linewidths([min(1.65, max(0.42, float(w) * 1.32)) for w in lws])
            for ln in ax.lines:
                if not is_dark:
                    ln.set_color(ink)
                    ln.set_linewidth(min(1.65, max(0.42, float(ln.get_linewidth()) * 1.32)))
            for pat in ax.patches:
                fc = pat.get_facecolor()
                has_fill = fc is not None and len(fc) == 4 and fc[3] > 0.05
                pat.set_edgecolor(ink)
                if has_fill:
                    pat.set_facecolor(ink)
                    pat.set_linewidth(min(float(pat.get_linewidth() or 0.12), 0.16))
                elif not is_dark:
                    pat.set_linewidth(min(1.50, max(0.42, float(pat.get_linewidth() or 0.45) * 1.28)))

            fig.set_size_inches(fig_w_in, fig_h_in)
            ax.set_position([0.0, 0.0, 1.0, 1.0])
            ax.set_xlim(0.0, W_ms)
            ax.set_ylim(0.0, H_ms)

            if is_dark:
                fig.savefig(dark_png, dpi=dpi, facecolor=bg)
            else:
                fig.savefig(white_png, dpi=dpi, facecolor=bg)
                fig.savefig(white_pdf, facecolor=bg)
            plt.close(fig)
