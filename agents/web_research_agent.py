"""Agent for live entertainment announcements and news."""
from tools.web_search import WebSearchClient

class WebResearchAgent:
    name = "Web Research Agent"

    def __init__(self, client=None):
        self.client = client or WebSearchClient()

    def run(self, query):
        result = self.client.search(query, max_results=6, topic="news")
        return {"agent": self.name, "data": result}
