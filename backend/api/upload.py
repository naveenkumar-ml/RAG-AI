import os
import shutil
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.rag.chunker import split_documents
from backend.rag.embeddings import get_embeddings
from backend.rag.init_rag import create_vector_store
from backend.rag.retriever import reset_retriever
from backend.rag.universal_loader import (
    SUPPORTED_EXTENSIONS,
    load_document_file,
)
from backend.rag.vector_store import (
    build_vector_store,
    remove_uploaded_document,
)
from backend.services.llm_service import get_cached_retriever

router = APIRouter()

UPLOAD_DIRECTORY = Path("knowledge_base/uploads")
LEGACY_UPLOAD_DIRECTORY = Path("knowledge_base/docx")


@router.get("/uploads")
def list_uploaded_files():
    UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)
    files_by_name = {}
    for folder in (UPLOAD_DIRECTORY, LEGACY_UPLOAD_DIRECTORY):
        if not folder.exists():
            continue
        for path in folder.iterdir():
            if (
                path.is_file()
                and path.suffix.lower() in SUPPORTED_EXTENSIONS
            ):
                files_by_name[path.name] = {
                    "name": path.name,
                    "size": path.stat().st_size,
                }

    files = sorted(
        files_by_name.values(),
        key=lambda item: item["name"].casefold(),
    )
    return {"files": files}


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="A filename is required.",
        )

    filename = file.filename.replace("\\", "/").rsplit("/", 1)[-1]
    if (
        not filename
        or filename in {".", ".."}
        or ":" in filename
        or "\x00" in filename
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid filename.",
        )

    extension = Path(filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Unsupported file type. Upload PDF, DOCX, TXT, CSV, or JSON.",
        )

    UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)
    file_path = UPLOAD_DIRECTORY / filename
    if file_path.exists() or (LEGACY_UPLOAD_DIRECTORY / filename).exists():
        raise HTTPException(
            status_code=409,
            detail="A file with this name is already uploaded.",
        )

    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    documents = load_document_file(str(file_path), uploaded=True)
    chunks = split_documents(documents)
    if not chunks:
        raise HTTPException(
            status_code=422,
            detail="The uploaded file contains no indexable content.",
        )

    embeddings = get_embeddings()
    if Path("vector_store/index.faiss").exists():
        build_vector_store(chunks, embeddings)
    else:
        create_vector_store()

    reset_retriever()
    get_cached_retriever.cache_clear()

    return {"message": f"{filename} uploaded and indexed successfully."}


@router.delete("/uploads")
def delete_uploaded_file(filename: str):
    if (
        not filename
        or filename != filename.replace("\\", "/").rsplit("/", 1)[-1]
        or filename in {".", ".."}
        or ":" in filename
        or "\x00" in filename
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid filename.",
        )

    file_path = UPLOAD_DIRECTORY / filename
    is_legacy_upload = False
    if not file_path.is_file():
        file_path = LEGACY_UPLOAD_DIRECTORY / filename
        is_legacy_upload = True

    if not file_path.is_file() or file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=404,
            detail="Uploaded document not found.",
        )

    removed_chunks = remove_uploaded_document(
        filename,
        get_embeddings(),
        include_legacy=is_legacy_upload,
    )
    os.remove(file_path)

    reset_retriever()
    get_cached_retriever.cache_clear()

    return {
        "message": f"{filename} removed from the knowledge base.",
        "removed_chunks": removed_chunks,
    }
