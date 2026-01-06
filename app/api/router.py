from fastapi import APIRouter

from app.api.routes import auth, ideas, collaborators, search

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(ideas.router, prefix="/ideas", tags=["ideas"])
api_router.include_router(collaborators.router, prefix="/ideas", tags=["collaborators"])
api_router.include_router(search.router, prefix="/search", tags=["search"])

