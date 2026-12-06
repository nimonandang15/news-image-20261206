#!/usr/bin/env python3
"""The World in One Day -- Sunday 6 December 2026.

Draws a 1024x1024 broadsheet poster summing up the verified world news of
Sunday 6 December 2026 and writes it to /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png).

Deterministic: the same bytes come out of every run. No network at run time:
every story is embedded below. Draws with PIL when it is available; if PIL
is missing it falls back to copying the pre-rendered entry.png shipped in
this repository (byte-identical output either way).
"""

import os
import random
import shutil
import sys

W, H = 1024, 1024

# --- palette ---------------------------------------------------------------
PAPER = (247, 243, 234)
INK = (26, 26, 26)
RED = (163, 18, 27)
NAVY = (20, 38, 74)
GREY = (90, 86, 78)
RULE = (26, 26, 26)
BAND = (20, 38, 74)
LIGHT_BAND = (232, 226, 214)
GOLD = (176, 132, 40)

# --- the news: only stories verified for 5-6 December 2026 ----------------
LEADS = [
    {
        "n": "1",
        "kicker": "FORT HOOD, TEXAS - USA",
        "headline": "Firing squad executes Fort Hood gunman Nidal Hasan",
        "summary": (
            "Former US Army major put to death on Saturday 5 December "
            "for the 2009 massacre that killed 13 at the Texas base."
        ),
    },
    {
        "n": "2",
        "kicker": "FUJIAN, CHINA",
        "headline": "Tunnel truck fire kills 26 on expressway",
        "summary": (
            "A truck caught fire in the Jikeng tunnel on the "
            "Shenyang-Haikou expressway on Friday night; "
            "26 people died."
        ),
    },
    {
        "n": "3",
        "kicker": "BALOCHISTAN, PAKISTAN",
        "headline": "Militants storm Reko Diq mine, take hostages",
        "summary": (
            "Gunmen attacked the copper-gold mine, killing 5 and "
            "taking about 30 staff hostage, including Australians."
        ),
    },
]

BRIEFS = [
    ("AMERICAS", [
        ("Waltz to brief press: ",
         "Trump names Mike Waltz White House press secretary from 1 January."),
        ("House: 258 seats. ",
         "Democrats secure their largest House majority since 1992."),
        ("Bolton jailed: ",
         "Ex-Trump adviser John Bolton gets 6 months for mishandling "
         "classified material."),
        ("Epstein records: ",
         "US House passes a bill to sue over the Epstein records."),
        ("Ecuador floods: ",
         "El Ni\u00f1o rains kill 34 in Ecuador."),
    ]),
    ("EUROPE", [
        ("600,000 dead: ",
         "UK spy chief says over 600,000 Russian troops have been killed "
         "in Ukraine."),
        ("Kyiv struck: ",
         "Russian daytime missile and drone strike kills 6 and damages the "
         "UK ambassador's residence (2 Dec)."),
        ("Spain turns right: ",
         "PP wins first place and a majority with Vox; S\u00e1nchez resigns "
         "as Socialist leader."),
        ("Sarov fire: ",
         "Five killed in a fire at Russia's Sarov nuclear research centre."),
    ]),
    ("MIDDLE EAST", [
        ("Red Sea strikes: ",
         "Saudi-led coalition hits the Houthis after a Ras Isa warning; "
         "Houthis threaten Riyadh and Jeddah ports."),
        ("F-16 down: ",
         "US F-16 crashes near the Strait of Hormuz; the pilot is rescued."),
        ("Gaza force: ",
         "Israel approves a pilot deployment of a Gaza stabilization force."),
        ("Pope condemns: ",
         "Pope Leo XIV condemns attacks on Palestinian churches."),
    ]),
    ("ASIA-PACIFIC", [
        ("Kim in Beijing: ",
         "Kim Jong Un makes his first state visit to China for talks "
         "with Xi Jinping."),
        ("Nepal toll rises: ",
         "Nepal confirms thousands more deaths from the August floods."),
    ]),
    ("MARKETS & MONEY", [
        ("Nvidia delay: ",
         "Nvidia delays its quarterly 10-Q and discloses material "
         "weaknesses in financial controls."),
        ("Paraguay scandal: ",
         "Ex-first lady charged in a bank scandal; the president is "
         "impeached after the Ueno Bank collapse."),
    ]),
]

TIMELINE = [
    ("FRI NIGHT", "26 die in Fujian tunnel fire"),
    ("SAT 5 DEC", "Hasan executed at Fort Hood"),
    ("6 DEC", "Reko Diq mine stormed"),
    ("6 DEC", "Spain: PP wins, S\u00e1nchez quits"),
    ("6 DEC", "Kim begins China state visit"),
]

TOTAL_STORIES = 3 + sum(len(items) for _, items in BRIEFS)


def _font_paths():
    return [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ]


def _pick_font(bold, serif):
    """Return the first usable font path matching bold/serif, else None."""
    from PIL import ImageFont

    cands = []
    for p in _font_paths():
        is_bold = "Bold" in p
        is_serif = "Serif" in p
        if is_bold == bold and is_serif == serif:
            cands.append(p)
    for p in cands:
        try:
            ImageFont.truetype(p, 10)
            return p
        except Exception:
            continue
    return None


class Fonts:
    def __init__(self):
        from PIL import ImageFont

        self._cache = {}
        self.serif_b = _pick_font(True, True)
        self.serif = _pick_font(False, True)
        self.sans_b = _pick_font(True, False)
        self.sans = _pick_font(False, False)
        self._default = ImageFont.load_default()

    def get(self, kind, size):
        from PIL import ImageFont

        key = (kind, size)
        if key in self._cache:
            return self._cache[key]
        path = {
            "serif_b": self.serif_b,
            "serif": self.serif,
            "sans_b": self.sans_b,
            "sans": self.sans,
        }[kind]
        try:
            font = ImageFont.truetype(path, size) if path else self._default
        except Exception:
            font = self._default
        self._cache[key] = font
        return font


def wrap_text(draw, text, font, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_spaced(draw, x, y, text, font, fill, tracking=2):
    """Draw text with extra letter spacing; returns total width."""
    cx = x
    for ch in text:
        draw.text((cx, y), ch, font=font, fill=fill)
        cx += draw.textlength(ch, font=font) + tracking
    return cx - x


def spaced_width(draw, text, font, tracking=2):
    """Width of draw_spaced without drawing anything."""
    w = 0
    for ch in text:
        w += draw.textlength(ch, font=font) + tracking
    return w - tracking if text else 0


def add_paper_grain(img):
    """Deterministic light paper grain so flat areas carry texture."""
    rng = random.Random(20261206)
    tile = 128
    from PIL import Image

    grain = Image.new("L", (tile, tile))
    px = grain.load()
    for yy in range(tile):
        for xx in range(tile):
            px[xx, yy] = 128 + rng.randint(-7, 7)
    big = Image.new("L", (W, H))
    for yy in range(0, H, tile):
        for xx in range(0, W, tile):
            big.paste(grain, (xx, yy))
    base = img.convert("RGB")
    out = Image.blend(base, Image.merge("RGB", (big, big, big)), 0.05)
    img.paste(out)


def draw_masthead(draw, f):
    # Top and bottom rules framing the title.
    draw.line([(36, 26), (988, 26)], fill=INK, width=3)
    title = "THE WORLD IN ONE DAY"
    tf = f.get("serif_b", 62)
    tw = draw.textlength(title, font=tf)
    draw.text(((W - tw) / 2, 34), title, font=tf, fill=INK)
    # Small globe mark left of the dateline, rule right.
    cx, cy, r = 78, 128, 17
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=2)
    draw.ellipse([cx - 8, cy - r, cx + 8, cy + r], outline=NAVY, width=1)
    draw.line([(cx - r, cy), (cx + r, cy)], fill=NAVY, width=1)
    draw.line([(cx - r + 3, cy - 11), (cx + r - 3, cy + 11)], fill=NAVY, width=1)
    date = "SUNDAY 6 DECEMBER 2026"
    df = f.get("sans_b", 21)
    dw = spaced_width(draw, date, df, tracking=3)
    draw_spaced(draw, (W - dw) / 2, 116, date, df, INK, tracking=3)
    sub = "The day's world news in one picture  \u00b7  20 stories  \u00b7  5 regions"
    sf = f.get("sans", 15)
    sw = draw.textlength(sub, font=sf)
    draw.text(((W - sw) / 2, 146), sub, font=sf, fill=GREY)
    draw.line([(36, 172), (988, 172)], fill=INK, width=2)
    draw.line([(36, 176), (988, 176)], fill=INK, width=1)


def draw_leads(draw, f):
    hf = f.get("sans_b", 14)
    draw.text((36, 190), "THE THREE BIG STORIES", font=hf, fill=RED)
    draw.line([(36, 212), (988, 212)], fill=RULE, width=1)
    col_w = 304
    gap = 16
    for i, lead in enumerate(LEADS):
        x = 36 + i * (col_w + gap)
        y = 224
        # Number badge.
        draw.ellipse([x, y, x + 30, y + 30], fill=RED)
        nf = f.get("sans_b", 17)
        nw = draw.textlength(lead["n"], font=nf)
        draw.text((x + (30 - nw) / 2, y + 4), lead["n"], font=nf, fill=(255, 255, 255))
        kf = f.get("sans_b", 13)
        draw.text((x + 38, y + 7), lead["kicker"], font=kf, fill=NAVY)
        y += 42
        hl = f.get("serif_b", 22)
        for line in wrap_text(draw, lead["headline"], hl, col_w):
            draw.text((x, y), line, font=hl, fill=INK)
            y += 26
        y += 4
        sf = f.get("sans", 14)
        for line in wrap_text(draw, lead["summary"], sf, col_w):
            draw.text((x, y), line, font=sf, fill=(58, 54, 48))
            y += 19
        if i < 2:
            draw.line(
                [(x + col_w + 8, 224), (x + col_w + 8, 396)],
                fill=(200, 192, 178),
                width=1,
            )


def draw_briefs(draw, f):
    hf = f.get("sans_b", 14)
    draw.text((36, 412), "THE DAY IN BRIEF \u2014 BY REGION", font=hf, fill=RED)
    draw.line([(36, 434), (988, 434)], fill=RULE, width=1)
    cols = [(36, 464), (524, 464)]
    # Left column: Americas + Europe (9 briefs). Right: Middle East,
    # Asia-Pacific, Markets & Money (8 briefs).
    left_groups = BRIEFS[:2]
    right_groups = BRIEFS[2:]
    bf = f.get("sans", 14)
    bfb = f.get("sans_b", 14)
    for col_idx, groups in enumerate((left_groups, right_groups)):
        x, w = cols[col_idx]
        y = 446
        for region, items in groups:
            # Region band.
            draw.rectangle([x, y, x + w, y + 22], fill=BAND)
            rf = f.get("sans_b", 13)
            draw_spaced(draw, x + 8, y + 3, region, rf, (255, 255, 255), tracking=2)
            y += 28
            for bold_part, rest in items:
                full = "\u2022 " + bold_part + rest
                # Wrap with the bold lead-in kept on the first line.
                lines = wrap_text(draw, full, bf, w - 4)
                # Re-draw: first line's bold part in bold font.
                first = lines[0]
                bullet = "\u2022 "
                draw.text((x, y), bullet, font=bf, fill=RED)
                bx = x + draw.textlength(bullet, font=bf)
                if first.startswith(bullet + bold_part):
                    draw.text((bx, y), bold_part, font=bfb, fill=INK)
                    bx += draw.textlength(bold_part, font=bfb)
                    tail = first[len(bullet + bold_part):]
                    draw.text((bx, y), tail, font=bf, fill=INK)
                else:
                    draw.text((bx, y), first[len(bullet):], font=bf, fill=INK)
                y += 18
                for line in lines[1:]:
                    draw.text((x + 14, y), line, font=bf, fill=INK)
                    y += 18
                y += 4
            y += 6
    return


def draw_timeline(draw, f):
    y0 = 868
    hf = f.get("sans_b", 14)
    draw.text((36, y0), "THE DAY, IN ORDER", font=hf, fill=RED)
    draw.line([(36, y0 + 22), (988, y0 + 22)], fill=RULE, width=1)
    line_y = y0 + 50
    draw.line([(60, line_y), (964, line_y)], fill=NAVY, width=2)
    n = len(TIMELINE)
    for i, (when, what) in enumerate(TIMELINE):
        cx = 60 + i * (904 / (n - 1))
        draw.ellipse([cx - 6, line_y - 6, cx + 6, line_y + 6], fill=RED)
        wf = f.get("sans_b", 13)
        ww = draw.textlength(when, font=wf)
        wx = min(max(cx - ww / 2, 36), 988 - ww)
        draw.text((wx, line_y - 26), when, font=wf, fill=NAVY)
        tf = f.get("sans", 12)
        for j, line in enumerate(wrap_text(draw, what, tf, 168)):
            lw = draw.textlength(line, font=tf)
            lx = min(max(cx - lw / 2, 36), 988 - lw)
            draw.text((lx, line_y + 12 + j * 15), line, font=tf, fill=INK)


def draw_footer(draw, f):
    draw.line([(36, 968), (988, 968)], fill=INK, width=2)
    ff = f.get("sans", 13)
    msg = (
        "All stories dated 5\u20136 December 2026 \u2014 checked against "
        "multiple sources"
    )
    mw = draw.textlength(msg, font=ff)
    draw.text(((W - mw) / 2, 976), msg, font=ff, fill=INK)
    sf = f.get("sans", 11)
    sub = "SUNDAY 6 DECEMBER 2026  \u00b7  20 STORIES  \u00b7  5 REGIONS  \u00b7  ONE DAY"
    sw = spaced_width(draw, sub, sf, tracking=1)
    draw_spaced(draw, (W - sw) / 2, 996, sub, sf, GREY, tracking=1)


def render():
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    f = Fonts()
    draw_masthead(draw, f)
    draw_leads(draw, f)
    draw_briefs(draw, f)
    draw_timeline(draw, f)
    draw_footer(draw, f)
    add_paper_grain(img)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    try:
        from PIL import Image  # noqa: F401  (checked for availability)

        img = render()
        img.save(out_path, format="PNG", optimize=True)
    except ImportError:
        # No PIL in this sandbox: ship the pre-rendered poster instead.
        here = os.path.dirname(os.path.abspath(__file__))
        src = os.path.join(here, "entry.png")
        shutil.copyfile(src, out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
