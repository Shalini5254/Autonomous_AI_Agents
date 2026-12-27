import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, Agent, AgentInput, Template } from "../api";

const blank: AgentInput = { name: "", description: "", agent_type: "custom", system_prompt: "", model_provider: "anthropic", model_name: "claude-sonnet-5-6", temperature: 0.7, status: "inactive", configuration: {} };

export default function Agents({ ws }: { ws: string }) {
  const qc = useQueryClient();
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [form, setForm] = useState<AgentInput & { id?: string }>(blank);
  const agents = useQuery({
    queryKey: ["agents", ws, search, status],
    queryFn: () => api<Agent[]>(`/agents?workspace_id=${ws}&search=${encodeURIComponent(search)}${status && `&status=${status}`}`),
  });
  const templates = useQuery({ queryKey: ["templates"], queryFn: () => api<Template[]>("/agent-templates") });
  const done = () => qc.invalidateQueries();
  const save = useMutation({
    mutationFn: () => {
      const body = Object.fromEntries(Object.keys(blank).map((k) => [k, form[k as keyof AgentInput]]));
      return form.id ? api(`/agents/${form.id}`, "PATCH", body) : api(`/agents?workspace_id=${ws}`, "POST", body);
    },
    onSuccess: () => { setForm(blank); done(); },
  });
  const change = useMutation({
    mutationFn: ({ id, method, body }: { id: string; method: string; body?: unknown }) => api(`/agents/${id}`, method, body),
    onSuccess: done,
  });
  const field = (k: "name" | "description" | "agent_type" | "model_provider" | "model_name", label: string) => (
    <label>{label}<input value={form[k]} onChange={(e) => setForm({ ...form, [k]: e.target.value })} /></label>
  );
  const ready = form.name.trim() && form.agent_type.trim() && form.system_prompt.trim() && form.model_provider.trim() && form.model_name.trim();
  const error = agents.error ?? save.error ?? change.error;
  return (
    <div className="space-y-4">
      <form className="card grid gap-3 md:grid-cols-2" onSubmit={(e) => { e.preventDefault(); save.mutate(); }}>
        <label className="md:col-span-2">Template
          <select value="" onChange={(e) => { const t = templates.data?.find((x) => x.name === e.target.value); if (t) setForm({ ...form, ...t }); }}>
            <option value="">Choose a template</option>
            {templates.data?.map((t) => <option key={t.name}>{t.name}</option>)}
          </select>
        </label>
        {field("name", "Name")}{field("description", "Description")}{field("agent_type", "Type")}
        {field("model_provider", "Model provider")}{field("model_name", "Model")}
        <label>Temperature (0 to 1)<input type="number" min={0} max={1} step={0.1} value={form.temperature} onChange={(e) => setForm({ ...form, temperature: Number(e.target.value) })} /></label>
        <label className="md:col-span-2">System prompt<textarea rows={4} value={form.system_prompt} onChange={(e) => setForm({ ...form, system_prompt: e.target.value })} /></label>
        <div className="flex gap-2">
          <button className="btn" disabled={!ready || save.isPending}>{form.id ? "Save changes" : "Create agent"}</button>
          {form.id && <button type="button" onClick={() => setForm(blank)}>Cancel</button>}
        </div>
      </form>
      <div className="flex gap-2">
        <input placeholder="Search agents" value={search} onChange={(e) => setSearch(e.target.value)} />
        <select className="max-w-40" aria-label="Status" value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="">All</option><option value="active">Active</option><option value="inactive">Inactive</option>
        </select>
      </div>
      {error && <p role="alert" className="text-red-400">{error.message}</p>}
      {agents.isLoading && <p>Loading…</p>}
      {agents.data?.length === 0 && <p>No agents found.</p>}
      {agents.data?.map((a) => (
        <div key={a.id} className="card flex flex-wrap items-center gap-3">
          <div className="flex-1"><b>{a.name}</b><p className="text-slate-400">{a.agent_type}, {a.status}</p></div>
          <button onClick={() => setForm(a)}>Edit</button>
          <button onClick={() => change.mutate({ id: a.id, method: "PATCH", body: { status: a.status === "active" ? "inactive" : "active" } })}>{a.status === "active" ? "Deactivate" : "Activate"}</button>
          <button onClick={() => { setForm(blank); change.mutate({ id: a.id, method: "DELETE" }); }}>Delete</button>
        </div>
      ))}
    </div>
  );
}
