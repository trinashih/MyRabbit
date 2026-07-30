"""Remove an image background locally with rembg."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

LOGGER = logging.getLogger(__name__)


def remove_background(input_path: Path, output_path: Path) -> Path:
    """Remove the background from one image and write a transparent PNG."""
    try:
        from rembg import remove
    except ImportError as exc:
        raise RuntimeError(
            "rembg is not installed. Run: pip install -r requirements.txt"
        ) from exc

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(remove(input_path.read_bytes()))
    LOGGER.info("Removed background: %s -> %s", input_path, output_path)
    return output_path


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    return parser


def main() -> None:
    """Run the background-removal CLI."""
    args = build_parser().parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    remove_background(args.input, args.output)


if __name__ == "__main__":
    main()
