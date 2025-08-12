import openai
import os
from dotenv import load_dotenv

load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")


def transcribe_audio(file_path):
    """
    Transcribes audio using OpenAI's Whisper API.
    """
    with open(file_path, "rb") as audio:
        transcript = openai.Audio.transcriptions.create(
            model="whisper-1",
            file=audio
        )
    return transcript.text
