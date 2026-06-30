# ==============================
# Production-Ready Streamlit Chat App
# ==============================

import streamlit as st
from openai import OpenAI
import os
from dotenv import load_dotenv
import json
from datetime import datetime

# -----------------------
# Load environment variables
# -----------------------
load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")

if not API_KEY:
    st.error("❌ OPENROUTER_API_KEY not found. Add it to your .env file.")
    st.stop()

# -----------------------
# Initialize Client
# -----------------------
client = OpenAI(
    api_key=API_KEY,
    base_url="https://openrouter.ai/api/v1"
)

# -----------------------
# Page Config
# -----------------------
st.set_page_config(page_title="AI Chat App", page_icon="🤖", layout="wide")

# -----------------------
# Sidebar
# -----------------------
st.sidebar.title("⚙️ Settings")

model = st.sidebar.selectbox(
    "Choose Model",
    [
        "deepseek/deepseek-chat",
        "openai/gpt-4o-mini",
        "mistralai/mistral-7b-instruct"
    ]
)

# Theme toggle
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

if st.sidebar.toggle("🌙 Dark Mode", value=True):
    st.session_state.dark_mode = True
else:
    st.session_state.dark_mode = False

# Clear chat
if st.sidebar.button("🗑️ Clear Chat"):
    st.session_state.clear()
    st.rerun()

# Download chat
if st.sidebar.button("⬇️ Download Chat"):
    chat_json = json.dumps(st.session_state.get("messages", []), indent=2)
    st.sidebar.download_button(
        label="Download",
        data=chat_json,
        file_name=f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        mime="application/json"
    )

# -----------------------
# Chat State
# -----------------------
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "You are a helpful AI assistant."}
    ]

# -----------------------
# Title
# -----------------------
st.title("🤖 Production AI Chat App")

# -----------------------
# Display Chat
# -----------------------
for msg in st.session_state.messages:
    if msg["role"] != "system":
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

# -----------------------
# Chat Input
# -----------------------
prompt = st.chat_input("Ask anything...")

if prompt:
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.write(prompt)

    # Assistant response
    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_reply = ""

        try:
            with st.spinner("Thinking..."):
                stream = client.chat.completions.create(
                    model=model,
                    messages=st.session_state.messages[-10:],
                    stream=True,
                    extra_headers={
                        "HTTP-Referer": "http://localhost:8501",
                        "X-Title": "Production Chat App"
                    }
                )

                for chunk in stream:
                    if chunk.choices and chunk.choices[0].delta:
                        content = chunk.choices[0].delta.content
                        if content:
                            full_reply += content
                            placeholder.write(full_reply)

        except Exception as e:
            full_reply = f"❌ Error: {str(e)}"
            placeholder.write(full_reply)

    # Save response
    st.session_state.messages.append({"role": "assistant", "content": full_reply})

# -----------------------
# Footer
# -----------------------
st.markdown("---")
st.markdown("Built with ❤️ using Streamlit + OpenRouter")

from dotenv import load_dotenv
import os

load_dotenv()

print(os.getenv("OPENAI_API_KEY"))
