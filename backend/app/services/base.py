"""
Generic Base Service Layer Abstraction.
Decouples API endpoints from repository implementations and business logic rules.
"""

from typing import Generic, List, Optional, TypeVar
import uuid
from app.database.base import Base
from app.repositories.base import BaseRepository

ModelType = TypeVar("ModelType", bound=Base)


class BaseService(Generic[ModelType]):
    """
    Base Service class managing domain logic with injected repositories.
    """

    def __init__(self, repository: BaseRepository[ModelType]):
        self.repository = repository

    async def get_by_id(self, id: uuid.UUID) -> Optional[ModelType]:
        return await self.repository.get_by_id(id)

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[ModelType]:
        return await self.repository.get_all(skip=skip, limit=limit)

    async def delete(self, id: uuid.UUID) -> bool:
        return await self.repository.delete(id)
