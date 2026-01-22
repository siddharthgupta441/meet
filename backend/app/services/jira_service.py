import requests
from app.core.config import settings
from requests.auth import HTTPBasicAuth


def create_jira_issue(summary: str, description: str, issue_type: str = "Task") -> str:
    """
    Returns created Jira Issue Key (e.g., PROJ-123)
    """
    url = f"{settings.JIRA_BASE_URL}/rest/api/3/issue"

    payload = {
        "fields": {
            "project": {"key": settings.JIRA_PROJECT_KEY},
            "summary": summary,
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": description}],
                    }
                ],
            },
            "issuetype": {"name": issue_type},
        }
    }

    resp = requests.post(
        url,
        json=payload,
        auth=HTTPBasicAuth(settings.JIRA_EMAIL, settings.JIRA_API_TOKEN),
        headers={"Accept": "application/json", "Content-Type": "application/json"},
        timeout=20,
    )

    if resp.status_code not in (200, 201):
        raise RuntimeError(f"Jira create issue failed: {resp.status_code} {resp.text}")

    data = resp.json()
    return data["key"]
