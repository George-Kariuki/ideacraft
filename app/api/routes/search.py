from typing import Annotated, List

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select

from app.core.deps import get_current_user, get_session
from app.db.models import Collaboration, Idea, User
from app.schemas.ideas import IdeaResponse

router = APIRouter()


@router.get("", response_model=List[IdeaResponse])
async def search_ideas(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[Session, Depends(get_session)],
    q: str = Query(..., description="Search query"),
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

    query_lower = q.lower()
    filtered = [
        idea
        for idea in unique_ideas
        if query_lower in (idea.title or "").lower() or query_lower in idea.raw_text.lower()
    ]
    return filtered

