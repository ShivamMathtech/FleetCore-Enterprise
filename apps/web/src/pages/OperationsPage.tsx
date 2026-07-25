import { useEffect, useState } from "react";
import { api, humanize } from "../lib/api";
import { PageHeader } from "../components/PageHeader";
import { DataTable } from "../components/DataTable";

export function OperationsPage() {
  const [domains, setDomains] = useState<string[]>([]); const [domain, setDomain] = useState(""); const [rows, setRows] = useState<Record<string, unknown>[]>([]);
  useEffect(() => { api<string[]>("/operations/domains").then((d) => { setDomains(d); setDomain(d[0] || ""); }); }, []);
  useEffect(() => { if (domain) api<Record<string, unknown>[]>(`/operations/${domain}`).then(setRows); }, [domain]);
  return <><PageHeader title="Enterprise modules" subtitle="Operational records for drivers, owners, corporate accounts, dispatch, claims, fines, roadside support, compliance and telematics." /><div className="module-tabs">{domains.map((d) => <button className={domain === d ? "active" : ""} onClick={() => setDomain(d)} key={d}>{humanize(d)}</button>)}</div><section className="panel"><DataTable rows={rows} columns={[{ key: "reference", label: "Reference" }, { key: "title", label: "Record" }, { key: "owner_user_id", label: "Owner" }, { key: "status", label: "Status" }, { key: "payload", label: "Details", render: (r) => <code className="json-cell">{JSON.stringify(r.payload)}</code> }]} /></section></>;
}
