# RAG AI Chatbot

A full-stack Retrieval-Augmented Generation (RAG) chatbot. Users can upload documents or index a website, then ask questions using a React chat interface. A FastAPI backend extracts and chunks content, stores embeddings in FAISS, retrieves relevant passages, and asks a Groq-hosted language model to answer from that context.

## Demo and source

- Frontend: https://industry-chatbot.vercel.app/
- Backend: https://industry-chatbot.onrender.com
- GitHub repository: https://github.com/naveenkumar-ml/RAG-AI
- Original project: https://github.com/Samiran006/industry-chatbot

## What the application does

- Accepts PDF, DOCX, TXT, CSV, and JSON uploads.
- Extracts webpage text from a submitted URL.
- Searches indexed content using Gemini embeddings and FAISS.
- Generates answers using Groq.
- Shows answer sources and a confidence label.
- Lets users list and remove uploaded documents.
- Replaces the previously indexed website when a new website is added.

## Important behavior and privacy

### Data is cleared at every backend startup

The backend startup hook deletes every file under `knowledge_base/` and `vector_store/`, then clears backend chat memory. The folders remain, but the application starts with an empty knowledge base. This includes built-in files, uploaded documents, website content, and the FAISS index.

This cleanup also runs on deployment restarts. When using Uvicorn's `--reload` option, code changes restart the backend and clear the data again. Re-upload or re-index content after each backend restart.

### Data is shared between users

There is no authentication or per-user data separation. During one backend run, everyone using the same deployment shares its uploads, website index, and backend chat memory. The upload list and delete endpoints are also unauthenticated. Do not use a public deployment for private documents.

## Architecture

```text
Browser
  |
  | React + Vite
  | VITE_API_URL
  v
FastAPI backend
  |
  +-- Upload API ------> PDF / DOCX / TXT / CSV / JSON loaders
  |
  +-- Website API -----> requests + BeautifulSoup
  |
  +-- Text splitter ---> 500-character chunks, 50-character overlap
  |
  +-- Google Gemini embeddings
  |
  +-- FAISS vector index
  |
  +-- Retriever --------> top 5 similar chunks
  |
  +-- Groq chat model --> grounded answer, sources, confidence
```

### Answer workflow

1. The user uploads a document or submits a website URL.
2. The backend extracts text and splits it into chunks.
3. Google Gemini (`models/gemini-embedding-001`) creates embeddings for the chunks.
4. The backend stores those embeddings and source metadata in FAISS.
5. For a question, FAISS retrieves up to five similar chunks.
6. The backend sends the question, retrieved context, and conversation context to Groq (`openai/gpt-oss-120b`).
7. RAG AI returns an answer with source names and a confidence label.

The system prompt asks RAG AI to prioritize retrieved context, avoid inventing facts, use bullets instead of tables, format headings in bold, and avoid HTML tags.

## Project structure

```text
industry-chatbot/
|-- backend/
|   |-- api/                 # Chat, upload, memory, and website routes
|   |-- memory/              # In-process chat history
|   |-- rag/                 # Loaders, chunking, embeddings, FAISS, retrieval
|   |-- services/            # LLM and retrieval orchestration
|   `-- main.py              # FastAPI app, CORS, startup data cleanup
|-- Dockerfile               # Backend image
|-- docker-compose.yml       # Local backend + frontend services
|-- .dockerignore            # Files excluded from the backend build context
|-- frontend/
|   |-- public/              # Logo and public assets
|   |-- src/
|   |   |-- components/      # Chat, sidebar, upload, website UI
|   |   |-- services/        # Calls to the backend API
|   |   `-- utils/
|   |-- Dockerfile           # Frontend build and Nginx image
|   |-- .dockerignore
|   `-- nginx.conf           # Frontend static hosting and SPA fallback
|   `-- package.json
|-- knowledge_base/          # Cleared at each backend startup
|-- vector_store/            # FAISS files; cleared at each backend startup
|-- tests/                   # Startup-cleanup and website-replacement tests
|-- .env.example
|-- render.yaml
|-- requirements.txt
|-- runtime.txt
`-- README.md
```

## Requirements

- To run with Docker: Docker Desktop (or Docker Engine with the Compose plugin).
- To run without Docker: Python 3.11.11, Node.js, and npm.
- A Groq API key for answer generation.
- A Google API key for Gemini embeddings.

## Run with Docker

Docker runs the backend and frontend in separate containers. Python and Node.js do not need to be installed on the host machine.

1. Install and start Docker Desktop (or Docker Engine with Docker Compose).
2. From the project root, create the environment file and add your API keys:

   ```powershell
   Copy-Item .env.example .env
   notepad .env
   ```

   Set `GROQ_API_KEY` and `GOOGLE_API_KEY` in `.env`. Keep this file private; it is excluded from the Docker build context and Git.

3. Build and start the application:

   ```powershell
   docker compose up --build
   ```

4. Open `http://localhost:5173`. The backend API is available at `http://127.0.0.1:8000`.
5. Press `Ctrl+C` to stop the services. To remove the stopped containers, run `docker compose down`.

The Compose ports are `5173` and `8000`. If the app is already running directly on your computer, stop those local backend and frontend processes before starting Docker.

The containers bind to the local machine only. The frontend image uses Node.js to build the static site and Nginx to serve it; the backend image uses Python 3.11.11. Backend startup still clears files under `knowledge_base/` and `vector_store/`, including when the container starts or restarts.

The Docker Compose setup is intended for local use. It does not add authentication or per-user data isolation.

## Local setup on Windows

Run the backend and frontend in separate PowerShell terminals.

### 1. Get the project and create the Python environment

Clone the repository, then create the Python environment from its root:

```powershell
git clone https://github.com/naveenkumar-ml/RAG-AI.git
Set-Location RAG-AI
py -3.11 -m venv venv
.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Configure API keys

Copy the example environment file and edit it:

```powershell
Copy-Item .env.example .env
notepad .env
```

Set both values in `.env`:

```env
GROQ_API_KEY=your_groq_api_key
GOOGLE_API_KEY=your_google_api_key
```

Keep `.env` private. Do not commit API keys or put them in frontend code.

### 3. Start the backend

From the project root:

```powershell
.\venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Backend: `http://127.0.0.1:8000`

Interactive API documentation: `http://127.0.0.1:8000/docs`

Starting the backend clears the knowledge files and vector index as described above.

### 4. Start the frontend

In a second terminal:

```powershell
Set-Location frontend
npm install
$env:VITE_API_URL = "http://127.0.0.1:8000"
npm run dev -- --host 127.0.0.1 --port 5173
```

Open `http://localhost:5173`.

If `VITE_API_URL` is not set, the frontend defaults to `http://127.0.0.1:8000`. The frontend clears local chat storage when the page loads. A page reload does not delete server documents; a backend restart does.

## Using the application

1. Start the backend and frontend.
2. Upload a PDF, DOCX, TXT, CSV, or JSON file, or add a website URL.
3. Wait for the upload or indexing success message.
4. Ask a question in the chat. Answers use the current indexed context when relevant.
5. Use the document list to remove uploaded documents.
6. Click **New chat** to clear the current chat history.

Adding a website replaces the previously indexed website and clears chat context so answers do not rely on the old site. Uploaded documents and other non-website sources are preserved until the next backend restart.

## Supported content and limitations

- Supported document extensions: `.pdf`, `.docx`, `.txt`, `.csv`, and `.json`.
- PDF processing extracts embedded text. Scanned or image-only PDFs are not OCR-processed and may have no indexable content.
- Website loading fetches the submitted page and extracts its HTML text. Pages that require login or client-side JavaScript may not yield useful content.
- The retriever returns up to five similar chunks; retrieval can miss information if the question or source content is ambiguous.
- Documents and website content are not persistent across backend restarts by design.

## API endpoints

- `GET /` - backend status.
- `GET /chat?query=...` - ask a question.
- `POST /clear-chat` - clear backend chat history.
- `POST /upload` - upload one file as multipart form field `file`.
- `GET /uploads` - list uploaded document names and sizes.
- `DELETE /uploads?filename=...` - remove an uploaded document.
- `POST /ingest-website?url=...` - index a website, replacing the previous website.

Example upload:

```powershell
curl.exe -F "file=@C:\path\to\document.pdf" http://127.0.0.1:8000/upload
```

## Configuration and deployment

### Render backend

The root `render.yaml` defines the backend service, installs `requirements.txt`, and starts Uvicorn using Render's `$PORT`. In the Render dashboard, set:

- `GROQ_API_KEY`
- `GOOGLE_API_KEY`

The backend startup cleanup runs on Render starts and restarts, so uploaded and indexed content is removed whenever the service restarts.

### Vercel frontend

Configure the Vercel project with:

- Root directory: `frontend`
- Build command: `npm run build`
- Output directory: `dist`
- Environment variable: `VITE_API_URL` set to the deployed backend base URL, without a trailing slash

The backend CORS allowlist is in `backend/main.py`. Add the exact Vercel deployment or custom-domain origin there before deploying from a different domain.

### Public deployment warning

This project currently has no login or per-user authorization. All visitors to the same deployment share the same backend data while it is running. They can see uploaded filenames, ask questions that may reveal document content, and call the unauthenticated delete endpoint. Startup cleanup limits persistence, but it does not provide user isolation.

## Development checks

From the project root:

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```

From the `frontend` directory:

```powershell
npm run lint
npm run build
```

## Technology

- Frontend: React, Vite, Tailwind CSS, Axios, React Dropzone, React Toastify
- Backend: FastAPI, Uvicorn, LangChain
- Retrieval: Google Gemini embeddings, FAISS
- Generation: Groq chat model
- Document and web parsing: PyPDF, docx2txt, pandas, requests, BeautifulSoup
