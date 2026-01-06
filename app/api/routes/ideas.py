from typing import Annotated, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.core.deps import get_current_user, get_session
from app.db.models import Collaboration, Idea, User
from app.schemas.ideas import IdeaCreate, IdeaResponse, IdeaUpdate

router = APIRouter()


def can_access_idea(session: Session, user: User, idea_id: UUID) -> Idea:
    idea = session.get(Idea, idea_id)
    if not idea:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Idea not found",
        )
    if idea.owner_id != user.id:
        collaboration = session.exec(
            select(Collaboration).where(
                Collaboration.idea_id == idea_id,
                Collaboration.collaborator_email == user.email,
            )
        ).first()
        if not collaboration:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this idea",
            )
    return idea


def can_edit_idea(session: Session, user: User, idea_id: UUID) -> Idea:
    idea = can_access_idea(session, user, idea_id)
    if idea.owner_id != user.id:
        collaboration = session.exec(
            select(Collaboration).where(
                Collaboration.idea_id == idea_id,
                Collaboration.collaborator_email == user.email,
                Collaboration.role == "editor",
            )
        ).first()
        if not collaboration:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to edit this idea",
            )
    return idea


@router.post("", response_model=IdeaResponse, status_code=status.HTTP_201_CREATED)
async def create_idea(
    idea_data: IdeaCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)],
):
    idea = Idea(
        owner_id=current_user.id,
        title=idea_data.title,
        raw_text=idea_data.raw_text,
        status=idea_data.status,
    )
    session.add(idea)
    session.commit()
    session.refresh(idea)
    return idea


@router.get("", response_model=List[IdeaResponse])
async def list_ideas(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)],
):
    owned_ideas = session.exec(select(Idea).where(Idea.owner_id == current_user.id)).all()
    collaborations = session.exec(
        select(Collaboration).where(Collaboration.collaborator_email == current_user.email)
    ).all()
    collaborated_idea_ids = [c.idea_id for c in collaborations]
    collaborated_ideas = (
        session.exec(select(Idea).where(Idea.id.in_(collaborated_idea_ids))).all()
        if collaborated_idea_ids
        else []
    )
    all_ideas = list(owned_ideas) + list(collaborated_ideas)
    seen_ids = set()
    unique_ideas = []
    for idea in all_ideas:
        if idea.id not in seen_ids:
            seen_ids.add(idea.id)
            unique_ideas.append(idea)
    return unique_ideas


@router.get("/{idea_id}", response_model=IdeaResponse)
async def get_idea(
    idea_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)],
):
    idea = can_access_idea(session, current_user, idea_id)
    return idea


@router.put("/{idea_id}", response_model=IdeaResponse)
async def update_idea(
    idea_id: UUID,
    idea_data: IdeaUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)],
):
    idea = can_edit_idea(session, current_user, idea_id)

    update_data = idea_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(idea, field, value)
    from datetime import datetime
    idea.updated_at = datetime.utcnow()

    session.add(idea)
    session.commit()
    session.refresh(idea)
    return idea


@router.delete("/{idea_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_idea(
    idea_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)],
):
    idea = session.get(Idea, idea_id)
    if not idea:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Idea not found",
        )
    if idea.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the owner can delete an idea",
        )
    session.delete(idea)
    session.commit()
    return None

