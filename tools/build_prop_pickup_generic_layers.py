"""Build reusable prop-pickup body and foreground-arm layers."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageChops

from tools.remove_connected_chroma import remove_connected_chroma


ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "assets" / "original" / "prop_pickup"
OUTPUT_DIR = (
    ROOT
    / "assets"
    / "parts"
    / "companion_v1"
    / "animations"
    / "prop_pickup"
)

FRAMES = (
    (
        "frame_02_reach_generic_chroma.png",
        "frame_02_reach_generic_body_v1.png",
        "frame_02_reach_generic_arms_v1.png",
        (
            ((450, 320), (650, 345), (635, 670), (560, 795), (450, 780)),
            ((835, 340), (1040, 365), (1135, 760), (875, 820), (740, 735)),
        ),
    ),
    (
        "frame_03_lift_generic_chroma.png",
        "frame_03_lift_generic_body_v1.png",
        "frame_03_lift_generic_arms_v1.png",
        (
            ((465, 300), (675, 315), (690, 585), (615, 650), (470, 565)),
            ((790, 305), (1025, 320), (1095, 570), (885, 660), (770, 570)),
        ),
    ),
)


def padded_bounds(image: Image.Image, padding: int = 8) -> tuple[int, int, int, int]:
    bounds = image.getchannel("A").getbbox()
    if bounds is None:
        raise ValueError("Generated pickup frame has no visible pixels")
    left, top, right, bottom = bounds
    return (
        max(0, left - padding),
        max(0, top - padding),
        min(image.width, right + padding),
        min(image.height, bottom + padding),
    )


def build_arm_overlay(
    image: Image.Image,
    polygons: tuple[tuple[tuple[int, int], ...], ...],
) -> Image.Image:
    """Retain only both foreground arms with a softly feathered mask."""
    mask = Image.new("L", image.size, 0)
    draw = ImageDraw.Draw(mask)
    for polygon in polygons:
        draw.polygon(polygon, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(2.0))
    alpha = ImageChops.multiply(image.getchannel("A"), mask)
    overlay = image.copy()
    overlay.putalpha(alpha)
    return overlay


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for source_name, body_name, arms_name, polygons in FRAMES:
        transparent_source = OUTPUT_DIR / f".{Path(source_name).stem}_transparent.png"
        remove_connected_chroma(SOURCE_DIR / source_name, transparent_source)
        with Image.open(transparent_source) as source:
            image = source.convert("RGBA")
        bounds = padded_bounds(image)
        image.crop(bounds).save(OUTPUT_DIR / body_name)
        build_arm_overlay(image, polygons).crop(bounds).save(OUTPUT_DIR / arms_name)
        transparent_source.unlink()
        print(f"Wrote {body_name} and {arms_name}")


if __name__ == "__main__":
    main()
