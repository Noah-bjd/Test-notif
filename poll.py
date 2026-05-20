import os
import json
import requests
from datetime import datetime, timezone, timedelta

NOTION_TOKEN = os.environ["NOTION_TOKEN"]
NOTION_DATABASE_ID = os.environ["NOTION_DATABASE_ID"]
SLACK_BOT_TOKEN = os.environ["SLACK_BOT_TOKEN"]

# Map Notion user display names or emails → Slack user IDs
# Fill this in after setup (see README)
ASSIGNEE_TO_SLACK = {
    "Noah": "U0B4PBDJD9S",
    "mahok230": "U0B4MND442D",
    "Nouhaila Bouljihad": "U0B4DC1NDFV",
}

NOTION_HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json",
}

SLACK_HEADERS = {
    "Authorization": f"Bearer {SLACK_BOT_TOKEN}",
    "Content-Type": "application/json",
}


def get_recently_assigned_tasks():
    """
    Query Notion for tasks where Assignee was set in the last 10 minutes.
    We filter by last_edited_time to catch newly assigned tasks.
    """
    since = (datetime.now(timezone.utc) - timedelta(minutes=10)).isoformat()

    payload = {
        "filter": {
            "and": [
                {
                    "property": "Assignee",
                    "people": {"is_not_empty": True}
                },
                {
                    "timestamp": "last_edited_time",
                    "last_edited_time": {"after": since}
                }
            ]
        }
    }

    url = f"https://api.notion.com/v1/databases/{NOTION_DATABASE_ID}/query"
    res = requests.post(url, headers=NOTION_HEADERS, json=payload)
    res.raise_for_status()
    return res.json().get("results", [])


def get_slack_user_id(notion_user_name):
    """Look up Slack user ID from the hardcoded map."""
    slack_id = ASSIGNEE_TO_SLACK.get(notion_user_name)
    if not slack_id:
        print(f"[WARN] No Slack ID mapped for Notion user: {notion_user_name}")
    return slack_id


def send_slack_dm(slack_user_id, task_name, task_url):
    """Send a private DM to the assignee on Slack."""
    payload = {
        "channel": slack_user_id,
        "text": f":clipboard: *You've been assigned a task in Notion*\n*Task:* {task_name}\n*Link:* {task_url}"
    }
    res = requests.post(
        "https://slack.com/api/chat.postMessage",
        headers=SLACK_HEADERS,
        json=payload
    )
    data = res.json()
    if not data.get("ok"):
        print(f"[ERROR] Slack DM failed: {data.get('error')}")
    else:
        print(f"[OK] DM sent to {slack_user_id} for task: {task_name}")


def handler(request=None):
    """Vercel serverless function entry point."""
    tasks = get_recently_assigned_tasks()
    print(f"[INFO] Found {len(tasks)} recently edited tasks with assignees")

    notified = 0
    for task in tasks:
        props = task.get("properties", {})

        # Get task name
        title_prop = props.get("Task Name", {}).get("title", [])
        task_name = title_prop[0]["plain_text"] if title_prop else "Untitled"

        # Get task URL
        task_url = task.get("url", "")

        # Get assignees (can be multiple)
        assignees = props.get("Assignee", {}).get("people", [])
        for person in assignees:
            name = person.get("name", "")
            slack_id = get_slack_user_id(name)
            if slack_id:
                send_slack_dm(slack_id, task_name, task_url)
                notified += 1

    return {"notified": notified, "checked": len(tasks)}


if __name__ == "__main__":
    result = handler()
    print(f"[DONE] {result}")
