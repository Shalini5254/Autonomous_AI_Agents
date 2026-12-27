import { useState } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Navigate, NavLink, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider, useMutation, useQuery } from "@tanstack/react-query";
import { api, tokens, Workspace } from "./api";
import Login from "./pages/Login";
import Agents from "./pages/Agents";
import { Overview, Settings } from "./pages/Overview";
import "./index.css";

const client = new QueryClient();
const PLANNED = ["Agent Teams", "Workflows", "Projects", "Knowledge Base", "Integrations", "Marketplace", "Execution History", "Analytics"];
const path = (label: string) => "/" + label.toLowerCase().replaceAll(" ", "-");

function Shell() {
  const list = useQuery({ queryKey: ["workspaces"], queryFn: () => api<Workspace[]>("/workspaces") });
  const [chosen, setChosen] = useState("");
  const [name, setName] = useState("");
  const ws = chosen || list.data?.[0]?.id;
  const create = useMutation({
    mutationFn: () => api<Workspace>("/workspaces", "POST", { name }),
    onSuccess: async (w) => { await list.refetch(); setChosen(w.id); setName(""); },
  });
  async function logout() {
    await api("/auth/logout", "POST", { refresh_token: tokens.get()?.refresh_token }).catch(() => {});
    tokens.clear();
    location.assign("/login");
  }
  if (!tokens.get()) return <Navigate to="/login" />;
  if (list.error) return <p className="p-6" role="alert">{list.error.message}</p>;
  if (!ws) return <p className="p-6">Loading workspace…</p>;
  return (
    <div className="min-h-screen md:flex">
      <nav className="flex flex-wrap gap-1 border-slate-800 p-3 md:w-56 md:flex-col md:border-r">
        <b className="p-2 text-violet-400">NEXORA AI</b>
        {["Overview", "My Agents", ...PLANNED, "Settings"].map((l) => (
          <NavLink key={l} to={path(l)} className={({ isActive }) => `rounded px-3 py-2 ${isActive ? "bg-violet-600" : "hover:bg-slate-800"}`}>{l}</NavLink>
        ))}
        <button className="px-3 py-2 text-left" onClick={logout}>Sign out</button>
      </nav>
      <main className="flex-1 space-y-4 p-6">
        <div className="flex flex-wrap gap-2">
          <select className="max-w-xs" aria-label="Workspace" value={ws} onChange={(e) => setChosen(e.target.value)}>
            {list.data!.map((w) => <option key={w.id} value={w.id}>{w.name}</option>)}
          </select>
          <input className="max-w-xs" placeholder="New organization name" value={name} onChange={(e) => setName(e.target.value)} />
          <button className="btn" disabled={!name.trim() || create.isPending} onClick={() => create.mutate()}>Create workspace</button>
        </div>
        {create.error && <p role="alert">{create.error.message}</p>}
        <Routes>
          <Route path="/overview" element={<Overview ws={ws} />} />
          <Route path="/my-agents" element={<Agents key={ws} ws={ws} />} />
          <Route path="/settings" element={<Settings />} />
          {PLANNED.map((l) => <Route key={l} path={path(l)} element={<div className="card"><h1 className="text-xl">{l}</h1><p>Planned for a later phase.</p></div>} />)}
          <Route path="*" element={<Navigate to="/overview" />} />
        </Routes>
      </main>
    </div>
  );
}

createRoot(document.getElementById("root")!).render(
  <QueryClientProvider client={client}>
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/*" element={<Shell />} />
      </Routes>
    </BrowserRouter>
  </QueryClientProvider>,
);
