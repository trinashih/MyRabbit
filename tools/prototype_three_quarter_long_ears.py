"""Build approved long-near-ear three-quarter heads without touching faces."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
HEAD_DIR = ROOT / "assets/parts/companion_v1/three_quarter_heads"
HEAD_NAMES = (
    "neutral",
    "happy_closed",
    "happy_open",
    "unimpressed",
    "wink",
    "wow",
)


def polygon_mask(
    size: tuple[int, int],
    points: tuple[tuple[int, int], ...],
) -> Image.Image:
    """Return a softly antialiased polygon selection."""
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    return mask.filter(ImageFilter.GaussianBlur(0.65))


def stretch_region(
    source: Image.Image,
    mask: Image.Image,
    *,
    anchor_y: int,
    scale_y: float,
    output_height: int,
) -> Image.Image:
    """Stretch a masked region downward while keeping its top anchor fixed."""
    layer = source.copy()
    layer.putalpha(ImageChops.multiply(source.getchannel("A"), mask))
    upper = layer.crop((0, anchor_y, source.width, source.height))
    stretched_height = round(upper.height * scale_y)
    upper = upper.resize(
        (source.width, stretched_height),
        Image.Resampling.BICUBIC,
    )
    result = Image.new("RGBA", (source.width, output_height), (0, 0, 0, 0))
    result.alpha_composite(upper, (0, anchor_y))
    return result


def build_head(name: str) -> Path:
    """Create one versioned long-ear head without modifying its source."""
    source_path = HEAD_DIR / f"{name}.png"
    output_path = HEAD_DIR / f"{name}_long_near_ear_v1.png"
    with Image.open(source_path) as opened:
        source = opened.convert("RGBA")

    output_height = 420
    canvas = Image.new("RGBA", (source.width, output_height), (0, 0, 0, 0))
    canvas.alpha_composite(source, (0, 0))

    left_mask = polygon_mask(
        source.size,
        (
            (0, 285),
            (54, 285),
            (86, 356),
            (0, 356),
        ),
    )
    right_mask = polygon_mask(
        source.size,
        ((267, 67), (360, 76), (360, 356), (288, 356), (258, 250)),
    )

    right_erase_gradient = Image.new("L", source.size, 0)
    gradient_pixels = right_erase_gradient.load()
    for y in range(205, source.height):
        strength = min(255, round((y - 205) / 45 * 255))
        for x in range(source.width):
            gradient_pixels[x, y] = strength
    erase_mask = ImageChops.multiply(right_mask, right_erase_gradient)

    retained_alpha = ImageChops.multiply(
        source.getchannel("A"),
        ImageChops.invert(erase_mask),
    )
    clean_base = source.copy()
    clean_base.putalpha(retained_alpha)
    canvas = Image.new("RGBA", (source.width, output_height), (0, 0, 0, 0))
    canvas.alpha_composite(clean_base, (0, 0))

    canvas.alpha_composite(
        stretch_region(
            source,
            left_mask,
            anchor_y=285,
            scale_y=1.35,
            output_height=output_height,
        )
    )
    canvas.alpha_composite(
        stretch_region(
            source,
            right_mask,
            anchor_y=67,
            scale_y=1.18,
            output_height=output_height,
        )
    )

    canvas.save(output_path)
    return output_path


def main() -> None:
    """Build the six matched expression heads with identical ear geometry."""
    for name in HEAD_NAMES:
        print(build_head(name))


if __name__ == "__main__":
    main()
