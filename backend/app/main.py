import logging
import re
from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from openai import OpenAI
from pydantic import BaseModel

from .config import settings
from .db import count_documents, fetch_documents, fetch_documents_page, insert_document
from .news import fetch_bbc_headlines
from .scraper import fetch_text_from_url
from .vector_store import add_document, count_vectors, get_vector_records, rebuild_collection, search

CONTENT_PREVIEW_LENGTH = 1000
CITED_SOURCES_PATTERN = re.compile(r"\n?CITED_SOURCES:\s*(.*)", re.IGNORECASE | re.DOTALL)

logger = logging.getLogger("kaira_rag")
client = OpenAI(api_key=settings.openai_api_key)

app = FastAPI(
    title="Kaira RAG Chat",
    description="Python backend for a React chat UI using Postgres, ChromaDB, embeddings, and OpenAI chat completion.",
    version="0.1.0",
)


class ChatRequest(BaseModel):
    query: str


class SourceDocument(BaseModel):
    id: str
    document: str
    metadata: dict
    score: Optional[float] = None


class ChatResponse(BaseModel):
    response: str
    sources: List[SourceDocument] = []


class DocumentSummary(BaseModel):
    id: int
    title: str
    source: Optional[str] = None
    content: str
    created_at: Optional[datetime] = None


class DocumentListResponse(BaseModel):
    items: List[DocumentSummary]
    total: int


class VectorRecord(BaseModel):
    id: str
    document: str
    metadata: dict


class VectorListResponse(BaseModel):
    items: List[VectorRecord]
    total: int


class IngestRequest(BaseModel):
    title: str
    source: Optional[str] = None
    content: Optional[str] = None
    url: Optional[str] = None


class NewsItem(BaseModel):
    title: str
    link: Optional[str] = None


class NewsResponse(BaseModel):
    items: List[NewsItem]


def truncate_content(content: str) -> str:
    if len(content) <= CONTENT_PREVIEW_LENGTH:
        return content
    return content[:CONTENT_PREVIEW_LENGTH] + "..."


@app.on_event("startup")
def load_documents_into_vector_store() -> None:
    if count_vectors() > 0:
        logger.info("Vector store already populated; skipping rebuild on startup.")
        return

    documents = fetch_documents()
    if not documents:
        logger.warning("No source documents found in Postgres on startup.")
    rebuild_collection(documents)


def build_system_prompt(documents: List[SourceDocument]) -> str:
    if not documents:
        return settings.system_prompt_template

    context_blocks = []
    for doc in documents:
        source = doc.metadata.get("source", "unknown")
        title = doc.metadata.get("title", "untitled")
        context_blocks.append(
            f"Source {doc.id} ({source}) - {title}:\n{doc.document}"
        )

    return f"{settings.system_prompt_template}\n\n" + "\n\n---\n\n".join(context_blocks)


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query is required")

    hits = search(query, top_k=settings.top_k)
    system_prompt = build_system_prompt([SourceDocument(**hit) for hit in hits])

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": query},
    ]

    completion = client.chat.completions.create(
        model=settings.chat_model,
        messages=messages,
        temperature=0.2,
    )

    answer = completion.choices[0].message.content.strip()

    match = CITED_SOURCES_PATTERN.search(answer)
    if match:
        answer = answer[: match.start()].strip()
        cited_raw = match.group(1).strip()
        if cited_raw.lower() == "none":
            hits = []
        else:
            cited_ids = {part.strip() for part in cited_raw.split(",") if part.strip()}
            hits = [hit for hit in hits if hit["id"] in cited_ids]
    else:
        # The model didn't follow the citation format (e.g. a plain "I don't
        # know"); without confirmed citations, don't surface any sources.
        hits = []

    return ChatResponse(response=answer, sources=hits)


@app.post("/api/reload")
def reload_documents() -> dict:
    documents = fetch_documents()
    rebuild_collection(documents)
    return {"status": "reloaded", "document_count": len(documents)}


@app.get("/api/news", response_model=NewsResponse)
def news() -> NewsResponse:
    try:
        items = fetch_bbc_headlines()
    except Exception as exc:
        logger.warning("Failed to fetch BBC headlines: %s", exc)
        items = []
    return NewsResponse(items=[NewsItem(**item) for item in items])


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "collection": settings.chroma_collection_name,
        "top_k": settings.top_k,
    }


@app.get("/api/documents", response_model=DocumentListResponse)
def list_documents(limit: int = 25, offset: int = 0) -> DocumentListResponse:
    limit = max(1, min(limit, 100))
    offset = max(0, offset)

    rows = fetch_documents_page(limit=limit, offset=offset)
    items = [
        DocumentSummary(
            id=row["id"],
            title=row["title"],
            source=row["source"],
            content=truncate_content(row["content"]),
            created_at=row["created_at"],
        )
        for row in rows
    ]
    return DocumentListResponse(items=items, total=count_documents())


@app.get("/api/vectors", response_model=VectorListResponse)
def list_vectors(limit: int = 25, offset: int = 0) -> VectorListResponse:
    limit = max(1, min(limit, 100))
    offset = max(0, offset)

    records = get_vector_records(limit=limit, offset=offset)
    items = [
        VectorRecord(
            id=record["id"],
            document=truncate_content(record["document"]),
            metadata=record["metadata"],
        )
        for record in records
    ]
    return VectorListResponse(items=items, total=count_vectors())


@app.post("/api/documents", response_model=DocumentSummary)
def create_document(request: IngestRequest) -> DocumentSummary:
    title = request.title.strip()
    if not title:
        raise HTTPException(status_code=400, detail="Title is required")

    if request.url:
        url = request.url.strip()
        if not url.startswith(("http://", "https://")):
            raise HTTPException(status_code=400, detail="URL must start with http:// or https://")
        try:
            content = fetch_text_from_url(url)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {exc}") from exc
        source = request.source.strip() if request.source else url
    elif request.content and request.content.strip():
        content = request.content.strip()
        source = request.source.strip() if request.source else "manual"
    else:
        raise HTTPException(status_code=400, detail="Either content or url is required")

    if not content.strip():
        raise HTTPException(status_code=400, detail="No content to ingest")

    document = insert_document(title=title, content=content, source=source)
    add_document(document)

    return DocumentSummary(
        id=document["id"],
        title=document["title"],
        source=document["source"],
        content=truncate_content(document["content"]),
        created_at=document["created_at"],
    )
