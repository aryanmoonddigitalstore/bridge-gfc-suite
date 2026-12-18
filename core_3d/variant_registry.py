# -*- coding: utf-8 -*-
"""bridge-gfc-suite v5.0 (`core_3d/variant_registry.py`)
Plug-Compatible Multi-Shape Component Variant Registry + Missing-Variant `STOP & ASK` Safety Gate (`K-313`).

Every shape variant keeps standardized Top/Bottom 3D Interface Sockets while pairing:
  (a) 3D Concrete B-Rep + HD-Verified Face-Bound 3D Rebar Recipe
  (b) Standard Cut-Plane Specs
  (c) Supported Parametric Envelopes
If ANY requested variant in `bridge_socket_graph.json` is unbuilt (`STOP_AND_ASK`), the pipeline halts
explicitly before inventing unverified rebar!
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class VariantCapsule:
    variant_id: str
    family: str            # SUPERSTRUCTURE | PIER_SHAFT | PIER_CAP | ABUTMENT | RETURN_WALL | FOUNDATION
    status: str            # ACTIVE | STOP_AND_ASK
    hd_ref_sheets: tuple[str, ...]
    span_range_m: tuple[float, float]
    top_socket: str
    bottom_socket: str
    description: str


VARIANT_CAPSULES: dict[str, VariantCapsule] = {
    # --- Active Superstructure Variants ---
    "VAR_SUP_PSC_I_3ZONE": VariantCapsule(
        variant_id="VAR_SUP_PSC_I_3ZONE",
        family="SUPERSTRUCTURE",
        status="ACTIVE",
        hd_ref_sheets=("02_PSC_Sup/01..10", "01_PSC_GAD_Sub/01..05"),
        span_range_m=(25.0, 52.0),
        top_socket="ROAD_FRL_DECK_SURFACE",
        bottom_socket="GIRDER_BEARING_SOFFIT_LINE",
        description="3-Zone Precast PSC I-Girder (End-Block + Taper + Web/Bulb) + PT Cables + Cambered Deck + 400mm End-Lip + End/Int Cross-Girders",
    ),
    "VAR_SUP_RCC_TBEAM": VariantCapsule(
        variant_id="VAR_SUP_RCC_TBEAM",
        family="SUPERSTRUCTURE",
        status="ACTIVE",
        hd_ref_sheets=("03_RCC_TGirder/01..11",),
        span_range_m=(12.0, 28.0),
        top_socket="ROAD_FRL_DECK_SURFACE",
        bottom_socket="GIRDER_BEARING_SOFFIT_LINE",
        description="Cast-in-Situ RCC T-Beam + Integral Cambered Deck + Diaphragms + NJ Crash Barriers (`3D-CMP-01`)",
    ),
    "VAR_SUP_STEEL_COMP": VariantCapsule(
        variant_id="VAR_SUP_STEEL_COMP",
        family="SUPERSTRUCTURE",
        status="ACTIVE",
        hd_ref_sheets=("04_Composite_Steel/01..04",),
        span_range_m=(18.0, 48.0),
        top_socket="ROAD_FRL_DECK_SURFACE",
        bottom_socket="GIRDER_BEARING_SOFFIT_LINE",
        description="Composite Steel Plate I-Girder + Stiffeners + K-Bracing + Shear Studs + Cambered Deck (`3D-CMP-03`)",
    ),
    "VAR_SUP_RCC_BOX": VariantCapsule(
        variant_id="VAR_SUP_RCC_BOX",
        family="SUPERSTRUCTURE",
        status="ACTIVE",
        hd_ref_sheets=("template_box_culvert",),
        span_range_m=(2.0, 12.0),
        top_socket="ROAD_FRL_DECK_SURFACE",
        bottom_socket="RAFT_FOUNDING_SOIL_LEVEL",
        description="1..4 Cell Monolithic RCC Box Culvert w/ 45 deg Haunches (`3D-CMP-04`)",
    ),
    "VAR_SUP_RCC_SLAB": VariantCapsule(
        variant_id="VAR_SUP_RCC_SLAB",
        family="SUPERSTRUCTURE",
        status="ACTIVE",
        hd_ref_sheets=("03_RCC_TGirder/01..02",),
        span_range_m=(5.0, 12.0),
        top_socket="ROAD_FRL_DECK_SURFACE",
        bottom_socket="SLAB_BEARING_SOFFIT_LINE",
        description="Solid RCC Deck Slab Superstructure",
    ),
    # --- Active Substructure / Return / Foundation Variants ---
    "VAR_PIER_CIRC_COLS": VariantCapsule(
        variant_id="VAR_PIER_CIRC_COLS",
        family="PIER_SHAFT",
        status="ACTIVE",
        hd_ref_sheets=("04_Composite_Steel/12_Pier",),
        span_range_m=(0.0, 999.0),
        top_socket="PIER_CAP_SOFFIT_DOWELS",
        bottom_socket="FOUNDATION_TOP_STARTERS",
        description="Circular Multi-Column Pier Shaft (1..4 Cols w/ Spirals, `3D-CMP-05`)",
    ),
    "VAR_PIER_WALL_CUTWATER": VariantCapsule(
        variant_id="VAR_PIER_WALL_CUTWATER",
        family="PIER_SHAFT",
        status="ACTIVE",
        hd_ref_sheets=("04_Composite_Steel/13_WallPier",),
        span_range_m=(0.0, 999.0),
        top_socket="PIER_CAP_SOFFIT_DOWELS",
        bottom_socket="FOUNDATION_TOP_STARTERS",
        description="Solid Wall Pier w/ Semicircular or Pointed Cutwaters & U-Hairpins (`3D-CMP-05`)",
    ),
    "VAR_PCAP_HAMMERHEAD_TAPERED": VariantCapsule(
        variant_id="VAR_PCAP_HAMMERHEAD_TAPERED",
        family="PIER_CAP",
        status="ACTIVE",
        hd_ref_sheets=("04_Composite_Steel/12_PierCap",),
        span_range_m=(0.0, 999.0),
        top_socket="DUAL_SPAN_BEARING_PEDESTAL_PLANE",
        bottom_socket="PIER_SHAFT_TOP_DOWELS",
        description="Tapered / Curved Cantilever Hammerhead Pier Cap w/ 6-Leg Stirrups (`3D-CMP-05`)",
    ),
    "VAR_PCAP_PORTAL_MULTICOL": VariantCapsule(
        variant_id="VAR_PCAP_PORTAL_MULTICOL",
        family="PIER_CAP",
        status="ACTIVE",
        hd_ref_sheets=("04_Composite_Steel/12_PierCap",),
        span_range_m=(0.0, 999.0),
        top_socket="DUAL_SPAN_BEARING_PEDESTAL_PLANE",
        bottom_socket="PIER_SHAFT_TOP_DOWELS",
        description="Multi-Column Rectangular Portal Pier Cap Beam (`3D-CMP-05`)",
    ),
    "VAR_PCAP_STEPPED_TRANSITION": VariantCapsule(
        variant_id="VAR_PCAP_STEPPED_TRANSITION",
        family="PIER_CAP",
        status="ACTIVE",
        hd_ref_sheets=("04_Composite_Steel/12_PierCap",),
        span_range_m=(0.0, 999.0),
        top_socket="DUAL_SPAN_STEPPED_PEDESTAL_PLANE",
        bottom_socket="PIER_SHAFT_TOP_DOWELS",
        description="Dual-Span Stepped Transition Pier Cap w/ Re-Entrant Step Closing Hanger Rebar (`K-313`)",
    ),
    "VAR_ABUT_WALL_CANTILEVER": VariantCapsule(
        variant_id="VAR_ABUT_WALL_CANTILEVER",
        family="ABUTMENT",
        status="ACTIVE",
        hd_ref_sheets=("01_PSC_GAD_Sub/03..05", "04_Composite_Steel/09..10"),
        span_range_m=(0.0, 999.0),
        top_socket="ABUT_BEARING_SEAT_AND_APPROACH_CORBEL",
        bottom_socket="FOUNDATION_TOP_DOWELS",
        description="Cantilever Wall Abutment Stem + Chamfered Cap + Dirt Wall + 45 deg Corbel + Pedestals + Stoppers (`3D-CMP-06`)",
    ),
    "VAR_WING_ON_RAFT_TAPERED": VariantCapsule(
        variant_id="VAR_WING_ON_RAFT_TAPERED",
        family="RETURN_WALL",
        status="ACTIVE",
        hd_ref_sheets=("01_PSC_GAD_Sub/03..05",),
        span_range_m=(0.0, 999.0),
        top_socket="RETURN_WALL_COPING_SLOPE",
        bottom_socket="HEEL_RAFT_VERTICAL_DOWELS",
        description="Raft-Supported Tapered Return Wall (850->450mm) w/ Vertical Heel Cantilever Dowels (`r1..r11`)",
    ),
    "VAR_WING_FLYING_CANTILEVER": VariantCapsule(
        variant_id="VAR_WING_FLYING_CANTILEVER",
        family="RETURN_WALL",
        status="ACTIVE",
        hd_ref_sheets=("04_Composite_Steel/09..10",),
        span_range_m=(0.0, 999.0),
        top_socket="RETURN_WALL_COPING_SLOPE",
        bottom_socket="ABUT_STEM_HORIZONTAL_HANGER_ANCHORS",
        description="Sloped Flying Cantilever Return Wall Anchored into Abutment Stem (`3D-CMP-06`)",
    ),
    "VAR_WING_SPLAYED_30_45": VariantCapsule(
        variant_id="VAR_WING_SPLAYED_30_45",
        family="RETURN_WALL",
        status="ACTIVE",
        hd_ref_sheets=("04_Composite_Steel/09..10",),
        span_range_m=(0.0, 999.0),
        top_socket="RETURN_WALL_COPING_SLOPE",
        bottom_socket="WING_STEPPED_FOOTING_DOWELS",
        description="30 deg / 45 deg Splayed Retaining Wing Wall (`3D-CMP-06`)",
    ),
    "VAR_WING_NONE": VariantCapsule(
        variant_id="VAR_WING_NONE",
        family="RETURN_WALL",
        status="ACTIVE",
        hd_ref_sheets=(),
        span_range_m=(0.0, 999.0),
        top_socket="NONE",
        bottom_socket="NONE",
        description="Omitted Return Wall (Zero concrete & rebar)",
    ),
    "VAR_FND_OPEN_RAFT_TAPERED": VariantCapsule(
        variant_id="VAR_FND_OPEN_RAFT_TAPERED",
        family="FOUNDATION",
        status="ACTIVE",
        hd_ref_sheets=("01_PSC_GAD_Sub/03..05",),
        span_range_m=(0.0, 999.0),
        top_socket="STEM_BASE_STARTER_ZONE",
        bottom_socket="PCC_FOUNDING_LEVEL",
        description="Tapered/Stepped Asymmetric Open Raft Footing (`f1..f7`, `3D-CMP-07`)",
    ),
    "VAR_FND_PILECAP_SINGLE": VariantCapsule(
        variant_id="VAR_FND_PILECAP_SINGLE",
        family="FOUNDATION",
        status="ACTIVE",
        hd_ref_sheets=("04_Composite_Steel/07_11_PileCap",),
        span_range_m=(0.0, 999.0),
        top_socket="STEM_OR_PIER_BASE_STARTER_ZONE",
        bottom_socket="BORED_PILES_TOP_INWARD_HOOKS",
        description="Single Monolithic Pile Cap + NxM Bored Cast-in-Situ Piles (`3D-CMP-07`)",
    ),
    "VAR_FND_PILECAP_SPLIT": VariantCapsule(
        variant_id="VAR_FND_PILECAP_SPLIT",
        family="FOUNDATION",
        status="ACTIVE",
        hd_ref_sheets=("04_Composite_Steel/08_14_SplitPileCap",),
        span_range_m=(0.0, 999.0),
        top_socket="TWIN_COLUMN_STARTER_ZONES",
        bottom_socket="BORED_PILES_TOP_INWARD_HOOKS",
        description="Split / Twin Pile Cap w/ Tie-Beam (Target Wave-3 full 3D capsule; fallback CMP-10)",
    ),
    # --- Unbuilt / Exotic Variants -> Mandatory STOP & ASK Gate (Never Guess Rebar!) ---
    "VAR_ABUT_COUNTERFORT": VariantCapsule("VAR_ABUT_COUNTERFORT", "ABUTMENT", "STOP_AND_ASK", (), (0.0, 999.0), "ABUT_CAP", "RAFT_HEEL", "Counterfort Abutment w/ Triangular Back Ribs (Horizontal Slab Stem Rebar Recipe not yet HD-locked)"),
    "VAR_ABUT_SPILL_THROUGH": VariantCapsule("VAR_ABUT_SPILL_THROUGH", "ABUTMENT", "STOP_AND_ASK", (), (0.0, 999.0), "ABUT_CAP", "PILE_CAP", "Spill-Through Column-Beam Abutment (Column-Beam Joint Recipe not yet HD-locked)"),
    "VAR_PIER_HOLLOW": VariantCapsule("VAR_PIER_HOLLOW", "PIER_SHAFT", "STOP_AND_ASK", (), (0.0, 999.0), "PIER_CAP", "FOUNDATION", "Hollow Cellular Pier Shaft (Inner/Outer Confinement Link Recipe not yet HD-locked)"),
    "VAR_FND_WELL_CAISSON": VariantCapsule("VAR_FND_WELL_CAISSON", "FOUNDATION", "STOP_AND_ASK", (), (0.0, 999.0), "WELL_CAP", "CUTTING_EDGE", "Deep Well Caisson Foundation (`CMP-12` Stop-and-Ask Gate)"),
    "VAR_SUP_PSC_BOX": VariantCapsule("VAR_SUP_PSC_BOX", "SUPERSTRUCTURE", "STOP_AND_ASK", (), (35.0, 120.0), "DECK", "BEARING", "PSC Box Girder (`CMP-13` Stop-and-Ask Gate)"),
    "VAR_SUP_TRUSS": VariantCapsule("VAR_SUP_TRUSS", "SUPERSTRUCTURE", "STOP_AND_ASK", (), (30.0, 110.0), "DECK", "BEARING", "Steel Open-Web Truss Bridge (`CMP-14` Stop-and-Ask Gate)"),
    "VAR_SUP_ARCH": VariantCapsule("VAR_SUP_ARCH", "SUPERSTRUCTURE", "STOP_AND_ASK", (), (30.0, 150.0), "DECK", "BEARING", "Steel/Concrete Arch Bridge (`CMP-14` Stop-and-Ask Gate)"),
    "VAR_SUP_CABLE_STAYED": VariantCapsule("VAR_SUP_CABLE_STAYED", "SUPERSTRUCTURE", "STOP_AND_ASK", (), (60.0, 300.0), "DECK", "PYLON", "Cable-Stayed / Extradosed Bridge (`CMP-15` Stop-and-Ask Gate)"),
}


def resolve_variant_capsule(variant_id: str) -> VariantCapsule | None:
    return VARIANT_CAPSULES.get(str(variant_id or "").strip().upper())


def audit_graph_variants(socket_graph: dict[str, Any]) -> tuple[bool, list[dict[str, str]]]:
    """Audits EVERY span & support variant in `bridge_socket_graph.json`.
    Returns `(all_supported, missing_or_stop_items)` — halts cleanly with ZERO guessed rebar if False!"""
    missing: list[dict[str, str]] = []
    for sp in list(socket_graph.get("spans") or []):
        vid = str(sp.get("variant_id") or "")
        cap = resolve_variant_capsule(vid)
        Ls = float(sp.get("L_c2c_m") or 20.0)
        if cap is None:
            missing.append({"node_id": sp.get("span_id", "SPAN"), "variant_id": vid, "reason": "Unknown variant_id (not registered)"})
        elif cap.status != "ACTIVE":
            missing.append({"node_id": sp.get("span_id", "SPAN"), "variant_id": vid, "reason": f"VARIANT_RECIPE_MISSING_STOP_AND_ASK: {cap.description}"})
        elif not (cap.span_range_m[0] - 2.0 <= Ls <= cap.span_range_m[1] + 2.0):
            missing.append({"node_id": sp.get("span_id", "SPAN"), "variant_id": vid, "reason": f"Span {Ls}m outside validated envelope {cap.span_range_m[0]}..{cap.span_range_m[1]}m"})

    for sup in list(socket_graph.get("supports") or []):
        sid = str(sup.get("support_id") or "SUPPORT")
        vids = dict(sup.get("variant_ids") or {})
        for slot, vid in vids.items():
            if slot == "support_id" or not vid:
                continue
            cap = resolve_variant_capsule(str(vid))
            if cap is None:
                missing.append({"node_id": f"{sid}.{slot}", "variant_id": str(vid), "reason": "Unknown variant_id (not registered)"})
            elif cap.status != "ACTIVE":
                missing.append({"node_id": f"{sid}.{slot}", "variant_id": str(vid), "reason": f"VARIANT_RECIPE_MISSING_STOP_AND_ASK: {cap.description}"})

    return (len(missing) == 0, missing)
