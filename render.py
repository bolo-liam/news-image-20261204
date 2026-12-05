#!/usr/bin/env python3
"""Render entry.png: dark world-map dashboard for 4 December 2026 news.

Local-only script (uses PIL + DejaVu). The shipped main.py is stdlib-only
and just copies the baked entry.png.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Map rectangle and projection (equirectangular).
MX0, MX1, MY0, MY1 = 52, 972, 170, 760
LON0, LON1, LAT0, LAT1 = -180, 180, 78, -58


def proj(lon, lat):
    x = MX0 + (lon - LON0) / (LON1 - LON0) * (MX1 - MX0)
    y = MY0 + (LAT0 - lat) / (LAT0 - LAT1) * (MY1 - MY0)
    return x, y


# Rough continent outlines (lon, lat), hand-drawn for a dot-grid map.
LAND = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-78, 58), (-65, 50), (-60, 46), (-70, 42), (-74, 39),
     (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 29), (-94, 29),
     (-97, 26), (-97, 22), (-94, 18), (-90, 21), (-87, 21), (-88, 16),
     (-83, 9), (-79, 9), (-83, 15), (-90, 14), (-95, 16), (-102, 18),
     (-105, 20), (-110, 24), (-114, 29), (-117, 33), (-122, 37),
     (-124, 46), (-130, 54), (-150, 60), (-162, 58)],
    # Greenland
    [(-58, 64), (-45, 60), (-32, 68), (-22, 70), (-25, 76), (-45, 80),
     (-58, 76), (-55, 70)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3),
     (-35, -8), (-39, -13), (-40, -22), (-48, -26), (-52, -33),
     (-58, -39), (-65, -41), (-65, -45), (-68, -50), (-68, -55),
     (-71, -54), (-74, -50), (-73, -44), (-73, -37), (-71, -30),
     (-70, -20), (-75, -15), (-79, -8), (-81, -4), (-80, 1), (-77, 4)],
    # Africa
    [(-17, 15), (-10, 31), (0, 36), (10, 37), (11, 34), (20, 32),
     (30, 31), (33, 27), (35, 24), (38, 20), (40, 15), (43, 12),
     (48, 11), (51, 12), (48, 5), (42, -2), (40, -10), (40, -18),
     (36, -22), (33, -27), (28, -33), (20, -35), (17, -32), (15, -27),
     (12, -18), (13, -12), (9, -1), (9, 4), (4, 6), (-2, 5), (-8, 5),
     (-13, 8)],
    # Eurasia
    [(-9, 37), (-2, 37), (3, 39), (3, 42), (7, 44), (10, 44), (14, 42),
     (18, 40), (19, 42), (23, 40), (22, 37), (26, 38), (30, 36),
     (36, 36), (36, 33), (34, 31), (34, 28), (38, 21), (43, 12),
     (45, 12), (52, 15), (55, 17), (59, 22), (57, 26), (52, 24),
     (50, 26), (48, 30), (54, 26), (61, 25), (66, 25), (72, 20),
     (73, 16), (77, 8), (80, 13), (84, 19), (88, 22), (92, 16),
     (94, 17), (97, 15), (100, 6), (103, 1), (104, 8), (107, 12),
     (109, 15), (106, 20), (110, 20), (114, 22), (118, 25), (122, 28),
     (120, 32), (122, 37), (126, 38), (129, 36), (130, 42), (135, 45),
     (141, 46), (142, 50), (150, 55), (156, 51), (160, 55), (162, 60),
     (170, 66), (178, 65), (170, 70), (150, 70), (130, 72), (110, 74),
     (90, 75), (70, 72), (50, 69), (35, 67), (30, 70), (25, 71),
     (18, 69), (12, 65), (5, 60), (5, 58), (8, 57), (8, 54), (3, 53),
     (0, 51), (-5, 48), (-2, 44), (-9, 43)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 55), (-3, 58), (-1, 57), (1, 52), (1, 51)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33),
     (130, -32), (136, -35), (138, -35), (140, -38), (145, -38),
     (150, -37), (153, -32), (153, -27), (151, -24), (149, -20),
     (146, -19), (143, -15), (142, -11), (142, -14), (141, -17),
     (136, -15), (136, -12), (132, -11), (130, -13), (126, -14),
     (122, -17), (118, -20)],
    # Papua / New Guinea
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -9),
     (142, -8), (137, -7), (132, -4)],
    # Sumatra, Java, Borneo, Sulawesi-ish blobs
    [(95, 5), (100, 0), (104, -3), (106, -6), (102, -4), (97, 2)],
    [(105, -6), (114, -7), (114, -9), (106, -8)],
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (112, -3), (110, -1)],
    [(119, 0), (121, 1), (123, 0), (121, -3), (120, -5), (119, -2)],
    # Japan + New Zealand slivers
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (140, 42), (139, 38), (136, 35), (132, 33)],
    [(167, -45), (171, -42), (173, -41), (172, -43), (169, -46)],
    [(173, -39), (176, -38), (178, -37), (175, -40), (174, -41)],
    # Madagascar
    [(44, -16), (49, -13), (50, -16), (47, -24), (45, -25), (44, -20)],
]


def in_poly(lon, lat, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > lat) != (y2 > lat):
            xin = x1 + (lat - y1) * (x2 - x1) / (y2 - y1)
            if lon < xin:
                inside = not inside
    return inside


# (title, body lines, lon, lat, colour, box x, box y, box w)
CALLOUTS = [
    ("TUNISIA", ["Migrant boat sinks off east", "coast: at least 23 dead,", "including 4 children"],
     11, 36.5, (190, 140, 255), 180, 196, 280),
    ("SAROV, RUSSIA", ["Blast at nuclear-weapons", "research centre kills 5 staff;", "no radiation leak reported"],
     43, 55, (255, 170, 60), 688, 176, 280),
    ("VENEZUELA", ["Edmundo González returns", "from exile in Spain after", "more than two years"],
     -66, 8, (90, 220, 140), 56, 520, 280),
    ("GAZA", ["Intl. stabilisation force may", "arrive in 30–60 days, up to", "500 personnel from Rafah"],
     34.3, 31.5, (80, 210, 255), 345, 610, 260),
    ("STRAIT OF HORMUZ", ["US says it struck Iranian sea", "drones laying mines; tanker", "explosion reported nearby"],
     56.5, 26.5, (255, 220, 80), 688, 320, 280),
    ("PAPUA, INDONESIA", ["Days of riots kill at least 62;", "69 wounded, 11,111 people", "displaced"],
     138, -4, (255, 90, 90), 688, 426, 280),
    ("SYDNEY, AUSTRALIA", ["First big summer heatwave:", "up to 39°C, total fire ban", "across Greater Sydney"],
     151, -34, (255, 120, 200), 620, 690, 340),
]

FOOTER = [
    ("MARKETS", "Nvidia −7.8% drags Wall St.;\nUS payrolls fall 6,000"),
    ("CLIMATE", "November: first month >2°C\nabove pre-industrial levels"),
    ("UN / AI", "UN urges humans keep control\nof all nuclear weapons"),
]


def main():
    img = Image.new("RGB", (W, H), (10, 16, 32))
    d = ImageDraw.Draw(img, "RGBA")

    # Vertical gradient background.
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)],
               fill=(int(8 + 10 * t), int(14 + 8 * t), int(30 + 14 * (1 - t))))

    title_f = ImageFont.truetype(BOLD, 52)
    sub_f = ImageFont.truetype(FONT, 24)
    head_f = ImageFont.truetype(BOLD, 18)
    body_f = ImageFont.truetype(FONT, 16)
    foot_h = ImageFont.truetype(BOLD, 17)
    foot_b = ImageFont.truetype(FONT, 16)

    d.text((52, 34), "EARTH, 4 DECEMBER 2026", font=title_f, fill=(240, 246, 255))
    d.text((54, 100), "One planet, one day — the world’s news on a single map",
           font=sub_f, fill=(150, 180, 220))
    d.line([(52, 146), (972, 146)], fill=(70, 110, 170), width=2)

    # Graticule.
    for lon in range(-180, 181, 30):
        x, _ = proj(lon, 0)
        d.line([(x, MY0), (x, MY1)], fill=(40, 60, 95, 90), width=1)
    for lat in range(-60, 79, 30):
        _, y = proj(0, lat)
        d.line([(MX0, y), (MX1, y)], fill=(40, 60, 95, 90), width=1)

    # Dot-grid continents.
    lat = LAT1
    while lat <= LAT0:
        lon = LON0
        while lon <= LON1:
            if any(in_poly(lon, lat, p) for p in LAND):
                x, y = proj(lon, lat)
                d.ellipse([x - 1.6, y - 1.6, x + 1.6, y + 1.6],
                          fill=(72, 112, 162))
            lon += 1.6
        lat += 1.0

    # Leader lines, pins, callout boxes.
    for title, lines, lon, lat, colour, bx, by, bw in CALLOUTS:
        px, py = proj(lon, lat)
        bh = 94
        # anchor: nearest point on box edge to the pin
        ax = min(max(px, bx), bx + bw)
        ay = min(max(py, by), by + bh)
        d.line([(ax, ay), (px, py)], fill=colour + (200,), width=2)
        for r, a in ((16, 45), (11, 80), (6, 255)):
            d.ellipse([px - r, py - r, px + r, py + r],
                      fill=colour + (a,) if a < 255 else colour)
        d.ellipse([px - 2.5, py - 2.5, px + 2.5, py + 2.5], fill=(255, 255, 255))
        d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=10,
                            fill=(13, 22, 42, 235), outline=colour, width=2)
        d.text((bx + 14, by + 8), title, font=head_f, fill=colour)
        for i, line in enumerate(lines):
            d.text((bx + 14, by + 32 + i * 18), line, font=body_f,
                   fill=(225, 235, 250))

    # Footer ticker panels.
    fy = 800
    fw = (972 - 52 - 2 * 16) // 3
    for i, (head, body) in enumerate(FOOTER):
        fx = 52 + i * (fw + 16)
        d.rounded_rectangle([fx, fy, fx + fw, fy + 96], radius=10,
                            fill=(16, 28, 52), outline=(70, 110, 170), width=1)
        d.text((fx + 14, fy + 10), head, font=foot_h, fill=(140, 200, 255))
        d.multiline_text((fx + 14, fy + 36), body, font=foot_b,
                         fill=(220, 232, 248), spacing=4)
    d.text((52, 924), "Sources: AP · Reuters · CBS · Al Jazeera — Friday, 4 December 2026",
           font=ImageFont.truetype(FONT, 18), fill=(140, 165, 200))

    img.save("entry.png", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
