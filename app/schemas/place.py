from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PlaceCreate(BaseModel):
    external_id: int = Field(..., gt=0, description="AIC artwork ID")
    notes: str | None = None


class PlaceUpdate(BaseModel):
    notes: str | None = None
    is_visited: bool | None = None


class PlaceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    external_id: int
    title: str
    artist_display: str | None
    thumbnail_url: str | None
    thumbnail_alt_text: str | None
    artwork_description: str | None
    notes: str | None
    is_visited: bool
    created_at: datetime
    updated_at: datetime
