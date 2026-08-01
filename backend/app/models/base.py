"""
Base ORM Model Mixins.
Provides UUID primary key abstraction for all domain models.
"""

import uuid
from sqlalchemy import UUID
from sqlalchemy.orm import Mapped, mapped_column


class UUIDMixin:
    """Mixin providing a UUID v4 primary key column."""
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False
    )
