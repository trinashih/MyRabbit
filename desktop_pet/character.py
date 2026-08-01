"""Character-pack loading and Pillow-based composition."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image


@dataclass(frozen=True)
class Part:
    """One positioned layer in a character composition."""

    name: str
    file: str
    x: int
    y: int
    width: int
    z: int
    mirror: bool = False
    opacity: float = 1.0
    rotation_degrees: float = 0.0


@dataclass(frozen=True)
class Character:
    """A character-pack definition loaded from JSON."""

    name: str
    canvas: tuple[int, int]
    parts_dir: Path
    parts: tuple[Part, ...]

    @classmethod
    def load(cls, config_path: Path) -> "Character":
        """Load and validate a character definition."""
        data: dict[str, Any] = json.loads(config_path.read_text(encoding="utf-8"))
        canvas = tuple(data["canvas"])
        if len(canvas) != 2 or min(canvas) <= 0:
            raise ValueError("canvas must contain two positive dimensions")

        parts = tuple(Part(**part) for part in data["parts"])
        return cls(
            name=data["name"],
            canvas=(int(canvas[0]), int(canvas[1])),
            parts_dir=(config_path.parent / data["parts_dir"]).resolve(),
            parts=parts,
        )

    def render(self) -> Image.Image:
        """Render all configured layers into one transparent RGBA image."""
        canvas = Image.new("RGBA", self.canvas, (0, 0, 0, 0))
        for part in sorted(self.parts, key=lambda item: item.z):
            path = self.parts_dir / part.file
            if not path.is_file():
                raise FileNotFoundError(f"Missing character part: {path}")
            with Image.open(path) as source:
                layer = source.convert("RGBA")
                if not 0.0 <= part.opacity <= 1.0:
                    raise ValueError(f"opacity for {part.name} must be between 0 and 1")
                ratio = part.width / layer.width
                height = max(1, round(layer.height * ratio))
                layer = layer.resize((part.width, height), Image.Resampling.LANCZOS)
                if part.mirror:
                    layer = layer.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                if part.opacity < 1.0:
                    alpha = layer.getchannel("A").point(
                        lambda value: round(value * part.opacity)
                    )
                    layer.putalpha(alpha)
                x = part.x
                y = part.y
                if part.rotation_degrees:
                    unrotated_width, unrotated_height = layer.size
                    layer = layer.rotate(
                        part.rotation_degrees,
                        resample=Image.Resampling.BICUBIC,
                        expand=True,
                    )
                    x -= round((layer.width - unrotated_width) / 2)
                    y -= round((layer.height - unrotated_height) / 2)
                canvas.alpha_composite(layer, (x, y))
        return canvas
