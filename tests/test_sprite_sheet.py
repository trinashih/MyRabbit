import json
from pathlib import Path

from PIL import Image

from tools.sprite_sheet import export_sprite_sheet


def test_exports_sheet_and_metadata(tmp_path: Path) -> None:
    source = tmp_path / "input"
    source.mkdir()
    Image.new("RGBA", (2, 3), (255, 0, 0, 255)).save(source / "a.png")
    Image.new("RGBA", (4, 1), (0, 255, 0, 255)).save(source / "b.png")

    sheet_path, json_path = export_sprite_sheet(source, tmp_path / "sheet.png", columns=2)

    assert sheet_path.exists()
    data = json.loads(json_path.read_text(encoding="utf-8"))
    assert [entry["filename"] for entry in data] == ["a.png", "b.png"]
    assert set(data[0]) == {"filename", "x", "y", "width", "height"}


def test_does_not_pack_previous_output_into_itself(tmp_path: Path) -> None:
    Image.new("RGBA", (2, 2), (255, 0, 0, 255)).save(tmp_path / "asset.png")
    output = tmp_path / "sprite_sheet.png"

    export_sprite_sheet(tmp_path, output)
    export_sprite_sheet(tmp_path, output)

    data = json.loads((tmp_path / "sprites.json").read_text(encoding="utf-8"))
    assert [entry["filename"] for entry in data] == ["asset.png"]
