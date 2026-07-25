from sqlalchemy.orm import Session
from app.models import AuditLog, User


def record_audit(
    db: Session,
    actor: User | None,
    action: str,
    entity_type: str,
    entity_id: str | int = "",
    details: dict | None = None,
) -> None:
    organization_id = actor.organization_id if actor else 1
    db.add(
        AuditLog(
            organization_id=organization_id,
            actor_id=actor.id if actor else None,
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id),
            details=details or {},
        )
    )
