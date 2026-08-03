from __future__ import annotations

from desktop_pet.platform_atomic import PLATFORM_ATOMS, render_without_preview_guide


def test_registry_contains_unique_platform_visual_atoms() -> None:
    assert [atom.atom_id for atom in PLATFORM_ATOMS] == [
        *(f"P{number:02d}" for number in range(1, 12)),
        "P17",
    ]


def test_reverse_climb_reverses_the_five_reveal_poses() -> None:
    forward = tuple(atom.pose_paths[0] for atom in PLATFORM_ATOMS[:5])
    assert PLATFORM_ATOMS[5].pose_paths == tuple(reversed(forward))


def test_peek_holds_reuse_approved_reveal_poses() -> None:
    for reveal_index, hold_index in zip(range(4), range(6, 10)):
        assert PLATFORM_ATOMS[hold_index].pose_paths == PLATFORM_ATOMS[reveal_index].pose_paths
        assert PLATFORM_ATOMS[hold_index].hold is True


def test_support_loss_hands_off_to_front_fall() -> None:
    support_loss = PLATFORM_ATOMS[-1]
    assert support_loss.event == "support_lost"
    assert support_loss.next_state == "D01"


def test_all_platform_poses_render_without_baked_ledge() -> None:
    for atom in PLATFORM_ATOMS:
        for pose_path in atom.pose_paths:
            image = render_without_preview_guide(pose_path)
            assert image.mode == "RGBA"
            assert image.getbbox() is not None
