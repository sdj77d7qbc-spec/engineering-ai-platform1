"use client";

import { useState } from "react";
import { postJson } from "@/lib/api";

export type CalcField = {
  name: string;
  label: string;
  unit?: string;
  default?: number | string;
  step?: number;
  type?: "number" | "text" | "select";
  options?: { value: string; label: string }[];
};

type Props = {
  title: string;
  code: string;
  endpoint: string;
  fields: CalcField[];
};

const UNIT_SUFFIXES: [string, string][] = [
  ["_kn_m3", " (kN/m³)"],
  ["_mm2", " (mm²)"],
  ["_knm", " (kN·m)"],
  ["_kpa", " (kPa)"],
  ["_kn", " (kN)"],
  ["_mm", " (mm)"],
  ["_m3", " (m³)"],
  ["_deg", " (°)"],
  ["_m", " (m)"],
];

function prettyKey(key: string): string {
  let k = key;
  for (const [suffix, rep] of UNIT_SUFFIXES) {
    if (k.endsWith(suffix)) {
      k = k.slice(0, -suffix.length) + rep;
      break;
    }
  }
  k = k
    .replace(/_/g, " ")
    .replace(/\bas\b/gi, "As")
    .replace(/\bnc\b/gi, "Nc")
    .replace(/\bnq\b/gi, "Nq")
    .replace(/\bngamma\b/gi, "Nγ");
  return k.charAt(0).toUpperCase() + k.slice(1);
}

function Badge({ ok, text }: { ok: boolean; text: string }) {
  return <span className={ok ? "badge badge-ok" : "badge badge-bad"}>{text}</span>;
}

function renderValue(key: string, value: unknown) {
  if (value === null || value === undefined) return "—";
  if (typeof value === "boolean") {
    return <Badge ok={value} text={/adequate|^ok_|_ok$|within_/.test(key) ? (value ? "PASS" : "FAIL") : String(value)} />;
  }
  if (key === "status" && typeof value === "string") {
    return <Badge ok={value.toUpperCase() === "PASS"} text={value} />;
  }
  return String(value);
}

function ResultTable({ data }: { data: Record<string, unknown> }) {
  return (
    <table className="calc-result">
      <tbody>
        {Object.entries(data)
          .filter(([k]) => k !== "assumptions")
          .map(([k, v]) =>
            v && typeof v === "object" && !Array.isArray(v) ? (
              <tr key={k}>
                <th>{prettyKey(k)}</th>
                <td>
                  <ResultTable data={v as Record<string, unknown>} />
                </td>
              </tr>
            ) : (
              <tr key={k}>
                <th>{prettyKey(k)}</th>
                <td>{renderValue(k, v)}</td>
              </tr>
            ),
          )}
      </tbody>
    </table>
  );
}

export function CalcForm({ title, code, endpoint, fields }: Props) {
  const [values, setValues] = useState<Record<string, string>>(
    Object.fromEntries(fields.map((f) => [f.name, f.default?.toString() ?? ""])),
  );
  const [result, setResult] = useState<Record<string, unknown> | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const payload = Object.fromEntries(
        fields.map((f) => {
          const raw = values[f.name];
          if (f.type === "select" || f.type === "text") return [f.name, raw];
          return [f.name, raw === "" ? 0 : Number(raw)];
        }),
      );
      setResult(await postJson<Record<string, unknown>>(endpoint, payload));
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }

  const assumptions = Array.isArray(result?.assumptions)
    ? (result!.assumptions as string[])
    : null;

  return (
    <article className="calc-card">
      <header className="calc-head">
        <h2>{title}</h2>
        <span className="calc-code">{code}</span>
      </header>

      <form onSubmit={onSubmit}>
        <div className="calc-grid">
          {fields.map((f) => (
            <label key={f.name} className="calc-field">
              <span>
                {f.label}
                {f.unit ? ` (${f.unit})` : ""}
              </span>
              {f.type === "select" ? (
                <select
                  value={values[f.name]}
                  onChange={(e) => setValues((v) => ({ ...v, [f.name]: e.target.value }))}
                >
                  {f.options?.map((o) => (
                    <option key={o.value} value={o.value}>
                      {o.label}
                    </option>
                  ))}
                </select>
              ) : (
                <input
                  type={f.type === "text" ? "text" : "number"}
                  step={f.type === "text" ? undefined : (f.step ?? "any")}
                  value={values[f.name]}
                  onChange={(e) => setValues((v) => ({ ...v, [f.name]: e.target.value }))}
                  required
                />
              )}
            </label>
          ))}
        </div>
        <button type="submit" disabled={loading}>
          {loading ? "Calculating…" : "Run calculation"}
        </button>
      </form>

      {error && <p className="calc-error">Error: {error}</p>}

      {result && (
        <>
          <ResultTable data={result} />
          {assumptions && (
            <details className="calc-assumptions">
              <summary>Assumptions &amp; limitations ({assumptions.length})</summary>
              <ul>
                {assumptions.map((a, i) => (
                  <li key={i}>{a}</li>
                ))}
              </ul>
            </details>
          )}
        </>
      )}
    </article>
  );
}
