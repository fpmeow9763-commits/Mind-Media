"""Agent that turns gathered movie information into recommendations."""
class RecommendationAgent:
    name = "Recommendation Agent"

    def run(self, query, knowledge=None, ratings=None, web=None):
        return {
            "agent": self.name,
            "instruction": (
                "Recommend titles only when supported by the supplied context. "
                "Explain why each recommendation fits the request. Distinguish "
                "TMDB user ratings from editorial reviews. Do not invent scores, "
                "release dates, streaming availability, or facts."
            ),
            "user_request": query,
            "knowledge": knowledge or {},
            "ratings": ratings or {},
            "web": web or {}
        }
