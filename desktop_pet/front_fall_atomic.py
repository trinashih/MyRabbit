"""JSON-driven front fall atoms D01-D06."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ATOM_DIR = ROOT / "characters" / "companion_v1" / "atoms" / "front_fall"
FRAME_DIR = (
    ROOT / "assets" / "parts" / "companion_v1" / "animations" / "front_fall"
)


@dataclass(frozen=True)
class FallFrame:
    """One approved transparent fall image and its screen progress."""

    path: Path
    duration_ms: int
    fall_progress: float


@dataclass(frozen=True)
class FrontFallAtom:
    """One independently addressable fall or recovery behavior."""

    atom_id: str
    stable_id: str
    label: str
    frames: tuple[FallFrame, ...]
    loop: bool
    next_state: str


def load_front_fall_atoms(atom_dir: Path = ATOM_DIR) -> tuple[FrontFallAtom, ...]:
    """Load and validate D01-D06 without modifying approved artwork."""
    index = json.loads((atom_dir / "index.json").read_text(encoding="utf-8"))
    atoms: list[FrontFallAtom] = []
    seen: set[str] = set()
    for filename in index["atoms"]:
        descriptor = json.loads((atom_dir / filename).read_text(encoding="utf-8"))
        atom_id = descriptor["catalog_id"]
        if atom_id in seen:
            raise ValueError(f"Duplicate front-fall atom id: {atom_id}")
        seen.add(atom_id)
        frames: list[FallFrame] = []
        for item in descriptor["frames"]:
            path = FRAME_DIR / item["file"]
            if not path.is_file():
                raise FileNotFoundError(f"Missing approved fall frame: {path}")
            duration = int(item["duration_ms"])
            progress = float(item["fall_progress"])
            if duration <= 0 or not 0.0 <= progress <= 1.0:
                raise ValueError(f"Invalid fall frame in {atom_id}")
            frames.append(FallFrame(path, duration, progress))
        runtime = descriptor["runtime"]
        atoms.append(
            FrontFallAtom(
                atom_id=atom_id,
                stable_id=descriptor["id"],
                label=descriptor["label"]["zh_TW"],
                frames=tuple(frames),
                loop=bool(runtime["loop"]),
                next_state=runtime["next"],
            )
        )
    return tuple(atoms)


FRONT_FALL_ATOMS = load_front_fall_atoms()


def load_cropped_frame(frame: FallFrame) -> Image.Image:
    """Load one frame cropped only to its alpha bounds."""
    with Image.open(frame.path) as source:
        image = source.convert("RGBA")
    bounds = image.getchannel("A").getbbox()
    if bounds is None:
        raise ValueError(f"Fall frame has no visible pixels: {frame.path}")
    return image.crop(bounds)
