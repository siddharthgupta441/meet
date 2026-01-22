from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from app.deps import get_db
from app.deps_user import get_current_user
from app.models import Meeting, Approval, ActionItem
from app.services.audit_service import create_audit_log

router = APIRouter(prefix="/approvals", tags=["Approvals"])


@router.post("/meetings/{meeting_id}/submit")
def submit_for_approval(
    meeting_id: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id, Meeting.org_id == user.org_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    items = db.query(ActionItem).filter(ActionItem.meeting_id == meeting.id).all()
    if not items:
        raise HTTPException(status_code=400, detail="No action items found")

    for i in items:
        i.status = "pending_approval"

    approval = Approval(meeting_id=meeting.id, approval_status="pending")
    db.add(approval)
    db.commit()

    create_audit_log(
        db=db,
        org_id=user.org_id,
        actor_user_id=user.id,
        action="SUBMIT_APPROVAL",
        entity_type="meeting",
        entity_id=meeting.id,
        metadata={"items_count": len(items)},
    )

    return {"message": "Submitted for approval"}


@router.post("/meetings/{meeting_id}/approve")
def approve_meeting_items(
    meeting_id: str,
    body: dict,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id, Meeting.org_id == user.org_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    approval = (
        db.query(Approval)
        .filter(Approval.meeting_id == meeting.id)
        .order_by(Approval.created_at.desc())
        .first()
    )
    if not approval:
        raise HTTPException(status_code=400, detail="No approval request found")

    approval.approval_status = "approved"
    approval.approved_by = user.id
    approval.approval_notes = body.get("notes")
    approval.approved_at = datetime.now(timezone.utc)

    items = db.query(ActionItem).filter(ActionItem.meeting_id == meeting.id).all()
    for i in items:
        if i.status == "pending_approval":
            i.status = "approved"

    meeting.status = "approved"
    db.commit()

    create_audit_log(
        db=db,
        org_id=user.org_id,
        actor_user_id=user.id,
        action="APPROVE_ACTION_ITEMS",
        entity_type="meeting",
        entity_id=meeting.id,
        metadata={"notes": body.get("notes")},
    )

    return {"message": "Action items approved"}


@router.post("/meetings/{meeting_id}/reject")
def reject_meeting_items(
    meeting_id: str,
    body: dict,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id, Meeting.org_id == user.org_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    approval = (
        db.query(Approval)
        .filter(Approval.meeting_id == meeting.id)
        .order_by(Approval.created_at.desc())
        .first()
    )
    if not approval:
        raise HTTPException(status_code=400, detail="No approval request found")

    approval.approval_status = "rejected"
    approval.approved_by = user.id
    approval.approval_notes = body.get("notes")
    approval.approved_at = datetime.now(timezone.utc)

    items = db.query(ActionItem).filter(ActionItem.meeting_id == meeting.id).all()
    for i in items:
        if i.status == "pending_approval":
            i.status = "rejected"

    db.commit()

    create_audit_log(
        db=db,
        org_id=user.org_id,
        actor_user_id=user.id,
        action="REJECT_ACTION_ITEMS",
        entity_type="meeting",
        entity_id=meeting.id,
        metadata={"notes": body.get("notes")},
    )

    return {"message": "Action items rejected"}
