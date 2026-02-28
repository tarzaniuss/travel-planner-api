from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class NotFoundError(Exception):
    """Raised when a requested resource does not exist in the database."""

    def __init__(self, resource: str, resource_id: int) -> None:
        self.resource = resource
        self.resource_id = resource_id
        super().__init__(f"{resource} with id {resource_id} not found")


class BusinessRuleError(Exception):
    """Raised when a request violates a business rule (e.g. duplicate place, max places)."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class AICNotFoundError(Exception):
    """Raised when an artwork ID does not exist in the AIC public API."""

    def __init__(self, external_id: int) -> None:
        self.external_id = external_id
        super().__init__(f"Artwork {external_id} not found in Art Institute of Chicago API")


class AICServiceError(Exception):
    """Raised when the AIC API is unreachable or returns an unexpected error."""

    def __init__(self, message: str = "Art Institute of Chicago API is currently unavailable") -> None:
        self.message = message
        super().__init__(message)


async def _not_found_handler(request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)},
    )


async def _business_rule_handler(request: Request, exc: BusinessRuleError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": exc.message})


async def _aic_not_found_handler(request: Request, exc: AICNotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=400,
        content={"detail": f"Artwork with id {exc.external_id} does not exist in the AIC collection"},
    )


async def _aic_service_handler(request: Request, exc: AICServiceError) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": exc.message})


def register_exception_handlers(app: FastAPI) -> None:
    """Registers all custom exception handlers on the FastAPI application."""
    app.add_exception_handler(NotFoundError, _not_found_handler)
    app.add_exception_handler(BusinessRuleError, _business_rule_handler)
    app.add_exception_handler(AICNotFoundError, _aic_not_found_handler)
    app.add_exception_handler(AICServiceError, _aic_service_handler)
