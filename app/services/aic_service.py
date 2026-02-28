import httpx

from app.config import settings
from app.exceptions import AICNotFoundError, AICServiceError

_AIC_FIELDS = "id,title,artist_display,thumbnail,description"


class AICService:
    """Client for the Art Institute of Chicago public API."""

    def __init__(self) -> None:
        self._client = httpx.Client(
            base_url=settings.AIC_BASE_URL,
            timeout=10.0,
            headers={"AIC-User-Agent": "TravelPlannerApp/1.0"},
        )

    def validate_artwork(self, external_id: int) -> dict:
        """
        Fetches artwork by ID from AIC and returns normalized data.
        Raises AICNotFoundError if the artwork does not exist.
        Raises AICServiceError if the API is unavailable.
        """
        try:
            response = self._client.get(
                f"/artworks/{external_id}",
                params={"fields": _AIC_FIELDS},
            )
        except httpx.TimeoutException:
            raise AICServiceError("Art Institute of Chicago API timed out")
        except httpx.RequestError as exc:
            raise AICServiceError(f"Art Institute of Chicago API request failed: {exc}")

        if response.status_code == 404:
            raise AICNotFoundError(external_id)
        if response.status_code != 200:
            raise AICServiceError(
                f"Art Institute of Chicago API returned unexpected status {response.status_code}"
            )

        return self._normalize(response.json()["data"])

    def _normalize(self, raw: dict) -> dict:
        """Extracts and normalizes only the fields the application needs."""
        thumbnail = raw.get("thumbnail") or {}
        return {
            "external_id": raw["id"],
            "title": raw.get("title") or "Untitled",
            "artist_display": raw.get("artist_display"),
            "thumbnail_url": thumbnail.get("lqip"),
            "thumbnail_alt_text": thumbnail.get("alt_text"),
            "artwork_description": raw.get("description"),
        }

    def close(self) -> None:
        """Closes the underlying HTTP client."""
        self._client.close()


aic_service = AICService()
