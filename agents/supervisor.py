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
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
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

        # Always check the local collection first.
        knowledge = self.movie_agent.run(query)
        has_local_results = bool(knowledge.get("results"))

        # Gather TMDB and web results if the query asks for current info
        # OR if the local PDFs don't have a match.
        current_terms = [
            "upcoming", "latest", "today", "this week", "news", "release date",
            "trailer", "announced", "2026", "2027", "2028", "rating", "rated",
            "score", "popular", "trending", "cast", "actor", "director", "plot",
            "movie", "film", "series", "show", "box office", "budget", "review"
        ]
        needs_external = (not has_local_results) or any(term in q for term in current_terms)

        ratings = self.ratings_agent.run(query) if needs_external else {}
        web = self.web_agent.run(query) if needs_external else {}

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

        recent_history = history[-6:]
        system = (
            "You are MediaMind, a helpful entertainment research assistant. "
            "Use the supplied local PDF reference files, TMDB data, and web-search results "
            "when they are relevant, and cite source names and URLs when present. "
            "HOWEVER, if a movie, web series, actor, or topic is NOT found in the local PDFs "
            "or external tool results, do NOT refuse to answer or say it is 'unverified'. "
            "Use your own general entertainment knowledge to give a helpful, accurate answer "
            "about the movie, cast, director, plot, or release year. "
            "TMDB vote_average is a TMDB user score, not IMDb. "
            "Keep answers natural, clear, and concise."
        )
        prompt = (
            f"Conversation history:\n{recent_history}\n\n"
            f"User question:\n{query}\n\n"
            f"Agent results and context:\n{checked}\n\n"
            "Prepare the final answer directly for the user."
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
