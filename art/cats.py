"""Спрайты котов. Координаты относятся к сетке 48 × 44."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

ASSETS = Path(__file__).resolve().parents[1] / "assets"
INK = "#180f38"
WHITE = "#fff9e8"


def kitten(player, pose, tail):
    if player == "X":
        dark, low, mid, light, high = "#2943a1", "#1288c6", "#21d5e0", "#65f8ef", "#d0fffc"
        accent, scarf, edge = "#d489ff", "#7536c0", "#441c86"
        sock = "#b2cfed"
    else:
        dark, low, mid, light, high = "#842771", "#cf397c", "#fb689a", "#ff9eb5", "#ffdde1"
        accent, scarf, edge = "#ffcf49", "#ff7636", "#b62658"
        sock = "#ffc2c4"
    im = Image.new("RGBA", (48, 44))
    d = ImageDraw.Draw(im)

    def b(x, y, w, h, c):
        d.rectangle((x, y, x + w - 1, y + h - 1), c)

    def p(c, *pts):
        d.polygon(pts, c)

    def stroke(c, thick, *pts):
        d.line(pts, c, thick, joint="curve")

    # Полосатый хвост.
    x = 4 + tail
    y = 26 - abs(tail)
    p(
        INK,
        (21, 34),
        (14, 33),
        (11, 31),
        (10, 28),
        (x + 3, y - 3),
        (x + 2, y - 4),
        (x - 2, y - 4),
        (x - 4, y - 2),
        (x - 4, y + 2),
        (4, 33),
        (7, 37),
        (12, 39),
        (22, 39),
    )
    p(
        low,
        (16, 35),
        (10, 33),
        (8, 29),
        (x + 2, y - 2),
        (x - 2, y - 2),
        (x - 2, y + 2),
        (6, 33),
        (9, 36),
        (13, 37),
        (16, 37),
    )
    b(x - 2, y - 2, 5, 4, mid)
    b(x - 1, y - 2, 3, 1, high)
    stroke(mid, 2, (6, 31), (9, 34), (13, 35))
    stroke(dark, 2, (10, 34), (9, 36))
    stroke(dark, 2, (x - 1, y + 2), (x + 3, y + 1))

    # Туловище, живот и лапы.
    p(INK, (13, 27), (18, 24), (34, 24), (37, 31), (37, 38), (33, 40), (11, 40), (11, 32))
    b(13, 31, 22, 8, low)
    b(15, 28, 18, 8, mid)
    b(14, 32, 5, 2, light)
    b(10, 38, 12, 5, INK)
    b(26, 38, 12, 5, INK)
    for i in [11, 27]:
        b(i, 37, 8, 4, INK)
        b(i + 1, 39, 7, 2, sock)
        b(i + 2, 38, 5, 2, WHITE)
        b(i + 5, 40, 1, 1, dark)
    b(20, 33, 12, 5, sock)
    b(22, 33, 9, 5, WHITE)
    b(33, 31, 5, 6, INK)
    b(34, 31, 2, 4, light)
    b(33, 35, 3, 2, WHITE)
    b(15, 33, 6, 5, dark)
    b(14, 31, 5, 5, mid)
    b(15, 35, 5, 2, WHITE)
    b(14, 31, 2, 3, light)

    # Шарф.
    p(INK, (20, 27), (10, 25), (5, 26), (8, 29), (6, 32), (13, 31), (19, 29))
    p(scarf, (19, 27), (11, 27), (8, 26), (10, 29), (9, 30), (13, 30))
    b(10, 27, 6, 1, accent)
    b(14, 25, 22, 6, INK)
    b(16, 28, 18, 4, edge)
    b(16, 28, 18, 2, scarf)
    b(17, 29, 4, 1, accent)
    b(32, 29, 2, 1, accent)
    b(22, 29, 10, 6, INK)
    b(24, 28, 6, 8, INK)
    b(23, 29, 8, 6, dark)
    if player == "X":
        for i in range(5):
            b(24 + i, 29 + i, 2, 2, high)
            b(28 - i, 29 + i, 2, 2, high)
    else:
        b(25, 29, 4, 6, high)
        b(24, 30, 6, 4, high)
        b(26, 31, 2, 2, dark)

    # Круглая голова с острыми ушками.
    def head(c, *rows):
        for y, x, end, h in rows:
            b(x, y, end - x + 1, h, c)

    head(
        INK,
        (9, 12, 36, 3),
        (12, 10, 39, 3),
        (15, 9, 40, 9),
        (24, 11, 38, 2),
        (26, 14, 36, 2),
        (28, 19, 33, 1),
        (6, 17, 34, 4),
    )
    p(INK, (10, 16), (10, 3), (12, 1), (14, 1), (23, 8))
    p(INK, (27, 8), (35, 1), (37, 1), (39, 3), (39, 16))
    b(10, 2, 3, 6, INK)
    b(36, 2, 3, 5, INK)
    p(mid, (12, 14), (12, 3), (14, 3), (22, 10))
    p(mid, (28, 10), (35, 3), (36, 3), (37, 16))
    p(low, (14, 12), (14, 6), (20, 11))
    p(low, (31, 11), (35, 5), (36, 13))
    p("#ff8b9b", (14, 12), (14, 7), (18, 11))
    p("#ff8b9b", (32, 10), (35, 6), (35, 12))
    b(15, 10, 2, 3, "#ffc5b4")
    b(34, 9, 1, 2, "#ffc5b4")
    b(12, 4, 1, 8, light)
    b(13, 3, 2, 1, high)
    b(35, 3, 2, 1, high)
    b(37, 5, 1, 6, light)
    head(
        mid,
        (8, 18, 32, 2),
        (10, 17, 33, 2),
        (12, 13, 36, 2),
        (14, 12, 37, 3),
        (17, 11, 38, 6),
        (23, 13, 36, 2),
        (25, 16, 34, 1),
    )
    b(11, 17, 2, 5, low)
    b(13, 23, 5, 2, low)
    b(16, 25, 6, 1, low)
    # Отблески и полоски шерсти.
    b(19, 8, 13, 2, light)
    b(17, 10, 4, 2, light)
    b(14, 12, 4, 2, light)
    b(13, 14, 3, 2, light)
    b(13, 14, 2, 1, high)
    b(17, 10, 2, 1, high)
    b(20, 8, 6, 1, high)
    b(32, 10, 2, 1, high)
    for i in (22, 26, 30):
        b(i, 8, 2, 3 if i == 26 else 2, low)
    b(11, 17, 4, 2, low)
    b(11, 21, 4, 1, dark)
    b(38, 17, 1, 2, low)
    # Щёки и мордочка.
    head(WHITE, (18, 24, 31, 2), (20, 20, 35, 2), (22, 16, 37, 2), (24, 17, 36, 1), (25, 20, 34, 1))
    b(16, 24, 3, 1, sock)
    b(20, 25, 3, 1, sock)
    b(19, 26, 15, 1, sock)
    for i in [16, 34]:
        b(i, 20, 4, 2, "#ff6e86")
        b(i + 1, 20, 2, 1, "#ffb9a3")
    for x in (20, 32):
        if pose == "blink":
            b(x, 17, 4, 2, INK)
        elif pose == "happy":
            b(x - 1, 16, 2, 2, INK)
            b(x, 15, 4, 2, INK)
            b(x + 3, 16, 2, 2, INK)
        elif pose == "sad":
            b(x, 17, 4, 2, INK)
            b(x + (3 if x == 20 else 0), 16, 2, 2, INK)
            b(x + 1, 19, 2, 3, "#60cfff")
        else:
            b(x, 14, 4, 6, INK)
            b(x + 1, 13, 2, 1, INK)
            b(x + 1, 14, 2, 2, "white")
            b(x + 2, 18, 1, 1, "#a399ec")
    b(27, 19, 2, 2, INK)
    if pose == "happy":
        b(25, 21, 6, 2, INK)
        b(26, 23, 4, 1, INK)
        b(27, 22, 2, 2, "#ff6e86")
    elif pose == "sad":
        b(26, 21, 4, 1, INK)
    else:
        b(25, 21, 2, 1, INK)
        b(29, 21, 2, 1, INK)
        b(24, 20, 1, 1, INK)
        b(31, 20, 1, 1, INK)
    # Наружная обводка со стороны заката.
    b(39, 16, 1, 6, "#ffebac")
    b(38, 13, 1, 3, "#ffebac")
    b(37, 23, 2, 1, "#ffecbe")
    if player == "O":
        im = ImageOps.mirror(im)
    return im


if __name__ == "__main__":
    for side in "XO":
        sheet = Image.new("RGBA", (48 * 3, 44 * 4))
        for i, pose in enumerate(["idle", "blink", "happy", "sad"]):
            for j in range(3):
                sheet.paste(kitten(side, pose, j), (j * 48, i * 44))
        sheet.save(ASSETS / f"cat{side}.png")
