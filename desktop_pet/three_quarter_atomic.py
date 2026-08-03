"""JSON-driven three-quarter expression atoms."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from desktop_pet.character import Character


ROOT = Path(__file__).resolve().parents[1]
ATOM_DIR = ROOT / "characters" / "companion_v1" / "atoms" / "three_quarter"


@dataclass(frozen=True)
class ThreeQuarterAtom:
    """One independently callable three-quarter expression."""

    atom_id: str
    stable_id: str
    label: str
    view: str
    expression: str
    pose_path: Path


def load_three_quarter_atoms(
    atom_dir: Path = ATOM_DIR,
) -> tuple[ThreeQuarterAtom, ...]:
    """Load the ordered three-quarter registry and validate its pose files."""
    index = json.loads((atom_dir / "index.json").read_text(encoding="utf-8"))
    atoms: list[ThreeQuarterAtom] = []
    seen: set[str] = set()
    for position, filename in enumerate(index["atoms"], start=1):
        descriptor_path = atom_dir / filename
        descriptor = json.loads(descriptor_path.read_text(encoding="utf-8"))
        stable_id = descriptor["id"]
        if stable_id in seen:
            raise ValueError(f"Duplicate three-quarter atom id: {stable_id}")
        seen.add(stable_id)
        pose_path = (descriptor_path.parent / descriptor["render"]["pose"]).resolve()
        if not pose_path.is_file():
            raise FileNotFoundError(f"Missing three-quarter pose: {pose_path}")
        atoms.append(
            ThreeQuarterAtom(
                atom_id=f"Q{position:02d}",
                stable_id=stable_id,
                label=descriptor["label"]["zh_TW"],
                view=descriptor["view"],
                expression=descriptor["expression"],
                pose_path=pose_path,
            )
        )
    return tuple(atoms)


THREE_QUARTER_ATOMS = load_three_quarter_atoms()


class ThreeQuarterAtomicRenderer:
    """Render an approved three-quarter atom without modifying its geometry."""

    def render(self, atom: ThreeQuarterAtom) -> Image.Image:
        return Character.load(atom.pose_path).render().convert("RGBA")
