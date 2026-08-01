"""Build the six reusable side-trot body frames from rigged PNG parts."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageChops

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PARTS_DIR = (
    PROJECT_ROOT
    / "assets"
    / "parts"
    / "companion_v1"
    / "animations"
    / "side_trot"
)

CANVAS_SIZE = (800, 900)
TORSO_POSITION = (75, 375)
TORSO_BOX = (650, 350)
LEG_BOXES = ((116, 286), (108, 274), (112, 260), (104, 248))
LEG_WIDTH_FACTORS = (1.45, 1.45, 1.55, 1.55)
LEG_HEIGHT_FACTORS = (1.0, 1.0, 1.0, 1.0)
# Keep the approved front legs intact and tuck the longer rear pair into the body.
LEG_ANCHORS = ((190, 550), (250, 555), (505, 515), (560, 520))
LEG_PHASES = (
    (-22, 16, 14, -12),
    (-12, 7, 7, -5),
    (0, -7, -3, 7),
    (16, -20, -12, 15),
    (8, -11, -7, 9),
    (-9, 5, 7, -4),
)
BODY_BOBS = (0, 5, 2, -4, -1, 3)
FAR_LEGS = (1, 3)
NEAR_LEGS = (0, 2)


def fit_image(image: Image.Image, box: tuple[int, int]) -> Image.Image:
    """Resize an RGBA image to fit inside a box while preserving aspect ratio."""
    fitted = image.copy()
    fitted.thumbnail(box, Image.Resampling.LANCZOS)
    return fitted


def prepare_leg(
    path: Path,
    box: tuple[int, int],
    width_factor: float,
    height_factor: float,
) -> Image.Image:
    """Resize a leg and widen it without changing its height."""
    leg = fit_image(Image.open(path).convert("RGBA"), box)
    return leg.resize(
        (round(leg.width * width_factor), round(leg.height * height_factor)),
        Image.Resampling.LANCZOS,
    )


def fade_attachment_rim(leg: Image.Image) -> Image.Image:
    """Hide the circular cut rim and feather the leg into the torso."""
    alpha = leg.getchannel("A")
    fade = Image.new("L", leg.size, 255)
    transparent_end = round(leg.height * 0.10)
    feather_end = round(leg.height * 0.28)
    fade_pixels = fade.load()
    for y in range(feather_end):
        value = 0 if y < transparent_end else round(
            255 * (y - transparent_end) / max(1, feather_end - transparent_end)
        )
        for x in range(leg.width):
            fade_pixels[x, y] = value
    softened = leg.copy()
    softened.putalpha(ImageChops.multiply(alpha, fade))
    return softened


def rotate_from_top_center(image: Image.Image, degrees: float) -> tuple[Image.Image, tuple[int, int]]:
    """Rotate an image around its top-center attachment point."""
    margin = max(image.width, image.height)
    side = margin * 3
    pivot = (side // 2, side // 2)
    stage = Image.new("RGBA", (side, side))
    stage.alpha_composite(image, (pivot[0] - image.width // 2, pivot[1]))
    rotated = stage.rotate(
        degrees,
        resample=Image.Resampling.BICUBIC,
        center=pivot,
    )
    return rotated, pivot


def composite_leg(
    canvas: Image.Image,
    leg: Image.Image,
    anchor: tuple[int, int],
    degrees: float,
    bob: int,
) -> None:
    """Composite one rotated leg at its attachment anchor."""
    rotated, pivot = rotate_from_top_center(leg, degrees)
    canvas.alpha_composite(
        rotated,
        (anchor[0] - pivot[0], anchor[1] + bob - pivot[1]),
    )


def build_frames() -> None:
    """Render all six body-only frames."""
    torso = fit_image(Image.open(PARTS_DIR / "rig_torso.png").convert("RGBA"), TORSO_BOX)
    legs = tuple(
        prepare_leg(
            PARTS_DIR / f"rig_leg_{index + 1}.png",
            box,
            width_factor,
            height_factor,
        )
        for index, (box, width_factor, height_factor) in enumerate(
            zip(LEG_BOXES, LEG_WIDTH_FACTORS, LEG_HEIGHT_FACTORS)
        )
    )
    legs = tuple(
        fade_attachment_rim(leg) if index in NEAR_LEGS else leg
        for index, leg in enumerate(legs)
    )

    for frame_index, (angles, bob) in enumerate(zip(LEG_PHASES, BODY_BOBS), start=1):
        canvas = Image.new("RGBA", CANVAS_SIZE)
        for leg_index in FAR_LEGS:
            composite_leg(canvas, legs[leg_index], LEG_ANCHORS[leg_index], angles[leg_index], bob)
        canvas.alpha_composite(torso, (TORSO_POSITION[0], TORSO_POSITION[1] + bob))
        for leg_index in NEAR_LEGS:
            composite_leg(canvas, legs[leg_index], LEG_ANCHORS[leg_index], angles[leg_index], bob)
        canvas.save(PARTS_DIR / f"body_rig_trot_{frame_index:02d}.png")


if __name__ == "__main__":
    build_frames()
