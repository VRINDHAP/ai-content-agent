"""
NewsSource ORM Model.
Tracks monitored RSS feeds and news API endpoints.
"""

from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base
from app.models.base import UUIDMixin


class NewsSource(Base, UUIDMixin):
    __tablename__ = "news_sources"

    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    base_url: Mapped[str] = mapped_column(String(512), nullable=False)
    rss_url: Mapped[str] = mapped_column(String(512), nullable=True)
    source_type: Mapped[str] = mapped_column(String(50), default="RSS", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationships
    news_items = relationship("News", back_populates="news_source", cascade="all, delete-orphan")
