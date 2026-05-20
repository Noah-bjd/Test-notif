# Notion → Slack Task Notifier

Polls your Notion database every 10 minutes. When a task gets an assignee, that person gets a Slack DM automatically. Runs free on Vercel.

---

## Step 1 — Get your Notion integration token

1. Go to https://www.notion.so/my-integrations
2. Click **+ New integration**
3. Name it (e.g. "Slack Notifier"), select your workspace, click Submit
4. Copy the **Internal Integration Token** (starts with `secret_`)
5. Go to your Notion database → click **...** (top right) → **Connections** → add your integration

---

## Step 2 — Get your Slack bot token

1. Go to https://api.slack.com/apps → **Create New App** → From scratch
2. Name it (e.g. "Task Notifier"), pick your workspace
3. Go to **OAuth & Permissions** → under **Bot Token Scopes** add:
   - `chat:write`
   - `users:read`
   - `users:read.email`
4. Click **Install to Workspace** → copy the **Bot User OAuth Token** (starts with `xoxb-`)
5. Invite the bot to your workspace DMs: in Slack, open the bot's profile → **Message**

---

## Step 3 — Map Notion names to Slack user IDs

In `api/poll.py`, fill in the `ASSIGNEE_TO_SLACK` dict:

```python
ASSIGNEE_TO_SLACK = {
    "Ayoub Tabout": "U08XXXXXXXXX",
    "Your Name":    "U09XXXXXXXXX",
}
```

To find a Slack user ID:
- Open Slack → click the person's name → **View full profile** → **More** → **Copy member ID**

---

## Step 4 — Deploy to Vercel

```bash
npm i -g vercel
vercel login
vercel --prod
```

When prompted, add environment variables:
- `NOTION_TOKEN` → your secret_ token
- `NOTION_DATABASE_ID` → `364b0410198480cf8749f9c1ea882e90`
- `SLACK_BOT_TOKEN` → your xoxb- token

Or add them in the Vercel dashboard under **Settings → Environment Variables**.

---

## How it works

- Vercel runs `/api/poll` every **10 minutes** via cron
- The script queries Notion for tasks with an assignee edited in the last 10 minutes
- For each assignee found, it sends a Slack DM with the task name + link
- If a name isn't in the map, it logs a warning and skips

---

## Limitations

- **10 min delay** — not real-time, but close enough for task assignments
- **Name mapping is manual** — if you add a new team member, update `ASSIGNEE_TO_SLACK`
- Vercel free cron runs up to **once per day on hobby plan** — upgrade to Pro ($20/mo) for every-10-min, OR use a free alternative like [cron-job.org](https://cron-job.org) to hit your Vercel URL on a schedule

---

## Free cron alternative (recommended)

Since Vercel hobby plan limits cron frequency:

1. Deploy to Vercel (free)
2. Go to https://cron-job.org → create free account
3. Add a new cron job pointing to `https://your-app.vercel.app/api/poll`
4. Set schedule to every 10 minutes
5. Done — completely free, no limits
