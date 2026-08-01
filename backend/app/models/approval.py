"""
Approval ORM Model with ApprovalStatus Enum (PENDING, APPROVED, REJECTED).
"""

from datetime import datetime
import enum
import uuid
from sqlalchemy import DateTime, Enum, ForeignKey, Text, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base
from app.models.base import UUIDMixin


class ApprovalStatus(str, enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class Approval(Base, UUIDMixin):
    __tablename__ = "approvals"

    generated_content_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("generated_contents.id", ondelete="CASCADE"),
        nullable=False
    )
    approved_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )
    status: Mapped[ApprovalStatus] = mapped_column(
        Enum(ApprovalStatus, name="approval_status_enum"),
        default=ApprovalStatus.PENDING,
        nullable=False
    )
    comment: Mapped[str] = mapped_column(Text, nullable=True)
    approved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    generated_content = relationship("GeneratedContent", back_populates="approvals")
    user = relationship("User", back_populates="approvals")
