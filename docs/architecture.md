# Architecture

## Overview

Cursor Live Trainer is a layered FastAPI application implementing Retrieval-Augmented Generation (RAG) over uploaded Cursor IDE training transcripts stored as `.docx` files. The system parses transcript documents, chunks and embeds the text, and answers user questions exclusively from that indexed content.

There is **no video processing pipeline** — no Whisper transcription, no ffmpeg audio extraction. Users upload pre-written transcript files (`.docx`) that are parsed directly.

```mermaid
flowchart TB
    subgraph presentation [Presentation]
        UI[Templates + Bootstrap + JS]
        Pages["Pages: /, /documents/page, /settings/page"]
        API[FastAPI Routes]
    end
    subgraph application [Application]
        ChatSvc[ChatService]
        DocSvc[DocumentProcessingService]
        IndexSvc[IndexingService]
        RetrievalSvc[RetrievalService]
        ConvSvc[ConversationService]
    end
    subgraph infrastructure [Infrastructure]
        Chroma[ChromaDB]
        SQLite[(SQLite)]
        OpenAI[OpenAI APIs]
        DocxParser[python-docx]
    end
    UI --> Pages --> API
    API --> application --> infrastructure
```

## Layered Structure

| Layer | Location | Responsibility |
|-------|----------|----------------|
| API | `api/routes/` | HTTP routing, request/response mapping |
| Services | `services/` | Business logic orchestration |
| Repositories | `repositories/` | SQLite data access |
| RAG | `rag/` | Chunking, query parsing, generation chain |
| Ingestion | `ingestion/` | `.docx` parsing pipeline |
| Vector store | `vectorstore/` | ChromaDB embedding storage |
| LLM / Embeddings | `llm/`, `embeddings/` | OpenAI provider adapters |

Routes must not contain business logic. Services coordinate repositories and infrastructure via dependency injection in `api/deps.py`.

## Data Model

### SQLite (`data/app.db`)

| Table | Purpose |
|-------|---------|
| `documents` | Transcript metadata (filename, display name, module, trainer, status) |
| `document_sections` | Parsed paragraphs and headings from each `.docx` |
| `conversations` | Chat session metadata |
| `messages` | User/assistant messages with source citations |
| `metrics` | Application counters |

### Document lifecycle statuses

`pending` → `parsing` → `indexing` → `indexed` (or `failed`)

### ChromaDB (`data/chroma`)

Collection: `cursor_training_documents`

Each chunk stores:
- `document_id`, `document_name`, `module`, `trainer`
- `section_heading`, `paragraph_index`, `chunk_id`, `source_file`
- Embedded text prefixed with document metadata for better retrieval

## Document Processing Pipeline

1. **Upload** — `.docx` file validated (extension, size, MIME) and saved to `data/uploads/`
2. **Parse** — `DocxParser` extracts paragraphs and headings via `python-docx`
3. **Clean** — `transcript_cleaner` normalizes whitespace and noise
4. **Chunk** — `TranscriptChunker` splits sections with overlap, preserving metadata
5. **Embed** — OpenAI `text-embedding-3-small` generates vectors
6. **Index** — Chunks stored in ChromaDB; document status set to `indexed`

Upload and indexing are **separate steps**. A document remains `pending` until **Index Pending** is triggered.

## RAG Pipeline

1. User question is sanitized and embedded
2. ChromaDB semantic similarity search returns top-K chunks
3. **Session-aware boosting** — if the query references a session (e.g. "session 11"), the system resolves the matching document from SQLite and performs an additional scoped search by `document_id`
4. **Summary queries** — detected by keywords (`summary`, `overview`, `recap`, etc.) and retrieve more chunks (`SUMMARY_TOP_K`, default 15)
5. Sources filtered by similarity threshold (lower threshold for session-scoped queries)
6. Full chunk text passed to the LLM (not truncated excerpts)
7. Appropriate system prompt selected (Q&A vs summary)
8. LLM generates grounded answer with streaming support
9. Response includes source citations with document name and section

```mermaid
sequenceDiagram
    participant User
    participant ChatService
    participant RetrievalService
    participant ChromaDB
    participant SQLite
    participant RAGChain
    participant LLM

    User->>ChatService: POST /chat
    ChatService->>RetrievalService: retrieve(question)
    RetrievalService->>ChromaDB: similarity_search(top_k)
    alt session referenced
        RetrievalService->>SQLite: find_by_session_number
        RetrievalService->>ChromaDB: similarity_search_by_document_id
    end
    RetrievalService-->>ChatService: SourceCitation list
    ChatService->>RAGChain: filter + generate/stream
    RAGChain->>LLM: grounded prompt
    LLM-->>User: answer + sources
```

## Anti-Hallucination

- Strict system prompts requiring context-only answers
- Similarity threshold gate before LLM invocation
- Mandatory source citations with document name and section
- `UNAVAILABLE_ANSWER` returned when no chunks pass the threshold
- Summary-specific prompt for overview requests

## Web UI

| Route | Page |
|-------|------|
| `/` | Chat interface |
| `/documents/page` | Transcript upload, index, and management |
| `/settings/page` | Runtime configuration display |
| `/videos/page` | Legacy redirect → `/documents/page` |

Static assets served from `/static/`.
