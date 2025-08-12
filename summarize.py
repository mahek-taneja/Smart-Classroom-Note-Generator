import os

import openai
from dotenv import load_dotenv

load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")


def summarize_text(transcript):
    """
    Generates bullet-point summary, takeaways, and glossary.
    """
    prompt = f"""
    Summarize the lecture below into:
    1) 6-10 bullet points
    2) 3 key takeaways
    3) A glossary of important terms with one-line definitions

    Transcript:
    {transcript}
    """

    response = openai.Chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message["content"]


def generate_quiz(transcript):
    """
    Generates MCQs and short-answer questions from the transcript.
    """
    prompt = f"""
    From the lecture transcript below, create:
    - 6 multiple-choice questions (mark the correct answer)
    - 4 short-answer questions

    Transcript:
    {transcript}
    """

    response = openai.Chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message["content"]
