"""Pexels API client for fetching photos."""

import os
import requests


class PexelsClient:
    BASE_URL = "https://api.pexels.com/v1"

    def __init__(self, api_key: str | None = None):
        self.session = requests.Session()
        self.session.headers["Authorization"] = api_key or os.environ["PEXELS_API_KEY"]

    def _get(self, endpoint: str, params: dict) -> dict:
        params = {k: v for k, v in params.items() if v is not None}
        resp = self.session.get(f"{self.BASE_URL}{endpoint}", params=params)
        resp.raise_for_status()
        return resp.json()

    def search_photos(
        self,
        query: str,
        orientation: str | None = None,
        size: str | None = None,
        color: str | None = None,
        page: int = 1,
        per_page: int = 15,
    ) -> dict:
        """Search photos by keyword.

        orientation: 'landscape', 'portrait', or 'square'
        size: 'large' (24MP+), 'medium' (12MP+), 'small' (4MP+)
        color: hex code (e.g. '#ffffff') or color name
        """
        return self._get("/search", {
            "query": query,
            "orientation": orientation,
            "size": size,
            "color": color,
            "page": page,
            "per_page": per_page,
        })

    def get_curated(self, page: int = 1, per_page: int = 15) -> dict:
        """Fetch curated photos from Pexels editorial team."""
        return self._get("/curated", {"page": page, "per_page": per_page})

    def get_photo(self, photo_id: int) -> dict:
        """Fetch a single photo by ID."""
        return self._get(f"/photos/{photo_id}", {})


def extract_photos(response: dict) -> list[dict]:
    """Extract a simplified list of photo dicts from a search/curated response."""
    photos = []
    for p in response.get("photos", []):
        photos.append({
            "id": p["id"],
            "alt": p.get("alt", ""),
            "photographer": p["photographer"],
            "url": p["url"],
            "src": p["src"],
            "avg_color": p.get("avg_color"),
            "width": p["width"],
            "height": p["height"],
        })
    return photos
