"""Reusable renderer for front-facing expression and tracking atoms."""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from pathlib import Path

from PIL import Image

from desktop_pet.character import Character, Part


ROOT = Path(__file__).resolve().parents[1]
PRESET_DIR = ROOT / "characters" / "companion_v1" / "presets"
POSE_DIR = ROOT / "characters" / "companion_v1" / "poses"
ATOM_DIR = ROOT / "characters" / "companion_v1" / "atoms" / "front"

OUTPUT_CANVAS = (1000, 1120)
STANDARD_OFFSET_X = 180
STANDARD_OFFSET_Y = 360
HEAD_PIVOT = (STANDARD_OFFSET_X + 320, STANDARD_OFFSET_Y + 402)

EXPRESSION_PRESETS = {
    "neutral": PRESET_DIR / "neutral.json",
    "happy_open": PRESET_DIR / "happy_open.json",
    "wow": PRESET_DIR / "wow.json",
    "happy_closed": PRESET_DIR / "happy_closed_eyes.json",
    "smile_closed": PRESET_DIR / "smile_closed_eyes.json",
    "sleeping_closed": PRESET_DIR / "sleeping_closed_eyes.json",
    "funny_squished": PRESET_DIR / "funny_squished.json",
    "angry_squeezed": PRESET_DIR / "angry_squeezed_wow.json",
}


@dataclass(frozen=True)
class FrontAtom:
    """One independently selectable front-facing visual state."""

    atom_id: str
    label: str
    expression: str = "neutral"
    eye_state: str = "preset"
    ear_state: str = "down"
    track_pupils: bool = False
    track_head: bool = False
    tilt_degrees: float = 0.0


def load_front_atoms(atom_dir: Path = ATOM_DIR) -> tuple[FrontAtom, ...]:
    """Load the ordered front-expression registry from character-pack JSON."""
    index = json.loads((atom_dir / "index.json").read_text(encoding="utf-8"))
    atoms: list[FrontAtom] = []
    seen_ids: set[str] = set()
    for position, filename in enumerate(index["atoms"], start=1):
        descriptor = json.loads(
            (atom_dir / filename).read_text(encoding="utf-8")
        )
        stable_id = descriptor["id"]
        if stable_id in seen_ids:
            raise ValueError(f"Duplicate front atom id: {stable_id}")
        seen_ids.add(stable_id)
        render = descriptor["render"]
        atoms.append(
            FrontAtom(
                atom_id=f"F{position:02d}",
                label=descriptor["label"]["zh_TW"],
                expression=(
                    descriptor["expression"]
                    if "preset" in render
                    else "neutral"
                ),
                eye_state=render.get("eye_state", "preset"),
            )
        )
    return tuple(atoms)


FRONT_ATOMS = load_front_atoms()

CONTROL_DEMOS = (
    FrontAtom("CTRL", "耳朵放鬆下垂"),
    FrontAtom("CTRL", "耳朵舉起（鎖定耳根）", ear_state="up"),
    FrontAtom("CTRL", "耳朵水平張開", ear_state="horizontal"),
    FrontAtom("CTRL", "pupils follow cursor", track_pupils=True),
    FrontAtom(
        "CTRL",
        "head follows cursor",
        track_pupils=True,
        track_head=True,
    ),
    FrontAtom("CTRL", "neutral + head tilt left", tilt_degrees=-6.0),
    FrontAtom(
        "CTRL",
        "happy + head tilt right",
        expression="happy_open",
        tilt_degrees=6.0,
    ),
)


def clamp(value: float, minimum: float, maximum: float) -> float:
    """Clamp a numeric value to an inclusive range."""
    return max(minimum, min(maximum, value))


def cursor_vector(
    cursor_x: float,
    cursor_y: float,
    center_x: float,
    center_y: float,
    *,
    radius: float = 420.0,
) -> tuple[float, float]:
    """Return a normalized cursor direction suitable for face tracking."""
    return (
        clamp((cursor_x - center_x) / radius, -1.0, 1.0),
        clamp((cursor_y - center_y) / radius, -1.0, 1.0),
    )


def _load_layer(parts_dir: Path, part: Part) -> Image.Image:
    with Image.open(parts_dir / part.file) as source:
        layer = source.convert("RGBA")
    ratio = part.width / layer.width
    layer = layer.resize(
        (part.width, max(1, round(layer.height * ratio))),
        Image.Resampling.LANCZOS,
    )
    if part.mirror:
        layer = layer.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if part.opacity < 1.0:
        alpha = layer.getchannel("A").point(
            lambda value: round(value * part.opacity)
        )
        layer.putalpha(alpha)
    return layer


def _composite_part(
    canvas: Image.Image,
    parts_dir: Path,
    part: Part,
    *,
    offset_x: int = STANDARD_OFFSET_X,
) -> None:
    layer = _load_layer(parts_dir, part)
    x = part.x + offset_x
    y = part.y + STANDARD_OFFSET_Y
    if part.rotation_degrees:
        original_size = layer.size
        layer = layer.rotate(
            part.rotation_degrees,
            resample=Image.Resampling.BICUBIC,
            expand=True,
        )
        x -= round((layer.width - original_size[0]) / 2)
        y -= round((layer.height - original_size[1]) / 2)
    canvas.alpha_composite(layer, (x, y))


def _eye_override(parts: list[Part], eye_state: str) -> list[Part]:
    if eye_state == "preset":
        return parts
    if eye_state in {"wink_left", "wink_right"}:
        closed_side = "left" if eye_state == "wink_left" else "right"
        result = [
            part
            for part in parts
            if part.name not in {
                f"eye_{closed_side}",
                f"pupil_{closed_side}",
            }
        ]
        result.append(
            Part(
                f"eye_{closed_side}",
                "eye_closed_left.png",
                165 if closed_side == "left" else 365,
                338,
                110,
                40,
                mirror=closed_side == "right",
            )
        )
        return result
    result = [
        part
        for part in parts
        if part.name not in {"eye_left", "eye_right", "pupil_left", "pupil_right"}
    ]
    definitions = {
        "closed": ("eye_closed_left.png", 165, 338, 110),
        "half": ("eye_half_left.png", 165, 326, 110),
        "wide": ("eye_wide_left.png", 155, 300, 130),
    }
    if eye_state not in definitions:
        raise ValueError(f"Unknown eye state: {eye_state}")
    filename, left_x, y, width = definitions[eye_state]
    right_x = 640 - left_x - width
    result.extend(
        (
            Part("eye_left", filename, left_x, y, width, 40),
            Part("eye_right", filename, right_x, y, width, 40, mirror=True),
        )
    )
    if eye_state in {"half", "wide"}:
        pupil_y = 342 if eye_state == "half" else 337
        result.extend(
            (
                Part("pupil_left", "pupil_left.png", 204, pupil_y, 62, 50),
                Part(
                    "pupil_right",
                    "pupil_left.png",
                    374,
                    pupil_y,
                    62,
                    50,
                    mirror=True,
                ),
            )
        )
    return result


def _ear_override(parts: list[Part], ear_state: str) -> list[Part]:
    if ear_state == "down":
        return parts
    result = [
        part for part in parts if part.name not in {"ear_left", "ear_right"}
    ]
    if ear_state == "up":
        # The upright source's visible root is near its bottom, unlike the
        # drooping source whose root is near the top-right. These coordinates
        # align the actual scaled upright roots to the locked front anchors
        # (206, 204) and (434, 204), before the shared safety-canvas offset.
        result.extend(
            (
                Part("ear_left", "ear_upright_left.png", 91, -344, 230, 20),
                Part(
                    "ear_right",
                    "ear_upright_left.png",
                    319,
                    -344,
                    230,
                    20,
                    mirror=True,
                ),
            )
        )
    elif ear_state == "horizontal":
        result.append(
            Part(
                "horizontal_ears",
                "animations/platform_climb/front_reference_horizontal_ears_v1.png",
                -500,
                0,
                1640,
                20,
            )
        )
    else:
        raise ValueError(f"Unknown ear state: {ear_state}")
    return result


def _move_pupils(
    parts: list[Part],
    gaze: tuple[float, float],
) -> list[Part]:
    dx = round(clamp(gaze[0], -1.0, 1.0) * 10)
    dy = round(clamp(gaze[1], -1.0, 1.0) * 7)
    return [
        replace(part, x=part.x + dx, y=part.y + dy)
        if part.name in {"pupil_left", "pupil_right"}
        else part
        for part in parts
    ]


class FrontAtomicRenderer:
    """Compose approved front atoms with safe gaze and head transforms."""

    def render(
        self,
        atom: FrontAtom,
        *,
        gaze: tuple[float, float] = (0.0, 0.0),
    ) -> Image.Image:
        """Render an atom to one shared canvas without changing body scale."""
        character = Character.load(EXPRESSION_PRESETS[atom.expression])
        if atom.expression == "funny_squished":
            rendered = character.render()
            canvas = Image.new("RGBA", OUTPUT_CANVAS, (0, 0, 0, 0))
            canvas.alpha_composite(
                rendered,
                (
                    (OUTPUT_CANVAS[0] - rendered.width) // 2,
                    OUTPUT_CANVAS[1] - rendered.height,
                ),
            )
            return canvas

        parts = _eye_override(list(character.parts), atom.eye_state)
        parts = _ear_override(parts, atom.ear_state)
        if atom.track_pupils:
            parts = _move_pupils(parts, gaze)

        body = Image.new("RGBA", OUTPUT_CANVAS, (0, 0, 0, 0))
        head_group = Image.new("RGBA", OUTPUT_CANVAS, (0, 0, 0, 0))
        for part in sorted(parts, key=lambda item: item.z):
            target = body if part.name == "body" else head_group
            _composite_part(target, character.parts_dir, part)

        head_dx = round(gaze[0] * 9) if atom.track_head else 0
        head_dy = round(gaze[1] * 6) if atom.track_head else 0
        tracking_tilt = gaze[0] * 3.0 if atom.track_head else 0.0
        angle = atom.tilt_degrees + tracking_tilt
        if angle:
            head_group = head_group.rotate(
                angle,
                resample=Image.Resampling.BICUBIC,
                center=HEAD_PIVOT,
            )
        if head_dx or head_dy:
            shifted = Image.new("RGBA", OUTPUT_CANVAS, (0, 0, 0, 0))
            shifted.alpha_composite(head_group, (head_dx, head_dy))
            head_group = shifted
        body.alpha_composite(head_group)
        return body
