from __future__ import annotations

from desktop_pet.ear_grab_atomic import EAR_GRAB_ATOMS


def test_registry_contains_g01_through_g09() -> None:
    assert [atom.atom_id for atom in EAR_GRAB_ATOMS] == [
        f"G{number:02d}" for number in range(1, 10)
    ]


def test_left_and_right_anchors_are_strict_mirrors() -> None:
    assert EAR_GRAB_ATOMS[0].anchor == (427, 72)
    assert EAR_GRAB_ATOMS[3].anchor == (673, 72)
    assert EAR_GRAB_ATOMS[0].anchor[0] + EAR_GRAB_ATOMS[3].anchor[0] == 1100


def test_swing_atoms_use_pendulum_mode() -> None:
    assert EAR_GRAB_ATOMS[1].mode == "pendulum"
    assert EAR_GRAB_ATOMS[4].mode == "pendulum"


def test_release_atoms_handoff_to_front_fall() -> None:
    assert EAR_GRAB_ATOMS[2].next_state == "D01"
    assert EAR_GRAB_ATOMS[5].next_state == "D01"


def test_neutral_expression_can_mirror_for_right_ear() -> None:
    neutral = EAR_GRAB_ATOMS[8]
    assert neutral.side == "either"
    assert neutral.mirror_for_right is True
