import { FormEvent, useEffect, useState } from "react";
import { api, money } from "../lib/api";
import { DataTable } from "../components/DataTable";
import { PageHeader } from "../components/PageHeader";
import { Modal } from "../components/Modal";
import { useAuth } from "../context/AuthContext";

type Vehicle = Record<string, unknown> & { id: number; registration_number: string; make: string; model: string; year: number; fuel_type: string; status: string; daily_rate: number; branch_id: number; category_id: number };
type Category = { id: number; name: string };

export function VehiclesPage() {
  const [rows, setRows] = useState<Vehicle[]>([]); const [categories, setCategories] = useState<Category[]>([]); const [open, setOpen] = useState(false); const { can } = useAuth();
  const load = () => Promise.all([api<Vehicle[]>("/fleet/vehicles"), api<Category[]>("/fleet/categories")]).then(([vehicles, cats]) => { setRows(vehicles); setCategories(cats); });
  useEffect(() => { load(); }, []);
  async function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); const form = new FormData(event.currentTarget);
    await api("/fleet/vehicles", { method: "POST", body: JSON.stringify({ branch_id: Number(form.get("branch_id")), category_id: Number(form.get("category_id")), registration_number: form.get("registration_number"), make: form.get("make"), model: form.get("model"), year: Number(form.get("year")), fuel_type: form.get("fuel_type"), transmission: form.get("transmission"), daily_rate: Number(form.get("daily_rate")) }) });
    setOpen(false); load();
  }
  return <><PageHeader title="Fleet management" subtitle="Manage every vehicle type, operational state, ownership model and branch assignment." action={can("vehicles.write") ? <button className="primary-button" onClick={() => setOpen(true)}>+ Add vehicle</button> : undefined} /><section className="panel"><DataTable rows={rows} columns={[{ key: "registration_number", label: "Registration" }, { key: "make", label: "Make" }, { key: "model", label: "Model" }, { key: "year", label: "Year" }, { key: "fuel_type", label: "Fuel" }, { key: "daily_rate", label: "Daily rate", render: (row) => money(row.daily_rate) }, { key: "status", label: "Status" }]} /></section>{open && <Modal title="Register a vehicle" onClose={() => setOpen(false)}><form className="form-grid" onSubmit={create}><label>Registration<input name="registration_number" required /></label><label>Make<input name="make" required /></label><label>Model<input name="model" required /></label><label>Year<input name="year" type="number" defaultValue="2025" required /></label><label>Branch ID<input name="branch_id" type="number" defaultValue="1" required /></label><label>Category<select name="category_id">{categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}</select></label><label>Fuel<select name="fuel_type"><option>petrol</option><option>diesel</option><option>electric</option><option>hybrid</option></select></label><label>Transmission<select name="transmission"><option>manual</option><option>automatic</option></select></label><label className="full">Daily rate<input name="daily_rate" type="number" defaultValue="2500" required /></label><div className="form-actions full"><button type="button" className="secondary-button" onClick={() => setOpen(false)}>Cancel</button><button className="primary-button">Save vehicle</button></div></form></Modal>}</>;
}
