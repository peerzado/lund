import streamlit as st
import google.generativeai as genai
import time
import os
from dotenv import load_dotenv

# -- Load .env --
load_dotenv()

# -- Page Config --
st.set_page_config(
    page_title="✦ NOVA AI",
    page_icon="✦",
    layout="centered"
)

# -- Advanced Light & High-Readability UI Styling --
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@500;700&display=swap');

    /* Main App Background - Light & Clean */
    .stApp {
        background: #f8fafc;
        color: #1e293b;
        font-family: 'Inter', sans-serif;
        font-size: 1.1rem; /* Increased base font size */
    }

    /* Sidebar Styling - Light Glassmorphism */
    [data-testid="stSidebar"] {
        background-color: rgba(255, 255, 255, 0.9) !important;
        backdrop-filter: blur(10px);
        border-right: 1px solid #e2e8f0;
    }

    /* Nova Header in Sidebar */
    .sidebar-header {
        font-family: 'Space Grotesk', sans-serif;
        background: linear-gradient(90deg, #6366f1, #d946ef);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.2rem;
        font-weight: 700;
        text-align: center;
        margin-bottom: 1rem;
    }

    /* User Message Bubble - Blue/Indigo tint */
    [data-testid="stChatMessage"]:nth-child(even) {
        background: #e0e7ff !important;
        border: 1px solid #c7d2fe;
        border-radius: 15px;
        color: #1e1b4b !important;
        font-size: 1.1rem;
    }

    /* Assistant Message Bubble - Clean White */
    [data-testid="stChatMessage"]:nth-child(odd) {
        background: #ffffff !important;
        border: 1px solid #e2e8f0;
        border-radius: 15px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
        color: #1e293b !important;
        font-size: 1.1rem;
    }

    /* Search Box / Input Styling - BLACK TEXT */
    .stChatInputContainer {
        padding-bottom: 20px;
    }
    
    .stChatInput input {
        background-color: #ffffff !important;
        border: 2px solid #cbd5e1 !important;
        border-radius: 12px !important;
        color: #000000 !important; /* Search text black */
        font-size: 1.1rem !important;
    }

    /* Processing Text / Spinner - BLACK TEXT */
    .stSpinner > div > div {
        border-top-color: #000000 !important;
    }
    .stMarkdown p:contains("Processing") {
        color: #000000 !important;
        font-weight: 600;
    }
    div[data-testid="stText"] {
        color: #000000 !important;
    }

    /* Metric Styling */
    [data-testid="stMetricValue"] {
        color: #4f46e5 !important;
        font-family: 'Space Grotesk', sans-serif;
    }

    /* Buttons */
    .stButton>button {
        width: 100%;
        background: linear-gradient(90deg, #4f46e5, #ec4899);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# -- Models --
MODELS = {
    "gemini-2.5-flash": "⚡ Gemini 2.5 Flash",
    "gemini-2.5-pro": "🧠 Gemini 2.5 Pro",
    "gemini-3.0-flash-preview": "🧪 Gemini 3.0 Preview",
}

if "messages" not in st.session_state:
    st.session_state.messages = []
if "msg_count" not in st.session_state:
    st.session_state.msg_count = 0

def get_api_key():
    return os.getenv("GEMINI_API_KEY", "").strip()

def get_gemini_response(prompt):
    api_key = get_api_key()
    if not api_key:
        st.error("API Key missing!")
        return None, 0
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name=st.session_state.current_model,
        system_instruction=st.session_state.current_sys_p,
        generation_config={"temperature": st.session_state.current_temp}
    )
    history = []
    for m in st.session_state.messages:
        role = "user" if m["role"] == "user" else "model"
        history.append({"role": role, "parts": [m["content"]]})
    chat = model.start_chat(history=history)
    start_time = time.perf_counter()
    response = chat.send_message(prompt)
    elapsed_ms = int((time.perf_counter() - start_time) * 1000)
    return response.text, elapsed_ms

# -- Sidebar --
with st.sidebar:
    st.markdown('<div class="sidebar-header">✦ NOVA</div>', unsafe_allow_html=True)
    st.session_state.current_model = st.selectbox("Model Engine", list(MODELS.keys()))
    st.session_state.current_temp = st.slider("Creativity Level", 0.0, 1.0, 0.7)
    st.session_state.current_sys_p = st.text_area("AI Personality", "You are NOVA PZ, a helpful and witty AI.")
    st.markdown("---")
    st.metric("Conversations", st.session_state.msg_count)
    if st.button("🗑️ Clear History"):
        st.session_state.messages = []
        st.session_state.msg_count = 0
        st.rerun()

# -- Main UI --
st.markdown("<h2 style='text-align: center; font-family: Space Grotesk; color: #1e293b;'>What can we build today?</h2>", unsafe_allow_html=True)

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Message NOVA..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        # The spinner and the text "Processing..." are now styled for Black color
        with st.spinner("Processing..."):
            try:
                response_text, ms = get_gemini_response(prompt)
                if response_text:
                    st.markdown(response_text)
                    st.session_state.messages.append({"role": "assistant", "content": response_text})
                    st.session_state.msg_count += 1
                    st.markdown(f"<p style='font-size: 0.8rem; color: #94a3b8; text-align: right;'>Received in {ms}ms</p>", unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Signal Interrupted: {str(e)}")