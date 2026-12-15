
import os
from django.conf import settings
from groq import Groq 
from google import genai
import fitz # type: ignore



def extract_pdf_text(pdf_path):
    text_parts = []

    with fitz.open(pdf_path) as pdf:
        for page in pdf:
            text_parts.append(page.get_text())

    extracted_text = "\n".join(text_parts).strip()

    if not extracted_text:
        raise ValueError(
            "No text found in PDF. The file may need OCR."
        )

    return extracted_text




def transcribe_audio(audio_path):

    if not settings.GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is missing.")

    client = Groq(api_key=settings.GROQ_API_KEY)

    with open(audio_path, "rb") as audio_file:
        result = client.audio.transcriptions.create(
            file=(os.path.basename(audio_path), audio_file.read()),
            model="whisper-large-v3-turbo",
            language="ar",
            response_format="json",
            temperature=0.0,
        )

    return result.text




def analyze_lecture(pdf_text, transcript=""):

    if not settings.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing.")

    client = genai.Client(
        api_key=settings.GEMINI_API_KEY
    )

    prompt = f"""
You are an academic assistant.

Analyze the following university lecture.

PDF CONTENT:
{pdf_text[:50000]}

VIDEO TRANSCRIPT:
{transcript[:30000]}

Return your answer in Arabic with these sections:

1. Lecture Summary
2. Main Points
3. Important Terms and Definitions
4. Ten Study Questions with Answers
5. Key Conclusions

Rules:
- Use only the supplied lecture content.
- Do not invent information.
- If information is missing, say so.
- Organize the answer using clear headings.
"""

    response = client.interactions.create(
        model="gemini-3.8-flash",
        input=prompt,
    )

    return response.output_text
