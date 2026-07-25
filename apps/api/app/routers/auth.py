from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.rbac import permission_list
from app.core.security import create_access_token, verify_password
from app.db import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import AuthResponse, LoginRequest, UserOut

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account disabled")
    token = create_access_token({"sub": str(user.id), "role": user.role, "org": user.organization_id})
    return AuthResponse(access_token=token, user=user, permissions=permission_list(user.role))


@router.get("/me", response_model=AuthResponse)
def me(current_user: User = Depends(get_current_user)):
    token = create_access_token({"sub": str(current_user.id), "role": current_user.role, "org": current_user.organization_id})
    return AuthResponse(access_token=token, user=current_user, permissions=permission_list(current_user.role))


@router.get("/demo-accounts")
def demo_accounts():
    return {
        "password": "Demo@123",
        "accounts": [
            {"email": "admin@rental.local", "role": "system_admin"},
            {"email": "branch@rental.local", "role": "branch_manager"},
            {"email": "fleet@rental.local", "role": "fleet_manager"},
            {"email": "finance@rental.local", "role": "finance_officer"},
            {"email": "driver@rental.local", "role": "driver"},
            {"email": "customer@rental.local", "role": "customer"},
            {"email": "auditor@rental.local", "role": "auditor"},
        ],
    }
