"""Крестики-нолики для двух игроков. Запуск из папки проекта: python main.py."""

import ctypes
import math
import sys
import time
import tkinter as tk

from PIL import ImageTk

from lettering import INK, NEAREST
from match import Match
from sound import Sound
from sprites import ASSETS
from view import View


def configure_window(root):
    root.title("Крестики-нолики")
    root.configure(background=INK)
    root.minsize(720, 480)
    left, top = 0, 0
    area_w, area_h = root.winfo_screenwidth(), root.winfo_screenheight()
    if sys.platform == "win32":
        from ctypes.wintypes import RECT

        area = RECT()
        if ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(area), 0):
            left, top = area.left, area.top
            area_w, area_h = area.right - left, area.bottom - top
        root.iconbitmap(str(ASSETS / "game.ico"))
    scale = max(1.6, min((area_w - 60) / 480, (area_h - 95) / 300, 3.0))
    scale = math.floor(scale * 4) / 4
    width, height = round(480 * scale), round(300 * scale)
    x = left + max(0, (area_w - width) // 2)
    y = top + max(0, (area_h - height - 40) // 2)
    root.geometry(f"{width}x{height}+{x}+{y}")


class Game:
    """Управляет окном, переходами между экранами и вводом."""

    def __init__(self, root):
        configure_window(root)
        self.root = root
        self.canvas = tk.Canvas(root, bg=INK, highlightthickness=0, borderwidth=0)
        self.canvas.pack(fill="both", expand=True)
        self.layer = self.canvas.create_image(0, 0, anchor="nw")
        self.photo = None
        self.width = self.height = 0
        self.view = View()
        self.match = Match()
        self.sound = Sound()
        self.screen = "menu"
        self.overlay = None
        self.fullscreen = False
        self.closed = False
        self.targets = {}
        self.focus = self.hover = self.pressed = None
        self.last_cell = None
        self.last_time = 0
        self.begin = time.monotonic()
        self.held = set()
        self.timer = None
        self.canvas.bind("<Configure>", self._resize)
        self.canvas.bind("<Motion>", self._motion)
        self.canvas.bind("<Leave>", self._leave)
        self.canvas.bind("<ButtonPress-1>", self._press)
        self.canvas.bind("<ButtonRelease-1>", self._release)
        root.bind("<KeyPress>", self._key)
        root.bind("<KeyRelease>", lambda e: self.held.discard(e.keycode))
        root.bind("<FocusOut>", self._blur)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.canvas.focus_set()
        self.timer = root.after(40, self._tick)

    def now(self):
        return time.monotonic() - self.begin

    def _resize(self, event):
        self.width, self.height = event.width, event.height
        self.hover = self.pressed = None
        self._draw()

    def _draw(self):
        if self.closed or min(self.width, self.height) < 2:
            return
        # Масштаб одинаков по двум осям. На очень узком окне остаются поля.
        unit = min(self.width / 432, self.height / 300)
        w = min(960, round(self.width / unit))
        h = min(660, round(self.height / unit))
        fw, fh = min(self.width, round(w * unit)), min(self.height, round(h * unit))
        left, top = (self.width - fw) // 2, (self.height - fh) // 2
        scene, buttons = self.view.render(self, w, h, self.now())
        self.targets = {
            k: (
                left + round(x0 * fw / w),
                top + round(y0 * fh / h),
                left + round(x1 * fw / w),
                top + round(y1 * fh / h),
            )
            for k, (x0, y0, x1, y1) in buttons.items()
        }
        frame = scene.resize((fw, fh), NEAREST)
        if self.photo and (self.photo.width(), self.photo.height()) == (fw, fh):
            self.photo.paste(frame)
        else:
            self.photo = ImageTk.PhotoImage(frame, master=self.canvas)
            self.canvas.itemconfig(self.layer, image=self.photo)
        self.canvas.coords(self.layer, left, top)

    def _tick(self):
        # Во время анимации последней комбинации поле уже заблокировано.
        started = self.now()
        if (
            self.screen == "game"
            and self.match.winner
            and not self.overlay
            and started - self.last_time >= 1.35
        ):
            self._switch("final")
        if self.canvas.winfo_ismapped():
            self._draw()
        elapsed = round(1000 * (self.now() - started))
        self.timer = self.root.after(max(15, 50 - elapsed), self._tick)

    def _switch(self, screen):
        self.screen = screen
        self.overlay = None
        self.focus = self.hover = self.pressed = self.last_cell = None
        self.canvas.configure(cursor="")

    def _actions(self):
        for key in self.targets:
            if key.startswith("cell") and (self.match.result or self.match.board[int(key[-1])]):
                continue
            yield key

    def _under(self, event):
        for key in self._actions():
            x, y, x1, y1 = self.targets[key]
            if x <= event.x < x1 and y <= event.y < y1:
                return key
        return None

    def _motion(self, event):
        action = self._under(event)
        if self.hover != action or self.focus:
            self.focus = None
            self.hover = action
            self.canvas.configure(cursor="hand2" if action else "")

    def _leave(self, _event):
        self.hover = None
        self.canvas.configure(cursor="")

    def _blur(self, _event):
        self.held.clear()
        self.pressed = None

    def _press(self, event):
        self.canvas.focus_set()
        self.focus = None
        self.pressed = self.hover = self._under(event)
        if self.pressed:
            self._draw()

    def _release(self, event):
        key = self.pressed
        self.pressed = None
        if key and self._under(event) == key:
            self.activate(key)
        if not self.closed:
            self._motion(event)

    def _key(self, event):
        if event.keycode in self.held:
            return "break"
        self.held.add(event.keycode)
        key = event.keysym.lower()
        if key == "f11":
            self.activate("full")
        elif key == "escape":
            if self.overlay:
                self.activate("close")
            elif self.fullscreen:
                self.activate("full")
            elif self.screen == "game":
                self.activate("home")
        elif key == "f1":
            if self.overlay != "home":
                self.activate("close" if self.overlay else "help")
        elif key in ("m", "cyrillic_softsign") or event.keycode == 77:
            self.activate("sound")
        elif key in ("return", "kp_enter", "space"):
            if self.focus:
                self.activate(self.focus)
            else:
                for item in ("close", "play", "next", "restart"):
                    if item in self.targets:
                        self.activate(item)
                        break
        elif key == "tab":
            actions = list(self._actions())
            index = (
                actions.index(self.focus)
                if self.focus in actions
                else (-1 if not event.state & 1 else 0)
            )
            self.focus = actions[(index + (-1 if event.state & 1 else 1)) % len(actions)]
            self.hover = None
        elif self.screen == "game" and not self.overlay and not self.match.result:
            key = key.removeprefix("kp_")
            if len(key) == 1 and key in "123456789":
                self.activate("cell" + str(int(key) - 1))
            elif key in ("up", "down", "left", "right"):
                self._direction(key)
        return "break"

    def _direction(self, key):
        choices = [n for n in self._actions() if n.startswith("cell")]
        if not choices:
            return
        if self.focus not in choices:
            self.focus = "cell4" if "cell4" in choices else choices[0]
        else:
            index = int(self.focus[-1])
            delta = {"up": -3, "left": -1, "right": 1, "down": 3}[key]
            for _ in range(9):
                index = (index + delta) % 9
                candidate = f"cell{index}"
                if candidate in choices:
                    self.focus = candidate
                    break
        self.hover = None

    def activate(self, key):
        if self.overlay and key not in ("close", "menu", "sound", "full"):
            return
        if key.startswith("cell") and self.screen == "game":
            index = int(key[-1])
            if not self.match.play(index):
                return
            self.last_time = self.now()
            self.last_cell = index
            if self.match.winner:
                effect = "final"
            elif self.match.result:
                effect = "draw" if self.match.result == "draw" else "win"
            else:
                effect = self.match.board[index].lower()
            self.sound.play(effect)
        elif key in ("play", "restart"):
            self.match.reset()
            self._switch("game")
            self.sound.play("start")
        elif key == "next" and self.match.next_round():
            self._switch("game")
            self.sound.play("back")
        elif key == "menu":
            self.match.reset()
            self._switch("menu")
            self.sound.play("back")
        elif key in ("home", "help"):
            self.overlay = key
            self.sound.play("back")
        elif key == "close":
            self.overlay = None
            self.sound.play("back")
        elif key == "sound":
            if self.sound.toggle():
                self.sound.play("back")
        elif key == "full":
            self.fullscreen = not self.fullscreen
            self.root.attributes("-fullscreen", self.fullscreen)
        elif key == "exit":
            self.close()
            return
        self.focus = self.hover = self.pressed = None
        self.canvas.configure(cursor="")
        self._draw()

    def close(self):
        self.closed = True
        self.sound.close()
        if self.timer:
            self.root.after_cancel(self.timer)
        self.root.destroy()


def run():
    if sys.platform == "win32":
        ctypes.windll.user32.SetProcessDPIAware()
    root = tk.Tk()
    Game(root)
    root.mainloop()


if __name__ == "__main__":
    run()
