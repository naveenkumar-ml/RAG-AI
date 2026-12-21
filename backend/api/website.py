from fastapi import APIRouter, HTTPException

from backend.memory.chat_memory import clear_history
from backend.rag.web_loader import load_website
from backend.rag.chunker import split_documents
from backend.rag.embeddings import get_embeddings
from backend.rag.vector_store import replace_website_documents
from backend.rag.retriever import reset_retriever
from backend.services.llm_service import get_cached_retriever

router = APIRouter()


@router.post("/ingest-website")
def ingest_website(url: str):

    docs = load_website(url)

    chunks = split_documents(docs)
    if not chunks:
        raise HTTPException(
            status_code=422,
            detail="The website contains no indexable content.",
        )

    embeddings = get_embeddings()

    replace_website_documents(
        chunks,
        embeddings
    )
    reset_retriever()
    get_cached_retriever.cache_clear()
    clear_history()

    return {
        "message": "Website indexed successfully; previous website replaced.",
        "url": url
    }