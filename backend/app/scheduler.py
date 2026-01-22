from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session
from datetime import date, timedelta

from app.database import SessionLocal
from app.models import ActionItem, User
from app.services.slack_service import send_slack_message
from app.services.followup_agent import build_reminder_message, build_escalation_message
from app.core.config import settings


def run_daily_followups():
    """
    Runs once per day: sends reminders for pending tasks.
    """
    db: Session = SessionLocal()
    try:
        today = date.today()

        # target statuses to remind
        remind_statuses = ["approved", "created_in_tool"]

        tasks = (
            db.query(ActionItem)
            .filter(ActionItem.status.in_(remind_statuses))
            .all()
        )

        # Group tasks by owner_email
        owner_map = {}
        overdue_tasks = []

        for t in tasks:
            owner = t.owner_email or "unassigned"
            item_dict = {
                "title": t.title,
                "owner_email": t.owner_email,
                "due_date": t.due_date.isoformat() if t.due_date else None,
                "priority": t.priority,
            }
            owner_map.setdefault(owner, []).append(item_dict)

            if t.due_date and t.due_date < today:
                overdue_tasks.append(item_dict)

        # Send reminders per owner (skip unassigned)
        for owner_email, items in owner_map.items():
            if owner_email == "unassigned":
                continue
            reminder_msg = build_reminder_message(owner_email, items)
            send_slack_message(reminder_msg)

        # Escalation logic (optional MVP): notify managers if overdue exists
        if overdue_tasks:
            managers = db.query(User).filter(User.role.in_(["admin", "manager"])).all()
            for m in managers:
                esc_msg = build_escalation_message(m.email, overdue_tasks)
                send_slack_message(esc_msg)

        print(f"[Followups] Sent reminders to {len(owner_map)} owners. Overdue: {len(overdue_tasks)}")

    finally:
        db.close()


def start_scheduler():
    scheduler = BackgroundScheduler()

    scheduler.add_job(
        run_daily_followups,
        trigger="cron",
        hour=settings.FOLLOWUP_CRON_HOUR,
        minute=settings.FOLLOWUP_CRON_MINUTE,
    )

    scheduler.start()
    print(f"[Scheduler] Follow-up job scheduled daily at {settings.FOLLOWUP_CRON_HOUR}:{settings.FOLLOWUP_CRON_MINUTE:02d}")
