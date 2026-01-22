"""
Replace this with OpenAI / Azure OpenAI / local model later.
This file provides an interface to call an LLM and get JSON.
"""

import json


def fake_llm_extract_action_items(transcript_text: str) -> dict:
    # MVP: mock output so frontend works
    return {
        "meeting_summary": "This meeting discussed deliverables and deadlines.",
        "action_items": [
            {
                "title": "Prepare weekly progress report",
                "description": "Create a summary report and share with the team.",
                "owner_name": None,
                "owner_email": None,
                "due_date": None,
                "priority": "medium",
                "confidence_score": 0.72,
                "evidence_excerpt": "Let's share a weekly report every Friday."
            }
        ],
        "missing_info_questions": [
            "Who will own the weekly progress report?"
        ]
    }
