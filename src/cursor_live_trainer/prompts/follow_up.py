"""Follow-up question prompt templates."""

import json


def build_follow_up_prompt(question: str, answer: str) -> str:
    """Build prompt for generating follow-up questions."""
    return (
        f"Original question: {question}\n"
        f"Answer: {answer}\n\n"
        "Generate 3 follow-up questions as a JSON array of strings."
    )


def parse_follow_up_response(response: str) -> list[str]:
    """Parse LLM response into follow-up questions list."""
    try:
        start = response.find("[")
        end = response.rfind("]") + 1
        if start >= 0 and end > start:
            parsed = json.loads(response[start:end])
            if isinstance(parsed, list):
                return [str(q) for q in parsed[:3]]
    except (json.JSONDecodeError, TypeError):
        pass
    return []
