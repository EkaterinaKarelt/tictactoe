"""Правила одной партии. Клетки нумеруются слева направо, сверху вниз от 0 до 8."""

Line = tuple[int, int, int]
WINNING_LINES = (
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),  # строки
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),  # столбцы
    (0, 4, 8),
    (2, 4, 6),  # диагонали
)


class Round:
    """Хранит поле, очередь хода и результат текущей партии."""

    def __init__(self) -> None:
        self._cells = [""] * 9
        self.turn = "X"
        self.result: str | None = None
        self.winning_line: Line | None = None

    @property
    def board(self) -> tuple[str, ...]:
        """Снимок поля для отрисовки. Изменить поле можно только ходом."""
        return tuple(self._cells)

    def play(self, index: int) -> bool:
        """Возвращает True только при принятом ходе."""
        if self.result is not None or type(index) is not int:
            return False
        if not 0 <= index < 9 or self._cells[index]:
            return False

        self._cells[index] = self.turn
        # Победа на девятом ходу имеет приоритет перед ничьей.
        for line in WINNING_LINES:
            a, b, c = line
            if self._cells[a] == self._cells[b] == self._cells[c] == self.turn:
                self.winning_line = line
                self.result = self.turn
                return True

        if all(self._cells):
            self.result = "draw"
        else:
            self.turn = "O" if self.turn == "X" else "X"
        return True
