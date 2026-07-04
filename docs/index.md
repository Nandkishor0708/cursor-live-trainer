# Cursor Live Trainer

A production-ready RAG chatbot that answers questions exclusively from uploaded Cursor IDE training transcripts (`.docx` files).

## How It Works

1. Upload `.docx` transcript files via the web UI or API
2. Index them to parse, chunk, embed, and store in ChromaDB
3. Ask questions in chat — answers are grounded in transcript content with source citations
4. Session-aware retrieval boosts results when you reference a specific session (e.g. "summary of session 11")

## Documentation

- [Architecture](architecture.md) — system design, data model, RAG pipeline
- [API Reference](api.md) — REST endpoints and request/response formats
- [Deployment](deployment.md) — Docker, environment variables, backup
- [Developer Onboarding](onboarding.md) — local setup, project layout, conventions

## Quick Start

See the [README](../README.md) for installation and usage instructions.
