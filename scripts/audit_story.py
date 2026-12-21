#!/usr/bin/env python3
"""Audit a trusted scene folder without starting the renderer."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("story", type=Path, help="folder containing words.json, scene.py and brief.md")
    args = parser.parse_args()
    try:
        from engine.audit import audit, read_story

        return 0 if audit(args.story, *read_story(args.story)) else 1
    except Exception as exc:
        print(f"[FAIL] Story inputs — {type(exc).__name__} {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
