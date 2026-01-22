from sqlalchemy.orm import Session
from datetime import date
from app.models import Meeting, MeetingTranscript, ActionItem
from app.services.openai_extraction import extract_action_items_structured


def process_meeting_transcript(db: Session, meeting_id):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        return None

    transcript = (
        db.query(MeetingTranscript)
        .filter(MeetingTranscript.meeting_id == meeting_id)
        .order_by(MeetingTranscript.created_at.desc())
        .first()
    )
    if not transcript:
        return None

    llm_result = extract_action_items_structured(transcript.transcript_text)
    items = llm_result.get("action_items", [])

    # wipe old drafts (MVP behavior)
    db.query(ActionItem).filter(ActionItem.meeting_id == meeting_id).delete()

    for it in items:
        # Convert due_date string -> python date if present
        due_date_val = None
        if it.get("due_date"):
            due_date_val = date.fromisoformat(it["due_date"])

        action_item = ActionItem(
            meeting_id=meeting_id,
            title=it["title"],
            description=it.get("description"),
            owner_email=it.get("owner_email"),
            due_date=due_date_val,
            priority=it.get("priority", "medium"),
            status="draft",
            confidence_score=it.get("confidence_score", 0.0),
            evidence_excerpt=it.get("evidence_excerpt"),
        )
        db.add(action_item)

    meeting.status = "processed"
    db.commit()
    return llm_result
