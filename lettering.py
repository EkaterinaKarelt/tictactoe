"""Собственные пиксельные буквы. Системные шрифты не нужны."""

from functools import lru_cache

from PIL import Image, ImageChops, ImageDraw, ImageFilter

INK = "#180f39"
CREAM = "#fff8e6"
BLUE = "#55faff"
PINK = "#ff81b4"
YELLOW = "#ffdb57"
COLORS = {"X": BLUE, "O": PINK}
NEAREST = Image.Resampling.NEAREST

# Одна строка цифр кодирует символ высотой 7 пикселей.
# Пять младших битов каждой цифры задают ряд точек.
ABC = {
    "А": "EHHVHHH",
    "Б": "VGGUHHU",
    "В": "UHHUHHU",
    "Г": "VGGGGGG",
    "Д": "EAAAAVH",
    "Е": "VGGUGGV",
    "Ё": "A0VGUGV",
    "Ж": "LLLELLL",
    "З": "UH161HU",
    "И": "HHJLPHH",
    "Й": "A4HJLPH",
    "К": "HIKOKIH",
    "Л": "7AAAAAH",
    "М": "HRLLHHH",
    "Н": "HHHVHHH",
    "О": "EHHHHHE",
    "П": "VHHHHHH",
    "Р": "UHHUGGG",
    "С": "EHGGGHE",
    "Т": "V444444",
    "У": "HHHF11E",
    "Ф": "4ELLE44",
    "Х": "HHA4AHH",
    "Ц": "HHHHHV1",
    "Ч": "HHHF111",
    "Ш": "HLLLLLV",
    "Щ": "HLLLLV1",
    "Ъ": "O88E99E",
    "Ы": "HHHTLLT",
    "Ь": "GGGUHHU",
    "Э": "EH171HE",
    "Ю": "ILLTLLI",
    "Я": "FHHF59H",
    "0": "EHHHHHE",
    "1": "4C4444E",
    "2": "EH1248V",
    "3": "U1161HU",
    "4": "26AIV22",
    "5": "VGGU1HU",
    "6": "EGGUHHE",
    "7": "V112488",
    "8": "EHHEHHE",
    "9": "EHHF11E",
    " ": "0000000",
    "-": "000V000",
    ":": "0400040",
    "!": "4444404",
    "?": "EH12404",
    ".": "0000004",
    ",": "0000048",
    "+": "004E400",
    "/": "1124488",
    "E": "VGGUGGV",
    "N": "HPJLHHH",
    "T": "V444444",
    "R": "UHHUKIH",
    "F": "VGGUGGG",
    "S": "FGGE11U",
    "C": "EHGGGHE",
    "M": "HRLLHHH",
    "X": "HHA4AHH",
    "O": "EHHHHHE",
}

# Более широкое начертание для кнопок и логотипа.
BOLD = {
    "А": "3C 7E E7 E7 FF FF E7 E7 E7",
    "Б": "FF FF E0 FE FF E7 E7 FF FE",
    "В": "FE FF E7 FE FE E7 E7 FF FE",
    "Г": "FF FF E0 E0 E0 E0 E0 E0 E0",
    "Д": "3E 3E 36 36 36 66 FF FF C3",
    "Е": "FF FF E0 FC FC E0 E0 FF FF",
    "Ж": "DB DB DB 7E 3C 7E DB DB DB",
    "З": "7C FE C7 0E 0E C7 C7 FE 7C",
    "И": "C7 C7 CF DF FF FB F3 E3 E3",
    "Й": "24 18 00 C7 CF DF FB F3 E3",
    "К": "E7 E7 EE FC F8 FC EE E7 E7",
    "Л": "3F 7F 77 77 77 77 77 E7 C7",
    "М": "C3 E7 FF FF DB C3 C3 C3 C3",
    "Н": "E7 E7 E7 FF FF E7 E7 E7 E7",
    "О": "7E FF E7 E7 E7 E7 E7 FF 7E",
    "П": "FF FF E7 E7 E7 E7 E7 E7 E7",
    "Р": "FE FF E7 E7 FF FE E0 E0 E0",
    "С": "7F FF E0 E0 E0 E0 E0 FF 7F",
    "Т": "FF FF 3C 3C 3C 3C 3C 3C 3C",
    "У": "E7 E7 E7 7F 3F 07 07 FE FC",
    "Х": "C3 E7 7E 3C 3C 3C 7E E7 C3",
    "Ч": "E7 E7 E7 E7 FF 7F 07 07 07",
    "Ш": "DB DB DB DB DB DB DB FF FF",
    "Ы": "E3 E3 E3 FB FF DB DB FF FB",
    "Ь": "E0 E0 E0 FE FF E7 E7 FF FE",
    "Ю": "CE DF DB FB FB DB DB DF CE",
    "Я": "7F FF E7 E7 FF 7F 3F 77 E7",
    "!": "3C 3C 3C 3C 3C 3C 00 3C 3C",
    " ": "00 00 00 00 00 00 00 00 00",
    "0": "7E FF E7 E7 E7 E7 E7 FF 7E",
    "1": "0C 1C 3C 1C 1C 1C 1C 7E 7E",
    "2": "7E FF C7 07 3E 78 E0 FF FF",
    "3": "FE FF 07 3E 3E 07 07 FF FE",
    ":": "00 3C 3C 00 00 00 3C 3C 00",
}
BOLD["X"], BOLD["O"] = BOLD["Х"], BOLD["О"]


@lru_cache(384)
def letters(text, heavy=False, spacing=1):
    w, h = (8, 9) if heavy else (5, 7)
    mask = Image.new("L", (len(text) * (w + spacing) - spacing, h))
    draw = ImageDraw.Draw(mask)
    for i, char in enumerate(text.upper()):
        if heavy:
            rows = [int(c, 16) for c in BOLD[char].split()]
        else:
            rows = [int(c, 32) for c in ABC[char]]
        for y, row in enumerate(rows):
            for j in range(w):
                if row & (1 << (w - j - 1)):
                    draw.point((i * (w + spacing) + j, y), 255)
    return mask


def scale(mask, factor):
    if factor == 1:
        return mask
    return mask.resize((int(mask.width * factor), int(mask.height * factor)), NEAREST)


def stamp(im, color, x, y, mask):
    im.paste(color, (x, y, x + mask.width, y + mask.height), mask)


def text(im, x, y, label, color=CREAM, size=1, heavy=False, shadow=None, left=False, spacing=1):
    m = scale(letters(label, heavy, spacing), size)
    if not left:
        x -= m.width // 2
    y -= m.height // 2
    if shadow:
        stamp(im, shadow, x + size, y + size, m)
    stamp(im, color, x, y, m)


@lru_cache(16)
def title(label, side, size):
    """Рельефные буквы с раздельными палитрами для X и O."""
    if side == "X":
        shades = ["#25419e", "#228eda", "#00b5d8", "#29eaf1", "#88ffff", "#fcffff"]
    elif side == "O":
        shades = ["#93257f", "#c52d80", "#ed4f8e", "#ff82ab", "#ffc3c9", "#fff6e8"]
    else:
        shades = ["#a93254", "#e9583a", "#ff9f35", "#ffd547", "#fff290", "#ffffed"]
    face = scale(letters(label, True), size)
    pad, depth = size + 1, size * 2
    w, h = face.width + pad * 2, face.height + pad * 2 + depth
    m = Image.new("L", (w, h))
    m.paste(face, (pad, pad))
    border = m.filter(ImageFilter.MaxFilter(pad * 2 + 1))
    logo = Image.new("RGBA", (w, h))
    for j in range(depth + 1):
        stamp(logo, INK, 0, j, border)
    for j in range(depth, 0, -1):
        stamp(logo, shades[0], 0, j, m)
    gradient = Image.new("RGBA", (w, h))
    g = ImageDraw.Draw(gradient)
    levels = (5, 4, 4, 4, 3, 3, 3, 2, 2)
    for i, level in enumerate(levels):
        top = pad + i * size
        g.rectangle((0, top, w, top + size - 1), shades[level])
    logo.paste(gradient, (0, 0), m)
    lip = max(1, size // 2)
    for dx, dy, col in [(-lip, -lip, shades[1]), (lip, lip, shades[-1])]:
        edge = ImageChops.subtract(m, ImageChops.offset(m, dx, dy))
        stamp(logo, col, 0, 0, edge)
    return logo


def logo(im, x, y, label, color, size):
    part = title(label, color, size)
    im.paste(part, (x - part.width // 2, y - size - 1), part)
