from fastapi import APIRouter

from app.database import DbSession
from app.schemas.place import PlaceCreate, PlaceResponse, PlaceUpdate
from app.services.place_service import place_service

router = APIRouter(prefix="/projects/{project_id}/places", tags=["Places"])


@router.post("", response_model=PlaceResponse, status_code=201)
def add_place(project_id: int, data: PlaceCreate, db: DbSession):
    """Add an AIC artwork to a project. Validates existence in AIC API."""
    return place_service.add_place(db, project_id, data)


@router.get("", response_model=list[PlaceResponse])
def list_places(project_id: int, db: DbSession):
    """List all places within a project."""
    return place_service.list_places(db, project_id)


@router.get("/{place_id}", response_model=PlaceResponse)
def get_place(project_id: int, place_id: int, db: DbSession):
    """Get a single place within a project."""
    return place_service.get_by_id(db, project_id, place_id)


@router.patch("/{place_id}", response_model=PlaceResponse)
def update_place(project_id: int, place_id: int, data: PlaceUpdate, db: DbSession):
    """Update notes or visited status of a place. Auto-completes project when all places are visited."""
    return place_service.update_place(db, project_id, place_id, data)
