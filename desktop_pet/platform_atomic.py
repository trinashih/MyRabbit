"""JSON-driven platform climb, peek, and life atoms P01-P17."""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from pathlib import Path

from PIL import Image

from desktop_pet.character import Character


ROOT = Path(__file__).resolve().parents[1]
ATOM_PATH = ROOT / "characters" / "companion_v1" / "atoms" / "platform" / "index.json"
POSE_DIR = ROOT / "characters" / "companion_v1" / "poses"


@dataclass(frozen=True)
class PlatformAtom:
    """One independently selectable platform behavior."""

    atom_id: str
    stable_id: str
    label: str
    pose_paths: tuple[Path, ...]
    hold: bool
    event: str | None
    next_state: str | None


def load_platform_atoms(path: Path = ATOM_PATH) -> tuple[PlatformAtom, ...]:
    """Load the unique P01-P11 and P17 platform visuals."""
    data = json.loads(path.read_text(encoding="utf-8"))
    atoms: list[PlatformAtom] = []
    seen: set[str] = set()
    for item in data["atoms"]:
        atom_id = item["catalog_id"]
        if atom_id in seen:
            raise ValueError(f"Duplicate platform atom id: {atom_id}")
        seen.add(atom_id)
        pose_paths = tuple(POSE_DIR / filename for filename in item["poses"])
        for pose_path in pose_paths:
            if not pose_path.is_file():
                raise FileNotFoundError(f"Missing platform pose: {pose_path}")
        atoms.append(
            PlatformAtom(
                atom_id=atom_id,
                stable_id=item["id"],
                label=item["label"]["zh_TW"],
                pose_paths=pose_paths,
                hold=bool(item.get("hold", False)),
                event=item.get("event"),
                next_state=item.get("next"),
            )
        )
    return tuple(atoms)


PLATFORM_ATOMS = load_platform_atoms()


def render_without_preview_guide(pose_path: Path) -> Image.Image:
    """Render character art while excluding the fake white ledge guide."""
    character = Character.load(pose_path)
    character = replace(
        character,
        parts=tuple(
            part for part in character.parts if part.name != "ledge_guide"
        ),
    )
    image = character.render().convert("RGBA")
    bounds = image.getchannel("A").getbbox()
    if bounds is None:
        raise ValueError(f"Platform pose has no visible pixels: {pose_path}")
    return image.crop(bounds)
