# Developer Onboarding

## What This Project Does

Cursor Live Trainer is a RAG chatbot that answers questions about Cursor IDE training content. Users upload **`.docx` transcript files** (not videos). The app parses, chunks, embeds, and indexes the text so the chat can return grounded answers with source citations.

## Getting Started

1. Clone the repository
2. Install Python 3.12+
3. Copy `.env.example` to `.env` and set `OPENAI_API_KEY`
4. Install dependencies: `pip install -e ".[dev]"`
5. Init DB: `python scripts/init_db.py`
6. Run: `uvicorn cursor_live_trainer.main:app --reload`

Open http://localhost:8000

## Project Layout

```
src/cursor_live_trainer/
├── api/              # FastAPI routes and dependency injection
├── services/         # Business logic (chat, indexing, retrieval)
├── repositories/     # SQLite data access
├── ingestion/        # .docx parsing (python-docx)
├── rag/              # Chunking, query utils, RAG chain
├── vectorstore/      # ChromaDB wrapper
├── llm/              # LLM provider adapters
├── embeddings/       # OpenAI embedding service
├── models/           # SQLAlchemy ORM entities
├── schemas/          # Pydantic request/response DTOs
└── config/           # Settings and constants

templates/            # Jinja2 HTML pages
static/               # CSS and JavaScript
tests/                # Unit and integration tests
docs/                 # Architecture and API documentation
```

## Key Files

| File | Purpose |
|------|---------|
| `main.py` | App factory and Uvicorn entry point |
| `ingestion/docx_parser.py` | Parse `.docx` paragraphs and headings |
| `ingestion/pipeline.py` | Orchestrate document parsing |
| `services/document_processing_service.py` | Upload validation and storage |
| `services/indexing_service.py` | Parse → clean → chunk → embed → index |
| `services/retrieval_service.py` | Semantic search with session-aware boosting |
| `services/chat_service.py` | RAG chat orchestration |
| `rag/chain.py` | Source filtering and LLM generation |
| `rag/query_utils.py` | Session number extraction, summary detection |
| `vectorstore/chroma_store.py` | ChromaDB read/write |

## Typical Workflow

1. Upload a `.docx` transcript via the **Transcripts** page or `POST /upload-document`
2. Click **Index Pending** or call `POST /index-documents`
3. Ask questions in chat — e.g. "Provide summary of session 11"
4. Answers cite document name and section from retrieved chunks

## Adding a Feature

Follow the layered architecture:

1. Add repository methods if new data access is needed
2. Implement business logic in a service
3. Expose via a thin route handler in `api/routes/`
4. Add Pydantic schemas for request/response
5. Write pytest tests (unit for services, integration for API)

## Running Tests

```bash
pytest                          # all tests
pytest tests/unit/              # unit only
pytest tests/integration/       # API integration
ruff check src tests            # lint
mypy src/cursor_live_trainer    # type check
```

## Configuration

See [Deployment Guide](deployment.md) for environment variables. Key settings:

- `ALLOWED_DOCUMENT_EXTENSIONS` — accepted upload formats (default: `docx`)
- `TOP_K` — chunks retrieved per query (default: 5)
- `SUMMARY_TOP_K` — chunks retrieved for summary queries (default: 15)
- `SIMILARITY_THRESHOLD` — minimum relevance score (default: 0.25)
