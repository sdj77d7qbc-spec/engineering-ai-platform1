"use client";

import { CalcForm, type CalcField } from "@/components/CalcForm";

const BEAM_FIELDS: CalcField[] = [
  { name: "b", label: "Width b", unit: "mm", default: 300 },
  { name: "d", label: "Effective depth d", unit: "mm", default: 450 },
  { name: "fc", label: "Concrete f'c", unit: "MPa", default: 30 },
  { name: "fy", label: "Steel fy", unit: "MPa", default: 420 },
  { name: "as_provided", label: "Steel area As", unit: "mm²", default: 1200 },
  { name: "mu", label: "Factored moment Mu", unit: "kN·m", default: 150 },
  { name: "phi", label: "φ factor", default: 0.9, step: 0.05 },
];

const TENSION_FIELDS: CalcField[] = [
  { name: "ag", label: "Gross area Ag", unit: "mm²", default: 5000 },
  { name: "fy", label: "Yield Fy", unit: "MPa", default: 350 },
  { name: "pu", label: "Factored load Pu", unit: "kN", default: 1400 },
  { name: "phi", label: "φ factor", default: 0.9, step: 0.05 },
];

const BEARING_FIELDS: CalcField[] = [
  { name: "c", label: "Cohesion c", unit: "kPa", default: 10 },
  { name: "surcharge", label: "Surcharge q", unit: "kPa", default: 20 },
  { name: "gamma", label: "Unit weight γ", unit: "kN/m³", default: 18 },
  { name: "b", label: "Footing width B", unit: "m", default: 2 },
  { name: "phi_deg", label: "Friction angle φ", unit: "°", default: 30 },
  { name: "fs", label: "Factor of safety", default: 3 },
  { name: "applied", label: "Applied pressure", unit: "kPa", default: 250 },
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
        a licensed engineer against the governing code.
      </p>

      <div className="calc-list">
        <CalcForm
          title="Concrete beam flexure"
          code="ACI 318"
          endpoint="/api/structural/concrete/beam-flexure"
          fields={BEAM_FIELDS}
        />
        <CalcForm
          title="Steel tension member"
          code="AISC 360 — gross-section yielding"
          endpoint="/api/structural/steel/tension-member"
          fields={TENSION_FIELDS}
        />
        <CalcForm
          title="Shallow foundation bearing capacity"
          code="Terzaghi"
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
