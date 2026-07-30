"""Pack PNG assets into a grid sprite sheet and JSON atlas."""

from __future__ import annotations

import argparse
import json
import logging
import math
from dataclasses import asdict, dataclass
from pathlib import Path

from PIL import Image

LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class Sprite:
    """Location and dimensions of one image in an atlas."""

    filename: str
    x: int
    y: int
    width: int
    height: int


def export_sprite_sheet(
    input_folder: Path,
    output_path: Path,
    *,
    json_path: Path | None = None,
    columns: int | None = None,
) -> tuple[Path, Path]:
    """Pack same- or mixed-size PNG files into fixed grid cells."""
    output_resolved = output_path.resolve()
    paths = sorted(
        (
            path
            for path in input_folder.glob("*.png")
            if path.resolve() != output_resolved
        ),
        key=lambda path: path.name.casefold(),
    )
    if not paths:
        raise ValueError(f"No PNG files found in {input_folder}")
    if columns is not None and columns <= 0:
        raise ValueError("columns must be greater than zero")

    images: list[tuple[Path, Image.Image]] = []
    try:
        for path in paths:
            with Image.open(path) as image:
                images.append((path, image.convert("RGBA")))
        cell_width = max(image.width for _, image in images)
        cell_height = max(image.height for _, image in images)
        column_count = columns or math.ceil(math.sqrt(len(images)))
        row_count = math.ceil(len(images) / column_count)
        sheet = Image.new(
            "RGBA",
            (column_count * cell_width, row_count * cell_height),
            (0, 0, 0, 0),
        )
        sprites: list[Sprite] = []
        for index, (path, image) in enumerate(images):
            cell_x = (index % column_count) * cell_width
            cell_y = (index // column_count) * cell_height
            x = cell_x + (cell_width - image.width) // 2
            y = cell_y + (cell_height - image.height) // 2
            sheet.alpha_composite(image, (x, y))
            sprites.append(Sprite(path.name, x, y, image.width, image.height))

        output_path.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(output_path, format="PNG")
        atlas_path = json_path or output_path.with_name("sprites.json")
        atlas_path.parent.mkdir(parents=True, exist_ok=True)
        atlas_path.write_text(
            json.dumps([asdict(sprite) for sprite in sprites], indent=2),
            encoding="utf-8",
        )
    finally:
        for _, image in images:
            image.close()

    LOGGER.info("Exported %d sprites to %s", len(paths), output_path)
    return output_path, atlas_path


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_folder", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--json", type=Path, default=None)
    parser.add_argument("--columns", type=int, default=None)
    return parser


def main() -> None:
    """Run the sprite exporter CLI."""
    args = build_parser().parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    export_sprite_sheet(
        args.input_folder,
        args.output,
        json_path=args.json,
        columns=args.columns,
    )


if __name__ == "__main__":
    main()
