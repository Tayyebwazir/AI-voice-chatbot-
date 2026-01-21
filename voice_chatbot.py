import streamlit as st
import os
from groq import Groq
import pyttsx3
import speech_recognition as sr
from dotenv import load_dotenv
import time

load_dotenv()

def inject_css():
    st.markdown("""
    <style>
    /* Dark theme */
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #0a0a0a, #1a1a2e);
        color: #ffffff;
    }
    
    [data-testid="stSidebar"] {
        background: rgba(10,10,10,0.9);
    }
    
    /* Chat bubbles */
    [data-testid="stChatMessage"] {
        border-radius: 15px;
        margin: 10px 0;
        border: 1px solid rgba(0,255,255,0.2);
        background: rgba(30,30,30,0.5);
    }
    
    /* Buttons */
    .stButton>button {
        border-radius: 20px;
        background: rgba(0,255,255,0.1);
        border: 1px solid #00ffff;
        color: #00ffff;
        transition: all 0.3s;
        font-weight: 600;
    }
    
    .stButton>button:hover {
        background: rgba(0,255,255,0.2);
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0,255,255,0.3);
    }
    
    /* Text input */
    .stTextInput>div>div>input {
        background: rgba(30,30,30,0.8);
        color: white;
        border: 1px solid #00ffff;
        border-radius: 10px;
    }
    
    /* Checkbox */
    .stCheckbox>label {
        color: white !important;
    }
    
    /* Pulse animation */
    @keyframes pulse {
        0% { transform: scale(1); box-shadow: 0 0 0 0 rgba(0,255,255,0.7); }
        70% { transform: scale(1.1); box-shadow: 0 0 0 10px rgba(0,255,255,0); }
        100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(0,255,255,0); }
    }
    
    .listening-pulse {
        width: 80px;
        height: 80px;
        border-radius: 50%;
        background: radial-gradient(circle, #00ffff, #0077ff);
        display: flex;
        justify-content: center;
        align-items: center;
        animation: pulse 2s infinite;
        margin: 20px auto;
    }
    
    /* Title styling */
    h1 {
        text-align: center;
        color: #00ffff;
        text-shadow: 0 0 20px rgba(0,255,255,0.5);
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize components
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
recognizer = sr.Recognizer()

# UI setup
inject_css()
st.title("🤖 AI Voice Chatbot")
st.markdown("**Ready to chat! Use voice or text input.**")

# Initialize TTS
def init_tts():
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 150)
        return engine
    except:
        return None

# Session state
if 'conversation' not in st.session_state:
    st.session_state.conversation = []
if 'auto_mode' not in st.session_state:
    st.session_state.auto_mode = True
if 'listening' not in st.session_state:
    st.session_state.listening = False
if 'voice_enabled' not in st.session_state:
    st.session_state.voice_enabled = True

# Voice input function
def get_voice_input():
    st.session_state.listening = True
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source)
        try:
            audio = recognizer.listen(source, timeout=5)
            query = recognizer.recognize_google(audio)
            st.session_state.listening = False
            return query
        except:
            st.session_state.listening = False
            return None

# Get AI response
def get_groq_response(prompt):
    try:
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.1-8b-instant"
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error: {str(e)}"

# Text-to-speech
def speak(text):
    engine = init_tts()
    if engine:
        engine.say(text)
        engine.runAndWait()

# Main chat interface
chat_container = st.container()

# Auto-listening mode
if st.session_state.auto_mode:
    if st.session_state.listening:
        st.markdown("""
        <div style="text-align: center; margin: 20px 0;">
            <div class="listening-pulse">
                <span style="font-size: 30px; color: white;">🎤</span>
            </div>
            <p style="color: #00ffff;">🎯 Listening... Speak now!</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Get voice input
    query = get_voice_input()
    if query:
        with st.spinner("🤖 Processing..."):
            response = get_groq_response(query)
            st.session_state.conversation.append(("You", query))
            st.session_state.conversation.append(("Assistant", response))
            speak(response)
            time.sleep(0.5)
            st.rerun()

# Display conversation
with chat_container:
    if not st.session_state.conversation:
        st.info("👋 Welcome! Start a conversation by speaking or typing below.")
    
    for speaker, text in st.session_state.conversation:
        if speaker == "You":
            st.chat_message("user").write(f"**You:** {text}")
        else:
            st.chat_message("assistant").write(f"**Assistant:** {text}")

# Voice question button
st.markdown("### 🎙️ Ask a Voice Question")
if st.button("🎤 Ask Question by Voice"):
    query = get_voice_input()
    if query:
        st.success(f"✅ You asked: {query}")
        with st.spinner("🤖 Processing..."):
            response = get_groq_response(query)
            st.session_state.conversation.append(("You", query))
            st.session_state.conversation.append(("Assistant", response))
            if st.session_state.voice_enabled:
                speak(response)
            st.rerun()

# Text input chat
st.markdown("### ⌨️ Type Your Question")
with st.form("chat_form", clear_on_submit=True):
    user_input = st.text_input("Message:", placeholder="Type your question here...")
    submitted = st.form_submit_button("Send 🚀")
    
    if submitted and user_input:
        with st.spinner("🤖 Processing..."):
            response = get_groq_response(user_input)
            st.session_state.conversation.append(("You", user_input))
            st.session_state.conversation.append(("Assistant", response))
            if st.session_state.voice_enabled:
                speak(response)
            st.rerun()

# Sidebar controls
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    
    st.session_state.auto_mode = st.checkbox("🎤 Auto Voice Mode", value=st.session_state.auto_mode)
    st.session_state.voice_enabled = st.checkbox("🔊 Voice Responses", value=st.session_state.voice_enabled)
    
    st.markdown("### 🎛️ Controls")
    
    if st.button("🗑️ Clear Chat"):
        st.session_state.conversation = []
        st.rerun()
    
    if st.button("🔄 Restart"):
        st.session_state.conversation = []
        st.session_state.listening = False
        st.rerun()
    
    # Status
    status = "🟢 Online" if st.session_state.auto_mode else "🔴 Manual"
    st.markdown(f"**Status:** {status}")
    
    # Recent messages
    if st.session_state.conversation:
        st.markdown("### 💬 Recent")
        recent = st.session_state.conversation[-3:]
        for speaker, text in recent:
            short_text = text[:30] + "..." if len(text) > 30 else text
            if speaker == "You":
                st.markdown(f"👤 **You:** {short_text}")
            else:
                st.markdown(f"🤖 **AI:** {short_text}")

# Quick actions
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🎯 Ask AI Anything"):
        sample_questions = [
            "What's the weather like?",
            "Tell me a joke",
            "Explain quantum physics",
            "Write a poem",
            "Help me with coding"
        ]
        import random
        question = random.choice(sample_questions)
        with st.spinner("🤖 Processing..."):
            response = get_groq_response(question)
            st.session_state.conversation.append(("You", question))
            st.session_state.conversation.append(("Assistant", response))
            st.rerun()

with col2:
    if st.button("📝 Save Chat"):
        if st.session_state.conversation:
            chat_text = ""
            for speaker, text in st.session_state.conversation:
                chat_text += f"{speaker}: {text}\n\n"
            st.download_button(
                label="💾 Download Chat",
                data=chat_text,
                file_name="chat_history.txt",
                mime="text/plain"
            )
        else:
            st.warning("No conversation to save!")

with col3:
    if st.button("ℹ️ Help"):
        st.info("""
        **How to use:**
        
        🎤 **Voice Mode:** Enable auto voice mode and speak
        
        ⌨️ **Text Mode:** Disable auto mode and type
        
        🔊 **Voice Responses:** Toggle AI speech on/off
        
        🗑️ **Clear:** Remove chat history
        
        🔄 **Restart:** Reset the session
        """)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 20px;">
    <p style="color: #00ffff;">
        🤖 <strong>Powered by Groq AI</strong> | 
        🎤 <strong>Voice Recognition</strong> | 
        ⚡ <strong>Real-time Processing</strong>
    </p>
    <p style="color: #ffffff; opacity: 0.7; font-size: 0.9rem;">
        Simple, fast, and intelligent voice chatbot
    </p>
</div>
""", unsafe_allow_html=True)

