"""FastAPI thesis prototype with in-memory retrieval and feedback storage."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Dict, List, Optional
from uuid import uuid4

try:
    from fastapi import FastAPI, HTTPException
except ImportError:  # pragma: no cover - optional dependency
    class HTTPException(Exception):
        def __init__(self, status_code: int, detail: str):
            super().__init__(detail)
            self.status_code = status_code
            self.detail = detail

    class FastAPI:  # minimal fallback for local imports
        def __init__(self, title: str, version: str | None = None):
            self.title = title
            self.version = version

        def get(self, _path: str, **_kwargs):
            def decorator(func):
                return func
            return decorator

        def post(self, _path: str, **_kwargs):
            def decorator(func):
                return func
            return decorator

try:
    from pydantic import BaseModel, Field
except ImportError:  # pragma: no cover - optional dependency
    class BaseModel:
        def __init__(self, **kwargs):
            for key, value in kwargs.items():
                setattr(self, key, value)

        def model_dump(self):
            return self.__dict__.copy()

    def Field(default=None, **_kwargs):
        return default

from document_pipeline import DocumentProcessor
from embedding_module import EmbeddingGenerator
from hybrid_retrieval import HybridRetrieval
from prompt_construction import PromptBuilder
from sensitive_detection import SensitiveContentDetector


BASE_DIR = Path(__file__).resolve().parents[2]
KNOWLEDGE_PATH = BASE_DIR / "thesis_full_content.txt"


app = FastAPI(title="Gender Equality Chatbot API", version="0.1.0")


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=3)
    user_id: Optional[str] = "anonymous"


class Citation(BaseModel):
    id: int
    title: str
    url: str
    source_type: str
    chunk_index: Optional[int] = None


class ChatResponse(BaseModel):
    answer_id: str
    answer: str
    sources: List[Citation]
    confidence: float
    warning: Optional[str] = None


class FeedbackRequest(BaseModel):
    answer_id: str
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None
    user_id: Optional[str] = "anonymous"


class SourceCreateRequest(BaseModel):
    title: str
    content: str
    source_type: str = "custom"
    url: Optional[str] = ""


def _load_seed_documents() -> List[Dict]:
    raw_text = KNOWLEDGE_PATH.read_text(encoding="utf-8", errors="ignore")
    source = {
        "id": "thesis-full-content",
        "title": "Diploma thesis consolidated content",
        "content": raw_text,
        "type": "thesis",
        "url": "",
        "language": "mn",
    }
    return [source]


class ThesisChatbotService:
    def __init__(self):
        self.embedding_generator = EmbeddingGenerator()
        self.document_processor = DocumentProcessor()
        self.prompt_builder = PromptBuilder()
        self.sensitive_detector = SensitiveContentDetector()
        self.feedback_store: List[Dict] = []
        self.answer_store: Dict[str, Dict] = {}
        self.history_store: Dict[str, List[Dict]] = {}
        self.rebuild_index(_load_seed_documents())

    def rebuild_index(self, source_documents: List[Dict]) -> None:
        self.source_documents = list(source_documents)
        self.processed_documents = self.document_processor.process_corpus(self.source_documents)
        self.retriever = HybridRetrieval(
            documents=self.processed_documents,
            embedding_generator=self.embedding_generator,
        )

    def add_source(self, source: Dict) -> Dict:
        source_with_id = dict(source)
        source_with_id.setdefault("id", f"source-{uuid4().hex[:8]}")
        self.source_documents.append(source_with_id)
        self.rebuild_index(self.source_documents)
        return source_with_id

    def answer_question(self, user_id: str, message: str) -> Dict:
        started_at = time.perf_counter()
        query_embedding = self.embedding_generator.create_embedding(message)
        results = self.retriever.hybrid_search(message, query_embedding=query_embedding, top_k=5)
        documents = [document for document, _score in results]
        scores = [score for _document, score in results]

        is_sensitive, detected = self.sensitive_detector.detect(message)
        categories = [item["category"] for item in detected]

        if is_sensitive and self.sensitive_detector.should_block_response(categories):
            redirect = self.sensitive_detector.get_redirect_message(categories)
            answer_text = redirect["message"]
            warning = "Sensitive content detected"
            citations = []
            confidence = 0.4
        else:
            answer_text = self.prompt_builder.draft_answer(message, documents)
            formatted = self.prompt_builder.format_citations(answer_text, documents)
            citations = formatted["citations"]
            warning = self.sensitive_detector.get_redirect_message(categories)["message"] if is_sensitive else None
            confidence = min(1.0, round(sum(scores) / len(scores), 3)) if scores else 0.0

        answer_id = uuid4().hex
        record = {
            "answer_id": answer_id,
            "user_id": user_id,
            "message": message,
            "answer": answer_text,
            "sources": citations,
            "confidence": confidence,
            "warning": warning,
            "response_time_seconds": round(time.perf_counter() - started_at, 3),
        }
        self.answer_store[answer_id] = record
        self.history_store.setdefault(user_id, []).append(record)
        return record


service = ThesisChatbotService()


@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "documents": len(service.source_documents),
        "chunks": len(service.processed_documents),
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    result = service.answer_question(request.user_id or "anonymous", request.message)
    return ChatResponse(**result)


@app.get("/api/history/{user_id}")
async def get_history(user_id: str):
    return {"user_id": user_id, "history": service.history_store.get(user_id, [])}


@app.post("/api/feedback")
async def submit_feedback(request: FeedbackRequest):
    if request.answer_id not in service.answer_store:
        raise HTTPException(status_code=404, detail="Answer not found")

    feedback = request.model_dump()
    feedback["feedback_id"] = uuid4().hex
    service.feedback_store.append(feedback)
    return {"status": "saved", "feedback": feedback}


@app.get("/api/sources/{answer_id}")
async def get_sources(answer_id: str):
    record = service.answer_store.get(answer_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Answer not found")
    return {"answer_id": answer_id, "sources": record["sources"]}


@app.post("/api/admin/sources")
async def add_source(source: SourceCreateRequest):
    created = service.add_source(source.model_dump())
    return {"status": "created", "source": created, "total_sources": len(service.source_documents)}


@app.post("/api/admin/reindex")
async def reindex_knowledge_base():
    service.rebuild_index(service.source_documents)
    return {"status": "reindexed", "chunks": len(service.processed_documents)}

