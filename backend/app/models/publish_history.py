"""
PublishHistory ORM Model with PublishPlatform Enum (INSTAGRAM, WHATSAPP).
"""

from datetime import datetime, timezone
import enum
import uuid
from sqlalchemy import DateTime, Enum, ForeignKey, String, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base
from app.models.base import UUIDMixin


class PublishPlatform(str, enum.Enum):
    INSTAGRAM = "INSTAGRAM"
    WHATSAPP = "WHATSAPP"


class PublishHistory(Base, UUIDMixin):
    __tablename__ = "publish_history"

    generated_content_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("generated_contents.id", ondelete="CASCADE"),
        nullable=False
    )
    platform: Mapped[PublishPlatform] = mapped_column(
        Enum(PublishPlatform, name="publish_platform_enum"),
        nullable=False
    )
    published_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )
    published_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    post_url: Mapped[str] = mapped_column(String(1024), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="SUCCESS", nullable=False)

    # Relationships
    generated_content = relationship("GeneratedContent", back_populates="publish_histories")
    user = relationship("User", back_populates="publish_histories")
