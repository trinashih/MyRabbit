from __future__ import annotations

from desktop_pet.side_jump_atomic import (
    SIDE_JUMP_ATOMS,
    SIDE_JUMP_EXPRESSIONS,
    SideJumpAtomicRenderer,
)


def test_registry_contains_j01_through_j08() -> None:
    assert [atom.atom_id for atom in SIDE_JUMP_ATOMS] == [
        f"J{number:02d}" for number in range(1, 9)
    ]


def test_every_jump_reuses_same_seven_pose_sequence() -> None:
    expected = SIDE_JUMP_ATOMS[0].pose_paths
    assert len(expected) == 7
    for atom in SIDE_JUMP_ATOMS:
        assert atom.pose_paths == expected


def test_direction_pairs_are_mirrored_trajectories() -> None:
    for left_index, right_index in ((0, 1), (2, 3), (4, 5), (6, 7)):
        left = SIDE_JUMP_ATOMS[left_index]
        right = SIDE_JUMP_ATOMS[right_index]
        assert left.mirror is False
        assert right.mirror is True
        assert left.offset_x == tuple(-value for value in right.offset_x)
        assert left.offset_y == right.offset_y


def test_platform_atoms_change_support_level() -> None:
    assert SIDE_JUMP_ATOMS[4].start_level == "ground"
    assert SIDE_JUMP_ATOMS[4].end_level == "platform"
    assert SIDE_JUMP_ATOMS[6].start_level == "platform"
    assert SIDE_JUMP_ATOMS[6].end_level == "ground"


def test_all_jump_frames_render_on_unified_canvas() -> None:
    renderer = SideJumpAtomicRenderer()
    for atom in SIDE_JUMP_ATOMS:
        for frame_index in range(len(atom.pose_paths)):
            image = renderer.render(atom, frame_index)
            assert image.mode == "RGBA"
            assert image.size == (900, 900)
            assert image.getbbox() is not None


def test_four_existing_side_heads_are_jump_modifiers() -> None:
    assert tuple(SIDE_JUMP_EXPRESSIONS) == (
        "neutral",
        "happy_closed",
        "happy_open",
        "wow",
    )
    renderer = SideJumpAtomicRenderer()
    atom = SIDE_JUMP_ATOMS[0]
    for expression in SIDE_JUMP_EXPRESSIONS:
        image = renderer.render(atom, 2, expression=expression)
        assert image.size == (900, 900)
        assert image.getbbox() is not None
