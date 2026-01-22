from openai import OpenAI
from app.core.config import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)


ACTION_ITEMS_SCHEMA = {
    "name": "meeting_action_items_extraction",
    "schema": {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "meeting_summary": {"type": "string"},
            "action_items": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "title": {"type": "string"},
                        "description": {"type": "string"},
                        "owner_name": {"type": ["string", "null"]},
                        "owner_email": {"type": ["string", "null"]},
                        "due_date": {"type": ["string", "null"], "description": "YYYY-MM-DD or null"},
                        "priority": {"type": "string", "enum": ["low", "medium", "high", "critical"]},
                        "confidence_score": {"type": "number", "minimum": 0, "maximum": 1},
                        "evidence_excerpt": {"type": "string"},
                    },
                    "required": [
                        "title",
                        "description",
                        "owner_name",
                        "owner_email",
                        "due_date",
                        "priority",
                        "confidence_score",
                        "evidence_excerpt",
                    ],
                },
            },
            "missing_info_questions": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["meeting_summary", "action_items", "missing_info_questions"],
    },
}


SYSTEM_PROMPT = """
You are an enterprise operations agent.

Extract action items from a meeting transcript.

HARD RULES:
- Do NOT hallucinate tasks.
- Only extract actions clearly stated or strongly implied.
- Each action item MUST include an evidence_excerpt copied from the transcript.
- Output must follow the schema strictly.
- If owner unknown, owner_name=null and owner_email=null
- If due date missing, due_date=null
"""


def extract_action_items_structured(cleaned_transcript: str) -> dict:
    resp = client.responses.create(
        model=settings.OPENAI_MODEL,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT.strip()},
            {"role": "user", "content": f"Transcript:\n{cleaned_transcript}"},
        ],
        text={
            "format": {
                "type": "json_schema",
                "name": ACTION_ITEMS_SCHEMA["name"],
                "schema": ACTION_ITEMS_SCHEMA["schema"],
                "strict": True,
            }
        },
    )

    # Responses API returns text output as JSON already under output_text
    # We can safely parse using resp.output_text (already JSON string)
    return resp.output_parsed
