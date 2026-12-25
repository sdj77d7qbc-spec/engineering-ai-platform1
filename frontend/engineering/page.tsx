"use client";

import { CalcForm, type CalcField } from "@/components/CalcForm";

const BEAM_FIELDS: CalcField[] = [
  {
    name: "standard",
    label: "Standard",
    type: "select",
    default: "ACI318",
    options: [
      { value: "ACI318", label: "ACI 318" },
      { value: "EC2", label: "Eurocode 2 (EN 1992-1-1)" },
    ],
  },
  { name: "b", label: "Width b", unit: "mm", default: 300 },
  { name: "d", label: "Effective depth d", unit: "mm", default: 500 },
  { name: "fc", label: "Concrete f'c / fck", unit: "MPa", default: 30 },
  { name: "fy", label: "Steel fy / fyk", unit: "MPa", default: 500 },
  { name: "mu", label: "Moment Mu / MEd", unit: "kN·m", default: 120 },
];

const TENSION_FIELDS: CalcField[] = [
  {
    name: "standard",
    label: "Standard",
    type: "select",
    default: "AISC360",
    options: [
      { value: "AISC360", label: "AISC 360 (LRFD)" },
      { value: "EC3", label: "Eurocode 3 (EN 1993-1-1)" },
    ],
  },
  { name: "gross_area_mm2", label: "Gross area Ag", unit: "mm²", default: 2000 },
  { name: "net_area_mm2", label: "Net area An", unit: "mm²", default: 1600 },
  { name: "fy", label: "Yield Fy", unit: "MPa", default: 345 },
  { name: "fu", label: "Ultimate Fu", unit: "MPa", default: 450 },
  { name: "pu", label: "Factored load Pu", unit: "kN", default: 500 },
  { name: "u_factor", label: "Shear-lag U", default: 1.0, step: 0.05 },
];

const BEARING_FIELDS: CalcField[] = [
  { name: "width_m", label: "Footing width B", unit: "m", default: 2 },
  { name: "embedment_m", label: "Embedment Df", unit: "m", default: 1 },
  { name: "gamma_kn_m3", label: "Unit weight γ", unit: "kN/m³", default: 18 },
  { name: "c_effective_kpa", label: "Cohesion c'", unit: "kPa", default: 10 },
  { name: "phi_effective_deg", label: "Friction φ'", unit: "°", default: 30 },
  { name: "factor_of_safety", label: "Factor of safety", default: 3 },
  { name: "applied_kpa", label: "Applied pressure", unit: "kPa", default: 200 },
];

const WALL_FIELDS: CalcField[] = [
  { name: "stem_height_m", label: "Stem height", unit: "m", default: 5.5 },
  { name: "base_thickness_m", label: "Base thickness", unit: "m", default: 0.5 },
  { name: "base_width_m", label: "Base width B", unit: "m", default: 4.0 },
  { name: "toe_length_m", label: "Toe length", unit: "m", default: 1.0 },
  { name: "stem_thickness_m", label: "Stem thickness", unit: "m", default: 0.5 },
  { name: "gamma_backfill_kn_m3", label: "Backfill γ", unit: "kN/m³", default: 18 },
  { name: "phi_backfill_deg", label: "Backfill φ'", unit: "°", default: 30 },
  { name: "surcharge_kpa", label: "Surcharge q", unit: "kPa", default: 10 },
  { name: "gamma_concrete_kn_m3", label: "Concrete γ", unit: "kN/m³", default: 24 },
  { name: "base_friction_angle_deg", label: "Base friction δ", unit: "°", default: 30 },
  { name: "base_adhesion_kpa", label: "Base adhesion", unit: "kPa", default: 0 },
  { name: "water_table_height_m", label: "Water table (above base)", unit: "m", default: 0 },
  { name: "allowable_bearing_kpa", label: "Allowable bearing", unit: "kPa", default: 200 },
  { name: "fs_ot_min", label: "Min FS overturning", default: 2.0, step: 0.1 },
  { name: "fs_sl_min", label: "Min FS sliding", default: 1.5, step: 0.1 },
];

// RC design reuses the wall geometry/soil fields plus section-design inputs.
const WALL_RC_FIELDS: CalcField[] = [
  ...WALL_FIELDS.filter((f) => f.name !== "fs_ot_min" && f.name !== "fs_sl_min"),
  {
    name: "design_standard",
    label: "RC standard",
    type: "select",
    default: "ACI318",
    options: [
      { value: "ACI318", label: "ACI 318" },
      { value: "EC2", label: "Eurocode 2" },
    ],
  },
  { name: "fck_mpa", label: "Concrete f'c / fck", unit: "MPa", default: 30 },
  { name: "fy_mpa", label: "Rebar fy", unit: "MPa", default: 500 },
  { name: "cover_mm", label: "Cover", unit: "mm", default: 50 },
  { name: "bar_diameter_mm", label: "Bar diameter", unit: "mm", default: 16 },
  { name: "load_factor", label: "Load factor", default: 1.6, step: 0.05 },
];

export default function Engineering() {
  return (
    <section>
      <h1>Engineering</h1>
      <p>
        Run design calculations against the backend engineering library. Enter
        values and press <strong>Run calculation</strong>.
      </p>
      <p className="calc-disclaimer">
        ⚠️ Simplified preliminary calculations — must be independently verified by
        a licensed engineer against the governing code and National Annex.
      </p>

      <div className="calc-list">
        <CalcForm
          title="RC beam flexural design"
          code="ACI 318 / EN 1992-1-1 — sizes required As"
          endpoint="/api/structural/concrete/beam-flexure"
          fields={BEAM_FIELDS}
        />
        <CalcForm
          title="Steel tension member"
          code="AISC 360 / EN 1993-1-1 — yielding + net-section rupture"
          endpoint="/api/structural/steel/tension-member"
          fields={TENSION_FIELDS}
        />
        <CalcForm
          title="Shallow foundation bearing capacity"
          code="Terzaghi strip footing (drained)"
          endpoint="/api/geotechnical/soil/bearing-capacity"
          fields={BEARING_FIELDS}
        />
        <CalcForm
          title="Cantilever retaining-wall stability"
          code="Rankine — overturning + sliding + bearing"
          endpoint="/api/geotechnical/retaining-wall/stability"
          fields={WALL_FIELDS}
        />
        <CalcForm
          title="Retaining-wall RC design (stem, toe, heel)"
          code="ACI 318 / EN 1992-1-1 — flexure + one-way shear"
          endpoint="/api/structural/retaining-wall/rc-design"
          fields={WALL_RC_FIELDS}
        />
      </div>
    </section>
  );
}
