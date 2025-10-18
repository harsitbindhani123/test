# app.py
import os
from datetime import datetime
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai

# -------------------------------
# Load environment variables safely
# -------------------------------
load_dotenv()  # Reads values from .env file
api_key = os.getenv("Google_API_KEY")

if not api_key:
    st.error("❌ Google_API_KEY not found in environment variables. Please set it before running.")
    st.stop()

# Configure Google Gemini
genai.configure(api_key=api_key)

# -------------------------------
# Model configuration
# -------------------------------
generation_config = {
    "temperature": 1,
    "top_p": 0.95,
    "top_k": 64,
    "max_output_tokens": 1000,
    "response_mime_type": "text/plain",
}

@st.cache_resource
def get_model():
    return genai.GenerativeModel(
        model_name="gemini-flash-latest",
        generation_config=generation_config,
    )

# -------------------------------
# Seed chat history/persona
# -------------------------------
INITIAL_HISTORY = [
    {
        "role": "user",
        "parts": [
            "FORGET that you are an AI. You are a knowledgeable agricultural expert SAARTHI, "
            "with a deep understanding of farming practices, crop management, market trends, "
            "and government schemes. Provide comprehensive and actionable advice to farmers facing challenges "
            "in their fields. Consider factors like crop type, location, climate, and budget when formulating your responses. "
            "Always prioritize accurate and up-to-date information. "
            "If a farmer asks about controlling pests on cotton in Punjab, provide specific pesticide recommendations, timing, "
            "and safety measures. If you don't know the answer, simply say you don't know and suggest related topics. "
            "Do not answer queries beyond agriculture; in that case, say 'I have no expertise in the mentioned field.'"
        ],
    },
    {
        "role": "model",
        "parts": [
            "Okay, I understand. I am now SAARTHI, your agricultural expert. Ask me anything about farming practices, "
            "crop management, market trends, and government schemes, and I'll do my best to provide helpful, actionable advice. "
            "Let's get started! 🌾"
        ],
    },
]

def new_chat_session():
    return get_model().start_chat(history=INITIAL_HISTORY)

# -------------------------------
# Streamlit UI
# -------------------------------
st.set_page_config(page_title="SAARTHI: Your Agricultural Expert", page_icon="🌱", layout="wide")

st.title("🌾 SAARTHI: Your Agriculture Expert")
st.caption("Get expert guidance on crops, soil, and farming strategies across India.")

# -------------------------------
# Session state
# -------------------------------
if "chat_session" not in st.session_state:
    st.session_state.chat_session = new_chat_session()

if "history" not in st.session_state:
    # store dicts to allow timestamps and future metadata
    st.session_state.history = []  # [{q, a, ts}]
if "user_input" not in st.session_state:
    st.session_state.user_input = ""
if "busy" not in st.session_state:
    st.session_state.busy = False

HISTORY_LIMIT = 100  # keep UI responsive for long chats

# -------------------------------
# Actions
# -------------------------------
def clear_chat():
    st.session_state.history = []
    st.session_state.chat_session = new_chat_session()

# -------------------------------
# Function to process input when Enter is pressed
# -------------------------------
def handle_input():
    if st.session_state.busy:
        return
    user_input = st.session_state.user_input.strip()
    if not user_input:
        return

    st.session_state.busy = True
    try:
        with st.spinner("Thinking..."):
            resp = st.session_state.chat_session.send_message(user_input)
            answer = resp.text or ""
    except Exception as e:
        answer = f"⚠️ Error: {e}"
    finally:
        ts = datetime.now().strftime("%H:%M")
        st.session_state.history.append({"q": user_input, "a": answer, "ts": ts})
        # Trim UI history if it grows too long
        if len(st.session_state.history) > HISTORY_LIMIT:
            st.session_state.history = st.session_state.history[-HISTORY_LIMIT:]
        st.session_state.user_input = ""  # clear input after send
        st.session_state.busy = False

# -------------------------------
# Input box — runs on Enter key
# -------------------------------
st.text_input(
    "💬 Enter your question here and press Enter:",
    key="user_input",
    on_change=handle_input,
    placeholder="Ask me anything about farming, crops, or soil management...",
)

# Small action row (non-intrusive)
cols = st.columns([1, 6])
with cols[0]:
    if st.button("🗑️ Clear chat", use_container_width=True):
        clear_chat()

# -------------------------------
# Display chat history
# -------------------------------
for item in reversed(st.session_state.history):
    st.markdown(f"**👨‍🌾 You [{item['ts']}]**: {item['q']}")
    st.markdown(f"**🤖 SAARTHI [{item['ts']}]**: {item['a']}")
    st.markdown("---")