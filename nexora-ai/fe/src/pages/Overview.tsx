import { useMutation, useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { api } from "../api";

export function Overview({ ws }: { ws: string }) {
  const stats = useQuery({ queryKey: ["stats", ws], queryFn: () => api<Record<string, number>>(`/dashboard/overview?workspace_id=${ws}`) });
  const feed = useQuery({ queryKey: ["activity", ws], queryFn: () => api<{ action: string; created_at: string }[]>(`/dashboard/activity?workspace_id=${ws}`) });
  if (stats.error) return <p role="alert">{stats.error.message}</p>;
  return (
    <div className="space-y-4">
      <Link to="/my-agents" className="btn inline-block">Create agent</Link>
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {Object.entries(stats.data ?? {}).map(([k, v]) => (
          <div key={k} className="card"><p className="capitalize text-slate-400">{k.replaceAll("_", " ")}</p><p className="text-3xl">{v}</p></div>
        ))}
      </div>
      <div className="card">
        <h2 className="text-lg">Recent activity</h2>
        {feed.isLoading ? <p>Loading…</p> : !feed.data?.length ? <p>No activity yet. Create an agent to start.</p> :
          feed.data.map((a, i) => <p key={i}>{a.action} <span className="text-slate-500">{new Date(a.created_at).toLocaleString()}</span></p>)}
      </div>
    </div>
  );
}

export function Settings() {
  const me = useQuery({ queryKey: ["me"], queryFn: () => api<{ name: string; email: string }>("/users/me") });
  const save = useMutation({ mutationFn: (name: string) => api("/users/me", "PATCH", { name }), onSuccess: () => me.refetch() });
  if (!me.data) return <p>{me.error?.message ?? "Loading…"}</p>;
  return (
    <form className="card max-w-sm space-y-3" onSubmit={(e) => { e.preventDefault(); save.mutate(new FormData(e.currentTarget).get("name") as string); }}>
      <p>{me.data.email}</p>
      <input name="name" aria-label="Name" defaultValue={me.data.name} required maxLength={80} />
      <button className="btn">Save profile</button>
      {save.isSuccess && <p>Profile saved.</p>}
      {save.error && <p role="alert">{save.error.message}</p>}
    </form>
  );
}
