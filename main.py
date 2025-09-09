# main.py — Smart Classroom Note Generator (Gemini transcription, BART summary, quiz)
# -----------------------------------------------------------------------------
# - Transcription: Gemini (free-tier via Google AI Studio)
# - Summary: Local BART (kept from your code)
# - Quiz: Your keyword-based generator (kept)
# - YouTube audio: yt_dlp + FFmpeg path hard-set
# -----------------------------------------------------------------------------

import json
import os
import random
import time
from shutil import which

import spacy
import streamlit as st
import yt_dlp
from pydub import AudioSegment
from transformers import pipeline

# ============= FFmpeg path (update if your folder changes) =============
FFMPEG_PATH = r"C:\ffmpeg-2025-08-11-git-3542260376-essentials_build\ffmpeg-2025-08-11-git-3542260376-essentials_build\bin"
os.environ["PATH"] = FFMPEG_PATH + os.pathsep + os.environ["PATH"]

# Detect FFmpeg after updating PATH
ffmpeg_path = which("ffmpeg")
ffprobe_path = which("ffprobe")

if not ffmpeg_path or not ffprobe_path:
    st.warning("FFmpeg not found. YouTube downloads will not work. "
               "Please install FFmpeg or upload an audio file.")

# =================== Gemini setup (API key) ===================
# You can also set this in .streamlit/secrets.toml as GOOGLE_API_KEY = "..."
os.environ.setdefault("GOOGLE_API_KEY", st.secrets.get("GOOGLE_API_KEY", ""))


def gemini_key_ok() -> bool:
    return bool(os.getenv("GOOGLE_API_KEY"))

# =================== SpaCy (for quiz helper) ===================


@st.cache_resource
def load_spacy_model():
    return spacy.load("en_core_web_sm")


nlp = load_spacy_model()


def get_sentences(text):
    doc = nlp(text)
    return [sent.text for sent in doc.sents]


def get_words(sentence):
    doc = nlp(sentence)
    return [token.text for token in doc if token.is_alpha]

# =================== Local BART summarizer ===================


@st.cache_resource
def load_summarizer_model():
    return pipeline("summarization", model="facebook/bart-large-cnn")


summarizer = load_summarizer_model()

# =================== Quiz (unchanged) ===================


def generate_quiz(transcript, num_questions=5):
    if not transcript or not isinstance(transcript, str):
        return []

    sentences = get_sentences(transcript)
    quiz = []
    for _ in range(num_questions):
        if not sentences:
            break
        sentence = random.choice(sentences)
        words = get_words(sentence)
        keywords = [w for w in words if len(w) > 3]
        if not keywords:
            continue
        answer = random.choice(keywords)
        question_text = sentence.replace(answer, "_____", 1)
        pool = [w for w in words if w != answer]
        distractors = random.sample(pool, k=min(3, len(pool))) if pool else []
        options = distractors + [answer]
        random.shuffle(options)

        quiz.append({
            "question": question_text,
            "options": options[:4],
            "answer": answer
        })
    return quiz

# =================== Gemini transcription ===================


def guess_mime(path: str) -> str:
    p = path.lower()
    if p.endswith(".wav"):
        return "audio/wav"
    if p.endswith(".mp3"):
        return "audio/mpeg"
    if p.endswith(".m4a"):
        return "audio/mp4"
    if p.endswith(".flac"):
        return "audio/flac"
    if p.endswith(".ogg"):
        return "audio/ogg"
    return "application/octet-stream"


def transcribe_with_gemini(audio_path: str) -> str:
    """
    Uploads the audio file to Gemini and requests a verbatim transcript.
    Returns transcript text, or raises an Exception on failure.
    """
    if not gemini_key_ok():
        raise RuntimeError(
            "GOOGLE_API_KEY not set; cannot use Gemini transcription.")

    import google.generativeai as genai
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

    # Upload the file
    mime = guess_mime(audio_path)
    st.info("Uploading audio to Gemini for transcription…")
    file = genai.upload_file(audio_path, mime_type=mime)

    # Wait until the file is processed (simple polling)
    for _ in range(60):
        f = genai.get_file(file.name)
        if f.state.name == "ACTIVE":
            break
        time.sleep(1)
    else:
        raise RuntimeError("Gemini file upload did not become ACTIVE in time.")

    # Ask Gemini to transcribe verbatim
    model = genai.GenerativeModel("gemini-2.5-flash")
    prompt = (
        "Transcribe this audio verbatim in the original language. "
        "If there are multiple speakers, keep it simple (no speaker labels needed)."
    )
    resp = model.generate_content([prompt, file])
    text = getattr(resp, "text", None)
    if not text:
        raise RuntimeError("No transcript returned by Gemini.")
    return text.strip()


# =================== Streamlit UI ===================
st.set_page_config(
    page_title="Smart Classroom Note Generator", layout="centered")
st.title("Smart Classroom Note Generator")
st.write("Upload or link a lecture to get a **direct summary** and a small quiz. "
         "Transcription powered by **Gemini** (fast), no Whisper.")

with st.sidebar:
    st.header("Status")
    st.write(f"Gemini key detected: **{gemini_key_ok()}**")
    if not gemini_key_ok():
        st.info("Set GOOGLE_API_KEY to enable fast Gemini transcription.")

# Inputs
uploaded_audio = st.file_uploader("Upload your audio file", type=[
                                  "mp3", "wav", "m4a", "flac", "ogg"])
video_link = st.text_input("Or paste a video link (YouTube, Vimeo, etc.)")
audio_path = None

# Handle uploaded file
if uploaded_audio:
    audio_path = "temp_audio_original"
    with open(audio_path, "wb") as f:
        f.write(uploaded_audio.read())

# Handle video link (yt_dlp)
elif video_link.strip():
    if not ffmpeg_path:
        st.error("Cannot download from YouTube because FFmpeg is not installed. "
                 "Please upload an audio file instead.")
    else:
        st.info("Downloading audio from video link…")
        try:
            ydl_opts = {
                "format": "bestaudio/best",
                "outtmpl": "temp_video_audio.%(ext)s",
                "postprocessors": [
                    {"key": "FFmpegExtractAudio", "preferredcodec": "mp3",
                        "preferredquality": "192"}
                ],
                "quiet": True,
                "noplaylist": True,
                "http_chunk_size": 0,
                "ffmpeg_location": os.path.dirname(ffmpeg_path),
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([video_link])
            audio_path = "temp_video_audio.mp3"
        except Exception as e:
            st.error(f"Failed to download audio: {e}")

# Convert to mono 16k WAV (good practice; Gemini accepts other formats too)
if audio_path:
    try:
        audio = AudioSegment.from_file(audio_path)
        audio = audio.set_channels(1).set_frame_rate(16000)
        audio_path_mono = "temp_audio_mono.wav"
        audio.export(audio_path_mono, format="wav")
        audio_path = audio_path_mono

        if os.path.getsize(audio_path) < 1000:
            st.error(
                "Audio file is too short or empty. Please upload a valid file.")
            audio_path = None
    except Exception as e:
        st.error(f"Failed to process audio: {e}")
        audio_path = None

# =============== Transcribe -> Summarize -> Quiz ===============
if audio_path:
    try:
        # 1) Transcribe with Gemini
        transcript_text = transcribe_with_gemini(audio_path)

        # 2) Summarize with your existing BART pipeline (kept)
        st.info("Generating summary with BART…")
        # Use first ~10 sentences for a tight summary context
        sentences = get_sentences(transcript_text)
        short_context = " ".join(
            sentences[:10]) if sentences else transcript_text[:4000]
        summary_result = summarizer(
            short_context, max_length=130, min_length=30, do_sample=False)
        summary_text = summary_result[0]["summary_text"] if summary_result else "Summary unavailable."

        st.subheader("Lecture Summary")
        st.write(summary_text)

        # 3) Quiz (unchanged logic)
        st.subheader("Generated Quiz")
        quiz = generate_quiz(transcript_text, num_questions=5)

        if "quiz_answers" not in st.session_state:
            st.session_state.quiz_answers = {}

        if not quiz:
            st.warning(
                "Could not generate quiz questions from this transcript.")
        else:
            for i, q in enumerate(quiz, 1):
                st.markdown(f"**Q{i}: {q['question']}**")
                key_name = f"q{i}_choice"
                user_choice = st.radio(
                    f"Options for Q{i}", q["options"], key=key_name)
                st.session_state.quiz_answers[key_name] = user_choice

                if user_choice:
                    if user_choice == q["answer"]:
                        st.success(f"Correct! The answer is: {q['answer']}")
                    else:
                        st.error(f"Wrong. Correct answer: {q['answer']}")

        with st.expander("Show transcript"):
            st.write(transcript_text)

    except Exception as e:
        st.error(f"Transcription/Summarization error: {e}")
