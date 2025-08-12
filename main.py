import streamlit as st
import whisper
import openai
import os
from dotenv import load_dotenv

load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")


@st.cache_resource
def load_whisper_model():
    return whisper.load_model("base")


model = load_whisper_model()

st.title("Smart Classroom Note Generator")
st.write("Record or upload a lecture, get summarized notes, and auto-generated quiz questions.")

uploaded_audio = st.file_uploader(
    "Upload your lecture audio file", type=["mp3", "wav", "m4a"])

if uploaded_audio is not None:
    st.info("Processing your audio...")
    with open("temp_audio.mp3", "wb") as f:
        f.write(uploaded_audio.read())

    result = model.transcribe("temp_audio.mp3")
    transcript = result["text"]

    st.subheader("Full Transcription")
    st.write(transcript)

    st.subheader("Summarized Notes")
    summary_prompt = f"Summarize the following lecture text in concise bullet points:\n{transcript}"
    summary = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": summary_prompt}],
        temperature=0.5
    )
    st.write(summary.choices[0].message["content"])

    st.subheader("Quiz Questions")
    quiz_prompt = f"Generate 5 quiz questions based on the following lecture:\n{transcript}"
    quiz = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": quiz_prompt}],
        temperature=0.5
    )
    st.write(quiz.choices[0].message["content"])
