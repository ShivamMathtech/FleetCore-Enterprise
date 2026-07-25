import { useEffect, useState } from "react";
import { api, humanize, money } from "../lib/api";
import type { DashboardData } from "../types";
import { PageHeader } from "../components/PageHeader";
import { useAuth } from "../context/AuthContext";

export function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const { user } = useAuth();
  useEffect(() => { api<DashboardData>("/dashboard").then(setData); }, []);
  const cards = data?.cards || {};
  const cardItems = [
    ["Total fleet", cards.vehicles ?? 0, "◆"],
    ["Available now", cards.availableVehicles ?? 0, "✓"],
    ["Active bookings", cards.activeBookings ?? 0, "▣"],
    ["Customers", cards.customers ?? 0, "◉"],
    ["Open maintenance", cards.openMaintenance ?? 0, "⚙"],
    ["Net payments", money(cards.revenue ?? 0), "₹"],
  ];
  return (
    <>
      <PageHeader title={`Good day, ${user?.full_name.split(" ")[0]}`} subtitle="Here is the live operational view for your permitted scope." action={<div className="live-badge"><span /> Live system</div>} />
      <div className="stat-grid">{cardItems.map(([label, value, icon]) => <article className="stat-card" key={label}><div className="stat-icon">{icon}</div><div><p>{label}</p><strong>{value}</strong></div></article>)}</div>
      <div className="dashboard-grid">
        <section className="panel"><div className="panel-title"><div><h2>Fleet readiness</h2><p>Current vehicle lifecycle distribution</p></div></div><div className="metric-list">{data?.fleetStatus.map((row) => <div key={row.status}><span>{humanize(row.status)}</span><div className="bar"><i style={{ width: `${Math.max(4, (row.count / Math.max(1, cards.vehicles)) * 100)}%` }} /></div><strong>{row.count}</strong></div>)}</div></section>
        <section className="panel"><div className="panel-title"><div><h2>Booking pipeline</h2><p>Reservations across their operational stages</p></div></div><div className="pipeline">{data?.bookingStatus.map((row) => <div key={row.status}><span className="pipeline-dot" /><div><strong>{humanize(row.status)}</strong><small>{row.count} booking{row.count === 1 ? "" : "s"}</small></div></div>)}</div></section>
      </div>
      <section className="panel role-panel"><div><p className="eyebrow">Current access profile</p><h2>{humanize(user?.role || "")}</h2><p>The navigation is generated from your backend permission list. Restricted modules are not rendered and direct API access is blocked with HTTP 403.</p></div><div className="security-orb">RBAC</div></section>
    </>
  );
}
