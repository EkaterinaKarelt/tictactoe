"""Матч до трёх побед. Каждый раунд начинается с X."""

from logic import Line, Round


class Match:
    """Управляет партиями и счётом двух игроков."""

    GOAL = 3

    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        """Сбрасывает весь матч, включая завершённую партию."""
        self._scores = {"X": 0, "O": 0}
        self.round_number = 1
        self._round = Round()

    @property
    def board(self) -> tuple[str, ...]:
        return self._round.board

    @property
    def turn(self) -> str:
        return self._round.turn

    @property
    def result(self) -> str | None:
        """None во время партии, затем 'X', 'O' или 'draw'."""
        return self._round.result

    @property
    def winning_line(self) -> Line | None:
        return self._round.winning_line

    @property
    def scores(self) -> dict[str, int]:
        return self._scores.copy()

    @property
    def winner(self) -> str | None:
        """Победитель всего матча, если один из игроков набрал три очка."""
        for player, score in self._scores.items():
            if score >= self.GOAL:
                return player
        return None

    def play(self, index: int) -> bool:
        if not self._round.play(index):
            return False
        # Очко начисляется единожды, в момент завершения партии.
        result = self.result
        if result in ("X", "O"):
            self._scores[result] += 1
        return True

    def next_round(self) -> bool:
        """Начинает следующую партию только после результата и до конца матча."""
        if self.result is None or self.winner is not None:
            return False
        self._round = Round()
        self.round_number += 1
        return True
