"""Значок приложения из тех же спрайтов, что и игровое поле."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PIL import Image, ImageDraw

from sprites import ASSETS, blit, sign, tile

im = Image.new("RGBA", (64, 64))
d = ImageDraw.Draw(im)
tile(d, 0, 0, 64, 64, "#160d3b", 10)
tile(d, 2, 2, 60, 60, "#8771e8", 9)
tile(d, 4, 4, 56, 56, "#322660", 8)
blit(im, sign("X", 34), 21, 21)
blit(im, sign("O", 35), 43, 42)
im.resize((256, 256), 0).save(
    ASSETS / "game.ico", sizes=[(i, i) for i in [16, 24, 32, 48, 64, 128, 256]]
)
