#!/usr/bin/env python3
"""Draw the 6 December 2026 world news as a nautical ship's log.

Parchment tide chart: masthead, four lead headlines, a schematic world
chart with a compass rose, and 44 numbered log entries across six
continents. All facts come from the verified research notes for the day;
no figure is invented. Output: entry.png, 1024x1024, under 1 MiB.
"""
import math
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

PARCH = (242, 231, 205)
PARCH_DARK = (228, 213, 178)
INK = (28, 43, 58)          # deep navy ink
INK_SOFT = (64, 78, 92)
RED = (163, 51, 39)         # signal red
TEAL = (36, 96, 102)
SAND = (214, 196, 152)
SEA = (168, 196, 188)
LAND = (196, 188, 138)
LAND_LINE = (120, 110, 70)
GOLD = (176, 132, 52)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)


SERIF = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF_R = lambda s: font("DejaVuSerif.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
MONO = lambda s: font("DejaVuSansMono.ttf", s)
MONO_B = lambda s: font("DejaVuSansMono-Bold.ttf", s)


# (number, region key, headline) -- every fact verified in research.md
# Regions: ME Middle East/West Asia, EU Europe, AF Africa,
#          AP Asia/Pacific, OC Oceania, NA North America, SA South America
ENTRIES = [
    ("01", "ME", "F-16 down near Strait of Hormuz; pilot ejected, rescued"),
    ("02", "AF", "Gambia votes with marbles - Barrow 49.04% in early count"),
    ("03", "ME", "Eisenkot deadline: tell Herzog by tonight; bloc 48 of 61"),
    ("04", "AP", "Hadjar maiden F1 pole, 1:23.956 - Abu Dhabi GP finale"),
    ("05", "ME", "Reko Diq mine attack in Pakistan: 8 workers dead"),
    ("06", "ME", "Lebanon: 80+ security personnel hurt in protests"),
    ("07", "ME", "IDF kills two Hamas operatives in Gaza"),
    ("08", "ME", "Gaza floods swamp tent camps"),
    ("09", "ME", "Al-Sharaa describes a new Syria at Doha Forum"),
    ("10", "ME", "UK spy chief warns of a new era of \u201cunpeace\u201d"),
    ("11", "ME", "Iran and Saudi foreign ministers meet in Doha"),
    ("12", "ME", "Iran defends crackdown; CIA: no oil revenue by month end"),
    ("13", "EU", "Spain: PP wins election; Sanchez resigns as party leader"),
    ("14", "EU", "Greece tax site briefly offline after cyber-attack"),
    ("15", "EU", "France to halve Russian tourist visas in 2027"),
    ("16", "EU", "Sweden: Nobel Week Lights, 19 installations"),
    ("17", "EU", "Czech devils join the St Nicholas tradition"),
    ("18", "EU", "Albania probes ex-defence minister for corruption"),
    ("19", "EU", "Canadian PM to receive Charlemagne Prize"),
    ("20", "EU", "Europe\u2019s carmakers scramble to scale back"),
    ("21", "EU", "Chelsea beat 10-man Liverpool 3-0"),
    ("22", "AF", "Nigeria: dozens killed in Plateau state raids"),
    ("23", "AF", "DR Congo: fighting nears Uvira; takeover fears"),
    ("24", "AF", "Uganda hands EASF chairmanship to Sudan"),
    ("25", "AF", "South Africa confirms 2 nationals dead in Reko Diq"),
    ("26", "AF", "Gambia turnout falls from 89% (2021) to 69%"),
    ("27", "AP", "China tunnel fire in Fujian: 26 killed"),
    ("28", "AP", "China tests satellite-based missile interception"),
    ("29", "NA", "TSMC breaks ground on 5th Arizona fab; Trump attends"),
    ("30", "NA", "Nvidia delays 10-Q filing over control weaknesses"),
    ("31", "AP", "Taiwan Premier refuses countersignature, 11th time"),
    ("32", "AP", "India RBI raises repo rate 50bp to 6%"),
    ("33", "AP", "India\u2019s mehndi joins UNESCO heritage list"),
    ("34", "AP", "Kim Jong Un state visit to China; Kim-Xi talks"),
    ("35", "AP", "Japan leads day one of Tokyo Grand Slam judo"),
    ("36", "OC", "Surfer dies in shark attack, eastern Australia"),
    ("37", "OC", "Australia weighs scrapping rail loop; Albanese eyes 2028"),
    ("38", "NA", "US executes Fort Hood attacker - first since 1961"),
    ("39", "NA", "Trump names Waltz press secretary from January"),
    ("40", "NA", "Bitcoin falls below $42,000, first time in three years"),
    ("41", "NA", "US payrolls fell 6,000 in November"),
    ("42", "NA", "SpaceX launches classified spy satellites"),
    ("43", "SA", "Ecuador: El Nino rains kill 34; emergencies declared"),
    ("44", "SA", "Lima gas workers uncover two pre-Hispanic tombs"),
]

REGION_COLOR = {
    "ME": (163, 51, 39),    # signal red
    "EU": (36, 96, 102),    # teal
    "AF": (176, 132, 52),   # gold
    "AP": (84, 84, 150),    # indigo
    "OC": (46, 125, 80),    # sea green
    "NA": (28, 43, 58),     # navy
    "SA": (150, 84, 60),    # terracotta
}
REGION_NAME = {
    "ME": "MIDDLE EAST", "EU": "EUROPE", "AF": "AFRICA",
    "AP": "ASIA", "OC": "OCEANIA", "NA": "N. AMERICA", "SA": "S. AMERICA",
}
REGION_ORDER = ["ME", "EU", "AF", "AP", "OC", "NA", "SA"]


def wrap(draw, text, fnt, width):
    """Greedy word wrap to a pixel width; returns list of lines."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def compass_rose(draw, cx, cy, r):
    """Eight-point compass rose with N/E/S/W labels."""
    for k in range(8):
        ang = math.radians(k * 45 - 90)
        long_r = r if k % 2 == 0 else r * 0.55
        x2, y2 = cx + long_r * math.cos(ang), cy + long_r * math.sin(ang)
        x3, y3 = cx + (r * 0.18) * math.cos(ang + math.radians(90)), \
            cy + (r * 0.18) * math.sin(ang + math.radians(90))
        x4, y4 = cx + (r * 0.18) * math.cos(ang - math.radians(90)), \
            cy + (r * 0.18) * math.sin(ang - math.radians(90))
        col = RED if k == 0 else (INK if k % 2 == 0 else INK_SOFT)
        draw.polygon([(x2, y2), (x3, y3), (x4, y4)], fill=col)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=2)
    draw.ellipse([cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62],
                 outline=INK_SOFT, width=1)
    f = SANS_B(13)
    for label, dx, dy in (("N", 0, -r - 18), ("S", 0, r + 4),
                          ("E", r + 5, -7), ("W", -r - 15, -7)):
        draw.text((cx + dx, cy + dy), label, font=f, fill=INK)


def draw_map(draw):
    """Schematic world chart: graticule, stylised continents, lead dots."""
    x0, y0, x1, y1 = 30, 208, 748, 322
    draw.rectangle([x0, y0, x1, y1], fill=SEA, outline=INK, width=2)
    for gx in range(x0 + 60, x1, 60):  # longitude lines
        draw.line([(gx, y0), (gx, y1)], fill=(255, 255, 255), width=1)
    for gy in range(y0 + 28, y1, 28):  # latitude lines
        draw.line([(x0, gy), (x1, gy)], fill=(255, 255, 255), width=1)
    # Stylised continents (schematic, not to scale)
    continents = [
        [(52, 240), (95, 222), (150, 224), (196, 240), (210, 266),
         (178, 284), (150, 276), (120, 292), (86, 280), (58, 262)],   # N America
        [(196, 292), (238, 280), (262, 296), (244, 318), (214, 314),
         (196, 300)],                                                  # S America
        [(392, 216), (430, 208), (468, 216), (472, 236), (440, 244),
         (404, 238)],                                                  # Europe
        [(398, 248), (452, 244), (486, 262), (478, 300), (440, 316),
         (410, 292), (394, 268)],                                      # Africa
        [(480, 210), (560, 204), (648, 212), (700, 236), (688, 262),
         (620, 268), (560, 252), (500, 240), (478, 224)],              # Asia
        [(660, 292), (706, 288), (724, 302), (690, 314), (664, 306)],  # Oceania
    ]
    for poly in continents:
        draw.polygon(poly, fill=LAND, outline=LAND_LINE, width=2)
    # Region labels on the chart
    lab = SANS_B(10)
    for txt, (lx, ly) in (("N. AMERICA", (76, 238)), ("S. AMERICA", (266, 298)),
                          ("EUROPE", (404, 220)), ("AFRICA", (408, 302)),
                          ("ASIA", (572, 228)), ("OCEANIA", (664, 296))):
        draw.text((lx, ly), txt, font=lab, fill=(90, 80, 50))
    # Lead-story dots with numbers, joined by a dotted route
    dots = [(150, 258, "1"), (432, 286, "2"), (470, 228, "3"), (640, 252, "4")]
    for i in range(len(dots) - 1):
        x_a, y_a, _ = dots[i]
        x_b, y_b, _ = dots[i + 1]
        steps = 26
        for s in range(steps):
            if s % 2 == 0:
                px = x_a + (x_b - x_a) * s / steps
                py = y_a + (y_b - y_a) * s / steps
                draw.ellipse([px - 1, py - 1, px + 1, py + 1], fill=RED)
    for (dx, dy, num) in dots:
        draw.ellipse([dx - 9, dy - 9, dx + 9, dy + 9], fill=RED,
                     outline=(255, 255, 255), width=2)
        draw.text((dx - 4, dy - 7), num, font=SANS_B(11), fill=(255, 255, 255))
    draw.text((x0 + 6, y0 + 4), "CHART OF THE DAY  ·  6 DEC 2026",
              font=MONO_B(10), fill=INK_SOFT)


def main():
    img = Image.new("RGB", (W, H), PARCH)
    draw = ImageDraw.Draw(img)

    # --- parchment speckle (fixed seed: deterministic output) ---
    rnd = random.Random(20261206)
    for _ in range(2600):
        x, y = rnd.randrange(W), rnd.randrange(H)
        shade = rnd.choice([PARCH_DARK, SAND])
        draw.point((x, y), fill=shade)

    # --- double border frame ---
    draw.rectangle([8, 8, W - 9, H - 9], outline=INK, width=3)
    draw.rectangle([16, 16, W - 17, H - 17], outline=GOLD, width=1)

    # --- masthead ---
    draw.text((34, 26), "SHIP'S LOG", font=SERIF(46), fill=INK)
    draw.text((34, 78), "SUNDAY  6  DECEMBER  2026", font=SERIF(30), fill=RED)
    draw.text((34, 118),
              "THE WORLD IN ONE DAY  ·  44 LOG ENTRIES  ·  6 CONTINENTS",
              font=MONO_B(14), fill=INK_SOFT)
    draw.line([(34, 146), (990, 146)], fill=INK, width=2)
    draw.line([(34, 150), (990, 150)], fill=GOLD, width=1)
    # small anchor mark beside the masthead
    ax, ay = 952, 58
    draw.ellipse([ax - 12, ay - 30, ax + 12, ay - 6], outline=INK, width=3)
    draw.line([(ax, ay - 6), (ax, ay + 34)], fill=INK, width=3)
    draw.line([(ax - 22, ay + 10), (ax + 22, ay + 10)], fill=INK, width=3)
    draw.line([(ax - 22, ay + 10), (ax - 14, ay + 30)], fill=INK, width=3)
    draw.line([(ax + 22, ay + 10), (ax + 14, ay + 30)], fill=INK, width=3)

    # --- lead headlines: four boxed entries ---
    lead_titles = [
        ("01", "F-16 DOWN NEAR HORMUZ", "Pilot ejected and rescued;"),
        ("02", "GAMBIA VOTES WITH MARBLES", "Barrow 49.04% in early count"),
        ("03", "EISENKOT MIDNIGHT DEADLINE", "Must tell Herzog tonight; 48/61"),
        ("04", "HADJAR MAIDEN F1 POLE", "1:23.956 at Abu Dhabi finale"),
    ]
    bx, bw, gap = 30, 228, 8
    for i, (num, title, sub) in enumerate(lead_titles):
        x = bx + i * (bw + gap)
        draw.rectangle([x, 160, x + bw, 200], fill=(255, 250, 235),
                       outline=INK, width=1)
        draw.rectangle([x, 160, x + 34, 200], fill=RED)
        draw.text((x + 8, 168), num, font=SANS_B(17), fill=(255, 255, 255))
        draw.text((x + 40, 163), title, font=SANS_B(10), fill=INK)
        draw.text((x + 40, 180), sub, font=SANS(10), fill=INK_SOFT)

    # --- world chart + compass rose ---
    draw_map(draw)
    compass_rose(draw, 872, 266, 46)

    # --- region key ---
    draw.text((772, 208), "REGION KEY", font=MONO_B(10), fill=INK)
    for i, key in enumerate(REGION_ORDER):
        y = 224 + i * 15
        draw.rectangle([772, y, 784, y + 10], fill=REGION_COLOR[key])
        draw.text((790, y - 1), REGION_NAME[key], font=SANS(10), fill=INK)

    # --- log entries: two columns of 22 ---
    draw.text((30, 336), "THE DAY'S LOG  —  44 ENTRIES, IN ORDER OF THE WATCH",
              font=MONO_B(12), fill=INK)
    draw.line([(30, 356), (994, 356)], fill=GOLD, width=1)
    col_x = [30, 524]
    row_h, top = 26, 364
    for idx, (num, region, text) in enumerate(ENTRIES):
        col = idx // 22
        row = idx % 22
        x = col_x[col]
        y = top + row * row_h
        draw.rectangle([x, y + 3, x + 20, y + 15], fill=REGION_COLOR[region])
        draw.text((x + 3, y + 2), num, font=MONO_B(10), fill=(255, 255, 255))
        fnt = SANS(13)
        # shrink the font until the line fits its column
        while draw.textlength(text, font=fnt) > 420 and fnt.size > 10:
            fnt = SANS(fnt.size - 1)
        draw.text((x + 48, y + 1), text, font=fnt, fill=INK)
        draw.line([(x, y + row_h - 5), (x + 470, y + row_h - 5)],
                  fill=(214, 196, 152), width=1)

    # --- tide / time strip + date check footer ---
    fy = 934
    draw.line([(30, fy), (994, fy)], fill=INK, width=2)
    draw.text((30, fy + 8), "TIDE & TIME", font=MONO_B(11), fill=INK)
    for h in range(25):
        x = 300 + h * 27
        tall = h % 6 == 0
        draw.line([(x, fy + 8), (x, fy + (22 if tall else 14))], fill=INK,
                  width=1 if not tall else 2)
        if tall:
            draw.text((x - 8, fy + 24), f"{h:02d}:00", font=MONO(8),
                      fill=INK_SOFT)
    draw.text((30, fy + 42),
              "DATE CHECK \u2713  SUNDAY 6 DECEMBER 2026  \u00b7  44 STORIES  \u00b7  6 CONTINENTS",
              font=SANS_B(12), fill=RED)
    draw.text((30, fy + 60),
              "Figures as reported on 5-6 Dec 2026. Log closed at midnight UTC.",
              font=SANS(10), fill=INK_SOFT)

    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} {img.size}")


if __name__ == "__main__":
    main()
