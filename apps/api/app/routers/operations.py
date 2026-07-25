from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import require_permission
from app.models import Inspection, MaintenanceTicket, OperationalRecord, SupportTicket, User, Vehicle
from app.schemas import (
    InspectionCreate, InspectionOut, MaintenanceCreate, MaintenanceOut, MaintenanceUpdate,
    OperationCreate, OperationOut, OperationUpdate, SupportCreate, SupportOut, SupportUpdate,
)
from app.services.audit import record_audit

router = APIRouter(tags=["Operations"])

ALLOWED_DOMAINS = {
    "drivers", "vehicle-owners", "corporate-accounts", "dispatch", "insurance-claims",
    "fines-tolls", "roadside-assistance", "documents", "compliance", "fuel-charging",
    "notifications", "loyalty-coupons", "gps-telematics", "resale-retirement"
}


@router.get("/inspections", response_model=list[InspectionOut])
def list_inspections(db: Session = Depends(get_db), current: User = Depends(require_permission("inspections.read"))):
    return list(db.scalars(select(Inspection).where(Inspection.organization_id == current.organization_id).order_by(Inspection.created_at.desc())))


@router.post("/inspections", response_model=InspectionOut, status_code=201)
def create_inspection(payload: InspectionCreate, db: Session = Depends(get_db), current: User = Depends(require_permission("inspections.write"))):
    vehicle = db.get(Vehicle, payload.vehicle_id)
    if not vehicle or vehicle.organization_id != current.organization_id:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    inspection = Inspection(organization_id=current.organization_id, inspector_id=current.id, **payload.model_dump())
    vehicle.odometer_km = payload.odometer_km
    vehicle.fuel_or_charge_level = payload.fuel_or_charge_level
    if payload.condition_status in {"major_damage", "unsafe"}:
        vehicle.status = "damaged"
    elif payload.inspection_type == "return":
        vehicle.status = "cleaning"
    elif payload.inspection_type == "readiness":
        vehicle.status = "available"
    db.add(inspection)
    db.flush()
    record_audit(db, current, "inspection.created", "inspection", inspection.id, {"type": payload.inspection_type})
    db.commit()
    db.refresh(inspection)
    return inspection


@router.get("/maintenance", response_model=list[MaintenanceOut])
def list_maintenance(db: Session = Depends(get_db), current: User = Depends(require_permission("maintenance.read"))):
    return list(db.scalars(select(MaintenanceTicket).where(MaintenanceTicket.organization_id == current.organization_id).order_by(MaintenanceTicket.created_at.desc())))


@router.post("/maintenance", response_model=MaintenanceOut, status_code=201)
def create_maintenance(payload: MaintenanceCreate, db: Session = Depends(get_db), current: User = Depends(require_permission("maintenance.write"))):
    vehicle = db.get(Vehicle, payload.vehicle_id)
    if not vehicle or vehicle.organization_id != current.organization_id:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    ticket = MaintenanceTicket(organization_id=current.organization_id, **payload.model_dump())
    vehicle.status = "under_maintenance"
    db.add(ticket)
    db.flush()
    record_audit(db, current, "maintenance.created", "maintenance", ticket.id, {"vehicle_id": vehicle.id})
    db.commit()
    db.refresh(ticket)
    return ticket


@router.patch("/maintenance/{ticket_id}", response_model=MaintenanceOut)
def update_maintenance(ticket_id: int, payload: MaintenanceUpdate, db: Session = Depends(get_db), current: User = Depends(require_permission("maintenance.write"))):
    ticket = db.get(MaintenanceTicket, ticket_id)
    if not ticket or ticket.organization_id != current.organization_id:
        raise HTTPException(status_code=404, detail="Maintenance ticket not found")
    changes = payload.model_dump(exclude_unset=True)
    for key, value in changes.items():
        setattr(ticket, key, value)
    if ticket.status == "completed":
        vehicle = db.get(Vehicle, ticket.vehicle_id)
        if vehicle:
            vehicle.status = "inspection_pending"
    record_audit(db, current, "maintenance.updated", "maintenance", ticket.id, changes)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.get("/support", response_model=list[SupportOut])
def list_support(db: Session = Depends(get_db), current: User = Depends(require_permission("support.read"))):
    stmt = select(SupportTicket).where(SupportTicket.organization_id == current.organization_id)
    if current.role == "customer":
        stmt = stmt.where(SupportTicket.customer_id == current.id)
    return list(db.scalars(stmt.order_by(SupportTicket.created_at.desc())))


@router.post("/support", response_model=SupportOut, status_code=201)
def create_support(payload: SupportCreate, db: Session = Depends(get_db), current: User = Depends(require_permission("support.write"))):
    customer_id = current.id if current.role == "customer" else payload.customer_id
    if not customer_id:
        raise HTTPException(status_code=400, detail="customer_id is required")
    ticket = SupportTicket(organization_id=current.organization_id, customer_id=customer_id, **payload.model_dump(exclude={"customer_id"}))
    db.add(ticket)
    db.flush()
    record_audit(db, current, "support.created", "support", ticket.id, {"category": ticket.category})
    db.commit()
    db.refresh(ticket)
    return ticket


@router.patch("/support/{ticket_id}", response_model=SupportOut)
def update_support(ticket_id: int, payload: SupportUpdate, db: Session = Depends(get_db), current: User = Depends(require_permission("support.write"))):
    ticket = db.get(SupportTicket, ticket_id)
    if not ticket or ticket.organization_id != current.organization_id:
        raise HTTPException(status_code=404, detail="Support ticket not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(ticket, key, value)
    record_audit(db, current, "support.updated", "support", ticket.id, payload.model_dump(exclude_unset=True))
    db.commit()
    db.refresh(ticket)
    return ticket


@router.get("/operations/domains")
def list_domains(current: User = Depends(require_permission("operations.read"))):
    return sorted(ALLOWED_DOMAINS)


@router.get("/operations/{domain}", response_model=list[OperationOut])
def list_operations(domain: str, db: Session = Depends(get_db), current: User = Depends(require_permission("operations.read"))):
    if domain not in ALLOWED_DOMAINS:
        raise HTTPException(status_code=404, detail="Unknown operational domain")
    stmt = select(OperationalRecord).where(
        OperationalRecord.organization_id == current.organization_id,
        OperationalRecord.domain == domain,
    ).order_by(OperationalRecord.created_at.desc())
    if current.role in {"driver", "vehicle_owner"}:
        stmt = stmt.where(OperationalRecord.owner_user_id == current.id)
    return list(db.scalars(stmt))


@router.post("/operations/{domain}", response_model=OperationOut, status_code=201)
def create_operation(domain: str, payload: OperationCreate, db: Session = Depends(get_db), current: User = Depends(require_permission("operations.write"))):
    if domain not in ALLOWED_DOMAINS:
        raise HTTPException(status_code=404, detail="Unknown operational domain")
    owner_user_id = current.id if current.role in {"driver", "vehicle_owner"} else payload.owner_user_id
    record = OperationalRecord(
        organization_id=current.organization_id,
        domain=domain,
        owner_user_id=owner_user_id,
        **payload.model_dump(exclude={"owner_user_id"}),
    )
    db.add(record)
    db.flush()
    record_audit(db, current, f"{domain}.created", "operational_record", record.id, {"title": record.title})
    db.commit()
    db.refresh(record)
    return record


@router.patch("/operations/{domain}/{record_id}", response_model=OperationOut)
def update_operation(domain: str, record_id: int, payload: OperationUpdate, db: Session = Depends(get_db), current: User = Depends(require_permission("operations.write"))):
    record = db.get(OperationalRecord, record_id)
    if not record or record.organization_id != current.organization_id or record.domain != domain:
        raise HTTPException(status_code=404, detail="Record not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(record, key, value)
    record_audit(db, current, f"{domain}.updated", "operational_record", record.id, payload.model_dump(exclude_unset=True))
    db.commit()
    db.refresh(record)
    return record
