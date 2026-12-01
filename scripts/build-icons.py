"""Builds the avatar, favicon set and app icons from scripts/avatar-source.jpg.

    python3 scripts/build-icons.py

Needs Pillow. Replace avatar-source.jpg (square) and rerun to change the picture.
"""
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parent.parent
pub = root / "public"
src = Image.open(root / "scripts" / "avatar-source.jpg").convert("RGB")


def sized(n):
    return src.resize((n, n), Image.LANCZOS)


def round_icon(n, radius=0.5):
    # draw the mask at 4x and scale down for smooth edges
    big = n * 4
    mask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, big - 1, big - 1), radius=int(big * radius), fill=255)
    out = sized(n).convert("RGBA")
    out.putalpha(mask.resize((n, n), Image.LANCZOS))
    return out


# on-page avatar: 56px CSS, 2x and 3x for retina
for n in (112, 168):
    sized(n).save(pub / "images" / f"avatar-{n}.jpg", quality=82, optimize=True, progressive=True)

# browser tabs: round
icons = {n: round_icon(n) for n in (16, 32, 48)}
icons[16].save(pub / "favicon-16x16.png", optimize=True)
icons[32].save(pub / "favicon-32x32.png", optimize=True)
icons[48].save(pub / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=[icons[16], icons[32]])

# home screens round the corners themselves: full-bleed squares
sized(180).save(pub / "apple-touch-icon.png", optimize=True)
sized(192).save(pub / "android-chrome-192x192.png", optimize=True)
sized(512).save(pub / "android-chrome-512x512.png", optimize=True)
# Android adaptive icons crop to a circle/squircle: the photo is full-bleed, so it holds up
sized(512).save(pub / "maskable-512x512.png", optimize=True)

print("wrote avatar, favicons and app icons")
