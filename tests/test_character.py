from pathlib import Path

from desktop_pet.character import Character


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_character_renders_transparent_composite() -> None:
    character = Character.load(
        PROJECT_ROOT / "characters" / "companion_v1" / "character.json"
    )
    image = character.render()
    assert image.mode == "RGBA"
    assert image.size == (640, 760)
    assert image.getchannel("A").getbbox() is not None
    assert image.getpixel((0, 0))[3] == 0


def test_character_blush_uses_partial_opacity() -> None:
    character = Character.load(
        PROJECT_ROOT / "characters" / "companion_v1" / "character.json"
    )
    blush = next(part for part in character.parts if part.name == "blush_left")
    assert blush.opacity == 0.45


def test_funny_first_assembly_is_preserved() -> None:
    character = Character.load(
        PROJECT_ROOT
        / "characters"
        / "companion_v1"
        / "presets"
        / "funny_squished.json"
    )
    assert character.name == "Mint Companion — Squished Surprise"
    assert character.render().size == (640, 720)


def test_side_lying_pose_renders() -> None:
    character = Character.load(
        PROJECT_ROOT
        / "characters"
        / "companion_v1"
        / "poses"
        / "lie_awake_side.json"
    )
    assert character.name == "Mint Companion — Side Lie Awake"
    assert character.render().size == (1050, 650)
