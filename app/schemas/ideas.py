from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class IdeaCreate(BaseModel):
    title: Optional[str] = None
    raw_text: str
    status: str = "pending"


class IdeaUpdate(BaseModel):
    title: Optional[str] = None
    raw_text: Optional[str] = None
    status: Optional[str] = None


class IdeaResponse(BaseModel):
    id: UUID
    owner_id: UUID
    title: Optional[str]
    raw_text: str
    status: str
    created_at: datetime
    updated_at: datetime

