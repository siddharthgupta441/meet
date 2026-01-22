from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.deps import get_db
from app.deps_user import get_current_user
from app.schemas.meeting import MeetingCreateRequest, MeetingResponse
from app.models import Meeting, MeetingTranscript, ActionItem
from app.services.extraction_service import process_meeting_transcript
from app.services.audit_service import create_audit_log
from app.services.slack_service import send_slack_message
from app.services.followup_agent import build_meeting_summary_message
from app.services.jira_service import create_jira_issue
from app.models import ActionItem
from app.services.audit_service import create_audit_log



router = APIRouter(prefix="/meetings", tags=["Meetings"])


@router.post("", response_model=MeetingResponse)
def create_meeting(
    payload: MeetingCreateRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    meeting = Meeting(
        org_id=user.org_id,
        title=payload.title,
        created_by=user.id,
        meeting_date=payload.meeting_date,
        status="uploaded",
    )
    db.add(meeting)
    db.commit()
    db.refresh(meeting)

    create_audit_log(
        db=db,
        org_id=user.org_id,
        actor_user_id=user.id,
        action="CREATE_MEETING",
        entity_type="meeting",
        entity_id=meeting.id,
        metadata={"title": meeting.title},
    )

    return MeetingResponse(
        id=str(meeting.id),
        title=meeting.title,
        meeting_date=meeting.meeting_date,
        status=meeting.status,
    )


@router.post("/{meeting_id}/transcript")
def upload_transcript(
    meeting_id: str,
    body: dict,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id, Meeting.org_id == user.org_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    transcript_text = body.get("transcript_text")
    if not transcript_text:
        raise HTTPException(status_code=400, detail="transcript_text required")

    tr = MeetingTranscript(
        meeting_id=meeting.id,
        transcript_text=transcript_text,
        transcript_source=body.get("source", "manual"),
        language=body.get("language", "en"),
    )
    db.add(tr)
    db.commit()

    create_audit_log(
        db=db,
        org_id=user.org_id,
        actor_user_id=user.id,
        action="UPLOAD_TRANSCRIPT",
        entity_type="meeting_transcript",
        entity_id=tr.id,
        metadata={"meeting_id": str(meeting.id)},
    )

    return {"message": "Transcript uploaded successfully"}


@router.post("/{meeting_id}/process")
def process_meeting(
    meeting_id: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id, Meeting.org_id == user.org_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    result = process_meeting_transcript(db, meeting.id)
    if not result:
        raise HTTPException(status_code=400, detail="No transcript found to process")

    create_audit_log(
        db=db,
        org_id=user.org_id,
        actor_user_id=user.id,
        action="PROCESS_MEETING",
        entity_type="meeting",
        entity_id=meeting.id,
        metadata={"status": "processed"},
    )

    return result


@router.get("/{meeting_id}/action-items")
def list_action_items(
    meeting_id: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id, Meeting.org_id == user.org_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    items = db.query(ActionItem).filter(ActionItem.meeting_id == meeting.id).all()

    return [
        {
            "id": str(i.id),
            "title": i.title,
            "status": i.status,
            "owner_email": i.owner_email,
            "priority": i.priority,
            "due_date": i.due_date.isoformat() if i.due_date else None,
            "confidence_score": float(i.confidence_score),
            "evidence_excerpt": i.evidence_excerpt,
        }
        for i in items
    ]


@router.post("/{meeting_id}/sync/jira")
def sync_to_jira(
    meeting_id: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id, Meeting.org_id == user.org_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    approved_items = (
        db.query(ActionItem)
        .filter(ActionItem.meeting_id == meeting.id, ActionItem.status == "approved")
        .all()
    )
    if not approved_items:
        raise HTTPException(status_code=400, detail="No approved action items to sync")

    created = []
    for item in approved_items:
        desc = (item.description or "") + "\n\nEvidence:\n" + (item.evidence_excerpt or "")
        issue_key = create_jira_issue(summary=item.title, description=desc)

        item.external_tool = "jira"
        item.external_task_id = issue_key
        item.status = "created_in_tool"

        created.append({"action_item_id": str(item.id), "jira_issue_key": issue_key})

    meeting.status = "synced"
    db.commit()

    create_audit_log(
        db=db,
        org_id=user.org_id,
        actor_user_id=user.id,
        action="SYNC_TO_JIRA",
        entity_type="meeting",
        entity_id=meeting.id,
        metadata={"created_count": len(created), "created": created},
    )

    return {"message": "Synced to Jira successfully", "created": created}



@router.post("/{meeting_id}/send-summary/slack")
def send_summary_to_slack(
    meeting_id: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id, Meeting.org_id == user.org_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    items = (
        db.query(ActionItem)
        .filter(ActionItem.meeting_id == meeting.id, ActionItem.status == "approved")
        .all()
    )
    if not items:
        raise HTTPException(status_code=400, detail="No approved action items found")

    payload_items = []
    for i in items:
        payload_items.append({
            "title": i.title,
            "owner_email": i.owner_email,
            "due_date": i.due_date.isoformat() if i.due_date else None,
            "priority": i.priority,
        })

    msg = build_meeting_summary_message(meeting.title, payload_items)
    send_slack_message(msg)

    create_audit_log(
        db=db,
        org_id=user.org_id,
        actor_user_id=user.id,
        action="SEND_MEETING_SUMMARY_SLACK",
        entity_type="meeting",
        entity_id=meeting.id,
        metadata={"approved_items": len(payload_items)},
    )

    return {"message": "Slack summary sent successfully"}
