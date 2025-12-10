# ===============================
# app.py - MindMate Chatbot with History Panel, Top-First Messages, Auto-scroll, Persistent History
# ===============================

import os
import json
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai   # ⬅️ CHANGED

HISTORY_FILE = "chat_history.json"

# ----------------------------
# 1️⃣ Load API key from .env
# ----------------------------
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    st.error("API key not found! Please add GEMINI_API_KEY to your .env file.")
    st.stop()

# ⬇️ NEW: configure Gemini client (old SDK style)
genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-2.5-flash")  # you can switch to "gemini-1.5-flash" if needed

# ----------------------------
# 2️⃣ Function to get AI response
# ----------------------------
def get_ai_response(user_input):
    system_prompt = (
        "You are a mental health assistant. "
        "Only give mental health, emotional support, or wellness-related advice. "
        "If the user asks anything unrelated (like coding, math, tech, etc.), "
        "politely refuse and redirect them back to mental health topics. "
        "For serious crisis (self-harm, suicide, harm to others), "
        "strongly recommend contacting local emergency services or a trusted adult/professional. "
    )

    # Old SDK: use model.generate_content(...)
    response = model.generate_content(
        [system_prompt, user_input]
    )
    return response.text

# ----------------------------
# 3️⃣ Streamlit UI Setup
# ----------------------------
st.set_page_config(page_title="MindMate", layout="centered")

# CSS for chat bubbles and background
st.markdown("""
<style>
body {background-color: #E6F0FA;}
.chat-box {padding: 10px; border-radius: 10px; margin-bottom: 10px;}
.user-msg {
    background-color: #B3E5FC; text-align: right; padding: 8px; border-radius: 10px; color: #000000;
}
.bot-msg {
    background-color: #D9EDF7; text-align: left; padding: 8px; border-radius: 10px; color: #000000;
}
.history-btn {margin: 5px; width: 100%;}
</style>
""", unsafe_allow_html=True)

st.title("🧠 MindMate - Mental Health Chatbot")

# ----------------------------
# Initialize session state
# ----------------------------
if "history" not in st.session_state:
    st.session_state.history = []

if "current_chat" not in st.session_state:
    st.session_state.current_chat = []

# Load persistent history
if os.path.exists(HISTORY_FILE):
    with open(HISTORY_FILE, "r") as f:
        st.session_state.history = json.load(f)

# ----------------------------
# Clear current chat
# ----------------------------
if st.button("Clear Current Chat"):
    st.session_state.current_chat = []

# ----------------------------
# Save history to file
# ----------------------------
def save_history():
    with open(HISTORY_FILE, "w") as f:
        json.dump(st.session_state.history, f)

# ----------------------------
# Send message function
# ----------------------------
def send_message():
    user_input = st.session_state.user_input
    if user_input.strip() == "":
        return

    # Add user message
    st.session_state.current_chat.append({"role": "user", "text": user_input})

    # Get AI response
    with st.spinner("MindMate is thinking..."):
        try:
            answer = get_ai_response(user_input)
        except Exception as e:
            answer = "⚠️ Error: Unable to get response from API."
            st.error(str(e))
        st.session_state.current_chat.append({"role": "bot", "text": answer})

    st.session_state.user_input = ""

# ----------------------------
# Text input with callback
# ----------------------------
st.text_input("Type your question here:", key="user_input", on_change=send_message)

# ----------------------------
# Display current chat (latest first) with auto-scroll
# ----------------------------
st.subheader("Current Chat")
chat_placeholder = st.empty()
with chat_placeholder.container():
    for msg in reversed(st.session_state.current_chat):
        if msg["role"] == "user":
            st.markdown(f"<div class='user-msg chat-box'>{msg['text']}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='bot-msg chat-box'>{msg['text']}</div>", unsafe_allow_html=True)
    # Auto-scroll to top (latest message)
    st.markdown("""
        <script>
        const chatBoxes = window.parent.document.querySelectorAll('.chat-box');
        if (chatBoxes.length > 0) {
            chatBoxes[0].scrollIntoView({behavior: 'smooth'});
        }
        </script>
    """, unsafe_allow_html=True)

# ----------------------------
# Save current session to history
# ----------------------------
if st.button("Save this session to history"):
    if st.session_state.current_chat:
        st.session_state.history.append(list(st.session_state.current_chat))
        st.session_state.current_chat = []
        save_history()
        st.success("Session saved to history!")

# ----------------------------
# Load a past session
# ----------------------------
def load_session(session_index):
    st.session_state.current_chat = list(st.session_state.history[session_index])

# ----------------------------
# Display history (latest first)
# ----------------------------
st.subheader("Past Sessions")
if st.session_state.history:
    for idx, session in reversed(list(enumerate(st.session_state.history))):
        with st.expander(f"Session {idx + 1}", expanded=False):
            for msg in reversed(session):
                if msg["role"] == "user":
                    st.markdown(f"<div class='user-msg chat-box'>{msg['text']}</div>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<div class='bot-msg chat-box'>{msg['text']}</div>", unsafe_allow_html=True)
            if st.button(f"Load Session {idx + 1}", key=f"load_{idx}"):
                load_session(idx)
                st.success(f"Session {idx + 1} loaded into current chat!")
