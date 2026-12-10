"""
The link-preview banner (what Discord, X and others show under a link to the site): 1200x630.

  assets/images/og-banner.png

The title uses the same pixel lettering as the 3D nametags (read from assets/js/skin3d.js), the stats
come from _src/config.json, and the rest of the text uses Segoe UI from Windows.
Run it on Windows after changing the stats:  python _src/tools/make_banner.py
"""
import json
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
CONFIG = json.loads((ROOT / "_src" / "config.json").read_text(encoding="utf-8"))
MC = ROOT / "assets" / "images" / "mc"
OUT = ROOT / "assets" / "images" / "og-banner.png"
FONTS = Path("C:/Windows/Fonts")

W, H = 1200, 630
GROUND = 72  # grass strip height
TEXT, MUTED, GOLD, ACCENT = (232, 239, 233), (155, 176, 162), (242, 193, 78), (95, 208, 104)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def glyphs():
    js = (ROOT / "assets" / "js" / "skin3d.js").read_text(encoding="utf-8")
    block = js[js.index("var GLYPHS = {"):js.index("};", js.index("var GLYPHS = {"))]
    found = dict(re.findall(r'"?([A-Za-z0-9_])"?\s*:\s*"([.#|]+)"', block))
    return {k: v.split("|") for k, v in found.items()}


def pixel_text(draw, text, x, y, s, colour, shadow=(45, 48, 52)):
    """Draw text in the nametag pixel font, s screen pixels per font pixel, with the in-game shadow."""
    g = glyphs()
    for off, col in ((max(2, s // 2), shadow), (0, colour)):
        cx = x
        for ch in text:
            if ch == " ":
                cx += 4 * s
                continue
            rows = g[ch]
            for ry, row in enumerate(rows):
                for rx, cell in enumerate(row):
                    if cell == "#":
                        draw.rectangle([cx + rx * s + off, y + ry * s + off, cx + (rx + 1) * s - 1 + off, y + (ry + 1) * s - 1 + off], fill=col)
            cx += (len(rows[0]) + 1) * s
    return cx


def main():
    img = Image.new("RGB", (W, H))
    px = img.load()
    top, bottom = (10, 16, 32), (13, 23, 20)
    for yy in range(H):
        t = yy / (H - 1)
        c = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for xx in range(W):
            px[xx, yy] = c
    img = img.convert("RGBA")

    # green glow behind the head
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([700, 120, 1160, 600], fill=(95, 208, 104, 70))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70)))

    # the Iguana head, with a soft shadow on the grass
    head = Image.open(MC / "iguana-head.png").convert("RGBA")
    size = 360
    head = head.resize((size, size), Image.LANCZOS)
    hx, hy = 770, H - GROUND - size - 6
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse([hx + 50, H - GROUND - 22, hx + size - 50, H - GROUND + 14], fill=(0, 0, 0, 150))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(head, (hx, hy))

    # grass strip
    tile = Image.open(MC / "grass-side.png").convert("RGBA").resize((GROUND, GROUND), Image.NEAREST)
    for xx in range(0, W, GROUND):
        img.alpha_composite(tile, (xx, H - GROUND))
    edge = Image.new("RGBA", (W, 14), (0, 0, 0, 0))
    for yy in range(14):
        ImageDraw.Draw(edge).line([0, yy, W, yy], fill=(0, 0, 0, round(60 * yy / 13)))
    img.alpha_composite(edge, (0, H - 14))

    d = ImageDraw.Draw(img)
    x = 72
    pixel_text(d, CONFIG["site_name"], x, 92, 11, (255, 255, 255))

    sub = font("segoeuib.ttf", 40)
    d.text((x, 212), "Minecraft usernames, Minecon capes,", font=sub, fill=TEXT)
    d.text((x, 262), "cape codes and fresh accounts", font=sub, fill=TEXT)

    big, small = font("seguibl.ttf", 44), font("segoeuib.ttf", 22)
    stats = [(CONFIG["accounts_sold"], "accounts sold"), (CONFIG["usd_handled"], "USD handled"), ("Since " + CONFIG["selling_since"], "selling accounts")]
    sx = x
    for value, label in stats:
        d.text((sx, 346), value, font=big, fill=GOLD)
        d.text((sx, 404), label, font=small, fill=MUTED)
        sx += max(d.textlength(value, font=big), d.textlength(label, font=small)) + 44

    site = font("segoeuib.ttf", 30)
    d.text((x, 470), CONFIG["site_url"].split("//")[-1].strip("/"), font=site, fill=ACCENT)

    img.convert("RGB").save(OUT, optimize=True)
    print(f"{OUT.relative_to(ROOT)}  {W}x{H}  {OUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
