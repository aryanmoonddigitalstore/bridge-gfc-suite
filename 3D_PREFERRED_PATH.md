# Preferred Future Path: 3D-to-2D Plane-Cut Engine (v4.0)

The current production path is the v3.1 Draftsman Component Architecture (`CMP-01..11`).

**Preferred path for all new work and future versions:**

Read and follow `3D_TO_2D_CONVERSION_RULEBOOK.md`.

Key advantages already specified there:
- Explicit cut-plane + look direction + depth for every view
- Strict component ownership (prefixed layers / groups) so deleting a component leaves zero orphan geometry
- Mathematical 4-case rebar projection matrix (ALL dots fully visible when piercing, range arrows only when appropriate)
- OpenCASCADE HLR + section extraction
- 3-way parity: 3D model ↔ 2D views ↔ BBS ↔ BOQ

When a 3D model (or design-line handover with 3D geometry) is available, prefer the plane-cut engine over pure 2D construction.

The existing 2D draftsman components remain the reliable, fully-tested fallback.
