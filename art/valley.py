"""Создаёт пиксельную панораму. Запускается только для перерисовки ресурсов."""

import math
from itertools import pairwise
from pathlib import Path
from random import Random

from PIL import Image, ImageColor, ImageDraw

rnd = Random(727)
r = rnd.randint
pick = rnd.choice
W, H = 960, 660
CX, TOP = W // 2, (H - 300) // 2
scene = Image.new("RGB", (W, H))
d = ImageDraw.Draw(scene)


def mix(a, b, amount):
    if isinstance(a, str):
        a = ImageColor.getrgb(a)
    if isinstance(b, str):
        b = ImageColor.getrgb(b)
    return tuple(round(p + (q - p) * amount) for p, q in zip(a, b))


def ramp(stops, y):
    for (a, c1), (b, c2) in pairwise(stops):
        if a <= y <= b:
            return mix(c1, c2, (y - a) / (b - a))
    return stops[0 if y < stops[0][0] else -1][1]


def line(x, y, x1, y1, color, width=1):
    d.line((CX + x, TOP + y, CX + x1, TOP + y1), color, width)


def disk(x, y, rx, ry, color):
    d.ellipse((CX + x - rx, TOP + y - ry, CX + x + rx, TOP + y + ry), color)


def box(x, y, w, h, color):
    d.rectangle((CX + x, TOP + y, CX + x + w - 1, TOP + y + h - 1), color)


def poly(pts, color):
    d.polygon([(CX + x, TOP + y) for x, y in pts], color)


def sky():
    colors = [
        (-140, "#0b1037"),
        (0, "#252061"),
        (50, "#5134a2"),
        (90, "#9953cc"),
        (124, "#e676b4"),
        (149, "#ff9d87"),
        (176, "#ffce87"),
        (194, "#ffbe7b"),
    ]
    for y in range(-TOP, 194):
        col = ramp(colors, y)
        line(-CX, y, CX, y, col)
        if y >= 35:
            # Свет у горизонта.
            for x in range(-205, 206):
                warm = max(0, 1.0 - math.hypot(x * 0.72, 179 - y) / 144) ** 2
                d.point((x + CX, y + TOP), mix(col, (255, 241, 134), warm))
    for _ in range(880):
        x, y = r(-CX, CX), r(-TOP, 118)
        col = pick(("#b791ff", "#f9d5ff", "#fffad7", "#9c8bfb", "#8a63e6"))
        box(x, y, 1, 1, col)
        if r(0, 18) == 0:
            line(x - 1, y, x + 1, y, col)
            line(x, y - 1, x, y + 1, col)
            box(x, y, 1, 1, "#fffde8")
    for x, y, k in [(-178, 57, 38), (166, 76, 23), (89, 22, 18), (-332, 82, 42)]:
        for i in range(k):
            dy = y - i // 2
            col = scene.getpixel((x + i + CX, dy + TOP))
            box(x + i, dy, 1, 1, mix(col, (255, 232, 245), (1 - i / k) ** 1.5))
        disk(x, y, 1, 1, "#fff7dd")
    for size, color in [(45, "#ffbe89"), (39, "#ffda88"), (34, "#fff39e"), (32, "#fffac9")]:
        disk(0, 166, size, size, color)
    for y in range(170, 192, 4):
        box(-39, y, 79, 1 + (y >= 184), "#ffcb87")


def cloud(x, y, size, shades):
    puffs = []
    end = int(1.6 * size)
    for i in range(0, end, max(2, size // 10)):
        radius = max(1, int((size * 0.17 + r(0, size // 4)) * math.sin(math.pi * i / end) ** 0.85))
        puffs.append((x + i, y - r(0, radius // 2), radius))
    for idx, col in enumerate(shades):
        for a, b, rad in puffs:
            disk(a - idx * 2, b + idx * 2, rad + 1, rad, col)
        box(x - idx * 3, y + idx * 2, end + idx * 4, 2, col)
    for _ in range(size // 3):
        q = x + r(-size // 2, end)
        box(q, y + r(1, 8), r(2, size // 2), pick([1, 1, 1, 2]), pick(shades[1:]))


def clouds():
    for _ in range(85):
        x, y = r(-CX, CX), r(104, 171)
        if abs(x) < 42:
            continue
        col = mix(
            ramp([(105, "#fdb9cc"), (143, "#ffad96"), (172, "#ffedab")], y),
            scene.getpixel((x + CX, y + TOP)),
            0.3,
        )
        box(x, y, r(6, 42), pick([1, 1, 2]), col)
    for x, y, z in [
        (-318, 81, 69),
        (-254, 104, 57),
        (-200, 119, 38),
        (185, 99, 68),
        (123, 128, 45),
        (237, 70, 50),
        (-466, 98, 90),
        (335, 111, 85),
    ]:
        cloud(x, y, z, ["#ffafac", "#f588af", "#d270c6", "#a863c9"])
    for x, y, z in [
        (-362, 125, 94),
        (-270, 137, 68),
        (201, 133, 61),
        (278, 118, 92),
        (-104, 153, 29),
        (66, 151, 35),
        (-168, 149, 35),
    ]:
        cloud(x, y, z, ["#ffcc9b", "#ff998f", "#ea72a7", "#cf6bbd"])


def pine(x, y, h, color, light=None):
    box(x - h // 36, y - h, 1 + 2 * (h // 36), h, color)
    for j in range(6):
        w = max(1, (j + 2) * h // 34)
        bottom = y - h + (5 + 2 * j) * h // 17
        poly(((x - w, bottom), (x, bottom - h // 4 - 2), (x + w, bottom)), color)
        for i in (-1, 1):
            box(x + i * w, bottom - 1, r(1, 2), r(1, 2), color)
            if light and i * x < 0:
                line(x + i * w, bottom, x + i * (w // 2), bottom - h // 10, light)


def ridge(points, base, face, shade, trees=0):
    for (x0, y0), (x1, y1) in pairwise(points):
        noise = 0.0
        for x in range(x0, x1):
            noise = noise * 0.8 + r(-2, 2) * 0.7
            y = int(y0 + (y1 - y0) * (x - x0) / (x1 - x0) + noise)
            line(x, y, x, 193, base)
            if trees:
                if r(0, 2):
                    pine(x, y + 3, r(trees // 2, trees), base, shade if not r(0, 3) else None)
                continue
            if (y1 > y0) == (x < 0):
                k = max(2, (193 - y) // 3 + r(-3, 4))
                line(x, y, x, y + k, face)
                line(x, y, x + (-1 if x < 0 else 1) * k // 2, y + k, face)
            if (y1 > y0) != (x < 0):
                line(x, y + 3, x, y + r(4, 8), shade)


def mountains():
    ridge(
        [
            (-480, 150),
            (-310, 133),
            (-247, 157),
            (-183, 131),
            (-135, 165),
            (-86, 141),
            (-41, 170),
            (-21, 179),
            (4, 191),
            (39, 176),
            (92, 140),
            (138, 155),
            (166, 120),
            (233, 151),
            (297, 130),
            (400, 164),
            (480, 142),
        ],
        "#ae64b3",
        "#f78ca5",
        "#a363bc",
    )
    ridge(
        [
            (-480, 143),
            (-287, 171),
            (-218, 139),
            (-166, 155),
            (-147, 149),
            (-108, 173),
            (-70, 168),
            (-44, 185),
            (-9, 193),
            (16, 192),
            (67, 167),
            (91, 172),
            (146, 139),
            (192, 161),
            (250, 141),
            (310, 159),
            (480, 133),
        ],
        "#764da8",
        "#bb6bb5",
        "#64449e",
    )
    ridge(
        [
            (-480, 150),
            (-318, 180),
            (-224, 151),
            (-192, 174),
            (-169, 169),
            (-110, 181),
            (-78, 180),
            (-36, 197),
            (36, 198),
            (84, 181),
            (99, 184),
            (129, 173),
            (151, 178),
            (224, 154),
            (290, 170),
            (480, 149),
        ],
        "#553c94",
        None,
        "#7653b8",
        7,
    )
    ridge(
        [
            (-480, 156),
            (-282, 161),
            (-210, 173),
            (-189, 170),
            (-131, 189),
            (-104, 187),
            (-70, 196),
            (67, 199),
            (99, 187),
            (133, 185),
            (195, 170),
            (220, 171),
            (269, 159),
            (334, 177),
            (480, 162),
        ],
        "#302872",
        None,
        "#543d99",
        11,
    )


def lake():
    water = [
        (194, "#ed84aa"),
        (209, "#ac64c0"),
        (225, "#764ec4"),
        (255, "#443a97"),
        (300, "#271f62"),
        (385, "#121437"),
    ]
    for y in range(194, 300 + TOP):
        col = ramp(water, y)
        line(-CX, y, CX, y, col)
        if y < 251:
            for x in range(-80, 81):
                lit = max(0, 1.0 - abs(x) / 80) * (251 - y) / 70
                d.point((CX + x, TOP + y), mix(col, (255, 159, 122), lit))
        for _ in range(13):
            x = r(-135, 135)
            box(x, y, r(1, 13), 1, mix(col, pick([(42, 24, 112), (233, 140, 242)]), r(8, 28) / 100))
        if y < 290 and r(1, 110) > y - 194:
            s = (300 - y) // 4
            x = r(-s, s)
            c = ramp([(194, "#ffffca"), (210, "#ffd87e"), (241, "#f884b1"), (290, "#6246a5")], y)
            box(x - r(0, 13), y, r(1, 2 * s), 1, c)
            box(-x - 3, y, r(2, 9), 1, c)


def sprig(x, y, k):
    for side in (-1, 1):
        for i in range(4):
            w = side * r(2, 6)
            a = y - i * k // 5
            line(x, a, x + w, a - r(2, 4), "#183b61", 2)
    line(x, y, x, y - k, "#206176")
    c = pick(["#ff629e", "#ffb456", "#ab7eff", "#ff9fbb"])
    disk(x, y - k, 2, 1, c)
    disk(x, y - k, 1, 2, c)
    box(x, y - k, 1, 1, "#fff7af")


def bank(side):
    # Верхние кромки двух скал служат полом для персонажей.
    for i in range(208, CX, 6):
        h = r(64, 85) if i > 230 else r(17, 52)
        pine(side * i, 215, h, "#27245f", "#543884")
    for i in range(193, CX, 2):
        j = 213 - min(32, (i - 193) // 2)
        disk(i * side, j, r(5, 14), r(4, 10), pick(("#303680", "#242566", "#453584")))
        if r(0, 6) == 1:
            pine(i * side, 220, r(20, 54), "#151947", "#2e316e")
    for i in range(198, CX):
        h = 213 - min(26, (i - 193) // 4) + r(-4, 3)
        line(i * side, h, i * side, 225, "#11193f")
        if not r(0, 2):
            box(i * side, h, r(1, 3), 1, pick(["#38468e", "#355290", "#5665ad"]))
    for i, h in [(211, 41), (222, 65), (233, 43), (250, 88)]:
        pine(i * side, 209, h, "#191841", "#423785")
    # Неровные базальтовые уступы и фиолетовые грани.
    top = 215
    for y in range(top + 12 * ((TOP + 300 - top) // 12), top - 1, -12):
        x = int(117 + 7 * math.sin(y * 0.12) + r(0, 6))
        if y == top:
            x = 111
        line(x * side, y + 7, CX * side, y + 7, "#120f35", 16)
        for i in range(x, min(x + 100, CX), 9):
            c = pick(["#251b55", "#181344", "#1b1750", "#302161"])
            h = r(12, 36)
            w = r(6, 12)
            inset = r(0, 3)
            poly(
                [
                    (side * i, y),
                    (side * (i + w), y),
                    (side * (i + w), y + h - 6),
                    (side * (i + inset + 3), y + h),
                    (side * (i + inset), y + h),
                ],
                c,
            )
            if i == x:
                line(side * i, y, side * (i + inset), y + h - 2, "#6347a6", 2)
    for i in range(112, CX):
        x = i * side
        y = 214 - min(max(i - 192, 0) // 4, 19)
        col = pick(["#245575", "#234572", "#213364"])
        line(x, y, x, y + r(11, 17), "#12153d")
        line(x, y, x, y + r(6, 12), col)
        line(x, y, x, y + r(4, 6), "#15858a")
        line(x, y, x, y + 2, "#3cc998")
        box(x, y, 1, 1, pick(("#adf576", "#6aeb91", "#89ef99")))
        if (i < 146 or i > 196) and r(0, 2):
            k = r(2, 5)
            line(x, y, x + r(-2, 2), y - k, "#2ab692")
            box(x, y - k, 1, 1, "#9fe879")
        if not r(0, 8):
            line(x, y + 4, x, y + r(8, 14), "#167d80")
        if (121 < i < 144 or i > 201) and not r(0, 6):
            sprig(x, y + 1, r(6, 12))
    for i in [125, 137, 200, 204, 217, 225, 230]:
        sprig(side * i, 213 - max(0, i - 192) // 4, r(6, 13))
    # Свисающие лианы и ближняя листва.
    for i in [117, 121, 130, 141, 148, 185, 188]:
        x = i * side
        y = 221
        h = r(10, 36)
        line(x, y, x, y + h, "#164266")
        for a in range(y, y + h, 3):
            disk(x + pick([-1, 1]), a, 1, 2, pick(["#207a84", "#166083", "#243b72"]))
    for i in range(178, CX, 3):
        y = 298 - min(52, (i - 178) // 2) + r(-6, 7)
        disk(i * side, y, r(5, 12), r(5, 11), "#282363")
        line(i * side, y, i * side, TOP + 300, "#121035", 5)
        for _ in range(4):
            disk(
                i * side + r(-3, 3),
                y + r(-5, 5),
                r(1, 4),
                r(1, 3),
                pick(["#151342", "#312672", "#3a3188"]),
            )


if __name__ == "__main__":
    sky()
    clouds()
    mountains()
    lake()
    bank(-1)
    bank(1)
    scene.save(Path(__file__).resolve().parents[1] / "assets" / "valley.png")
