from __future__ import annotations

from desktop_pet.resting_atomic import RESTING_ATOMS, RestingAtomicRenderer


def test_resting_registry_contains_only_approved_ready_atoms() -> None:
    assert [atom.atom_id for atom in RESTING_ATOMS] == [
        "L07",
        "L08",
        "L09",
    ]


def test_resting_atoms_render_on_transparent_canvases() -> None:
    renderer = RestingAtomicRenderer()
    for atom in RESTING_ATOMS:
        image = renderer.render(atom)
        assert image.mode == "RGBA"
        assert image.getbbox() is not None
