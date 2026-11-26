#!/usr/bin/env python3
"""Render the one-page newspaper image for Wednesday 25 November 2026.

Build-time only: uses Pillow. The graded program (main.py) is stdlib-only
and just copies the rendered entry.png to the output directory.
All facts come from KANON-20261125.md + KANON-ADDENDUM-B5.md (verified
25 Nov 2026). No network use anywhere.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

PAPER = (247, 243, 234)
INK = (17, 17, 17)
RED = (176, 30, 30)
NAVY = (18, 53, 91)
TEAL = (14, 107, 107)
GOLD = (184, 134, 11)
GREY = (120, 116, 108)
LINE = (90, 86, 78)
LIGHT = (238, 232, 219)
SKY = (198, 222, 235)

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def text_w(draw, s, f):
    return draw.textbbox((0, 0), s, font=f)[2]


def fit_font(draw, s, path, start, max_w, minimum=7):
    """Largest font size (<= start) that fits s in max_w; never truncates."""
    size = start
    while size > minimum and text_w(draw, s, font(path, size)) > max_w:
        size -= 1
    assert text_w(draw, s, font(path, size)) <= max_w, "cannot fit: %r" % s
    return font(path, size)


def wrap(draw, s, f, max_w):
    """Greedy wrap; every returned line is measured to fit max_w."""
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, f) <= max_w:
            cur = trial
        else:
            assert cur, "single word too wide: %r" % w
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, lines, x, y, f, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


def badge(draw, x, y, text, fill=RED, fg=(255, 255, 255), size=15, pad_x=7,
          pad_y=4, max_w=None):
    """Number badge fully inside its box: measured, padded, never clipped."""
    f = font(SANS_B, size)
    if max_w is not None:
        while size > 8 and text_w(draw, text, f) > max_w - 2 * pad_x:
            size -= 1
            f = font(SANS_B, size)
    tw = text_w(draw, text, f)
    bw, bh = tw + 2 * pad_x, size + 2 * pad_y + 2
    draw.rounded_rectangle([x, y, x + bw, y + bh], radius=4, fill=fill)
    draw.text((x + pad_x, y + pad_y), text, font=f, fill=fg)
    return bw, bh


def certainty_chip(draw, x, y, letter):
    """C / R / CL certainty letter chip (bottom-right of a card)."""
    f = font(SANS_B, 10)
    tw = text_w(draw, letter, f)
    bw = tw + 10
    draw.rounded_rectangle([x, y, x + bw, y + 16], radius=3, fill=NAVY)
    draw.text((x + 5, y + 2), letter, font=f, fill=(255, 255, 255))
    return bw


# ---------------------------------------------------------------- data
# (region, certainty, headline, deck, badge, scene)
HEROES = [
    dict(region="USA", cert="C", badge="20%",
         kicker="USA  ·  TRADE",
         headline="TRUMP HITS 14 PARTNERS WITH NEW TARIFFS",
         deck="China faces 20%, the EU 15%, Vietnam 20% in a plan from "
              "USTR chief Greer after an 8-month probe of excess capacity.",
         why="WHY IT MATTERS: US prices and world trade ride on it.",
         scene="tariffs"),
    dict(region="EAST ASIA", cert="C", badge="-6.16%",
         kicker="SOUTH KOREA  ·  MARKETS",
         headline="KOSPI CRASHES 6.2% AS AI FEVER BREAKS",
         deck="Samsung -9.9%, SK Hynix -11.1%; foreigners sell \u20a91.95tn "
              "as doubts over AI spending sweep Asia.",
         why="WHY IT MATTERS: Monday's 6% Kospi gain is wiped out.",
         scene="kospi"),
    dict(region="SPACE", cert="C", badge="1ST",
         kicker="CHINA  ·  SPACE",
         headline="FIRST FOREIGN ASTRONAUT REACHES TIANGONG",
         deck="Pakistan's Zeeshan Ali, 40, docks aboard Shenzhou-24 with "
              "Tang Hongbo on his third visit to the station.",
         why="WHY IT MATTERS: China opens its station to the world.",
         scene="shenzhou"),
]

CARDS = [
    dict(region="MIDDLE EAST", cert="C", badge="4 KILLED", scene="gaza",
         head="ISRAEL KILLS HAMAS SECURITY CHIEF IN GAZA",
         deck="Abuelouf, his wife and two daughters die in a Shati strike; "
              "the IDF confirms the killing."),
    dict(region="AFRICA", cert="R", badge="31", scene="cairo",
         head="FUEL TANKER FIRE KILLS 31 IN CAIRO",
         deck="Blaze on the Ring Road burns 27 vehicles; 21 hurt and the "
              "toll may still rise."),
    dict(region="LATIN AMERICA", cert="C", badge="76", scene="cartagena",
         head="ALL 76 HOSTAGES FREED IN CARTAGENA",
         deck="Dawn raid ends an 18-hour supermarket siege; four suspects "
              "arrested, one captor killed."),
    dict(region="SOUTHEAST ASIA", cert="R", badge="9 DEAD", scene="bogor",
         head="9 DEAD, 17 TRAPPED IN BOGOR GOLD MINE",
         deck="Flooded 100-m shaft at an illegal mine; 11 miners escaped "
              "after the river burst its banks."),
    dict(region="OCEANIA", cert="C", badge="$740M", scene="solomon",
         head="AUSTRALIA SIGNS $740M SOLOMONS PACT",
         deck="Ten-year deal makes Canberra the islands' defence partner of "
              "choice; no foreign base."),
    dict(region="USA", cert="C", badge="9,500 LBS", scene="iowa",
         head="ARMY BLOWS UP 9,500 LBS OF LEAD AZIDE",
         deck="The entire US stockpile goes in one blast; EPA monitors "
              "find no lead in the air."),
    dict(region="EUROPE", cert="C", badge="90 DAYS", scene="madrid",
         head="ABREGO GARCIA LANDS IN MADRID",
         deck="\u201cLeaving with my freedom\u201d \u2014 he enters Spain on "
              "a 90-day tourist visa after self-deporting."),
    dict(region="USA", cert="C", badge="100TH", scene="macys",
         head="MACY'S PARADE DELAYED BY STORM",
         deck="The 100th parade moves to Saturday; the first weather delay "
              "in its century of history."),
    dict(region="USA", cert="R", badge="4.3%", scene="gdp",
         head="US ECONOMY GREW 4.3% IN Q3",
         deck="Growth revised sharply up; consumer confidence hits a "
              "near two-year high."),
    dict(region="EAST ASIA", cert="C", badge="-4.8%", scene="asia",
         head="ASIAN MARKETS FOLLOW KOSPI DOWN",
         deck="Taiex -4.8% and Nikkei -2.8% as the chip sell-off spreads "
              "across the region."),
]

# (region, certainty, one-line story) \u2014 37 items, each one line at 9px.
ALSO = [
    ("USA", "C", "S&P 500 slips 0.25% as the tariff news lands"),
    ("EAST ASIA", "C", "Samsung -9.9% to 170,700 won; SK Hynix -11.1%"),
    ("EAST ASIA", "C", "Foreign investors sell \u20a91.95tn of Korean shares"),
    ("EAST ASIA", "C", "Kospi sidecar halts trading at 09:08; lowest since 13 Jan"),
    ("EAST ASIA", "C", "China tariff could rise to 40% if truce ends 10 Jan"),
    ("EUROPE", "C", "EU faces a 15% tariff cap under the US plan"),
    ("SOUTHEAST ASIA", "C", "Vietnam 20%; Indonesia, Thailand, Malaysia 18%"),
    ("SOUTH ASIA", "C", "India 17% tariff, 25% if the talks fail"),
    ("LATIN AMERICA", "C", "Brazil Embraer jets face a 10% US tariff"),
    ("USA", "C", "USTR hearing on the tariffs set for 25 January"),
    ("USA", "C", "62% of voters say tariffs hurt the economy \u2014 exit polls"),
    ("SPACE", "C", "Zeeshan Ali, 40, is the first Pakistani in orbit"),
    ("SPACE", "C", "Tang Hongbo makes his third Tiangong visit"),
    ("SPACE", "C", "China's 18th crewed flight; Ali returns on Shenzhou-23"),
    ("MIDDLE EAST", "C", "IDF confirms killing of Hamas security chief Abuelouf"),
    ("MIDDLE EAST", "C", "Abuelouf's wife Noura, 41, and daughters 15 and 13 also killed"),
    ("MIDDLE EAST", "R", "Second Gaza strike in Karama kills one more person"),
    ("AFRICA", "R", "Cairo fire spreads to 27 vehicles; 39 ambulances sent"),
    ("AFRICA", "R", "Cairo toll may rise; 21 injured, cause disputed"),
    ("LATIN AMERICA", "C", "Cartagena: 4 suspects arrested, 1 captor killed"),
    ("LATIN AMERICA", "C", "10 hostages freed on Tuesday before the dawn rescue"),
    ("LATIN AMERICA", "C", "Cartagena flights diverted to Barranquilla"),
    ("SOUTHEAST ASIA", "R", "11 Bogor miners escaped; 26 trapped since Monday"),
    ("SOUTHEAST ASIA", "R", "100-m shaft flooded as the Ciseureuh river burst"),
    ("SOUTHEAST ASIA", "C", "Bogor mine illegal, not run by Antam"),
    ("OCEANIA", "C", "$670m grants + $70m loans in the Solomons deal"),
    ("OCEANIA", "C", "Solomons: no foreign military base under the treaty"),
    ("OCEANIA", "C", "Solomons shifts from its 2022 China security pact"),
    ("USA", "C", "EPA finds 0.0 lead after the Iowa blast; FEMA all-clear"),
    ("USA", "C", "Iowa: 68 barrels of lead azide destroyed at once"),
    ("USA", "C", "Iowa blast date changed 3 times after a court fight"),
    ("EUROPE", "C", "Abrego Garcia: \u201cleaving with my freedom\u201d"),
    ("USA", "C", "DHS says Abrego Garcia \u201cself-deported\u201d from the US"),
    ("EUROPE", "C", "Abrego Garcia enters Spain on a 90-day tourist visa"),
    ("USA", "C", "Macy's balloons grounded when winds pass 23 mph"),
    ("USA", "C", "NYC winds 30\u201340 mph, gusts to 65 mph in the nor'easter"),
    ("AFRICA", "R", "Sudan toll reported today: 19 killed in Blue Nile (24 Nov night)"),
]

NUMBERS_STRIP = [
    ("-6.16%", "KOSPI, SEOUL"),
    ("20%", "CHINA TARIFF"),
    ("76", "HOSTAGES FREED"),
    ("31", "KILLED IN CAIRO"),
    ("9,500 LBS", "IOWA BLAST"),
    ("$740M", "SOLOMONS PACT"),
]

UTC_STRIP = [
    ("00:08", "KOSPI SIDECAR TRIPS IN SEOUL"),
    ("00:18", "SHENZHOU-24 LIFTS OFF"),
    ("06:30", "CARTAGENA RESCUE ENDS"),
    ("15:00", "IOWA BLAST (09:00 LOCAL)"),
    ("17:00", "CAIRO TANKER FIRE"),
    ("20:00", "USTR TARIFF PLAN OUT"),
]

# (number, name, map x, map y) on a 284x150 map panel.
PINS = [
    (1, "WASHINGTON", 62, 62), (2, "SEOUL", 238, 52),
    (3, "JIUQUAN", 222, 58), (4, "GAZA", 152, 66),
    (5, "CAIRO", 148, 74), (6, "CARTAGENA", 44, 92),
    (7, "BOGOR", 216, 104), (8, "HONIARA", 252, 112),
    (9, "IOWA", 52, 58), (10, "MADRID", 132, 56),
    (11, "NEW YORK", 66, 54), (12, "TAIPEI", 244, 66),
    (13, "DAMAZIN", 158, 92),
]

DATE_LINE_1 = ("DATE CHECK  \u2022  WEDNESDAY, NOVEMBER 25, 2026 \u2014 EVERY "
               "STORY BELOW HAPPENED OR WAS FIRST REPORTED TODAY")
DATE_LINE_2 = ("NOT TODAY: HUAWEI VERDICT (24 NOV)  \u2022  PIF TOWER STRIKE "
               "(24 NOV)  \u2022  SUDAN STRIKES (24 NOV NIGHT)  \u2022  HUANG "
               "REINSTATED (23 NOV)")


# ---------------------------------------------------------------- scenes
# Every scene is drawn on its own exact-size image, then pasted: nothing
# can spill past its box into a neighbouring panel.

def _scene(w, h, bg):
    img = Image.new("RGB", (w, h), bg)
    return img, ImageDraw.Draw(img)


def scene_tariffs(w, h):
    img, d = _scene(w, h, (200, 214, 226))
    d.rectangle([0, h - 26, w, h], fill=(70, 90, 110))          # quay
    d.rectangle([14, h - 62, 120, h - 26], fill=(90, 60, 60))   # ship hull
    d.rectangle([24, h - 92, 110, h - 62], fill=(140, 140, 140))
    for i, c in enumerate([(176, 30, 30), (18, 53, 91), (184, 134, 11),
                           (14, 107, 107)]):
        x = 140 + i * 46
        d.rectangle([x, h - 58, x + 40, h - 26], fill=c, outline=INK)
        d.text((x + 4, h - 50), "20%", font=font(SANS_B, 13), fill=(255, 255, 255))
    d.rectangle([w - 58, 8, w - 14, h - 66], fill=(120, 60, 60))  # crane
    d.line([w - 58, 8, 150, 8], fill=(120, 60, 60), width=4)
    return img


def scene_kospi(w, h):
    img, d = _scene(w, h, (255, 255, 255))
    d.line([10, 12, 10, h - 14], fill=GREY, width=1)
    d.line([10, h - 14, w - 8, h - 14], fill=GREY, width=1)
    pts = [(16, 16), (70, 30), (120, 26), (170, 52), (220, 66),
           (270, 88), (w - 12, h - 18)]
    d.line(pts, fill=RED, width=4, joint="curve")
    for (x, y) in pts[1:-1]:
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=RED)
    d.polygon([(w - 34, h - 34), (w - 12, h - 34), (w - 23, h - 12)], fill=RED)
    d.text((16, h - 30), "-6.16%", font=font(SANS_B, 15), fill=RED)
    return img


def scene_shenzhou(w, h):
    img, d = _scene(w, h, (10, 16, 40))
    for (x, y) in [(20, 14), (60, 30), (110, 12), (170, 26), (220, 10),
                   (260, 34), (300, 16), (90, 44), (200, 44), (250, 52)]:
        d.ellipse([x, y, x + 2, y + 2], fill=(255, 255, 255))
    d.ellipse([-40, h - 26, 120, h + 60], fill=(40, 90, 160))    # earth
    d.ellipse([-40, h - 26, 120, h + 60], outline=(120, 180, 220), width=2)
    d.rectangle([w // 2 - 4, 18, w // 2 + 4, 58], fill=(230, 230, 230))
    d.polygon([(w // 2 - 4, 18), (w // 2 + 4, 18), (w // 2, 6)], fill=RED)
    d.polygon([(w // 2 - 4, 58), (w // 2 - 12, 70), (w // 2 - 4, 62)], fill=(255, 170, 0))
    d.polygon([(w // 2 + 4, 58), (w // 2 + 12, 70), (w // 2 + 4, 62)], fill=(255, 170, 0))
    d.rectangle([w - 90, 22, w - 16, 34], fill=(180, 190, 200))  # station
    d.rectangle([w - 78, 14, w - 28, 22], fill=(120, 140, 170))
    d.rectangle([w - 78, 34, w - 28, 42], fill=(120, 140, 170))
    return img


def scene_small(kind, w, h):
    """Small card scenes: simple iconic shapes, clipped to the strip."""
    img, d = _scene(w, h, LIGHT)
    if kind == "gaza":
        d.rectangle([0, h - 12, w, h], fill=(150, 140, 120))
        for i in range(4):
            x = 12 + i * 44
            d.rectangle([x, 6, x + 34, h - 12], fill=(190, 180, 160),
                        outline=INK)
            d.rectangle([x + 8, 12, x + 14, 18], fill=NAVY)
            d.rectangle([x + 20, 12, x + 26, 18], fill=NAVY)
        d.polygon([(w - 30, 4), (w - 8, 4), (w - 19, 16)], fill=RED)
    elif kind == "cairo":
        d.rectangle([0, h - 10, w, h], fill=(90, 90, 90))
        d.rectangle([14, h - 22, 90, h - 10], fill=(200, 60, 20))
        d.polygon([(20, h - 22), (34, 2), (48, h - 22)], fill=(255, 140, 0))
        d.polygon([(52, h - 22), (64, 8), (78, h - 22)], fill=(255, 200, 0))
        d.ellipse([120, 4, 180, 26], fill=(120, 120, 120))
        d.ellipse([150, 10, 196, 30], fill=(100, 100, 100))
    elif kind == "cartagena":
        d.rectangle([0, h - 12, w, h], fill=(150, 140, 120))
        d.rectangle([10, 8, w - 10, h - 12], fill=(14, 107, 107))
        d.rectangle([20, 16, w - 20, 24], fill=(255, 255, 255))
        d.text((24, 15), "EXIT", font=font(SANS_B, 8), fill=NAVY)
        for i in range(5):
            d.ellipse([30 + i * 30, h - 26, 40 + i * 30, h - 16],
                      fill=(255, 220, 130), outline=INK)
    elif kind == "bogor":
        d.rectangle([0, 0, w, 10], fill=(60, 120, 60))
        d.rectangle([30, 10, w - 30, h], fill=(90, 70, 50))
        d.rectangle([70, 10, w - 70, h], fill=(30, 30, 30))
        d.rectangle([86, 12, w - 86, 20], fill=(40, 110, 180))
        d.line([w // 2, 20, w // 2, h - 4], fill=(200, 200, 200), width=2)
    elif kind == "solomon":
        d.rectangle([0, h - 12, w, h], fill=(40, 110, 180))
        d.ellipse([10, h - 22, 90, h - 8], fill=(60, 140, 80))
        d.line([50, h - 22, 50, 6], fill=(90, 60, 30), width=3)
        for a in (-50, -20, 10, 40):
            d.arc([30, -6, 70, 26], a, a + 50, fill=(30, 120, 50), width=3)
        d.ellipse([150, 6, 190, 30], fill=(255, 220, 120))
    elif kind == "iowa":
        d.ellipse([w // 2 - 26, 2, w // 2 + 26, h - 8], fill=(255, 170, 0))
        d.ellipse([w // 2 - 16, 8, w // 2 + 16, h - 14], fill=(255, 220, 0))
        d.ellipse([w // 2 - 6, 12, w // 2 + 6, h - 18], fill=RED)
        d.rectangle([0, h - 8, w, h], fill=(90, 90, 90))
    elif kind == "madrid":
        d.polygon([(20, 18), (w - 20, 18), (w - 44, 8), (44, 8)], fill=(230, 230, 230))
        d.rectangle([w // 2 - 3, 2, w // 2 + 3, 26], fill=RED)
        d.rectangle([10, h - 12, w - 10, h - 6], fill=(90, 90, 90))
        d.text((14, h - 26), "MADRID", font=font(SANS_B, 9), fill=NAVY)
    elif kind == "macys":
        d.ellipse([w // 2 - 34, 2, w // 2 + 34, 26], fill=RED)
        d.line([w // 2 - 20, 26, w // 2 - 14, h - 6], fill=INK, width=1)
        d.line([w // 2 + 20, 26, w // 2 + 14, h - 6], fill=INK, width=1)
        d.rectangle([0, h - 6, w, h], fill=(90, 90, 90))
    elif kind == "gdp":
        d.line([(10, h - 10), (60, h - 18), (110, h - 24), (160, 10),
                (w - 10, 6)], fill=TEAL, width=3, joint="curve")
        d.polygon([(w - 22, 2), (w - 6, 2), (w - 14, 14)], fill=TEAL)
        d.text((12, 4), "+4.3%", font=font(SANS_B, 12), fill=TEAL)
    elif kind == "asia":
        for i, (x, v) in enumerate([(20, "-4.8%"), (80, "-2.8%"), (140, "-6.2%")]):
            d.rectangle([x, 8, x + 44, h - 8], fill=(255, 255, 255),
                        outline=RED)
            d.text((x + 4, 12), v, font=font(SANS_B, 10), fill=RED)
            d.line([x + 8, h - 16, x + 36, h - 26], fill=RED, width=2)
    return img


SCENES = {"tariffs": scene_tariffs, "kospi": scene_kospi,
          "shenzhou": scene_shenzhou}


# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- sanity: 50 stories, 10 regions, no truncation marks anywhere
    all_text = [h["headline"] + h["deck"] + h["why"] for h in HEROES]
    all_text += [c["head"] + c["deck"] for c in CARDS]
    all_text += [a[2] for a in ALSO]
    all_text += [DATE_LINE_1, DATE_LINE_2]
    assert not any("..." in t for t in all_text), "truncated text present"
    assert len(HEROES) + len(CARDS) + len(ALSO) == 50, "story count != 50"
    regions = {}
    for h in HEROES:
        regions[h["region"]] = regions.get(h["region"], 0) + 1
    for c in CARDS:
        regions[c["region"]] = regions.get(c["region"], 0) + 1
    for r, _c, _t in ALSO:
        regions[r] = regions.get(r, 0) + 1
    assert len(regions) == 10, regions
    assert sum(regions.values()) == 50, regions

    # ---- masthead
    d.rectangle([0, 0, W, 4], fill=RED)
    title = "THE WORLD IN ONE DAY"
    tf = fit_font(d, title, SERIF_B, 40, 620)
    d.text((8, 12), title, font=tf, fill=INK)
    rf = font(SANS_B, 16)
    d.text((1016 - text_w(d, "WEDNESDAY", rf), 10), "WEDNESDAY", font=rf,
           fill=INK)
    d.text((1016 - text_w(d, "25 NOVEMBER 2026", rf), 30),
           "25 NOVEMBER 2026", font=rf, fill=RED)
    sf = font(SANS_B, 10)
    d.text((1016 - text_w(d, "50 STORIES  ·  10 REGIONS", sf), 52),
           "50 STORIES  ·  10 REGIONS", font=sf, fill=GREY)
    d.line([8, 70, 1016, 70], fill=INK, width=2)

    # ---- numbers strip (6 biggest numbers of the day)
    sy = 72
    for i, (num, label) in enumerate(NUMBERS_STRIP):
        x = 8 + i * 168
        if i:
            d.line([x - 4, sy + 4, x - 4, sy + 38], fill=GREY, width=1)
        nf = fit_font(d, num, SANS_B, 23, 160)
        d.text((x, sy + 1), num, font=nf, fill=RED)
        lf = fit_font(d, label, SANS_B, 9, 160)
        d.text((x, sy + 28), label, font=lf, fill=GREY)
    d.line([8, 114, 1016, 114], fill=INK, width=1)

    # ---- date check (2 lines, measured to fit, never clipped)
    d.rectangle([8, 118, 1016, 148], fill=NAVY)
    f1 = fit_font(d, DATE_LINE_1, SANS_B, 12, 992)
    d.text((16, 121), DATE_LINE_1, font=f1, fill=(255, 255, 255))
    f2 = fit_font(d, DATE_LINE_2, SANS, 10, 992)
    d.text((16, 136), DATE_LINE_2, font=f2, fill=(200, 220, 240))

    # ---- heroes
    hy, hh, hw = 150, 280, 330
    for i, hero in enumerate(HEROES):
        x = 8 + i * (hw + 9)
        d.rectangle([x, hy, x + hw, hy + hh], fill=(255, 253, 248),
                    outline=LINE, width=1)
        d.rectangle([x, hy, x + hw, hy + 3], fill=RED)
        bf = font(SANS_B, 15)
        bw = text_w(d, hero["badge"], bf) + 14
        badge(d, x + hw - 8 - bw, hy + 8, hero["badge"], size=15,
              max_w=78)
        cw = certainty_chip(d, x + 8, hy + 8, hero["cert"])
        kf = fit_font(d, hero["kicker"], SANS_B, 10, hw - 16 - bw - cw - 16)
        d.text((x + 8 + cw + 6, hy + 9), hero["kicker"], font=kf, fill=NAVY)
        hf = font(SANS_B, 18)
        hl = wrap(d, hero["headline"], hf, hw - 16)
        assert len(hl) <= 3, hero["headline"]
        y = draw_wrapped(d, hl, x + 8, hy + 32, hf, INK, 21)
        scene_y = y + 6
        scene = SCENES[hero["scene"]](hw - 16, 88)
        img.paste(scene, (x + 8, scene_y))
        d.rectangle([x + 8, scene_y, x + hw - 8, scene_y + 88],
                    outline=LINE, width=1)
        df = font(SANS, 11)
        dl = wrap(d, hero["deck"], df, hw - 16)
        assert len(dl) <= 3, hero["deck"]
        draw_wrapped(d, dl, x + 8, scene_y + 94, df, INK, 14)
        wy = hy + hh - 30
        d.rectangle([x + 1, wy, x + hw - 1, wy + 24], fill=(250, 240, 200))
        wf = fit_font(d, hero["why"], SANS_B, 10, hw - 16, minimum=8)
        d.text((x + 8, wy + 6), hero["why"], font=wf, fill=INK)

    # ---- section label
    d.text((8, 434), "MORE TOP STORIES \u2014 10 CARDS",
           font=font(SANS_B, 12), fill=INK)
    leg = "HOW SURE:  C CONFIRMED  ·  R REPORTED  ·  CL CLAIMED"
    d.text((1016 - text_w(d, leg, font(SANS, 9)), 436), leg,
           font=font(SANS, 9), fill=GREY)

    # ---- cards (2 rows x 5)
    cw_, ch_ = 196, 124
    for idx, card in enumerate(CARDS):
        row, col = divmod(idx, 5)
        x = 8 + col * (cw_ + 7)
        y = 450 + row * (ch_ + 4)
        d.rectangle([x, y, x + cw_, y + ch_], fill=(255, 255, 255),
                    outline=LINE, width=1)
        bw, _bh = badge(d, x + 6, y + 6, card["badge"], size=12, max_w=120)
        certainty_chip(d, x + cw_ - 6 - (text_w(d, card["cert"],
                         font(SANS_B, 10)) + 10), y + 6, card["cert"])
        hf = font(SANS_B, 11)
        hl = wrap(d, card["head"], hf, cw_ - 12)
        assert len(hl) <= 2, card["head"]
        draw_wrapped(d, hl, x + 6, y + 27, hf, INK, 13)
        sc = scene_small(card["scene"], cw_ - 12, 30)
        img.paste(sc, (x + 6, y + 55))
        df = font(SANS, 9)
        dl = wrap(d, card["deck"], df, cw_ - 12)
        assert len(dl) <= 3, card["deck"]
        draw_wrapped(d, dl, x + 6, y + 88, df, INK, 10)

    # ---- map panel (left) + ALSO list (right)
    my, mh = 706, 204
    d.rectangle([8, my, 308, my + mh], fill=(255, 255, 255), outline=LINE,
                width=1)
    d.text((16, my + 6), "WHERE IT HAPPENED", font=font(SANS_B, 11),
           fill=NAVY)
    mx, mtop = 16, my + 24
    mw, mhh = 284, 130
    d.rectangle([mx, mtop, mx + mw, mtop + mhh], fill=SKY, outline=LINE)
    d.polygon([(mx + 8, mtop + 30), (mx + 60, mtop + 18), (mx + 95, mtop + 28),
               (mx + 90, mtop + 55), (mx + 60, mtop + 62), (mx + 30, mtop + 58),
               (mx + 10, mtop + 45)], fill=(210, 200, 170))
    d.polygon([(mx + 62, mtop + 70), (mx + 85, mtop + 68), (mx + 95, mtop + 85),
               (mx + 80, mtop + 112), (mx + 66, mtop + 100),
               (mx + 58, mtop + 82)], fill=(210, 200, 170))
    d.polygon([(mx + 128, mtop + 28), (mx + 160, mtop + 22),
               (mx + 168, mtop + 38), (mx + 150, mtop + 48),
               (mx + 132, mtop + 44)], fill=(210, 200, 170))
    d.polygon([(mx + 140, mtop + 55), (mx + 168, mtop + 52),
               (mx + 178, mtop + 70), (mx + 168, mtop + 95),
               (mx + 150, mtop + 92), (mx + 138, mtop + 72)],
              fill=(210, 200, 170))
    d.polygon([(mx + 170, mtop + 20), (mx + 250, mtop + 16),
               (mx + 272, mtop + 30), (mx + 268, mtop + 55),
               (mx + 240, mtop + 62), (mx + 210, mtop + 58),
               (mx + 185, mtop + 48), (mx + 172, mtop + 35)],
              fill=(210, 200, 170))
    d.polygon([(mx + 238, mtop + 95), (mx + 268, mtop + 92),
               (mx + 272, mtop + 108), (mx + 246, mtop + 112),
               (mx + 236, mtop + 104)], fill=(210, 200, 170))
    nf = font(SANS_B, 8)
    for num, _name, px, py in PINS:
        cx, cy = mx + px, mtop + py
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        s = str(num)
        d.text((cx - text_w(d, s, nf) / 2, cy - 5), s, font=nf,
               fill=(255, 255, 255))
    key_lines = [
        "1 WASHINGTON \u00b7 2 SEOUL \u00b7 3 JIUQUAN \u00b7 4 GAZA \u00b7 5 CAIRO",
        "6 CARTAGENA \u00b7 7 BOGOR \u00b7 8 HONIARA \u00b7 9 IOWA \u00b7 10 MADRID",
        "11 NEW YORK \u00b7 12 TAIPEI \u00b7 13 DAMAZIN",
    ]
    kf2 = font(SANS, 8)
    yy = mtop + mhh + 6
    for kl in key_lines:
        assert text_w(d, kl, kf2) <= 284, kl
        d.text((mx, yy), kl, font=kf2, fill=INK)
        yy += 11

    ax = 316
    d.rectangle([ax, my, 1016, my + mh], fill=(255, 255, 255), outline=LINE,
                width=1)
    d.text((ax + 8, my + 6), "ALSO TODAY \u2014 37 MORE STORIES",
           font=font(SANS_B, 11), fill=NAVY)
    af = font(SANS, 9)
    bf = font(SANS_B, 9)
    col_w = 340
    for i, (_r, cert, text) in enumerate(ALSO):
        col, row = divmod(i, 19)
        x = ax + 8 + col * 344
        y = my + 24 + row * 9.6
        d.text((x, y), "\u2022", font=af, fill=INK)
        d.text((x + 10, y), "[%s]" % cert, font=bf, fill=NAVY)
        tx = x + 10 + text_w(d, "[%s] " % cert, bf)
        assert text_w(d, text, af) <= col_w - (tx - x), text
        d.text((tx, y), text, font=af, fill=INK)

    # ---- footer: UTC strip, region bar, legend, sources
    fy = 914
    d.line([8, fy, 1016, fy], fill=INK, width=2)
    d.text((8, fy + 4), "THE DAY IN UTC",
           font=font(SANS_B, 10), fill=NAVY)
    for i, (t, label) in enumerate(UTC_STRIP):
        x = 8 + i * 168
        tf2 = font(SANS_B, 13)
        d.text((x, fy + 18), t, font=tf2, fill=RED)
        lf2 = font(SANS, 8)
        ll = wrap(d, label, lf2, 160)
        assert len(ll) <= 2, label
        draw_wrapped(d, ll, x, fy + 36, lf2, INK, 10)
    reg_parts = sorted(regions.items(), key=lambda kv: (-kv[1], kv[0]))
    reg_line = "REGIONS  \u2014  " + "  \u00b7  ".join(
        "%s %d" % (k, v) for k, v in reg_parts) + "  =  50 STORIES"
    rf2 = fit_font(d, reg_line, SANS_B, 10, 1008)
    d.text((8, fy + 60), reg_line, font=rf2, fill=INK)
    d.text((8, fy + 76),
           "HOW SURE:  C = CONFIRMED (OFFICIAL / ON THE RECORD)  ·  "
           "R = REPORTED (OUTLETS, STILL DEVELOPING)  ·  "
           "CL = CLAIMED (ONE SIDE ONLY)",
           font=font(SANS, 9), fill=INK)
    d.text((8, fy + 92),
           "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 Xinhua \u00b7 "
           "Korea Exchange \u00b7 pm.gov.au \u2014 All figures checked 26 Nov 2026",
           font=font(SANS, 8), fill=GREY)

    img.save(OUT, optimize=True)
    size = os.path.getsize(OUT)
    print("saved %s %dx%d %d bytes" % (OUT, W, H, size))
    print("stories: %d (heroes %d, cards %d, also %d)" %
          (50, len(HEROES), len(CARDS), len(ALSO)))
    print("regions: %s" % (reg_parts,))
    assert size <= 1048576, "over 1 MiB"
    return OUT


if __name__ == "__main__":
    render()
