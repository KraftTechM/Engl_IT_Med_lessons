
# MedIT English Studio

An AI-powered, interactive **English for Specific Purposes (ESP)** web platform built for **Medical** and **IT** students. It combines structured lesson delivery, browser-based audio shadowing, active-recall quizzes, curated breaking news reading lists, and a **PDF-to-Lesson generator** powered by the Google Gemini API.

---

## Features

- **Medical & IT Domain Switcher:** Filter lessons seamlessly across `All`, `Medical`, and `IT` tracks from the main dashboard.
- **CEFR Level Support (A1–C1):** Generate tailored lessons from Beginner (`A1`) through Advanced (`C1`) based on student needs.
- **AI PDF-to-Lesson Generator (`/generator`):** Upload any PDF article, extract its text with `pypdf`, and automatically convert it into a structured JSON lesson saved to SQLite.
- **5-Tab Interactive Lesson Viewer (`/lesson/{id}`):**
  1. **Warm-up:** Guided discussion questions.
  2. **Vocabulary:** Terms, definitions, examples, and one-click audio playback (`0.75x` slow / `1.0x` normal).
  3. **Dialogue / Reading:** Line-by-line shadowing practice using the browser's built-in **Web Speech API**.
  4. **Quiz:** Multiple-choice active-recall quiz with instant feedback, explanations, and live scoring.
  5. **Speaking:** Role-play prompts for real-world clinical or engineering scenarios.
- **Breaking News Reading Hub (`/news`):** 10 curated **Healthcare** and 10 **IT & Tech** news sources labeled with approximate CEFR reading levels (`A2`–`C1`). Save any article as PDF (`Ctrl+P` → Save as PDF) and feed it directly into the generator.
- **Persistent SQLite Storage:** All generated lessons are stored locally in `data/lessons.db` (newest first) and survive server restarts. Two starter lessons (Medical `A2` and IT `B1`) are auto-seeded on first run.

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend** | Python 3.12, FastAPI, Uvicorn |
| **Templates & UI** | Jinja2, Tailwind CSS (CDN) |
| **Database** | SQLite (`data/lessons.db`) |
| **AI Generation** | Google Gemini API (free tier) |
| **PDF Parsing** | `pypdf` |
| **Audio Shadowing** | Browser Web Speech API (`speechSynthesis`) |
| **Config** | `python-dotenv` (`.env`) |

---

## Project Structure

```text
medit-english-studio/
├── app/
│   ├── main.py           # FastAPI routes (/, /lesson/{id}, /generator, /news, /api/generate-lesson)
│   ├── database.py       # SQLite initialization, CRUD helpers, and starter seed lessons
│   └── ai_generator.py   # Google Gemini API integration and JSON lesson structuring
├── templates/
│   ├── index.html        # Main dashboard with Medical/IT domain switcher
│   ├── lesson.html       # 5-tab interactive lesson viewer with audio & quiz
│   ├── generator.html    # PDF upload form & AI lesson generator UI
│   └── news.html         # Breaking News Hub (10 Healthcare + 10 IT sources)
├── static/               # Static assets directory
├── data/
│   └── lessons.db        # Local SQLite database (gitignored, auto-created on startup)
├── .env.example          # Safe environment variable template
├── .env                  # Local API key config (gitignored — never commit!)
├── .gitignore
└── README.md

```

---

## Local Setup & Installation

### 1. Clone the repository

```bash
git clone [https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git](https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git)
cd medit-english-studio

```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate

```

### 3. Install dependencies

```bash
pip install fastapi uvicorn jinja2 python-multipart python-dotenv pypdf google-genai

```

*(If you have a `requirements.txt`, run `pip install -r requirements.txt` instead.)*

### 4. Configure your Gemini API key

Copy the example environment file:

```bash
cp .env.example .env

```

Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey), open `.env`, and add it **without quotes or spaces**:

```env
GEMINI_API_KEY=AIzaSyYourActualKeyHere
GEMINI_MODEL=gemini-3.5-flash-lite

```

### 5. Run the development server

```bash
uvicorn app.main:app --reload

```

Open **`http://127.0.0.1:8000`** in your browser. The SQLite database (`data/lessons.db`) and two starter lessons are created automatically on first startup.

---

## Routes Overview

| Route | Method | Description |
| --- | --- | --- |
| `/` | `GET` | Main dashboard. Supports `?domain=All`, `?domain=Medical`, and `?domain=IT`. |
| `/lesson/{lesson_id}` | `GET` | 5-tab interactive lesson viewer with audio shadowing and quiz. |
| `/generator` | `GET` | AI PDF-to-Lesson upload page (Domain, CEFR `A1`–`C1`, optional focus). |
| `/news` | `GET` | Curated Breaking News hub with 10 Healthcare & 10 IT sources. |
| `/api/generate-lesson` | `POST` | Parses uploaded PDF, calls Gemini API, saves to SQLite, and returns JSON. |

---

## Security & Git Hygiene

The included `.gitignore` automatically excludes sensitive and local-only files from version control:

* `.env` (contains your private `GEMINI_API_KEY`)
* `.venv/`
* `__pycache__/` and `*.pyc`
* `data/*.db`
* `*.pdf`

Always run `git status` before committing to confirm `.env` and local database files are not staged.

---

## Roadmap

* [ ] Normalize AI-generated domain tags (e.g., `"Medical English"` → `"Medical"`) for exact filter matching
* [ ] Add CEFR level filter (`A1`–`C1`) on the main dashboard
* [ ] Add delete button on lesson cards to remove test lessons
* [ ] Build standalone **Quick Quiz Drill** mode (`/quiz`) with timer and mistake review (`localStorage`)

```

