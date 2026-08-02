"""Remove only border-connected chroma pixels from generated sprite artwork."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


def remove_connected_chroma(
    input_path: Path,
    output_path: Path,
    *,
    background_distance: float = 135.0,
    feather_distance: float = 105.0,
) -> None:
    """Preserve interior pink details while removing connected magenta."""
    with Image.open(input_path) as source:
        image = np.asarray(source.convert("RGBA")).copy()

    rgb = image[..., :3].astype(np.float32)
    border = np.concatenate((rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]), axis=0)
    key = np.median(border, axis=0)
    distance = np.linalg.norm(rgb - key, axis=2)

    candidate = distance <= background_distance
    seed = np.zeros(candidate.shape, dtype=bool)
    seed[0, :] = candidate[0, :]
    seed[-1, :] = candidate[-1, :]
    seed[:, 0] = candidate[:, 0]
    seed[:, -1] = candidate[:, -1]
    exterior = ndimage.binary_propagation(seed, mask=candidate)

    alpha = np.full(candidate.shape, 255, dtype=np.uint8)
    alpha[exterior] = 0

    edge_zone = ndimage.binary_dilation(exterior, iterations=2) & ~exterior
    edge_alpha = np.clip(
        (distance - 8.0) / max(1.0, feather_distance - 8.0) * 255.0,
        0,
        255,
    ).astype(np.uint8)
    alpha[edge_zone] = np.minimum(alpha[edge_zone], edge_alpha[edge_zone])

    image[..., 3] = alpha
    output_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(image, "RGBA").save(output_path)
    print(f"Wrote {output_path}; key={tuple(round(value) for value in key)}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--background-distance", type=float, default=135.0)
    parser.add_argument("--feather-distance", type=float, default=105.0)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    remove_connected_chroma(
        args.input,
        args.output,
        background_distance=args.background_distance,
        feather_distance=args.feather_distance,
    )


if __name__ == "__main__":
    main()
