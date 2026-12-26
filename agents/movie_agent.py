"""Agent for the user's local movie, series, actor and genre reference files."""
from tools.knowledge_base import search_knowledge_base

class MovieKnowledgeAgent:
    name = "Movie & Series Knowledge Agent"

    def run(self, query):
        result = search_knowledge_base(query, top_k=6)
        return {
            "agent": self.name,
            "results": result.get("results", []),
            "message": result.get("message")
        }
