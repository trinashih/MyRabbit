"""JSON-driven rear vertical movement atoms V01-V04."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ATOM_DIR = ROOT / "characters" / "companion_v1" / "atoms" / "rear_vertical"
PARTS_DIR = ROOT / "assets" / "parts" / "companion_v1"
FRAME_DIR = PARTS_DIR / "animations" / "rear_jump"


@dataclass(frozen=True)
class RearVerticalFrame:
    """One rear sprite with locked apparent width and vertical lift."""

    path: Path
    width: int
    lift: int
    duration_ms: int


@dataclass(frozen=True)
class RearVerticalAtom:
    """One addressable rear vertical movement sequence."""

    atom_id: str
    stable_id: str
    label: str
    frames: tuple[RearVerticalFrame, ...]
    loop: bool
    next_state: str


def _resolve_frame(file: str) -> Path:
    if file.startswith("../rear/"):
        return PARTS_DIR / file.removeprefix("../")
    return FRAME_DIR / file


def load_rear_vertical_atoms(
    atom_dir: Path = ATOM_DIR,
) -> tuple[RearVerticalAtom, ...]:
    """Load and validate the ordered V01-V04 registry."""
    index = json.loads((atom_dir / "index.json").read_text(encoding="utf-8"))
    atoms: list[RearVerticalAtom] = []
    seen: set[str] = set()
    for filename in index["atoms"]:
        descriptor = json.loads((atom_dir / filename).read_text(encoding="utf-8"))
        atom_id = descriptor["catalog_id"]
        if atom_id in seen:
            raise ValueError(f"Duplicate rear vertical atom id: {atom_id}")
        seen.add(atom_id)
        frames: list[RearVerticalFrame] = []
        for item in descriptor["frames"]:
            path = _resolve_frame(item["file"])
            if not path.is_file():
                raise FileNotFoundError(f"Missing approved rear frame: {path}")
            width = int(item["width"])
            duration = int(item["duration_ms"])
            if width <= 0 or duration <= 0:
                raise ValueError(f"Invalid rear vertical frame in {atom_id}")
            frames.append(
                RearVerticalFrame(
                    path=path,
                    width=width,
                    lift=int(item["lift"]),
                    duration_ms=duration,
                )
            )
        runtime = descriptor["runtime"]
        atoms.append(
            RearVerticalAtom(
                atom_id=atom_id,
                stable_id=descriptor["id"],
                label=descriptor["label"]["zh_TW"],
                frames=tuple(frames),
                loop=bool(runtime["loop"]),
                next_state=runtime["next"],
            )
        )
    return tuple(atoms)


REAR_VERTICAL_ATOMS = load_rear_vertical_atoms()


def load_cropped_frame(frame: RearVerticalFrame) -> Image.Image:
    """Load one approved source image cropped only to visible alpha."""
    with Image.open(frame.path) as source:
        image = source.convert("RGBA")
    bounds = image.getchannel("A").getbbox()
    if bounds is None:
        raise ValueError(f"Rear frame has no visible pixels: {frame.path}")
    return image.crop(bounds)
