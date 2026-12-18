# -*- coding: utf-8 -*-
"""bridge-gfc-suite v4.0 (`core_3d`) — Component-Owned 3D Concrete & Cover-Cage Rebar Core Engine."""
from .rebar_visibility_rules import (
    RebarVisibilityPolicy,
    VIEW_REBAR_POLICIES,
    resolve_view_rebar_policy,
)
from .rebar_engine_3d import (
    ConcreteSolid3D,
    RebarBar3D,
    RebarGroupMeta3D,
    BridgeAssembly3D,
    build_bbs_summary,
    compute_zone_stations,
    fillet_polygon_2d,
    make_cambered_deck_transverse_bar_yz,
    make_longitudinal_bar_x,
    make_nj_barrier_loop_yz,
    make_single_poly_rect_stirrup_135,
    mandrel_bend_radius,
    offset_polygon_inward,
    verify_3d_containment_and_clashes,
)
