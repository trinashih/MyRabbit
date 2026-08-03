"""Match the approved side-lying body's mint tones to its bound side head."""

from __future__ import annotations

import argparse
import colorsys
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = (
    ROOT
    / "assets"
    / "parts"
    / "companion_v1"
    / "side_full"
    / "body_side_lie_compact_chubby_v6.png"
)
DEFAULT_OUTPUT = DEFAULT_INPUT.with_name(
    "body_side_lie_compact_chubby_v8_warm_deep.png"
)


def mint_weight(red: int, green: int, blue: int, alpha: int) -> float:
    """Return a soft selection weight for pale mint/cyan fur pixels."""
    if alpha == 0:
        return 0.0
    hue, saturation, _value = colorsys.rgb_to_hsv(
        red / 255.0,
        green / 255.0,
        blue / 255.0,
    )
    hue_weight = max(0.0, 1.0 - abs(hue - 0.48) / 0.13)
    saturation_weight = max(0.0, min(1.0, (saturation - 0.025) / 0.13))
    # Keep cream fur and near-neutral highlights unchanged.
    cyan_bias = max(0.0, min(1.0, ((green + blue) / 2 - red + 6) / 34))
    return hue_weight * saturation_weight * cyan_bias


def calibrate(source: Image.Image) -> Image.Image:
    """Calibrate mint pixels while preserving alpha, cream fur, and line art."""
    result = source.convert("RGBA")
    pixels = result.load()
    for y in range(result.height):
        for x in range(result.width):
            red, green, blue, alpha = pixels[x, y]
            weight = mint_weight(red, green, blue, alpha)
            if weight <= 0.0:
                continue
            hue, saturation, value = colorsys.rgb_to_hsv(
                red / 255.0,
                green / 255.0,
                blue / 255.0,
            )
            # The original S01-S04 full heads are warmer and darker than the
            # v6 body. Shift only selected mint fur slightly toward
            # yellow-green and deepen its middle tones.
            target_hue = max(0.0, hue - 0.014)
            target_saturation = min(1.0, saturation * 1.24 + 0.018)
            target_value = max(0.0, value * 0.942)
            hue += (target_hue - hue) * weight
            saturation += (target_saturation - saturation) * weight
            value += (target_value - value) * weight
            new_red, new_green, new_blue = colorsys.hsv_to_rgb(
                hue,
                saturation,
                value,
            )
            pixels[x, y] = (
                round(new_red * 255),
                round(new_green * 255),
                round(new_blue * 255),
                alpha,
            )
    return result


def build_parser() -> argparse.ArgumentParser:
    """Build command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path)
    return parser


def main() -> None:
    """Create the non-destructive color-matched body revision."""
    args = build_parser().parse_args()
    output = args.output or DEFAULT_OUTPUT
    with Image.open(args.input) as source:
        result = calibrate(source)
    output.parent.mkdir(parents=True, exist_ok=True)
    result.save(output, format="PNG")


if __name__ == "__main__":
    main()
