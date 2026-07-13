# RepoPilot Lite 
 
## Overview
RepoPilot Lite is an AI-powered assistant that answers questions about any public GitHub repository. A user pastes a repo URL, the system clones it, indexes the code in memory, and then answers natural-language questions about the codebase — architecture, onboarding, potential bugs, refactor ideas, or an auto-generated README — through either a terminal chat loop or a lightweight browser UI.
 
The project was deliberately scoped as a 4–5 day build: no vector database, no auth, no deployment infrastructure. The goal was a small, fully working, demo-ready system rather than a partially-built complex one.
 
## Problem It Solves
Understanding an unfamiliar codebase is slow — new contributors and reviewers spend significant time just locating the right files before they can answer basic questions like "how does auth work here?" RepoPilot Lite compresses that discovery step into a conversational Q&A loop grounded directly in the repo's actual source.
 
## Architecture
 
```
Paste GitHub URL
      ↓
Clone repository (GitPython, shallow clone)
      ↓
Read + filter files (.py, .js, .ts, .md, .json)
      ↓
Build in-memory VectorStoreIndex (LlamaIndex)
      ↓
Ask a question
      ↓
LangGraph agent: Planner → Retriever → Answer Generator
      ↓
Grounded answer returned
```
 
The LangGraph workflow is intentionally minimal — three nodes:
1. **Planner** — classifies the question into a task type (summary, onboarding, README, bugs, refactor, explain-folder, or general Q&A).
2. **Retriever** — pulls the most relevant code chunks from the in-memory index via similarity search.
3. **Answer Generator** — picks a task-specific prompt and generates the final grounded answer.
Routing all six "extra" features (summary, onboarding, README generation, bug-finding, refactor suggestions, folder explanation) through the same 3-node graph — rather than building a separate pipeline per feature — kept the system small without cutting functionality.
 
## Tech Stack
| Layer | Choice | Why |
|---|---|---|
| API | FastAPI | Fast to stand up, async-friendly, built-in docs |
| Orchestration | LangGraph | Explicit, inspectable multi-step agent flow |
| Retrieval | LlamaIndex (in-memory `VectorStoreIndex`) | No DB to run/manage for a short-lived demo |
| Repo ingestion | GitPython | Simple shallow-clone API |
| LLM | OpenAI (`gpt-4o-mini`) — Gemini swap documented in code | Cheap, fast, good enough for this scope |
| Frontend | Single-file HTML/JS UI served by FastAPI; CLI script as an alternative | No React build step needed for v1 |
 
## Project Structure
```
backend/
├── app.py              # FastAPI app: /clone, /chat, /health, serves the UI
├── cli.py              # Terminal mode: paste URL → chat loop, no server needed
├── github_loader.py     # Clone + filter/read repo files
├── rag.py               # Build + query the in-memory LlamaIndex index
├── graph.py              # 3-node LangGraph workflow
├── prompts.py             # Centralized prompt templates per task type
├── static/index.html       # Browser UI (paste link, clone, chat)
├── requirements.txt
└── repos/                # Cloned repos land here (gitignored)
```
 
## Features Delivered
- Clone any public GitHub repository on demand
- Filtered, in-memory indexing (skips `node_modules`, `.git`, `build`, `dist`, oversized generated files)
- Conversational Q&A grounded in actual source code
- Six task-specific modes handled by the same agent: summary, folder explanation, new-contributor onboarding, README generation, bug/code-smell detection, refactor suggestions
- Two ways to run it: a terminal CLI loop, and a browser UI with quick-prompt buttons for the extras
## What It Demonstrates
- End-to-end RAG pipeline design (ingestion → chunking/indexing → retrieval → generation)
- Multi-step agent orchestration with LangGraph
- Practical prompt engineering (task classification + prompt-per-intent routing)
- API design with FastAPI, including serving a lightweight UI from the same app
- Working with source code as unstructured data at the file level
