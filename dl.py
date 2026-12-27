"""Local launcher for Social Downloader (installed command: sd / social-dl).

Developed by Blessed Tanaka Saunyama - https://saunymabt.dev
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from social_dl.cli import main  # noqa: E402

if __name__ == "__main__":
    main()
