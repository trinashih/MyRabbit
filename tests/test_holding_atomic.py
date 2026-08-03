from __future__ import annotations

from desktop_pet.holding_atomic import HOLDING_ATOMS, HoldingAtomicRenderer


def test_registry_contains_h01_through_h07() -> None:
    assert [atom.atom_id for atom in HOLDING_ATOMS] == [
        f"H{number:02d}" for number in range(1, 8)
    ]


def test_prop_ids_are_unique_except_empty_hands() -> None:
    props = [atom.prop for atom in HOLDING_ATOMS]
    assert props[0] is None
    assert len(set(props[1:])) == 6


def test_special_hand_policies_are_preserved() -> None:
    assert HOLDING_ATOMS[3].hand_policy == "palm_only"
    assert HOLDING_ATOMS[6].hand_policy == "carrot_offsets"


def test_all_holding_atoms_render_on_native_canvas() -> None:
    renderer = HoldingAtomicRenderer()
    for atom in HOLDING_ATOMS:
        image = renderer.render(atom)
        assert image.mode == "RGBA"
        assert image.size == (800, 900)
        assert image.getbbox() is not None
