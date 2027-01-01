"""Berger AI Windows masaustu uygulamasi."""
import sys
from pathlib import Path
from dotenv import load_dotenv

from app import run_app


def main():
    base = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
    load_dotenv(base / ".env")
    run_app()


if __name__ == "__main__":
    main()
