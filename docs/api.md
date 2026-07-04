# API Documentation

## Pages

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Chat UI |
| GET | `/documents/page` | Transcript management UI |
| GET | `/settings/page` | Settings UI |
| GET | `/videos/page` | Legacy redirect to `/documents/page` |

## Chat

### POST /chat

Send a message and receive a RAG-grounded response.

**Request:**
```json
{
  "message": "Provide summary of session 11",
  "conversation_id": "optional-uuid",
  "stream": true
}
```

**Response (non-streaming):**
```json
{
  "conversation_id": "uuid",
  "message": "Answer text...",
  "sources": [
    {
      "document_id": "uuid",
      "document_name": "Session 11",
      "section_heading": "Introduction",
      "paragraph_index": 3,
      "chunk_id": "uuid",
      "excerpt": "Short preview...",
      "content": "Full chunk text used for generation...",
      "relevance_score": 0.85,
      "module": "Session 11",
      "trainer": "Nizam"
    }
  ],
  "confidence": 0.82,
  "follow_up_questions": ["Question 1?", "Question 2?"]
}
```

**Streaming events** (when `stream: true`):
- `conversation_id` — assigned conversation UUID
- `sources` — retrieved citations
- `confidence` — average relevance score
- `token` — incremental answer text
- `follow_ups` — suggested follow-up questions
- `done` — stream complete

### GET /chat/history

List all conversations or fetch messages for a specific conversation.

| Parameter | Description |
|-----------|-------------|
| `conversation_id` (optional) | Return messages for one conversation |

### DELETE /chat/history

Clear all conversation history.

## Documents

### POST /upload-document

Multipart form upload of a `.docx` transcript file.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| file | file | yes | `.docx` transcript file |
| display_name | string | no | Human-readable name (defaults to filename stem) |
| module | string | no | Training module label |
| trainer | string | no | Trainer name |

**Response:**
```json
{
  "id": "uuid",
  "filename": "session11.docx",
  "display_name": "Session 11",
  "status": "pending",
  "message": "Document uploaded successfully. Run indexing to make it searchable."
}
```

### POST /index-documents

Parse, chunk, embed, and index all `pending` and `failed` documents.

**Response:**
```json
{
  "indexed_count": 1,
  "failed_count": 0,
  "message": "Indexed 1 documents, 0 failed",
  "failures": []
}
```

### GET /documents

List all uploaded transcripts with status and metadata.

### DELETE /documents/{id}

Delete transcript file, SQLite metadata, parsed sections, and ChromaDB vector chunks.

### POST /reindex

Clear the vector store and re-index all documents from scratch.

## System

### GET /health

Returns application health status.

### GET /config

Returns non-secret runtime configuration (model names, chunk settings, thresholds).

### GET /metrics

```json
{
  "total_requests": 0,
  "total_chats": 0,
  "indexed_documents": 0,
  "pending_documents": 0
}
```
