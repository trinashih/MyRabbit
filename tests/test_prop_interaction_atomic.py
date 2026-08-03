from __future__ import annotations

from desktop_pet.prop_interaction_atomic import (
    GROUND_PROP_BOTTOM,
    PROP_FILE_BY_ID,
    PROP_HOLD_MAP,
    PROP_INTERACTION_ATOMS,
    render_key_pose_for_prop,
)


def test_registry_contains_o01_through_o12() -> None:
    assert [atom.atom_id for atom in PROP_INTERACTION_ATOMS] == [
        f"O{number:02d}" for number in range(1, 13)
    ]


def test_all_six_props_map_to_holding_atoms() -> None:
    assert set(PROP_HOLD_MAP.values()) == {
        "H02",
        "H03",
        "H04",
        "H05",
        "H06",
        "H07",
    }


def test_pickup_and_putdown_reuse_reverse_key_art() -> None:
    assert PROP_INTERACTION_ATOMS[6].pose_path == PROP_INTERACTION_ATOMS[9].pose_path
    assert PROP_INTERACTION_ATOMS[5].pose_path == PROP_INTERACTION_ATOMS[10].pose_path


def test_approach_delegates_to_ground_travel() -> None:
    assert PROP_INTERACTION_ATOMS[3].uses == ("M05", "M06")


def test_key_art_pose_files_exist() -> None:
    for atom in PROP_INTERACTION_ATOMS:
        if atom.pose_path is not None:
            assert atom.pose_path.is_file()


def test_every_prop_renders_in_all_three_generic_key_poses() -> None:
    key_atoms = (
        PROP_INTERACTION_ATOMS[0],
        PROP_INTERACTION_ATOMS[5],
        PROP_INTERACTION_ATOMS[6],
    )
    for prop_id in PROP_FILE_BY_ID:
        for atom in key_atoms:
            assert atom.pose_path is not None
            image = render_key_pose_for_prop(atom.pose_path, prop_id)
            assert image.size == (800, 900)
            assert image.getbbox() is not None


def test_ground_prop_baseline_keeps_safety_padding() -> None:
    assert GROUND_PROP_BOTTOM == 880
    assert GROUND_PROP_BOTTOM < 900
