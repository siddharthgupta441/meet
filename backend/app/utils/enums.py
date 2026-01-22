from enum import Enum


class UserRole(str, Enum):
    admin = "admin"
    manager = "manager"
    member = "member"


class MeetingStatus(str, Enum):
    uploaded = "uploaded"
    processed = "processed"
    approved = "approved"
    synced = "synced"


class TranscriptSource(str, Enum):
    manual = "manual"
    zoom = "zoom"
    google_meet = "google_meet"


class PriorityLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class ActionItemStatus(str, Enum):
    draft = "draft"
    pending_approval = "pending_approval"
    approved = "approved"
    rejected = "rejected"
    created_in_tool = "created_in_tool"
    done = "done"


class ApprovalStatus(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class IntegrationProvider(str, Enum):
    jira = "jira"
    trello = "trello"
    asana = "asana"
    slack = "slack"
    gmail = "gmail"


class SyncJobType(str, Enum):
    create_tasks = "create_tasks"
    send_summary = "send_summary"
    send_reminders = "send_reminders"


class SyncJobStatus(str, Enum):
    queued = "queued"
    running = "running"
    success = "success"
    failed = "failed"
