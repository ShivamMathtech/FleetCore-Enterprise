from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import require_permission
from app.models import Booking, User, Vehicle, VehicleCategory
from app.schemas import BookingAction, BookingCreate, BookingOut
from app.services.audit import record_audit
from app.services.pricing import calculate_booking_price

router = APIRouter(prefix="/bookings", tags=["Bookings"])

TRANSITIONS = {
    "confirm": ({"draft", "payment_pending"}, "confirmed"),
    "assign": ({"confirmed", "vehicle_assigned"}, "vehicle_assigned"),
    "ready": ({"vehicle_assigned"}, "ready_for_pickup"),
    "start": ({"ready_for_pickup", "vehicle_assigned"}, "rental_active"),
    "request_return": ({"rental_active"}, "return_due"),
    "complete": ({"return_due", "rental_active", "returned"}, "completed"),
    "cancel": ({"draft", "payment_pending", "confirmed", "vehicle_assigned"}, "cancelled"),
    "no_show": ({"confirmed", "vehicle_assigned", "ready_for_pickup"}, "no_show"),
}


@router.get("", response_model=list[BookingOut])
def list_bookings(db: Session = Depends(get_db), current: User = Depends(require_permission("bookings.read"))):
    stmt = select(Booking).where(Booking.organization_id == current.organization_id)
    if current.role == "customer":
        stmt = stmt.where(Booking.customer_id == current.id)
    elif current.role == "driver":
        stmt = stmt.where(Booking.driver_id == current.id)
    return list(db.scalars(stmt.order_by(Booking.created_at.desc())))


@router.post("", response_model=BookingOut, status_code=201)
def create_booking(payload: BookingCreate, db: Session = Depends(get_db), current: User = Depends(require_permission("bookings.write"))):
    customer_id = current.id if current.role == "customer" else payload.customer_id
    if not customer_id:
        raise HTTPException(status_code=400, detail="customer_id is required")
    category = db.get(VehicleCategory, payload.category_id)
    if not category or category.organization_id != current.organization_id:
        raise HTTPException(status_code=404, detail="Vehicle category not found")
    pricing = calculate_booking_price(category, payload.start_at, payload.end_at)
    booking = Booking(
        organization_id=current.organization_id,
        customer_id=customer_id,
        **payload.model_dump(exclude={"customer_id"}),
        status="payment_pending",
        base_amount=pricing["base_amount"],
        tax_amount=pricing["tax_amount"],
        deposit_amount=pricing["deposit_amount"],
        total_amount=pricing["total_amount"],
    )
    db.add(booking)
    db.flush()
    record_audit(db, current, "booking.created", "booking", booking.id, {"total": booking.total_amount})
    db.commit()
    db.refresh(booking)
    return booking


@router.post("/{booking_id}/actions", response_model=BookingOut)
def booking_action(booking_id: int, payload: BookingAction, db: Session = Depends(get_db), current: User = Depends(require_permission("bookings.operate"))):
    booking = db.get(Booking, booking_id)
    if not booking or booking.organization_id != current.organization_id:
        raise HTTPException(status_code=404, detail="Booking not found")
    if payload.action not in TRANSITIONS:
        raise HTTPException(status_code=400, detail="Unsupported action")
    if current.role == "customer":
        if booking.customer_id != current.id:
            raise HTTPException(status_code=403, detail="Customers can operate only their own bookings")
        if payload.action not in {"cancel", "request_return"}:
            raise HTTPException(status_code=403, detail="Customer action is not permitted")
    if current.role == "driver":
        if booking.driver_id != current.id:
            raise HTTPException(status_code=403, detail="Drivers can operate only assigned bookings")
        if payload.action not in {"start", "request_return", "complete"}:
            raise HTTPException(status_code=403, detail="Driver action is not permitted")
    allowed_from, target = TRANSITIONS[payload.action]
    if booking.status not in allowed_from:
        raise HTTPException(status_code=409, detail=f"Cannot {payload.action} booking from {booking.status}")

    if payload.action == "assign":
        if not payload.vehicle_id:
            raise HTTPException(status_code=400, detail="vehicle_id required")
        vehicle = db.get(Vehicle, payload.vehicle_id)
        if not vehicle or vehicle.organization_id != current.organization_id:
            raise HTTPException(status_code=404, detail="Vehicle not found")
        if vehicle.status not in {"available", "reserved"}:
            raise HTTPException(status_code=409, detail="Vehicle is not available")
        booking.vehicle_id = vehicle.id
        booking.driver_id = payload.driver_id
        vehicle.status = "reserved"

    if payload.action == "start" and booking.vehicle_id:
        vehicle = db.get(Vehicle, booking.vehicle_id)
        if vehicle:
            vehicle.status = "rented"

    if payload.action in {"complete", "cancel", "no_show"} and booking.vehicle_id:
        vehicle = db.get(Vehicle, booking.vehicle_id)
        if vehicle:
            vehicle.status = "inspection_pending" if payload.action == "complete" else "available"

    booking.status = target
    booking.additional_amount += payload.additional_amount
    booking.total_amount = round(booking.base_amount + booking.tax_amount + booking.additional_amount, 2)
    if payload.notes:
        booking.notes = f"{booking.notes}\n{payload.notes}".strip()
    record_audit(db, current, f"booking.{payload.action}", "booking", booking.id, payload.model_dump())
    db.commit()
    db.refresh(booking)
    return booking
