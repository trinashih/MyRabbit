"""JSON-driven generic prop interaction atoms O01-O12."""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from pathlib import Path

from PIL import Image

from desktop_pet.character import Character
from desktop_pet.holding_atomic import HOLDING_ATOMS

ROOT = Path(__file__).resolve().parents[1]
ATOM_PATH = (
    ROOT / "characters" / "companion_v1" / "atoms" / "prop_interaction" / "index.json"
)
POSE_DIR = ROOT / "characters" / "companion_v1" / "poses"
GROUND_PROP_BOTTOM = 880


@dataclass(frozen=True)
class PropInteractionAtom:
    """One generic prop state parameterized by a prop identifier."""

    atom_id: str
    stable_id: str
    label: str
    kind: str
    pose_path: Path | None
    uses: str | tuple[str, ...] | None
    next_state: str | None


def load_prop_interaction_atoms(
    path: Path = ATOM_PATH,
) -> tuple[PropInteractionAtom, ...]:
    """Load O01-O12 and validate every referenced key-art pose."""
    data = json.loads(path.read_text(encoding="utf-8"))
    atoms: list[PropInteractionAtom] = []
    for item in data["atoms"]:
        pose_path = POSE_DIR / item["pose"] if "pose" in item else None
        if pose_path is not None and not pose_path.is_file():
            raise FileNotFoundError(f"Missing prop interaction pose: {pose_path}")
        raw_uses = item.get("uses")
        uses = tuple(raw_uses) if isinstance(raw_uses, list) else raw_uses
        atoms.append(
            PropInteractionAtom(
                atom_id=item["catalog_id"],
                stable_id=item["id"],
                label=item["label"]["zh_TW"],
                kind=item["kind"],
                pose_path=pose_path,
                uses=uses,
                next_state=item.get("next"),
            )
        )
    return tuple(atoms)


PROP_INTERACTION_ATOMS = load_prop_interaction_atoms()
PROP_HOLD_MAP = json.loads(ATOM_PATH.read_text(encoding="utf-8"))["hold_atom_by_prop"]

PROP_FILE_BY_ID = {
    "envelope": "props/envelope_v1.png",
    "coffee_mug": "props/coffee_mug_v1.png",
    "heart_pillow": "props/heart_pillow_v1.png",
    "christmas_bauble": "props/christmas_bauble_v1.png",
    "christmas_bauble_pink": "props/christmas_bauble_pink_v1.png",
    "carrot": "props/carrot_v1.png",
}
HOLDING_BY_ID = {atom.atom_id: atom for atom in HOLDING_ATOMS}


def _part_height(character: Character, file: str, width: int) -> int:
    with Image.open(character.parts_dir / file) as source:
        return max(1, round(source.height * width / source.width))


def render_key_pose_for_prop(pose_path: Path, prop_id: str) -> Image.Image:
    """Swap one prop into generic key art while preserving its stage center."""
    if prop_id not in PROP_FILE_BY_ID:
        raise ValueError(f"Unknown prop id: {prop_id}")
    character = Character.load(pose_path)
    target_hold_id = PROP_HOLD_MAP[prop_id]
    hold_character = Character.load(HOLDING_BY_ID[target_hold_id].pose_path)
    hold_prop = next(part for part in hold_character.parts if part.name == "prop")
    target_file = PROP_FILE_BY_ID[prop_id]
    swapped = []
    found = False
    for part in character.parts:
        if part.name not in {"prop", "carrot_on_ground"}:
            swapped.append(part)
            continue
        found = True
        old_height = _part_height(character, part.file, part.width)
        center_x = part.x + part.width / 2
        new_height = _part_height(character, target_file, hold_prop.width)
        if part.name == "carrot_on_ground" or part.y >= 650:
            target_y = GROUND_PROP_BOTTOM - new_height
        else:
            center_y = part.y + old_height / 2
            target_y = round(center_y - new_height / 2)
        swapped.append(
            replace(
                part,
                file=target_file,
                width=hold_prop.width,
                x=round(center_x - hold_prop.width / 2),
                y=target_y,
            )
        )
    if not found:
        raise ValueError(f"Generic prop key pose has no prop layer: {pose_path}")
    return replace(character, parts=tuple(swapped)).render().convert("RGBA")
