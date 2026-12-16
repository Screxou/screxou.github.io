"""Build the Iguana Alts site.

Edit _src/stock.json (names for sale), _src/faq.json or the page files in _src/pages,
then run:   python build.py
It writes plain HTML pages, sitemap.xml and robots.txt into this folder, ready for GitHub Pages.
"""

import datetime
import hashlib
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "_src"

CONFIG = json.loads((SRC / "config.json").read_text(encoding="utf-8"))
STOCK = json.loads((SRC / "stock.json").read_text(encoding="utf-8"))
FAQS = json.loads((SRC / "faq.json").read_text(encoding="utf-8"))
REVIEWS = json.loads((SRC / "reviews.json").read_text(encoding="utf-8"))["reviews"]
_vouch_file = SRC / "vouches.json"
_hidden = set(json.loads((SRC / "config.json").read_text(encoding="utf-8")).get("vouch_hide", []))
# Discord vouches, newest first (synced every hour by sync_vouches.py)
VOUCHES = [dict(v, source="discord") for v in reversed(json.loads(_vouch_file.read_text(encoding="utf-8"))["vouches"]) if v["id"] not in _hidden] if _vouch_file.exists() else []
TRUSTPILOT = [r for r in REVIEWS if r.get("source") == "trustpilot"]
CSS_VERSION = hashlib.md5((ROOT / "assets" / "css" / "site.css").read_bytes()).hexdigest()[:8]
JS_VERSION = hashlib.md5((ROOT / "assets" / "js" / "skin3d.js").read_bytes()).hexdigest()[:8]
USERNAME = re.compile(r"^[A-Za-z0-9_]{3,16}$")
TODAY = datetime.date.today()

# One entry per page. "path" is the URL path ("" = homepage). "nav" puts it in the top menu.
PAGES = [
    {
        "path": "",
        "src": "home.html",
        "nav": "Home",
        "title": "Buy Minecraft Usernames, Minecon Capes & Fresh Accounts | Iguana Alts",
        "desc": "Buy OG Minecraft usernames (3 character, 3 letter, 4 letter and clean names), Minecon cape accounts and cheap fresh Minecraft accounts. 1,300+ accounts sold.",
    },
    {
        "path": "fresh-minecraft-accounts/",
        "src": "fresh.html",
        "section": "products/",
        "parent": ("Products", "products/"),
        "crumb": "Fresh Minecraft Accounts",
        "title": "Fresh Minecraft Accounts for Sale | Cheap Java Accounts | Iguana Alts",
        "desc": "Cheap fresh Minecraft Java accounts: never played, no username set, full access. A low-cost way to get Minecraft. Order through our Discord.",
    },
    {
        "path": "3-character-minecraft-usernames/",
        "src": "three-char.html",
        "section": "products/",
        "parent": ("Products", "products/"),
        "crumb": "3 Character & 3 Letter Minecraft Usernames",
        "title": "3 Character & 3 Letter Minecraft Usernames for Sale | Iguana Alts",
        "desc": "Buy 3 character and 3 letter Minecraft usernames, the shortest names Minecraft allows. Letter-only names and names with numbers or underscores, with full access.",
    },
    {
        "path": "4-letter-minecraft-usernames/",
        "src": "four.html",
        "section": "products/",
        "parent": ("Products", "products/"),
        "crumb": "4 Letter Minecraft Usernames",
        "title": "4 Letter Minecraft Usernames for Sale (4 Character Names) | Iguana Alts",
        "desc": "Buy 4 letter and 4 character Minecraft usernames: short names at lower prices than 3 letter names, including real words. See current stock and buy on Discord.",
    },
    {
        "path": "clean-minecraft-usernames/",
        "src": "clean.html",
        "section": "products/",
        "parent": ("Products", "products/"),
        "crumb": "OG & Clean Minecraft Usernames",
        "title": "OG Minecraft Usernames for Sale | Clean & Semi-OG Names | Iguana Alts",
        "desc": "OG Minecraft usernames for sale: real-word and clean names with no numbers or underscores. See current stock and prices, and buy through our Discord.",
    },
    {
        "path": "minecon-capes/",
        "src": "minecon.html",
        "section": "products/",
        "parent": ("Products", "products/"),
        "crumb": "Minecon Capes for Sale",
        "title": "Minecon Capes for Sale | Minecon 2011 to 2016 Cape Accounts | Iguana Alts",
        "desc": "Minecraft accounts with Minecon capes for sale: 2011, 2012, 2013, 2015 and 2016. Which capes exist, how rare they are, and the cape accounts we have in stock.",
    },
    {
        "path": "minecraft-capes/",
        "src": "capes.html",
        "section": "products/",
        "parent": ("Products", "products/"),
        "crumb": "Minecraft Cape Codes",
        "title": "Minecraft Cape Codes for Sale | Redeem on Your Own Account | Iguana Alts",
        "desc": "Minecraft cape codes you redeem on your own account. See each cape on a 3D player and buy through our Discord.",
    },
    {
        "path": "how-it-works/",
        "src": "how.html",
        "crumb": "How Buying Works",
        "title": "How Buying a Minecraft Username Works | Iguana Alts",
        "desc": "How to buy a Minecraft username or Minecon cape account from Iguana Alts, step by step: payment by PayPal, crypto or Binance USDT gift cards, middlemen, the handover and securing the account.",
    },
    {
        "path": "guides/what-is-an-og-minecraft-username/",
        "src": "guide-og.html",
        "crumb": "What Is an OG Minecraft Username?",
        "parent": ("Guides", "guides/"),
        "title": "What Is an OG Minecraft Username? OG vs Semi-OG Explained",
        "desc": "What counts as an OG Minecraft username, how OG and semi-OG names differ, why 3 letter names are rare, and what makes one name worth more than another.",
    },
    {
        "path": "guides/minecon-capes-list/",
        "src": "guide-capes.html",
        "crumb": "Every Minecon Cape",
        "parent": ("Guides", "guides/"),
        "title": "Minecon Capes List: Every MINECON Cape (2011 to 2016) and How Rare Each One Is",
        "desc": "A list of every Minecon cape from 2011 to 2016: where each event was held, what the cape shows, how it was given out and why none can be earned today.",
    },
    {
        "path": "products/",
        "src": "products.html",
        "nav": "Products",
        "crumb": "Products",
        "title": "Minecraft Usernames, Capes & Accounts for Sale | Iguana Alts",
        "desc": "Everything Iguana Alts sells: 3 character, 4 letter and clean Minecraft usernames, Minecon cape accounts, cape codes and fresh Minecraft accounts.",
    },
    {
        "path": "iguana-plus/",
        "src": "plus.html",
        "nav": "Buy the sniper",
        "invite": CONFIG["plus"]["invite"],  # it has its own Discord server
        "crumb": "Iguana+",
        "title": "Iguana+ | Minecraft Name Sniper Bot on Discord",
        "desc": f"Want a Minecraft name that's taken? Iguana+ tries to grab it the moment it becomes free. ${CONFIG['plus']['queue_fee'] * CONFIG['plus']['coin_price_usd']:g} per name, and you get the full amount back on your balance if we miss it.",
    },
    {
        "path": "reviews/",
        "src": "reviews.html",
        "nav": "Reviews",
        "crumb": "Reviews",
        "title": "Iguana Alts Reviews | Every Discord Vouch & Trustpilot Review",
        "desc": "Every review of Iguana Alts: Trustpilot reviews and every vouch buyers have left in our Discord since 2024, updated automatically.",
    },
    {
        "path": "guides/",
        "src": "guides.html",
        "nav": "Guides",
        "crumb": "Guides",
        "title": "Minecraft Username & Cape Guides | Iguana Alts",
        "desc": "Guides on OG Minecraft usernames, 3 letter names and Minecon capes: what they are, why they are rare and how to buy one safely.",
    },
]

STOCK_LABELS = {
    "three_char": "3 character names",
    "four_letter": "4 letter names",
    "clean": "clean names",
    "minecon": "Minecon cape accounts",
    "other_capes": "cape codes",
}
NAME_KIND = {"three_char": "3 character name", "four_letter": "4 letter name", "clean": "Clean name"}


def esc(value):
    return html.escape(str(value), quote=True)


def url(path):
    return CONFIG["site_url"].rstrip("/") + "/" + path


def render_stock(key):
    items = [i for i in STOCK.get(key, []) if isinstance(i, dict) and i.get("name")]
    available = [i for i in items if i.get("status", "available") != "sold"]
    sold = [i for i in items if i.get("status") == "sold"]
    show_cape = key in ("minecon", "other_capes")
    label = STOCK_LABELS[key]

    out = ['<div class="stock">']
    if available:
        hint = " &middot; click a name to see it on a 3D player" if not show_cape and any(USERNAME.match(i["name"]) for i in available) else ""
        if key == "other_capes":
            hint = " &middot; click a cape to see it on a 3D player"
        out.append(f'<p class="stock-meta">{len(available)} available &middot; updated {TODAY.strftime("%d %B %Y")}{hint}</p>')
    else:
        out.append(
            '<div class="stock-empty">'
            "<p><strong>Nothing listed right now.</strong> Check the Discord for new stock.</p>"
            f'<a class="btn" href="{esc(CONFIG["discord_invite"])}" rel="noopener">See stock on Discord</a>'
            "</div>"
        )

    rows = available + sold
    if rows and key == "other_capes":
        out.append(render_cape_cards(rows))
    elif rows and not show_cape:
        out.append(render_name_cards(key, rows))
    elif rows:
        show_note = any(i.get("note") for i in rows)
        head = "<th>Name</th>" + ("<th>Cape</th>" if show_cape else "") + ("<th>Notes</th>" if show_note else "") + "<th>Price</th><th></th>"
        out.append(f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>')
        for item in rows:
            is_sold = item.get("status") == "sold"
            cells = f'<td class="name">{esc(item["name"])}</td>'
            if show_cape:
                cells += f'<td>{esc(item.get("cape", ""))}</td>'
            if show_note:
                cells += f'<td class="muted">{esc(item.get("note", ""))}</td>'
            cells += f'<td class="price">{esc(item.get("price", "Offer"))}</td>'
            if is_sold:
                cells += '<td><span class="tag sold">Sold</span></td>'
            else:
                preview = ""
                if USERNAME.match(item["name"]):
                    preview = (f'<button type="button" class="btn btn-ghost btn-sm" data-preview="{esc(item["name"])}" '
                               f'data-buy="{esc(CONFIG["discord_invite"])}">Preview</button> ')
                cells += f'<td class="actions">{preview}<a class="btn btn-sm" href="{esc(CONFIG["discord_invite"])}" rel="noopener">Buy</a></td>'
            out.append(f'<tr class="{"is-sold" if is_sold else ""}">{cells}</tr>')
        out.append("</tbody></table></div>")
    out.append("</div>")
    return "\n".join(out)


def render_name_cards(key, rows):
    """Username stock as a grid of cards. Each name is drawn as a nametag; clicking one opens the 3D preview.
    Without JavaScript the card links straight to the Discord."""
    invite = esc(CONFIG["discord_invite"])
    kind = NAME_KIND.get(key, "Username")
    out = ['<ul class="name-grid">']
    for item in rows:
        name, price, note = str(item["name"]), str(item.get("price", "Offer")), str(item.get("note", ""))
        tag = f'<span class="ncard-art"><span class="nametag" data-pixel-text="3">{esc(name)}</span></span>'
        note_html = f'<span class="ncard-note">{esc(note)}</span>' if note else ""
        if item.get("status") == "sold":
            out.append(f'<li><div class="ncard is-sold">{tag}<span class="ncard-foot">'
                       f'<span class="ncard-price">{esc(price)}</span><span class="tag sold">Sold</span></span>{note_html}</div></li>')
            continue
        attrs = f'href="{invite}" rel="noopener" data-buy="{invite}" data-price="{esc(price)}" data-kind="{esc(kind)}"'
        if note:
            attrs += f' data-note="{esc(note)}"'
        if USERNAME.match(name):
            attrs += f' data-preview="{esc(name)}"'
        out.append(f'<li><a class="ncard" {attrs}>{tag}<span class="ncard-foot">'
                   f'<span class="ncard-price">{esc(price)}</span><span class="ncard-cta">View &rarr;</span></span>{note_html}</a></li>')
    out.append("</ul>")
    return "\n".join(out)


def cape_slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def render_cape_cards(rows):
    """Cape codes as a grid of cards with each cape's picture. Clicking one shows it on the 3D player.
    Pictures come from _src/capes/<slug>-texture.png (see _src/tools/make_capes.py)."""
    invite = esc(CONFIG["discord_invite"])
    out = ['<ul class="name-grid cape-grid">']
    for item in rows:
        cape = str(item.get("cape") or item["name"])
        slug, price = cape_slug(cape), str(item.get("price", "Offer"))
        has_art = (ROOT / "assets" / "images" / "capes" / f"{slug}-texture.png").exists()
        art = (f'<img class="pcard-cape" src="/assets/images/capes/{slug}.png" alt="{esc(cape)} cape" width="60" height="96" loading="lazy">'
               if has_art else '<span class="ncard-nocape">?</span>')
        inner = (f'<span class="ncard-art ncard-art-cape">{art}</span><span class="ncard-title">{esc(cape)}</span>'
                 f'<span class="ncard-foot"><span class="ncard-price">{esc(price)}</span>')
        if item.get("status") == "sold":
            out.append(f'<li><div class="ncard is-sold">{inner}<span class="tag sold">Sold</span></span></div></li>')
            continue
        attrs = f'href="{invite}" rel="noopener" data-buy="{invite}" data-price="{esc(price)}" data-cape-name="{esc(cape)}"'
        if has_art:
            attrs += f' data-cape="/assets/images/capes/{slug}-texture.png"'
        out.append(f'<li><a class="ncard" {attrs}>{inner}<span class="ncard-cta">{"View" if has_art else "Buy"} &rarr;</span></span></a></li>')
    out.append("</ul>")
    return "\n".join(out)


def render_faq(key):
    items = FAQS[key]
    parts = ['<div class="faq">']
    for q, a in items:
        parts.append(f"<details><summary>{esc(q)}</summary><p>{a}</p></details>")
    parts.append("</div>")
    return "\n".join(parts)


def star_tiles(n, size=""):
    n = int(n)
    tiles = "".join(f'<span class="tp-star{"" if i < n else " off"}">&#9733;</span>' for i in range(5))
    return f'<span class="tp-stars{size}" aria-label="{n} out of 5 stars" role="img">{tiles}</span>'


def featured_vouches(n=20):
    """The newest vouches with a sentence or so of text, for the homepage rows and product pages."""
    return [v for v in VOUCHES if len(v["text"]) >= 30][:n]


def ordered_reviews():
    """Trustpilot reviews and featured Discord vouches, mixed one by one, Trustpilot first."""
    return mix(TRUSTPILOT, featured_vouches())


def mix(a, b):
    out = []
    for i in range(max(len(a), len(b))):
        out += ([a[i]] if i < len(a) else []) + ([b[i]] if i < len(b) else [])
    return out


def review_card(r, hidden=False):
    is_tp = r.get("source") == "trustpilot"
    top = star_tiles(r.get("stars", 5)) if is_tp else '<span class="review-src">Discord vouch</span>'
    title = f'<strong class="review-title">{esc(r["title"])}</strong>' if r.get("title") else ""
    name = esc(r.get("name") or ("Trustpilot reviewer" if is_tp else "Buyer"))
    tab = ' tabindex="-1"' if hidden else ""
    where = f'<a href="{esc(r.get("url") or CONFIG["trustpilot"])}" rel="noopener"{tab}>Trustpilot</a>' if is_tp else "Discord"
    date = f' &middot; {esc(r["date"])}' if r.get("date") else ""
    aria = ' aria-hidden="true"' if hidden else ""
    return (f'<figure class="review{" review-tp" if is_tp else ""}"{aria}>{top}{title}'
            f'<blockquote>{esc(r["text"])}</blockquote>'
            f'<figcaption><strong>{name}</strong> <span class="muted">&middot; {where}{date}</span></figcaption></figure>')


def render_reviews(limit=None):
    if limit:
        return '<div class="reviews">' + "".join(review_card(r) for r in ordered_reviews()[:limit]) + "</div>"
    tp, dc = TRUSTPILOT, featured_vouches()
    rows = [mix(tp[0::2], dc[0::2]), mix(tp[1::2], dc[1::2])]
    out = ['<div class="review-rows">']
    for i, row in enumerate(rows):
        cards = "".join(review_card(r) for r in row)
        copy = "".join(review_card(r, hidden=True) for r in row)
        out.append(f'<div class="rv-row{" rv-reverse" if i else ""}"><div class="rv-track" style="--n:{len(row)}">{cards}{copy}</div></div>')
    out.append("</div>")
    return "".join(out)


def render_all_reviews():
    """Every Trustpilot review, then every Discord vouch, newest first."""
    return '<div class="reviews reviews-all">' + "".join(review_card(r) for r in TRUSTPILOT + VOUCHES) + "</div>"


def tp_badge():
    """Trustpilot's word for the score, five star tiles filled to match it, then the number, like Trustpilot's own badge."""
    score = float(CONFIG["trustpilot_score"])
    word = next(w for least, w in ((4.3, "Excellent"), (3.8, "Great"), (2.8, "Average"), (1.8, "Poor"), (0, "Bad")) if score >= least)
    tiles = "".join(f'<span class="tp-star" style="--fill:{min(max(score - i, 0), 1):.0%}">&#9733;</span>' for i in range(5))
    return (f'<strong class="tp-badge" role="img" aria-label="{word}, {score} out of 5 on Trustpilot">{word} '
            f'<span class="tp-stars">{tiles}</span> <span class="tp-num">{score}</span></strong>')


def tp_summary():
    tp = TRUSTPILOT
    if not tp:
        return ""
    n = len(tp)
    avg = sum(int(r.get("stars", 5)) for r in tp) / n
    words = f"{n} five-star review{'s' if n != 1 else ''}" if avg == 5 else f"Rated {avg:.1f}/5 from {n} review{'s' if n != 1 else ''}"
    return (f'<a class="tp-summary" href="{esc(CONFIG["trustpilot"])}" rel="noopener">{star_tiles(round(avg), " tp-stars-lg")}'
            f'<span><strong>{words}</strong> on <span class="tp-word">&#9733; Trustpilot</span>'
            f'{f" &middot; <strong>{len(VOUCHES)} vouches</strong> on Discord" if VOUCHES else ""}</span></a>')


def faq_schema(keys):
    entities = []
    for key in keys:
        for q, a in FAQS[key]:
            entities.append({
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub(r"<[^>]+>", "", fill_simple(a)))},
            })
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": entities}


def snipe_cards():
    """Stack of claim cards from snipes.json. Four show at once and skin3d.js moves the front one to the back every few
    seconds; hovering, tapping or focusing a card pops it up (CSS). Colours follow the Discord cards: red over 500 searches."""
    cards = []
    for i, s in enumerate(json.loads((SRC / "snipes.json").read_text(encoding="utf-8"))):
        color = "#ff5a5a" if s["searches"] > 500 else "#b46eff"
        far = i >= 4
        cards.append(f'''            <li class="snipe-slot{' front' if i == 0 else ''}{' far' if far else ''}" tabindex="{-1 if far else 0}" style="--i:{i};--tint:{color}">
              <div class="snipe">
                <p class="snipe-top"><img src="/assets/images/logo-white.png" alt="" width="22" height="22">{esc(s["date"])}</p>
                <img class="snipe-skin" src="/assets/images/mc/snipes/{esc(s["skin"])}" alt="" width="124" height="145">
                <p class="snipe-name" data-pixel-text="{5 if len(s["name"]) < 8 else 4}" data-pixel-color="{color}">{esc(s["name"])}</p>
                <p class="snipe-note"><b>{s["searches"]}</b> searches<br>Claimed by <b>screxou</b></p>
              </div>
            </li>''')
    return "\n".join(cards)


def fresh_price():
    """Fresh account price from config.json "fresh", with the old price crossed out when there is one."""
    c = CONFIG["fresh"]
    old = f'<s><span class="sr-only">Was </span>{esc(c["old_price"])}</s> <span class="sr-only">now </span>' if c.get("old_price") else ""
    return f'<span class="deal">{old}<strong>{esc(c["price"])}</strong></span>'


def plus_tokens():
    """Iguana+ prices and invite, from config.json "plus". The bot charges in coins; the page shows US dollars."""
    c = CONFIG["plus"]
    usd = lambda coins: f"${coins * c['coin_price_usd']:,.2f}".removesuffix(".00")
    return {
        "{{plus_invite}}": esc(c["invite"]),
        "{{plus_fee}}": usd(c["queue_fee"]),
        "{{plus_snipes}}": snipe_cards(),
        "{{plus_paypal}}": str(c["paypal_fee_pct"]),
        "{{plus_close}}": str(c["bid_close_min"]),
    }


def fill_simple(text):
    simple = {
        "{{discord}}": esc(CONFIG["discord_invite"]),
        "{{sold}}": esc(CONFIG["accounts_sold"]),
        "{{handled}}": esc(CONFIG["usd_handled"]),
        "{{owner}}": esc(CONFIG["owner"]),
        "{{payments}}": esc(CONFIG["payment_methods"]),
        "{{since}}": esc(CONFIG["selling_since"]),
        "{{trustpilot}}": esc(CONFIG["trustpilot"]),
        "{{tp_summary}}": tp_summary(),
        "{{all_reviews}}": render_all_reviews(),
        "{{review_total}}": f"{len(TRUSTPILOT) + len(VOUCHES):,}",
        "{{vouch_count}}": f"{len(VOUCHES):,}",
        "{{tp_count}}": str(len(TRUSTPILOT)),
        "{{tp_badge}}": tp_badge(),
        "{{fresh_price}}": fresh_price(),
        **plus_tokens(),
    }
    for token, value in simple.items():
        text = text.replace(token, value)
    return text


def available_items(key):
    return [i for i in STOCK.get(key, []) if isinstance(i, dict) and i.get("name") and i.get("status", "available") != "sold"]


def stock_summary(key):
    """'From $25 · 90 in stock' for a homepage card, or a nudge to ask when nothing is listed."""
    items = available_items(key)
    prices = []
    for i in items:
        digits = re.sub(r"[^\d.]", "", str(i.get("price", "")))
        if digits:
            prices.append((float(digits), str(i["price"]).strip()))
    if not items:
        return "Ask in Discord"
    parts = ["From " + esc(min(prices)[1])] if prices else []
    parts.append(f"{len(items)} in stock")
    return " &middot; ".join(parts)


def sample_name(key, fallback, prefer=None):
    """A name to show on a homepage card: `prefer` while it's in stock, else the first listed name."""
    names = [str(i["name"]) for i in available_items(key) if USERNAME.match(str(i["name"]))]
    for n in names:
        if prefer and n.lower() == prefer.lower():
            return esc(n)
    return esc(names[0] if names else fallback)


def fill_tokens(body):
    body = re.sub(r"\{\{summary:(\w+)\}\}", lambda m: stock_summary(m.group(1)), body)
    body = re.sub(r"\{\{sample:(\w+):(\w+)(?::(\w+))?\}\}", lambda m: sample_name(m.group(1), m.group(2), m.group(3)), body)
    body = re.sub(r"\{\{stock:(\w+)\}\}", lambda m: render_stock(m.group(1)), body)
    body = re.sub(r"\{\{faq:(\w+)\}\}", lambda m: render_faq(m.group(1)), body)
    body = re.sub(r"\{\{reviews(?::(\d+))?\}\}", lambda m: render_reviews(int(m.group(1)) if m.group(1) else None), body)
    return fill_simple(body)


def nav_html(current):
    links = []
    for page in PAGES:
        if "nav" not in page:
            continue
        here = next((p for p in PAGES if p["path"] == current), {})
        active = page["path"] == current or here.get("section") == page["path"] or (page["path"] == "guides/" and current.startswith("guides/"))
        attr = ' aria-current="page"' if active else ""
        links.append(f'<a href="/{page["path"]}"{attr}>{esc(page["nav"])}</a>')
    return "\n        ".join(links)


def breadcrumb(page):
    if not page["path"]:
        return "", None
    trail = [("Home", "")]
    if page.get("parent"):
        trail.append(page["parent"])
    trail.append((page["crumb"], page["path"]))
    links = []
    for i, (name, path) in enumerate(trail):
        if i == len(trail) - 1:
            links.append(f'<span aria-current="page">{esc(name)}</span>')
        else:
            links.append(f'<a href="/{path}">{esc(name)}</a>')
    crumbs = '<nav class="crumbs" aria-label="Breadcrumb">' + " <span>/</span> ".join(links) + "</nav>"
    schema = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url(path)}
            for i, (name, path) in enumerate(trail)
        ],
    }
    return crumbs, schema


def footer_html():
    cols = []
    for page in PAGES:
        if page["path"]:
            cols.append(f'<a href="/{page["path"]}">{esc(page.get("crumb", page.get("nav")))}</a>')
    return f"""
  <footer class="site-footer">
    <div class="container footer-grid">
      <div>
        <a class="brand" href="/"><img src="{esc(CONFIG['logo_header'])}" alt="" width="28" height="28"> {esc(CONFIG['site_name'])}</a>
        <p class="muted">Minecraft usernames, Minecon cape accounts, cape codes and fresh Minecraft accounts. Selling since {esc(CONFIG['selling_since'])}, with {esc(CONFIG['accounts_sold'])} accounts sold and {esc(CONFIG['usd_handled'])} USD handled.</p>
        <p class="muted">Every order goes through our Discord server. <a href="{esc(CONFIG['discord_invite'])}" rel="noopener">Join here</a>.</p>
        <p class="muted small">Iguana Alts is not affiliated with, endorsed by or connected to Mojang Studios or Microsoft. Minecraft is a trademark of Mojang Studios.</p>
      </div>
      <div class="footer-links">
        <strong>Pages</strong>
        {''.join(cols)}
      </div>
      <div class="footer-links">
        <strong>Contact</strong>
        <a href="{esc(CONFIG['discord_invite'])}" rel="noopener">Discord server</a>
        <a href="{esc(CONFIG['discord_profile'])}" rel="noopener">Discord: {esc(CONFIG['owner'])}</a>
        <a href="{esc(CONFIG['trustpilot'])}" rel="noopener">Trustpilot reviews</a>
      </div>
    </div>
    <div class="container small muted copyright">&copy; {TODAY.year} {esc(CONFIG['site_name'])}. All rights reserved.</div>
  </footer>"""


def layout(page, body, schemas):
    canonical = url(page["path"])
    ld = "\n".join(
        f'  <script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas
    )
    adsense = ""
    if CONFIG.get("adsense_client"):
        adsense = (
            '  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client='
            f'{esc(CONFIG["adsense_client"])}" crossorigin="anonymous"></script>\n'
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(page['title'])}</title>
  <meta name="description" content="{esc(page['desc'])}">
  <link rel="canonical" href="{canonical}">
  <meta name="robots" content="index, follow">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{esc(CONFIG['site_name'])}">
  <meta property="og:title" content="{esc(page['title'])}">
  <meta property="og:description" content="{esc(page['desc'])}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{url('assets/images/og-banner.png')}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Iguana Alts: Minecraft usernames, Minecon capes, cape codes and fresh accounts">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#0d1310">
  <link rel="icon" type="image/png" sizes="48x48" href="/assets/images/favicon-48.png">
  <link rel="icon" type="image/svg+xml" href="/assets/images/favicon.svg">
  <link rel="apple-touch-icon" href="/assets/images/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;700;800&family=Pixelify+Sans:wght@500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/css/site.css?v={CSS_VERSION}">
  <script src="/assets/js/skin3d.js?v={JS_VERSION}" defer></script>
{adsense}{ld}
</head>
<body>
  <header class="site-header">
    <div class="container header-row">
      <a class="brand" href="/"><img src="{esc(CONFIG['logo_header'])}" alt="" width="32" height="32"> {esc(CONFIG['site_name'])}</a>
      <nav class="main-nav" aria-label="Main">
        {nav_html(page['path'])}
      </nav>
      <a class="btn btn-sm header-cta" href="{esc(page.get('invite') or CONFIG['discord_invite'])}" rel="noopener">Join Discord</a>
    </div>
  </header>
  <main>
{body}
  </main>
{footer_html()}
</body>
</html>
"""


def build_page(page):
    raw = (SRC / "pages" / page["src"]).read_text(encoding="utf-8")
    raw = raw.replace("{{product_cards}}", (SRC / "partials" / "product-cards.html").read_text(encoding="utf-8").rstrip())
    body = fill_tokens(raw)
    crumbs, crumb_schema = breadcrumb(page)
    if crumbs:
        body = body.replace("{{breadcrumb}}", crumbs)
    else:
        body = body.replace("{{breadcrumb}}", "")

    schemas = []
    if not page["path"]:
        schemas.append({
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": CONFIG["site_name"],
            "url": url(""),
            "logo": url(CONFIG["logo_icon"].lstrip("/")),
            "foundingDate": CONFIG["selling_since"],
            "sameAs": [CONFIG["discord_invite"], CONFIG["trustpilot"]],
        })
        schemas.append({"@context": "https://schema.org", "@type": "WebSite", "name": CONFIG["site_name"], "url": url("")})
    if crumb_schema:
        schemas.append(crumb_schema)
    faq_keys = re.findall(r"\{\{faq:(\w+)\}\}", raw)
    if faq_keys:
        schemas.append(faq_schema(faq_keys))

    out_dir = ROOT / page["path"]
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(layout(page, body, schemas), encoding="utf-8")
    return page["path"]


def build_404():
    page = {"path": "404.html", "title": "Page not found | Iguana Alts", "desc": "This page does not exist.", "crumb": "Not found"}
    body = f"""    <section class="hero hero-small"><div class="container">
      <h1>Page not found</h1>
      <p class="lead">That page doesn't exist. Try one of these instead:</p>
      <p class="btn-row"><a class="btn" href="/3-character-minecraft-usernames/">3 character names</a>
      <a class="btn btn-ghost" href="/minecon-capes/">Minecon capes</a>
      <a class="btn btn-ghost" href="/fresh-minecraft-accounts/">Fresh accounts</a></p>
    </div></section>"""
    html_out = layout(page, body, []).replace('<meta name="robots" content="index, follow">', '<meta name="robots" content="noindex">')
    (ROOT / "404.html").write_text(html_out, encoding="utf-8")


def build_sitemap(paths):
    entries = []
    for path in paths:
        priority = "1.0" if path == "" else ("0.6" if path.startswith("guides/") else "0.9")
        entries.append(
            f"  <url><loc>{url(path)}</loc><lastmod>{TODAY.isoformat()}</lastmod><priority>{priority}</priority></url>"
        )
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += "\n".join(entries) + "\n</urlset>\n"
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {url('sitemap.xml')}\n", encoding="utf-8")


# Old address -> new address, so links people already have keep working.
REDIRECTS = {"iguana-lite/": "iguana-plus/"}


def build_redirects():
    for old, new in REDIRECTS.items():
        out = ROOT / old
        out.mkdir(parents=True, exist_ok=True)
        (out / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>This page has moved | {esc(CONFIG['site_name'])}</title>
  <link rel="canonical" href="{url(new)}">
  <meta http-equiv="refresh" content="0; url=/{new}">
</head>
<body><p>This page has moved to <a href="/{new}">{url(new)}</a>.</p></body>
</html>
""", encoding="utf-8")


def main():
    built = [build_page(p) for p in PAGES]
    build_redirects()
    build_404()
    build_sitemap(built)
    print(f"Built {len(built)} pages + 404.html, sitemap.xml, robots.txt")


if __name__ == "__main__":
    main()
