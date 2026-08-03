"""Build the reusable neck-fur seam overlay for strict-side expressions."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "assets" / "parts" / "companion_v1"
SOURCE = PARTS / "side_heads" / "neutral_medium_ear_color_warm_v8.png"
OUTPUT = PARTS / "side_heads" / "neck_fur_overlay_warm_v1.png"
# Retain the approved lower cheek and neck tufts while excluding the face,
# crown, and long ear. Coordinates are in the 749x892 source image.
NECK_FUR_POLYGON = (
    (155, 585),
    (275, 545),
    (390, 515),
    (455, 560),
    (456, 730),
    (385, 755),
    (280, 780),
    (195, 775),
    (165, 710),
)


def build_neck_fur_overlay() -> Image.Image:
    """Return only the approved neutral head's lower neck-fur region."""
    with Image.open(SOURCE) as source:
        image = source.convert("RGBA")
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).polygon(NECK_FUR_POLYGON, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.5))
    alpha = ImageChops.multiply(image.getchannel("A"), mask)
    image.putalpha(alpha)
    return image


def main() -> None:
    """Write only the approved reusable neck-fur overlay."""
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    build_neck_fur_overlay().save(OUTPUT)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
