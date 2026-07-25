import { useEffect, useState } from "react";
import { api, humanize, money } from "../lib/api";
import { DataTable, type Column } from "../components/DataTable";
import { PageHeader } from "../components/PageHeader";

export function SimpleResourcePage({ title, subtitle, endpoint, columns }: { title: string; subtitle: string; endpoint: string; columns: Column<Record<string, unknown>>[] }) {
  const [rows, setRows] = useState<Record<string, unknown>[]>([]); const [error, setError] = useState("");
  useEffect(() => { api<Record<string, unknown>[]>(endpoint).then(setRows).catch((e) => setError(e.message)); }, [endpoint]);
  return <><PageHeader title={title} subtitle={subtitle} /><section className="panel">{error ? <div className="alert">{error}</div> : <DataTable rows={rows} columns={columns} />}</section></>;
}

export const userColumns: Column<Record<string, unknown>>[] = [
  { key: "full_name", label: "Name" }, { key: "email", label: "Email" }, { key: "role", label: "Role", render: (r) => humanize(String(r.role)) }, { key: "verification_status", label: "Verification" }, { key: "status", label: "Status" }
];
export const branchColumns: Column<Record<string, unknown>>[] = [
  { key: "name", label: "Branch" }, { key: "city", label: "City" }, { key: "address", label: "Address" }, { key: "phone", label: "Phone" }, { key: "status", label: "Status" }
];
export const paymentColumns: Column<Record<string, unknown>>[] = [
  { key: "id", label: "Payment" }, { key: "booking_id", label: "Booking" }, { key: "payment_type", label: "Type" }, { key: "amount", label: "Amount", render: (r) => money(Number(r.amount)) }, { key: "method", label: "Method" }, { key: "status", label: "Status" }
];
export const inspectionColumns: Column<Record<string, unknown>>[] = [
  { key: "id", label: "Inspection" }, { key: "vehicle_id", label: "Vehicle" }, { key: "inspection_type", label: "Type" }, { key: "odometer_km", label: "Odometer" }, { key: "fuel_or_charge_level", label: "Fuel / charge" }, { key: "condition_status", label: "Condition" }
];
export const maintenanceColumns: Column<Record<string, unknown>>[] = [
  { key: "id", label: "Ticket" }, { key: "vehicle_id", label: "Vehicle" }, { key: "title", label: "Work order" }, { key: "priority", label: "Priority" }, { key: "estimated_cost", label: "Estimate", render: (r) => money(Number(r.estimated_cost)) }, { key: "status", label: "Status" }
];
export const supportColumns: Column<Record<string, unknown>>[] = [
  { key: "id", label: "Ticket" }, { key: "subject", label: "Subject" }, { key: "category", label: "Category" }, { key: "priority", label: "Priority" }, { key: "customer_id", label: "Customer" }, { key: "status", label: "Status" }
];
