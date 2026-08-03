from __future__ import annotations

from desktop_pet.rear_vertical_atomic import (
    REAR_VERTICAL_ATOMS,
    load_cropped_frame,
)


def test_registry_contains_v01_through_v04() -> None:
    assert [atom.atom_id for atom in REAR_VERTICAL_ATOMS] == [
        "V01",
        "V02",
        "V03",
        "V04",
    ]


def test_complete_jump_uses_five_frames_and_approved_recovery() -> None:
    complete = REAR_VERTICAL_ATOMS[3]
    assert len(complete.frames) == 6
    assert complete.frames[2].path.name == "frame_03_vertical_airborne_v2_connected.png"
    assert complete.frames[-1].path.name == "rear_straight_v1.png"


def test_airborne_atom_uses_takeoff_size_art_and_vertical_lift() -> None:
    airborne = REAR_VERTICAL_ATOMS[1].frames[0]
    assert airborne.width == 423
    assert airborne.lift == 165


def test_complete_jump_has_no_horizontal_trajectory_metadata() -> None:
    complete = REAR_VERTICAL_ATOMS[3]
    assert all(not hasattr(frame, "offset_x") for frame in complete.frames)


def test_all_rear_frames_have_visible_rgba_pixels() -> None:
    for atom in REAR_VERTICAL_ATOMS:
        for frame in atom.frames:
            image = load_cropped_frame(frame)
            assert image.mode == "RGBA"
            assert image.getbbox() is not None
