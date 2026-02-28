from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.exceptions import BusinessRuleError, NotFoundError
from app.models.place import ProjectPlace
from app.models.project import ProjectStatus, TravelProject
from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectService:
    """Handles CRUD operations and business logic for TravelProject."""

    def get_by_id(self, db: Session, project_id: int) -> TravelProject:
        """Returns a project by ID or raises NotFoundError."""
        project = db.get(TravelProject, project_id)
        if not project:
            raise NotFoundError("TravelProject", project_id)
        return project

    def list_projects(
        self,
        db: Session,
        page: int = 1,
        page_size: int = 20,
        status: ProjectStatus | None = None,
    ) -> dict:
        """Returns a paginated list of projects, optionally filtered by status."""
        query = select(TravelProject).options(selectinload(TravelProject.places))
        if status is not None:
            query = query.where(TravelProject.status == status)

        total = db.execute(
            select(func.count()).select_from(query.subquery())
        ).scalar_one()

        offset = (page - 1) * page_size
        items = (
            db.execute(
                query.order_by(TravelProject.created_at.desc())
                .offset(offset)
                .limit(page_size)
            )
            .scalars()
            .all()
        )

        return {
            "items": list(items),
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": max(1, -(-total // page_size)),
        }

    def create(self, db: Session, data: ProjectCreate) -> TravelProject:
        """Creates a new travel project."""
        project = TravelProject(
            name=data.name,
            description=data.description,
            start_date=data.start_date,
            status=ProjectStatus.ACTIVE,
        )
        db.add(project)
        db.commit()
        db.refresh(project)
        return project

    def update(
        self, db: Session, project_id: int, data: ProjectUpdate
    ) -> TravelProject:
        """Updates allowed fields of a project."""
        project = self.get_by_id(db, project_id)

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(project, field, value)

        db.commit()
        db.refresh(project)
        return project

    def delete(self, db: Session, project_id: int) -> None:
        """Deletes a project. Raises BusinessRuleError if any places are already visited."""
        project = self.get_by_id(db, project_id)

        visited_count = db.execute(
            select(func.count()).where(
                ProjectPlace.project_id == project_id,
                ProjectPlace.is_visited,
            )
        ).scalar_one()

        if visited_count > 0:
            raise BusinessRuleError(
                f"Cannot delete project: {visited_count} place(s) have already been visited"
            )

        db.delete(project)
        db.commit()

    def check_and_complete(self, db: Session, project: TravelProject) -> None:
        """Marks the project as COMPLETED if all its places are visited."""
        if project.places and all(p.is_visited for p in project.places):
            project.status = ProjectStatus.COMPLETED
            db.commit()


project_service = ProjectService()
