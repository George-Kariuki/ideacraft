from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import Field, Relationship, SQLModel


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(unique=True, index=True)
    password_hash: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    ideas: list["Idea"] = Relationship(back_populates="owner")


class Idea(SQLModel, table=True):
    __tablename__ = "ideas"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    owner_id: UUID = Field(foreign_key="users.id")
    title: Optional[str] = None
    raw_text: str
    status: str = Field(default="pending")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    owner: User = Relationship(back_populates="ideas")
    collaborations: list["Collaboration"] = Relationship(back_populates="idea")


class Collaboration(SQLModel, table=True):
    __tablename__ = "collaborations"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    idea_id: UUID = Field(foreign_key="ideas.id")
    collaborator_email: str = Field(index=True)
    role: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    idea: Idea = Relationship(back_populates="collaborations")


class RefreshToken(SQLModel, table=True):
    __tablename__ = "refresh_tokens"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    token_hash: str = Field(unique=True, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime
    revoked_at: Optional[datetime] = None
    replaced_by_token_hash: Optional[str] = None
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None

    user: User = Relationship()

