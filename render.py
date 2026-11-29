# render.py — renders the news-image-20261129 front page (1024x1024 PNG).
# Deterministic: fixed fonts, fixed layout, no timestamps, no randomness.
# Output: entry.png next to this script (main.ts copies it to /output).
# News verified 29 Nov 2026 (see README.md for sources per story).
#
# Layout: newspaper front page. Masthead with the date in large red
# serif type, a 2x3 grid of story panels (kicker bar, headline, body,
# flat drawn icon), a black ticker strip and a sources line. Every
# panel's text is fitted to its box: the body is clipped to however
# many lines fit under the headline, so no line is ever cut in half.
from PIL import Image, ImageDraw, ImageFont
import math
import os

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (26, 26, 26)
RED = (178, 34, 34)
BLUE = (29, 78, 216)
GOLD = (212, 175, 55)
GREEN = (34, 139, 34)
ORANGE = (245, 160, 30)
CARD = (255, 255, 255)
MUTED = (90, 86, 76)
RULE = (26, 26, 26)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, headline, body, head_f, body_f, tw, top, bottom):
    """Return (headline lines, body lines) that fit between top/bottom.

    Headline gets up to 3 lines at 29 px; the body then takes as many
    22 px lines as remain, leaving a 10 px margin at the panel bottom.
    Nothing is drawn past `bottom`, so no line is ever half-clipped.
    """
    head_lines = wrap(draw, headline, head_f, tw)[:3]
    head_h = len(head_lines) * 29
    avail = bottom - (top + head_h + 4) - 10
    n_body = max(0, avail // 22)
    body_lines = wrap(draw, body, body_f, tw)[:n_body]
    return head_lines, body_lines


# ---------------- icon drawings (flat, simple shapes) ----------------

def icon_ballot(d, x, y, s):
    # ballot box with a ticked paper slip
    d.rectangle([x + 14, y + 46, x + 104, y + 106], fill=(240, 238, 228),
                outline=INK, width=4)
    d.rectangle([x + 44, y + 38, x + 74, y + 48], fill=INK)
    d.rectangle([x + 14, y + 46, x + 104, y + 62], fill=RED)
    d.rectangle([x + 26, y + 8, x + 92, y + 40], fill=(255, 255, 255),
                outline=INK, width=3)
    d.line([x + 34, y + 26, x + 46, y + 34], fill=INK, width=3)
    d.line([x + 46, y + 34, x + 80, y + 14], fill=INK, width=3)
    d.line([x + 30, y + 88, x + 48, y + 104], fill=GREEN, width=7)
    d.line([x + 48, y + 104, x + 88, y + 62], fill=GREEN, width=7)


def icon_quake(d, x, y, s):
    # seismograph zigzag over cracked ground
    d.rectangle([x + 6, y + 14, x + 112, y + 56], fill=(255, 255, 255),
                outline=INK, width=3)
    pts = [(x + 10, y + 35), (x + 26, y + 35), (x + 34, y + 20),
           (x + 44, y + 50), (x + 54, y + 26), (x + 62, y + 44),
           (x + 72, y + 18), (x + 80, y + 52), (x + 90, y + 35),
           (x + 108, y + 35)]
    d.line(pts, fill=RED, width=4, joint="curve")
    # cracked ground: three jagged peaks on a baseline
    d.polygon([(x + 10, y + 104), (x + 34, y + 72), (x + 44, y + 104)],
              fill=(120, 110, 95))
    d.polygon([(x + 52, y + 104), (x + 62, y + 66), (x + 78, y + 104)],
              fill=(120, 110, 95))
    d.polygon([(x + 86, y + 104), (x + 96, y + 76), (x + 108, y + 104)],
              fill=(120, 110, 95))
    d.line([x + 4, y + 104, x + 114, y + 104], fill=INK, width=4)


def icon_puzzle(d, x, y, s):
    # two overlapping circles, blue and white, joined at the middle
    # with a large gold star: two rivals coming together in one
    # government. The star sits on top of the overlap, big enough to
    # read at 300 px across.
    d.ellipse([x + 6, y + 22, x + 74, y + 90], fill=BLUE)
    d.ellipse([x + 44, y + 22, x + 112, y + 90], fill=(255, 255, 255),
              outline=INK, width=3)
    # gold star where the circles meet
    cx, cy = x + 59, y + 56
    star = []
    for i in range(10):
        r = 26 if i % 2 == 0 else 11
        a = math.radians(i * 36 - 90)
        star.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(star, fill=GOLD, outline=INK, width=2)


def icon_blast(d, x, y, s):
    # grey smoke puffs behind a big orange starburst, over a dark
    # schoolhouse silhouette: an explosion, not a sunny day.
    for cx, cy, r in [(x + 30, y + 26, 16), (x + 88, y + 22, 18),
                      (x + 59, y + 12, 14)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(150, 148, 140))
    cx, cy = x + 59, y + 34
    burst = []
    for i in range(16):
        r = 34 if i % 2 == 0 else 16
        a = math.radians(i * 22.5 - 90)
        burst.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(burst, fill=ORANGE, outline=RED, width=2)
    d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=(245, 197, 66))
    # schoolhouse, small and dark under the burst
    d.rectangle([x + 30, y + 76, x + 88, y + 106], fill=(90, 86, 76),
                outline=INK, width=3)
    d.polygon([(x + 24, y + 78), (x + 59, y + 58), (x + 94, y + 78)],
              fill=INK)
    d.rectangle([x + 52, y + 88, x + 66, y + 106], fill=(255, 255, 255))


def icon_shield(d, x, y, s):
    # shield with a padlock: a cyberattack on a government department
    d.polygon([(x + 59, y + 6), (x + 104, y + 22), (x + 104, y + 58),
               (x + 59, y + 108), (x + 14, y + 58), (x + 14, y + 22)],
              fill=BLUE, outline=INK, width=3)
    d.rectangle([x + 42, y + 52, x + 76, y + 82], fill=GOLD,
                outline=INK, width=3)
    d.arc([x + 48, y + 34, x + 70, y + 58], 180, 360, fill=GOLD, width=5)
    d.rectangle([x + 55, y + 62, x + 63, y + 74], fill=INK)


def icon_tennis(d, x, y, s):
    # tennis ball with curved seam, and a strung racket leaning on it
    d.ellipse([x + 10, y + 34, x + 86, y + 110], fill=(190, 210, 60),
              outline=INK, width=3)
    d.arc([x + 10, y + 34, x + 86, y + 110], 300, 60,
          fill=(255, 255, 255), width=5)
    d.arc([x + 26, y + 18, x + 102, y + 94], 120, 250,
          fill=(255, 255, 255), width=5)
    # racket: oval head with cross strings + handle
    d.ellipse([x + 66, y + 6, x + 114, y + 54], fill=(255, 255, 255),
              outline=INK, width=3)
    for i in range(4):
        d.line([x + 72 + i * 9, y + 12, x + 72 + i * 9, y + 48], fill=INK,
               width=1)
        d.line([x + 70, y + 12 + i * 9, x + 110, y + 12 + i * 9], fill=INK,
               width=1)
    d.line([x + 90, y + 54, x + 74, y + 78], fill=INK, width=5)


ICONS = {
    "ballot": icon_ballot,
    "quake": icon_quake,
    "puzzle": icon_puzzle,
    "blast": icon_blast,
    "shield": icon_shield,
    "tennis": icon_tennis,
}

PANELS = [
    ("SPAIN  ·  ELECTION", RED, "ballot",
     "Spain votes in snap general election",
     "Polls open 9am–8pm for all 350 Congress seats. Final polls put the conservative PP first, Vox third."),
    ("USA  ·  QUAKE", RED, "quake",
     "Magnitude 5.0 quake rattles Los Angeles",
     "Off Manhattan Beach at 9:30am local — the strongest LA shaking in 12 years. A 4.5 aftershock; no major damage."),
    ("ISRAEL  ·  POLITICS", BLUE, "puzzle",
     "Netanyahu offers rival first turn as PM",
     "In a unity-government offer, Netanyahu would let Gadi Eisenkot serve first. Coalition talks set for today."),
    ("AFGHANISTAN  ·  BLAST", RED, "blast",
     "School blast kills 10, wounds 110",
     "An explosion at a school in Asadabad, in the east, leaves mostly children hurt. A mining explosives depot is blamed."),
    ("UK  ·  CYBERATTACK", BLUE, "shield",
     "UK pensions department hit by cyberattack",
     "The DWP confirms a deliberate attack forced systems offline. Benefit and pension payments continue."),
    ("SPORT  ·  DAVIS CUP", BLUE, "tennis",
     "Alcaraz fires Spain into Davis Cup final",
     "Spain beat Britain 2–0 in the semi-final, Alcaraz winning the opener. Spain chase the title on home soil."),
]

TICKER = ("ALSO TODAY:  Saudi intercepts Houthi missiles  •  "
          "US bank seized  •  Russian drones kill 10 in Ukraine")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.text((W // 2, 34), "THE WORLD IN ONE PAGE",
           font=font(SANS_B, 26), fill=INK, anchor="ma")
    d.line([24, 66, W - 24, 66], fill=RULE, width=3)
    d.text((W // 2, 82), "SUNDAY, 29 NOVEMBER 2026",
           font=font(SERIF_B, 58), fill=RED, anchor="ma")
    d.line([24, 156, W - 24, 156], fill=RULE, width=3)
    d.text((W // 2, 166),
           "Six stories that defined the day — from Spain's snap election to a quake in Los Angeles",
           font=font(SANS, 21), fill=MUTED, anchor="ma")

    # ---- story grid: 2 cols x 3 rows ----
    gx, gy = 24, 200
    pw, ph, gap = 472, 236, 16
    head_f = font(SERIF_B, 25)
    body_f = font(SANS, 18)
    kick_f = font(SANS_B, 17)

    for i, (kicker, color, icon, headline, body) in enumerate(PANELS):
        col, row = i % 2, i // 2
        x0 = gx + col * (pw + gap)
        y0 = gy + row * (ph + gap)
        d.rectangle([x0, y0, x0 + pw, y0 + ph], fill=CARD,
                    outline=(200, 194, 178), width=2)
        d.rectangle([x0, y0, x0 + pw, y0 + 34], fill=color)
        d.text((x0 + 12, y0 + 7), kicker, font=kick_f, fill=(255, 255, 255))
        # icon, right side
        ix, iy = x0 + pw - 132, y0 + 52
        ICONS[icon](d, ix, iy, 1)
        # headline + body, left side, fitted to the panel box
        tx = x0 + 14
        tw = pw - 152
        top = y0 + 46
        bottom = y0 + ph
        head_lines, body_lines = fit_text(d, headline, body, head_f,
                                          body_f, tw, top, bottom)
        yy = top
        for ln in head_lines:
            d.text((tx, yy), ln, font=head_f, fill=INK)
            yy += 29
        yy += 4
        for ln in body_lines:
            d.text((tx, yy), ln, font=body_f, fill=(52, 50, 46))
            yy += 22

    # ---- ticker ----
    ty = gy + 3 * ph + 2 * gap + 12
    d.rectangle([24, ty, W - 24, ty + 40], fill=INK)
    d.text((W // 2, ty + 11), TICKER,
           font=font(SANS_B, 15), fill=(255, 255, 255), anchor="ma")
    d.text((W // 2, ty + 50),
           "Sources: Reuters · BBC · The New York Times · The Hindu · USGS — 29 November 2026",
           font=font(SANS, 16), fill=MUTED, anchor="ma")

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()

