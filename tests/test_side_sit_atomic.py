from PIL import Image, ImageChops

from desktop_pet.side_sit_atomic import (
    ATOM_DIR,
    SIDE_SIT_ATOMS,
    SideSitAtomicRenderer,
    load_side_sit_atoms,
)


def test_side_sit_registry_has_four_expressions() -> None:
    assert [atom.atom_id for atom in SIDE_SIT_ATOMS] == [
        "S01",
        "S02",
        "S03",
        "S04",
    ]
    assert load_side_sit_atoms(ATOM_DIR) == SIDE_SIT_ATOMS


def test_side_sit_atoms_share_canvas() -> None:
    renderer = SideSitAtomicRenderer()
    for atom in SIDE_SIT_ATOMS:
        assert renderer.render(atom, facing="left").size == (800, 900)


def test_side_sit_atoms_share_approved_body_and_head_scale() -> None:
    from desktop_pet.character import Character

    geometries = []
    for atom in SIDE_SIT_ATOMS:
        character = Character.load(atom.pose_path)
        parts = {part.name: part for part in character.parts}
        geometries.append(
            (
                parts["body"].file,
                parts["body"].x,
                parts["body"].y,
                parts["body"].width,
                parts["head"].x,
                parts["head"].width,
            )
        )
    assert len(set(geometries)) == 1


def test_right_facing_is_exact_full_canvas_mirror() -> None:
    renderer = SideSitAtomicRenderer()
    atom = SIDE_SIT_ATOMS[0]
    left = renderer.render(atom, facing="left")
    right = renderer.render(atom, facing="right")
    expected = left.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    assert ImageChops.difference(right, expected).getbbox() is None
