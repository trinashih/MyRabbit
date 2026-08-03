"""Build reusable, clipped platform-climb preview layers."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "assets" / "parts" / "companion_v1"
OUTPUT = PARTS / "animations" / "platform_climb"

CANVAS = (700, 700)
LEDGE_Y = 553
REFERENCE_CANVAS = (1640, 760)
SITTING_CANVAS = (1640, 1000)
SITTING_LEDGE_Y = 830


def paste_scaled(
    canvas: Image.Image,
    source_path: Path,
    *,
    x: int,
    y: int,
    width: int,
    mirror: bool = False,
    opacity: float = 1.0,
) -> None:
    """Scale and alpha-composite one reusable character part."""
    source = Image.open(source_path).convert("RGBA")
    if mirror:
        source = ImageOps.mirror(source)
    height = round(source.height * width / source.width)
    source = source.resize((width, height), Image.Resampling.LANCZOS)
    if opacity < 1.0:
        alpha = source.getchannel("A").point(lambda value: round(value * opacity))
        source.putalpha(alpha)
    canvas.alpha_composite(source, (x, y))


def paste_rotated_scaled(
    canvas: Image.Image,
    source_path: Path,
    *,
    x: int,
    y: int,
    width: int,
    rotation_degrees: float,
    mirror: bool = False,
) -> None:
    """Scale, rotate, and alpha-composite one reusable character part."""
    source = Image.open(source_path).convert("RGBA")
    if mirror:
        source = ImageOps.mirror(source)
    height = round(source.height * width / source.width)
    source = source.resize((width, height), Image.Resampling.LANCZOS)
    source = source.rotate(
        rotation_degrees,
        resample=Image.Resampling.BICUBIC,
        expand=True,
    )
    canvas.alpha_composite(source, (x, y))


def build_peeking_head() -> Path:
    """Build frame 2: horizontal ears and half a face above the ledge."""
    canvas = Image.new("RGBA", CANVAS, (0, 0, 0, 0))

    # Rotate the approved drooping ears around their apparent roots so the
    # emerging head stays compact vertically. The head covers the inner roots.
    paste_rotated_scaled(
        canvas,
        PARTS / "ear_droop_left.png",
        x=0,
        y=260,
        width=170,
        rotation_degrees=-90,
    )
    paste_rotated_scaled(
        canvas,
        PARTS / "ear_droop_left.png",
        x=279,
        y=260,
        width=170,
        rotation_degrees=90,
        mirror=True,
    )

    paste_scaled(canvas, PARTS / "head_base.png", x=98, y=195, width=503)
    paste_scaled(canvas, PARTS / "eye_normal_left.png", x=180, y=496, width=120)
    paste_scaled(
        canvas,
        PARTS / "eye_normal_left.png",
        x=399,
        y=496,
        width=120,
        mirror=True,
    )
    paste_scaled(canvas, PARTS / "pupil_left.png", x=223, y=520, width=68)
    paste_scaled(
        canvas,
        PARTS / "pupil_left.png",
        x=409,
        y=520,
        width=68,
        mirror=True,
    )

    # The real renderer will clip against the application window. This
    # preview layer simulates that clipping without baking in a window frame.
    pixels = canvas.load()
    for py in range(LEDGE_Y, canvas.height):
        for px in range(canvas.width):
            red, green, blue, _ = pixels[px, py]
            pixels[px, py] = (red, green, blue, 0)

    OUTPUT.mkdir(parents=True, exist_ok=True)
    destination = OUTPUT / "frame_02_head_horizontal_ears_v1.png"
    canvas.save(destination)
    return destination


def build_half_hidden_ears() -> Path:
    """Build frame 1 with only the upper half of the approved ears visible."""
    canvas = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    paste_scaled(canvas, PARTS / "ear_upright_left.png", x=105, y=280, width=220)
    paste_scaled(
        canvas,
        PARTS / "ear_upright_left.png",
        x=375,
        y=280,
        width=220,
        mirror=True,
    )

    pixels = canvas.load()
    for py in range(LEDGE_Y, canvas.height):
        for px in range(canvas.width):
            red, green, blue, _ = pixels[px, py]
            pixels[px, py] = (red, green, blue, 0)

    OUTPUT.mkdir(parents=True, exist_ok=True)
    destination = OUTPUT / "frame_01_old_ears_half_hidden_v1.png"
    canvas.save(destination)
    return destination


def build_horizontal_reference_ears() -> Path:
    """Rotate the approved drooping ears around their locked root pivots."""
    horizontal_offset = 500
    canvas = Image.new("RGBA", REFERENCE_CANVAS, (0, 0, 0, 0))

    left = Image.new("RGBA", REFERENCE_CANVAS, (0, 0, 0, 0))
    paste_scaled(
        left,
        PARTS / "ear_droop_left.png",
        x=10 + horizontal_offset,
        y=162,
        width=230,
    )
    left = left.rotate(
        -90,
        resample=Image.Resampling.BICUBIC,
        center=(206 + horizontal_offset, 204),
    )
    canvas.alpha_composite(left)

    right = Image.new("RGBA", REFERENCE_CANVAS, (0, 0, 0, 0))
    paste_scaled(
        right,
        PARTS / "ear_droop_left.png",
        x=400 + horizontal_offset,
        y=162,
        width=230,
        mirror=True,
    )
    right = right.rotate(
        90,
        resample=Image.Resampling.BICUBIC,
        center=(434 + horizontal_offset, 204),
    )
    canvas.alpha_composite(right)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    destination = OUTPUT / "front_reference_horizontal_ears_v1.png"
    canvas.save(destination)
    return destination


def build_horizontal_ear_peek() -> Path:
    """Build frame 2 from the exact approved-size horizontal-ear front head."""
    canvas = Image.new("RGBA", REFERENCE_CANVAS, (0, 0, 0, 0))

    ears_path = OUTPUT / "front_reference_horizontal_ears_v1.png"
    ears = Image.open(ears_path).convert("RGBA")
    canvas.alpha_composite(ears, (0, 200))

    paste_scaled(canvas, PARTS / "head_base.png", x=590, y=240, width=460)
    paste_scaled(canvas, PARTS / "eye_normal_left.png", x=665, y=515, width=110)
    paste_scaled(
        canvas,
        PARTS / "eye_normal_left.png",
        x=865,
        y=515,
        width=110,
        mirror=True,
    )
    paste_scaled(canvas, PARTS / "pupil_left.png", x=704, y=537, width=62)
    paste_scaled(
        canvas,
        PARTS / "pupil_left.png",
        x=874,
        y=537,
        width=62,
        mirror=True,
    )

    pixels = canvas.load()
    for py in range(LEDGE_Y, canvas.height):
        for px in range(canvas.width):
            red, green, blue, _ = pixels[px, py]
            pixels[px, py] = (red, green, blue, 0)

    destination = OUTPUT / "frame_02_horizontal_ears_eye_peek_v1.png"
    canvas.save(destination)
    return destination


def build_horizontal_ear_full_eyes() -> Path:
    """Build frame 3 with full eyes and nose, while the chin stays hidden."""
    canvas = Image.new("RGBA", REFERENCE_CANVAS, (0, 0, 0, 0))

    ears_path = OUTPUT / "front_reference_horizontal_ears_v1.png"
    ears = Image.open(ears_path).convert("RGBA")
    canvas.alpha_composite(ears, (0, 100))

    paste_scaled(canvas, PARTS / "head_base.png", x=590, y=140, width=460)
    paste_scaled(
        canvas,
        PARTS / "blush_left.png",
        x=643,
        y=508,
        width=82,
        opacity=0.45,
    )
    paste_scaled(
        canvas,
        PARTS / "blush_left.png",
        x=915,
        y=508,
        width=82,
        mirror=True,
        opacity=0.45,
    )
    paste_scaled(canvas, PARTS / "eye_normal_left.png", x=665, y=415, width=110)
    paste_scaled(
        canvas,
        PARTS / "eye_normal_left.png",
        x=865,
        y=415,
        width=110,
        mirror=True,
    )
    paste_scaled(canvas, PARTS / "pupil_left.png", x=704, y=437, width=62)
    paste_scaled(
        canvas,
        PARTS / "pupil_left.png",
        x=874,
        y=437,
        width=62,
        mirror=True,
    )

    pixels = canvas.load()
    for py in range(LEDGE_Y, canvas.height):
        for px in range(canvas.width):
            red, green, blue, _ = pixels[px, py]
            pixels[px, py] = (red, green, blue, 0)

    destination = OUTPUT / "frame_03_horizontal_ears_full_eyes_v1.png"
    canvas.save(destination)
    return destination


def build_relaxed_ear_chin_chest() -> Path:
    """Build frame 4 with relaxed ears, exposed chin, and emerging chest."""
    horizontal_offset = 500
    vertical_offset = 20
    canvas = Image.new("RGBA", REFERENCE_CANVAS, (0, 0, 0, 0))

    paste_scaled(
        canvas,
        PARTS / "body.png",
        x=64 + horizontal_offset,
        y=360 + vertical_offset,
        width=512,
    )
    paste_scaled(
        canvas,
        PARTS / "ear_droop_left.png",
        x=10 + horizontal_offset,
        y=162 + vertical_offset,
        width=230,
    )
    paste_scaled(
        canvas,
        PARTS / "ear_droop_left.png",
        x=400 + horizontal_offset,
        y=162 + vertical_offset,
        width=230,
        mirror=True,
    )
    paste_scaled(
        canvas,
        PARTS / "head_base.png",
        x=90 + horizontal_offset,
        y=40 + vertical_offset,
        width=460,
    )
    paste_scaled(
        canvas,
        PARTS / "blush_left.png",
        x=143 + horizontal_offset,
        y=408 + vertical_offset,
        width=82,
        opacity=0.45,
    )
    paste_scaled(
        canvas,
        PARTS / "blush_left.png",
        x=415 + horizontal_offset,
        y=408 + vertical_offset,
        width=82,
        mirror=True,
        opacity=0.45,
    )
    paste_scaled(
        canvas,
        PARTS / "eye_normal_left.png",
        x=165 + horizontal_offset,
        y=315 + vertical_offset,
        width=110,
    )
    paste_scaled(
        canvas,
        PARTS / "eye_normal_left.png",
        x=365 + horizontal_offset,
        y=315 + vertical_offset,
        width=110,
        mirror=True,
    )
    paste_scaled(
        canvas,
        PARTS / "pupil_left.png",
        x=204 + horizontal_offset,
        y=337 + vertical_offset,
        width=62,
    )
    paste_scaled(
        canvas,
        PARTS / "pupil_left.png",
        x=374 + horizontal_offset,
        y=337 + vertical_offset,
        width=62,
        mirror=True,
    )
    paste_scaled(
        canvas,
        PARTS / "mouth_closed.png",
        x=274 + horizontal_offset,
        y=421 + vertical_offset,
        width=92,
    )

    pixels = canvas.load()
    for py in range(LEDGE_Y, canvas.height):
        for px in range(canvas.width):
            red, green, blue, _ = pixels[px, py]
            pixels[px, py] = (red, green, blue, 0)

    destination = OUTPUT / "frame_04_relaxed_ears_chin_chest_v1.png"
    canvas.save(destination)
    return destination


def build_wide_ledge_guide() -> Path:
    """Build a preview-only ledge guide for the wide horizontal-ear canvas."""
    guide = Image.new("RGBA", REFERENCE_CANVAS, (0, 0, 0, 0))
    for py in range(LEDGE_Y, LEDGE_Y + 3):
        for px in range(guide.width):
            guide.putpixel((px, py), (255, 255, 255, 255))
    destination = OUTPUT / "ledge_guide_wide_preview.png"
    guide.save(destination)
    return destination


def build_sitting_ledge_guide() -> Path:
    """Build the preview-only ledge guide for the completed seated pose."""
    guide = Image.new("RGBA", SITTING_CANVAS, (0, 0, 0, 0))
    for py in range(SITTING_LEDGE_Y, SITTING_LEDGE_Y + 3):
        for px in range(guide.width):
            guide.putpixel((px, py), (255, 255, 255, 255))
    destination = OUTPUT / "ledge_guide_sitting_preview.png"
    guide.save(destination)
    return destination


if __name__ == "__main__":
    print(build_half_hidden_ears())
    print(build_peeking_head())
    print(build_horizontal_reference_ears())
    print(build_horizontal_ear_peek())
    print(build_horizontal_ear_full_eyes())
    print(build_relaxed_ear_chin_chest())
    print(build_wide_ledge_guide())
    print(build_sitting_ledge_guide())
