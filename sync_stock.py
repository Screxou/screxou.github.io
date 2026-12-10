"""Copy stock from the #stock Discord channel into _src/stock.json.

Reads the embeds your stock bot posts in the channel (one embed per category, one
"name — $price" line per item) and replaces the matching lists in _src/stock.json.

Needs a Discord bot token in the DISCORD_BOT_TOKEN environment variable. The bot must be
in the server, be able to see the channel and read its history, and have the
Message Content intent turned on (without it, Discord hides embeds from bots).

    python sync_stock.py            # fetch from Discord and update _src/stock.json
    python sync_stock.py --file x   # use a saved API response instead (for testing)

Exits with an error and leaves stock.json untouched if Discord can't be reached or no
stock embeds are found, so a bad run never empties the site.
"""

import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STOCK_PATH = ROOT / "_src" / "stock.json"
CONFIG = json.loads((ROOT / "_src" / "config.json").read_text(encoding="utf-8"))

# Embed title (start of it, lowercase) -> (stock list, note added to each item).
# Order matters: the first match wins.
CATEGORIES = [
    ("3 letter", "three_char", "Letters only"),
    ("3 char", "three_char", ""),
    ("4 letter", "four_letter", ""),
    ("4 char", "four_letter", ""),
    ("clean", "clean", ""),
    ("minecon", "minecon", ""),
    ("cape", "other_capes", ""),
]

# "1y5 — $280", "Raket - $50", "Abc – $1,200"
ITEM_LINE = re.compile(r"^\s*[`*_]*([A-Za-z0-9_]{3,16})[`*_]*\s*[—–-]+\s*(\$\s?[\d,]+(?:\.\d+)?)\s*$")
# Cape names can be several words: "Purple Heart - $12"
CAPE_LINE = re.compile(r"^\s*[`*_]*([A-Za-z0-9_'’ ]{2,40}?)[`*_]*\s*[—–-]+\s*(\$\s?[\d,]+(?:\.\d+)?)\s*$")


def fetch_messages(channel_id, token):
    req = urllib.request.Request(
        f"https://discord.com/api/v10/channels/{channel_id}/messages?limit=100",
        headers={
            "Authorization": f"Bot {token}",
            "User-Agent": "DiscordBot (https://iguanaalts.com, 1.0)",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        hint = {
            401: "the bot token is wrong",
            403: "the bot can't see this channel (check it's in the server and has View Channel + Read Message History)",
            404: "the channel ID is wrong",
        }.get(err.code, "")
        sys.exit(f"Discord API error {err.code}{': ' + hint if hint else ''}")


def category_for(title):
    t = title.lower()
    for prefix, key, note in CATEGORIES:
        if t.startswith(prefix) or prefix in t.split("—")[0]:
            return key, note
    return None, None


def embed_lines(embed):
    parts = [embed.get("description") or ""]
    for field in embed.get("fields") or []:
        parts.append(field.get("name") or "")
        parts.append(field.get("value") or "")
    return "\n".join(parts).splitlines()


def parse(messages):
    found = {}
    # The API returns newest first; read oldest first so the channel's order is kept.
    for msg in reversed(messages):
        for embed in msg.get("embeds") or []:
            title = embed.get("title") or ""
            key, note = category_for(title)
            if not key:
                if title:
                    print(f"Skipping embed with unknown title: {title!r}")
                continue
            items = found.setdefault(key, [])
            for line in embed_lines(embed):
                m = (CAPE_LINE if key in ("minecon", "other_capes") else ITEM_LINE).match(line)
                if not m:
                    continue
                item = {"name": m.group(1).strip(), "price": m.group(2).replace(" ", ""), "status": "available"}
                if note:
                    item["note"] = note
                items.append(item)
    return found


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--file":
        messages = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    else:
        token = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
        if not token:
            sys.exit("Set the DISCORD_BOT_TOKEN environment variable first.")
        messages = fetch_messages(CONFIG["stock_channel_id"], token)

    found = parse(messages)
    if not any(found.values()):
        sys.exit("No stock found in the channel's embeds. Is the Message Content intent on? stock.json left unchanged.")

    # "Letters only" names first within the 3 character list, like on the site.
    if "three_char" in found:
        found["three_char"].sort(key=lambda i: 0 if i.get("note") else 1)

    stock = json.loads(STOCK_PATH.read_text(encoding="utf-8"))
    for key, items in found.items():
        stock[key] = items
    STOCK_PATH.write_text(json.dumps(stock, indent=2) + "\n", encoding="utf-8")
    print("Synced:", ", ".join(f"{k} {len(v)}" for k, v in found.items()))


if __name__ == "__main__":
    main()
