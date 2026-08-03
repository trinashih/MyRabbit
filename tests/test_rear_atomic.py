from pathlib import Path

import pytest

from desktop_pet.rear_atomic import REAR_ATOMS, RearAtomicRenderer, load_rear_atoms


def test_rear_registry_order_and_count() -> None:
    assert len(REAR_ATOMS) == 5
    assert [atom.atom_id for atom in REAR_ATOMS] == [
        "R01",
        "R02",
        "R03",
        "R04",
        "R05",
    ]
    assert len({atom.stable_id for atom in REAR_ATOMS}) == 5


def test_turn_sequences_are_reverses() -> None:
    assert REAR_ATOMS[3].pose_paths == tuple(reversed(REAR_ATOMS[4].pose_paths))


@pytest.mark.parametrize("atom", REAR_ATOMS)
def test_all_rear_atom_frames_render(atom) -> None:
    renderer = RearAtomicRenderer()
    for frame_index in range(len(atom.pose_paths)):
        image = renderer.render(atom, frame_index)
        assert image.mode == "RGBA"
        assert image.size == (800, 900)
        assert image.getbbox() is not None


def test_missing_rear_pose_is_rejected(tmp_path: Path) -> None:
    (tmp_path / "index.json").write_text('{"atoms":["bad.json"]}', encoding="utf-8")
    (tmp_path / "bad.json").write_text(
        '{"id":"bad","type":"pose","view":"rear",'
        '"label":{"zh_TW":"bad"},"render":{"poses":["none.json"],"frame_ms":1}}',
        encoding="utf-8",
    )
    with pytest.raises(FileNotFoundError):
        load_rear_atoms(tmp_path)
