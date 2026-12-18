# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`core_3d/rebar_visibility_rules.py`)
Structural Rebar View-Visibility Intelligence Engine (`K-308` — The 3-Tier Visibility Law).

Teaches the skill EXACTLY WHICH rebars belong in EVERY Indian Bridge 2D View:
  - Tier 1 (`PRIMARY_OWNED`): Bold high-contrast pen, full SP:34/Law-3 projection, circular BBS mark bubbles (`○`), scheduled in BBS.
  - Tier 2 (`INTERFACE_ANCHORAGE`): Muted reference pen (`0.15 mm` slate-grey), plain `"REF."` note (NO circular BBS bubble, NEVER double-counted in BBS!).
  - Tier 3 (`SUPPRESSED`): 100% hidden (`0` rebar lines, `0` dots, `0` callouts!) while preserving neighboring concrete outlines for support context!
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class RebarVisibilityPolicy:
    view_role: str
    primary_components: frozenset[str] = field(default_factory=frozenset)      # Tier 1: Bold + Circular BBS Bubble
    interface_components: frozenset[str] = field(default_factory=frozenset)    # Tier 2: Muted Ref Ink + Plain REF Note (No BBS!)
    primary_sub_tags: frozenset[str] | None = None                             # Optional sub_tag filter for Tier 1 (e.g. {"TOP_MAT"} / {"BOT_MAT"})
    interface_roles: frozenset[str] | None = None                              # Optional role whitelist for Tier 2 interface stubs
    interface_note_prefix: str = "REF."
    description: str = ""

    def classify_bar(self, component_id: str, role: str, sub_tag: str = "") -> str:
        """Returns `'PRIMARY'` | `'INTERFACE'` | `'SUPPRESSED'` for ANY 3D rebar in this view!"""
        cid = component_id.upper()
        if cid in self.primary_components:
            if self.primary_sub_tags is not None and sub_tag:
                # Allow bars matching primary_sub_tags OR un-tagged edge bars belonging to the mat (e.g. D5 edge U-bar if allowed)
                if sub_tag.upper() not in self.primary_sub_tags:
                    return "SUPPRESSED"
            return "PRIMARY"
        if cid in self.interface_components:
            if self.interface_roles is not None and role not in self.interface_roles:
                return "SUPPRESSED"
            return "INTERFACE"
        return "SUPPRESSED"


# Canonical 24-View Indian Bridge Rebar Visibility Knowledge Base (IRC:112 / IRC:78 / SP:34 / IStructE / MoRTH)
VIEW_REBAR_POLICIES: dict[str, RebarVisibilityPolicy] = {
    "GAD_CONCRETE_ONLY": RebarVisibilityPolicy(
        view_role="GAD_CONCRETE_ONLY",
        primary_components=frozenset(),
        interface_components=frozenset(),
        description="Concrete-only GA view (HATCH ON, ZERO rebar clutter).",
    ),
    "SUPER_ASSEMBLY_XSEC": RebarVisibilityPolicy(
        view_role="SUPER_ASSEMBLY_XSEC",
        primary_components=frozenset({"GIRDER", "DECK", "BARRIER"}),
        interface_components=frozenset(),
        description="Full superstructure assembly coordination cross-section (Girders + Deck + Barriers).",
    ),
    "GIRDER_ELEV": RebarVisibilityPolicy(
        view_role="GIRDER_ELEV",
        primary_components=frozenset({"GIRDER"}),
        interface_components=frozenset(),
        description="Main Girder elevation: ONLY Girder steel (G1, G1A, G2, G3, S1, S2, S2B); Deck & Diaphragm shown as concrete outlines ONLY!",
    ),
    "GIRDER_XSEC_MID": RebarVisibilityPolicy(
        view_role="GIRDER_XSEC_MID",
        primary_components=frozenset({"GIRDER"}),
        interface_components=frozenset({"DECK"}),
        description="Enlarged Mid-Span Girder cross-section: Girder steel PRIMARY, local Deck slab bars muted INTERFACE REF.",
    ),
    "GIRDER_XSEC_END": RebarVisibilityPolicy(
        view_role="GIRDER_XSEC_END",
        primary_components=frozenset({"GIRDER"}),
        interface_components=frozenset({"DECK"}),
        description="Enlarged End-Block cross-section: End-block steel PRIMARY (G1A auto-absent!), local Deck bars muted INTERFACE REF.",
    ),
    "DECK_TOP_PLAN": RebarVisibilityPolicy(
        view_role="DECK_TOP_PLAN",
        primary_components=frozenset({"DECK"}),
        interface_components=frozenset({"BARRIER"}),
        primary_sub_tags=frozenset({"TOP_MAT"}),
        interface_roles=frozenset({"cb_loop"}),
        description="Deck Top-Mat Plan (Z-Cut UP): ONLY Deck Top Mat (D3, D4, D5) PRIMARY + CB1 NJ starter dots muted INTERFACE REF; ZERO Bot Mat or Girder bars!",
    ),
    "DECK_BOT_PLAN": RebarVisibilityPolicy(
        view_role="DECK_BOT_PLAN",
        primary_components=frozenset({"DECK"}),
        interface_components=frozenset(),
        primary_sub_tags=frozenset({"BOT_MAT"}),
        description="Deck Bottom-Mat Plan (Z-Cut DOWN): ONLY Deck Bottom Mat (D1, D2) PRIMARY over dashed hidden Girders/Diaphragms; ZERO Top Mat or Girder bars!",
    ),
    "DECK_XSEC": RebarVisibilityPolicy(
        view_role="DECK_XSEC",
        primary_components=frozenset({"DECK"}),
        interface_components=frozenset({"GIRDER", "BARRIER"}),
        interface_roles=frozenset({"stirrup_web", "stirrup_end", "cb_loop"}),
        description="Deck Slab cross-section: Deck mats PRIMARY; Girder stirrup top legs & Barrier anchor feet muted INTERFACE REF.",
    ),
    "BARRIER_DETAIL": RebarVisibilityPolicy(
        view_role="BARRIER_DETAIL",
        primary_components=frozenset({"BARRIER"}),
        interface_components=frozenset({"DECK"}),
        description="Enlarged 1:10 NJ Crash Barrier detail: CB1 & CB2 PRIMARY; cantilever Deck mats muted INTERFACE REF proving zero-clash anchorage!",
    ),
    "DIAPHRAGM_ELEV": RebarVisibilityPolicy(
        view_role="DIAPHRAGM_ELEV",
        primary_components=frozenset({"DIAPHRAGM"}),
        interface_components=frozenset({"GIRDER"}),
        interface_roles=frozenset({"main_bot", "curt_bot"}),
        description="Cross-Girder/Diaphragm elevation: Diaphragm bars PRIMARY; Girder bottom bulb bars muted INTERFACE REF.",
    ),
    "DIAPHRAGM_XSEC": RebarVisibilityPolicy(
        view_role="DIAPHRAGM_XSEC",
        primary_components=frozenset({"DIAPHRAGM"}),
        interface_components=frozenset(),
        description="Cross-Girder/Diaphragm cross-section: ONLY Diaphragm steel PRIMARY.",
    ),
    "PSC_CABLE_ELEV": RebarVisibilityPolicy(
        view_role="PSC_CABLE_ELEV",
        primary_components=frozenset({"PT_TENDONS", "END_SPIRALS"}),
        interface_components=frozenset(),
        description="PSC Cable Profile elevation: ONLY Parabolic PT Tendons & Anchor Spirals (zero untensioned clutter!).",
    ),
    "PSC_REBAR_ELEV": RebarVisibilityPolicy(
        view_role="PSC_REBAR_ELEV",
        primary_components=frozenset({"GIRDER"}),
        interface_components=frozenset({"PT_TENDONS"}),
        description="PSC Untensioned Rebar elevation: Girder rebar PRIMARY; PT Tendons dashed INTERFACE REF.",
    ),
    "BOX_BARREL_XSEC": RebarVisibilityPolicy(
        view_role="BOX_BARREL_XSEC",
        primary_components=frozenset({"BOX_BARREL"}),
        interface_components=frozenset(),
        description="Multi-cell RCC Box Culvert barrel section: ONLY Box Barrel steel PRIMARY.",
    ),
    "PIER_CAP_ELEV": RebarVisibilityPolicy(
        view_role="PIER_CAP_ELEV",
        primary_components=frozenset({"PIER_CAP"}),
        interface_components=frozenset({"PIER_SHAFT", "PEDESTAL"}),
        interface_roles=frozenset({"shaft_vert", "ped_starter"}),
        description="Tapered Pier Cap elevation: Pier Cap steel PRIMARY; Pier Shaft vertical starters entering cap & Pedestal dowels muted INTERFACE REF.",
    ),
    "PIER_SHAFT_ELEV": RebarVisibilityPolicy(
        view_role="PIER_SHAFT_ELEV",
        primary_components=frozenset({"PIER_SHAFT"}),
        interface_components=frozenset({"FOUNDATION"}),
        interface_roles=frozenset({"ftg_starter"}),
        description="Pier Shaft elevation: Shaft verticals & confining ties/spirals PRIMARY; Foundation starters muted INTERFACE REF.",
    ),
    "PIER_SHAFT_PLAN": RebarVisibilityPolicy(
        view_role="PIER_SHAFT_PLAN",
        primary_components=frozenset({"PIER_SHAFT"}),
        interface_components=frozenset(),
        description="Pier Shaft horizontal cross-section: ALL vertical dots & closed ties/spirals PRIMARY.",
    ),
    "PEDESTAL_DETAIL": RebarVisibilityPolicy(
        view_role="PEDESTAL_DETAIL",
        primary_components=frozenset({"PEDESTAL"}),
        interface_components=frozenset({"PIER_CAP"}),
        interface_roles=frozenset({"cap_top"}),
        description="Enlarged 1:10 Bearing Pedestal detail: Serpentine mesh & pedestal starters PRIMARY; Pier Cap top bars muted INTERFACE REF.",
    ),
    "ABUTMENT_XSEC": RebarVisibilityPolicy(
        view_role="ABUTMENT_XSEC",
        primary_components=frozenset({"ABUTMENT"}),
        interface_components=frozenset({"FOUNDATION", "APPROACH", "PEDESTAL"}),
        interface_roles=frozenset({"ftg_starter", "approach_dowel", "ped_starter"}),
        description="Abutment cross-section: Earth/Front face, Dirt Wall & Corbel steel PRIMARY; Footing, Pedestal & Approach starters muted INTERFACE REF.",
    ),
    "ABUTMENT_CAP_PLAN": RebarVisibilityPolicy(
        view_role="ABUTMENT_CAP_PLAN",
        primary_components=frozenset({"ABUTMENT"}),
        interface_components=frozenset({"PEDESTAL"}),
        primary_sub_tags=frozenset({"CAP", "DIRT_WALL"}),
        description="Abutment Cap Plan: Cap bars (C1, C2, C5) & Dirt Wall bars PRIMARY.",
    ),
    "PILE_CAP_BOT_PLAN": RebarVisibilityPolicy(
        view_role="PILE_CAP_BOT_PLAN",
        primary_components=frozenset({"PILE_CAP"}),
        interface_components=frozenset({"PILES"}),
        primary_sub_tags=frozenset({"BOT_MAT"}),
        interface_roles=frozenset({"pile_vert"}),
        description="Pile Cap Bottom-Mat Plan (Z-Cut DOWN): Banded Bottom Mats PRIMARY; Pile head bars muted INTERFACE REF; ZERO Top Mat!",
    ),
    "PILE_CAP_TOP_PLAN": RebarVisibilityPolicy(
        view_role="PILE_CAP_TOP_PLAN",
        primary_components=frozenset({"PILE_CAP"}),
        interface_components=frozenset({"PILES"}),
        primary_sub_tags=frozenset({"TOP_MAT"}),
        interface_roles=frozenset({"pile_vert"}),
        description="Pile Cap Top-Mat Plan (Z-Cut UP): Top Mats PRIMARY; ZERO Bottom Mat!",
    ),
    "PILE_CAP_XSEC": RebarVisibilityPolicy(
        view_role="PILE_CAP_XSEC",
        primary_components=frozenset({"PILE_CAP"}),
        interface_components=frozenset({"PILES", "PIER_SHAFT"}),
        interface_roles=frozenset({"pile_vert", "shaft_vert"}),
        description="Pile Cap cross-section: Pile Cap mats & side lacing PRIMARY; Inward 90° Pile hooks & Pier starters muted INTERFACE REF.",
    ),
    "PILE_XSEC_AND_ELEV": RebarVisibilityPolicy(
        view_role="PILE_XSEC_AND_ELEV",
        primary_components=frozenset({"PILES"}),
        interface_components=frozenset({"PILE_CAP"}),
        interface_roles=frozenset({"cap_bot"}),
        description="Bored Pile section & elevation: Pile verticals & helical spiral PRIMARY; Pile Cap bottom mat muted INTERFACE REF.",
    ),
    "OPEN_FOOTING_XSEC": RebarVisibilityPolicy(
        view_role="OPEN_FOOTING_XSEC",
        primary_components=frozenset({"FOUNDATION"}),
        interface_components=frozenset({"ABUTMENT", "PIER_SHAFT"}),
        interface_roles=frozenset({"shaft_vert", "stem_vert"}),
        description="Tapered Open Footing cross-section: Footing bottom/sloped top mats, side lacing & U-chairs PRIMARY.",
    ),
    "OPEN_FOOTING_BOT_PLAN": RebarVisibilityPolicy(
        view_role="OPEN_FOOTING_BOT_PLAN",
        primary_components=frozenset({"FOUNDATION"}),
        interface_components=frozenset(),
        primary_sub_tags=frozenset({"BOT_MAT"}),
        description="Open Footing Bottom-Mat Plan (Z-Cut DOWN): Bottom 2-way grid PRIMARY; ZERO Top Mat!",
    ),
    # ---- PSC I-GIRDER, COMPOSITE STEEL & MONOLITHIC BOX CULVERT ROLES ----
    "PSC_MIDSPAN_XSEC": RebarVisibilityPolicy(
        view_role="PSC_MIDSPAN_XSEC",
        primary_components=frozenset({"PSC_GIRDER", "PT_TENDON"}),
        interface_components=frozenset({"DECK"}),
        interface_roles=frozenset({"deck_bot"}),
        description="PSC I-Girder Mid-Span Section: Web/Bulb/Flange rebar + PT Ducts PRIMARY; Deck slab muted INTERFACE REF.",
    ),
    "PSC_ENDBLOCK_XSEC": RebarVisibilityPolicy(
        view_role="PSC_ENDBLOCK_XSEC",
        primary_components=frozenset({"PSC_GIRDER", "PT_TENDON", "END_BLOCK"}),
        interface_components=frozenset({"DECK"}),
        interface_roles=frozenset({"deck_bot"}),
        description="PSC I-Girder End-Block Section: 4L Stirrups + Bursting Spirals/Grid + PT Cones PRIMARY.",
    ),
    "PSC_CABLE_ELEV": RebarVisibilityPolicy(
        view_role="PSC_CABLE_ELEV",
        primary_components=frozenset({"PT_TENDON", "END_BLOCK", "PSC_GIRDER"}),
        interface_components=frozenset(),
        description="PSC I-Girder Parabolic Cable Profile & End-Block Elevation: PT Ducts + Bursting Spirals + Stirrups PRIMARY.",
    ),
    "STEEL_COMP_XSEC": RebarVisibilityPolicy(
        view_role="STEEL_COMP_XSEC",
        primary_components=frozenset({"DECK", "BARRIER", "SHEAR_STUD", "STEEL_GIRDER"}),
        interface_components=frozenset(),
        description="Composite Steel Plate Girder Cross-Section: Welded Steel Plates + K-Bracing + Shear Studs + Cambered RCC Deck PRIMARY.",
    ),
    "STEEL_COMP_ELEV": RebarVisibilityPolicy(
        view_role="STEEL_COMP_ELEV",
        primary_components=frozenset({"STEEL_GIRDER", "SHEAR_STUD"}),
        interface_components=frozenset({"DECK"}),
        interface_roles=frozenset({"deck_bot"}),
        description="Composite Steel Girder Elevation: Plate Girder + Web Stiffeners + Splice + Shear Studs PRIMARY; Deck muted REF.",
    ),
    "BOX_CULVERT_XSEC": RebarVisibilityPolicy(
        view_role="BOX_CULVERT_XSEC",
        primary_components=frozenset({"BOX_CULVERT"}),
        interface_components=frozenset(),
        description="Monolithic RCC Box Culvert Cross-Section: Outer/Inner Portal Frame Bars + 45° Corner Haunch Diagonals + Distribution Dots PRIMARY.",
    ),
    "BOX_CULVERT_LONG": RebarVisibilityPolicy(
        view_role="BOX_CULVERT_LONG",
        primary_components=frozenset({"BOX_CULVERT"}),
        interface_components=frozenset(),
        description="Monolithic RCC Box Culvert Longitudinal Section: Distribution Bars + Wall/Slab Main Cuts PRIMARY.",
    ),
}


def resolve_view_rebar_policy(view_role: str | None) -> RebarVisibilityPolicy | None:
    """Returns the canonical 3-Tier Rebar Visibility Policy for any standard bridge `view_role`."""
    if not view_role:
        return None
    return VIEW_REBAR_POLICIES.get(view_role.upper())
