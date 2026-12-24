"""Проверки TC-01…TC-09 через события мыши в настоящем окне Tk."""

import time
import tkinter as tk
import unittest

from main import Game
from tests.test_logic import DRAW, O_WINS, X_WINS


class GameWindowTests(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.addCleanup(self.close_window)
        # По умолчанию Tk только печатает исключения в обработчиках событий.
        self.errors = []
        self.root.report_callback_exception = lambda _, error, tb: self.errors.append(error)
        self.game = Game(self.root)
        self.game.sound.enabled = False
        self.canvas = self.game.canvas
        self.root.geometry("+25000+0")  # Не перекрываем окна пользователя во время теста.
        self.resize(960, 600)

    def exists(self):
        try:
            return bool(self.root.winfo_exists())
        except tk.TclError:
            return False  # После destroy() интерпретатор больше не обслуживает Tk.

    def close_window(self):
        if self.exists():
            self.game.close()
        if self.errors:
            raise self.errors[0]

    def resize(self, width, height):
        self.root.geometry(f"{width}x{height}")
        self.root.update()

    def center(self, action):
        self.assertIn(action, self.game.targets)
        x0, y0, x1, y1 = self.game.targets[action]
        self.assertTrue(0 <= x0 < x1 <= self.canvas.winfo_width(), action)
        self.assertTrue(0 <= y0 < y1 <= self.canvas.winfo_height(), action)
        return int((x0 + x1) / 2), int((y0 + y1) / 2)

    def click_at(self, x, y):
        for event in ("<Motion>", "<ButtonPress-1>", "<ButtonRelease-1>"):
            self.canvas.event_generate(event, x=x, y=y)
        if self.exists():
            self.root.update()

    def click(self, action):
        self.click_at(*self.center(action))

    def moves(self, indices):
        for index in indices:
            self.click(f"cell{index}")

    def check_empty(self, x, o):
        self.assertEqual(self.game.screen, "game")
        self.assertEqual(self.game.match.board, ("",) * 9)
        self.assertEqual(self.game.match.turn, "X")
        self.assertEqual(self.game.match.scores, {"X": x, "O": o})
        self.assertIsNone(self.game.match.result)

    def wait_final(self):
        deadline = time.monotonic() + 2.5
        while self.game.screen != "final" and time.monotonic() < deadline:
            time.sleep(0.02)
            self.root.update()
        self.assertEqual(self.game.screen, "final")
        self.center("restart")
        self.center("exit")

    def test_tc01_start(self):
        self.assertEqual(self.game.screen, "menu")
        self.assertTrue(self.canvas.winfo_ismapped())
        self.center("play")

    def test_tc02_start_and_resize(self):
        self.click("play")
        self.check_empty(0, 0)
        for size in ((1100, 580), (800, 700), (960, 600)):
            self.resize(*size)
            centers = {self.center(f"cell{i}") for i in range(9)}
            self.assertEqual(len(centers), 9)
            self.assertEqual(len({x for x, y in centers}), 3)
            self.assertEqual(len({y for x, y in centers}), 3)

    def test_tc03_turns(self):
        self.click("play")
        self.click("cell4")
        self.assertEqual(self.game.match.board[4], "X")
        self.assertEqual(self.game.match.turn, "O")
        self.click("cell8")
        self.assertEqual(self.game.match.board[8], "O")
        self.assertEqual(self.game.match.turn, "X")

    def test_tc04_occupied(self):
        self.click("play")
        point = self.center("cell0")
        self.click_at(*point)
        self.click_at(*point)
        self.assertEqual(self.game.match.board, ("X",) + ("",) * 8)
        self.assertEqual(self.game.match.turn, "O")

    def test_tc05_row_column_and_lock(self):
        self.click("play")
        point = self.center("cell8")
        for moves, result in ((X_WINS, "X"), (O_WINS, "O")):
            self.moves(moves)
            self.assertEqual(self.game.match.result, result)
            before = self.game.match.board
            self.click_at(*point)
            self.assertEqual(self.game.match.board, before)
            self.click("next")
            self.check_empty(1, int(result == "O"))

    def test_tc06_diagonals(self):
        self.click("play")
        for line in ((0, 4, 8), (2, 4, 6)):
            self.moves((line[0], 1, line[1], 3, line[2]))
            self.assertEqual(self.game.match.winning_line, line)
            self.click("next")
        self.check_empty(2, 0)

    def test_tc07_draw(self):
        self.click("play")
        self.moves(X_WINS)
        self.click("next")
        self.moves(DRAW)
        self.assertEqual(self.game.match.result, "draw")
        self.click("next")
        self.check_empty(1, 0)

    def test_tc08_match_point(self):
        self.click("play")
        for moves in (X_WINS, O_WINS, O_WINS):
            self.moves(moves)
            self.click("next")
        self.moves(O_WINS)
        self.wait_final()
        self.assertEqual(self.game.match.winner, "O")
        self.assertEqual(self.game.match.scores, {"X": 1, "O": 3})
        self.assertNotIn("next", self.game.targets)
        self.assertFalse(any(key.startswith("cell") for key in self.game.targets))

    def test_tc09_restart_and_exit(self):
        self.click("play")
        for action in ("restart", "exit"):
            self.check_empty(0, 0)
            for _ in range(2):
                self.moves(X_WINS)
                self.click("next")
            self.moves(X_WINS)
            self.wait_final()
            self.assertEqual(self.game.match.winner, "X")
            self.click(action)
        self.assertFalse(self.exists())

    def test_help_and_sound(self):
        sounds = []
        self.game.sound.play = sounds.append
        self.click("sound")
        self.assertTrue(self.game.sound.enabled)
        self.assertEqual(sounds, ["back"])
        self.click("sound")
        self.assertFalse(self.game.sound.enabled)
        self.click("help")
        self.click("close")
        self.click("play")
        self.check_empty(0, 0)

    def test_return_to_menu(self):
        self.click("play")
        self.click("cell1")
        self.click("home")
        self.assertNotIn("cell1", self.game.targets)
        self.click("close")
        self.assertEqual(self.game.match.board[1], "X")
        self.click("home")
        self.click("menu")
        self.assertEqual(self.game.screen, "menu")
        self.click("play")
        self.check_empty(0, 0)

    def test_keyboard(self):
        from types import SimpleNamespace

        def tap(key):
            event = SimpleNamespace(keysym=key, keycode=1, state=0)
            self.game._key(event)
            self.game.held.clear()
            self.root.update()

        tap("Return")
        self.check_empty(0, 0)
        tap("5")
        tap("KP_9")
        self.assertEqual(self.game.match.board[4], "X")
        self.assertEqual(self.game.match.board[8], "O")
        tap("F1")
        tap("3")
        self.assertEqual(self.game.match.board[2], "")
        tap("Escape")
        tap("Left")
        tap("Return")
        self.assertEqual(self.game.match.board[0], "X")
        tap("7")
        tap("2")
        tap("6")
        tap("3")
        self.assertEqual(self.game.match.result, "X")
        tap("space")
        self.check_empty(1, 0)
        tap("1")
        self.assertEqual(self.game.match.board[0], "X")
        self.assertEqual(self.game.match.turn, "O")

        tap("1")
        self.assertEqual(self.game.match.board, ("X",) + ("",) * 8)
        self.assertEqual(self.game.match.turn, "O")

        tap("5")
        self.assertEqual(self.game.match.board[4], "O")
        self.assertEqual(self.game.match.turn, "X")

if __name__ == "__main__":
    unittest.main()
