"""Compatibility layer used by app_voice.py."""
import os
import time
import random
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from agents.supervisor import SupervisorAgent

load_dotenv()

# Active fallback chain (gemini-2.5-flash removed)
FALLBACK_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.6-flash",
]

def _get_model_chain(primary_model: str) -> list[str]:
    """Return unique models starting with the requested primary_model."""
    chain = [primary_model]
    for m in FALLBACK_MODELS:
        if m not in chain:
            chain.append(m)
    return chain

def _is_retryable_error(exc: Exception) -> bool:
    """Detect 503 UNAVAILABLE or 429 RESOURCE_EXHAUSTED errors."""
    if isinstance(exc, errors.APIError):
        return exc.code in (429, 503)
    msg = str(exc).upper()
    return "503" in msg or "UNAVAILABLE" in msg or "429" in msg or "RESOURCE_EXHAUSTED" in msg

def get_client(api_key=None):
    return genai.Client(api_key=api_key or os.getenv("GEMINI_API_KEY"))

def stream_reply(client, model, history, prompt):
    """Yield a completed multi-agent answer with 503/429 retry and model fallback."""
    # Keep only the last 6 messages to stay under the 250k TPM Free Tier limit
    recent_history = history[-6:] if history else []

    last_error = None
    for candidate_model in _get_model_chain(model):
        for attempt in range(3):
            try:
                supervisor = SupervisorAgent(model=candidate_model, client=client)
                result = supervisor.run(prompt, history=recent_history)
                yield result["answer"]
                return
            except Exception as e:
                if _is_retryable_error(e):
                    last_error = e
                    msg = str(e).upper()
                    wait_time = 12 if ("429" in msg or "RESOURCE_EXHAUSTED" in msg) else (2 ** attempt) + random.uniform(0, 1)
                    time.sleep(wait_time)
                else:
                    raise e
    raise RuntimeError(
        f"All models are currently overloaded. Last error: {last_error}"
    )

def transcribe(client, model, audio: bytes):
    """Transcribe audio with 503/429 retry and model fallback."""
    last_error = None
    for candidate_model in _get_model_chain(model):
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=candidate_model,
                    contents=[
                        "Transcribe exactly what is spoken. Return only the words.",
                        types.Part.from_bytes(data=audio, mime_type="audio/wav"),
                    ],
                )
                return (response.text or "").strip()
            except Exception as e:
                if _is_retryable_error(e):
                    last_error = e
                    msg = str(e).upper()
                    wait_time = 12 if ("429" in msg or "RESOURCE_EXHAUSTED" in msg) else (2 ** attempt) + random.uniform(0, 1)
                    time.sleep(wait_time)
                else:
                    raise e
    raise RuntimeError(
        f"Audio transcription failed because all models are overloaded. Last error: {last_error}"
    )
