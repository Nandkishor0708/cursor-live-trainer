"""Application constants."""

COLLECTION_NAME = "cursor_training_documents"
CHAT_STREAM_EVENT = "message"
CHAT_DONE_EVENT = "done"
CHAT_ERROR_EVENT = "error"

UNAVAILABLE_ANSWER = (
    "I could not find this information in the uploaded Cursor IDE training transcripts. "
    "Please try rephrasing your question or ask about a topic covered in the training material."
)

SUPPORTED_DOCUMENT_MIME_TYPES = {
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/octet-stream",
}
