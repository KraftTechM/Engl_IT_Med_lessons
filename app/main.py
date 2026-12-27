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
