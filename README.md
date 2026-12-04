# Creative Job Alerts → Discord

Every 10 minutes this bot checks free job sources for **video editing, motion
design, animation, videography and content-creator jobs** and posts the new ones
to your Discord channel. It runs free on GitHub, so it keeps working while your
computer is off.

**Where it looks**

| Source | What it is |
|---|---|
| Bluesky | An X-like social network that allows free searching. Catches "we're hiring a video editor" posts |
| Mastodon | Social network; watches #hiring, #getfedihired, #videoeditor, #filmjobs |
| Himalayas, Remote OK, We Work Remotely, Jobicy, Remotive | Remote job boards |

X (Twitter) isn't included because reading posts from X requires a paid developer account.

---

## Setup (about 10 minutes, one time)

### 1. Make a Discord webhook (the "address" the bot posts to)
1. In Discord, make a private server or channel for alerts, e.g. `#job-alerts`.
2. Click the ⚙️ next to the channel name → **Integrations** → **Webhooks** → **New Webhook**.
3. Click **Copy Webhook URL**. Treat this link like a password: anyone who has it can post to your channel.

### 2. Put this folder on GitHub
1. Sign in at github.com and click **+ → New repository**.
2. Name it `job-alerts`. Choose **Public** (unlimited free running time; your Discord link stays secret either way).
   *If you choose Private, open `.github/workflows/job-alerts.yml` and change `*/10` to `*/30`, or you'll run out of free minutes.*
3. Click **Create repository**, then **uploading an existing file**, and drag in **everything in this folder**, including the hidden `.github` folder.
   (On a Mac, press `Cmd + Shift + .` in Finder to show hidden folders.)
4. Click **Commit changes**.

### 3. Give GitHub your Discord link (privately)
1. In your repository: **Settings → Secrets and variables → Actions → New repository secret**.
2. Name: `DISCORD_WEBHOOK_URL`
3. Secret: paste the webhook URL from step 1 → **Add secret**.

### 4. Turn it on
1. Go to the **Actions** tab. If asked, click **I understand my workflows, go ahead and enable them**.
2. Click **Job alerts** → **Run workflow** → **Run workflow**.
3. Within a minute or so, Discord gets a "👋 Job alerts are live" message plus the 5 newest jobs. After that, the bot checks every 10 minutes and sends only jobs you haven't seen yet.

---

## 🔥 Best matches and ready-to-send pitches

A job that matches your role keywords **and** mentions your niche (DTC, ecommerce,
paid social, UGC, AI video tools, AI workflows; see `NICHE_KEYWORDS` in `config.py`)
is a **🔥 BEST MATCH**. It's sent first, in gold, with a "Why it's a match" line.

Each best match also comes with a **pitch written for that job** (company name and
role filled in). In Discord, long-press (phone) or right-click (computer) the message
→ **Copy Text**, then paste it where you apply. Edit `PITCH_TEMPLATE` in `config.py`
once to add your portfolio link, name and contact details.

## Changing what you get alerted on

Everything is in **`config.py`**, and each section has a plain-English note.
Edit it on GitHub (open the file → ✏️ pencil icon → **Commit changes**).

- **Getting jobs you don't want?** Remove the too-broad words from `ROLE_KEYWORDS`
  (e.g. `"content creator"`), or add the unwanted words to `EXCLUDE_PHRASES`.
- **Missing jobs?** Add titles to `ROLE_KEYWORDS` and searches to `BLUESKY_SEARCHES`.
- **Too noisy?** Lower `MAX_ALERTS_PER_RUN`, or turn a source off in `SOURCES`.

## Good to know

- The **Actions** tab shows each check. A red ❌ means something failed; click it to see why.
- `seen.json` is the bot's memory of jobs it already sent you. The bot updates it
  on its own, so don't edit it. Deleting it makes the bot start fresh.
- GitHub pauses scheduled bots in repositories with **no activity for 60 days**. If
  alerts stop, open the Actions tab and click **Enable workflow**.
- GitHub's timer can run a few minutes late at busy times. That's normal.

## Running it on your own computer (optional)

```bash
python3 job_alert.py --dry-run
```
Prints the matches without sending anything. To test your Discord link:
```bash
DISCORD_WEBHOOK_URL="paste-your-link" python3 job_alert.py --test
```
