"use client";

import { useState } from "react";
import { postJson } from "@/lib/api";

export type CalcField = {
  name: string;
  label: string;
  unit?: string;
  default?: number;
  step?: number;
};

type Props = {
  title: string;
  code: string;
  endpoint: string;
  fields: CalcField[];
};

function prettyKey(key: string): string {
  return key
    .replace(/_/g, " ")
    .replace(/\bkpa\b/i, "kPa")
    .replace(/\bkn m\b/i, "kN·m")
    .replace(/\bkn\b/i, "kN")
    .replace(/\bmm\b/i, "mm")
    .replace(/^./, (c) => c.toUpperCase());
}

function isPassFlag(key: string): boolean {
  return /adequate|^ok_|_ok$/.test(key);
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
        Object.entries(values).map(([k, v]) => [k, v === "" ? 0 : Number(v)]),
      );
      const data = await postJson<Record<string, unknown>>(endpoint, payload);
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }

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
              <input
                type="number"
                step={f.step ?? "any"}
                value={values[f.name]}
                onChange={(e) =>
                  setValues((v) => ({ ...v, [f.name]: e.target.value }))
                }
                required
              />
            </label>
          ))}
        </div>
        <button type="submit" disabled={loading}>
          {loading ? "Calculating…" : "Run calculation"}
        </button>
      </form>

      {error && <p className="calc-error">Error: {error}</p>}

      {result && (
        <table className="calc-result">
          <tbody>
            {Object.entries(result).map(([k, v]) => (
              <tr key={k}>
                <th>{prettyKey(k)}</th>
                <td>
                  {typeof v === "boolean" ? (
                    <span className={v ? "badge badge-ok" : "badge badge-bad"}>
                      {isPassFlag(k)
                        ? v
                          ? "PASS"
                          : "FAIL"
                        : String(v)}
                    </span>
                  ) : (
                    String(v)
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </article>
  );
}
