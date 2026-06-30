import streamlit as st
from openai import OpenAI
import os
from dotenv import load_dotenv
from streamlit_mic_recorder import mic_recorder
from gtts import gTTS
import tempfile

# -----------------------
# Load ENV
# -----------------------
load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Clients
chat_client = OpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1"
)

voice_client = OpenAI(api_key=OPENAI_API_KEY)

# -----------------------
# Page
# -----------------------
st.set_page_config(page_title="Voice AI", page_icon="🎤")
st.title("🎤 ChatGPT Voice Mode")

# -----------------------
# Session
# -----------------------
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "You are a helpful voice assistant."}
    ]

# -----------------------
# 🎤 Record Voice
# -----------------------
st.subheader("Speak")

audio = mic_recorder(
    start_prompt="🎙️ Start",
    stop_prompt="⏹️ Stop",
    key="voice"
)

# -----------------------
# 🧾 Transcribe
# -----------------------
def transcribe(audio_bytes):
    try:
        response = voice_client.audio.transcriptions.create(
            file=("audio.wav", audio_bytes),
            model="gpt-4o-mini-transcribe"
        )
        return response.text
    except Exception as e:
        st.error(f"Transcription error: {e}")
        return None

# -----------------------
# 🤖 Chat
# -----------------------
def get_ai_response(messages):
    try:
        response = chat_client.chat.completions.create(
            model="openai/gpt-4o-mini",
            messages=messages
        )
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"Chat error: {e}")
        return "Error"

# -----------------------
# 🔊 Text → Speech
# -----------------------
def speak(text):
    tts = gTTS(text)
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(temp_file.name)
    return temp_file.name

# -----------------------
# Flow
# -----------------------
if audio:
    with st.spinner("Listening..."):
        user_text = transcribe(audio["bytes"])

    if user_text:
        st.write(f"🗣️ You: {user_text}")

        st.session_state.messages.append(
            {"role": "user", "content": user_text}
        )

        with st.spinner("Thinking..."):
            reply = get_ai_response(st.session_state.messages)

        st.write(f"🤖 AI: {reply}")

        st.session_state.messages.append(
            {"role": "assistant", "content": reply}
        )

        # 🔊 Speak response
        audio_file = speak(reply)
        st.audio(audio_file)