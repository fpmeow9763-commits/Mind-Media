
"""MediaMind multi-agent chat and voice assistant."""

import io
import os

import streamlit as st
from dotenv import load_dotenv
from gtts import gTTS

from llm import get_client, transcribe
from agents.supervisor import SupervisorAgent


# --------------------------------------------------
# Configuration
# --------------------------------------------------

load_dotenv(override=True)

API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()
REGION = os.getenv("TMDB_REGION", "IN").strip()

st.set_page_config(
    page_title="MediaMind Multi-Agent",
    page_icon="🎬",
    layout="wide"
)


# --------------------------------------------------
# Gemini client
# --------------------------------------------------

@st.cache_resource
def cached_client(api_key):
    return get_client(api_key)


# --------------------------------------------------
# Text to speech
# --------------------------------------------------

def speak(text):
    """Convert assistant response to speech."""

    if not text or not text.strip():
        raise ValueError("No text available for speech.")

    has_hindi = any(
        0x0900 <= ord(ch) <= 0x097F
        for ch in text
    )

    lang = "hi" if has_hindi else "en"

    clean = "".join(
        ch for ch in text
        if ch not in "*#`_|>"
    ).strip()

    audio_buffer = io.BytesIO()

    tts = gTTS(text=clean, lang=lang)
    tts.write_to_fp(audio_buffer)

    audio_buffer.seek(0)

    return audio_buffer.getvalue()


# --------------------------------------------------
# Session state
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "last_audio" not in st.session_state:
    st.session_state.last_audio = None

if "voice_enabled" not in st.session_state:
    st.session_state.voice_enabled = True


def clear_chat():
    st.session_state.messages = []
    st.session_state.last_audio = None


# --------------------------------------------------
# Header
# --------------------------------------------------

st.title("🎬 MediaMind")

st.caption(
    "Your AI-powered multi-agent entertainment assistant"
)


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:

    st.header("⚙️ System")

    st.write(f"**Gemini model:** `{MODEL}`")
    st.write(f"**TMDB region:** `{REGION}`")

    st.divider()

    st.subheader("🤖 Specialist Agents")

    agents = [
        "Supervisor",
        "Movie & Series Knowledge",
        "Web Research",
        "Ratings & Movie Data",
        "Recommendation",
        "Fact-checking"
    ]

    for agent in agents:
        st.write(f"• {agent}")

    st.divider()

    st.subheader("🔊 Voice settings")

    st.session_state.voice_enabled = st.toggle(
        "Enable spoken responses",
        value=st.session_state.voice_enabled
    )

    st.button(
        "🗑️ Clear chat",
        on_click=clear_chat,
        use_container_width=True
    )


# --------------------------------------------------
# API key check
# --------------------------------------------------

if not API_KEY or API_KEY == "your_gemini_api_key":

    st.error(
        "Gemini API key is missing. "
        "Please configure GEMINI_API_KEY in your .env file."
    )

    st.stop()


# --------------------------------------------------
# Display conversation
# --------------------------------------------------

for index, message in enumerate(st.session_state.messages):

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        # Replay audio for assistant responses
        if (
            message["role"] == "assistant"
            and message.get("audio")
        ):

            st.audio(
                message["audio"],
                format="audio/mp3"
            )


# --------------------------------------------------
# Input section
# --------------------------------------------------

st.divider()

st.subheader("💬 Ask MediaMind")

st.write(
    "You can type your question or record your voice."
)

# Text input
text_prompt = st.chat_input(
    "Type your question here..."
)

# Voice input
st.subheader("🎙️ Speak to MediaMind")

recording = st.audio_input(
    "Click to record your question"
)


# --------------------------------------------------
# Determine input method
# --------------------------------------------------

prompt = None
input_method = None

# Text input takes priority if both are submitted
if text_prompt:

    prompt = text_prompt.strip()
    input_method = "text"

elif recording is not None:

    audio_bytes = recording.getvalue()
    audio_hash = hash(audio_bytes)

    if audio_hash != st.session_state.last_audio:

        try:

            with st.spinner("🎧 Understanding your voice..."):

                client = cached_client(API_KEY)

                prompt = transcribe(
                    client,
                    MODEL,
                    audio_bytes
                )

            if prompt and prompt.strip():

                prompt = prompt.strip()
                input_method = "voice"

                st.session_state.last_audio = audio_hash

                st.success(
                    f"Recognized: {prompt}"
                )

            else:

                st.warning(
                    "No speech detected. Please record again."
                )

        except Exception as error:

            st.error(
                f"Voice transcription failed: {error}"
            )


# --------------------------------------------------
# Process question
# --------------------------------------------------

if prompt:

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        try:

            with st.spinner(
                "🤖 MediaMind agents are working..."
            ):

                client = cached_client(API_KEY)

                supervisor = SupervisorAgent(
                    model=MODEL,
                    client=client
                )

                result = supervisor.run(
                    prompt,
                    history=st.session_state.messages[:-1]
                )

            reply = result.get(
                "answer",
                "Sorry, I could not generate an answer."
            )

            st.markdown(reply)

            # Agent activity
            with st.expander("🔍 View agent activity"):

                trace = result.get("agent_trace", {})

                if trace:

                    for name, status in trace.items():
                        st.write(f"**{name}:** {status}")

                else:
                    st.write("No agent activity available.")

            # Generate speech for BOTH text and voice questions
            audio_response = None

            if st.session_state.voice_enabled:

                try:

                    with st.spinner("🔊 Generating spoken response..."):

                        audio_response = speak(reply)

                    st.audio(
                        audio_response,
                        format="audio/mp3"
                    )

                except Exception as error:

                    st.warning(
                        f"Voice generation failed: {error}"
                    )

            # Save answer and audio for replay
            st.session_state.messages.append({
                "role": "assistant",
                "content": reply,
                "audio": audio_response
            })

        except Exception as error:

            st.error(
                f"MediaMind encountered an error: {error}"
            )


# --------------------------------------------------
# Footer
# --------------------------------------------------

st.divider()

st.caption(
    "MediaMind | Text Chat + Voice Input + Spoken AI Responses"
)
