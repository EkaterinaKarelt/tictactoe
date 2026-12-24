"""Проверки без запуска окна. Из папки игры выполните python -m unittest -v."""

import unittest

from match import Match

X_WINS = (0, 3, 1, 4, 2)
O_WINS = (0, 1, 2, 4, 3, 7)
DRAW = (0, 1, 2, 4, 3, 5, 7, 6, 8)


class MatchTests(unittest.TestCase):
    def setUp(self):
        self.game = Match()

    def play_moves(self, moves):
        for index in moves:
            self.assertTrue(self.game.play(index), f"Отклонён ход в клетку {index}")

    def state(self):
        g = self.game
        return (g.board, g.turn, g.scores, g.round_number, g.result, g.winning_line, g.winner)

    def test_initial_state(self):
        self.assertEqual(self.state(), (("",) * 9, "X", {"X": 0, "O": 0}, 1, None, None, None))

    def test_alternating_turns(self):
        self.play_moves((0,))
        self.assertEqual(self.game.turn, "O")
        self.play_moves((8,))
        self.assertEqual(self.game.turn, "X")
        self.assertEqual(self.game.board, ("X", "", "", "", "", "", "", "", "O"))

    def test_rejected_moves_do_not_change_state(self):
        self.play_moves((4,))
        before = self.state()
        for index in (4, -1, 9, 100, "0", None, True, 1.0):
            with self.subTest(index=index):
                self.assertFalse(self.game.play(index))
                self.assertEqual(self.state(), before)
        self.assertFalse(self.game.next_round())
        self.assertEqual(self.state(), before)

    def test_all_winning_lines(self):
        # В каждой последовательности X занимает нужную линию на пятом ходу.
        cases = {
            (0, 1, 2): (0, 3, 1, 4, 2),
            (3, 4, 5): (3, 0, 4, 1, 5),
            (6, 7, 8): (6, 0, 7, 1, 8),
            (0, 3, 6): (0, 1, 3, 2, 6),
            (1, 4, 7): (1, 0, 4, 2, 7),
            (2, 5, 8): (2, 0, 5, 1, 8),
            (0, 4, 8): (0, 1, 4, 2, 8),
            (2, 4, 6): (2, 0, 4, 1, 6),
        }
        for line, moves in cases.items():
            with self.subTest(line=line):
                self.game.reset()
                self.play_moves(moves)
                self.assertEqual(self.game.result, "X")
                self.assertEqual(self.game.winning_line, line)
                self.assertEqual(self.game.scores, {"X": 1, "O": 0})

    def test_win_on_last_move_with_two_lines_scores_once(self):
        # Последний крестик в центре одновременно замыкает обе диагонали.
        self.play_moves((0, 1, 2, 3, 6, 5, 8, 7, 4))
        self.assertEqual(self.game.result, "X")
        self.assertIn(self.game.winning_line, ((0, 4, 8), (2, 4, 6)))
        self.assertEqual(self.game.scores, {"X": 1, "O": 0})

    def test_round_lock_and_next_round(self):
        self.play_moves(O_WINS)
        self.assertEqual(self.game.result, "O")
        self.assertEqual(self.game.winning_line, (1, 4, 7))
        before = self.state()
        for index in range(9):
            self.assertFalse(self.game.play(index))
        self.assertEqual(self.state(), before)
        self.assertTrue(self.game.next_round())
        self.assertEqual(self.state(), (("",) * 9, "X", {"X": 0, "O": 1}, 2, None, None, None))

    def test_draw_preserves_score(self):
        self.play_moves(X_WINS)
        self.assertTrue(self.game.next_round())
        self.play_moves(DRAW)
        self.assertEqual(self.game.result, "draw")
        self.assertIsNone(self.game.winning_line)
        self.assertEqual(self.game.scores, {"X": 1, "O": 0})
        self.assertFalse(self.game.play(0))
        self.assertTrue(self.game.next_round())
        self.assertEqual(self.game.turn, "X")
        self.assertEqual(self.game.round_number, 3)

    def test_either_player_can_win_match_and_restart(self):
        for winner, win, loss in (("X", X_WINS, O_WINS), ("O", O_WINS, X_WINS)):
            with self.subTest(winner=winner):
                initial = self.state()
                for moves in (loss, win, DRAW, win, loss):
                    self.play_moves(moves)
                    self.assertIsNone(self.game.winner)
                    self.assertTrue(self.game.next_round())
                self.assertEqual(self.game.scores, {"X": 2, "O": 2})
                self.play_moves(win)
                self.assertEqual(self.game.winner, winner)
                self.assertEqual(self.game.scores[winner], 3)
                self.assertEqual(self.game.round_number, 6)
                final = self.state()
                self.assertFalse(self.game.next_round())
                self.assertFalse(self.game.play(8))
                self.assertEqual(self.state(), final)
                self.game.reset()
                self.assertEqual(self.state(), initial)


if __name__ == "__main__":
    unittest.main()
