"""JSON-driven ear-grab atoms G01-G09."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ATOM_PATH = ROOT / "characters" / "companion_v1" / "atoms" / "ear_grab" / "index.json"
POSE_DIR = ROOT / "characters" / "companion_v1" / "poses"


@dataclass(frozen=True)
class EarGrabAtom:
    """One ear-grab state, expression, or state-machine edge."""

    atom_id: str
    stable_id: str
    label: str
    pose_path: Path
    side: str
    anchor: tuple[int, int]
    mode: str
    next_state: str | None
    mirror_for_right: bool


def load_ear_grab_atoms(path: Path = ATOM_PATH) -> tuple[EarGrabAtom, ...]:
    """Load G01-G09 and verify their anchors against the pose files."""
    data = json.loads(path.read_text(encoding="utf-8"))
    atoms: list[EarGrabAtom] = []
    for item in data["atoms"]:
        pose_path = POSE_DIR / item["pose"]
        if not pose_path.is_file():
            raise FileNotFoundError(f"Missing ear-grab pose: {pose_path}")
        pose = json.loads(pose_path.read_text(encoding="utf-8"))
        anchor = tuple(int(value) for value in item["anchor"])
        anchor_name = (
            "right_ear_grab_point" if item["side"] == "right"
            else "left_ear_grab_point"
        )
        recorded = pose.get("anchors", {}).get(anchor_name)
        if item["side"] != "either" and recorded != list(anchor):
            raise ValueError(f"Anchor mismatch in {item['catalog_id']}")
        atoms.append(
            EarGrabAtom(
                atom_id=item["catalog_id"],
                stable_id=item["id"],
                label=item["label"]["zh_TW"],
                pose_path=pose_path,
                side=item["side"],
                anchor=(anchor[0], anchor[1]),
                mode=item["mode"],
                next_state=item.get("next"),
                mirror_for_right=bool(item.get("mirror_for_right", False)),
            )
        )
    return tuple(atoms)


EAR_GRAB_ATOMS = load_ear_grab_atoms()
