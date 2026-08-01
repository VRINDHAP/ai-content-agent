"""
News ORM Model with NewsStatus Enum (NEW, GENERATED, APPROVED, REJECTED, PUBLISHED).
"""

from datetime import datetime, timezone
import enum
import uuid
from sqlalchemy import DateTime, Enum, Float, ForeignKey, String, Text, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base
from app.models.base import UUIDMixin


class NewsStatus(str, enum.Enum):
    NEW = "NEW"
    GENERATED = "GENERATED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    PUBLISHED = "PUBLISHED"


class News(Base, UUIDMixin):
    __tablename__ = "news"

    news_source_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("news_sources.id", ondelete="CASCADE"),
        nullable=False
    )
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    url: Mapped[str] = mapped_column(String(1024), unique=True, nullable=False)
    author: Mapped[str] = mapped_column(String(255), nullable=True)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=True)
    summary: Mapped[str] = mapped_column(Text, nullable=True)
    category: Mapped[str] = mapped_column(String(100), nullable=True)
    importance_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    status: Mapped[NewsStatus] = mapped_column(
        Enum(NewsStatus, name="news_status_enum"),
        default=NewsStatus.NEW,
        nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationships
    news_source = relationship("NewsSource", back_populates="news_items")
    generated_contents = relationship("GeneratedContent", back_populates="news", cascade="all, delete-orphan")
