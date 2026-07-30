"""Center transparent PNG assets on identical canvases."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from PIL import Image

LOGGER = logging.getLogger(__name__)


def center_on_canvas(
    image: Image.Image,
    canvas_size: tuple[int, int] = (2048, 2048),
    *,
    padding: int = 0,
) -> Image.Image:
    """Crop to visible pixels, scale down if needed, and center on a canvas."""
    if min(canvas_size) <= 0 or padding < 0:
        raise ValueError("canvas dimensions must be positive and padding non-negative")

    rgba = image.convert("RGBA")
    bbox = rgba.getchannel("A").getbbox()
    if bbox is None:
        return Image.new("RGBA", canvas_size, (0, 0, 0, 0))

    subject = rgba.crop(bbox)
    available = (canvas_size[0] - 2 * padding, canvas_size[1] - 2 * padding)
    if min(available) <= 0:
        raise ValueError("padding leaves no usable canvas area")

    ratio = min(1.0, available[0] / subject.width, available[1] / subject.height)
    if ratio < 1.0:
        size = (max(1, round(subject.width * ratio)), max(1, round(subject.height * ratio)))
        subject = subject.resize(size, Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    position = ((canvas_size[0] - subject.width) // 2, (canvas_size[1] - subject.height) // 2)
    canvas.alpha_composite(subject, position)
    return canvas


def align_file(
    input_path: Path,
    output_path: Path,
    canvas_size: tuple[int, int] = (2048, 2048),
    *,
    padding: int = 0,
) -> Path:
    """Align one image and save it as PNG."""
    with Image.open(input_path) as image:
        result = center_on_canvas(image, canvas_size, padding=padding)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.save(output_path, format="PNG")
    return output_path


def align_folder(
    input_folder: Path,
    output_folder: Path,
    canvas_size: tuple[int, int] = (2048, 2048),
    *,
    padding: int = 0,
) -> list[Path]:
    """Align all PNG files in a folder in deterministic filename order."""
    files = sorted(input_folder.glob("*.png"), key=lambda path: path.name.casefold())
    if not files:
        raise ValueError(f"No PNG files found in {input_folder}")
    outputs = [
        align_file(path, output_folder / path.name, canvas_size, padding=padding)
        for path in files
    ]
    LOGGER.info("Aligned %d assets into %s", len(outputs), output_folder)
    return outputs


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_folder", type=Path)
    parser.add_argument("output_folder", type=Path)
    parser.add_argument("--width", type=int, default=2048)
    parser.add_argument("--height", type=int, default=2048)
    parser.add_argument("--padding", type=int, default=0)
    return parser


def main() -> None:
    """Run the alignment CLI."""
    args = build_parser().parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    align_folder(
        args.input_folder,
        args.output_folder,
        (args.width, args.height),
        padding=args.padding,
    )


if __name__ == "__main__":
    main()
