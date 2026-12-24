"""Экраны игры. Все координаты относятся к виртуальной пиксельной сетке."""

import math
from random import Random

from PIL import Image, ImageDraw

from lettering import BLUE, COLORS, CREAM, INK, PINK, YELLOW, logo, text
from sprites import (
    ASSETS,
    LILAC,
    NAVY,
    PURPLE,
    Cats,
    blit,
    icon,
    panel,
    sign,
    sparkle,
    tile,
)


class View:
    def __init__(self):
        with Image.open(ASSETS / "valley.png") as original:
            self.valley = original.convert("RGB")
        self.cats = Cats()
        rnd = Random(23)
        self.stars = [
            (rnd.randint(-410, 410), rnd.randint(-165, 101), rnd.random() * 7) for _ in range(150)
        ]
        self.flies = [
            (rnd.choice((-1, 1)) * rnd.randint(111, 315), rnd.randint(166, 275), rnd.randint(1, 75))
            for _ in range(44)
        ]
        self.confetti = [
            (
                rnd.randint(-340, 340),
                rnd.randrange(360),
                rnd.randrange(32, 78),
                rnd.choice([BLUE, CREAM, PINK, YELLOW, "#99fe75"]),
            )
            for _ in range(115)
        ]

    def render(self, game, w, h, t):
        self.game, self.match, self.t = game, game.match, t
        self.cx, self.top = w // 2, (h - 300) // 2
        # При изменении окна открывается бо́льшая часть неба или берегов.
        x0 = (self.valley.width - w) // 2
        y0 = (self.valley.height - h) // 2
        self.im = self.valley.crop((x0, y0, x0 + w, y0 + h))
        self.d = ImageDraw.Draw(self.im)
        self.targets = {}
        self.background()
        if game.screen == "menu":
            self.menu()
        elif game.screen == "game":
            self.board()
        else:
            self.final()
        self.toolbar()
        if game.overlay:
            self.dialog()
        return self.im, self.targets

    def background(self):
        for x, y, phase in self.stars:
            radius = round(math.cos(phase + self.t * 2) * 1.5 + 0.7)
            sparkle(self.d, self.cx + x, self.top + y, radius, CREAM)
        for x, y, phase in self.flies:
            k = phase + self.t
            radius = round(math.sin(k * 0.92) * 1.2 + 0.5)
            px = self.cx + x + int(math.cos(k * 0.9) * 6)
            py = self.top + y + int(math.sin(k * 0.65) * 8)
            sparkle(self.d, px, py, radius, YELLOW if phase % 2 else "#a5ffcc")
        for i in range(13):
            y = int((i * 17 + self.t * 4) % 100)
            dx = int(45 * math.sin(1.7 * i + 0.5 * self.t))
            if math.sin(i + self.t * 3) > 0.42:
                sparkle(self.d, self.cx + dx, self.top + 195 + y, 1, "#ffcae5")

    def hot(self, key):
        return key == self.game.hover or key == self.game.focus

    def target(self, key, cx, cy, w, h):
        x, y = cx - w // 2, cy - h // 2
        self.targets[key] = (x, y, x + w, y + h)
        return x, y

    def toolbar(self):
        w = self.im.width
        buttons = [("full", w - 22), ("sound", w - 53), ("help", w - 84)]
        if self.game.screen == "game":
            buttons.append(("home", 22))
        for key, x in buttons:
            y = 21
            pic = key
            if key == "sound" and not self.game.sound.enabled:
                pic = "mute"
            if key == "full" and self.game.fullscreen:
                pic = "window"
            self.target(key, x, y, 25, 25)
            selected = self.hot(key)
            down = self.game.pressed == key
            panel(
                self.d,
                x,
                y + int(down),
                25,
                24,
                YELLOW if selected else "#7760bf",
                "#513891" if selected else "#2b225f",
            )
            blit(self.im, icon(pic, YELLOW if selected else CREAM), x, y + int(down))

    def button(self, key, label, y, width, primary=True, arrow=False):
        h = 38 if primary else 26
        cx = self.cx
        x, top = self.target(key, cx, y, width, h)
        hot = self.hot(key)
        down = self.game.pressed == key
        d = self.d
        if not primary:
            panel(
                d, cx, y + int(down), width, h, YELLOW if hot else LILAC, "#49317e" if hot else NAVY
            )
            text(self.im, cx, y + int(down), label, YELLOW if hot else CREAM, 1, True)
            return
        rise = 3 if down else (-1 if hot else 0)
        tile(d, x, top + rise, width, h + 2 - rise, INK, 6)
        tile(d, x + 3, top + 3 + rise, width - 6, h - 4 - rise, "#ae424a", 4)
        tile(d, x + 3, top + 3 + rise, width - 6, h - 6, "#f4802a", 4)
        tile(d, x + 3, top + 3 + rise, width - 6, h - 10, "#fff9b0", 4)
        tile(d, x + 4, top + 6 + rise, width - 8, h - 12, "#ffe763" if hot else "#ffd040", 3)
        tile(d, x + 4, top + 6 + rise, width - 8, 11, "#fff489" if hot else "#ffe557", 3)
        d.line((x + 9, top + 4 + rise, x + width - 10, top + 4 + rise), CREAM)
        d.line((x + 7, top + 6 + rise, x + 7, top + 9 + rise), CREAM, 2)
        text(self.im, cx + 11 * arrow, y - 1 + rise, label, "#33183a", 2, True)
        if arrow:
            blit(self.im, icon("play", "#33183a", 2), cx - width // 2 + 21, y - 2 + rise)

    def cat(self, side, mood="idle", crown=False, jump=0):
        self.cats.draw(
            self.im,
            side,
            self.cx + (-169 if side == "X" else 169),
            self.top + 214,
            self.t,
            mood,
            crown,
            jump,
        )

    def menu(self):
        c, base = self.cx, self.top
        bob = round(1.5 * math.sin(self.t * 1.8))
        logo(self.im, c, base + 40 + bob, "КРЕСТИКИ", "X", 4)
        logo(self.im, c, base + 87 + bob, "НОЛИКИ", "O", 4)
        for side in (-1, 1):
            for i, (dx, dy, r) in enumerate(
                [(132, 106, 7), (147, 96, 3), (126, 90, 2), (157, 56, 4), (67, 32, 3)]
            ):
                size = r + round(math.sin(self.t * 3 + i))
                sparkle(self.d, c + side * dx, base + dy + bob, size, YELLOW if not i else CREAM)
        for side in "XO":
            self.cat(side)
        self.button("play", "ИГРАТЬ", base + 215, 158, True, True)
        self.description(base + 259, True)

    def description(self, y, people=False):
        x = self.cx
        if people:
            panel(self.d, x, y, 174, 23, PURPLE, "#231a50")
            blit(self.im, icon("people", BLUE), x - 71, y)
            text(self.im, x - 37, y, "2 ИГРОКА")
            self.d.line((x - 5, y - 4, x - 5, y + 4), LILAC)
            x += 42
        else:
            panel(self.d, x, y, 98, 23, PURPLE, "#231a50")
        blit(self.im, icon("cup", YELLOW), x - 34, y)
        text(self.im, x + 6, y, "ДО 3 ПОБЕД")

    def player(self, side):
        m = self.match
        x = self.cx + (-169 if side == "X" else 169)
        y = self.top + 83
        active = side == (m.result or m.turn)
        color = COLORS[side]
        # Цифра и три звезды показывают прогресс до победы.
        panel(self.d, x, y, 86, 56, color if active else "#6955ab", NAVY)
        if active:
            self.d.polygon([(x - 7, y + 28), (x + 7, y + 28), (x, y + 35)], INK)
            self.d.polygon([(x - 5, y + 26), (x + 5, y + 26), (x, y + 31)], color)
        blit(self.im, sign(side, 24), x - 18, y - 9)
        text(self.im, x + 14, y - 8, str(m.scores[side]), CREAM, 2, True, INK)
        for i in range(3):
            col = YELLOW if i < m.scores[side] else "#7866b3"
            blit(self.im, icon("star", col), x + (i - 1) * 18, y + 14)
        mood = "idle"
        if m.result in COLORS:
            mood = "happy" if m.result == side else "sad"
        age = self.t - self.game.last_time
        jump = 0
        if self.game.last_cell is not None and m.board[self.game.last_cell] == side and age < 0.30:
            jump = round(7 * math.sin(max(0, age) * math.pi / 0.30))
        self.cat(side, mood, False, jump)

    def cell(self, i, x, y):
        m = self.match
        key = "cell" + str(i)
        value = m.board[i]
        self.target(key, x, y, 56, 56)
        can_play = not value and not m.result
        selected = self.hot(key) and can_play
        win = i in (m.winning_line or ())
        highlight = win or selected
        edge = YELLOW if win else (COLORS[m.turn] if selected else "#62529f")
        fill = "#584285" if win else ("#423b7b" if selected else "#312b66")
        if self.game.pressed == key and can_play:
            y += 1
        d = self.d
        tile(d, x - 28, y - 28, 56, 56, "#140e34", 4)
        tile(d, x - 27, y - 27, 54, 54, edge if highlight else "#201847", 4)
        tile(d, x - 27, y - 27, 54, 51, edge, 4)
        tile(d, x - 25, y - 25, 50, 48, fill, 3)
        if value:
            age = self.t - self.game.last_time
            size = 40
            if i == self.game.last_cell and age < 0.22:
                size += round(5 * math.sin(15 * max(0, age)))
            blit(self.im, sign(value, size), x, y - 1)
            if win:
                sparkle(d, x + 19, y - 19, 3 + round(math.sin(7 * self.t + i)), YELLOW)
                sparkle(d, x - 19, y + 17, 2, YELLOW)
        elif selected:
            blit(self.im, sign(m.turn, 31, True), x, y - 1)

    def board(self):
        m = self.match
        x, y = self.cx, self.top
        text(self.im, x, y + 13, f"ПАРТИЯ {m.round_number}", "#dccffd", shadow=INK)
        if not m.result:
            text(self.im, x - 14, y + 35, "ХОДИТ", CREAM, 2, True, INK)
            blit(self.im, sign(m.turn, 25), x + 49, y + 34)
        elif m.result == "draw":
            text(self.im, x, y + 35, "НИЧЬЯ", YELLOW, 2, True, INK)
        else:
            text(self.im, x - 14, y + 35, "ПОБЕДА", YELLOW, 2, True, INK)
            blit(self.im, sign(m.result, 25), x + 58, y + 34)
        for side in "XO":
            self.player(side)
        panel(self.d, x, y + 151, 194, 194, LILAC, "#342568")
        tile(self.d, x - 91, y + 60, 182, 182, INK, 4)
        for i in range(9):
            self.cell(i, x + (i % 3 - 1) * 59, y + 151 + (i // 3 - 1) * 59)
        if m.result and not m.winner:
            self.button("next", "ДАЛЬШЕ", y + 274, 149)
        elif not m.result:
            self.description(y + 273)

    def final(self):
        x, base = self.cx, self.top
        winner = self.match.winner
        for dx, y, speed, col in self.confetti:
            k = self.t * speed + y
            px = x + dx + round(10 * math.sin(k / 36))
            py = base + int(k % 360) - 32
            self.d.line((px, py, px + round(math.sin(k / 14) * 2), py + 2), col, 2)
        for side in "XO":
            won = winner == side
            self.cat(side, "happy" if won else "sad", won)
        logo(self.im, x, base + 42, "ПОБЕДА!", "gold", 4)
        panel(self.d, x, base + 116, 213, 27, COLORS[winner])
        text(self.im, x, base + 116, "ИГРОК " + winner + " ВЫИГРАЛ МАТЧ", CREAM, 1, True)
        scores = self.match.scores
        panel(self.d, x, base + 159, 168, 47, "#af89ed")
        for dx, side in [(-61, "X"), (61, "O")]:
            blit(self.im, sign(side, 28), x + dx, base + 158)
        text(self.im, x, base + 159, str(scores["X"]) + ":" + str(scores["O"]), CREAM, 3, True, INK)
        self.button("restart", "НОВЫЙ МАТЧ", base + 216, 207)
        self.button("exit", "ВЫХОД", base + 259, 97, False)

    def dialog(self):
        x, y = self.cx, self.top
        self.im = Image.blend(self.im, Image.new("RGB", self.im.size, "#0e0828"), 0.72)
        self.d = ImageDraw.Draw(self.im)
        self.targets = {}
        if self.game.overlay == "help":
            panel(self.d, x, y + 150, 307, 244, LILAC)
            text(self.im, x, y + 55, "КАК ИГРАТЬ", YELLOW, 2, True, INK)
            for i, row in enumerate(
                [
                    "ДВА ИГРОКА ХОДЯТ ПО ОЧЕРЕДИ.",
                    "ПЕРВЫМ ВСЕГДА ХОДИТ X.",
                    "СОБЕРИТЕ ТРИ СВОИХ ЗНАКА В РЯД",
                    "ПО ПРЯМОЙ ИЛИ ПО ДИАГОНАЛИ.",
                    "ЗА ПОБЕДУ В ПАРТИИ ДАЁТСЯ ОЧКО.",
                    "ПРИ НИЧЬЕ СЧЁТ НЕ МЕНЯЕТСЯ.",
                    "МАТЧ ИДЁТ ДО ТРЁХ ПОБЕД.",
                ]
            ):
                text(self.im, x, y + 81 + i * 13, row, BLUE if i == 6 else CREAM)
            self.d.line((x - 118, y + 174, x + 118, y + 174), PURPLE)
            text(self.im, x, y + 189, "ХОД - МЫШЬ ИЛИ ЦИФРЫ ОТ 1 ДО 9")
            text(self.im, x, y + 203, "КЛЕТКИ СЧИТАЮТСЯ СЛЕВА НАПРАВО,")
            text(self.im, x, y + 217, "НАЧИНАЯ С ВЕРХНЕГО РЯДА.")
            self.button("close", "ПОНЯТНО", y + 243, 115, False)
        else:
            panel(self.d, x, y + 150, 287, 156, LILAC)
            text(self.im, x, y + 100, "ВЫЙТИ В МЕНЮ?", YELLOW, 2, False, INK)
            text(self.im, x, y + 124, "ТЕКУЩИЙ СЧЁТ БУДЕТ СБРОШЕН.")
            self.button("close", "ПРОДОЛЖИТЬ", y + 157, 141, False)
            self.button("menu", "В МЕНЮ", y + 193, 141, False)
