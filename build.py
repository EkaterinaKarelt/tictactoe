"""Сборка автономного приложения Windows. Выполните python build.py."""

import os
from pathlib import Path

import PyInstaller.__main__


def build():
    os.chdir(Path(__file__).resolve().parent)
    PyInstaller.__main__.run(
        [
            "--name=Крестики-нолики",
            "--onefile",
            "--windowed",
            "--noupx",
            "--icon=assets/game.ico",
            "--add-data=assets;assets",
            "--add-data=sounds;sounds",
            "--add-data=licenses;licenses",
            "main.py",
        ]
    )


if __name__ == "__main__":
    build()
