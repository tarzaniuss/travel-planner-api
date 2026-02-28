from fastapi import APIRouter, Depends

from app.api.v1 import places, projects
from app.dependencies import get_current_user

api_v1_router = APIRouter(prefix="/api/v1", dependencies=[Depends(get_current_user)])
api_v1_router.include_router(projects.router)
api_v1_router.include_router(places.router)
