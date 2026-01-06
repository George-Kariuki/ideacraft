from typing import Annotated, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.core.deps import get_current_user, get_session
from app.db.models import Collaboration, Idea, User
from app.schemas.collaborators import CollaboratorInvite, CollaboratorResponse

router = APIRouter()


@router.post("/{idea_id}/collaborators", response_model=CollaboratorResponse, status_code=status.HTTP_201_CREATED)
async def invite_collaborator(
    idea_id: UUID,
    invite_data: CollaboratorInvite,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)],
):
    if invite_data.role not in ["viewer", "editor"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role must be 'viewer' or 'editor'",
        )

    idea = session.get(Idea, idea_id)
    if not idea:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Idea not found",
        )
    if idea.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the owner can invite collaborators",
        )

    existing = session.exec(
        select(Collaboration).where(
            Collaboration.idea_id == idea_id,
            Collaboration.collaborator_email == invite_data.collaborator_email,
        )
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Collaborator already invited",
        )

    collaboration = Collaboration(
        idea_id=idea_id,
        collaborator_email=invite_data.collaborator_email,
        role=invite_data.role,
    )
    session.add(collaboration)
    session.commit()
    session.refresh(collaboration)
    return collaboration


@router.get("/{idea_id}/collaborators", response_model=List[CollaboratorResponse])
async def list_collaborators(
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
        collaboration = session.exec(
            select(Collaboration).where(
                Collaboration.idea_id == idea_id,
                Collaboration.collaborator_email == current_user.email,
            )
        ).first()
        if not collaboration:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this idea",
            )

    collaborations = session.exec(
        select(Collaboration).where(Collaboration.idea_id == idea_id)
    ).all()
    return collaborations

