"""Upscale PNG images while preserving transparency."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from PIL import Image, ImageFilter

LOGGER = logging.getLogger(__name__)


def upscale_image(
    image: Image.Image,
    scale: float = 4.0,
    *,
    sharpen: bool = False,
) -> Image.Image:
    """Return an RGBA image resized with high-quality Lanczos resampling."""
    if scale <= 0:
        raise ValueError("scale must be greater than zero")

    rgba = image.convert("RGBA")
    size = (max(1, round(rgba.width * scale)), max(1, round(rgba.height * scale)))
    result = rgba.resize(size, Image.Resampling.LANCZOS)
    if sharpen:
        result = result.filter(ImageFilter.UnsharpMask(radius=2, percent=125, threshold=3))
    return result


def upscale_file(
    input_path: Path,
    output_path: Path,
    scale: float = 4.0,
    *,
    sharpen: bool = False,
) -> Path:
    """Upscale one image and save it as PNG."""
    with Image.open(input_path) as image:
        result = upscale_image(image, scale, sharpen=sharpen)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.save(output_path, format="PNG")
    LOGGER.info("Upscaled %s to %s (%dx%d)", input_path, output_path, *result.size)
    return output_path


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--scale", type=float, default=4.0)
    parser.add_argument("--sharpen", action="store_true", help="Apply an UnsharpMask")
    return parser


def main() -> None:
    """Run the upscaler CLI."""
    args = build_parser().parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    upscale_file(args.input, args.output, args.scale, sharpen=args.sharpen)


if __name__ == "__main__":
    main()
