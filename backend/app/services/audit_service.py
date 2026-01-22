from sqlalchemy.orm import Session
from app.models.audit_log import AuditLog


def create_audit_log(
    db: Session,
    org_id,
    actor_user_id,
    action: str,
    entity_type: str,
    entity_id=None,
    metadata: dict | None = None
):
    log = AuditLog(
        org_id=org_id,
        actor_user_id=actor_user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        metadata=metadata or {},
    )
    db.add(log)
    db.commit()
