import os
import shutil
from fastapi import FastAPI, File, UploadFile, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from services.pdf_parser import extract_text_from_pdf
from services.chunker import chunk_text
from services.embeddings import get_embeddings
import services.faiss_store
from services.faiss_store import FAISSStore
from services.analyzer import calculate_match_score
from services.gemini_service import analyze_resume_jd
from services.rag_chat import ask_rag_question

app = FastAPI()
os.makedirs("uploads", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def read_index(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")
    
@app.post("/upload")
async def handle_upload(resume: UploadFile = File(...), jd: str = Form(...)):
    file_path = f"uploads/{resume.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(resume.file, buffer)

    resume_text = extract_text_from_pdf(file_path)
    match_score = calculate_match_score(resume_text, jd)

    combined_text = f"RESUME DATA:\n{resume_text}\n\nJOB DESCRIPTION DATA:\n{jd}"
    chunks = chunk_text(combined_text)
    embeddings = get_embeddings(chunks)

    services.faiss_store.vector_store = FAISSStore()
    services.faiss_store.vector_store.add_chunks(chunks, embeddings)

    analysis = analyze_resume_jd(resume_text, jd)

    return JSONResponse(content={
        "match_score": match_score,
        "analysis": analysis
    })

@app.post("/chat")
async def chat(request: Request):
    data = await request.json()
    query = data.get("query", "")
    answer = ask_rag_question(query)
    return {"answer": answer}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
