# =====================================================================
#  JOB ALERT SETTINGS — edit this file to change what you get alerted on
# =====================================================================
#  Rules: keep the quotes and commas. Lines starting with # are notes.
#  Matching ignores upper/lower case. A plural "s" is matched too
#  ("video editor" also catches "video editors").


# ---------------------------------------------------------------------
# 1. JOB TITLES / SKILLS YOU WANT
#    A job is a match if it mentions ANY of these.
# ---------------------------------------------------------------------
ROLE_KEYWORDS = [
    "video editor",
    "video editing",
    "short-form editor",
    "short form editor",
    "reels editor",
    "tiktok editor",
    "youtube editor",
    "motion designer",
    "motion graphics",
    "motion graphic designer",
    "animator",
    "2d animation",
    "3d animation",
    "videographer",
    "video producer",
    "content creator",
    "ugc creator",
    "ugc video",
    "colorist",
    "vfx artist",
    "post-production",
    "post production",
    "after effects",
    "premiere pro",
    "davinci resolve",
    "thumbnail designer",
]


# ---------------------------------------------------------------------
# 2. WORDS THAT MEAN "SOMEONE IS HIRING"
#    Only used for social media posts (Bluesky, Mastodon), because
#    people there also post about themselves. A post needs a job title
#    from list 1 AND one of these.
# ---------------------------------------------------------------------
HIRING_PHRASES = [
    "hiring",
    "we're hiring",
    "now hiring",
    "looking for",
    "seeking",
    "need a",
    "need an",
    "needed",
    "wanted",
    "job opening",
    "open role",
    "open position",
    "recruiting",
    "freelance gig",
    "paid gig",
    "apply",
    "join our team",
    "join the team",
]


# ---------------------------------------------------------------------
# 3. SKIP ANYTHING CONTAINING THESE
#    Mostly people advertising themselves, not jobs.
# ---------------------------------------------------------------------
EXCLUDE_PHRASES = [
    "for hire",
    "[for hire]",
    "hire me",
    "open to work",
    "#opentowork",
    "looking for work",
    "looking for a job",
    "looking for clients",
    "looking for new clients",
    "looking for opportunities",
    "available for work",
    "available for freelance",
    "commissions open",
    "my services",
    "i'm a video editor",
    "i am a video editor",
    "check out my portfolio",
    "don't need",
    "dont need",
    "do not need",
    "without hiring",
    "unpaid",
    "dm my friend",
    "can't recommend",
    "highly recommend",
]


# ---------------------------------------------------------------------
# 4. HOW OLD A POST CAN BE (in hours) and still be sent to you
# ---------------------------------------------------------------------
MAX_AGE_HOURS = 72


# ---------------------------------------------------------------------
# 5. LIMITS, so Discord doesn't get flooded
# ---------------------------------------------------------------------
MAX_ALERTS_PER_RUN = 15   # extra matches are rolled into one "and N more" note
FIRST_RUN_MAX = 5         # on the very first run, only send the 5 newest


# ---------------------------------------------------------------------
# 6. SOCIAL MEDIA SEARCHES
# ---------------------------------------------------------------------
# Bluesky (an X-like network that allows free searching). Each line is
# a search, just like typing into the Bluesky search box.
BLUESKY_SEARCHES = [
    "hiring video editor",
    "looking for a video editor",
    "need a video editor",
    "hiring motion designer",
    "hiring animator",
    "hiring videographer",
    "UGC creator wanted",
    "hiring content creator",
]

# Mastodon hashtags to watch (without the #).
MASTODON_INSTANCE = "mastodon.social"
MASTODON_HASHTAGS = [
    "hiring",
    "getfedihired",
    "fedihired",
    "videoeditor",
    "filmjobs",
]


# ---------------------------------------------------------------------
# 7. JOB BOARD SEARCHES (Himalayas runs one search per line)
# ---------------------------------------------------------------------
HIMALAYAS_SEARCHES = [
    "video editor",
    "motion designer",
    "animator",
    "videographer",
    "content creator",
]

# We Work Remotely category feeds.
WEWORKREMOTELY_FEEDS = [
    "https://weworkremotely.com/categories/remote-design-jobs.rss",
    "https://weworkremotely.com/remote-jobs.rss",
]


# ---------------------------------------------------------------------
# 8. TURN SOURCES ON (True) OR OFF (False)
# ---------------------------------------------------------------------
SOURCES = {
    "bluesky": True,
    "mastodon": True,
    "himalayas": True,
    "remoteok": True,
    "weworkremotely": True,
    "jobicy": True,
    "remotive": True,   # checked at most every 6 hours, as Remotive asks
}
