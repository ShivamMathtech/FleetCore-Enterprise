import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./context/AuthContext";
import { AppLayout } from "./layout/AppLayout";
import { LoginPage } from "./pages/LoginPage";
import { DashboardPage } from "./pages/DashboardPage";
import { VehiclesPage } from "./pages/VehiclesPage";
import { BookingsPage } from "./pages/BookingsPage";
import { OperationsPage } from "./pages/OperationsPage";
import { AnalyticsPage } from "./pages/AnalyticsPage";
import { SimpleResourcePage, branchColumns, inspectionColumns, maintenanceColumns, paymentColumns, supportColumns, userColumns } from "./pages/SimpleResourcePage";

function Protected({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="loading-screen"><div className="loader" /><p>Loading secure workspace…</p></div>;
  return user ? children : <Navigate to="/login" replace />;
}

export default function App() {
  return <Routes><Route path="/login" element={<LoginPage />} /><Route element={<Protected><AppLayout /></Protected>}><Route index element={<DashboardPage />} /><Route path="vehicles" element={<VehiclesPage />} /><Route path="bookings" element={<BookingsPage />} /><Route path="users" element={<SimpleResourcePage title="Users and roles" subtitle="Manage identities, verification and enterprise access profiles." endpoint="/users" columns={userColumns} />} /><Route path="branches" element={<SimpleResourcePage title="Branch network" subtitle="Control rental locations, contact details and operating status." endpoint="/branches" columns={branchColumns} />} /><Route path="payments" element={<SimpleResourcePage title="Payments and deposits" subtitle="Review rental receipts, deposits, refunds and transaction references." endpoint="/payments" columns={paymentColumns} />} /><Route path="inspections" element={<SimpleResourcePage title="Vehicle inspections" subtitle="Pickup, return and readiness checks with odometer and condition evidence." endpoint="/inspections" columns={inspectionColumns} />} /><Route path="maintenance" element={<SimpleResourcePage title="Maintenance workbench" subtitle="Track service tickets, safety work orders, assignments and cost." endpoint="/maintenance" columns={maintenanceColumns} />} /><Route path="support" element={<SimpleResourcePage title="Customer support" subtitle="Handle booking questions, accidents, breakdowns and disputes." endpoint="/support" columns={supportColumns} />} /><Route path="operations" element={<OperationsPage />} /><Route path="analytics" element={<AnalyticsPage />} /><Route path="audit" element={<SimpleResourcePage title="Immutable audit trail" subtitle="Review security-sensitive actions across the platform." endpoint="/audit" columns={[{ key: "created_at", label: "Time", render: (r) => new Date(String(r.created_at)).toLocaleString() }, { key: "action", label: "Action" }, { key: "actor_id", label: "Actor" }, { key: "entity_type", label: "Entity" }, { key: "entity_id", label: "Entity ID" }]} />} /></Route><Route path="*" element={<Navigate to="/" replace />} /></Routes>;
}
