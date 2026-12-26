"""Compatibility layer used by app_voice.py."""
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from agents.supervisor import SupervisorAgent

load_dotenv()

def get_client(api_key=None):
    return genai.Client(api_key=api_key or os.getenv("GEMINI_API_KEY"))

def stream_reply(client, model, history, prompt):
    """Yield a completed multi-agent answer in one chunk for Streamlit compatibility."""
    supervisor = SupervisorAgent(model=model, client=client)
    result = supervisor.run(prompt, history=history)
    yield result["answer"]

def transcribe(client, model, audio: bytes):
    response = client.models.generate_content(
        model=model,
        contents=[
            "Transcribe exactly what is spoken. Return only the words.",
            types.Part.from_bytes(data=audio, mime_type="audio/wav")
        ]
    )
    return (response.text or "").strip()
