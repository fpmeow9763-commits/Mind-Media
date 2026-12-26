"""Tavily web search client for current entertainment information."""
import os
import requests

class WebSearchClient:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("TAVILY_API_KEY", "")

    def search(self, query, max_results=6, topic="news"):
        if not self.api_key:
            return {"error": "TAVILY_API_KEY is not configured.", "results": []}
        try:
            response = requests.post(
                "https://api.tavily.com/search",
                json={
                    "api_key": self.api_key,
                    "query": query,
                    "topic": topic,
                    "search_depth": "advanced",
                    "max_results": max_results,
                    "include_answer": True
                },
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            return {"error": f"Web search failed: {exc}", "results": []}
