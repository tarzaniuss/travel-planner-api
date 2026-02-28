from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator

from app.models.project import ProjectStatus
from app.schemas.place import PlaceResponse


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: str | None = None
    start_date: date | None = None
    place_external_ids: list[int] | None = Field(
        default=None,
        description="Optional list of AIC artwork IDs to add immediately on creation (max 10)",
    )

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, name: str) -> str:
        if not name.strip():
            raise ValueError("name must not be blank")
        return name.strip()

    @field_validator("place_external_ids")
    @classmethod
    def validate_place_ids(cls, place_ids: list[int] | None) -> list[int] | None:
        if place_ids is not None:
            if len(place_ids) > 10:
                raise ValueError("Cannot add more than 10 places at once")
            if len(place_ids) != len(set(place_ids)):
                raise ValueError("place_external_ids must not contain duplicates")
        return place_ids


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    start_date: date | None = None

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, name: str | None) -> str | None:
        if name is not None and not name.strip():
            raise ValueError("name must not be blank")
        return name.strip() if name else name


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    start_date: date | None
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime

    # Loaded from ORM relationship but excluded from serialization.
    # Used only to compute places_count and visited_count.
    places: list[PlaceResponse] = Field(default=[], exclude=True)

    @computed_field
    @property
    def places_count(self) -> int:
        return len(self.places)

    @computed_field
    @property
    def visited_count(self) -> int:
        return sum(1 for p in self.places if p.is_visited)


class ProjectDetailResponse(ProjectResponse):
    """Extended project response that includes the full list of places."""

    places: list[PlaceResponse] = []
