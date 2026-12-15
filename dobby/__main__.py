"""Run Dobby with python -m dobby [--gui]."""

import argparse
import sys
from pathlib import Path

# Editors may run this file directly instead of using `python -m dobby`.
if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def main():
    parser = argparse.ArgumentParser(description="Dobby desktop voice assistant")
    parser.add_argument("--gui", action="store_true", help="Start the desktop interface")
    args = parser.parse_args()
    if args.gui:
        from dobby.ui.gui import main as launch
    else:
        from dobby.app import main as launch
    launch()


if __name__ == "__main__":
    main()
