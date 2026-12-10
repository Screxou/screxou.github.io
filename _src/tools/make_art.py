"""Draw the site's Minecraft-style art from the Iguana skin.

    python _src/tools/make_art.py

Reads  assets/images/mc/iguana-skin.png  (a 64x64 Minecraft skin, slim arms)
Writes assets/images/mc/
  iguana-render.png   the full character (homepage hero, shown until the 3D viewer loads)
  iguana-head.png     just the head (page headers)
  grass-side.png      grass block side tile (ground strips, 3D viewer)
  grass-top.png       grass block top tile (3D viewer)
  dirt.png            dirt tile (footer, 3D viewer)
  iguana-skin-display.png  the skin with pure black lifted to charcoal, so the 3D viewer
                           shows its shape against the dark page

The block textures are drawn here from random noise, not copied from the game.
Run it again if the skin changes.
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "images" / "mc"
SKIN = Image.open(OUT / "iguana-skin.png").convert("RGBA")

GRASS = [(93, 155, 50), (104, 170, 58), (82, 138, 44), (118, 182, 66), (72, 122, 38)]
DIRT = [(134, 96, 67), (121, 85, 58), (150, 108, 74), (108, 76, 52), (94, 66, 45), (163, 120, 84)]


def noise_tile(palette, size=16, seed=1, weights=None):
    rnd = random.Random(seed)
    img = Image.new("RGBA", (size, size))
    for y in range(size):
        for x in range(size):
            img.putpixel((x, y), rnd.choices(palette, weights=weights)[0] + (255,))
    return img


def grass_side(seed=7):
    img = noise_tile(DIRT, seed=seed, weights=[4, 4, 2, 3, 2, 1])
    rnd = random.Random(seed + 1)
    for x in range(16):
        depth = rnd.choice([2, 3, 3, 4, 4, 5])
        for y in range(depth):
            img.putpixel((x, y), rnd.choice(GRASS) + (255,))
    return img


GRASS_TOP = noise_tile(GRASS, seed=3, weights=[4, 3, 3, 2, 1])
GRASS_SIDE = grass_side()
DIRT_TILE = noise_tile(DIRT, seed=11, weights=[4, 4, 2, 3, 2, 1])


# ---------------------------------------------------------------- 3D boxes
# Model space: X to the character's left (viewer's right), Y up, Z toward the viewer.
# Each box: position (x0, y0, z0), size (w, h, d) and where its faces come from.

def skin_faces(u, v, w, h, d):
    """Texture regions of a box in the standard Minecraft skin layout."""
    return {
        "top": (SKIN, (u + d, v, w, d)),
        "right": (SKIN, (u, v + d, d, h)),
        "front": (SKIN, (u + d, v + d, w, h)),
        "left": (SKIN, (u + d + w, v + d, d, h)),
        "back": (SKIN, (u + 2 * d + w, v + d, w, h)),
    }


def block_faces():
    side = (GRASS_SIDE, (0, 0, 16, 16))
    return {"top": (GRASS_TOP, (0, 0, 16, 16)), "front": side, "left": side, "right": side, "back": side}


# This skin only uses the outer (overlay) layer, so the overlay regions are used.
HEAD = ((-4, 24, -4), (8, 8, 8), skin_faces(32, 0, 8, 8, 8))
BODY = ((-4, 12, -2), (8, 12, 4), skin_faces(16, 32, 8, 12, 4))
R_ARM = ((-7, 12, -2), (3, 12, 4), skin_faces(40, 32, 3, 12, 4))
L_ARM = ((4, 12, -2), (3, 12, 4), skin_faces(48, 48, 3, 12, 4))
R_LEG = ((-4, 0, -2), (4, 12, 4), skin_faces(0, 32, 4, 12, 4))
L_LEG = ((0, 0, -2), (4, 12, 4), skin_faces(0, 48, 4, 12, 4))
BLOCK = ((-8, -16, -8), (16, 16, 16), block_faces())

LIGHT = {"top": 1.0, "front": 0.84, "left": 0.64, "right": 0.64, "back": 0.5}


def texel_quads(box):
    """Yield (face, corners[4], rgba, border edges) for every texel on the box's faces.

    Corners go top-left, top-right, bottom-right, bottom-left in texture space, so edge k
    (corner k to k+1) is the face's top, right, bottom or left border."""
    (x0, y0, z0), (w, h, d), faces = box
    for face, (img, (u, v, tw, th)) in faces.items():
        for j in range(th):
            for i in range(tw):
                px = img.getpixel((u + i, v + j))
                if px[3] == 0:
                    continue
                if face == "front":
                    z = z0 + d
                    xa, xb = x0 + i * w / tw, x0 + (i + 1) * w / tw
                    ya, yb = y0 + h - (j + 1) * h / th, y0 + h - j * h / th
                    pts = [(xa, yb, z), (xb, yb, z), (xb, ya, z), (xa, ya, z)]
                elif face == "back":
                    z = z0
                    xa, xb = x0 + w - (i + 1) * w / tw, x0 + w - i * w / tw
                    ya, yb = y0 + h - (j + 1) * h / th, y0 + h - j * h / th
                    pts = [(xb, yb, z), (xa, yb, z), (xa, ya, z), (xb, ya, z)]
                elif face == "left":
                    x = x0 + w
                    za, zb = z0 + d - (i + 1) * d / tw, z0 + d - i * d / tw
                    ya, yb = y0 + h - (j + 1) * h / th, y0 + h - j * h / th
                    pts = [(x, yb, zb), (x, yb, za), (x, ya, za), (x, ya, zb)]
                elif face == "right":
                    x = x0
                    za, zb = z0 + i * d / tw, z0 + (i + 1) * d / tw
                    ya, yb = y0 + h - (j + 1) * h / th, y0 + h - j * h / th
                    pts = [(x, yb, za), (x, yb, zb), (x, ya, zb), (x, ya, za)]
                else:  # top
                    y = y0 + h
                    xa, xb = x0 + i * w / tw, x0 + (i + 1) * w / tw
                    za, zb = z0 + j * d / th, z0 + (j + 1) * d / th
                    pts = [(xa, y, za), (xb, y, za), (xb, y, zb), (xa, y, zb)]
                borders = (j == 0, i == tw - 1, j == th - 1, i == 0)
                yield face, pts, px, borders


NORMALS = {"top": (0, 1, 0), "front": (0, 0, 1), "back": (0, 0, -1), "left": (1, 0, 0), "right": (-1, 0, 0)}


def render(boxes, scale, yaw=-32, pitch=18, pad=2, black=(46, 48, 54)):
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

    def project(p):
        x, y, z = p
        x1 = x * cy + z * sy
        z1 = -x * sy + z * cy
        y2 = y * cp - z1 * sp
        z2 = y * sp + z1 * cp
        return x1, -y2, z2

    quads = []
    for box in boxes:
        for face, pts, px, borders in texel_quads(box):
            if project(NORMALS[face])[2] - project((0, 0, 0))[2] <= 0:
                continue  # facing away
            proj = [project(p) for p in pts]
            depth = sum(p[2] for p in proj) / 4
            r, g, b, _ = px
            if (r, g, b) == (0, 0, 0):
                r, g, b = black
            k = LIGHT[face]
            edge = (int(r * k * 0.45), int(g * k * 0.45), int(b * k * 0.45), 255)
            quads.append((depth, [(p[0], p[1]) for p in proj], (int(r * k), int(g * k), int(b * k), 255), borders, edge))

    xs = [x for q in quads for x, _ in q[1]]
    ys = [y for q in quads for _, y in q[1]]
    minx, miny = min(xs) - pad, min(ys) - pad
    W = int((max(xs) + pad - minx) * scale)
    H = int((max(ys) + pad - miny) * scale)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    line = max(1, round(scale * 0.14))
    for _, pts, color, borders, edge in sorted(quads, key=lambda q: q[0]):
        poly = [((x - minx) * scale, (y - miny) * scale) for x, y in pts]
        draw.polygon(poly, fill=color, outline=color)
        for k, is_border in enumerate(borders):
            if is_border:
                draw.line([poly[k], poly[(k + 1) % 4]], fill=edge, width=line)
    return img


def finish(img, factor, shadow=False):
    """Downscale the supersampled render and optionally add a soft drop shadow."""
    small = img.resize((img.width // factor, img.height // factor), Image.LANCZOS)
    if not shadow:
        return small
    pad = 30
    canvas = Image.new("RGBA", (small.width + pad * 2, small.height + pad * 2), (0, 0, 0, 0))
    ell = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(ell).ellipse(
        [pad + small.width * 0.05, canvas.height - pad - 22, pad + small.width * 0.95, canvas.height - pad + 8],
        fill=(0, 0, 0, 150),
    )
    canvas.alpha_composite(ell.filter(ImageFilter.GaussianBlur(14)))
    canvas.alpha_composite(small, (pad, pad))
    return canvas


def main():
    ss = 3  # supersampling
    full = render([R_LEG, L_LEG, BODY, R_ARM, L_ARM, HEAD], scale=9 * ss)
    finish(full, ss, shadow=True).save(OUT / "iguana-render.png", optimize=True)

    head = render([HEAD], scale=28 * ss, yaw=-32, pitch=18, pad=0.5)
    finish(head, ss).save(OUT / "iguana-head.png", optimize=True)

    display = SKIN.copy()
    display.putdata([(46, 48, 54, a) if (r, g, b) == (0, 0, 0) and a else (r, g, b, a) for r, g, b, a in SKIN.getdata()])
    display.save(OUT / "iguana-skin-display.png", optimize=True)

    for name, tile in (("grass-side", GRASS_SIDE), ("grass-top", GRASS_TOP), ("dirt", DIRT_TILE)):
        tile.resize((64, 64), Image.NEAREST).save(OUT / f"{name}.png", optimize=True)

    for f in sorted(OUT.glob("*.png")):
        im = Image.open(f)
        print(f"{f.name:20s} {im.size[0]}x{im.size[1]}  {f.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
