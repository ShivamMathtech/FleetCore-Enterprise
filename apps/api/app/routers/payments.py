from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import require_permission
from app.models import Booking, Payment, User
from app.schemas import PaymentCreate, PaymentOut
from app.services.audit import record_audit

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.get("", response_model=list[PaymentOut])
def list_payments(db: Session = Depends(get_db), current: User = Depends(require_permission("payments.read"))):
    stmt = select(Payment).where(Payment.organization_id == current.organization_id)
    if current.role == "customer":
        customer_booking_ids = select(Booking.id).where(Booking.customer_id == current.id)
        stmt = stmt.where(Payment.booking_id.in_(customer_booking_ids))
    return list(db.scalars(stmt.order_by(Payment.created_at.desc())))


@router.post("", response_model=PaymentOut, status_code=201)
def create_payment(payload: PaymentCreate, db: Session = Depends(get_db), current: User = Depends(require_permission("payments.write"))):
    booking = db.get(Booking, payload.booking_id)
    if not booking or booking.organization_id != current.organization_id:
        raise HTTPException(status_code=404, detail="Booking not found")
    payment = Payment(organization_id=current.organization_id, **payload.model_dump(), status="completed")
    db.add(payment)
    if booking.status == "payment_pending":
        booking.status = "confirmed"
    db.flush()
    record_audit(db, current, "payment.created", "payment", payment.id, {"amount": payment.amount})
    db.commit()
    db.refresh(payment)
    return payment


@router.post("/{payment_id}/refund", response_model=PaymentOut)
def refund_payment(payment_id: int, amount: float | None = None, db: Session = Depends(get_db), current: User = Depends(require_permission("payments.refund"))):
    original = db.get(Payment, payment_id)
    if not original or original.organization_id != current.organization_id:
        raise HTTPException(status_code=404, detail="Payment not found")
    refund_amount = amount or original.amount
    if refund_amount <= 0 or refund_amount > original.amount:
        raise HTTPException(status_code=400, detail="Invalid refund amount")
    refund = Payment(
        organization_id=current.organization_id,
        booking_id=original.booking_id,
        payment_type="refund",
        amount=-refund_amount,
        method=original.method,
        status="completed",
        transaction_reference=f"refund:{original.id}",
    )
    db.add(refund)
    record_audit(db, current, "payment.refunded", "payment", original.id, {"amount": refund_amount})
    db.commit()
    db.refresh(refund)
    return refund
