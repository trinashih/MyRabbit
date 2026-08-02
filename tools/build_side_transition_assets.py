"""Normalize generated side-transition bodies onto the runtime canvas."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = (
    PROJECT_ROOT
    / "assets"
    / "parts"
    / "companion_v1"
    / "animations"
    / "side_transitions"
)
CANVAS_SIZE = (900, 900)


@dataclass(frozen=True)
class TransitionSpec:
    """Placement for one normalized body transition frame."""

    source: str
    output: str
    subject_width: int
    subject_left: int
    ground_y: int


SPECS = (
    TransitionSpec(
        "body_01_rise_prepare_v1.png",
        "body_01_rise_prepare_aligned_v1.png",
        600,
        284,
        830,
    ),
    TransitionSpec(
        "body_02_start_crouch_v1.png",
        "body_02_start_crouch_aligned_v1.png",
        650,
        215,
        830,
    ),
    TransitionSpec(
        "body_03_stop_brace_v1.png",
        "body_03_stop_brace_aligned_v1.png",
        630,
        220,
        830,
    ),
)


def normalize(spec: TransitionSpec) -> Path:
    """Crop visible pixels, resize, and align one transition body."""
    with Image.open(ASSET_DIR / spec.source) as source:
        rgba = source.convert("RGBA")
    bbox = rgba.getchannel("A").getbbox()
    if bbox is None:
        raise ValueError(f"Transition source is fully transparent: {spec.source}")

    subject = rgba.crop(bbox)
    height = round(subject.height * spec.subject_width / subject.width)
    subject = subject.resize(
        (spec.subject_width, height),
        Image.Resampling.LANCZOS,
    )
    canvas = Image.new("RGBA", CANVAS_SIZE)
    canvas.alpha_composite(
        subject,
        (spec.subject_left, spec.ground_y - subject.height),
    )
    output = ASSET_DIR / spec.output
    canvas.save(output)
    return output


def main() -> None:
    """Build all normalized transition assets."""
    for spec in SPECS:
        print(normalize(spec))


if __name__ == "__main__":
    main()
