"""Render the four-stage carrot pickup preview as a sheet and GIF."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from desktop_pet.character import Character


ROOT = Path(__file__).resolve().parents[1]
POSE_DIR = ROOT / "characters" / "companion_v1" / "poses"
OUTPUT_DIR = ROOT / "outputs"

POSES = (
    "prop_pickup_01_notice_carrot_preview.json",
    "prop_pickup_02_reach_carrot_preview.json",
    "prop_pickup_03_lift_carrot_preview.json",
    "three_quarter_hold_carrot.json",
)
LABELS = ("1  NOTICE", "2  REACH", "3  LIFT", "4  HOLD")
DURATIONS = (650, 230, 230, 850)

CELL_SIZE = (420, 500)
BACKGROUND = (30, 30, 30, 255)


def fit_frame(image: Image.Image) -> Image.Image:
    """Ground-align one rendered pose inside a shared comparison cell."""
    bounds = image.getchannel("A").getbbox()
    if bounds is None:
        raise ValueError("Pickup pose has no visible pixels")
    visible = image.crop(bounds)
    max_width = CELL_SIZE[0] - 28
    max_height = CELL_SIZE[1] - 58
    scale = min(max_width / visible.width, max_height / visible.height)
    visible = visible.resize(
        (round(visible.width * scale), round(visible.height * scale)),
        Image.Resampling.LANCZOS,
    )
    cell = Image.new("RGBA", CELL_SIZE, BACKGROUND)
    x = (CELL_SIZE[0] - visible.width) // 2
    y = CELL_SIZE[1] - visible.height - 12
    cell.alpha_composite(visible, (x, y))
    return cell


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    frames = [
        fit_frame(Character.load(POSE_DIR / pose).render())
        for pose in POSES
    ]

    sheet = Image.new(
        "RGBA",
        (CELL_SIZE[0] * len(frames), CELL_SIZE[1]),
        BACKGROUND,
    )
    draw = ImageDraw.Draw(sheet)
    for index, (frame, label) in enumerate(zip(frames, LABELS)):
        x = index * CELL_SIZE[0]
        sheet.alpha_composite(frame, (x, 0))
        draw.text((x + 16, 14), label, fill=(255, 255, 255, 255))
    sheet.save(OUTPUT_DIR / "prop_pickup_carrot_contact_sheet_v1.png")

    rgb_frames = [frame.convert("RGB") for frame in frames]
    rgb_frames[0].save(
        OUTPUT_DIR / "prop_pickup_carrot_preview_v1.gif",
        save_all=True,
        append_images=rgb_frames[1:],
        duration=DURATIONS,
        loop=0,
        disposal=2,
        optimize=False,
    )
    print("Wrote prop pickup contact sheet and GIF")


if __name__ == "__main__":
    main()
