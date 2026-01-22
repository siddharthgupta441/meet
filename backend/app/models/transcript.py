import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import String, DateTime, func, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.utils.enums import TranscriptSource


class MeetingTranscript(Base):
    __tablename__ = "meeting_transcripts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    meeting_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("meetings.id", ondelete="CASCADE"))

    transcript_text: Mapped[str] = mapped_column(Text, nullable=False)
    transcript_source: Mapped[str] = mapped_column(String(50), default=TranscriptSource.manual.value)
    language: Mapped[str] = mapped_column(String(30), default="en")

    created_at: Mapped = mapped_column(DateTime(timezone=True), server_default=func.now())

    meeting = relationship("Meeting", back_populates="transcripts")
