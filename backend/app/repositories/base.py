"""
Generic Asynchronous Base Repository Abstraction.
Encapsulates common database CRUD operations with SQLAlchemy 2.0.
"""

from typing import Generic, List, Optional, Type, TypeVar, Any
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """
    Generic Repository providing async CRUD methods for SQLAlchemy 2.0 ORM models.
    """

    def __init__(self, model: Type[ModelType], session: AsyncSession):
        """
        Initializes repository with target ORM model class and async session instance.
        """
        self.model = model
        self.session = session

    async def get_by_id(self, id: uuid.UUID | Any) -> Optional[ModelType]:
        """Fetch a single record by primary key UUID."""
        result = await self.session.execute(select(self.model).where(self.model.id == id))
        return result.scalars().first()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[ModelType]:
        """Fetch records with pagination support."""
        result = await self.session.execute(select(self.model).offset(skip).limit(limit))
        return list(result.scalars().all())

    async def create(self, obj_in: ModelType) -> ModelType:
        """Create and persist a new record."""
        self.session.add(obj_in)
        await self.session.commit()
        await self.session.refresh(obj_in)
        return obj_in

    async def update(self, db_obj: ModelType, obj_in: dict[str, Any]) -> ModelType:
        """Update fields on an existing record."""
        for field, value in obj_in.items():
            if hasattr(db_obj, field) and value is not None:
                setattr(db_obj, field, value)
        await self.session.commit()
        await self.session.refresh(db_obj)
        return db_obj

    async def delete(self, id: uuid.UUID | Any) -> bool:
        """Delete a record by primary key UUID."""
        obj = await self.get_by_id(id)
        if obj:
            await self.session.delete(obj)
            await self.session.commit()
            return True
        return False
