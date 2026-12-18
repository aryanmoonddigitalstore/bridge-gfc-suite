# Bridge-Type Precaution File: Mixed Multi-Span, PSC Box & Box Culvert (`BRIDGE_MIXED_MULTISPAN_AND_SPECIAL.md`)

> **Read BEFORE generating ANY Mixed 2+/3+ Bridge-Type Multi-Span, PSC Box Girder (`BOX`), or RCC Box Culvert (`BOXB`) drawing.**

---

## P-MIX-01: Stepped Transition Pier Cap & Dual Bearing Seats
- **Mandatory Prevention:**
  1. Never flatten two adjacent spans of different structural depths (`D_left != D_right`) onto one horizontal pier seat!
  2. When `|z_soffit_L - z_soffit_R| >= 50 mm`, draw a true **stepped transition pier cap** with exact left seat RL (`z_cap_top_left_m`), right seat RL (`z_cap_top_right_m`), explicit step drop dimension (`step_drop_mm`), and independent left/right pedestal heights & bearings.
  3. Label each span independently above the crash barrier (`SPAN 1: TBEAM ...`, `SPAN 2: SPLATE ...`).

## P-BOX-01: RCC Box Culvert (`BOXB`) Corner Haunches & Earth Cushion
- **Mandatory Prevention:**
  1. Always draw `300×300 mm` 45° internal corner haunches (`box_culvert_haunches = true`) at all 4 corners of every barrel cell with diagonal haunch bars (`IS:2502`).
  2. Distinguish earth-cushion top fill (if buried) vs direct-traffic wearing coat (`65 mm`) and show wing wall return + cutoff/curtain walls (`1.5–2.0 m` below invert) + apron pitching!
