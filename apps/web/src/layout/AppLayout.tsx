import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const navItems = [
  ["/", "Overview", "dashboard.view", "◫"],
  ["/vehicles", "Fleet", "vehicles.read", "◆"],
  ["/bookings", "Bookings", "bookings.read", "▣"],
  ["/users", "Users & Roles", "users.read", "◉"],
  ["/branches", "Branches", "branches.read", "▥"],
  ["/payments", "Payments", "payments.read", "₹"],
  ["/inspections", "Inspections", "inspections.read", "✓"],
  ["/maintenance", "Maintenance", "maintenance.read", "⚙"],
  ["/support", "Support", "support.read", "?"],
  ["/operations", "Enterprise Modules", "operations.read", "▦"],
  ["/analytics", "Analytics", "analytics.read", "⌁"],
  ["/audit", "Audit Trail", "audit.read", "≡"],
] as const;

export function AppLayout() {
  const { user, can, logout } = useAuth();
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark">FC</span><div><strong>FleetCore</strong><small>Enterprise mobility</small></div></div>
        <nav>
          {navItems.filter(([, , permission]) => can(permission)).map(([path, label, , icon]) => (
            <NavLink key={path} to={path} end={path === "/"} className={({ isActive }) => isActive ? "nav-link active" : "nav-link"}>
              <span>{icon}</span>{label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-footer">
          <div className="user-chip"><div className="avatar">{user?.full_name.slice(0, 1)}</div><div><strong>{user?.full_name}</strong><small>{user?.role.replaceAll("_", " ")}</small></div></div>
          <button className="ghost-button" onClick={logout}>Sign out</button>
        </div>
      </aside>
      <main className="main-content"><Outlet /></main>
    </div>
  );
}
