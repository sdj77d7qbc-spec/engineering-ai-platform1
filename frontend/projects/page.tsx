"use client";

import { useCallback, useEffect, useState } from "react";
import { del, getJson, postJson } from "@/lib/api";

type Project = {
  id: number;
  name: string;
  client: string;
  description: string;
};

const EMPTY_FORM = { name: "", client: "", description: "" };

export default function Projects() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [form, setForm] = useState({ ...EMPTY_FORM });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      setProjects(await getJson<Project[]>("/api/projects"));
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  async function onCreate(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      const created = await postJson<Project>("/api/projects", form);
      setProjects((prev) => [...prev, created]);
      setForm({ ...EMPTY_FORM });
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setSaving(false);
    }
  }

  async function onDelete(id: number) {
    setError(null);
    const prev = projects;
    setProjects((p) => p.filter((x) => x.id !== id)); // optimistic
    try {
      await del(`/api/projects/${id}`);
    } catch (err) {
      setProjects(prev); // roll back
      setError(err instanceof Error ? err.message : String(err));
    }
  }

  return (
    <section>
      <h1>Projects</h1>
      <p>
        Manage engineering projects. Backed by <code>/api/projects</code>.
      </p>

      <form className="proj-form" onSubmit={onCreate}>
        <div className="proj-form-grid">
          <label className="calc-field">
            <span>Name *</span>
            <input
              type="text"
              value={form.name}
              onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
              placeholder="Riverside Bridge"
              required
            />
          </label>
          <label className="calc-field">
            <span>Client</span>
            <input
              type="text"
              value={form.client}
              onChange={(e) => setForm((f) => ({ ...f, client: e.target.value }))}
              placeholder="City DOT"
            />
          </label>
          <label className="calc-field proj-desc">
            <span>Description</span>
            <input
              type="text"
              value={form.description}
              onChange={(e) =>
                setForm((f) => ({ ...f, description: e.target.value }))
              }
              placeholder="Two-span steel girder bridge"
            />
          </label>
        </div>
        <button type="submit" disabled={saving}>
          {saving ? "Adding…" : "Add project"}
        </button>
      </form>

      {error && <p className="calc-error">Error: {error}</p>}

      {loading ? (
        <p>Loading…</p>
      ) : projects.length === 0 ? (
        <p className="proj-empty">No projects yet. Add one above.</p>
      ) : (
        <table className="proj-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Name</th>
              <th>Client</th>
              <th>Description</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {projects.map((p) => (
              <tr key={p.id}>
                <td>{p.id}</td>
                <td>{p.name}</td>
                <td>{p.client || "—"}</td>
                <td>{p.description || "—"}</td>
                <td>
                  <button
                    type="button"
                    className="proj-del"
                    onClick={() => onDelete(p.id)}
                    aria-label={`Delete ${p.name}`}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
