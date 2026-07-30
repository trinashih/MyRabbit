"""Run the complete desktop-pet image processing pipeline."""

from __future__ import annotations

import argparse
import logging
from dataclasses import dataclass
from pathlib import Path

try:
    from tools.align_assets import align_file
    from tools.remove_background import remove_background
    from tools.sprite_sheet import export_sprite_sheet
    from tools.upscale import upscale_file
except ModuleNotFoundError:
    from align_assets import align_file
    from remove_background import remove_background
    from sprite_sheet import export_sprite_sheet
    from upscale import upscale_file

LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class PipelineConfig:
    """Settings for a single-asset pipeline run."""

    scale: float = 4.0
    canvas_size: tuple[int, int] = (2048, 2048)
    sharpen: bool = False
    export_sheet: bool = False


def process_asset(
    input_path: Path,
    output_root: Path,
    config: PipelineConfig | None = None,
) -> Path:
    """Remove background, upscale, and center one asset."""
    settings = config or PipelineConfig()
    stem = input_path.stem
    cleaned = output_root / "cleaned" / f"{stem}.png"
    upscaled = output_root / "upscaled" / f"{stem}.png"
    aligned = output_root / "sprites" / f"{stem}.png"

    LOGGER.info("Step 1/3: removing background")
    remove_background(input_path, cleaned)
    LOGGER.info("Step 2/3: upscaling")
    upscale_file(cleaned, upscaled, settings.scale, sharpen=settings.sharpen)
    LOGGER.info("Step 3/3: aligning canvas")
    align_file(upscaled, aligned, settings.canvas_size)

    if settings.export_sheet:
        export_sprite_sheet(
            aligned.parent,
            output_root / "sprites" / "sprite_sheet.png",
        )
    LOGGER.info("Pipeline complete: %s", aligned)
    return aligned


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output-root", type=Path, default=Path("assets"))
    parser.add_argument("--scale", type=float, default=4.0)
    parser.add_argument("--width", type=int, default=2048)
    parser.add_argument("--height", type=int, default=2048)
    parser.add_argument("--sharpen", action="store_true")
    parser.add_argument("--sprite-sheet", action="store_true")
    return parser


def main() -> None:
    """Run the master pipeline CLI."""
    args = build_parser().parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    process_asset(
        args.input,
        args.output_root,
        PipelineConfig(
            scale=args.scale,
            canvas_size=(args.width, args.height),
            sharpen=args.sharpen,
            export_sheet=args.sprite_sheet,
        ),
    )


if __name__ == "__main__":
    main()
