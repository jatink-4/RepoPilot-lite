"""
FastAPI entrypoint for RepoPilot Lite.

Endpoints:
  POST /clone  -> clone + index a GitHub repo
  POST /chat   -> ask a question about an already-cloned repo
  GET  /       -> health check
"""

from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

load_dotenv()

from github_loader import clone_repository, read_repository_files, _repo_name_from_url
from rag import build_index, get_index
from graph import run_graph

app = FastAPI(title="RepoPilot Lite")
STATIC_DIR = Path(__file__).parent / "static"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this before any real deployment
    allow_methods=["*"],
    allow_headers=["*"],
)


class CloneRequest(BaseModel):
    url: str


class ChatRequest(BaseModel):
    repo_name: str
    question: str


@app.post("/clone")
def clone_repo(request: CloneRequest):
    try:
        local_path = clone_repository(request.url)
        repo_name = _repo_name_from_url(request.url)

        documents = read_repository_files(local_path)
        if not documents:
            raise HTTPException(
                status_code=400,
                detail="No indexable files found (.py, .js, .ts, .md, .json).",
            )

        build_index(repo_name, documents)

        return {
            "repo_name": repo_name,
            "files_indexed": len(documents),
            "message": f"Successfully cloned and indexed '{repo_name}'.",
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat")
def chat(request: ChatRequest):
    if get_index(request.repo_name) is None:
        raise HTTPException(
            status_code=404,
            detail=f"Repo '{request.repo_name}' not indexed yet. Call /clone first.",
        )

    try:
        result = run_graph(request.repo_name, request.question)
        return {
            "repo_name": request.repo_name,
            "question": request.question,
            "task_type": result["task_type"],
            "answer": result["answer"],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/", response_class=HTMLResponse)
def serve_ui():
    """Serves the paste-a-link-and-chat browser UI."""
    return (STATIC_DIR / "index.html").read_text(encoding="utf-8")


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "RepoPilot Lite"}