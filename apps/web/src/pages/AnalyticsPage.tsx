import { useEffect, useState } from "react";
import { api, humanize, money } from "../lib/api";
import { PageHeader } from "../components/PageHeader";

type Analytics = { revenueByType: { type: string; amount: number }[]; bookingsByModel: { model: string; count: number }[] };
export function AnalyticsPage() {
  const [data, setData] = useState<Analytics | null>(null); useEffect(() => { api<Analytics>("/analytics/overview").then(setData); }, []);
  return <><PageHeader title="Business analytics" subtitle="A concise management view of revenue composition and rental demand." /><div className="dashboard-grid"><section className="panel"><h2>Revenue by type</h2><div className="analytics-list">{data?.revenueByType.map((r) => <div key={r.type}><span>{humanize(r.type)}</span><strong>{money(r.amount)}</strong></div>)}</div></section><section className="panel"><h2>Bookings by rental model</h2><div className="analytics-list">{data?.bookingsByModel.map((r) => <div key={r.model}><span>{humanize(r.model)}</span><strong>{r.count}</strong></div>)}</div></section></div></>;
}
