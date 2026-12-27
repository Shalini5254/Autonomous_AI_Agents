import { FormEvent, useState } from "react";
import { api, tokens, Tokens } from "../api";

export default function Login() {
  const [register, setRegister] = useState(false);
  const [error, setError] = useState("");
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(e.currentTarget));
    try {
      tokens.set(await api<Tokens>(`/auth/${register ? "register" : "login"}`, "POST", body));
      location.assign("/overview");
    } catch (err) {
      setError((err as Error).message);
    }
  }
  return (
    <form onSubmit={submit} className="card mx-auto mt-24 max-w-sm space-y-3">
      <h1 className="text-2xl font-semibold">{register ? "Create your account" : "Sign in to NEXORA AI"}</h1>
      {register && <input name="name" placeholder="Name" required maxLength={80} />}
      <input name="email" type="email" placeholder="Email" required />
      <input name="password" type="password" placeholder="Password (10+ characters)" required minLength={10} />
      {error && <p role="alert" className="text-red-400">{error}</p>}
      <button className="btn w-full">{register ? "Create account" : "Sign in"}</button>
      <button type="button" className="underline" onClick={() => { setRegister(!register); setError(""); }}>
        {register ? "I already have an account" : "Create an account"}
      </button>
    </form>
  );
}
