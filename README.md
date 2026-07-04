# Cursor Live Trainer

Production-ready RAG chatbot that answers questions exclusively from uploaded Cursor IDE training transcripts (`.docx`).

## Features

- Upload `.docx` transcript files
- Automatic parsing, cleaning, and intelligent chunking
- OpenAI embeddings + ChromaDB vector search
- Session-aware retrieval (e.g. "summary of session 11")
- RAG-based grounded answers with source citations
- Multi-turn conversation with streaming responses
- ChatGPT-style web UI with dark mode
- Transcript management and re-indexing
- Docker deployment ready

## Quick Start

### Prerequisites

- Python 3.12+
- OpenAI API key

### Installation

```bash
cd cursor-live-trainer
cp .env.example .env
# Edit .env and set OPENAI_API_KEY

pip install -e ".[dev]"
python scripts/init_db.py
uvicorn cursor_live_trainer.main:app --reload --host 0.0.0.0 --port 8000
```

Open http://localhost:8000

### Docker

```bash
cp .env.example .env
docker compose up --build
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Chat UI |
| GET | `/documents/page` | Transcript management UI |
| GET | `/settings/page` | Settings UI |
| POST | `/chat` | RAG chat (supports streaming) |
| GET | `/chat/history` | Conversation history |
| DELETE | `/chat/history` | Clear conversations |
| POST | `/upload-document` | Upload `.docx` transcript |
| POST | `/index-documents` | Index pending transcripts |
| GET | `/documents` | List transcripts |
| DELETE | `/documents/{id}` | Delete transcript |
| POST | `/reindex` | Rebuild vector index |
| GET | `/health` | Health check |
| GET | `/metrics` | Application metrics |
| GET | `/config` | Runtime configuration |

## Workflow

1. Upload `.docx` transcripts via the **Transcripts** page (`/documents/page`)
2. Click **Index Pending** to parse, chunk, and embed
3. Ask questions in chat — answers cite document name and section
4. For session summaries, ask e.g. "Provide summary of session 11"

## Configuration

Key environment variables (see `.env.example` for full list):

| Variable | Default | Description |
|----------|---------|-------------|
| `ALLOWED_DOCUMENT_EXTENSIONS` | `docx` | Accepted upload formats |
| `TOP_K` | `5` | Chunks retrieved per query |
| `SUMMARY_TOP_K` | `15` | Chunks for summary queries |
| `SIMILARITY_THRESHOLD` | `0.25` | Minimum relevance score |

## Documentation

- [Architecture](docs/architecture.md)
- [API Reference](docs/api.md)
- [Deployment](docs/deployment.md)
- [Developer Onboarding](docs/onboarding.md)

## Development

```bash
pytest
ruff check src tests
mypy src/cursor_live_trainer
```

## License

MIT
