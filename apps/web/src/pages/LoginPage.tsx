import { FormEvent, useState } from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const demos = [
  ["System admin", "admin@rental.local"],
  ["Branch manager", "branch@rental.local"],
  ["Fleet manager", "fleet@rental.local"],
  ["Finance officer", "finance@rental.local"],
  ["Driver", "driver@rental.local"],
  ["Customer", "customer@rental.local"],
  ["Auditor", "auditor@rental.local"],
];

export function LoginPage() {
  const { user, login } = useAuth();
  const [email, setEmail] = useState("admin@rental.local");
  const [password, setPassword] = useState("Demo@123");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  if (user) return <Navigate to="/" replace />;

  async function submit(event: FormEvent) {
    event.preventDefault(); setBusy(true); setError("");
    try { await login(email, password); }
    catch (err) { setError(err instanceof Error ? err.message : "Login failed"); }
    finally { setBusy(false); }
  }

  return (
    <div className="login-page">
      <section className="login-visual">
        <div className="login-brand"><span className="brand-mark">FC</span> FleetCore Enterprise</div>
        <div className="hero-copy"><p className="eyebrow">One platform. Every vehicle.</p><h1>Run your entire rental operation with confidence.</h1><p>Bookings, fleet, branches, drivers, payments, inspections, maintenance, claims and analytics—all controlled through enterprise RBAC.</p></div>
        <div className="visual-card-grid"><div>12 vehicle categories</div><div>14 operational domains</div><div>13 seeded roles</div><div>Full audit history</div></div>
      </section>
      <section className="login-panel">
        <form className="login-card" onSubmit={submit}>
          <div><p className="eyebrow">Secure access</p><h2>Welcome back</h2><p>Use any seeded account to explore role-based dashboards.</p></div>
          <label>Email<input value={email} onChange={(e) => setEmail(e.target.value)} type="email" /></label>
          <label>Password<input value={password} onChange={(e) => setPassword(e.target.value)} type="password" /></label>
          {error && <div className="alert">{error}</div>}
          <button className="primary-button" disabled={busy}>{busy ? "Signing in…" : "Sign in"}</button>
          <div className="demo-box"><strong>Demo accounts</strong><p>Password for every account: <code>Demo@123</code></p><div className="demo-list">{demos.map(([label, value]) => <button type="button" onClick={() => setEmail(value)} key={value}><span>{label}</span><small>{value}</small></button>)}</div></div>
        </form>
      </section>
    </div>
  );
}
