"""Post new Old School RuneScape news to a Discord channel via webhook.

Run it every few minutes (cron, Task Scheduler, GitHub Actions...).
It remembers which articles it has already posted in seen.json.

Setup:
    pip install feedparser requests
    set the WEBHOOK_URL environment variable (or paste it below)
"""

import json
import os
import pathlib
import time

import feedparser
import requests

FEED_URL = "https://secure.runescape.com/m=news/latest_news.rss?oldschool=true"
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "")  # never paste the URL here if the repo is public
SEEN_FILE = pathlib.Path(__file__).with_name("seen.json")
MAX_SEEN = 200  # how many article IDs to remember

# Embed colour per category (optional, just for looks)
COLORS = {
    "Game Updates": 0x2ECC71,
    "Community": 0x3498DB,
    "Technical": 0xE67E22,
}


def load_seen():
    if SEEN_FILE.exists():
        return json.loads(SEEN_FILE.read_text())
    return None  # first run


def save_seen(ids):
    SEEN_FILE.write_text(json.dumps(ids[-MAX_SEEN:], indent=0))


def post(entry):
    category = entry.get("tags", [{}])[0].get("term", "") if entry.get("tags") else ""
    embed = {
        "title": entry.title,
        "url": entry.link,
        "description": entry.get("summary", "")[:400],
        "color": COLORS.get(category, 0xC8A050),
        "footer": {"text": f"OSRS News · {category}" if category else "OSRS News"},
    }
    # Thumbnail image comes from the RSS <enclosure>
    for enc in entry.get("enclosures", []):
        if enc.get("href") or enc.get("url"):
            embed["image"] = {"url": enc.get("href") or enc.get("url")}
            break
    if entry.get("published_parsed"):
        embed["timestamp"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", entry.published_parsed)

    r = requests.post(
        WEBHOOK_URL,
        json={"username": "OSRS News", "embeds": [embed]},
        timeout=20,
    )
    if r.status_code == 429:  # rate limited: wait and retry once
        time.sleep(r.json().get("retry_after", 2))
        r = requests.post(WEBHOOK_URL, json={"username": "OSRS News", "embeds": [embed]}, timeout=20)
    r.raise_for_status()


def main():
    if not WEBHOOK_URL:
        raise SystemExit("Set WEBHOOK_URL first.")

    feed = feedparser.parse(FEED_URL)
    if feed.bozo and not feed.entries:
        raise SystemExit(f"Couldn't read feed: {feed.bozo_exception}")

    entries = list(reversed(feed.entries))  # oldest first
    seen = load_seen()

    if seen is None:
        # First run: don't flood the channel with the whole backlog.
        # Post only the newest article, mark the rest as seen.
        seen = [e.get("id", e.link) for e in entries]
        if entries:
            post(entries[-1])
        save_seen(seen)
        print(f"First run: remembered {len(seen)} articles, posted the latest.")
        return

    new = [e for e in entries if e.get("id", e.link) not in seen]
    for e in new:
        post(e)
        seen.append(e.get("id", e.link))
        save_seen(seen)  # save after each post so a crash never double-posts
        time.sleep(1)
    print(f"Posted {len(new)} new article(s).")


if __name__ == "__main__":
    main()
