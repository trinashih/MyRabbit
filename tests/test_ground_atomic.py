from __future__ import annotations

import json

from desktop_pet.ground_atomic import (
    GROUND_ATOMS,
    GROUND_EXPRESSIONS,
    GroundAtomicRenderer,
)


def test_ground_registry_contains_m01_through_m12() -> None:
    assert [atom.atom_id for atom in GROUND_ATOMS] == [
        f"M{number:02d}" for number in range(1, 13)
    ]


def test_all_ground_poses_lock_ground_y_830() -> None:
    for atom in GROUND_ATOMS:
        for pose_path in atom.pose_paths:
            pose = json.loads(pose_path.read_text(encoding="utf-8"))
            assert pose["anchors"]["ground_y"] == 830


def test_mirrored_pairs_use_opposite_motion() -> None:
    pairs = ((0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11))
    for left_index, right_index in pairs:
        left = GROUND_ATOMS[left_index]
        right = GROUND_ATOMS[right_index]
        assert left.pose_paths == right.pose_paths
        assert left.delta_x == tuple(-value for value in right.delta_x)


def test_ground_atoms_render_on_unified_canvas() -> None:
    renderer = GroundAtomicRenderer()
    for atom in GROUND_ATOMS:
        image = renderer.render(atom, 0)
        assert image.mode == "RGBA"
        assert image.size == (900, 900)
        assert image.getbbox() is not None


def test_four_side_heads_are_reusable_modifiers() -> None:
    assert tuple(GROUND_EXPRESSIONS) == (
        "neutral",
        "happy_closed",
        "happy_open",
        "wow",
    )
    renderer = GroundAtomicRenderer()
    atom = GROUND_ATOMS[2]
    for expression in GROUND_EXPRESSIONS:
        image = renderer.render(atom, 0, expression=expression)
        assert image.size == (900, 900)
        assert image.getbbox() is not None
