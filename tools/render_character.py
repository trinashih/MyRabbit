"""Render a character-pack configuration to a transparent PNG."""

from __future__ import annotations

import argparse
from pathlib import Path

from desktop_pet.character import Character


def build_parser() -> argparse.ArgumentParser:
    """Build the preview renderer parser."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("character", type=Path)
    parser.add_argument("output", type=Path)
    return parser


def main() -> None:
    """Render and save a character preview."""
    args = build_parser().parse_args()
    image = Character.load(args.character).render()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    image.save(args.output, format="PNG")


if __name__ == "__main__":
    main()
