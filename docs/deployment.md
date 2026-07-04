# Deployment Guide

## Docker (Recommended)

```bash
cp .env.example .env
# Set OPENAI_API_KEY in .env
docker compose up --build -d
curl http://localhost:8000/health
```

### Volumes

| Host Path | Container Path | Purpose |
|-----------|---------------|---------|
| `./data` | `/app/data` | SQLite DB, ChromaDB, transcript uploads |
| `./templates` | `/app/templates` | Jinja2 HTML templates |
| `./static` | `/app/static` | CSS and JavaScript assets |

## Local Production

```bash
pip install -e .
python scripts/init_db.py
uvicorn cursor_live_trainer.main:app --host 0.0.0.0 --port 8000 --workers 2
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | — | Required for embeddings and GPT |
| `ANTHROPIC_API_KEY` | — | Optional, for Anthropic LLM provider |
| `MODEL_NAME` | `gpt-4o` | LLM model name |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | Embedding model |
| `LLM_PROVIDER` | `openai` | `openai` or `anthropic` |
| `ALLOWED_DOCUMENT_EXTENSIONS` | `docx` | Accepted transcript upload formats |
| `VECTOR_DB_PATH` | `./data/chroma` | ChromaDB persistence |
| `SQLITE_PATH` | `./data/app.db` | SQLite database |
| `UPLOAD_DIR` | `./data/uploads` | Transcript file storage |
| `CHUNK_SIZE` | `1000` | Text chunk size (characters) |
| `CHUNK_OVERLAP` | `200` | Overlap between chunks |
| `TOP_K` | `5` | Chunks retrieved per query |
| `SUMMARY_TOP_K` | `15` | Chunks retrieved for summary/overview queries |
| `SIMILARITY_THRESHOLD` | `0.25` | Minimum relevance score for retrieval |
| `TEMPERATURE` | `0.1` | LLM temperature |
| `MAX_TOKENS` | `1024` | Max LLM response tokens |
| `MAX_UPLOAD_SIZE_MB` | `50` | Max transcript file size |
| `MAX_CONVERSATION_HISTORY` | `10` | Messages included in chat context |
| `LOG_LEVEL` | `INFO` | Logging level |
| `CORS_ORIGINS` | `*` | Allowed CORS origins |

## Backup

Back up the `./data` directory which contains:
- `app.db` — SQLite database (document metadata, chat history)
- `chroma/` — vector embeddings
- `uploads/` — original `.docx` transcript files

## Re-indexing

If embeddings are corrupted or settings change (chunk size, embedding model):

```bash
python scripts/reindex.py
```

Or use the **Reindex All** button on the Transcripts page, or `POST /reindex`.

## Health Check

```bash
curl http://localhost:8000/health
curl http://localhost:8000/metrics
```
