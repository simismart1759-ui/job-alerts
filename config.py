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
    # --- AI video / AI UGC ---
    "ai video",
    "ai ugc",
    "ai content creator",
    "ai creative",
    "ai artist",
    "ai filmmaker",
    "ai animator",
    "generative ai artist",
    # --- DTC / performance ads ---
    "ugc editor",
    "ugc ads",
    "ad editor",
    "ads editor",
    "video ads",
    "ad creative",
    "performance creative",
    "creative producer",
    "paid social editor",
    # --- AI workflows / automation for creative teams ---
    "ai workflow",
    "creative automation",
    "ai automation specialist",
    "ai content automation",
    # --- general video / creative ---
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
# 1b. YOUR NICHE: DTC brands, ads and AI
#     A job that matches list 1 AND mentions any of these is a 🔥 BEST
#     MATCH: it's sent first, highlighted, and comes with a pitch.
#     The bot checks the whole job description, not only the title.
# ---------------------------------------------------------------------
NICHE_KEYWORDS = [
    # DTC / ecommerce
    "dtc",
    "d2c",
    "direct to consumer",
    "direct-to-consumer",
    "ecommerce",
    "e-commerce",
    "shopify",
    "amazon brand",
    # ads / performance
    "performance creative",
    "performance marketing",
    "paid social",
    "meta ads",
    "facebook ads",
    "tiktok ads",
    "tiktok shop",
    "ad creative",
    "ad creatives",
    "ugc",
    "creative testing",
    "roas",
    # AI tools & workflows
    "ai video",
    "ai ugc",
    "ai avatar",
    "ai-generated",
    "ai generated",
    "generative ai",
    "gen ai",
    "genai",
    "ai tools",
    "ai workflow",
    "runway ml",
    "runwayml",
    "runway gen",
    "kling",
    "veo",
    "sora",
    "heygen",
    "arcads",
    "higgsfield",
    "midjourney",
    "elevenlabs",
    "comfyui",
    "n8n",
    "zapier",
]

# False = send 🔥 best matches first AND normal video/creative jobs after.
# True  = ONLY send 🔥 best matches (fewer alerts, may miss some).
ONLY_NICHE_MATCHES = False


# ---------------------------------------------------------------------
# 1c. READY-TO-SEND PITCH
#     For every 🔥 best match the bot sends this pitch as a separate
#     message, so you can long-press → Copy Text → paste it to apply.
#
#     ⚠️ Replace the [BRACKETS] with your own details first!
#
#     Fill-ins the bot replaces for you:
#       {greeting}  "Hi Glossier team" / "Hi there"
#       {role}      "a Performance Video Editor" / "a UGC editor"
#       {company}   the company name (or "your brand")
#
#     PITCH_FOR: "best" = only 🔥 matches, "all" = every alert, "off" = never
# ---------------------------------------------------------------------
PITCH_FOR = "best"

PITCH_TEMPLATE = """{greeting}! I saw you're looking for {role} and I'd love to help.

I make AI-powered video ads for DTC brands: AI UGC, performance edits for Meta and TikTok, and AI workflows that turn one concept into dozens of ad variations fast.

Recent work: [https://smartsconcept-studio.netlify.app/]

Happy to do a quick paid test for {company}. When's a good time to chat?

[simeon samrt]
[simeonsmart96@gmail.com]"""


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
    "hiring AI UGC",
    "hiring AI video editor",
    "hiring AI video",
    "DTC video editor",
    "hiring UGC editor",
    "looking for UGC editor",
    "hiring ad creative",
    "hiring performance creative",
    "video ads editor hiring",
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
    "UGC",
    "AI video",
    "performance creative",
    "ad creative",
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
