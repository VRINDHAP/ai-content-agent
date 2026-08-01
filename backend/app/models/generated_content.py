"""
GeneratedContent ORM Model.
Stores generated platform copy, hashtags, image prompt, and carousel contents.
"""

from datetime import datetime, timezone
import uuid
from sqlalchemy import DateTime, ForeignKey, String, Text, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base
from app.models.base import UUIDMixin


class GeneratedContent(Base, UUIDMixin):
    __tablename__ = "generated_contents"

    news_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("news.id", ondelete="CASCADE"),
        nullable=False
    )
    instagram_caption: Mapped[str] = mapped_column(Text, nullable=False)
    whatsapp_message: Mapped[str] = mapped_column(Text, nullable=False)
    hashtags: Mapped[str] = mapped_column(Text, nullable=False)
    image_prompt: Mapped[str] = mapped_column(Text, nullable=False)
    carousel_content: Mapped[str] = mapped_column(Text, nullable=False)
    generation_status: Mapped[str] = mapped_column(String(50), default="PENDING", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationships
    news = relationship("News", back_populates="generated_contents")
    approvals = relationship("Approval", back_populates="generated_content", cascade="all, delete-orphan")
    publish_histories = relationship("PublishHistory", back_populates="generated_content", cascade="all, delete-orphan")
