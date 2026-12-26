"""Simple local PDF/text knowledge-base search.

Place your existing PDF reference files in the data/ directory.
This starter implementation extracts text from PDFs and ranks matching
paragraphs with a lightweight keyword overlap score. For larger collections,
replace this with embeddings + a vector database.
"""
from pathlib import Path
import re

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

def _load_documents():
    docs = []
    if not DATA_DIR.exists():
        return docs
    for path in DATA_DIR.rglob("*"):
        if path.suffix.lower() == ".txt":
            try:
                docs.append((path.name, path.read_text(encoding="utf-8", errors="ignore")))
            except OSError:
                pass
        elif path.suffix.lower() == ".pdf":
            try:
                from pypdf import PdfReader
                reader = PdfReader(str(path))
                text = "\n".join(page.extract_text() or "" for page in reader.pages)
                docs.append((path.name, text))
            except Exception:
                continue
    return docs

def search_knowledge_base(query, top_k=5):
    docs = _load_documents()
    if not docs:
        return {
            "results": [],
            "message": "No readable PDF or TXT files found in the data/ folder."
        }
    terms = {t.lower() for t in re.findall(r"[A-Za-z0-9]+", query) if len(t) > 2}
    scored = []
    for filename, text in docs:
        chunks = [c.strip() for c in re.split(r"\n{2,}", text) if c.strip()]
        for chunk in chunks:
            words = {t.lower() for t in re.findall(r"[A-Za-z0-9]+", chunk) if len(t) > 2}
            score = len(terms & words)
            if score:
                scored.append({
                    "source": filename, "score": score,
                    "text": chunk[:1800]
                })
    scored.sort(key=lambda item: item["score"], reverse=True)
    return {"results": scored[:top_k], "message": None}
