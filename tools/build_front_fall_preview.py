"""Build a simple motion preview for the three front-facing fall keyframes."""

from __future__ import annotations

from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "assets" / "parts" / "companion_v1" / "animations" / "front_fall"
OUTPUT_PATH = ROOT / "outputs" / "front_fall_preview_v1.gif"

CANVAS_SIZE = (700, 1000)
SPRITE_WIDTH = 620
BACKGROUND = (30, 30, 30, 255)

KEYFRAMES = (
    ("frame_01_support_lost_v2_connected.png", 5, 480),
    ("frame_02_headfirst_fall_v2_connected.png", 80, 150),
    ("frame_03_preimpact_tuck_v2_connected.png", 145, 130),
    ("frame_04_first_contact_v2_connected.png", 245, 110),
    ("frame_05_max_squash_v2_connected.png", 294, 230),
    ("frame_06_recovery_crown_scale_v5_connected.png", 306, 760),
)


def render_frame(filename: str, y_offset: int) -> Image.Image:
    """Place one transparent keyframe on the shared preview canvas."""
    with Image.open(SOURCE_DIR / filename) as source:
        sprite = source.convert("RGBA")

    scale = SPRITE_WIDTH / sprite.width
    sprite = sprite.resize(
        (SPRITE_WIDTH, round(sprite.height * scale)),
        Image.Resampling.LANCZOS,
    )
    canvas = Image.new("RGBA", CANVAS_SIZE, BACKGROUND)
    x = (CANVAS_SIZE[0] - sprite.width) // 2
    canvas.alpha_composite(sprite, (x, y_offset))
    return canvas.convert("RGB")


def main() -> None:
    """Write a looping GIF while leaving source artwork untouched."""
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    frames = [render_frame(filename, y) for filename, y, _ in KEYFRAMES]
    durations = [duration for _, _, duration in KEYFRAMES]
    frames[0].save(
        OUTPUT_PATH,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
        disposal=2,
        optimize=False,
    )
    print(f"Wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
