import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import String, Date, DateTime, func, ForeignKey, Text, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.utils.enums import ActionItemStatus, PriorityLevel


class ActionItem(Base):
    __tablename__ = "action_items"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    meeting_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("meetings.id", ondelete="CASCADE"))

    title: Mapped[str] = mapped_column(String(250), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    owner_email: Mapped[str | None] = mapped_column(String(200))
    owner_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))

    priority: Mapped[str] = mapped_column(String(30), default=PriorityLevel.medium.value)
    due_date: Mapped = mapped_column(Date, nullable=True)

    status: Mapped[str] = mapped_column(String(30), default=ActionItemStatus.draft.value)

    confidence_score: Mapped[float] = mapped_column(Numeric(4, 3), default=0.000)
    evidence_excerpt: Mapped[str | None] = mapped_column(Text)

    external_tool: Mapped[str | None] = mapped_column(String(40))
    external_task_id: Mapped[str | None] = mapped_column(String(120))

    created_at: Mapped = mapped_column(DateTime(timezone=True), server_default=func.now())

    meeting = relationship("Meeting", back_populates="action_items")
