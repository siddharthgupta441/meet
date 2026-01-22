import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import String, DateTime, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.utils.enums import UserRole


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    org_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"))
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(200), nullable=False, unique=True, index=True)

    role: Mapped[str] = mapped_column(String(50), default=UserRole.member.value)
    hashed_password: Mapped[str | None] = mapped_column(String, nullable=True)

    created_at: Mapped = mapped_column(DateTime(timezone=True), server_default=func.now())

    organization = relationship("Organization")
