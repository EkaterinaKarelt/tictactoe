"""Сверка достижимых позиций по независимому критерию победы."""

import unittest
from itertools import combinations

from logic import Round

# В квадрате Ло Шу сумма на любой выигрышной прямой равна 15.
MAGIC = (8, 1, 6, 3, 5, 7, 4, 9, 2)


class PositionTests(unittest.TestCase):
    def test_all_positions(self):
        visited = set()

        def walk(moves):
            game = Round()
            for step in moves:
                self.assertTrue(game.play(step))
            board = game.board
            if board in visited:
                return
            visited.add(board)

            for player in "XO":
                numbers = [MAGIC[i] for i, value in enumerate(board) if value == player]
                if any(sum(triple) == 15 for triple in combinations(numbers, 3)):
                    self.assertEqual(game.result, player)
                    self.assertEqual(sum(MAGIC[i] for i in game.winning_line), 15)
                    self.assertTrue(all(board[i] == player for i in game.winning_line))
                    return
            if "" not in board:
                self.assertEqual(game.result, "draw")
                return

            self.assertIsNone(game.result)
            self.assertEqual(game.turn, "XO"[len(moves) % 2])
            for i, value in enumerate(board):
                if not value:
                    walk(moves + (i,))

        walk(())
        self.assertEqual(len(visited), 5478)


if __name__ == "__main__":
    unittest.main()
