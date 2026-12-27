import os
from typing import List
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google import genai

load_dotenv()

class VocabItem(BaseModel):
    term: str = Field(description="Key English word or phrase")
    definition: str = Field(description="Simple definition adapted to student CEFR level")
    example: str = Field(description="Short practical sentence using the term")

class QuizQuestion(BaseModel):
    question: str
    options: List[str] = Field(description="Exactly 4 answer choices")
    correct_index: int = Field(description="0-based index of the correct option")
    explanation: str

class LessonSchema(BaseModel):
    title: str
    domain: str
    cefr_level: str
    warmup_questions: List[str]
    vocabulary: List[VocabItem]
    dialogue_or_reading: List[str] = Field(description="Short paragraphs or dialogue lines")
    quiz: List[QuizQuestion]
    speaking_prompts: List[str]

def generate_lesson_from_text(
    source_text: str,
    domain: str,
    cefr_level: str,
    focus: str = "",
) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Missing GEMINI_API_KEY in .env file.")

    # Keep input compact to stay safely within free-tier TPM limits
    trimmed_text = " ".join(source_text.split()[:2500])
    model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an expert ESL/ESP teacher. Create an interactive lesson based on the source text below.

Target Domain: {domain} English
Student CEFR Level: {cefr_level}
Extra Focus: {focus or "practical communication and active recall"}

Requirements:
- Match ALL vocabulary definitions, reading/dialogue lines, and quiz questions strictly to {cefr_level}.
- Include 3 warm-up questions, 6 key vocabulary items, a 6-line practical dialogue/reading, 5 multiple-choice quiz questions, and 3 speaking/role-play prompts.

Source text:
{trimmed_text}
"""

    interaction = client.interactions.create(
        model=model_name,
        input=prompt,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": LessonSchema.model_json_schema(),
        },
    )

    lesson = LessonSchema.model_validate_json(interaction.output_text)
    return lesson.model_dump()