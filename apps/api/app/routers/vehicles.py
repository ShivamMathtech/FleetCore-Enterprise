from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import require_permission
from app.models import User, Vehicle, VehicleCategory
from app.schemas import CategoryCreate, CategoryOut, VehicleCreate, VehicleOut, VehicleUpdate
from app.services.audit import record_audit

router = APIRouter(prefix="/fleet", tags=["Fleet"])


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db), current: User = Depends(require_permission("vehicles.read"))):
    return list(db.scalars(select(VehicleCategory).where(VehicleCategory.organization_id == current.organization_id)))


@router.post("/categories", response_model=CategoryOut, status_code=201)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db), current: User = Depends(require_permission("vehicles.write"))):
    category = VehicleCategory(organization_id=current.organization_id, **payload.model_dump())
    db.add(category)
    db.flush()
    record_audit(db, current, "vehicle_category.created", "vehicle_category", category.id, payload.model_dump())
    db.commit()
    db.refresh(category)
    return category


@router.get("/vehicles", response_model=list[VehicleOut])
def list_vehicles(
    status: str | None = Query(default=None),
    branch_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    current: User = Depends(require_permission("vehicles.read")),
):
    stmt = select(Vehicle).where(Vehicle.organization_id == current.organization_id)
    if current.role == "vehicle_owner":
        stmt = stmt.where(Vehicle.owner_id == current.id)
    if status:
        stmt = stmt.where(Vehicle.status == status)
    if branch_id:
        stmt = stmt.where(Vehicle.branch_id == branch_id)
    return list(db.scalars(stmt.order_by(Vehicle.created_at.desc())))


@router.post("/vehicles", response_model=VehicleOut, status_code=201)
def create_vehicle(payload: VehicleCreate, db: Session = Depends(get_db), current: User = Depends(require_permission("vehicles.write"))):
    values = payload.model_dump()
    if current.role == "vehicle_owner":
        values["owner_id"] = current.id
    vehicle = Vehicle(organization_id=current.organization_id, **values)
    db.add(vehicle)
    db.flush()
    record_audit(db, current, "vehicle.created", "vehicle", vehicle.id, {"registration": vehicle.registration_number})
    db.commit()
    db.refresh(vehicle)
    return vehicle


@router.patch("/vehicles/{vehicle_id}", response_model=VehicleOut)
def update_vehicle(vehicle_id: int, payload: VehicleUpdate, db: Session = Depends(get_db), current: User = Depends(require_permission("vehicles.write"))):
    vehicle = db.get(Vehicle, vehicle_id)
    if not vehicle or vehicle.organization_id != current.organization_id:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    if current.role == "vehicle_owner" and vehicle.owner_id != current.id:
        raise HTTPException(status_code=403, detail="Vehicle owner can update only owned vehicles")
    changes = payload.model_dump(exclude_unset=True)
    for key, value in changes.items():
        setattr(vehicle, key, value)
    record_audit(db, current, "vehicle.updated", "vehicle", vehicle.id, changes)
    db.commit()
    db.refresh(vehicle)
    return vehicle
