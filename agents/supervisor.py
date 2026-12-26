"""Supervisor: routes a user request to specialist agents and synthesizes results."""
import os
from google import genai
from google.genai import types

from .movie_agent import MovieKnowledgeAgent
from .web_research_agent import WebResearchAgent
from .ratings_agent import RatingsAgent
from .recommendation_agent import RecommendationAgent
from .fact_checker_agent import FactCheckerAgent

class SupervisorAgent:
    def __init__(self, model=None, client=None, region=None):
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        self.client = client or genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        self.region = region or os.getenv("TMDB_REGION", "IN")
        self.movie_agent = MovieKnowledgeAgent()
        self.web_agent = WebResearchAgent()
        self.ratings_agent = RatingsAgent(region=self.region)
        self.recommendation_agent = RecommendationAgent()
        self.fact_checker_agent = FactCheckerAgent()

    def _generate(self, prompt, system_instruction):
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.3
            )
        )
        return response.text or "I couldn't generate a response. Please try again."

    def run(self, query, history=None):
        """Run relevant agents and return the synthesized response plus trace."""
        history = history or []
        q = query.lower()

        # Always check the local collection for relevant catalogue knowledge.
        knowledge = self.movie_agent.run(query)

        # Current information is gathered for time-sensitive or external questions.
        current_terms = [
            "upcoming", "latest", "today", "this week", "news", "release date",
            "trailer", "announced", "2026", "2027", "2028", "rating", "rated",
            "score", "popular", "trending"
        ]
        needs_current = any(term in q for term in current_terms)
        ratings = self.ratings_agent.run(query) if needs_current else {}
        web = self.web_agent.run(query) if needs_current else {}

        recommendation = self.recommendation_agent.run(
            query, knowledge=knowledge, ratings=ratings, web=web
        )
        context = {
            "local_knowledge": knowledge,
            "tmdb": ratings,
            "web_research": web,
            "recommendation_guidance": recommendation
        }
        checked = self.fact_checker_agent.run(context)

        recent_history = history[-8:]
        system = (
            "You are MediaMind, a helpful entertainment research assistant. "
            "Use the supplied research context as evidence. Clearly distinguish "
            "local reference-file information, TMDB data, and web-search results. "
            "Cite source names and URLs when present. Say when information is missing. "
            "Do not invent ratings, release dates, headlines, cast details, or "
            "streaming availability. TMDB vote_average is a TMDB user score, not IMDb. "
            "If the user asks a general question, answer naturally and concisely."
        )
        prompt = (
            f"Conversation history:\n{recent_history}\n\n"
            f"User question:\n{query}\n\n"
            f"Agent results and fact-checking instructions:\n{checked}\n\n"
            "Prepare the final answer. If a tool failed or an API key is missing, "
            "briefly disclose that limitation."
        )
        answer = self._generate(prompt, system)
        trace = {
            "Supervisor": "Completed routing and synthesis",
            "Movie Knowledge Agent": "Completed",
            "Ratings Agent": "Completed" if ratings else "Skipped (not needed)",
            "Web Research Agent": "Completed" if web else "Skipped (not needed)",
            "Recommendation Agent": "Prepared recommendation guidance",
            "Fact-checking Agent": "Prepared source and consistency checks"
        }
        return {"answer": answer, "agent_trace": trace, "research": context}
