"""JSON-driven prop-holding atoms H01-H07."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from desktop_pet.character import Character


ROOT = Path(__file__).resolve().parents[1]
ATOM_PATH = ROOT / "characters" / "companion_v1" / "atoms" / "holding" / "index.json"
POSE_DIR = ROOT / "characters" / "companion_v1" / "poses"


@dataclass(frozen=True)
class HoldingAtom:
    """One approved empty-hand or prop-specific holding composition."""

    atom_id: str
    stable_id: str
    label: str
    pose_path: Path
    prop: str | None
    hand_policy: str


def load_holding_atoms(path: Path = ATOM_PATH) -> tuple[HoldingAtom, ...]:
    """Load and validate H01-H07 without normalizing paw placements."""
    data = json.loads(path.read_text(encoding="utf-8"))
    atoms: list[HoldingAtom] = []
    for item in data["atoms"]:
        pose_path = POSE_DIR / item["pose"]
        if not pose_path.is_file():
            raise FileNotFoundError(f"Missing holding pose: {pose_path}")
        atoms.append(
            HoldingAtom(
                atom_id=item["catalog_id"],
                stable_id=item["id"],
                label=item["label"]["zh_TW"],
                pose_path=pose_path,
                prop=item["prop"],
                hand_policy=item.get("hand_policy", "general_forearms"),
            )
        )
    return tuple(atoms)


HOLDING_ATOMS = load_holding_atoms()


class HoldingAtomicRenderer:
    """Render one approved holding pose at its native 800x900 canvas."""

    def render(self, atom: HoldingAtom) -> Image.Image:
        image = Character.load(atom.pose_path).render().convert("RGBA")
        if image.size != (800, 900):
            raise ValueError(f"Holding pose must use 800x900 canvas: {atom.pose_path}")
        return image
