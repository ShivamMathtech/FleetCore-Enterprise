from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import require_permission
from app.models import AuditLog, Booking, MaintenanceTicket, Payment, SupportTicket, User, Vehicle

router = APIRouter(tags=["Dashboard and Analytics"])


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db), current: User = Depends(require_permission("dashboard.view"))):
    org = current.organization_id
    def count(model, *conditions):
        return db.scalar(select(func.count()).select_from(model).where(model.organization_id == org, *conditions)) or 0

    total_revenue = db.scalar(
        select(func.coalesce(func.sum(Payment.amount), 0)).where(
            Payment.organization_id == org, Payment.status == "completed"
        )
    ) or 0
    available = count(Vehicle, Vehicle.status == "available")
    total_vehicles = count(Vehicle)
    active_bookings = count(Booking, Booking.status.in_(["confirmed", "vehicle_assigned", "ready_for_pickup", "rental_active", "return_due"]))
    return {
        "cards": {
            "vehicles": total_vehicles,
            "availableVehicles": available,
            "activeBookings": active_bookings,
            "customers": count(User, User.role == "customer"),
            "openMaintenance": count(MaintenanceTicket, MaintenanceTicket.status != "completed"),
            "openSupport": count(SupportTicket, SupportTicket.status != "closed"),
            "revenue": round(float(total_revenue), 2),
        },
        "fleetStatus": [
            {"status": status, "count": count(Vehicle, Vehicle.status == status)}
            for status in ["available", "reserved", "rented", "inspection_pending", "cleaning", "under_maintenance", "damaged"]
        ],
        "bookingStatus": [
            {"status": status, "count": count(Booking, Booking.status == status)}
            for status in ["payment_pending", "confirmed", "vehicle_assigned", "rental_active", "return_due", "completed", "cancelled"]
        ],
    }


@router.get("/analytics/overview")
def analytics(db: Session = Depends(get_db), current: User = Depends(require_permission("analytics.read"))):
    org = current.organization_id
    revenue_rows = db.execute(
        select(Payment.payment_type, func.sum(Payment.amount)).where(Payment.organization_id == org).group_by(Payment.payment_type)
    ).all()
    booking_rows = db.execute(
        select(Booking.rental_model, func.count(Booking.id)).where(Booking.organization_id == org).group_by(Booking.rental_model)
    ).all()
    return {
        "revenueByType": [{"type": r[0], "amount": round(float(r[1] or 0), 2)} for r in revenue_rows],
        "bookingsByModel": [{"model": r[0], "count": int(r[1])} for r in booking_rows],
    }


@router.get("/audit")
def audit_logs(limit: int = 100, db: Session = Depends(get_db), current: User = Depends(require_permission("audit.read"))):
    rows = db.scalars(
        select(AuditLog).where(AuditLog.organization_id == current.organization_id).order_by(AuditLog.created_at.desc()).limit(min(limit, 500))
    )
    return [
        {
            "id": row.id, "actor_id": row.actor_id, "action": row.action,
            "entity_type": row.entity_type, "entity_id": row.entity_id,
            "details": row.details, "created_at": row.created_at,
        }
        for row in rows
    ]
