"""Berger AI masaustu uygulamasinin baslangic noktasi."""
import sys
from pathlib import Path

from dotenv import load_dotenv
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

from app import BergerWindow


def main() -> int:
    # EXE halinde .env dosyasi, exe'nin bulundugu klasorden okunur.
    # Gelistirme sirasinda ise bu dosyanin yanindaki .env kullanilir.
    if getattr(sys, "frozen", False):
        app_dir = Path(sys.executable).resolve().parent
    else:
        app_dir = Path(__file__).resolve().parent

    load_dotenv(app_dir / ".env")
    qt_app = QApplication(sys.argv)
    qt_app.setApplicationName("Berger AI")
    qt_app.setFont(QFont("Segoe UI", 10))
    window = BergerWindow()
    window.show()
    return qt_app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
