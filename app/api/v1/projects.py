from fastapi import APIRouter, Query

from app.database import DbSession
from app.models.project import ProjectStatus
from app.schemas.common import PaginatedResponse
from app.schemas.place import PlaceCreate
from app.schemas.project import (
    ProjectCreate,
    ProjectDetailResponse,
    ProjectResponse,
    ProjectUpdate,
)
from app.services.place_service import place_service
from app.services.project_service import project_service

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post("", response_model=ProjectDetailResponse, status_code=201)
def create_project(data: ProjectCreate, db: DbSession):
    """
    Create a new travel project.
    Optionally pass place_external_ids to add AIC artworks immediately (max 10).
    """
    project = project_service.create(db, data)

    if data.place_external_ids:
        for external_id in data.place_external_ids:
            place_service.add_place(
                db, project.id, PlaceCreate(external_id=external_id)
            )
        db.refresh(project)

    return project


@router.get("", response_model=PaginatedResponse[ProjectResponse])
def list_projects(
    db: DbSession,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status: ProjectStatus | None = Query(default=None),
):
    """List projects with pagination. Optionally filter by status (ACTIVE or COMPLETED)."""
    result = project_service.list_projects(db, page=page, page_size=page_size, status=status)
    return PaginatedResponse(
        items=result["items"],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        total_pages=result["total_pages"],
    )


@router.get("/{project_id}", response_model=ProjectDetailResponse)
def get_project(project_id: int, db: DbSession):
    """Get a single project with all its places."""
    return project_service.get_by_id(db, project_id)


@router.patch("/{project_id}", response_model=ProjectDetailResponse)
def update_project(project_id: int, data: ProjectUpdate, db: DbSession):
    """Update project name, description, or start date."""
    return project_service.update(db, project_id, data)


@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: int, db: DbSession):
    """Delete a project. Blocked if any of its places are already visited."""
    project_service.delete(db, project_id)
