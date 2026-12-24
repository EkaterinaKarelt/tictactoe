"""Синтез звуков игры без внешних сэмплов и библиотек."""

import array
import math
import sys
import wave
from pathlib import Path

RATE = 22050
DEST = Path(__file__).resolve().parents[1] / "sounds"

# Амплитуды гармоник. Нечётные гармоники смягчённого прямоугольника
# дают характерный тембр приставки, но без резкого высокочастотного шума.
CHIP = (1, 0.06, 0.26, 0, 0.12, 0, 0.06)
ROUND = (1, 0.15, -0.10, 0, 0.04)
BASS = (1, 0.30, 0.15, 0, 0.08)
GLASS = (1, 0.35, 0.04, 0.12)


class Tune:
    def __init__(self):
        self.mix = []

    def note(self, delay, pitch, duration, level, wave_shape=CHIP, bend=0.11):
        start = round(delay * RATE)
        size = round(duration * RATE)
        self.mix.extend([0.0] * (start + size - len(self.mix)))
        freq = 440 * 2 ** ((pitch - 69) / 12)
        harmonics = [(i, v) for i, v in enumerate(wave_shape, 1) if v and i * freq < RATE * 0.44]
        for n in range(size):
            t = n / RATE
            phase = math.tau * (freq * t + bend * (1 - math.exp(-t / 0.005)))
            sample = sum(v * math.sin(i * phase) for i, v in harmonics)
            # Плавная атака и затухание исключают щелчки на границе ноты.
            env = min(t / 0.003, 1) * min((size - n - 1) / (0.023 * RATE), 1)
            env *= math.exp(-2.6 * n / size)
            self.mix[start + n] += level * sample * env

    def melody(self, delay, step, notes, length, level, wave_shape=CHIP):
        for i, pitch in enumerate(notes):
            if pitch is not None:
                self.note(delay + step * i, pitch, length, level, wave_shape)

    def pluck(self):
        self.note(0, 72, 0.115, 0.145, ROUND, 0.40)
        self.note(0.038, 79, 0.095, 0.084, GLASS)

    def save(self, name):
        peak = max(abs(s) for s in self.mix)
        rms = math.sqrt(sum(s * s for s in self.mix) / len(self.mix))
        assert peak < 0.40
        print(f"{name:6s}  {len(self.mix) / RATE:.3f}s   peak {peak:.3f}   rms {rms:.3f}")
        data = array.array("h", (round(s * 32767) for s in self.mix))
        if sys.byteorder == "big":
            data.byteswap()
        with wave.open(str(DEST / (name + ".wav")), "wb") as file:
            file.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
            file.writeframes(data.tobytes())


def main():
    DEST.mkdir(parents=True, exist_ok=True)

    t = Tune()
    t.note(0, 69, 0.078, 0.17, CHIP, 0.33)
    t.note(0.040, 76, 0.110, 0.137, CHIP)
    t.note(0.040, 88, 0.070, 0.04, GLASS)
    t.save("x")

    t = Tune()
    t.note(0, 67, 0.089, 0.18, ROUND, 0.55)
    t.note(0.045, 60, 0.121, 0.156, ROUND, 0.32)
    t.note(0.045, 72, 0.092, 0.045, GLASS)
    t.save("o")

    t = Tune()
    t.melody(0, 0.073, [72, 76, 79], 0.125, 0.131)
    t.melody(0, 0.219, [48, 60], 0.265, 0.091, BASS)
    t.note(0.219, 84, 0.30, 0.128, GLASS)
    t.note(0.305, 79, 0.22, 0.044, CHIP)
    t.save("start")

    t = Tune()
    t.note(0, 76, 0.106, 0.116, ROUND)
    t.note(0.063, 72, 0.142, 0.14, CHIP)
    t.save("back")

    t = Tune()
    t.pluck()
    t.melody(0.156, 0.090, [76, 79], 0.157, 0.137)
    t.melody(0.156, 0.180, [55, 60], 0.26, 0.100, BASS)
    t.note(0.336, 84, 0.381, 0.123, GLASS)
    t.note(0.405, 79, 0.260, 0.061, ROUND)
    t.note(0.475, 88, 0.245, 0.045, GLASS)
    t.save("win")

    t = Tune()
    t.pluck()
    t.melody(0.165, 0.138, [74, 72], 0.224, 0.12, ROUND)
    t.melody(0.165, 0.138, [55, 60], 0.24, 0.079, BASS)
    t.note(0.338, 79, 0.215, 0.047, GLASS)
    t.save("draw")

    t = Tune()
    t.pluck()
    t.melody(0.156, 0.085, [72, 76, 79, None, 81, 84, 81, 77, 79, 81, 83], 0.16, 0.124)
    t.melody(0.156, 0.17, [48, 55, 53, 60, 55, 59], 0.26, 0.113, BASS)
    t.melody(0.496, 0.17, [72, 69, 71, 74], 0.21, 0.071, ROUND)
    t.note(1.091, 48, 0.365, 0.124, BASS)
    t.note(1.091, 84, 0.408, 0.14, GLASS)
    t.melody(1.133, 0.068, [76, 79, 84, 88], 0.224, 0.061, CHIP)
    t.save("final")


if __name__ == "__main__":
    main()
