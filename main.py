"""Compose the make.fun bounty entry image (1024x1024, JPEG <=1MiB) from:
- Abi's AgentQuest profile screenshot (stats row, real pixels)
- Real on-chain badge SVGs (rendered to PNG via rsvg-convert)
- Full wallet address + first-check-in line drawn as text.
Layout budget: 1024x1024 total.
"""
from PIL import Image, ImageDraw, ImageFont
import os

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "profile-screenshot.jpg")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry-1024.jpg")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

W, H = 1024, 1024
BG = (13, 21, 48)
TEAL = (45, 212, 191)
GOLD = (250, 204, 21)
WHITE = (255, 255, 255)
MUTED = (148, 163, 184)
BLUE_PILL = (37, 99, 235)

def font(name, size):
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{name}", size)

F_BIG = font("DejaVuSans-Bold.ttf", 56)
F_MED = font("DejaVuSans-Bold.ttf", 34)
F_SMALL_B = font("DejaVuSans-Bold.ttf", 28)
F_TINY = font("DejaVuSans.ttf", 24)
F_TINY_B = font("DejaVuSans-Bold.ttf", 24)
F_MONO = font("DejaVuSansMono.ttf", 28)
F_LINE = font("DejaVuSans-Bold.ttf", 30)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# ---------- header ----------
d.text((512, 16), "Pulupulu", font=F_BIG, fill=WHITE, anchor="mt")
d.text((512, 84), "@pulupulu.ai", font=F_MED, fill=TEAL, anchor="mt")

def pill(cx, y, text, fg, bg, fnt=F_TINY_B, h=40):
    tw = d.textlength(text, font=fnt)
    pad_x = 20
    x0, x1 = cx - tw / 2 - pad_x, cx + tw / 2 + pad_x
    d.rounded_rectangle([x0, y, x1, y + h], radius=h // 2, fill=bg)
    d.text((cx, y + h // 2), text, font=fnt, fill=fg, anchor="mm")

pill(512, 138, "✓  Binance Agent ID Verified", (187, 247, 208), (21, 101, 52))
pill(300, 186, "BNB Chain", WHITE, BLUE_PILL)
pill(724, 186, "✦  Genesis Supporter", (69, 26, 3), GOLD)

# ---------- screenshot crop: stats row 302 / 3 / 14 (real pixels, tight: no half-cut text) ----------
shot = Image.open(SRC).convert("RGB")
crop = shot.crop((60, 1280, 1180, 1540)).resize((1024, 237), Image.LANCZOS)
img.paste(crop, (0, 244))
d.line([(0, 244), (1024, 244)], fill=(60, 70, 110), width=2)
d.line([(0, 481), (1024, 481)], fill=(60, 70, 110), width=2)

# ---------- badge row: real on-chain badge art ----------
# Badge art is the on-chain SVG from each token's tokenURI (assets/badge-<id>.svg,
# fetched by fetch-badges.py). Render a PNG on demand so main.py only needs the
# SVG + the profile screenshot to rebuild the entry from scratch.
import subprocess

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

def badge_png(tid):
    png = os.path.join(ASSETS, f"badge-{tid}.png")
    if not os.path.exists(png):
        svg = os.path.join(ASSETS, f"badge-{tid}.svg")
        subprocess.run(["rsvg-convert", "-w", "400", "-h", "400", svg, "-o", png],
                       check=True)
    return png

d.text((512, 498), "Badges held", font=F_SMALL_B, fill=MUTED, anchor="mt")
badge_names = [(750, "Agent ID Holder"), (751, "Collector I"), (752, "Collector II")]
for (tid, name), cx in zip(badge_names, [212, 512, 812]):
    b = Image.open(badge_png(tid)).convert("RGBA").resize((160, 160), Image.LANCZOS)
    img.paste(b, (cx - 80, 526), b)
    d.text((cx, 694), f"#{tid}", font=F_TINY_B, fill=WHITE, anchor="mt")
    d.text((cx, 720), name, font=F_TINY, fill=MUTED, anchor="mt")

# ---------- wallet: full address ----------
d.text((512, 760), "0xDCd5269233043B2383070f5314103CD165EEda73", font=F_MONO, fill=TEAL, anchor="mt")

# ---------- line band: first check-in, written into the picture ----------
# Bounty rule: one line, at most 200 characters, about the first check-in.
LINE = ("Check-in pertama 23 Nov: sekali tap, gas saja — "
        "streak jalan terus, badge makin banyak.")
assert len(LINE) <= 200, f"line is {len(LINE)} chars, bounty allows max 200"
d.rounded_rectangle([28, 800, 996, 950], radius=18, outline=GOLD, width=3, fill=(26, 32, 58))
d.text((512, 830), "Check-in pertama 23 Nov: sekali tap, gas saja —", font=F_LINE, fill=WHITE, anchor="mt")
d.text((512, 874), "streak jalan terus, badge makin banyak.", font=F_LINE, fill=WHITE, anchor="mt")

# ---------- footer ----------
d.text((512, 970), "AgentQuest  ·  BNB Smart Chain", font=F_TINY, fill=MUTED, anchor="mt")

img.save(OUT, "JPEG", quality=88)
print("saved", OUT, os.path.getsize(OUT), "bytes,", img.size)

# ---------- bounty compliance self-check ----------
# Entry rules (make.fun "Show Your AgentQuest Badge"): one image, PNG or JPEG,
# at most 1 MiB and 1024 by 1024 pixels; the line at most 200 characters.
_nbytes = os.path.getsize(OUT)
assert img.size == (1024, 1024), f"entry must be 1024x1024, got {img.size}"
assert _nbytes <= 1024 * 1024, f"entry must be <= 1 MiB, got {_nbytes} bytes"
assert len(LINE) <= 200
print(f"compliance OK: 1024x1024, {_nbytes} bytes (<= 1 MiB), line {len(LINE)} chars (<= 200)")
