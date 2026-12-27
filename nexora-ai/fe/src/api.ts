const BASE = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1";

export type Tokens = { access_token: string; refresh_token: string };
export type Workspace = { id: string; name: string; kind: string };
export type Template = { name: string; agent_type: string; system_prompt: string };
export type AgentInput = {
  name: string; description: string; agent_type: string; system_prompt: string;
  model_provider: string; model_name: string; temperature: number;
  status: "active" | "inactive"; configuration: Record<string, unknown>;
};
export type Agent = AgentInput & { id: string };

export const tokens = {
  get: (): Tokens | null => JSON.parse(localStorage.getItem("tokens") ?? "null"),
  set: (t: Tokens) => localStorage.setItem("tokens", JSON.stringify(t)),
  clear: () => localStorage.removeItem("tokens"),
};

let refreshing: Promise<boolean> | null = null;
async function refresh() {
  const res = await fetch(`${BASE}/auth/refresh`, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: tokens.get()?.refresh_token ?? "" }),
  });
  if (res.ok) tokens.set(await res.json());
  return res.ok;
}

export async function api<T>(path: string, method = "GET", body?: unknown, retried = false): Promise<T> {
  const t = tokens.get();
  const res = await fetch(BASE + path, {
    method, body: body ? JSON.stringify(body) : undefined,
    headers: { "Content-Type": "application/json", ...(t && { Authorization: `Bearer ${t.access_token}` }) },
  });
  if (res.status === 401 && t && !retried) {
    refreshing ??= refresh().finally(() => (refreshing = null));
    if (await refreshing) return api<T>(path, method, body, true);
    tokens.clear();
    location.assign("/login");
  }
  if (res.status === 204) return undefined as T;
  const data = await res.json();
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : data.detail?.[0]?.msg ?? "Request failed");
  return data;
}
