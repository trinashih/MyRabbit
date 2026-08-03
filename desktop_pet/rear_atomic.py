"""JSON-driven rear-view pose and turning atoms."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from desktop_pet.character import Character


ROOT = Path(__file__).resolve().parents[1]
ATOM_DIR = ROOT / "characters" / "companion_v1" / "atoms" / "rear"


@dataclass(frozen=True)
class RearAtom:
    """One rear pose or discrete view-turn sequence."""

    atom_id: str
    stable_id: str
    label: str
    atom_type: str
    view: str
    pose_paths: tuple[Path, ...]
    offsets: tuple[tuple[int, int], ...]
    frame_ms: int


def load_rear_atoms(atom_dir: Path = ATOM_DIR) -> tuple[RearAtom, ...]:
    """Load and validate the ordered rear-view registry."""
    index = json.loads((atom_dir / "index.json").read_text(encoding="utf-8"))
    atoms: list[RearAtom] = []
    seen: set[str] = set()
    for position, filename in enumerate(index["atoms"], start=1):
        descriptor_path = atom_dir / filename
        descriptor = json.loads(descriptor_path.read_text(encoding="utf-8"))
        stable_id = descriptor["id"]
        if stable_id in seen:
            raise ValueError(f"Duplicate rear atom id: {stable_id}")
        seen.add(stable_id)
        pose_paths = tuple(
            (descriptor_path.parent / pose).resolve()
            for pose in descriptor["render"]["poses"]
        )
        for pose_path in pose_paths:
            if not pose_path.is_file():
                raise FileNotFoundError(f"Missing rear pose: {pose_path}")
        offsets = tuple(
            (int(offset[0]), int(offset[1]))
            for offset in descriptor["render"]["offsets"]
        )
        if len(offsets) != len(pose_paths):
            raise ValueError("Rear pose and offset counts must match")
        frame_ms = int(descriptor["render"]["frame_ms"])
        if frame_ms <= 0:
            raise ValueError(f"Invalid rear frame duration: {frame_ms}")
        atoms.append(
            RearAtom(
                atom_id=f"R{position:02d}",
                stable_id=stable_id,
                label=descriptor["label"]["zh_TW"],
                atom_type=descriptor["type"],
                view=descriptor["view"],
                pose_paths=pose_paths,
                offsets=offsets,
                frame_ms=frame_ms,
            )
        )
    return tuple(atoms)


REAR_ATOMS = load_rear_atoms()


class RearAtomicRenderer:
    """Render frames from an approved rear atom."""

    def render(self, atom: RearAtom, frame_index: int = 0) -> Image.Image:
        pose_path = atom.pose_paths[frame_index % len(atom.pose_paths)]
        image = Character.load(pose_path).render().convert("RGBA")
        offset = atom.offsets[frame_index % len(atom.offsets)]
        if offset == (0, 0):
            return image
        canvas = Image.new("RGBA", image.size, (0, 0, 0, 0))
        canvas.alpha_composite(image, offset)
        return canvas
