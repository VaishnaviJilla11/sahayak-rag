from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from sahayak import Sahayak


app = FastAPI(
    title="Sahayak RAG",
    description="Offline-first evidence-grounded student policy assistant",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
sahayak = Sahayak()


class QuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@app.get("/health")
def health():
    return {"status": "ok", "mode": "offline-extractive", "documents": len(sahayak.store.chunks)}


@app.post("/ask")
def ask(payload: QuestionRequest):
    return sahayak.answer(payload.question)


@app.get("/evaluation")
def evaluation():
    import json
    from pathlib import Path

    questions = json.loads(
        (Path(__file__).parent / "data" / "evaluation-questions.json").read_text(encoding="utf-8")
    )
    return sahayak.evaluate(questions)
