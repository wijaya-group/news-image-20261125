#!/usr/bin/env python3
"""MERIDIAN edition — news-image-20261125, REBUILD (round 1, clean session).

Renders the 1024x1024 entry.png: a desktop news-site front page summing up
Wednesday 25 November 2026 in 31 verified international stories.
Deterministic: fixed fonts, no randomness, no timestamps in the image.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
W = H = 1024

# ---- palette: MERIDIAN ----
NAVY = (13, 38, 66)
NAVY2 = (22, 56, 92)
CREAM = (247, 241, 227)
PAPER = (255, 253, 246)
VERM = (178, 52, 36)
VERM_D = (150, 40, 26)
GREEN = (30, 91, 60)
GOLD = (201, 162, 39)
GOLD_L = (232, 196, 90)
INK = (24, 24, 24)
GREY = (98, 96, 90)
LINE = (205, 194, 172)
SKY = (191, 227, 240)
SEA = (127, 184, 201)
SAND = (245, 217, 168)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANSI = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONOB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, width):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_font(path, text, size, width, d, minimum=8):
    """Largest font size (<= size) that fits text in width."""
    while size > minimum:
        f = F(path, size)
        if d.textlength(text, font=f) <= width:
            return f
        size -= 1
    return F(path, minimum)


def text_lines(d, x, y, lines, font, fill, leading=None):
    """Draw lines top-anchored; returns y after the last line."""
    lh = leading if leading is not None else int(font.size * 1.18)
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


BADGE_FILL = {
    "REPORTED": (30, 91, 60),
    "CLAIM": (176, 122, 0),
    "CONFIRMED": (13, 59, 102),
    "OFFICIAL": (91, 45, 142),
}


def badge(d, x, y, label):
    """Small verification badge; returns its width."""
    f = F(SANSB, 9)
    w = int(d.textlength(label, font=f)) + 12
    d.rounded_rectangle([x, y, x + w, y + 14], radius=3,
                        fill=BADGE_FILL[label])
    d.text((x + 6, y + 2.5), label, font=f, fill=(255, 255, 255))
    return w


def num_badge(d, cx, cy, n, r=13):
    """Numbered circle badge (white number on navy)."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY,
              outline=(255, 255, 255), width=2)
    f = F(SANSB, 14 if r >= 13 else 12)
    t = str(n)
    tw = d.textlength(t, font=f)
    d.text((cx - tw / 2, cy - (8 if r >= 13 else 7)), t, font=f,
           fill=(255, 255, 255))


# ---- story data: 31 verified international stories, Wed 25 Nov 2026 ----
# panels: (n, place, region, topic, headline, summary, source, badge, art)
PANELS = [
    (1, "GULF OF FINLAND", "EUROPE", "WAR",
     "Zelenskiy confirms Ukraine hit Russian ship",
     "Kyiv says its forces struck a Russian cargo ship in the Gulf of Finland; Norway urges caution.",
     "Reuters", "REPORTED", "ship"),
    (2, "RIYADH", "MIDDLE EAST", "SECURITY",
     "Houthis hit Riyadh tower again; 11 hurt",
     "A tower in the King Abdullah Financial District was struck again; Riyadh calls it a terrorist attack.",
     "Arab News", "REPORTED", "tower"),
    (3, "BAGHDAD", "MIDDLE EAST", "ENERGY",
     "Iraq orders seizure of Kurdish oilfields",
     "PM Ali al-Zaidi directs federal forces to take oilfields in Kurdish-run regions, citing smuggling.",
     "Starlit Daily", "REPORTED", "oil"),
    (4, "LONDON", "EUROPE", "SANCTIONS",
     "Britain sanctions Houthis and four leaders",
     "London blacklists the group and four leaders over abuse of detainees.",
     "Starlit Daily", "OFFICIAL", "sanction"),
    (5, "WASHINGTON", "AMERICAS", "TRADE",
     "Trump team set to unveil new tariffs",
     "Probe findings on excess capacity in 16 partners due; new duties expected.",
     "Reuters", "CLAIM", "tariff"),
    (6, "REDMOND", "AMERICAS", "TECH",
     "Microsoft declares \u2018Code Red\u2019 after outage",
     "A 24-hour outage hit Exchange, Outlook, Teams and Copilot.",
     "Reuters", "REPORTED", "outage"),
    (7, "NEW YORK", "AMERICAS", "TECH",
     "Huawei convicted in US trial over Iran business",
     "A US jury convicts the Chinese firm in a sprawling case over Iran business.",
     "Reuters", "CONFIRMED", "court"),
    (8, "WASHINGTON", "AMERICAS", "ECONOMY",
     "US consumer confidence hits near two-year high",
     "Confidence jumps after the midterms, lifted by optimism over jobs.",
     "Reuters", "REPORTED", "chart"),
    (9, "PARIS", "EUROPE", "LAW",
     "Sarkozy and Bruni ordered to trial",
     "A French court sends the ex-president and his wife to trial.",
     "Reuters", "REPORTED", "trial"),
    (10, "DAKAR", "AFRICA", "SPORT",
     "Senegal gets AFCON title back after CAS ruling",
     "CAS restores the 2025 Africa Cup title, overturning the award to Morocco.",
     "Starlit Daily", "CONFIRMED", "trophy"),
    (11, "CARACAS", "AMERICAS", "FINANCE",
     "Citi weighs return to Venezuela",
     "Citigroup considers resuming banking in Venezuela five years after exiting.",
     "Bloomberg via Reuters", "CLAIM", "bank"),
    (12, "TEHRAN", "MIDDLE EAST", "HEALTH",
     "Iran medicine shortage leaves patients hunting",
     "Pharmacies shut and supplies halt; patients cut doses or buy informally.",
     "DW", "REPORTED", "pharmacy"),
    (13, "GOMA", "AFRICA", "CONFLICT",
     "Rebels pull back in DR Congo after clashes",
     "The CRP group halts its advance on Bunia after heavy fighting.",
     "Starlit Daily", "REPORTED", "congo"),
]

# also-on: (n, headline, source, badge) — 18 one-liners
ALSO = [
    (14, "Houthis won\u2019t seize Aden, Yemeni army says", "Reuters", "REPORTED"),
    (15, "WHO chief: lift US fuel blockade on Cuba", "Reuters", "REPORTED"),
    (16, "Japan\u2019s Nikkei to rise next year, short of record", "Reuters poll", "REPORTED"),
    (17, "Gold $3,544 as traders await US inflation data", "Reuters", "REPORTED"),
    (18, "Trump pardons turkeys Freedom and Feathers", "Reuters", "REPORTED"),
    (19, "Landmine casualties peak in five years: 6,929 in 2025", "Landmine Monitor", "REPORTED"),
    (20, "Zelenskyy presses NATO for membership, air defence", "Starlit Daily", "REPORTED"),
    (21, "Ukraine takes its strikes on Russia beyond Europe", "Starlit Daily", "CLAIM"),
    (22, "BJP and Akali Dal announce Punjab alliance", "Jagran Josh", "REPORTED"),
    (23, "Vance and Rubio meet Qatari PM amid Iran uncertainty", "AP", "REPORTED"),
    (24, "Bangladesh opens Invest Bangladesh office in Guangzhou", "Starlit Daily", "REPORTED"),
    (25, "Xiamen Airlines orders 50 Boeing 737-8s", "Starlit Daily", "REPORTED"),
    (26, "Nigerian emir suspended after assault allegation", "Starlit Daily", "REPORTED"),
    (27, "Car bomb in Colombia injures at least 23", "Starlit Daily", "REPORTED"),
    (28, "Cameroon separatist leader pleads not guilty in Norway court", "Starlit Daily", "REPORTED"),
    (29, "Great Barrier Reef yields 12 \u2018resurrected\u2019 coral species", "Invertebrate Systematics", "REPORTED"),
    (30, "Fiji declares nationwide disaster in El Ni\u00f1o dry spell", "Fiji Govt", "OFFICIAL"),
    (31, "Hamas security chief killed in Gaza drone strike", "Gaza Interior Ministry", "CLAIM"),
]

NUMBERS = [
    ("11", "hurt in Riyadh tower strike"),
    ("50", "Boeing 737-8s ordered by Xiamen Air"),
    ("6,929", "landmine casualties in 2025"),
    ("$3,544", "gold per ounce, 00:24 GMT"),
    ("23", "hurt in Villavicencio car bomb"),
]

CHIPS = [
    ("EUROPE", 5, (31, 78, 121)),
    ("MIDDLE EAST", 6, (178, 52, 36)),
    ("AFRICA", 4, (30, 91, 60)),
    ("ASIA", 4, (107, 78, 142)),
    ("AMERICAS", 8, (14, 107, 122)),
    ("OCEANIA", 2, (61, 90, 128)),
    ("WORLD", 2, (51, 51, 51)),
]

UTC_ROWS = [
    [("00:24", "Gold $3,544 ahead of US inflation data"),
     ("00:30", "Citi weighs Venezuela return"),
     ("01:15", "Zelenskyy presses NATO")],
    [("05:34", "Britain sanctions Houthis"),
     ("06:20", "Iraq orders Kurdish oilfield seizure"),
     ("TODAY", "EU\u2013Western Balkans summit, Brussels")],
]

EXCLUDED = ("Nvidia +31% Huang comeback (Mon 23) \u00b7 FBI database breach "
            "(Fri 20) \u00b7 El Chapo Isidro capture (Fri 20\u201321) \u00b7 "
            "Real Madrid 5\u20131 PSV (Tue) \u00b7 England T20I win (Tue) \u00b7 "
            "Brazil dengue mosquitoes (24 Nov) \u00b7 China Shanghai graft probe (24 Nov)")


# ---- illustrations: original flat code-drawn scenes ----
# Every scene draws inside (x, y, w, h) with relative coordinates.

def _sky_sea(d, x, y, w, h, sky, sea, horizon=0.55):
    d.rectangle([x, y, x + w, y + h * horizon], fill=sky)
    d.rectangle([x, y + h * horizon, x + w, y + h], fill=sea)


def _sun(d, x, y, w, h, cx=0.82, cy=0.2, r=0.11):
    cxp, cyp, rp = x + w * cx, y + h * cy, h * r
    d.ellipse([cxp - rp, cyp - rp, cxp + rp, cyp + rp], fill=(255, 214, 90))
    d.ellipse([cxp - rp * 1.35, cyp - rp * 1.35, cxp + rp * 1.35, cyp + rp * 1.35],
              outline=(255, 214, 90), width=2)


def _cloud(d, x, y, w, h, cx, cy, s, fill=(255, 255, 255)):
    d.ellipse([x + w * cx, y + h * cy, x + w * (cx + s), y + h * (cy + s * 0.45)],
              fill=fill)
    d.ellipse([x + w * (cx + s * 0.2), y + h * (cy - s * 0.18),
               x + w * (cx + s * 0.7), y + h * (cy + s * 0.3)], fill=fill)


def art_ship(d, x, y, w, h):
    """Panel 1, redrawn LIGHT: pale sky and sea, clear cargo ship."""
    _sky_sea(d, x, y, w, h, (198, 231, 244), (140, 196, 212), 0.52)
    _sun(d, x, y, w, h, 0.85, 0.18, 0.10)
    _cloud(d, x, y, w, h, 0.06, 0.10, 0.22)
    _cloud(d, x, y, w, h, 0.55, 0.06, 0.16)
    for i, wy in enumerate((0.62, 0.72, 0.84, 0.93)):
        col = (255, 255, 255) if i % 2 == 0 else (210, 235, 242)
        for wx in range(0, 11):
            d.arc([x + w * (wx * 0.1 - 0.03), y + h * wy,
                   x + w * (wx * 0.1 + 0.06), y + h * (wy + 0.05)],
                  200, 340, fill=col, width=2)
    # cargo ship: hull, superstructure, containers, funnel
    hx0, hy0 = x + w * 0.14, y + h * 0.52
    hw, hh = w * 0.72, h * 0.16
    d.polygon([(hx0, hy0), (hx0 + hw, hy0), (hx0 + hw - w * 0.03, hy0 + hh),
               (hx0 + w * 0.04, hy0 + hh)], fill=(38, 58, 82))
    d.rectangle([hx0 + w * 0.02, hy0 - h * 0.10, hx0 + w * 0.16, hy0],
                fill=(240, 240, 235))
    for i, c in enumerate(((178, 52, 36), (201, 162, 39), (30, 91, 60),
                           (31, 78, 121))):
        cx0 = hx0 + w * (0.20 + i * 0.13)
        d.rectangle([cx0, hy0 - h * 0.13, cx0 + w * 0.11, hy0 - h * 0.015],
                    fill=c, outline=(255, 255, 255), width=1)
    d.rectangle([hx0 + w * 0.60, hy0 - h * 0.16, hx0 + w * 0.66, hy0],
                fill=(120, 40, 30))
    d.rectangle([hx0 + w * 0.62, hy0 - h * 0.20, hx0 + w * 0.64, hy0 - h * 0.16],
                fill=(90, 30, 22))
    # smoke plume from the strike, light grey
    for i, (sx, sy, sr) in enumerate(((0.30, 0.30, 0.07), (0.34, 0.22, 0.09),
                                      (0.39, 0.15, 0.06))):
        d.ellipse([x + w * (sx - sr), y + h * (sy - sr),
                   x + w * (sx + sr), y + h * (sy + sr)],
                  fill=(225, 225, 220))
    # drone above with dotted path
    dx, dy = x + w * 0.68, y + h * 0.30
    for i in range(5):
        d.ellipse([dx - 22 + i * 5, dy + 8 - i * 2, dx - 19 + i * 5, dy + 11 - i * 2],
                  fill=(60, 60, 60))
    d.ellipse([dx - 5, dy - 3, dx + 5, dy + 3], fill=(40, 40, 40))
    d.line([dx - 9, dy, dx + 9, dy], fill=(40, 40, 40), width=2)


def art_tower(d, x, y, w, h):
    """Panel 2: Riyadh PIF tower, warm dusk sky, twisted lattice tower."""
    _sky_sea(d, x, y, w, h, (242, 216, 160), (214, 178, 120), 0.78)
    _sun(d, x, y, w, h, 0.12, 0.16, 0.09)
    _cloud(d, x, y, w, h, 0.60, 0.08, 0.20, fill=(255, 240, 210))
    # ground
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(120, 92, 60))
    # tower: tapering twisted silhouette with diamond lattice
    tx, tw = x + w * 0.38, w * 0.24
    top, bot = y + h * 0.06, y + h * 0.82
    d.polygon([(tx, bot), (tx + tw, bot), (tx + tw * 0.82, top),
               (tx + tw * 0.18, top)], fill=(58, 52, 66))
    for i in range(6):
        yy = top + (bot - top) * i / 6
        d.line([tx + tw * 0.08, yy, tx + tw * 0.92, yy + (bot - top) / 9],
               fill=(232, 196, 90), width=2)
        d.line([tx + tw * 0.92, yy, tx + tw * 0.08, yy + (bot - top) / 9],
               fill=(232, 196, 90), width=2)
    d.rectangle([tx + tw * 0.18, top - h * 0.03, tx + tw * 0.82, top],
                fill=(232, 196, 90))
    # second smaller tower
    tx2, tw2 = x + w * 0.70, w * 0.13
    d.polygon([(tx2, bot), (tx2 + tw2, bot), (tx2 + tw2 * 0.85, y + h * 0.34),
               (tx2 + tw2 * 0.15, y + h * 0.34)], fill=(88, 78, 92))
    # impact flash + smoke at tower top
    d.ellipse([tx + tw * 0.30, top - h * 0.10, tx + tw * 0.75, top + h * 0.02],
              fill=(255, 120, 60))
    d.ellipse([tx + tw * 0.42, top - h * 0.06, tx + tw * 0.62, top + h * 0.01],
              fill=(255, 220, 120))
    for i, (sx, sy, sr) in enumerate(((0.52, 0.10, 0.05), (0.56, 0.05, 0.04))):
        d.ellipse([x + w * (sx - sr), y + h * (sy - sr),
                   x + w * (sx + sr), y + h * (sy + sr)], fill=(235, 235, 230))


def art_oil(d, x, y, w, h):
    """Panel 3, redrawn: pumpjacks and a derrick — no black triangle."""
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(247, 222, 168))
    _sun(d, x, y, w, h, 0.85, 0.16, 0.10)
    _cloud(d, x, y, w, h, 0.08, 0.10, 0.20)
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(198, 155, 94))
    d.rectangle([x, y + h * 0.55, x + w, y + h * 0.60], fill=(170, 128, 74))
    # derrick (lattice tower) on the right
    dx0, dw = x + w * 0.70, w * 0.22
    d.polygon([(dx0, y + h * 0.90), (dx0 + dw, y + h * 0.90),
               (dx0 + dw * 0.62, y + h * 0.18), (dx0 + dw * 0.38, y + h * 0.18)],
              outline=(70, 50, 30), width=3)
    for i in range(4):
        yy = y + h * (0.28 + i * 0.15)
        d.line([dx0 + w * 0.02, yy, dx0 + dw - w * 0.02, yy], fill=(70, 50, 30),
               width=2)
    d.line([dx0 + w * 0.05, y + h * 0.88, dx0 + dw * 0.55, y + h * 0.20],
           fill=(70, 50, 30), width=2)
    d.line([dx0 + dw - w * 0.05, y + h * 0.88, dx0 + dw * 0.45, y + h * 0.20],
           fill=(70, 50, 30), width=2)
    # pumpjack 1 (left): beam, horse head, base
    def pumpjack(px, s, col=(52, 38, 24)):
        bx, by = x + w * px, y + h * 0.62
        d.polygon([(bx, by), (bx + w * 0.16 * s, by - h * 0.10 * s),
                   (bx + w * 0.20 * s, by - h * 0.02 * s)], fill=col)
        d.line([bx + w * 0.02 * s, by, bx + w * 0.10 * s, by - h * 0.34 * s],
               fill=col, width=max(3, int(4 * s)))
        d.line([bx + w * 0.10 * s, by - h * 0.34 * s, bx + w * 0.30 * s,
                by - h * 0.30 * s], fill=col, width=max(3, int(4 * s)))
        d.line([bx + w * 0.10 * s, by - h * 0.34 * s, bx - w * 0.06 * s,
                by - h * 0.28 * s], fill=col, width=max(3, int(4 * s)))
        # horse head (rounded block at the beam end)
        d.ellipse([bx + w * 0.27 * s, by - h * 0.36 * s, bx + w * 0.34 * s,
                   by - h * 0.24 * s], fill=col)
        d.line([bx + w * 0.30 * s, by - h * 0.26 * s, bx + w * 0.30 * s,
                by - h * 0.06 * s], fill=col, width=2)
        d.rectangle([bx - w * 0.02 * s, by, bx + w * 0.14 * s, by + h * 0.06 * s],
                    fill=col)
    pumpjack(0.06, 1.0)
    pumpjack(0.38, 0.72)
    # oil drops
    for ox, oy in ((0.30, 0.86), (0.55, 0.90), (0.62, 0.84)):
        d.ellipse([x + w * ox, y + h * oy, x + w * (ox + 0.025),
                   y + h * (oy + 0.05)], fill=(40, 28, 18))


def art_sanction(d, x, y, w, h):
    """Panel 4: document with a red SANCTIONED stamp and gavel.
    Text kept clear of the top corners where the badges sit."""
    d.rectangle([x, y, x + w, y + h], fill=(22, 56, 92))
    d.rectangle([x + w * 0.06, y + h * 0.26, x + w * 0.58, y + h * 0.96],
                fill=(255, 253, 246))
    d.rectangle([x + w * 0.06, y + h * 0.26, x + w * 0.58, y + h * 0.42],
                fill=(178, 52, 36))
    d.text((x + w * 0.28, y + h * 0.28), "ORDER",
           font=F(SANSB, max(8, int(h * 0.11))), fill=(255, 255, 255))
    for i in range(3):
        yy = y + h * (0.52 + i * 0.13)
        d.line([x + w * 0.11, yy, x + w * 0.53, yy], fill=(150, 148, 140),
               width=2)
    # red stamp, lower right, clear of the badges
    cx, cy, r = x + w * 0.78, y + h * 0.58, h * 0.30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(178, 52, 36), width=3)
    d.ellipse([cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78],
              outline=(178, 52, 36), width=2)
    sf = F(SANSB, max(7, int(h * 0.10)))
    for i, word in enumerate(("SANCTION", "ED")):
        tw = d.textlength(word, font=sf)
        d.text((cx - tw / 2, cy - h * 0.11 + i * h * 0.13), word, font=sf,
               fill=(178, 52, 36))
    # gavel
    gx, gy = x + w * 0.62, y + h * 0.86
    d.line([gx, gy, gx + w * 0.14, gy - h * 0.08], fill=(120, 82, 40), width=3)
    d.rectangle([gx + w * 0.10, gy - h * 0.14, gx + w * 0.20, gy - h * 0.04],
                fill=(90, 60, 28))
    d.rectangle([gx - w * 0.04, gy + h * 0.01, gx + w * 0.08, gy + h * 0.05],
                fill=(90, 60, 28))


def art_tariff(d, x, y, w, h):
    """Panel 5, redrawn: container port with gantry crane."""
    _sky_sea(d, x, y, w, h, (207, 232, 245), (140, 178, 196), 0.72)
    _sun(d, x, y, w, h, 0.88, 0.14, 0.09)
    _cloud(d, x, y, w, h, 0.08, 0.08, 0.18)
    # gantry crane
    d.line([x + w * 0.10, y + h * 0.06, x + w * 0.10, y + h * 0.72],
           fill=(201, 162, 39), width=4)
    d.line([x + w * 0.10, y + h * 0.06, x + w * 0.88, y + h * 0.06],
           fill=(201, 162, 39), width=4)
    d.line([x + w * 0.10, y + h * 0.06, x + w * 0.30, y + h * 0.30],
           fill=(201, 162, 39), width=2)
    d.line([x + w * 0.62, y + h * 0.06, x + w * 0.62, y + h * 0.30],
           fill=(60, 60, 60), width=2)
    d.rectangle([x + w * 0.56, y + h * 0.30, x + w * 0.68, y + h * 0.38],
                fill=(178, 52, 36), outline=(255, 255, 255), width=1)
    # container stacks
    stacks = [((0.16, 0.46), (178, 52, 36)), ((0.16, 0.60), (31, 78, 121)),
              ((0.32, 0.46), (30, 91, 60)), ((0.32, 0.60), (201, 162, 39)),
              ((0.48, 0.60), (178, 52, 36))]
    for (sx, sy), col in stacks:
        d.rectangle([x + w * sx, y + h * sy, x + w * (sx + 0.14),
                     y + h * (sy + 0.12)], fill=col, outline=(255, 255, 255),
                    width=1)
    # ship hull at the quay
    d.polygon([(x + w * 0.66, y + h * 0.72), (x + w * 0.98, y + h * 0.72),
               (x + w * 0.94, y + h * 0.86), (x + w * 0.70, y + h * 0.86)],
              fill=(38, 58, 82))
    d.rectangle([x + w * 0.70, y + h * 0.60, x + w * 0.94, y + h * 0.72],
                fill=(240, 240, 235))


def art_outage(d, x, y, w, h):
    """Panel 6: monitors with red warnings, ERROR bar below the badges."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 42, 74))
    d.rectangle([x, y + h * 0.30, x + w, y + h * 0.50], fill=(178, 52, 36))
    ef = F(SANSB, max(9, int(h * 0.13)))
    d.text((x + w * 0.32, y + h * 0.33), "ERROR", font=ef,
           fill=(255, 255, 255))
    # three monitor screens
    for i, col in enumerate(((0, 120, 212), (0, 120, 212), (0, 120, 212))):
        mx = x + w * (0.06 + i * 0.31)
        d.rectangle([mx, y + h * 0.56, mx + w * 0.27, y + h * 0.94],
                    fill=(240, 244, 248), outline=(255, 255, 255), width=1)
        d.rectangle([mx, y + h * 0.56, mx + w * 0.27, y + h * 0.66],
                    fill=col)
        # warning triangle
        tx, ty, ts = mx + w * 0.135, y + h * 0.82, h * 0.08
        d.polygon([(tx, ty - ts), (tx - ts, ty + ts * 0.8),
                   (tx + ts, ty + ts * 0.8)], fill=(220, 60, 40))
        d.text((tx - 2, ty - ts * 0.35), "!",
               font=F(SANSB, max(8, int(h * 0.12))), fill=(255, 255, 255))


def art_court(d, x, y, w, h, flag=None):
    """Panels 7 & 9: courthouse with columns, pediment, gavel, tech motif."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 224, 200))
    # steps
    for i in range(3):
        d.rectangle([x + w * (0.10 + i * 0.06), y + h * (0.78 + i * 0.06),
                     x + w * (0.90 - i * 0.06), y + h * (0.84 + i * 0.06)],
                    fill=(180, 172, 152))
    # columns
    for i in range(4):
        cx0 = x + w * (0.16 + i * 0.20)
        d.rectangle([cx0, y + h * 0.28, cx0 + w * 0.07, y + h * 0.78],
                    fill=(255, 253, 246), outline=(150, 144, 128), width=1)
        d.rectangle([cx0 - w * 0.01, y + h * 0.24, cx0 + w * 0.08, y + h * 0.28],
                    fill=(240, 236, 224))
    # pediment
    d.polygon([(x + w * 0.08, y + h * 0.24), (x + w * 0.92, y + h * 0.24),
               (x + w * 0.50, y + h * 0.06)], fill=(255, 253, 246),
              outline=(150, 144, 128))
    d.ellipse([x + w * 0.46, y + h * 0.12, x + w * 0.54, y + h * 0.20],
              fill=(201, 162, 39))
    # gavel in front
    gx, gy = x + w * 0.62, y + h * 0.86
    d.line([gx, gy, gx + w * 0.14, gy - h * 0.08], fill=(120, 82, 40), width=3)
    d.rectangle([gx + w * 0.10, gy - h * 0.13, gx + w * 0.20, gy - h * 0.03],
                fill=(90, 60, 28))
    if flag == "chip":
        # small chip motif on the steps: dark square, pins, red flower mark
        cx0, cy0 = x + w * 0.10, y + h * 0.60
        s = h * 0.16
        d.rectangle([cx0, cy0, cx0 + s, cy0 + s], fill=(24, 24, 24))
        for i in range(3):
            d.line([cx0 - 3, cy0 + s * (0.25 + i * 0.25),
                    cx0, cy0 + s * (0.25 + i * 0.25)], fill=(150, 150, 150),
                   width=1)
            d.line([cx0 + s, cy0 + s * (0.25 + i * 0.25),
                    cx0 + s + 3, cy0 + s * (0.25 + i * 0.25)],
                   fill=(150, 150, 150), width=1)
        d.ellipse([cx0 + s * 0.3, cy0 + s * 0.3, cx0 + s * 0.7, cy0 + s * 0.7],
                  fill=(178, 52, 36))
    elif flag == "fr":
        # French tricolour above the pediment
        fx, fy = x + w * 0.44, y + h * 0.005
        for i, c in enumerate(((0, 85, 164), (255, 255, 255), (239, 65, 53))):
            d.rectangle([fx + w * i * 0.04, fy, fx + w * (i + 1) * 0.04,
                         fy + h * 0.05], fill=c)


def art_chart(d, x, y, w, h):
    """Panel 8: rising confidence chart with coins."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 244, 238))
    # bars ascending
    bars = [0.22, 0.34, 0.30, 0.46, 0.58, 0.72]
    for i, bh in enumerate(bars):
        bx = x + w * (0.08 + i * 0.15)
        d.rectangle([bx, y + h * (0.86 - bh), bx + w * 0.11, y + h * 0.86],
                    fill=(30, 120, 70) if i == len(bars) - 1 else (90, 160, 120))
    # arrow line up
    pts = [(x + w * (0.10 + i * 0.15), y + h * (0.80 - bh)) for i, bh in enumerate(bars)]
    d.line(pts, fill=(178, 52, 36), width=3)
    d.polygon([(pts[-1][0] + 8, pts[-1][1] - 4), (pts[-1][0] - 2, pts[-1][1] - 10),
               (pts[-1][0] - 2, pts[-1][1] + 2)], fill=(178, 52, 36))
    # gold coins
    for cx, cy in ((0.82, 0.22), (0.90, 0.34)):
        d.ellipse([x + w * cx, y + h * cy, x + w * (cx + 0.10), y + h * (cy + 0.16)],
                  fill=(232, 196, 90), outline=(178, 138, 30), width=2)
        d.text((x + w * (cx + 0.03), y + h * (cy + 0.02)), "$",
               font=F(SANSB, max(9, int(h * 0.11))), fill=(140, 105, 20))


def art_trophy(d, x, y, w, h):
    """Panel 10: gold AFCON trophy on a green pitch, confetti."""
    d.rectangle([x, y, x + w, y + h], fill=(46, 125, 70))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(34, 96, 54))
    # confetti
    for i, (cx, cy, c) in enumerate(((0.10, 0.12, (232, 196, 90)),
                                     (0.22, 0.08, (255, 255, 255)),
                                     (0.80, 0.10, (239, 65, 53)),
                                     (0.88, 0.22, (232, 196, 90)),
                                     (0.06, 0.30, (239, 65, 53)))):
        d.rectangle([x + w * cx, y + h * cy, x + w * (cx + 0.03),
                     y + h * (cy + 0.04)], fill=c)
    # trophy cup
    cx = x + w * 0.50
    top, mid, bot = y + h * 0.14, y + h * 0.52, y + h * 0.72
    d.polygon([(cx - w * 0.20, top), (cx + w * 0.20, top),
               (cx + w * 0.12, mid), (cx - w * 0.12, mid)], fill=(232, 196, 90),
              outline=(178, 138, 30), width=2)
    d.arc([cx - w * 0.30, top, cx - w * 0.08, top + h * 0.22], 90, 270,
          fill=(232, 196, 90), width=4)
    d.arc([cx + w * 0.08, top, cx + w * 0.30, top + h * 0.22], 270, 90,
          fill=(232, 196, 90), width=4)
    d.rectangle([cx - w * 0.02, mid, cx + w * 0.02, bot], fill=(232, 196, 90))
    d.rectangle([cx - w * 0.10, bot, cx + w * 0.10, bot + h * 0.06],
                fill=(201, 162, 39))
    # ribbon in Senegal colours
    for i, c in enumerate(((0, 120, 70), (255, 220, 60), (220, 40, 40))):
        d.rectangle([x + w * (0.14 + i * 0.05), y + h * 0.86,
                     x + w * (0.19 + i * 0.05), y + h * 0.96], fill=c)


def art_bank(d, x, y, w, h):
    """Panel 11: bank building with a blue arc, Venezuelan stripe."""
    d.rectangle([x, y, x + w, y + h], fill=(222, 234, 244))
    # blue arc (Citi-style)
    d.arc([x + w * 0.22, y - h * 0.30, x + w * 0.78, y + h * 0.42], 180, 360,
          fill=(0, 85, 164), width=5)
    # bank building
    d.rectangle([x + w * 0.18, y + h * 0.34, x + w * 0.82, y + h * 0.84],
                fill=(255, 253, 246), outline=(150, 150, 150), width=1)
    d.polygon([(x + w * 0.14, y + h * 0.34), (x + w * 0.86, y + h * 0.34),
               (x + w * 0.50, y + h * 0.18)], fill=(240, 236, 224))
    for i in range(3):
        cx0 = x + w * (0.26 + i * 0.20)
        d.rectangle([cx0, y + h * 0.42, cx0 + w * 0.08, y + h * 0.84],
                    fill=(200, 196, 184))
    # Venezuelan tricolour stripe at the base
    for i, c in enumerate(((255, 204, 0), (0, 85, 164), (220, 40, 40))):
        d.rectangle([x + w * 0.18, y + h * (0.86 + i * 0.03),
                     x + w * 0.82, y + h * (0.89 + i * 0.03)], fill=c)


def art_pharmacy(d, x, y, w, h):
    """Panel 12: green pharmacy cross, shelf with bottles and gaps."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 244, 240))
    # green cross sign
    cx, cy, s = x + w * 0.50, y + h * 0.22, h * 0.16
    d.rectangle([cx - s * 0.28, cy - s, cx + s * 0.28, cy + s], fill=(0, 140, 70))
    d.rectangle([cx - s, cy - s * 0.28, cx + s, cy + s * 0.28], fill=(0, 140, 70))
    # shelf
    d.rectangle([x + w * 0.08, y + h * 0.58, x + w * 0.92, y + h * 0.62],
                fill=(150, 120, 80))
    d.rectangle([x + w * 0.08, y + h * 0.80, x + w * 0.92, y + h * 0.84],
                fill=(150, 120, 80))
    # bottles, with empty gaps
    for i, (bx, bh, col) in enumerate(((0.12, 0.16, (31, 78, 121)),
                                       (0.24, 0.12, (178, 52, 36)),
                                       (0.52, 0.15, (30, 91, 60)),
                                       (0.64, 0.11, (201, 162, 39)),
                                       (0.78, 0.14, (31, 78, 121)))):
        d.rectangle([x + w * bx, y + h * (0.58 - bh), x + w * (bx + 0.08),
                     y + h * 0.58], fill=col)
        d.rectangle([x + w * (bx + 0.02), y + h * (0.58 - bh - 0.04),
                     x + w * (bx + 0.06), y + h * (0.58 - bh)], fill=(255, 255, 255))
    # gap markers: dashed empty spots
    for bx in (0.38, 0.86):
        for k in range(3):
            d.line([x + w * bx, y + h * (0.50 + k * 0.03),
                    x + w * (bx + 0.06), y + h * (0.50 + k * 0.03)],
                   fill=(180, 60, 40), width=2)
    # capsule
    d.ellipse([x + w * 0.40, y + h * 0.88, x + w * 0.52, y + h * 0.94],
              fill=(178, 52, 36))
    d.ellipse([x + w * 0.46, y + h * 0.88, x + w * 0.52, y + h * 0.94],
              fill=(255, 255, 255))


def art_congo(d, x, y, w, h):
    """Panel 13: green hills, road, convoy pulling back with dust."""
    d.rectangle([x, y, x + w, y + h * 0.50], fill=(207, 232, 245))
    _sun(d, x, y, w, h, 0.85, 0.14, 0.09)
    _cloud(d, x, y, w, h, 0.10, 0.08, 0.18)
    d.polygon([(x, y + h * 0.50), (x + w * 0.35, y + h * 0.30),
               (x + w * 0.70, y + h * 0.50)], fill=(90, 150, 90))
    d.polygon([(x + w * 0.30, y + h * 0.50), (x + w * 0.65, y + h * 0.34),
               (x + w, y + h * 0.50)], fill=(70, 130, 75))
    d.rectangle([x, y + h * 0.50, x + w, y + h], fill=(120, 160, 90))
    # road
    d.polygon([(x + w * 0.30, y + h), (x + w * 0.55, y + h * 0.52),
               (x + w * 0.68, y + h * 0.52), (x + w * 0.55, y + h)],
              fill=(150, 130, 100))
    # convoy trucks heading away (small, up the road)
    for i, (tx, ty, s) in enumerate(((0.52, 0.62, 0.10), (0.44, 0.74, 0.13),
                                     (0.36, 0.86, 0.16))):
        d.rectangle([x + w * tx, y + h * ty, x + w * (tx + s),
                     y + h * (ty + s * 0.55)], fill=(90, 100, 90))
        d.rectangle([x + w * (tx + s * 0.65), y + h * (ty - s * 0.18),
                     x + w * (tx + s), y + h * ty], fill=(120, 125, 120))
        d.ellipse([x + w * (tx + s * 0.15), y + h * (ty + s * 0.55),
                   x + w * (tx + s * 0.35), y + h * (ty + s * 0.75)],
                  fill=(40, 40, 40))
        d.ellipse([x + w * (tx + s * 0.65), y + h * (ty + s * 0.55),
                   x + w * (tx + s * 0.85), y + h * (ty + s * 0.75)],
                  fill=(40, 40, 40))
    # dust puffs behind the convoy
    for dx, dy, dr in ((0.30, 0.88, 0.05), (0.38, 0.92, 0.06), (0.46, 0.86, 0.04)):
        d.ellipse([x + w * (dx - dr), y + h * (dy - dr),
                   x + w * (dx + dr), y + h * (dy + dr)], fill=(220, 205, 170))
    # tents on the hill
    for tx in (0.10, 0.22):
        d.polygon([(x + w * tx, y + h * 0.52), (x + w * (tx + 0.05), y + h * 0.44),
                   (x + w * (tx + 0.10), y + h * 0.52)], fill=(240, 235, 220))


ART = {
    "ship": art_ship, "tower": art_tower, "oil": art_oil,
    "sanction": art_sanction, "tariff": art_tariff, "outage": art_outage,
    "court": lambda d, x, y, w, h: art_court(d, x, y, w, h, flag="chip"),
    "trial": lambda d, x, y, w, h: art_court(d, x, y, w, h, flag="fr"),
    "chart": art_chart, "trophy": art_trophy, "bank": art_bank,
    "pharmacy": art_pharmacy, "congo": art_congo,
}


# ---- layout ----

def draw_masthead(d):
    d.rectangle([0, 0, W, 98], fill=NAVY)
    d.text((12, 10), "THE WORLD IN ONE DAY", font=F(SANSB, 14),
           fill=(255, 255, 255))
    right = "MERIDIAN EDITION"
    rf = F(SANSB, 14)
    d.text((W - 12 - d.textlength(right, font=rf), 10), right, font=rf,
           fill=GOLD_L)
    title = "Wednesday 25 November 2026"
    tf = fit_font(SERIFB, title, 44, W - 24, d)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 24), title, font=tf, fill=(255, 255, 255))
    sub = "31 STORIES  \u00b7  7 REGIONS  \u00b7  ALL FROM THIS ONE DAY"
    sf = F(SANSB, 13)
    sw = d.textlength(sub, font=sf)
    d.text(((W - sw) / 2, 80), sub, font=sf, fill=(232, 228, 216))
    d.rectangle([0, 96, W, 98], fill=GOLD)


def draw_kicker(d):
    d.rectangle([0, 98, W, 128], fill=VERM)
    k = ("Zelenskiy confirms ship strike   \u00b7   Houthis hit Riyadh tower "
         "again   \u00b7   Britain sanctions Houthis")
    kf = fit_font(SANSB, k, 17, W - 24, d)
    kw = d.textlength(k, font=kf)
    d.text(((W - kw) / 2, 106), k, font=kf, fill=(255, 255, 255))


def draw_chips(d):
    f = F(SANSB, 12)
    parts = []
    total = 0
    for name, count, col in CHIPS:
        t = "%s %d" % (name, count)
        w = int(d.textlength(t, font=f)) + 24
        parts.append((t, w, col))
        total += w + 8
    total -= 8
    x = (W - total) / 2
    y = 130
    for t, w, col in parts:
        d.rounded_rectangle([x, y, x + w, y + 22], radius=5, fill=col)
        tw = d.textlength(t, font=f)
        d.text((x + (w - tw) / 2, y + 4), t, font=f, fill=(255, 255, 255))
        x += w + 8


def draw_utc(d):
    d.rectangle([0, 156, W, 190], fill=NAVY)
    d.text((12, 162), "THE DAY IN UTC", font=F(SANSB, 12), fill=GOLD_L)
    tf = F(SANSB, 11)
    xf = F(SANS, 11)
    for row, yy in enumerate((160, 174)):
        x = 148
        for j, (tm, txt) in enumerate(UTC_ROWS[row]):
            d.text((x, yy), tm, font=tf, fill=GOLD_L)
            x += d.textlength(tm, font=tf) + 6
            d.text((x, yy), txt, font=xf, fill=(255, 255, 255))
            x += d.textlength(txt, font=xf) + 10
            if j < len(UTC_ROWS[row]) - 1:
                d.text((x, yy), "\u00b7", font=xf, fill=GOLD_L)
                x += 14


def draw_panel(d, p, x, y, w, h, lead):
    n, place, region, topic, head, body, src, badge_lbl, art = p
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=LINE, width=1)
    ah = 108 if lead else 50
    ART[art](d, x + 1, y + 1, w - 2, ah - 1)
    d.rectangle([x, y + ah, x + w, y + ah + 2], fill=VERM)
    # number badge over the art, verification badge top-right
    num_badge(d, x + 18, y + 18, n, r=13 if lead else 11)
    bf = F(SANSB, 9)
    bw = int(d.textlength(badge_lbl, font=bf)) + 12
    badge(d, x + w - 8 - bw, y + 8, badge_lbl)
    inner = w - 16
    ky = y + ah + 8
    kick = "%s \u00b7 %s \u2014 %s" % (place, region, topic)
    kf = fit_font(SANSB, kick, 11 if lead else 9, inner, d)
    d.text((x + 8, ky), kick, font=kf, fill=VERM)
    hy = ky + (16 if lead else 12)
    hf = F(SERIFB, 19 if lead else 14)
    hl = wrap(d, head, hf, inner)
    max_hl = 2 if lead else 3
    if len(hl) > max_hl:
        hl = hl[:max_hl]
        hl[-1] = hl[-1].rsplit(" ", 1)[0] + " \u2026"
    hy = text_lines(d, x + 8, hy, hl, hf, INK, leading=21 if lead else 15)
    sy = hy + (4 if lead else 3)
    sf = F(SANS, 11 if lead else 9)
    sl = wrap(d, body, sf, inner)
    max_sl = 2
    if len(sl) > max_sl:
        sl = sl[:max_sl]
        sl[-1] = sl[-1].rsplit(" ", 1)[0] + " \u2026"
    text_lines(d, x + 8, sy, sl, sf, (52, 52, 52), leading=12 if lead else 10)
    # source credit, bottom-left of the card
    srcf = F(SANSI, 9 if lead else 8)
    d.text((x + 8, y + h - 11), src, font=srcf, fill=GREY)


def draw_numbers(d):
    d.rectangle([0, 414, W, 472], fill=(238, 231, 214))
    d.rectangle([0, 414, W, 416], fill=VERM)
    d.rectangle([0, 470, W, 472], fill=VERM)
    lf = F(SANSB, 13)
    d.text((12, 426), "THE DAY", font=lf, fill=NAVY)
    d.text((12, 444), "IN NUMBERS", font=lf, fill=NAVY)
    d.line([148, 424, 148, 462], fill=LINE, width=1)
    cell_w = (W - 160 - 8) / 5
    for i, (num, label) in enumerate(NUMBERS):
        cx = 160 + i * cell_w
        nf = F(SERIFB, 34)
        d.text((cx + 8, 422), num, font=nf, fill=VERM)
        lab = wrap(d, label, F(SANS, 10), cell_w - 16)
        text_lines(d, cx + 8, 456, lab[:2], F(SANS, 10), GREY, leading=11)


def draw_also(d):
    d.rectangle([0, 796, W, 814], fill=NAVY)
    d.text((12, 800), "ALSO ON WEDNESDAY 25 NOVEMBER  \u2014  18 MORE STORIES",
           font=F(SANSB, 12), fill=(255, 255, 255))
    col_w = 500
    for col in range(2):
        items = ALSO[col * 9:(col + 1) * 9]
        x0 = 8 + col * 508
        for i, (n, head, src, blabel) in enumerate(items):
            yy = 818 + i * 10.4
            nf = F(SANSB, 9)
            d.text((x0, yy), "%d" % n, font=nf, fill=VERM)
            hx = x0 + 20
            hf = F(SANS, 9)
            txt = "%s \u2014 %s" % (head, src)
            # shrink until it fits before the badge
            bf = F(SANSB, 8)
            bw = int(d.textlength(blabel, font=bf)) + 10
            avail = col_w - 20 - bw - 8
            while hf.size > 7 and d.textlength(txt, font=hf) > avail:
                hf = F(SANS, hf.size - 1)
            d.text((hx, yy), txt, font=hf, fill=INK)
            bx = x0 + col_w - bw
            d.rounded_rectangle([bx, yy, bx + bw, yy + 10], radius=2,
                                fill=BADGE_FILL[blabel])
            d.text((bx + 5, yy + 1), blabel, font=bf, fill=(255, 255, 255))


# dotted world map: continents as ellipses in lon/lat space
LAND = [
    (-100, 48, 32, 18), (-85, 15, 12, 7), (-60, -12, 14, 20),
    (-42, 74, 10, 6), (12, 52, 16, 10), (18, 4, 18, 26),
    (95, 50, 45, 18), (105, 12, 12, 10), (78, 21, 8, 10),
    (134, -25, 14, 9),
]

# pins: (n, lon, lat, dx, dy) — dx/dy nudge pins that would collide
PINS = [
    (1, 24.0, 60.0, 0, 0), (2, 46.7, 24.7, 4, 5), (3, 44.4, 33.3, -6, -4),
    (4, -0.1, 51.5, -5, 0), (5, -77.0, 38.9, 0, 0), (6, -122.1, 47.7, 0, 0),
    (7, -74.0, 40.7, 0, 0), (9, 2.35, 48.85, 8, 0), (10, -17.5, 14.7, 0, 0),
    (11, -66.9, 10.5, 0, 0), (12, 51.4, 35.7, 10, 0), (13, 29.2, -1.7, 0, 0),
]


def draw_map(d):
    mx, my, mw, mh = 8, 918, 492, 82
    d.rectangle([mx, my - 6, mx + mw, my + mh], fill=PAPER, outline=LINE,
                width=1)
    d.text((mx + 6, my - 4), "WHERE IT HAPPENED", font=F(SANSB, 11), fill=NAVY)
    d.text((mx + 150, my - 4), "pins = story numbers", font=F(SANSI, 9),
           fill=GREY)

    def to_xy(lon, lat):
        return (mx + (lon + 180) / 360 * mw, my + (90 - lat) / 150 * mh)

    gy = my + 8
    while gy < my + mh - 2:
        gx = mx + 4
        while gx < mx + mw - 2:
            lon = (gx - mx) / mw * 360 - 180
            lat = 90 - (gy - my) / mh * 150
            inside = False
            for (clon, clat, rx, ry) in LAND:
                if ((lon - clon) / rx) ** 2 + ((lat - clat) / ry) ** 2 <= 1:
                    inside = True
                    break
            if inside:
                d.ellipse([gx - 1.5, gy - 1.5, gx + 1.5, gy + 1.5],
                          fill=(160, 158, 150))
            gx += 6
        gy += 6
    # Washington hosts both 5 and 8
    wx, wy = to_xy(-77.0, 38.9)
    d.ellipse([wx - 9, wy - 8, wx + 9, wy + 8], fill=VERM,
              outline=(255, 255, 255), width=1)
    tf = F(SANSB, 8)
    d.text((wx - 6, wy - 5), "5\u00b78", font=tf, fill=(255, 255, 255))
    for (n, lon, lat, dx, dy) in PINS:
        px, py = to_xy(lon, lat)
        px += dx
        py += dy
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=VERM,
                  outline=(255, 255, 255), width=1)
        tf = F(SANSB, 9)
        t = str(n)
        tw = d.textlength(t, font=tf)
        d.text((px - tw / 2, py - 5), t, font=tf, fill=(255, 255, 255))


def draw_datecheck(d):
    x, y, w, h = 508, 912, 508, 88
    d.rectangle([x, y, x + w, y + h], fill=(253, 240, 232),
                outline=VERM, width=2)
    px = x + 8
    d.text((px, y + 4), "DATE CHECK", font=F(SANSB, 11), fill=VERM)
    yy = y + 18
    yy = text_lines(d, px, yy,
                    ["Every story here happened, or was first reported, on "
                     "Wednesday 25 November 2026."],
                    F(SANS, 9), INK, leading=11)
    yy += 2
    d.text((px, yy), "Left out \u2014 earlier days: ", font=F(SANSB, 9),
           fill=INK)
    lx = px + d.textlength("Left out \u2014 earlier days: ", font=F(SANSB, 9))
    excl = wrap(d, EXCLUDED, F(SANS, 9), w - 16 - (lx - px))
    yy = text_lines(d, lx, yy, excl, F(SANS, 9), INK, leading=10)
    yy += 2
    how = ("HOW SURE: REPORTED = carried by the day\u2019s wires or officials "
           "\u00b7 CLAIM = one side\u2019s account, labelled as such \u00b7 "
           "CONFIRMED = two or more outlets \u00b7 OFFICIAL = on the record")
    yy = text_lines(d, px, yy, wrap(d, how, F(SANS, 8), w - 16),
                    F(SANS, 8), GREY, leading=10)


def draw_footer(d):
    f = F(SANS, 8)
    line = ("Sources: Reuters \u00b7 AP \u00b7 Arab News \u00b7 DW \u00b7 Bloomberg "
            "\u00b7 Starlit Daily \u00b7 Jagran Josh \u00b7 Landmine Monitor "
            "\u00b7 Gaza Interior Ministry \u00b7 Fiji Govt   |   Markets, latest "
            "close: NASDAQ \u22121.9% \u00b7 S&P 500 \u22120.5% \u00b7 DOW +0.9% "
            "\u00b7 Gold $3,544")
    d.text((8, 1006), line, font=f, fill=GREY)


def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_kicker(d)
    draw_chips(d)
    draw_utc(d)
    # lead row: 3 tall panels
    for i, p in enumerate(PANELS[:3]):
        draw_panel(d, p, 12 + i * 336, 194, 328, 216, lead=True)
    draw_numbers(d)
    # medium rows: panels 4-8, then 9-13
    for row, y0 in enumerate((476, 636)):
        for j, p in enumerate(PANELS[3 + row * 5:8 + row * 5]):
            draw_panel(d, p, 8 + j * 203, y0, 195, 156, lead=False)
    draw_also(d)
    draw_map(d)
    draw_datecheck(d)
    draw_footer(d)
    img.save(OUT, "PNG")
    return OUT


if __name__ == "__main__":
    print(render())
