ROLE_PERMISSIONS: dict[str, set[str]] = {
    "super_admin": {"*"},
    "system_admin": {
        "dashboard.view", "users.read", "users.write", "branches.read", "branches.write",
        "vehicles.read", "vehicles.write", "bookings.read", "bookings.write", "bookings.approve",
        "bookings.operate", "payments.read", "payments.write", "payments.refund",
        "inspections.read", "inspections.write", "maintenance.read", "maintenance.write",
        "support.read", "support.write", "analytics.read", "audit.read", "operations.read",
        "operations.write", "settings.manage"
    },
    "branch_manager": {
        "dashboard.view", "users.read", "branches.read", "vehicles.read", "vehicles.write",
        "bookings.read", "bookings.write", "bookings.approve", "bookings.operate",
        "payments.read", "inspections.read", "inspections.write", "maintenance.read",
        "maintenance.write", "support.read", "support.write", "analytics.read",
        "operations.read", "operations.write"
    },
    "reservation_agent": {
        "dashboard.view", "users.read", "branches.read", "vehicles.read", "bookings.read",
        "bookings.write", "support.read", "support.write"
    },
    "fleet_manager": {
        "dashboard.view", "branches.read", "vehicles.read", "vehicles.write", "bookings.read",
        "inspections.read", "maintenance.read", "maintenance.write", "analytics.read",
        "operations.read", "operations.write"
    },
    "inspection_officer": {
        "dashboard.view", "vehicles.read", "bookings.read", "inspections.read",
        "inspections.write", "operations.read"
    },
    "maintenance_technician": {
        "dashboard.view", "vehicles.read", "maintenance.read", "maintenance.write",
        "operations.read"
    },
    "finance_officer": {
        "dashboard.view", "bookings.read", "payments.read", "payments.write",
        "payments.refund", "analytics.read", "operations.read", "operations.write"
    },
    "support_agent": {
        "dashboard.view", "users.read", "vehicles.read", "bookings.read", "support.read",
        "support.write", "operations.read", "operations.write"
    },
    "driver": {
        "dashboard.view", "vehicles.read", "bookings.read", "bookings.operate",
        "support.read", "support.write", "operations.read", "operations.write"
    },
    "vehicle_owner": {
        "dashboard.view", "vehicles.read", "vehicles.write", "bookings.read", "payments.read",
        "maintenance.read", "operations.read", "operations.write"
    },
    "corporate_admin": {
        "dashboard.view", "users.read", "vehicles.read", "bookings.read", "bookings.write",
        "payments.read", "support.read", "support.write", "operations.read", "operations.write"
    },
    "customer": {
        "dashboard.view", "vehicles.read", "bookings.read", "bookings.write", "bookings.operate",
        "payments.read", "payments.write", "support.read", "support.write"
    },
    "auditor": {
        "dashboard.view", "users.read", "branches.read", "vehicles.read", "bookings.read",
        "payments.read", "inspections.read", "maintenance.read", "support.read",
        "analytics.read", "audit.read", "operations.read"
    },
}


def has_permission(role: str, permission: str) -> bool:
    permissions = ROLE_PERMISSIONS.get(role, set())
    return "*" in permissions or permission in permissions


def permission_list(role: str) -> list[str]:
    permissions = ROLE_PERMISSIONS.get(role, set())
    return sorted(permissions)
