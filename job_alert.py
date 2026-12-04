#!/usr/bin/env python3
"""Creative job alerts: checks free job boards and social media for new
video/creative jobs and posts the new ones to a Discord channel.

Usage:
    python job_alert.py            # check now, send new jobs to Discord
    python job_alert.py --dry-run  # check now, print matches, send nothing, save nothing
    python job_alert.py --test     # send one test message to Discord

The Discord webhook link is read from the DISCORD_WEBHOOK_URL environment
variable. Settings live in config.py. Only the Python standard library is used.
"""

import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

import config

HERE = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(HERE, "seen.json")
USER_AGENT = "creative-job-alerts/1.0 (personal job alert bot)"
REMOTIVE_EVERY = timedelta(hours=6)
FORGET_AFTER = timedelta(days=45)
NOW = datetime.now(timezone.utc)

SOURCE_COLORS = {
    "Bluesky": 0x1185FE,
    "Mastodon": 0x6364FF,
    "Himalayas": 0x4F46E5,
    "Remote OK": 0xFF4742,
    "We Work Remotely": 0x1F2937,
    "Jobicy": 0x10B981,
    "Remotive": 0xF59E0B,
}


# ----------------------------------------------------------------- helpers

def http_get(url, timeout=25):
    req = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        "Accept": "application/json, application/rss+xml, application/xml, */*",
    })
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def get_json(url):
    return json.loads(http_get(url))


def clean_text(value):
    """HTML -> plain text."""
    s = str(value or "")
    s = re.sub(r"<br\s*/?>|</p>|</li>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t\r\f\v]+", " ", s)
    s = re.sub(r"\n\s*\n+", "\n", s)
    return s.strip()


def parse_date(value):
    if value in (None, "", "None"):
        return None
    try:
        if isinstance(value, (int, float)) or str(value).isdigit():
            return datetime.fromtimestamp(int(value), tz=timezone.utc)
        s = str(value).strip()
        if re.match(r"^[A-Za-z]{3},", s):  # RSS style: "Thu, 04 Dec 2026 10:00:00 +0000"
            d = parsedate_to_datetime(s)
        else:
            s = s.replace("Z", "+00:00")
            # Python 3.9 only accepts 3 or 6 fraction digits
            s = re.sub(r"\.(\d+)", lambda m: "." + (m.group(1) + "000000")[:6], s)
            d = datetime.fromisoformat(s)
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return d.astimezone(timezone.utc)
    except (ValueError, TypeError, OverflowError):
        return None


def phrase_regex(phrases):
    parts = []
    for p in phrases:
        p = p.strip().lower()
        if not p:
            continue
        esc = re.escape(p)
        start = r"\b" if p[0].isalnum() else ""
        end = r"s?\b" if p[-1].isalnum() else ""
        parts.append(start + esc + end)
    if not parts:
        return None
    return re.compile("|".join(parts), re.I)


ROLE_RE = phrase_regex(config.ROLE_KEYWORDS)
HIRING_RE = phrase_regex(config.HIRING_PHRASES)
EXCLUDE_RE = phrase_regex(config.EXCLUDE_PHRASES)
NICHE_RE = phrase_regex(getattr(config, "NICHE_KEYWORDS", []))
ACRONYMS = {"ai": "AI", "ugc": "UGC", "dtc": "DTC", "d2c": "D2C", "vfx": "VFX",
            "2d": "2D", "3d": "3D", "ads": "ads"}


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def make_job(source, uid, title, url, posted, text="", company="", location="",
             salary="", social=False, author="", details=""):
    return {
        "id": "%s:%s" % (source, uid),
        "source": source,
        "title": clean_text(title)[:250],
        "url": url,
        "posted": parse_date(posted),
        "text": clean_text(text),
        "company": clean_text(company),
        "location": clean_text(location),
        "salary": clean_text(salary),
        "social": social,
        "author": author,
        "details": clean_text(details),
    }


# ----------------------------------------------------------------- sources

def from_bluesky(state):
    jobs = []
    for q in config.BLUESKY_SEARCHES:
        url = ("https://api.bsky.app/xrpc/app.bsky.feed.searchPosts?"
               + urllib.parse.urlencode({"q": q, "sort": "latest", "limit": 25}))
        for p in get_json(url).get("posts", []):
            handle = p.get("author", {}).get("handle", "")
            rkey = p.get("uri", "").rsplit("/", 1)[-1]
            text = p.get("record", {}).get("text", "")
            jobs.append(make_job(
                "Bluesky", p.get("uri"), "@%s on Bluesky" % handle,
                "https://bsky.app/profile/%s/post/%s" % (handle, rkey),
                p.get("record", {}).get("createdAt") or p.get("indexedAt"),
                text=text, social=True, author=handle))
    return jobs


def from_mastodon(state):
    jobs = []
    for tag in config.MASTODON_HASHTAGS:
        url = "https://%s/api/v1/timelines/tag/%s?limit=40" % (
            config.MASTODON_INSTANCE, urllib.parse.quote(tag))
        for s in get_json(url):
            if s.get("reblog"):
                continue
            acct = s.get("account", {}).get("acct", "")
            jobs.append(make_job(
                "Mastodon", s.get("uri") or s.get("id"), "@%s on Mastodon" % acct,
                s.get("url") or s.get("uri"), s.get("created_at"),
                text=s.get("content", ""), social=True, author=acct))
    return jobs


def from_himalayas(state):
    jobs = []
    for q in config.HIMALAYAS_SEARCHES:
        url = "https://himalayas.app/jobs/api/search?" + urllib.parse.urlencode({"q": q})
        for j in get_json(url).get("jobs", []):
            loc = ", ".join(j.get("locationRestrictions") or []) or "Remote"
            sal = ""
            if j.get("minSalary") and j.get("maxSalary"):
                sal = "%s %s-%s / %s" % (j.get("currency") or "", j["minSalary"],
                                          j["maxSalary"], j.get("salaryPeriod") or "")
            jobs.append(make_job(
                "Himalayas", j.get("guid") or j.get("applicationLink"), j.get("title"),
                j.get("applicationLink") or j.get("guid"), j.get("pubDate"),
                text=j.get("excerpt", ""), company=j.get("companyName"),
                location=loc, salary=sal.strip(), details=j.get("description", "")))
    return jobs


def from_remoteok(state):
    jobs = []
    for j in get_json("https://remoteok.com/api"):
        if "position" not in j:  # first item is the legal notice
            continue
        sal = ""
        if str(j.get("salary_min", "0")) not in ("0", "") and str(j.get("salary_max", "0")) not in ("0", ""):
            sal = "$%s-$%s" % (j["salary_min"], j["salary_max"])
        jobs.append(make_job(
            "Remote OK", j.get("id"), j.get("position"), j.get("url"),
            j.get("epoch") or j.get("date"),
            text=" ".join(j.get("tags") or []), company=j.get("company"),
            location=j.get("location") or "Remote", salary=sal,
            details=j.get("description", "")))
    return jobs


def from_weworkremotely(state):
    jobs = []
    for feed in config.WEWORKREMOTELY_FEEDS:
        root = ET.fromstring(http_get(feed))
        for item in root.iter("item"):
            raw_title = item.findtext("title") or ""
            company, _, role = raw_title.partition(": ")
            if not role:
                company, role = "", raw_title
            link = item.findtext("link") or item.findtext("guid")
            jobs.append(make_job(
                "We Work Remotely", item.findtext("guid") or link, role, link,
                item.findtext("pubDate"), text=item.findtext("description") or "",
                company=company, location=item.findtext("region") or "Remote"))
    return jobs


def from_jobicy(state):
    jobs = []
    data = get_json("https://jobicy.com/api/jobs?count=100")
    for j in data.get("jobs", []):
        sal = ""
        if j.get("salaryMin") and j.get("salaryMax"):
            sal = "%s %s-%s" % (j.get("salaryCurrency") or "", j["salaryMin"], j["salaryMax"])
        jobs.append(make_job(
            "Jobicy", j.get("id"), j.get("jobTitle"), j.get("url"), j.get("pubDate"),
            text=j.get("jobExcerpt", ""), company=j.get("companyName"),
            location=j.get("jobGeo") or "Remote", salary=sal.strip(),
            details=j.get("jobDescription", "")))
    return jobs


def from_remotive(state):
    last = parse_date(state.get("last_fetch", {}).get("remotive"))
    if last and NOW - last < REMOTIVE_EVERY:
        return []  # Remotive asks for at most 4 checks a day
    jobs = []
    for j in get_json("https://remotive.com/api/remote-jobs").get("jobs", []):
        jobs.append(make_job(
            "Remotive", j.get("id"), j.get("title"), j.get("url"),
            j.get("publication_date"), text=" ".join(j.get("tags") or []),
            company=j.get("company_name"),
            location=j.get("candidate_required_location") or "Remote",
            salary=j.get("salary") or "", details=j.get("description", "")))
    state.setdefault("last_fetch", {})["remotive"] = NOW.isoformat()
    return jobs


SOURCES = {
    "bluesky": from_bluesky,
    "mastodon": from_mastodon,
    "himalayas": from_himalayas,
    "remoteok": from_remoteok,
    "weworkremotely": from_weworkremotely,
    "jobicy": from_jobicy,
    "remotive": from_remotive,
}


# ----------------------------------------------------------------- filtering

def is_match(job):
    if job["posted"] and NOW - job["posted"] > timedelta(hours=config.MAX_AGE_HOURS):
        return False
    if job["social"]:
        text = job["text"]
        if not ROLE_RE or not ROLE_RE.search(text):
            return False
        if HIRING_RE and not HIRING_RE.search(text):
            return False
        if EXCLUDE_RE and EXCLUDE_RE.search(text):
            return False
        return True
    # Job boards: the job title must contain one of your keywords
    if not ROLE_RE or not ROLE_RE.search(job["title"]):
        return False
    if EXCLUDE_RE and EXCLUDE_RE.search(job["title"]):
        return False
    return True


def dedupe_keys(job):
    keys = [job["id"]]
    if job["social"]:
        keys.append("text:" + norm(job["text"])[:120])  # same post copied around
    elif job["company"]:
        keys.append("job:" + norm(job["title"]) + "|" + norm(job["company"]))
    return keys


def mark_niche(job):
    """Flag 🔥 best matches: jobs that also mention your DTC / ads / AI niche."""
    hits = []
    if NICHE_RE:
        for m in NICHE_RE.finditer(" ".join([job["title"], job["text"], job["details"]])):
            word = m.group(0).lower()
            word = ACRONYMS.get(word, word)
            if word.lower() not in [h.lower() for h in hits]:
                hits.append(word)
    job["why"] = hits[:6]
    job["best"] = bool(hits)


# ----------------------------------------------------------------- pitch

def nice_case(phrase):
    return " ".join(ACRONYMS.get(w.lower(), w) for w in phrase.split())


def with_article(phrase):
    first = phrase.strip().lower()
    an = first[:1] in "aeio" or first.split(" ")[0] in ("ai", "ux", "hr")
    return ("an " if an else "a ") + phrase.strip()


def build_pitch(job):
    template = getattr(config, "PITCH_TEMPLATE", "")
    if not template:
        return ""
    if job["social"]:
        m = ROLE_RE.search(job["text"]) if ROLE_RE else None
        role = with_article(nice_case(m.group(0).lower())) if m else "some help with your videos"
        company = "your brand"
        greeting = "Hi there"
    else:
        title = re.sub(r"\s*[\(\[].*?[\)\]]", "", job["title"]).strip() or job["title"]
        role = with_article(title)
        company = job["company"] or "your brand"
        greeting = "Hi %s team" % job["company"] if job["company"] else "Hi there"
    out = template
    for key, val in (("{greeting}", greeting), ("{role}", role), ("{company}", company)):
        out = out.replace(key, val)
    return out[:1900]


def wants_pitch(job):
    mode = str(getattr(config, "PITCH_FOR", "best")).lower()
    return mode == "all" or (mode == "best" and job["best"])


# ----------------------------------------------------------------- discord

def discord_post(webhook, payload):
    data = json.dumps(payload).encode("utf-8")
    for attempt in range(5):
        req = urllib.request.Request(webhook, data=data, method="POST", headers={
            "Content-Type": "application/json", "User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=20):
                return
        except urllib.error.HTTPError as e:
            if e.code == 429:
                try:
                    wait = float(json.loads(e.read().decode()).get("retry_after", 2))
                except Exception:
                    wait = 2.0
                time.sleep(min(wait, 30) + 0.5)
                continue
            body = e.read().decode("utf-8", "replace")[:300]
            raise RuntimeError("Discord rejected the message (%s): %s" % (e.code, body))
    raise RuntimeError("Discord kept rate-limiting; gave up")


def to_embed(job):
    if job["social"]:
        title = "🎬 Hiring post — " + job["title"]
        desc = job["text"][:600]
    else:
        title = "💼 " + job["title"]
        desc = job["text"][:300]
    if job.get("best"):
        title = "🔥 BEST MATCH · " + title[2:].strip()
    embed = {
        "title": title[:256],
        "url": job["url"],
        "description": desc,
        "color": 0xF5B700 if job.get("best") else SOURCE_COLORS.get(job["source"], 0x5865F2),
        "footer": {"text": "Source: " + job["source"]},
        "fields": [],
    }
    for name, key in (("Company", "company"), ("Location", "location"), ("Salary", "salary")):
        if job.get(key):
            embed["fields"].append({"name": name, "value": job[key][:200], "inline": True})
    if job.get("why"):
        embed["fields"].append({"name": "Why it's a match",
                                "value": ", ".join(job["why"])[:200], "inline": False})
    if job["posted"]:
        embed["timestamp"] = job["posted"].isoformat()
    return embed


def send_jobs(webhook, jobs, extra_count):
    total = len(jobs) + extra_count
    best = sum(1 for j in jobs if j.get("best"))
    header = "**%d new job%s found**" % (total, "" if total == 1 else "s")
    if best:
        header += " · 🔥 %d best match%s" % (best, "" if best == 1 else "es")
    discord_post(webhook, {"username": "Job Alerts", "content": header})
    time.sleep(1)

    # Jobs with a pitch go one per message: the pitch is the message text, so
    # long-press → Copy Text copies just the pitch. The rest go 5 per message
    # (keeps under Discord's 6000-character limit).
    batch = []
    for job in jobs:
        if wants_pitch(job):
            discord_post(webhook, {"username": "Job Alerts", "content": build_pitch(job),
                                   "embeds": [to_embed(job)]})
            time.sleep(1)
        else:
            batch.append(job)
    for i in range(0, len(batch), 5):
        discord_post(webhook, {"username": "Job Alerts",
                               "embeds": [to_embed(j) for j in batch[i:i + 5]]})
        time.sleep(1)
    if extra_count:
        discord_post(webhook, {"username": "Job Alerts", "content":
                               "…and %d more matches this round (showing the newest %d). "
                               "Tighten ROLE_KEYWORDS in config.py if this happens a lot."
                               % (extra_count, len(jobs))})


def print_jobs(jobs, extra_count):
    for j in jobs:
        when = j["posted"].strftime("%Y-%m-%d %H:%M") if j["posted"] else "?"
        print("\n%s[%s] %s  (%s)" % ("🔥 " if j.get("best") else "", j["source"], j["title"], when))
        if j["company"]:
            print("   Company: " + j["company"])
        if j.get("why"):
            print("   Why: " + ", ".join(j["why"]))
        if j["social"]:
            print("   " + j["text"][:200].replace("\n", " "))
        print("   " + (j["url"] or ""))
        if wants_pitch(j) and "--show-pitch" in sys.argv:
            print("   --- pitch ---\n   " + build_pitch(j).replace("\n", "\n   "))
    if extra_count:
        print("\n…and %d more" % extra_count)


# ----------------------------------------------------------------- state

def load_state():
    if not os.path.exists(STATE_FILE):
        return None
    with open(STATE_FILE) as f:
        return json.load(f)


def save_state(state):
    cutoff = NOW - FORGET_AFTER
    state["seen"] = {k: v for k, v in state["seen"].items()
                     if (parse_date(v) or NOW) > cutoff}
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=1, sort_keys=True)
        f.write("\n")


# ----------------------------------------------------------------- main

def main():
    args = set(sys.argv[1:])
    dry_run = "--dry-run" in args
    webhook = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()

    if "--test" in args:
        if not webhook:
            sys.exit("Set DISCORD_WEBHOOK_URL first.")
        discord_post(webhook, {"username": "Job Alerts",
                               "content": "✅ Test message: your job alert bot can post here."})
        print("Test message sent.")
        return

    if not webhook and not dry_run:
        if os.environ.get("GITHUB_ACTIONS"):
            sys.exit("DISCORD_WEBHOOK_URL secret is missing in GitHub. See README step 3.")
        print("No DISCORD_WEBHOOK_URL set, so running as --dry-run.\n")
        dry_run = True

    state = load_state()
    first_run = state is None
    if first_run:
        state = {"seen": {}, "last_fetch": {}}

    found, failures, enabled = [], [], 0
    for name, fetch in SOURCES.items():
        if not config.SOURCES.get(name, False):
            continue
        enabled += 1
        try:
            items = fetch(state)
            found.extend(items)
            print("%-15s %4d items checked" % (name, len(items)))
        except Exception as e:  # one broken source must not stop the others
            failures.append(name)
            print("%-15s FAILED: %s" % (name, e))

    new_jobs, run_keys = [], set()
    for job in found:
        if not is_match(job):
            continue
        mark_niche(job)
        if getattr(config, "ONLY_NICHE_MATCHES", False) and not job["best"]:
            continue
        keys = dedupe_keys(job)
        if any(k in state["seen"] or k in run_keys for k in keys):
            continue
        run_keys.update(keys)
        new_jobs.append(job)

    oldest = datetime(1970, 1, 1, tzinfo=timezone.utc)
    # 🔥 best matches first, newest first within each group
    new_jobs.sort(key=lambda j: (j["best"], j["posted"] or oldest), reverse=True)
    limit = config.FIRST_RUN_MAX if first_run else config.MAX_ALERTS_PER_RUN
    to_send, extra = new_jobs[:limit], max(0, len(new_jobs) - limit)
    if first_run:
        extra = 0  # first run: don't announce the backlog

    print("\n%d new matching job%s." % (len(new_jobs), "" if len(new_jobs) == 1 else "s"))

    if dry_run:
        print_jobs(to_send, extra)
        print("\n(dry run: nothing sent, nothing saved)")
    else:
        if first_run:
            discord_post(webhook, {"username": "Job Alerts", "content":
                                   "👋 Job alerts are live. Here are the latest matches; "
                                   "from now on you'll only get brand-new ones."})
        if to_send:
            send_jobs(webhook, to_send, extra)
        stamp = NOW.isoformat()
        for k in run_keys:
            state["seen"][k] = stamp
        save_state(state)
        print("Sent %d alert%s to Discord." % (len(to_send), "" if len(to_send) == 1 else "s"))

    if enabled and len(failures) == enabled:
        sys.exit("Every source failed; check your internet connection.")


if __name__ == "__main__":
    main()
