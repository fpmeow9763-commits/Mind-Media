"""Small TMDB API client. Uses TMDB v3 API key or Bearer read token."""
import os
import requests

BASE_URL = "https://api.themoviedb.org/3"

class TMDBClient:
    def __init__(self, api_key=None, bearer_token=None):
        self.api_key = api_key or os.getenv("TMDB_API_KEY", "")
        self.bearer_token = bearer_token or os.getenv("TMDB_BEARER_TOKEN", "")

    def _get(self, endpoint, params=None):
        if not self.api_key and not self.bearer_token:
            return {"error": "TMDB credentials are not configured."}
        headers = {}
        if self.bearer_token:
            headers["Authorization"] = f"Bearer {self.bearer_token}"
        query = dict(params or {})
        if self.api_key:
            query["api_key"] = self.api_key
        try:
            response = requests.get(
                f"{BASE_URL}/{endpoint.lstrip('/')}",
                params=query, headers=headers, timeout=20
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            return {"error": f"TMDB request failed: {exc}"}

    def search_movies(self, query, region="IN", language="en-US"):
        return self._get("search/movie", {
            "query": query, "region": region, "language": language,
            "include_adult": "false"
        })

    def upcoming_movies(self, region="IN", language="en-US", page=1):
        return self._get("movie/upcoming", {
            "region": region, "language": language, "page": page
        })

    def movie_details(self, movie_id, language="en-US"):
        return self._get(f"movie/{movie_id}", {"language": language})

    def movie_credits(self, movie_id):
        return self._get(f"movie/{movie_id}/credits")

    def popular_movies(self, region="IN", language="en-US", page=1):
        return self._get("movie/popular", {
            "region": region, "language": language, "page": page
        })
