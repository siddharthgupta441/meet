from datetime import date


def build_meeting_summary_message(meeting_title: str, action_items: list[dict]) -> str:
    """
    Slack-ready summary. Simple MVP, deterministic output (no LLM needed).
    """
    msg = f"*📝 Meeting Summary:* {meeting_title}\n\n*✅ Approved Action Items:*\n"
    for idx, it in enumerate(action_items, start=1):
        due = it.get("due_date") or "No due date"
        owner = it.get("owner_email") or "Unassigned"
        msg += f"{idx}. *{it['title']}*  _(Owner: {owner}, Due: {due}, Priority: {it['priority']})_\n"
    msg += "\n_Reply if any item needs change._"
    return msg


def build_reminder_message(owner_email: str, tasks: list[dict]) -> str:
    msg = f"👋 Reminder for *{owner_email}*:\n\n"
    for t in tasks:
        due = t.get("due_date") or "No due date"
        msg += f"• *{t['title']}*  _(Due: {due}, Priority: {t['priority']})_\n"
    msg += "\n✅ Please update status / share progress."
    return msg


def build_escalation_message(manager_email: str, overdue_tasks: list[dict]) -> str:
    msg = f"⚠️ Escalation: Tasks overdue (Manager: {manager_email})\n\n"
    for t in overdue_tasks:
        msg += f"• *{t['title']}*  _(Owner: {t.get('owner_email')}, Due: {t.get('due_date')})_\n"
    msg += "\nPlease follow up with owners."
    return msg
