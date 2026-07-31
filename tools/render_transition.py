"""Render a simple crossfade transition between two character definitions."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image

from desktop_pet.character import Character


def render_transition(manifest_path: Path, output_path: Path) -> None:
    """Render an animated GIF described by a transition manifest."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    frame_count = int(manifest["frames"])
    duration_ms = int(manifest["duration_ms"])

    start = Character.load((manifest_path.parent / manifest["from"]).resolve()).render()
    end = Character.load((manifest_path.parent / manifest["to"]).resolve()).render()
    expected_canvas = tuple(manifest["constraints"]["canvas"])
    if start.size != expected_canvas or end.size != expected_canvas:
        raise ValueError("Transition endpoints must use the declared common canvas")

    frames = [
        Image.blend(start, end, index / (frame_count - 1))
        for index in range(frame_count)
    ]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        output_path,
        save_all=True,
        append_images=frames[1:] + list(reversed(frames[1:-1])),
        duration=duration_ms,
        loop=0,
        disposal=2,
    )


def main() -> None:
    """Parse command-line arguments and render the transition."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render_transition(args.manifest, args.output)


if __name__ == "__main__":
    main()
