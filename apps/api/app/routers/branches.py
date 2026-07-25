from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import require_permission
from app.models import Branch, User
from app.schemas import BranchCreate, BranchOut
from app.services.audit import record_audit

router = APIRouter(prefix="/branches", tags=["Branches"])


@router.get("", response_model=list[BranchOut])
def list_branches(db: Session = Depends(get_db), current: User = Depends(require_permission("branches.read"))):
    return list(db.scalars(select(Branch).where(Branch.organization_id == current.organization_id)))


@router.post("", response_model=BranchOut, status_code=201)
def create_branch(payload: BranchCreate, db: Session = Depends(get_db), current: User = Depends(require_permission("branches.write"))):
    branch = Branch(organization_id=current.organization_id, **payload.model_dump())
    db.add(branch)
    db.flush()
    record_audit(db, current, "branch.created", "branch", branch.id, payload.model_dump())
    db.commit()
    db.refresh(branch)
    return branch
