# AI-voice-chatbot-

# Project Overview

This project is an AI-powered Voice Chatbot that allows users to interact with an AI using both voice and text.
The chatbot listens to the user’s voice, converts it into text, sends it to an AI model for processing, and then responds in both text and voice.
It is built using Streamlit for the user interface and Groq LLM for fast AI responses.

# Technologies & Tools Used
1️⃣ Streamlit

Used to build the web-based user interface

Provides:

Chat interface

Buttons & forms

Sidebar settings

Real-time interaction

Makes the app simple, fast, and interactive

# Groq API (LLM)

Used as the AI brain of the chatbot

Model used: LLaMA 3.1 (8B Instant)

Responsible for:

Understanding user queries

Generating intelligent responses

Chosen because it is extremely fast and efficient

# Speech Recognition (speech_recognition)

Converts user voice → text

Uses Google Speech Recognition engine

Enables:

Hands-free interaction

Auto voice listening mode

# Text-to-Speech (pyttsx3)

Converts AI text response → voice

Works offline

Makes the chatbot feel more human-like

# How the Chatbot Works (Flow)

User speaks or types a question

If voice is used:

Microphone captures audio

Speech Recognition converts it to text

The text is sent to Groq LLM

AI processes the query and generates a response

Response is:

Displayed as text in chat

Spoken aloud using Text-to-Speech

Conversation is saved in session memory
