import io
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pypdf import PdfReader

from app.ai_generator import generate_lesson_from_text
from app.database import get_lesson, init_db, list_lessons, save_lesson

app = FastAPI(title="MedIT English Studio")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

init_db()


@app.get("/", response_class=HTMLResponse)
async def home(request: Request, domain: str = "All"):
    lessons = list_lessons()
    if domain in ("Medical", "IT"):
        lessons = [l for l in lessons if l["domain"].lower() == domain.lower()]
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"lessons": lessons, "active_domain": domain},
    )


@app.get("/lesson/{lesson_id}", response_class=HTMLResponse)
async def lesson_page(request: Request, lesson_id: int):
    lesson = get_lesson(lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found.")
    return templates.TemplateResponse(
        request=request,
        name="lesson.html",
        context={"lesson": lesson},
    )


@app.get("/generator", response_class=HTMLResponse)
async def generator_page(request: Request):
    return templates.TemplateResponse(request=request, name="generator.html")

HEALTHCARE_NEWS_SOURCES = [
    {"name": "BBC News — Health", "url": "https://www.bbc.com/news/health", "level": "A2–B1", "desc": "Clear, global health stories and short explainers."},
    {"name": "Medical News Today", "url": "https://www.medicalnewstoday.com/", "level": "B1–B2", "desc": "Evidence-based health articles written in plain English."},
    {"name": "Medical Xpress", "url": "https://medicalxpress.com/", "level": "B2", "desc": "Up-to-date medical research summaries."},
    {"name": "Medscape", "url": "https://www.medscape.com/", "level": "B2–C1", "desc": "Clinical news written for doctors and healthcare pros."},
    {"name": "STAT News", "url": "https://www.statnews.com/", "level": "B2–C1", "desc": "Reporting from the frontiers of health, biotech, and medicine."},
    {"name": "MedPage Today", "url": "https://www.medpagetoday.com/latest", "level": "B2–C1", "desc": "Breaking clinical news and study updates."},
    {"name": "Healthcare IT News", "url": "https://www.healthcareitnews.com/", "level": "B2", "desc": "Digital health, hospital IT, and medical tech."},
    {"name": "MobiHealthNews", "url": "https://www.mobihealthnews.com/", "level": "B1–B2", "desc": "Digital health apps, wearables, and telehealth trends."},
    {"name": "ScienceDaily — Health & Medicine", "url": "https://www.sciencedaily.com/news/health_medicine/", "level": "B2", "desc": "University research breakthroughs summarized clearly."},
    {"name": "WHO News", "url": "https://www.who.int/news", "level": "B1–B2", "desc": "Official global public health updates and alerts."},
]

IT_NEWS_SOURCES = [
    {"name": "BBC News — Technology", "url": "https://www.bbc.com/news/technology", "level": "A2–B1", "desc": "Accessible daily tech news for all learners."},
    {"name": "TechCrunch", "url": "https://techcrunch.com/", "level": "B1–B2", "desc": "Startups, AI launches, and tech industry news."},
    {"name": "The Verge", "url": "https://www.theverge.com/", "level": "B1–B2", "desc": "Consumer tech, software, and product reviews."},
    {"name": "Ars Technica", "url": "https://arstechnica.com/", "level": "B2–C1", "desc": "In-depth coverage of software, hardware, and policy."},
    {"name": "Wired", "url": "https://www.wired.com/", "level": "B2–C1", "desc": "Long-form stories on tech culture and science."},
    {"name": "ZDNET", "url": "https://www.zdnet.com/", "level": "B1–B2", "desc": "Practical enterprise tech, cloud, and cybersecurity news."},
    {"name": "Hacker News", "url": "https://news.ycombinator.com/", "level": "B2–C1", "desc": "Top developer discussions and engineering articles."},
    {"name": "BleepingComputer", "url": "https://www.bleepingcomputer.com/", "level": "B2", "desc": "Breaking cybersecurity incidents and patch alerts."},
    {"name": "InfoQ", "url": "https://www.infoq.com/", "level": "B2–C1", "desc": "Software architecture, DevOps, and engineering trends."},
    {"name": "MIT Technology Review", "url": "https://www.technologyreview.com/", "level": "C1", "desc": "Deep analysis of emerging AI, biotech, and computing."},
]


@app.get("/news", response_class=HTMLResponse)
async def news_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="news.html",
        context={
            "healthcare_sources": HEALTHCARE_NEWS_SOURCES,
            "it_sources": IT_NEWS_SOURCES,
        },
    )

@app.post("/api/generate-lesson")
async def api_generate_lesson(
    file: UploadFile = File(...),
    domain: str = Form("Medical"),
    cefr_level: str = Form("A2"),
    focus: str = Form(""),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    raw_bytes = await file.read()
    reader = PdfReader(io.BytesIO(raw_bytes))
    extracted_text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()

    if len(extracted_text) < 50:
        raise HTTPException(status_code=400, detail="PDF contains too little readable text.")

    try:
        lesson_data = generate_lesson_from_text(
            source_text=extracted_text,
            domain=domain,
            cefr_level=cefr_level,
            focus=focus,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"AI generation failed: {exc}")

    lesson_id = save_lesson(lesson_data)
    lesson_data["id"] = lesson_id
    return {"id": lesson_id, "lesson": lesson_data}
