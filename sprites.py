"""Элементы управления, знаки игроков и спрайты котов."""

import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from lettering import CREAM, INK, NEAREST, YELLOW, scale, stamp

ASSETS = Path(__file__).resolve().with_name("assets")
NAVY = "#251c54"
LILAC = "#9784e8"
PURPLE = "#59409e"

PIXELS = {
    "sound": (
        "    #    # ",
        "   ##     #",
        "  ###  #  #",
        "#####   # #",
        "#####   # #",
        "#####   # #",
        "  ###  #  #",
        "   ##     #",
        "    #    # ",
    ),
    "mute": (
        "    #      ",
        "   ##      ",
        "  ### #   #",
        "#####  # # ",
        "#####   #  ",
        "#####  # # ",
        "  ### #   #",
        "   ##      ",
        "    #      ",
    ),
    "full": (
        "####   ####",
        "####   ####",
        "##       ##",
        "##       ##",
        "           ",
        "           ",
        "           ",
        "##       ##",
        "##       ##",
        "####   ####",
        "####   ####",
    ),
    "window": (
        "  ##   ##  ",
        "  ##   ##  ",
        "####   ####",
        "####   ####",
        "           ",
        "           ",
        "           ",
        "####   ####",
        "####   ####",
        "  ##   ##  ",
        "  ##   ##  ",
    ),
    "help": (
        " ###### ",
        "########",
        "##    ##",
        "      ##",
        "    ### ",
        "   ###  ",
        "   ##   ",
        "        ",
        "   ##   ",
        "   ##   ",
    ),
    "home": (
        "     #     ",
        "    ###    ",
        "   #####   ",
        "  #######  ",
        " ######### ",
        "###########",
        " ######### ",
        " ###   ### ",
        " ###   ### ",
        " ###   ### ",
    ),
    "play": (
        "##       ",
        "####     ",
        "######   ",
        "######## ",
        "#########",
        "######## ",
        "######   ",
        "####     ",
        "##       ",
    ),
    "cup": (
        "  #######  ",
        "##o######o#",
        "# #o##### #",
        "# #o##### #",
        " ###+++### ",
        "   #+++#   ",
        "    +#+    ",
        "     #     ",
        "   #####   ",
        "  #######  ",
    ),
    "people": (
        "  ###   ### ",
        " ##### #####",
        " ##### #####",
        "  ###   ### ",
        "            ",
        "  ###   ### ",
        " ##### #####",
        "###### #####",
        "###### #####",
    ),
    "star": (
        "     #     ",
        "     #     ",
        "    #o#    ",
        "####oo#####",
        " #ooooooo# ",
        "  #o###o#  ",
        "  ##+++##  ",
        "  #++#++#  ",
        " #++# #++# ",
        " ##     ## ",
    ),
    "crown": (
        "        #        ",
        "       #o#       ",
        "#       #       #",
        "##     #o#     ##",
        "###   #oo+#   ###",
        "#o## #oooo+# ##+#",
        "#oo##oooooo##o++#",
        " #oooooooooooo+# ",
        " #oooooo*oooo++# ",
        " #+++++***+++++# ",
        "  #+++++*+++++#  ",
        "  #############  ",
        "  #oooooooo+++#  ",
        "  #############  ",
    ),
    "heart": (" ## ## ", "#######", "#######", "#######", " ##### ", "  ###  ", "   #   "),
}


@lru_cache(60)
def icon(name, color=CREAM, k=1):
    rows = PIXELS[name]
    im = Image.new("RGBA", (len(rows[0]), len(rows)))
    shades = {"#": color, "o": "#fff7a4", "+": "#ff9836", "*": "#fa397b"}
    if name == "star" and color != YELLOW:
        shades = {"#": color, "o": NAVY, "+": NAVY}
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c in shades:
                im.putpixel((x, y), (*bytes.fromhex(shades[c][1:]), 255))
    return scale(im, k)


def blit(im, sprite, cx, cy):
    im.paste(sprite, (cx - sprite.width // 2, cy - sprite.height // 2), sprite)


def tile(draw, x, y, w, h, fill, k=3):
    """Прямоугольник с пиксельными скосами."""
    draw.rectangle((x + k, y, x + w - 1 - k, y + h - 1), fill)
    draw.rectangle((x, y + k, x + w - 1, y + h - 1 - k), fill)
    if k > 1:
        j = k // 2
        draw.rectangle((x + j, y + k - j, x + w - 1 - j, y + h - 1 - k + j), fill)


def panel(d, cx, cy, w, h, border=PURPLE, fill=NAVY):
    x, y = cx - w // 2, cy - h // 2
    tile(d, x, y, w, h + 2, INK, 5)
    tile(d, x + 2, y + 2, w - 4, h - 4, border, 4)
    tile(d, x + 3, y + 3, w - 6, h - 6, fill, 3)


def sparkle(d, x, y, radius, color=CREAM):
    if radius < 1:
        return
    d.line((x - radius + 1, y, x + radius - 1, y), color)
    d.line((x, y - radius, x, y + radius), color)
    if radius > 2:
        d.rectangle((x - 1, y - 1, x + 1, y + 1), color)
    if radius > 4:
        d.line((x - 2, y, x + 2, y), CREAM)
        d.line((x, y - 2, x, y + 2), CREAM)
        d.rectangle((x - 1, y - 1, x + 1, y + 1), CREAM)


@lru_cache(64)
def sign(player, size, ghost=False):
    """Шаблоны для поля и табло. Контур остаётся контрастным на светлой клетке."""
    w = 19
    mask = Image.new("L", (w, w))
    d = ImageDraw.Draw(mask)
    if player == "X":
        for i in range(2, 17):
            tile(d, i - 2, i - 2, 5, 5, 255, 1)
            tile(d, 16 - i, i - 2, 5, 5, 255, 1)
        for i in range(3, 16):
            tile(d, i - 3, i - 3, 7, 7, 255, 2)
            tile(d, 15 - i, i - 3, 7, 7, 255, 2)
        shades = ["#1d4c9f", "#099bc6", "#32e4f6", "#7dffff", "#dcffff"]
    else:
        d.ellipse((0, 0, 18, 18), 255)
        d.ellipse((5, 5, 13, 13), 0)
        shades = ["#982264", "#df397e", "#ff679e", "#ff9fbb", "#fff1d6"]
    if ghost:
        im = Image.new("RGBA", (w, w))
        stamp(im, "#5a91b7" if player == "X" else "#ac699d", 0, 0, mask)
    else:
        im = Image.new("RGBA", (w + 4, w + 6))
        blank = Image.new("L", im.size)
        blank.paste(mask, (2, 2))
        outline = blank.filter(ImageFilter.MaxFilter(3))
        for i in (0, 1, 2):
            stamp(im, INK, 0, i, outline)
        for i in (2, 1):
            stamp(im, shades[0], 0, i, blank)
        stamp(im, shades[2], 0, 0, blank)
        for x, y, i in [(0, -2, 1), (1, 2, 3), (0, 1, 4)]:
            edge = ImageChops.subtract(blank, ImageChops.offset(blank, x, y))
            stamp(im, shades[i], 0, 0, edge)
    return im.resize((size, round(im.height * size / im.width)), NEAREST)


class Cats:
    def __init__(self):
        self.sprites = {}
        for player in "XO":
            with Image.open(ASSETS / f"cat{player}.png") as sprite:
                for i, pose in enumerate(["idle", "blink", "happy", "sad"]):
                    for j in range(3):
                        box = (48 * j, 44 * i, 48 * (j + 1), 44 * (i + 1))
                        self.sprites[player, pose, j] = scale(sprite.crop(box), 2)

    def draw(self, im, side, x, ground, t, mood="idle", crown=False, jump=0):
        timer = t + (0 if side == "X" else 1.7)
        phase = math.sin(timer * 3.1)
        if mood == "idle" and timer % 4.5 > 4.32:
            mood = "blink"
        if mood == "happy":
            jump += int(10 * max(0, math.sin(t * 7)))
        tail = round(math.sin(timer * 5)) + 1
        cat = self.sprites[side, mood, tail]
        # При вдохе двигается голова, лапы остаются на опоре.
        if phase > 0 and mood != "sad":
            top = cat.crop((0, 0, 96, 59))
            bottom = cat.crop((0, 57, 96, 88))
            cat = Image.new("RGBA", (96, 90))
            cat.paste(bottom, (0, 59))
            cat.paste(top, (0, 0), top)
        base = ground - jump
        d = ImageDraw.Draw(im)
        d.ellipse((x - 29, ground - 1, x + 29, ground + 3), "#15546d")
        im.paste(cat, (x - 48, base - cat.height + 2), cat)
        if crown:
            blit(im, icon("crown", INK, 2), x, base - cat.height + 1)
