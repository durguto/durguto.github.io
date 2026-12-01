"""Builds the Open Graph preview cards (1200x630) in the site's terminal style.

    python3 scripts/build-og.py

Writes public/images/og.png for the site and public/images/og/<slug>.png for
every post that lives on this site (external posts use the site card).
Needs Pillow, fontTools and brotli (to read the self-hosted woff2 fonts).
Rerun after adding a post or changing about.ts.
"""
import io
import re
import textwrap
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent.parent
pub = root / "public"
fonts = pub / "fonts" / "ioskeley-mono"

W, H = 1200, 630
S = 2  # draw at 2x, scale down for smooth edges

# GTKDraw light palette, same as global.css
BG = "#ffffff"
TEXT = "#1e1d22"
MUTED = "#5e5c64"
LINK = "#1c71d8"
GREEN = "#26a269"
BORDER = "#deddda"


def font(name, size):
    # woff2 -> in-memory ttf so Pillow can read it
    f = TTFont(fonts / f"IoskeleyMono-{name}.woff2")
    f.flavor = None
    buf = io.BytesIO()
    f.save(buf)
    buf.seek(0)
    return ImageFont.truetype(buf, size * S)


SIZE = 27
REG = font("Regular", SIZE)
BOLD = font("Bold", SIZE)
SMALL = font("Regular", 22)
CH = REG.getlength("M")  # monospace cell
LINE = 46 * S

LEFT = 252 * S  # text column, avatar sits in the gutter to its left
AV = 112 * S
AV_X = LEFT - AV - 44 * S
COLS = int((W * S - LEFT - 84 * S) // CH)


def avatar():
    src = Image.open(root / "scripts" / "avatar-source.jpg").convert("RGB").resize((AV, AV), Image.LANCZOS)
    mask = Image.new("L", (AV * 4, AV * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, AV * 4 - 1, AV * 4 - 1), fill=255)
    src.putalpha(mask.resize((AV, AV), Image.LANCZOS))
    return src


AVATAR = avatar()


class Term:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), BG)
        self.d = ImageDraw.Draw(self.img)
        self.top = self.y = 40 * S

    def spans(self, parts):
        x = LEFT
        for text, color, f in parts:
            self.d.text((x, self.y), text, fill=color, font=f)
            x += CH * len(text)
        self.y += LINE
        return x

    def prompt(self, cmd="", cursor=False):
        room = COLS - len("durguto@web:~$ ")
        if len(cmd) > room:
            cmd = cmd[: room - 1] + "…"
        x = self.spans([("durguto@web", GREEN, REG), (":", MUTED, REG), ("~", LINK, REG), ("$ ", MUTED, REG), (cmd, TEXT, REG)])
        if cursor:
            y = self.y - LINE
            self.d.rectangle((x, y + 4 * S, x + 3 * S, y + SIZE * S + 6 * S), fill=TEXT)

    def text(self, s, color=TEXT, f=REG, width=COLS, max_lines=None):
        lines = textwrap.wrap(s, width) or [""]
        if max_lines and len(lines) > max_lines:
            lines = lines[:max_lines]
            lines[-1] = lines[-1][: width - 1].rstrip() + "…"
        for line in lines:
            self.spans([(line, color, f)])

    def gap(self, n=0.5):
        self.y += int(LINE * n)

    def save(self, path, avatar_line_y):
        # centre the block in the space above the footer
        used = self.y - LINE + 36 * S - self.top
        block = self.img.crop((0, self.top, W * S, self.top + used))
        self.img.paste(BG, (0, 0, W * S, H * S))
        dy = ((H - 74) * S - used) // 2 - self.top
        self.img.paste(block, (0, self.top + dy))
        self.img.paste(AVATAR, (int(AV_X), int(avatar_line_y + dy)), AVATAR)
        # footer: a rule and the address, like the end of a man page
        fy = (H - 74) * S
        self.d.line((84 * S, fy, W * S - 84 * S, fy), fill=BORDER, width=S)
        self.d.text((84 * S, fy + 22 * S), "durguto.com", fill=MUTED, font=SMALL)
        right = "github.com/odurgut"
        self.d.text((W * S - 84 * S - SMALL.getlength(right), fy + 22 * S), right, fill=MUTED, font=SMALL)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.resize((W, H), Image.LANCZOS).save(path, optimize=True)
        print("wrote", path.relative_to(root))


about = re.search(r'"(.+?)"', (root / "src" / "lib" / "about.ts").read_text(), re.S).group(1)

# site card: whoami + about.txt
t = Term()
t.prompt("whoami")
first = t.y
t.text("Oğuzhan Durgut", f=BOLD)
t.gap()
t.prompt("cat about.txt")
t.text(about, max_lines=3)
t.gap()
t.prompt(cursor=True)
t.save(pub / "images" / "og.png", first + 4 * S)


def front_matter(md):
    m = re.match(r"---\n(.*?)\n---\n(.*)", md, re.S)
    fm = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        fm[k.strip()] = v.strip().strip('"')
    return fm, m.group(2)


# post cards: cat blog/<slug>.md with its front matter
for md in sorted((root / "content" / "blog").glob("*.md")):
    fm, body = front_matter(md.read_text())
    if fm.get("external") == "true":
        continue
    words = len(re.sub(r"```.*?```", " ", body, flags=re.S).split())
    t = Term()
    t.prompt(f"cat blog/{md.stem}.md")
    first = t.y
    t.spans([("---", MUTED, REG)])
    title = textwrap.wrap(fm["title"], COLS - 7)
    t.spans([("title: ", MUTED, REG), (title[0], TEXT, BOLD)])
    for rest in title[1:2]:
        t.spans([("       " + rest, TEXT, BOLD)])
    t.spans([("date:  ", MUTED, REG), (fm["date"], TEXT, REG)])
    t.spans([("read:  ", MUTED, REG), (f"{max(1, round(words / 220))} min", TEXT, REG)])
    t.spans([("---", MUTED, REG)])
    if fm.get("description"):
        t.text(fm["description"], color=MUTED, max_lines=2)
    t.save(pub / "images" / "og" / f"{md.stem}.png", first + 4 * S)
