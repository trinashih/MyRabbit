from __future__ import annotations

from desktop_pet.front_fall_atomic import (
    FRONT_FALL_ATOMS,
    load_cropped_frame,
)


def test_registry_contains_d01_through_d06() -> None:
    assert [atom.atom_id for atom in FRONT_FALL_ATOMS] == [
        f"D{number:02d}" for number in range(1, 7)
    ]


def test_complete_atom_uses_six_approved_frames() -> None:
    complete = FRONT_FALL_ATOMS[4]
    assert [frame.path.name for frame in complete.frames] == [
        "frame_01_support_lost_v2_connected.png",
        "frame_02_headfirst_fall_v2_connected.png",
        "frame_03_preimpact_tuck_v2_connected.png",
        "frame_04_first_contact_v2_connected.png",
        "frame_05_max_squash_v2_connected.png",
        "frame_06_recovery_crown_scale_v5_connected.png",
    ]


def test_fall_progress_is_monotonic_in_complete_sequence() -> None:
    progress = [frame.fall_progress for frame in FRONT_FALL_ATOMS[4].frames]
    assert progress == sorted(progress)


def test_every_frame_has_visible_rgba_pixels() -> None:
    for atom in FRONT_FALL_ATOMS:
        for frame in atom.frames:
            image = load_cropped_frame(frame)
            assert image.mode == "RGBA"
            assert image.getbbox() is not None


def test_recovery_hands_control_back_to_front_idle() -> None:
    assert FRONT_FALL_ATOMS[5].next_state == "front.sit.neutral"
