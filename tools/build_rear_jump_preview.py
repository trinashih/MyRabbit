"""Build a first visual preview of the rear-facing jump-away sequence."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
FRAME_DIR = ROOT / "assets" / "parts" / "companion_v1" / "animations" / "rear_jump"
RECOVERY = ROOT / "assets" / "parts" / "companion_v1" / "rear" / "rear_straight_v1.png"
OUTPUT = ROOT / "outputs" / "rear_jump_preview_v1.gif"
CANVAS = (760, 1150)
GROUND_Y = 1105
BACKGROUND = (30, 30, 30, 255)


@dataclass(frozen=True)
class PreviewFrame:
    """One source sprite and its preview placement."""

    path: Path
    width: int
    lift: int
    duration_ms: int


FRAMES = (
    PreviewFrame(FRAME_DIR / "frame_01_anticipation_v1_connected.png", 600, 0, 300),
    PreviewFrame(FRAME_DIR / "frame_02_takeoff_v1_connected.png", 600, 100, 125),
    PreviewFrame(FRAME_DIR / "frame_03_vertical_airborne_v2_connected.png", 650, 215, 200),
    PreviewFrame(FRAME_DIR / "frame_04_descent_tuck_v1_connected.png", 600, 115, 150),
    PreviewFrame(FRAME_DIR / "frame_05_compressed_landing_v1_connected.png", 610, 0, 240),
    PreviewFrame(RECOVERY, 540, 0, 650),
)


def render_frame(frame: PreviewFrame) -> Image.Image:
    """Crop, scale, and ground-align one transparent sprite."""
    with Image.open(frame.path) as source:
        sprite = source.convert("RGBA")
    bounds = sprite.getchannel("A").getbbox()
    if bounds is None:
        raise ValueError(f"No visible pixels in {frame.path}")
    sprite = sprite.crop(bounds)
    scale = frame.width / sprite.width
    sprite = sprite.resize(
        (frame.width, round(sprite.height * scale)),
        Image.Resampling.LANCZOS,
    )

    canvas = Image.new("RGBA", CANVAS, BACKGROUND)
    x = (CANVAS[0] - sprite.width) // 2
    y = GROUND_Y - sprite.height - frame.lift
    canvas.alpha_composite(sprite, (x, y))
    return canvas.convert("RGB")


def main() -> None:
    """Write the looping rear-jump GIF."""
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    images = [render_frame(frame) for frame in FRAMES]
    images[0].save(
        OUTPUT,
        save_all=True,
        append_images=images[1:],
        duration=[frame.duration_ms for frame in FRAMES],
        loop=0,
        disposal=2,
        optimize=False,
    )
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
