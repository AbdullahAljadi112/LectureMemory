
import json
import re
import time

from django.conf import settings
from google import genai

from processing.ai_services import extract_pdf_text


def generate_quiz(pdf_path, question_count):
    """
    Generate multiple-choice questions from a lecture PDF.
    Each question contains four options and one correct answer.
    """

    if question_count not in (10, 15, 20):
        raise ValueError(
            "Question count must be 10, 15, or 20."
        )

    if not settings.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing.")

    # Extract lecture content using the existing PDF service
    lecture_text = extract_pdf_text(pdf_path)

    if not lecture_text.strip():
        raise ValueError("No readable PDF content found.")

    client = genai.Client(
        api_key=settings.GEMINI_API_KEY
    )

    prompt = f"""
You are an expert academic quiz generator.

Generate exactly {question_count} multiple-choice questions
based ONLY on the following lecture content.

LANGUAGE:
- Write questions and explanations in Arabic.
- Preserve important English technical terms.

QUESTION RULES:
- Each question must have exactly four options.
- Options must be identified by A, B, C, and D.
- Only one option must be correct.
- Questions must test understanding, not just memorization.
- Avoid duplicate or repetitive questions.
- Do not introduce information outside the lecture.
- Provide a short explanation for each correct answer.
- Distribute correct answers across A, B, C, and D.

OUTPUT:
Return valid JSON only, using this exact structure:

{{
    "questions": [
        {{
            "question": "Question text",
            "options": [
                {{"key": "A", "text": "Option A"}},
                {{"key": "B", "text": "Option B"}},
                {{"key": "C", "text": "Option C"}},
                {{"key": "D", "text": "Option D"}}
            ],
            "correct_answer": "A",
            "explanation": "Explanation of the correct answer"
        }}
    ]
}}

LECTURE CONTENT:
{lecture_text[:40000]}
"""

    for attempt in range(3):

        try:

            response = client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=prompt,
            )

            if not response.text:
                raise ValueError(
                    "Gemini returned an empty response."
                )

            # Remove possible Markdown code fences
            result_text = response.text.strip()

            result_text = re.sub(
                r"^```(?:json)?\s*",
                "",
                result_text
            )

            result_text = re.sub(
                r"\s*```$",
                "",
                result_text
            )

            data = json.loads(result_text)

            questions = data.get("questions", [])

            if len(questions) != question_count:
                raise ValueError(
                    f"Expected {question_count} questions, "
                    f"received {len(questions)}."
                )

            # Validate generated questions
            for index, question in enumerate(questions):

                options = question.get("options", [])

                if len(options) != 4:
                    raise ValueError(
                        f"Question {index + 1} must have "
                        "exactly four options."
                    )

                option_keys = {
                    option.get("key")
                    for option in options
                }

                if option_keys != {"A", "B", "C", "D"}:
                    raise ValueError(
                        f"Question {index + 1} has invalid options."
                    )

                if question.get("correct_answer") not in {
                    "A", "B", "C", "D"
                }:
                    raise ValueError(
                        f"Question {index + 1} has an invalid answer."
                    )

                if not question.get("question", "").strip():
                    raise ValueError(
                        f"Question {index + 1} is empty."
                    )

                if any(
                    not option.get("text", "").strip()
                    for option in options
                ):
                    raise ValueError(
                        f"Question {index + 1} has an empty option."
                    )

            return questions

        except Exception as error:

            status_code = getattr(
                error, "status_code", None
            )

            if status_code is None:
                status_code = getattr(
                    error, "code", None
                )

            if status_code not in (429, 500, 502, 503, 504):
                raise

            if attempt == 2:
                raise

            time.sleep(2 ** (attempt + 1))

    raise RuntimeError("Quiz generation failed.")
