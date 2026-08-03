"""JSON-driven strict-side lying expression atoms."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from desktop_pet.character import Character


ROOT = Path(__file__).resolve().parents[1]
ATOM_DIR = ROOT / "characters" / "companion_v1" / "atoms" / "side_lie"


@dataclass(frozen=True)
class SideLieAtom:
    """One strict-side lying expression."""

    atom_id: str
    stable_id: str
    label: str
    expression: str
    pose_path: Path


def load_side_lie_atoms(atom_dir: Path = ATOM_DIR) -> tuple[SideLieAtom, ...]:
    """Load the ordered strict-side lying expression registry."""
    index = json.loads((atom_dir / "index.json").read_text(encoding="utf-8"))
    atoms: list[SideLieAtom] = []
    seen_ids: set[str] = set()
    for position, filename in enumerate(index["atoms"], start=1):
        descriptor_path = atom_dir / filename
        descriptor = json.loads(descriptor_path.read_text(encoding="utf-8"))
        stable_id = descriptor["id"]
        if stable_id in seen_ids:
            raise ValueError(f"Duplicate side-lie atom id: {stable_id}")
        seen_ids.add(stable_id)
        pose_path = (descriptor_path.parent / descriptor["render"]["pose"]).resolve()
        if not pose_path.is_file():
            raise FileNotFoundError(f"Missing side-lie pose: {pose_path}")
        atoms.append(
            SideLieAtom(
                atom_id=f"SL{position:02d}",
                stable_id=stable_id,
                label=descriptor["label"]["zh_TW"],
                expression=descriptor["expression"],
                pose_path=pose_path,
            )
        )
    return tuple(atoms)


SIDE_LIE_ATOMS = load_side_lie_atoms()


class SideLieAtomicRenderer:
    """Render one side-lie expression facing left or right."""

    def render(self, atom: SideLieAtom, *, facing: str = "left") -> Image.Image:
        image = Character.load(atom.pose_path).render().convert("RGBA")
        if facing == "left":
            return image
        if facing == "right":
            return image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        raise ValueError(f"Unknown facing direction: {facing}")
