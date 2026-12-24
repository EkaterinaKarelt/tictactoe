"""Короткие игровые звуки. Отсутствие звука не мешает проведению матча."""

from pathlib import Path

try:
    import winsound
except ImportError:
    winsound = None


_FOLDER = Path(__file__).resolve().with_name("sounds")
_EFFECTS = {"start", "x", "o", "win", "draw", "final", "back"}


class Sound:
    def __init__(self):
        self.enabled = True

    def play(self, name: str) -> None:
        """При следующем ходе новый звук сменяет предыдущий без очереди."""
        if not self.enabled or winsound is None or name not in _EFFECTS:
            return
        flags = winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT
        try:
            winsound.PlaySound(str(_FOLDER / f"{name}.wav"), flags)
        except (RuntimeError, OSError):
            pass  # Например, на компьютере нет устройства вывода.

    def toggle(self) -> bool:
        self.enabled = not self.enabled
        if not self.enabled:
            self.close()
        return self.enabled

    def close(self) -> None:
        """Прервать текущую мелодию при выключении звука или выходе."""
        if winsound is not None:
            try:
                winsound.PlaySound(None, 0)
            except (RuntimeError, OSError):
                pass
