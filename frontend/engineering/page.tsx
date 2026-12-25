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
  { name: "resisting_moment", label: "Resisting moment", unit: "kN·m/m", default: 420 },
  { name: "overturning_moment", label: "Overturning moment", unit: "kN·m/m", default: 180 },
  { name: "resisting_force", label: "Resisting force", unit: "kN/m", default: 95 },
  { name: "driving_force", label: "Driving force", unit: "kN/m", default: 55 },
  { name: "fs_ot_min", label: "Min FS overturning", default: 2.0, step: 0.1 },
  { name: "fs_sl_min", label: "Min FS sliding", default: 1.5, step: 0.1 },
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
          title="Retaining-wall stability"
          code="Overturning + sliding"
          endpoint="/api/geotechnical/retaining-wall/stability"
          fields={WALL_FIELDS}
        />
      </div>
    </section>
  );
}
