#!/usr/bin/env python3
"""Build the carousel from the edited author transcript."""
import argparse
import json
from html import escape
from pathlib import Path
import sys

D = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(D.parent))

from approved_layout import palette
from story_layout import build_story10

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=D)
    parser.add_argument("--html-only", action="store_true")
    args = parser.parse_args()
    palette("#fff6f4", "#f5e3e5", "#9a365e", "#ffc2d9")
    slides = json.loads((D / "slides.json").read_text())
    build_story10(args.output.resolve(), [
        (escape(slide["title"]), [escape(slide["text"])], slide["layout"], None)
        for slide in slides
    ], html_only=args.html_only)
