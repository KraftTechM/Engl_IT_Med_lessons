import json
import sqlite3
from pathlib import Path

DB_PATH = Path("data/lessons.db")


def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                domain TEXT NOT NULL,
                cefr_level TEXT NOT NULL,
                data_json TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        count = conn.execute("SELECT COUNT(*) FROM lessons").fetchone()[0]
        if count == 0:
            seed_lessons(conn)


def save_lesson(lesson_data: dict) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO lessons (title, domain, cefr_level, data_json)
            VALUES (?, ?, ?, ?)
            """,
            (
                lesson_data["title"],
                lesson_data["domain"],
                lesson_data["cefr_level"],
                json.dumps(lesson_data),
            ),
        )
        return cur.lastrowid


def list_lessons() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, title, domain, cefr_level, data_json FROM lessons ORDER BY id DESC"
        ).fetchall()
    result = []
    for row in rows:
        item = json.loads(row["data_json"])
        item["id"] = row["id"]
        result.append(item)
    return result


def get_lesson(lesson_id: int) -> dict | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id, data_json FROM lessons WHERE id = ?", (lesson_id,)
        ).fetchone()
    if not row:
        return None
    item = json.loads(row["data_json"])
    item["id"] = row["id"]
    return item


def seed_lessons(conn):
    seeds = [
        {
            "title": "First 2 Minutes with a Patient (Basic Symptoms)",
            "domain": "Medical",
            "cefr_level": "A2",
            "warmup_questions": [
                "How do you usually greet a new patient in your language?",
                "What are the 3 most common symptoms patients mention first?",
                "Is it easier to understand patients when they speak slowly?",
            ],
            "vocabulary": [
                {
                    "term": "fever",
                    "definition": "When the body temperature is higher than normal.",
                    "example": "Do you have a fever today?",
                },
                {
                    "term": "sore throat",
                    "definition": "Pain in the throat, especially when swallowing.",
                    "example": "I have had a sore throat since Monday.",
                },
                {
                    "term": "headache",
                    "definition": "A pain in the head.",
                    "example": "Do you feel a sharp pain or a mild headache?",
                },
                {
                    "term": "cough",
                    "definition": "Sending air out of the throat with a sudden sound.",
                    "example": "Is your cough dry or do you have mucus?",
                },
                {
                    "term": "allergy",
                    "definition": "A bad reaction from the body to a food, medicine, or dust.",
                    "example": "Do you have any allergies to medicine?",
                },
                {
                    "term": "symptom",
                    "definition": "A sign in the body that shows illness.",
                    "example": "How long have you had these symptoms?",
                },
            ],
            "dialogue_or_reading": [
                "Doctor: Good morning. Please have a seat. What brings you in today?",
                "Patient: Hi, doctor. I have a sore throat and a bad cough.",
                "Doctor: I see. How long have you had these symptoms?",
                "Patient: About three days. I also feel very hot at night.",
                "Doctor: Have you checked if you have a fever?",
                "Patient: Yes, it was 38.2 this morning. No allergies to medicine.",
            ],
            "quiz": [
                {
                    "question": "Choose the best doctor question about duration:",
                    "options": [
                        "How long have you had this cough?",
                        "How many long is your cough?",
                        "What long do you cough?",
                        "When long did you cough?",
                    ],
                    "correct_index": 0,
                    "explanation": "Use 'How long have you had...?' to ask about the duration of a symptom that continues now.",
                },
                {
                    "question": "A patient says: 'My head hurts.' What is the medical term?",
                    "options": ["Fever", "Headache", "Cough", "Allergy"],
                    "correct_index": 1,
                    "explanation": "'Headache' means pain in the head.",
                },
                {
                    "question": "Which question checks for unsafe reactions to drugs?",
                    "options": [
                        "Do you like medicine?",
                        "Do you have any allergies to medicine?",
                        "Are you hot today?",
                        "Where is your throat?",
                    ],
                    "correct_index": 1,
                    "explanation": "Always ask about allergies before prescribing medication.",
                },
            ],
            "speaking_prompts": [
                "Role-play: You are the doctor. Greet the patient and ask about 2 symptoms.",
                "Ask the patient how long they have felt sick and if they have a fever.",
                "Explain simply: 'Please drink warm water and rest for three days.'",
            ],
        },
        {
            "title": "Daily Stand-up & Reporting a Bug",
            "domain": "IT",
            "cefr_level": "B1",
            "warmup_questions": [
                "What do you usually say in a 2-minute daily stand-up meeting?",
                "What makes a bug report easy for another developer to understand?",
                "How do you ask for help when you are blocked on a task?",
            ],
            "vocabulary": [
                {
                    "term": "blocker",
                    "definition": "An issue that stops you from continuing your current task.",
                    "example": "I have a blocker with the staging API key.",
                },
                {
                    "term": "reproduce",
                    "definition": "To make a bug happen again by following the same steps.",
                    "example": "I can reproduce this crash on Firefox.",
                },
                {
                    "term": "deploy",
                    "definition": "To release updated code to a test or live environment.",
                    "example": "We plan to deploy the hotfix after lunch.",
                },
                {
                    "term": "root cause",
                    "definition": "The main underlying reason why a problem happened.",
                    "example": "We found the root cause in the auth middleware.",
                },
            ],
            "dialogue_or_reading": [
                "Lead: Morning! Any updates or blockers today?",
                "Dev: Yesterday I finished the login endpoint and opened a PR.",
                "Dev: Today I'm investigating a timeout bug on mobile.",
                "Lead: Can you reproduce it consistently?",
                "Dev: Yes, it happens whenever the token expires mid-request.",
                "Lead: Good catch. Let's deploy the fix to staging first.",
            ],
            "quiz": [
                {
                    "question": "If you cannot continue your ticket because of another team, you have a:",
                    "options": ["deploy", "blocker", "root cause", "pull request"],
                    "correct_index": 1,
                    "explanation": "A 'blocker' prevents progress until it is resolved.",
                },
                {
                    "question": "What does 'reproduce a bug' mean?",
                    "options": [
                        "Delete the bug",
                        "Make the bug happen again to test it",
                        "Ignore the bug",
                        "Write documentation",
                    ],
                    "correct_index": 1,
                    "explanation": "Reproducing a bug confirms the exact steps that trigger it.",
                },
            ],
            "speaking_prompts": [
                "Give a 30-second stand-up update: yesterday, today, and one blocker.",
                "Describe a recent bug clearly using: expected result vs. actual result.",
            ],
        },
    ]

    for s in seeds:
        conn.execute(
            "INSERT INTO lessons (title, domain, cefr_level, data_json) VALUES (?, ?, ?, ?)",
            (s["title"], s["domain"], s["cefr_level"], json.dumps(s)),
        )
