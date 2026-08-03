"""JSON-driven ground-locomotion atoms M01-M12."""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from pathlib import Path

from PIL import Image

from desktop_pet.character import Character, Part


ROOT = Path(__file__).resolve().parents[1]
ATOM_DIR = ROOT / "characters" / "companion_v1" / "atoms" / "ground"
EXPRESSION_PATH = (
    ROOT
    / "characters"
    / "companion_v1"
    / "modifiers"
    / "ground_expressions.json"
)
UNIFIED_CANVAS = (900, 900)


@dataclass(frozen=True)
class GroundAtom:
    """One ground-locomotion sequence or runtime policy."""

    atom_id: str
    stable_id: str
    label: str
    atom_type: str
    facing: str
    pose_paths: tuple[Path, ...]
    mirrors: tuple[bool, ...]
    frame_ms: tuple[int, ...]
    delta_x: tuple[int, ...]
    loop: bool
    cycles_in_preview: int


def load_ground_atoms(atom_dir: Path = ATOM_DIR) -> tuple[GroundAtom, ...]:
    """Load and validate the ordered M01-M12 registry."""
    index = json.loads((atom_dir / "index.json").read_text(encoding="utf-8"))
    atoms: list[GroundAtom] = []
    seen: set[str] = set()
    for filename in index["atoms"]:
        descriptor_path = atom_dir / filename
        descriptor = json.loads(descriptor_path.read_text(encoding="utf-8"))
        atom_id = descriptor["catalog_id"]
        if atom_id in seen:
            raise ValueError(f"Duplicate ground atom id: {atom_id}")
        seen.add(atom_id)
        render = descriptor["render"]
        pose_paths = tuple(
            (descriptor_path.parent / pose).resolve() for pose in render["poses"]
        )
        for pose_path in pose_paths:
            if not pose_path.is_file():
                raise FileNotFoundError(f"Missing ground pose: {pose_path}")
        mirrors = tuple(bool(value) for value in render["mirrors"])
        frame_ms = tuple(int(value) for value in render["frame_ms"])
        delta_x = tuple(int(value) for value in render["delta_x"])
        lengths = {len(pose_paths), len(mirrors), len(frame_ms), len(delta_x)}
        if len(lengths) != 1:
            raise ValueError(f"Mismatched ground frame arrays in {atom_id}")
        if any(value <= 0 for value in frame_ms):
            raise ValueError(f"Invalid frame duration in {atom_id}")
        runtime = descriptor["runtime"]
        if int(runtime["ground_y"]) != 830:
            raise ValueError(f"Ground atom {atom_id} must use ground_y 830")
        atoms.append(
            GroundAtom(
                atom_id=atom_id,
                stable_id=descriptor["id"],
                label=descriptor["label"]["zh_TW"],
                atom_type=descriptor["type"],
                facing=descriptor["facing"],
                pose_paths=pose_paths,
                mirrors=mirrors,
                frame_ms=frame_ms,
                delta_x=delta_x,
                loop=bool(runtime["loop"]),
                cycles_in_preview=int(runtime.get("cycles_in_preview", 1)),
            )
        )
    return tuple(atoms)


GROUND_ATOMS = load_ground_atoms()


def load_ground_expressions(path: Path = EXPRESSION_PATH) -> dict[str, dict[str, object]]:
    """Load reusable head swaps without multiplying movement atoms."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return dict(data["expressions"])


GROUND_EXPRESSIONS = load_ground_expressions()
GROUND_NECK_OVERLAY = json.loads(
    EXPRESSION_PATH.read_text(encoding="utf-8")
)["neck_overlay"]


def render_on_unified_canvas(pose_path: Path, *, mirror: bool) -> Image.Image:
    """Render an approved pose on the locked 900x900 ground canvas."""
    source = Character.load(pose_path).render().convert("RGBA")
    if source.size != UNIFIED_CANVAS:
        canvas = Image.new("RGBA", UNIFIED_CANVAS, (0, 0, 0, 0))
        canvas.alpha_composite(
            source,
            ((canvas.width - source.width) // 2, canvas.height - source.height),
        )
        source = canvas
    if mirror:
        source = source.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return source


class GroundAtomicRenderer:
    """Render a frame from a ground atom without changing its scale."""

    def render(
        self,
        atom: GroundAtom,
        frame_index: int,
        *,
        expression: str | None = None,
    ) -> Image.Image:
        index = frame_index % len(atom.pose_paths)
        if expression is None:
            return render_on_unified_canvas(
                atom.pose_paths[index],
                mirror=atom.mirrors[index],
            )
        if expression not in GROUND_EXPRESSIONS:
            raise ValueError(f"Unknown ground expression: {expression}")
        character = Character.load(atom.pose_paths[index])
        head = next((part for part in character.parts if part.name == "head"), None)
        if head is None:
            raise ValueError(f"Ground pose has no swappable head: {atom.pose_paths[index]}")
        replacement = replace(
            head,
            file=str(GROUND_EXPRESSIONS[expression]["head"]),
        )
        overlay = Part(
            name="neck_seam_cover",
            file=GROUND_NECK_OVERLAY,
            x=head.x,
            y=head.y,
            width=head.width,
            z=40,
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
        if atom.mirrors[index]:
            source = source.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        return source
