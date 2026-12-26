# MediaMind — Multi-Agent Entertainment Assistant

A Streamlit entertainment assistant built with Gemini and six specialized agent roles.

## Features

- Supervisor agent routes each question.
- Movie & Series Knowledge Agent searches your local PDF/TXT files.
- Web Research Agent uses Tavily for current entertainment news.
- Ratings & Movie Data Agent uses TMDB for movie search, upcoming releases, popularity and metadata.
- Recommendation Agent prepares recommendation guidance from gathered evidence.
- Fact-checking Agent instructs the final synthesis to label sources and avoid unsupported claims.
- Streamlit chat interface, voice transcription and text-to-speech.

## Project structure

```text
mediamind_multi_agent/
├── app_voice.py
├── llm.py
├── agents/
│   ├── __init__.py
│   ├── supervisor.py
│   ├── movie_agent.py
│   ├── web_research_agent.py
│   ├── ratings_agent.py
│   ├── recommendation_agent.py
│   └── fact_checker_agent.py
├── tools/
│   ├── __init__.py
│   ├── tmdb.py
│   ├── web_search.py
│   └── knowledge_base.py
├── data/
├── requirements.txt
├── .env.example
└── README.md
```

## 1. Install

Use Python 3.10+ (Python 3.11 or 3.12 recommended).

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS/Linux**
```bash
source .venv/bin/activate
```

Install packages:

```bash
pip install -r requirements.txt
```

## 2. Configure API keys

Copy `.env.example` to `.env` and fill in:

- `GEMINI_API_KEY`: Google AI Studio API key.
- `TMDB_API_KEY` or `TMDB_BEARER_TOKEN`: TMDB credentials.
- `TAVILY_API_KEY`: Tavily search API key.

Get credentials:
- Gemini: https://aistudio.google.com/
- TMDB: https://www.themoviedb.org/settings/api
- Tavily: https://tavily.com/

Do not commit or share your `.env` file.

## 3. Add your existing knowledge-base PDFs

Copy your reference PDFs into `data/`. For example:

- Movie database PDF
- Web series database PDF
- Actor profiles PDF
- Entertainment genres PDF
- Entertainment reviews PDF

The knowledge-base tool extracts PDF text using `pypdf` and searches matching paragraphs. It is a lightweight keyword retrieval starter, not a vector embedding database.

## 4. Run

```bash
streamlit run app_voice.py
```

## How routing works

Every question is checked against the local knowledge base. For current or rating-related queries, the supervisor also calls TMDB and Tavily. The recommendation and fact-checking stages then provide structured guidance to Gemini for the final answer.

The agent modules are separate Python files under `agents/`; external service clients are under `tools/`.

## Important notes

- TMDB scores are TMDB user ratings, not IMDb or Rotten Tomatoes scores.
- Release dates and availability can change. Verify them against the cited source before making decisions.
- Tavily results depend on the search index and should be checked at the source URL.
- The fact-checking agent is an LLM-guided review stage, not a guarantee of truth.
- This starter version uses sequential specialist-agent calls, not a distributed agent framework. It is intentionally easy to inspect and extend.
- Voice output uses gTTS and therefore requires internet access.
- Do not put API keys in source code or upload `.env` to GitHub.
