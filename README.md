# RepoPilot Lite

An AI-powered assistant that answers questions about any public GitHub repository. Paste a repo URL, and it clones, indexes, and lets you ask natural-language questions about the codebase — grounded in the actual source, not guesses.

 a working RAG + agent pipeline you can run in minutes.

---

## Features

- **Clone & index any public GitHub repo** in seconds (shallow clone, in-memory indexing)
- **Conversational Q&A** grounded in the repo's actual code
- **Six built-in task modes**, auto-detected from your question:
  - Repository summary
  - Folder / file explanation
  - New-contributor onboarding guide
  - README generation
  - Bug / code-smell detection
  - Refactor suggestions
- **Two ways to use it** — a terminal chat loop (`cli.py`) or a browser UI served straight from FastAPI
- Zero external infrastructure

---

## Architecture

```
Paste GitHub URL
      ↓
Clone repository (GitPython, shallow clone)
      ↓
Read + filter files (.py .js .ts .md .json)
      ↓
Build in-memory VectorStoreIndex (LlamaIndex)
      ↓
Ask a question
      ↓
LangGraph agent: Planner → Retriever → Answer Generator
      ↓
Grounded answer
```

The agent is a 3-node [LangGraph](https://github.com/langchain-ai/langgraph) workflow:

| Node | Responsibility |
|---|---|
| **Planner** | Classifies the question into a task type (summary, onboarding, README, bugs, refactor, folder explanation, or general Q&A) |
| **Retriever** | Runs similarity search over the in-memory LlamaIndex to pull relevant code chunks |
| **Answer Generator** | Selects a task-specific prompt and generates the grounded answer |

All six task modes share this same graph — no separate pipeline per feature.

---

## Tech Stack

| Layer | Technology |
|---|---|
| API | FastAPI |
| Agent orchestration | LangGraph |
| Retrieval / indexing | LlamaIndex (in-memory `VectorStoreIndex`) |
| Repo ingestion | GitPython |
| LLM | OpenAI `gpt-4o-mini` (Gemini-compatible, see `rag.py`) |
| Frontend | Vanilla HTML/JS (single file, no build step) |

---

## Project Structure

```
backend/
├── app.py              # FastAPI app — /clone, /chat, /health, serves the UI
├── cli.py               # Terminal mode — paste a URL, chat in the console
├── github_loader.py      # Clones repos, filters/reads indexable files
├── rag.py                 # Builds & queries the in-memory vector index
├── graph.py                # LangGraph workflow (Planner → Retriever → Answer Generator)
├── prompts.py                # Prompt templates, one per task type
├── static/
│   └── index.html               # Browser UI
├── repos/                        # Cloned repos land here at runtime (gitignored)
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## Getting Started

### Prerequisites
- Python 3.10+
- An [OpenAI API key](https://platform.openai.com/api-keys)

### Installation

```bash
git clone <this-repo-url>
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then add your OPENAI_API_KEY
```

### Run it — Option A: Browser UI

```bash
uvicorn app:app --reload
```

Open **http://localhost:8000**. Paste a GitHub URL, click **Clone & Index**, then ask questions — quick-prompt buttons are included for the six task modes.

### Run it — Option B: Terminal

```bash
python cli.py
```

Paste a repo URL when prompted. Once indexing finishes, ask questions directly in the console. Type `exit` to quit.

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/clone` | Clone and index a repo. Body: `{ "url": "<github-url>" }` |
| `POST` | `/chat` | Ask a question. Body: `{ "repo_name": "...", "question": "..." }` |
| `GET` | `/health` | Health check |
| `GET` | `/` | Browser UI |

Interactive API docs available at `http://localhost:8000/docs` once the server is running.

**Example:**

```bash
curl -X POST http://localhost:8000/clone \
  -H "Content-Type: application/json" \
  -d '{"url": "https://github.com/tiangolo/fastapi"}'

curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"repo_name": "fastapi", "question": "What is the purpose of this project?"}'
```

---

## Limitations (v1)

- Index is in-memory only — resets on server restart
- No authentication or multi-user isolation
- No persistence layer; re-cloning rebuilds the index from scratch
- Not deployment-hardened (CORS is wide open, no rate limiting)



## License

MIT
