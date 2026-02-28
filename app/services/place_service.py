from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.exceptions import BusinessRuleError, NotFoundError
from app.models.place import ProjectPlace
from app.schemas.place import PlaceCreate, PlaceUpdate
from app.services.aic_service import aic_service
from app.services.project_service import project_service


class PlaceService:
    """Handles CRUD operations and business logic for ProjectPlace."""

    def get_by_id(self, db: Session, project_id: int, place_id: int) -> ProjectPlace:
        """Returns a place by ID scoped to the given project or raises NotFoundError."""
        place = db.execute(
            select(ProjectPlace).where(
                ProjectPlace.id == place_id,
                ProjectPlace.project_id == project_id,
            )
        ).scalar_one_or_none()

        if not place:
            raise NotFoundError("ProjectPlace", place_id)
        return place

    def list_places(self, db: Session, project_id: int) -> list[ProjectPlace]:
        """Returns all places for a project, ordered by creation date."""
        project_service.get_by_id(db, project_id)
        return (
            db.execute(
                select(ProjectPlace)
                .where(ProjectPlace.project_id == project_id)
                .order_by(ProjectPlace.created_at.asc())
            )
            .scalars()
            .all()
        )

    def add_place(self, db: Session, project_id: int, data: PlaceCreate) -> ProjectPlace:
        """
        Adds an AIC artwork to the project as a place.
        Validates existence in AIC API, enforces max limit and duplicate rules.
        """
        project_service.get_by_id(db, project_id)

        current_count = db.execute(
            select(func.count()).where(ProjectPlace.project_id == project_id)
        ).scalar_one()

        if current_count >= settings.PROJECT_MAX_PLACES:
            raise BusinessRuleError(
                f"Project already has the maximum of {settings.PROJECT_MAX_PLACES} places"
            )

        existing = db.execute(
            select(ProjectPlace).where(
                ProjectPlace.project_id == project_id,
                ProjectPlace.external_id == data.external_id,
            )
        ).scalar_one_or_none()

        if existing:
            raise BusinessRuleError(
                f"Artwork {data.external_id} is already added to this project"
            )

        artwork = aic_service.validate_artwork(data.external_id)

        place = ProjectPlace(
            project_id=project_id,
            external_id=artwork["external_id"],
            title=artwork["title"],
            artist_display=artwork["artist_display"],
            thumbnail_url=artwork["thumbnail_url"],
            thumbnail_alt_text=artwork["thumbnail_alt_text"],
            artwork_description=artwork["artwork_description"],
            notes=data.notes,
            is_visited=False,
        )
        db.add(place)
        db.commit()
        db.refresh(place)
        return place

    def update_place(
        self, db: Session, project_id: int, place_id: int, data: PlaceUpdate
    ) -> ProjectPlace:
        """Updates notes and/or visited status of a place. Auto-completes project if all visited."""
        place = self.get_by_id(db, project_id, place_id)
        project = project_service.get_by_id(db, project_id)

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(place, field, value)

        db.commit()
        db.refresh(place)
        db.refresh(project)

        project_service.check_and_complete(db, project)

        return place


place_service = PlaceService()
