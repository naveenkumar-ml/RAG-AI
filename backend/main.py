from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.upload import router as upload_router
from backend.api.chat import router
from backend.api.memory import router as memory_router
from backend.api.website import router as website_router
from backend.memory.chat_memory import clear_history


def clear_persisted_project_data(project_root: Path) -> None:
    for directory_name in ("knowledge_base", "vector_store"):
        directory = project_root / directory_name
        if not directory.is_dir():
            continue

        for path in directory.rglob("*"):
            if path.is_file():
                path.unlink()

    clear_history()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    clear_persisted_project_data(Path.cwd())
    yield


app = FastAPI(
    title="RAG AI Chatbot",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:4173",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:4173",
        "https://industry-chatbot.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.include_router(upload_router)
app.include_router(memory_router)
app.include_router(website_router)

@app.get("/")
def home():
    return {
        "message": "RAG AI Chatbot API Running"
    }