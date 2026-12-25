/** Minimal typed fetch helper for the backend API. */

export const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function parseError(res: Response): Promise<string> {
  let detail = `HTTP ${res.status}`;
  try {
    const data = await res.json();
    // FastAPI validation errors come back under `detail`.
    detail =
      typeof data.detail === "string"
        ? data.detail
        : JSON.stringify(data.detail ?? data);
  } catch {
    /* non-JSON error body */
  }
  return detail;
}

export async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, { cache: "no-store" });
  if (!res.ok) throw new Error(await parseError(res));
  return (await res.json()) as T;
}

export async function postJson<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(await parseError(res));
  return (await res.json()) as T;
}

export async function del(path: string): Promise<void> {
  const res = await fetch(`${API_URL}${path}`, { method: "DELETE" });
  // 204 No Content on success.
  if (!res.ok) throw new Error(await parseError(res));
}
