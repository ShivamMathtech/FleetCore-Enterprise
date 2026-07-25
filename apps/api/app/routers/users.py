from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.rbac import ROLE_PERMISSIONS
from app.core.security import hash_password
from app.db import get_db
from app.dependencies import require_permission
from app.models import User
from app.schemas import UserCreate, UserOut
from app.services.audit import record_audit

router = APIRouter(prefix="/users", tags=["Users and RBAC"])


@router.get("", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), current: User = Depends(require_permission("users.read"))):
    stmt = select(User).where(User.organization_id == current.organization_id).order_by(User.created_at.desc())
    return list(db.scalars(stmt))


@router.post("", response_model=UserOut, status_code=201)
def create_user(payload: UserCreate, db: Session = Depends(get_db), current: User = Depends(require_permission("users.write"))):
    if payload.role not in ROLE_PERMISSIONS:
        raise HTTPException(status_code=400, detail="Unknown role")
    if db.scalar(select(User).where(User.email == payload.email.lower())):
        raise HTTPException(status_code=409, detail="Email already exists")
    user = User(
        organization_id=current.organization_id,
        branch_id=payload.branch_id,
        full_name=payload.full_name,
        email=payload.email.lower(),
        phone=payload.phone,
        password_hash=hash_password(payload.password),
        role=payload.role,
    )
    db.add(user)
    db.flush()
    record_audit(db, current, "user.created", "user", user.id, {"role": user.role, "email": user.email})
    db.commit()
    db.refresh(user)
    return user


@router.patch("/{user_id}/status", response_model=UserOut)
def update_status(user_id: int, status_value: str, db: Session = Depends(get_db), current: User = Depends(require_permission("users.write"))):
    user = db.get(User, user_id)
    if not user or user.organization_id != current.organization_id:
        raise HTTPException(status_code=404, detail="User not found")
    user.status = status_value
    user.is_active = status_value == "active"
    record_audit(db, current, "user.status_changed", "user", user.id, {"status": status_value})
    db.commit()
    db.refresh(user)
    return user


@router.get("/roles")
def list_roles(current: User = Depends(require_permission("users.read"))):
    return {role: sorted(perms) for role, perms in ROLE_PERMISSIONS.items()}
