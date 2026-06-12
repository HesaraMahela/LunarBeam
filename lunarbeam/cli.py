# beamerpack/cli.py

import argparse
import sys
from pathlib import Path

def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Compile a Beamer PDF into a web presentation package."
    )
    parser.add_argument(
        "pdf",
        type=Path,
        help="Path to the compiled Beamer PDF."
    )
    parser.add_argument(
        "-o", "--output",
        type=Path,
        default=None,
        help="Output directory (default: <pdf_basename>_pres/)"
    )
    parser.add_argument(
        "--tex",
        type=Path,
        default=None,
        help="Path to the LaTeX source file (auto-detected if not given)."
    )
    parser.add_argument(
        "--nav",
        type=Path,
        default=None,
        help="Path to the Beamer .nav file (auto-detected if not given)."
    )
    parser.add_argument(
        "--project-dir",
        type=Path,
        default=None,
        help="Directory where auxiliary files (.tex, .nav) are searched (default: same as PDF)."
    )
    parser.add_argument(
        "--no-validate",
        action="store_true",
        help="Skip consistency checks between PDF and .nav."
    )

    def parse_resolution(value: str):
        """Convert 'WIDTHxHEIGHT' into a tuple (width, height)."""
        try:
            w, h = map(int, value.lower().split('x'))
            return (w, h)
        except ValueError:
            print("Invalid resolution format. Use WIDTHxHEIGHT. Falling back to default.")
            return (1920, 1080)

    parser.add_argument(
        "--resolution",
        type=parse_resolution,
        default=(1920, 1080),  # or (1920, 1080) – pick one
        help="Render resolution as WIDTHxHEIGHT (e.g. 1280x720). Default: 1980x1080."
    )
    return parser.parse_args(argv)