"""JSON-driven strict-side jumping atoms J01-J08."""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from pathlib import Path

from PIL import Image

from desktop_pet.character import Character, Part


ROOT = Path(__file__).resolve().parents[1]
ATOM_DIR = ROOT / "characters" / "companion_v1" / "atoms" / "side_jump"
EXPRESSION_PATH = (
    ROOT
    / "characters"
    / "companion_v1"
    / "modifiers"
    / "ground_expressions.json"
)
UNIFIED_CANVAS = (900, 900)


@dataclass(frozen=True)
class SideJumpAtom:
    """One approved side-jump clip plus its screen-space trajectory."""

    atom_id: str
    stable_id: str
    label: str
    facing: str
    pose_paths: tuple[Path, ...]
    mirror: bool
    frame_ms: tuple[int, ...]
    offset_x: tuple[int, ...]
    offset_y: tuple[int, ...]
    start_level: str
    end_level: str


def load_side_jump_atoms(atom_dir: Path = ATOM_DIR) -> tuple[SideJumpAtom, ...]:
    """Load and validate the ordered J01-J08 registry."""
    index = json.loads((atom_dir / "index.json").read_text(encoding="utf-8"))
    atoms: list[SideJumpAtom] = []
    seen: set[str] = set()
    for filename in index["atoms"]:
        descriptor_path = atom_dir / filename
        descriptor = json.loads(descriptor_path.read_text(encoding="utf-8"))
        atom_id = descriptor["catalog_id"]
        if atom_id in seen:
            raise ValueError(f"Duplicate side-jump atom id: {atom_id}")
        seen.add(atom_id)
        render = descriptor["render"]
        pose_paths = tuple(
            (descriptor_path.parent / pose).resolve() for pose in render["poses"]
        )
        for pose_path in pose_paths:
            if not pose_path.is_file():
                raise FileNotFoundError(f"Missing side-jump pose: {pose_path}")
        frame_ms = tuple(int(value) for value in render["frame_ms"])
        offset_x = tuple(int(value) for value in render["offset_x"])
        offset_y = tuple(int(value) for value in render["offset_y"])
        lengths = {len(pose_paths), len(frame_ms), len(offset_x), len(offset_y)}
        if len(lengths) != 1:
            raise ValueError(f"Mismatched side-jump arrays in {atom_id}")
        if any(value <= 0 for value in frame_ms):
            raise ValueError(f"Invalid frame duration in {atom_id}")
        runtime = descriptor["runtime"]
        atoms.append(
            SideJumpAtom(
                atom_id=atom_id,
                stable_id=descriptor["id"],
                label=descriptor["label"]["zh_TW"],
                facing=descriptor["facing"],
                pose_paths=pose_paths,
                mirror=bool(render["mirror"]),
                frame_ms=frame_ms,
                offset_x=offset_x,
                offset_y=offset_y,
                start_level=runtime["start_level"],
                end_level=runtime["end_level"],
            )
        )
    return tuple(atoms)


SIDE_JUMP_ATOMS = load_side_jump_atoms()
_EXPRESSION_DATA = json.loads(EXPRESSION_PATH.read_text(encoding="utf-8"))
SIDE_JUMP_EXPRESSIONS = dict(_EXPRESSION_DATA["expressions"])
SIDE_JUMP_NECK_OVERLAY = _EXPRESSION_DATA["neck_overlay"]


class SideJumpAtomicRenderer:
    """Render approved jump art without resizing individual poses."""

    def render(
        self,
        atom: SideJumpAtom,
        frame_index: int,
        *,
        expression: str | None = None,
    ) -> Image.Image:
        index = frame_index % len(atom.pose_paths)
        character = Character.load(atom.pose_paths[index])
        if expression is not None:
            if expression not in SIDE_JUMP_EXPRESSIONS:
                raise ValueError(f"Unknown side-jump expression: {expression}")
            head = next((part for part in character.parts if part.name == "head"), None)
            if head is None:
                raise ValueError(
                    f"Side-jump pose has no swappable head: {atom.pose_paths[index]}"
                )
            replacement = replace(
                head,
                file=str(SIDE_JUMP_EXPRESSIONS[expression]["head"]),
            )
            overlay = Part(
                name="neck_seam_cover",
                file=SIDE_JUMP_NECK_OVERLAY,
                x=head.x,
                y=head.y,
                width=head.width,
                z=40,
                rotation_degrees=head.rotation_degrees,
            )
            character = replace(
                character,
                parts=tuple(
                    replacement if part.name == "head" else part
                    for part in character.parts
                )
                + (overlay,),
            )
        source = character.render().convert("RGBA")
        if source.size != UNIFIED_CANVAS:
            canvas = Image.new("RGBA", UNIFIED_CANVAS, (0, 0, 0, 0))
            canvas.alpha_composite(
                source,
                ((canvas.width - source.width) // 2, canvas.height - source.height),
            )
            source = canvas
        if atom.mirror:
            source = source.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        return source
