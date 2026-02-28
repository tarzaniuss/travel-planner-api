from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.v1.router import api_v1_router
from app.database import create_tables
from app.exceptions import register_exception_handlers
from app.services.aic_service import aic_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield
    aic_service.close()


app = FastAPI(
    title="Travel Planner API",
    description=(
        "Plan your cultural trips by collecting artworks from the "
        "Art Institute of Chicago as places to visit."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

register_exception_handlers(app)
app.include_router(api_v1_router)


@app.get("/health", tags=["Health"])
def health_check():
    """Public health check endpoint."""
    return {"status": "ok", "version": "1.0.0"}
