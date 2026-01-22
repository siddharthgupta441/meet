import requests
from app.core.config import settings


def send_slack_message(text: str, channel: str | None = None):
    """
    Sends a Slack message using Slack Bot Token.
    """
    if not settings.SLACK_BOT_TOKEN:
        raise RuntimeError("SLACK_BOT_TOKEN not configured")

    url = "https://slack.com/api/chat.postMessage"
    payload = {
        "channel": channel or settings.SLACK_DEFAULT_CHANNEL,
        "text": text,
    }

    resp = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {settings.SLACK_BOT_TOKEN}",
            "Content-Type": "application/json; charset=utf-8",
        },
        json=payload,
        timeout=20,
    )

    data = resp.json()
    if not data.get("ok"):
        raise RuntimeError(f"Slack message failed: {data}")
