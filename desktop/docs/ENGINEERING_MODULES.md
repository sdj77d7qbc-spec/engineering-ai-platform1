# Engineering calculation modules in 0.2.0

All calculations are deterministic Python functions and return explicit assumptions. Inputs are SI-consistent per module docstrings. These are limited preliminary checks and must not be treated as complete code design.

## Structural

- `engineering.structural.rc_beam.design_rectangular_beam`: singly-reinforced rectangular beam flexural sizing for a simplified ACI 318 stress-block/strain approach or EN 1992-1-1 rectangular block approach. Outputs required/provided As, moment resistance, utilization and assumptions.
- `engineering.structural.steel_tension.design_tension_member`: gross-section yielding and net-section rupture only for AISC 360 LRFD or EN 1993-1-1 tension member resistance.

## Geotechnical

- `engineering.geotechnical.bearing_capacity.terzaghi_strip_footing`: simplified drained effective-stress Terzaghi strip-footing bearing capacity (with a stated approximate Nγ factor convention).

## Deliberate exclusions

No full code compliance is claimed. Not included: shear, torsion, deflection, crack control, development/anchorage, bar spacing, seismic detailing, steel block shear/connection design, buckling, eccentric/inclined loading, layered soil, groundwater correction, settlement, consolidation, global stability, basal heave, seepage, soil-structure interaction or staged excavation analysis.

Before engineering use, verify against the adopted code edition and National Annex, validate with independent hand calculations and published benchmark examples, add code-clause traceability, and obtain qualified engineer review. Defaults are visible and must be confirmed for each project.
