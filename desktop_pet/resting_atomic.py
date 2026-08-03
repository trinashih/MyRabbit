"""JSON-driven resting and sleeping atoms."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from desktop_pet.character import Character


ROOT = Path(__file__).resolve().parents[1]
ATOM_DIR = ROOT / "characters" / "companion_v1" / "atoms" / "resting"


@dataclass(frozen=True)
class RestingAtom:
    """One approved resting pose."""

    atom_id: str
    stable_id: str
    label: str
    view: str
    state: str
    pose_path: Path
    mirror: bool


def load_resting_atoms(atom_dir: Path = ATOM_DIR) -> tuple[RestingAtom, ...]:
    """Load the ordered 5/15 resting registry."""
    index = json.loads((atom_dir / "index.json").read_text(encoding="utf-8"))
    atoms: list[RestingAtom] = []
    seen_ids: set[str] = set()
    for filename in index["atoms"]:
        descriptor_path = atom_dir / filename
        descriptor = json.loads(descriptor_path.read_text(encoding="utf-8"))
        stable_id = descriptor["id"]
        if stable_id in seen_ids:
            raise ValueError(f"Duplicate resting atom id: {stable_id}")
        seen_ids.add(stable_id)
        pose_path = (descriptor_path.parent / descriptor["render"]["pose"]).resolve()
        if not pose_path.is_file():
            raise FileNotFoundError(f"Missing resting pose: {pose_path}")
        atoms.append(
            RestingAtom(
                atom_id=descriptor["catalog_id"],
                stable_id=stable_id,
                label=descriptor["label"]["zh_TW"],
                view=descriptor["view"],
                state=descriptor["state"],
                pose_path=pose_path,
                mirror=bool(descriptor["render"].get("mirror", False)),
            )
        )
    return tuple(atoms)


RESTING_ATOMS = load_resting_atoms()


class RestingAtomicRenderer:
    """Render one approved resting atom without altering its registration."""

    def render(self, atom: RestingAtom) -> Image.Image:
        image = Character.load(atom.pose_path).render().convert("RGBA")
        if atom.mirror:
            image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        return image
