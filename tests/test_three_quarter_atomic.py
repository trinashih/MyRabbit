from pathlib import Path

import pytest

from desktop_pet.three_quarter_atomic import (
    THREE_QUARTER_ATOMS,
    ThreeQuarterAtomicRenderer,
    load_three_quarter_atoms,
)


def test_registry_has_expected_order_and_count() -> None:
    assert len(THREE_QUARTER_ATOMS) == 12
    assert [atom.atom_id for atom in THREE_QUARTER_ATOMS] == [
        f"Q{index:02d}" for index in range(1, 13)
    ]
    assert len({atom.stable_id for atom in THREE_QUARTER_ATOMS}) == 12


def test_views_are_grouped_left_and_right() -> None:
    assert {atom.view for atom in THREE_QUARTER_ATOMS[:6]} == {
        "three_quarter_left"
    }
    assert {atom.view for atom in THREE_QUARTER_ATOMS[6:12]} == {
        "three_quarter_right"
    }


@pytest.mark.parametrize("atom", THREE_QUARTER_ATOMS)
def test_each_atom_renders_on_registered_canvas(atom) -> None:
    image = ThreeQuarterAtomicRenderer().render(atom)
    assert image.mode == "RGBA"
    assert image.size == (800, 900)
    assert image.getbbox() is not None


def test_missing_pose_is_rejected(tmp_path: Path) -> None:
    (tmp_path / "index.json").write_text(
        '{"atoms":["missing.json"]}', encoding="utf-8"
    )
    (tmp_path / "missing.json").write_text(
        '{"id":"missing","label":{"zh_TW":"missing"},'
        '"view":"three_quarter_left","expression":"neutral",'
        '"render":{"pose":"none.json"}}',
        encoding="utf-8",
    )
    with pytest.raises(FileNotFoundError):
        load_three_quarter_atoms(tmp_path)
