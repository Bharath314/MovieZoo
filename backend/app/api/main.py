from fastapi import APIRouter

from app.api.routes.auth import router as auth_router
from app.api.routes.users import router as user_router
from app.api.routes.venues import router as venue_router

api_router = APIRouter()
api_router.include_router(user_router.router)
api_router.include_router(auth_router.router)
api_router.include_router(venue_router.router)
