"""Copy every vouch from the Discord vouch channel into _src/vouches.json.

Uses the same bot and DISCORD_BOT_TOKEN as sync_stock.py; the bot needs View Channel and
Read Message History in the vouch channel (config.json: vouch_channel_id).

Each vouch keeps the buyer's display name, the month it was posted and the text as written
(mentions become @names, custom emoji and links are dropped, and the '+vouch @Screxou' opener is
trimmed). Giveaway wins are left out, since they aren't purchases. Messages that aren't vouches are skipped:
empty or picture-only messages, very short ones, and bot/system messages without text.
To hide one vouch, put its "id" from vouches.json in config.json "vouch_hide".

    python sync_vouches.py            # fetch from Discord and update _src/vouches.json
    python sync_vouches.py --file x   # use a saved API response instead (for testing)

Leaves vouches.json untouched if Discord can't be reached or nothing is found.
"""

import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_src" / "vouches.json"
CONFIG = json.loads((ROOT / "_src" / "config.json").read_text(encoding="utf-8"))
MIN_LETTERS = 4
OWNER = CONFIG.get("owner", "Screxou")
# Giveaway wins aren't purchases, so they're left out.
SKIP = re.compile(r"\b(giveaway|gw)\b", re.I)
# "+vouch", "+ Vouch,", "vouch.", "+rep", "re-vouch", typos like "+voch" at the start of a message.
LEADING = re.compile(r"^\s*(?:\+\s*|re-)?(?:vouch|voch|vouce|vouches|rep)\b[\s,.!:;-]*|^\s*@" + re.escape(OWNER) + r"\b[\s,.!:;-]*|^\s*\+\s*", re.I)


def get(url, token):
    req = urllib.request.Request(url, headers={"Authorization": f"Bot {token}", "User-Agent": "DiscordBot (https://iguanaalts.com, 1.0)"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            if err.code == 429:
                time.sleep(float(json.loads(err.read() or b"{}").get("retry_after", 2)) + 0.5)
                continue
            hint = {401: "the bot token is wrong", 403: "the bot can't see the vouch channel (needs View Channel + Read Message History)", 404: "the channel ID is wrong"}.get(err.code, "")
            sys.exit(f"Discord API error {err.code}{': ' + hint if hint else ''}")
    sys.exit("Discord kept rate-limiting the requests.")


def fetch_all(channel_id, token):
    messages, before = [], None
    while True:
        url = f"https://discord.com/api/v10/channels/{channel_id}/messages?limit=100" + (f"&before={before}" if before else "")
        page = get(url, token)
        messages += page
        if len(page) < 100:
            return messages
        before = page[-1]["id"]


def display_name(user):
    return (user.get("global_name") or user.get("username") or "").strip()


def public_name(raw):
    """Fancy Unicode letters become plain ones; symbol-only names and deleted users become 'Discord buyer'."""
    name = unicodedata.normalize("NFKC", raw or "").strip()
    if not any(ch.isalnum() for ch in name) or name.lower() == "deleted user":
        return "Discord buyer"
    return name[:32]


def display_text(text):
    """Drop the '+vouch @Screxou' opener so the card starts with what the buyer said."""
    rest, prev = text, None
    while rest != prev:
        prev, rest = rest, LEADING.sub("", rest, count=1)
    rest = rest.strip()
    if len(re.findall(r"[A-Za-z]", rest)) < 2:
        return "+vouch"
    return rest[0].upper() + rest[1:]


def clean_text(msg):
    text = msg.get("content") or ""
    names = {u["id"]: display_name(u) for u in msg.get("mentions") or []}
    text = re.sub(r"<@!?(\d+)>", lambda m: "@" + names.get(m.group(1), "user"), text)
    text = re.sub(r"<@&\d+>|<#\d+>", "", text)                 # role and channel mentions
    text = re.sub(r"<a?:\w+:\d+>", "", text)                   # custom emoji
    text = re.sub(r"https?://\S+", "", text)                   # links
    text = re.sub(r"[*_~`|>]{1,3}", "", text)                  # markdown
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\s*\n\s*", "\n", text).strip()
    return text


def parse(messages):
    shapes = Counter()
    vouches = []
    for msg in reversed(messages):  # oldest first
        author = msg.get("author") or {}
        shapes[("bot" if author.get("bot") else "user") + (" +text" if msg.get("content") else "") + (" +embed" if msg.get("embeds") else "") + (" +file" if msg.get("attachments") else "")] += 1
        if msg.get("type") not in (0, 19):
            continue
        text = clean_text(msg)
        if author.get("bot") or len(re.findall(r"[A-Za-z]", text)) < MIN_LETTERS:
            continue
        if SKIP.search(text):
            continue
        when = datetime.fromisoformat(msg["timestamp"].replace("Z", "+00:00"))
        vouches.append({"id": msg["id"], "name": public_name(display_name(author)), "date": when.strftime("%b %Y"), "text": display_text(text)})
    print("Message shapes:", dict(shapes))
    return vouches


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--file":
        messages = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    else:
        token = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
        if not token:
            sys.exit("Set the DISCORD_BOT_TOKEN environment variable first.")
        messages = fetch_all(CONFIG["vouch_channel_id"], token)

    vouches = parse(messages)
    if not vouches:
        sys.exit(f"No vouches found in {len(messages)} messages. Is the Message Content intent on? vouches.json left unchanged.")
    OUT.write_text(json.dumps({"_note": "Written by sync_vouches.py every hour; edits here are overwritten. Hide one with config.json vouch_hide.", "vouches": vouches}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Synced {len(vouches)} vouches from {len(messages)} messages.")


if __name__ == "__main__":
    main()
