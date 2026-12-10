"""
Cape pictures for the site, made from the cape textures in _src/capes (64x32 PNGs from NameMC).

For each <name>-texture.png it writes to assets/images/capes/:
  <name>.png           the outer side of the cape, 6x size (cards)
  <name>-texture.png   the texture itself (the 3D player wears it)

Run after adding a texture:  python _src/tools/make_capes.py
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "_src" / "capes"
OUT = ROOT / "assets" / "images" / "capes"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for tex_path in sorted(SRC.glob("*-texture.png")):
        name = tex_path.name[: -len("-texture.png")]
        tex = Image.open(tex_path).convert("RGBA")
        if tex.size != (64, 32):
            raise SystemExit(f"{tex_path.name}: expected a 64x32 cape texture, got {tex.size}")
        tex.save(OUT / f"{name}-texture.png", optimize=True)
        # The side people see from behind the player is the 10x16 area at (1, 1).
        tex.crop((1, 1, 11, 17)).resize((60, 96), Image.NEAREST).save(OUT / f"{name}.png", optimize=True)
        print(f"{name:22} ok")


if __name__ == "__main__":
    main()
