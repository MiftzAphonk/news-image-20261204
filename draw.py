#!/usr/bin/env python3
"""Draw the 4 December 2026 world-news broadsheet: 1024x1024 PNG.

Dense newspaper front page: masthead with the date, one lead story and
four more stories across regions and fields, each with a short headline,
a two-line summary and a small drawn illustration, plus an 'also today'
ticker. All facts were checked against wire reports of 4 Dec 2026.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 232)
INK = (20, 20, 20)
RED = (163, 22, 33)
BLUE = (29, 78, 137)
GOLD = (176, 141, 44)
GREY = (90, 86, 76)
LIGHT = (233, 227, 210)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill=INK, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.28)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- icons
def icon_bitcoin(d, x, y, s):
    # Falling chart + bitcoin coin
    d.rectangle([x, y, x + s, y + s], outline=INK, width=2)
    d.ellipse([x + s * 0.58, y + s * 0.10, x + s * 0.92, y + s * 0.44],
              fill=(247, 147, 26), outline=INK, width=2)
    d.text((x + s * 0.75, y + s * 0.27), "B", font=font(SANS_B, int(s * 0.24)),
           fill=(255, 255, 255), anchor="mm")
    pts = [(x + s * 0.10, y + s * 0.62), (x + s * 0.28, y + s * 0.55),
           (x + s * 0.42, y + s * 0.68), (x + s * 0.58, y + s * 0.60),
           (x + s * 0.74, y + s * 0.82), (x + s * 0.90, y + s * 0.88)]
    d.line(pts, fill=RED, width=4)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)
    d.text((x + s * 0.10, y + s * 0.84), "-14%", font=font(SANS_B, int(s * 0.13)),
           fill=RED)


def icon_parliament(d, x, y, s):
    # Classical parliament building: pediment + columns
    d.polygon([(x + s * 0.08, y + s * 0.34), (x + s * 0.50, y + s * 0.08),
               (x + s * 0.92, y + s * 0.34)], fill=BLUE, outline=INK, width=2)
    for i in range(5):
        cx = x + s * (0.16 + i * 0.17)
        d.rectangle([cx - s * 0.035, y + s * 0.40, cx + s * 0.035, y + s * 0.82],
                    fill=(255, 255, 255), outline=INK, width=2)
    d.rectangle([x + s * 0.06, y + s * 0.34, x + s * 0.94, y + s * 0.40],
                fill=INK)
    d.rectangle([x + s * 0.06, y + s * 0.82, x + s * 0.94, y + s * 0.90],
                fill=INK)


def icon_globe(d, x, y, s):
    # Globe with a red alert band (Sudan / Horn of Africa)
    d.ellipse([x + s * 0.06, y + s * 0.06, x + s * 0.94, y + s * 0.94],
              outline=INK, width=3, fill=(198, 226, 240))
    d.ellipse([x + s * 0.06, y + s * 0.06, x + s * 0.94, y + s * 0.94],
              outline=INK, width=2)
    d.arc([x + s * 0.28, y + s * 0.06, x + s * 0.72, y + s * 0.94],
          270, 90, fill=BLUE, width=2)
    d.arc([x + s * 0.28, y + s * 0.06, x + s * 0.72, y + s * 0.94],
          90, 270, fill=BLUE, width=2)
    d.line([(x + s * 0.06, y + s * 0.50), (x + s * 0.94, y + s * 0.50)],
           fill=BLUE, width=2)
    d.ellipse([x + s * 0.30, y + s * 0.24, x + s * 0.48, y + s * 0.40],
              fill=(120, 170, 90), outline=INK, width=1)
    d.ellipse([x + s * 0.58, y + s * 0.58, x + s * 0.80, y + s * 0.78],
              fill=(120, 170, 90), outline=INK, width=1)
    d.line([(x + s * 0.10, y + s * 0.86), (x + s * 0.90, y + s * 0.86)],
           fill=RED, width=4)


def icon_medal(d, x, y, s):
    # Nobel medal: gold disc, star, ribbon
    d.polygon([(x + s * 0.34, y), (x + s * 0.66, y),
               (x + s * 0.58, y + s * 0.30), (x + s * 0.42, y + s * 0.30)],
              fill=RED, outline=INK, width=2)
    d.ellipse([x + s * 0.12, y + s * 0.28, x + s * 0.88, y + s * 0.98],
              fill=GOLD, outline=INK, width=3)
    cx, cy, r = x + s * 0.50, y + s * 0.63, s * 0.20
    d.polygon([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28),
               (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
               (cx, cy + r), (cx - r * 0.28, cy + r * 0.28),
               (cx - r, cy), (cx - r * 0.28, cy - r * 0.28)],
              fill=(255, 255, 255), outline=INK, width=2)


def icon_sun_wave(d, x, y, s):
    # Sun over warming waves (El Nino)
    cx, cy, r = x + s * 0.50, y + s * 0.38, s * 0.20
    for ang in range(0, 360, 30):
        import math
        a = math.radians(ang)
        x0, y0 = cx + (r + 2) * math.cos(a), cy + (r + 2) * math.sin(a)
        x1, y1 = cx + (r + s * 0.10) * math.cos(a), cy + (r + s * 0.10) * math.sin(a)
        d.line([(x0, y0), (x1, y1)], fill=GOLD, width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(247, 180, 60),
              outline=INK, width=2)
    for i, yy in enumerate((0.72, 0.82, 0.92)):
        d.line([(x + s * 0.08, y + s * yy), (x + s * 0.30, y + s * (yy - 0.05)),
                (x + s * 0.50, y + s * yy), (x + s * 0.70, y + s * (yy - 0.05)),
                (x + s * 0.92, y + s * yy)], fill=BLUE, width=3)


def icon_chip(d, x, y, s):
    # AI chip
    d.rectangle([x + s * 0.22, y + s * 0.22, x + s * 0.78, y + s * 0.78],
                fill=(40, 40, 46), outline=INK, width=3)
    d.rectangle([x + s * 0.38, y + s * 0.38, x + s * 0.62, y + s * 0.62],
                fill=BLUE, outline=(255, 255, 255), width=2)
    d.text((x + s * 0.50, y + s * 0.50), "AI", font=font(SANS_B, int(s * 0.13)),
           fill=(255, 255, 255), anchor="mm")
    for i in range(4):
        t = 0.30 + i * 0.13
        d.line([(x + s * t, y + s * 0.06), (x + s * t, y + s * 0.22)],
               fill=INK, width=3)
        d.line([(x + s * t, y + s * 0.78), (x + s * t, y + s * 0.94)],
               fill=INK, width=3)
        d.line([(x + s * 0.06, y + s * t), (x + s * 0.22, y + s * t)],
               fill=INK, width=3)
        d.line([(x + s * 0.78, y + s * t), (x + s * 0.94, y + s * t)],
               fill=INK, width=3)


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 28  # margin

    # Outer double border
    d.rectangle([8, 8, W - 9, H - 9], outline=INK, width=3)
    d.rectangle([14, 14, W - 15, H - 15], outline=INK, width=1)

    # ---- Masthead
    y = 30
    title = "THE WORLD IN ONE DAY"
    f_title = font(SERIF, 56)
    d.text((W // 2, y), title, font=f_title, fill=INK, anchor="ma")
    y += 66
    rule(d, M, y, W - M, 3)
    y += 10
    f_date = font(SANS_B, 40)
    d.text((W // 2, y), "FRIDAY 4 DECEMBER 2026", font=f_date, fill=RED,
           anchor="ma")
    y += 52
    f_sub = font(SERIF_R, 19)
    d.text((W // 2, y), "The day's news, in one picture  \u2022  All events of 4 December 2026",
           font=f_sub, fill=GREY, anchor="ma")
    y += 32
    rule(d, M, y, W - M, 3)
    rule(d, M, y + 5, W - M, 1)

    # ---- Lead story: Bitcoin
    y += 18
    lead_top = y
    lead_h = 185
    icon_s = 168
    icon_bitcoin(d, W - M - icon_s, lead_top + 8, icon_s)
    lx = M
    lw = W - 2 * M - icon_s - 24
    f_kick = font(SANS_B, 17)
    d.text((lx, lead_top), "MARKETS  \u2022  LEAD STORY", font=f_kick, fill=RED)
    f_head = font(SANS_B, 31)
    lines = wrap(d, "Bitcoin sinks below $52,000 on quantum fear", f_head, lw)
    yy = text_block(d, lx, lead_top + 26, lines, f_head, leading=36)
    f_body = font(SANS, 20)
    body = ("The cryptocurrency fell about 14% to its lowest since August 2024 "
            "after the US NSA and big tech firms warned that AI and quantum "
            "computing threaten today's encryption. Gold rose past $3,740 an ounce.")
    lines = wrap(d, body, f_body, lw)
    text_block(d, lx, yy + 4, lines, f_body, leading=26)
    rule(d, M, lead_top + lead_h, W - M, 2)

    # ---- Grid of four stories
    gx, gy = M, lead_top + lead_h + 14
    cw, ch = (W - 2 * M - 18) // 2, 180
    stories = [
        ("ASIA  \u2022  INDIA", "India passes women's quota bills",
         "Parliament cleared the Constitution (132nd Amendment) Bill and the "
         "Delimitation Bill, paving the way for women's reserved seats. "
         "It passed 177\u201365 in the Rajya Sabha.",
         icon_parliament),
        ("AFRICA  \u2022  SUDAN", "UAE quits Sudan peace group",
         "The UAE left the Quad working on Sudan's war, citing differences "
         "over peace \u2014 as the UN appealed for $2.8bn to fight famine "
         "risk in the Horn of Africa.",
         icon_globe),
        ("EUROPE  \u2022  NOBEL PRIZE", "Trump cheers Nobel chair's ouster",
         "Trump said the ouster of Nobel Peace Prize chair J\u00f8rgen Watne "
         "Frydnes proves the prize is \u201cpolitically controlled\u201d. "
         "Labour denied him a second term.",
         icon_medal),
        ("CLIMATE  \u2022  WORLD", "Strongest El Ni\u00f1o on record",
         "The UN weather agency says the 2026\u201327 El Ni\u00f1o is the "
         "strongest since records began in 1950, peaking in December\u2013"
         "January and set to make 2027 even warmer.",
         icon_sun_wave),
    ]
    f_gkick = font(SANS_B, 15)
    f_ghead = font(SANS_B, 23)
    f_gbody = font(SANS, 16)
    for i, (kick, head, body, icon) in enumerate(stories):
        cx = gx + (i % 2) * (cw + 18)
        cy = gy + (i // 2) * (ch + 14)
        d.rectangle([cx, cy, cx + cw, cy + ch], outline=INK, width=1)
        d.rectangle([cx, cy, cx + cw, cy + 4], fill=RED)
        isz = 96
        icon(d, cx + cw - isz - 12, cy + 14, isz)
        tx = cx + 12
        tw = cw - isz - 30
        d.text((tx, cy + 12), kick, font=f_gkick, fill=RED)
        lines = wrap(d, head, f_ghead, tw)
        yy = text_block(d, tx, cy + 36, lines, f_ghead, leading=27)
        lines = wrap(d, body, f_gbody, cw - 24)
        text_block(d, tx, yy + 6, lines[:3], f_gbody, leading=20)
        if i % 2 == 0:
            d.line([(cx + cw + 9, cy), (cx + cw + 9, cy + ch)], fill=GREY, width=1)

    grid_bottom = gy + 2 * ch + 12

    # ---- Tech strip: Nvidia
    y = grid_bottom + 12
    strip_h = 84
    d.rectangle([M, y, W - M, y + strip_h], outline=INK, width=1, fill=LIGHT)
    icon_chip(d, M + 10, y + 8, 68)
    tx = M + 104
    d.text((tx, y + 10), "TECH  \u2022  UNITED STATES", font=f_gkick, fill=RED)
    lines = wrap(d, "Nvidia chief grilled in Senate over China chips",
                 f_ghead, W - M - tx - 12)
    yy = text_block(d, tx, y + 32, lines, f_ghead, leading=27)
    lines = wrap(d, "Jensen Huang faced hours of Senate questions on AI chips "
                    "reaching China; the DOJ subpoenaed Nvidia.", f_gbody,
                 W - M - tx - 12)
    text_block(d, tx, yy + 2, lines[:1], f_gbody, leading=20)

    # ---- Also today ticker
    y = y + strip_h + 12
    f_tick = font(SANS, 16)
    f_tick_b = font(SANS_B, 17)
    d.text((M, y), "ALSO TODAY", font=f_tick_b, fill=RED)
    tick = ("Turkey: magnitude 5.5 quake hits \u00c7orum  \u2022  Nepal declares "
            "5,366 missing in August floods dead  \u2022  Chess: Gukesh draws "
            "game 7 of the world title match  \u2022  Mercosur summit opens in "
            "Montevideo")
    lines = wrap(d, tick, f_tick, W - 2 * M)
    text_block(d, M, y + 22, lines, f_tick, leading=20)

    # ---- Footer
    fy = H - 44
    rule(d, M, fy - 8, W - M, 1)
    f_foot = font(SANS, 14)
    d.text((W // 2, fy), "Sources: Reuters \u2022 UN News \u2022 WMO \u2022 Jagran Josh \u2022 "
           "market wires \u2014 all events first reported on Friday 4 December 2026",
           font=f_foot, fill=GREY, anchor="ma")

    img.save("entry.png", optimize=True)
    print("saved entry.png")


if __name__ == "__main__":
    main()
