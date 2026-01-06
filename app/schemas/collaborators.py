from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr


class CollaboratorInvite(BaseModel):
    collaborator_email: EmailStr
    role: str


class CollaboratorResponse(BaseModel):
    id: UUID
    idea_id: UUID
    collaborator_email: str
    role: str
    created_at: datetime

