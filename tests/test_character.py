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


def test_happy_open_mouth_preset_renders() -> None:
    character = Character.load(
        PROJECT_ROOT
        / "characters"
        / "companion_v1"
        / "presets"
        / "happy_open.json"
    )
    mouth = next(part for part in character.parts if part.name == "mouth")
    assert mouth.file == "expressions/mouth_happy_open.png"
    assert character.render().size == (640, 760)


def test_happy_closed_eyes_preset_hides_pupils() -> None:
    character = Character.load(
        PROJECT_ROOT
        / "characters"
        / "companion_v1"
        / "presets"
        / "happy_closed_eyes.json"
    )
    part_names = {part.name for part in character.parts}
    assert "pupil_left" not in part_names
    assert "pupil_right" not in part_names


def test_lie_sleepy_side_uses_sleepy_closed_eyes() -> None:
    character = Character.load(
        PROJECT_ROOT
        / "characters"
        / "companion_v1"
        / "poses"
        / "lie_sleepy_side.json"
    )
    parts = {part.name: part for part in character.parts}

    assert parts["eye_left"].file == "expressions/eye_closed_sleepy_left.png"
    assert parts["eye_right"].file == "expressions/eye_closed_sleepy_left.png"
    assert parts["eye_right"].mirror is True
    assert "pupil_left" not in parts
    assert "pupil_right" not in parts
    assert character.render().size == (1050, 650)


def test_lie_sleeping_side_uses_bowl_closed_eyes() -> None:
    character = Character.load(
        PROJECT_ROOT
        / "characters"
        / "companion_v1"
        / "poses"
        / "lie_sleeping_side.json"
    )
    parts = {part.name: part for part in character.parts}

    assert parts["eye_left"].file == "expressions/eye_closed_sleeping_bowl_left.png"
    assert parts["eye_right"].file == "expressions/eye_closed_sleeping_bowl_left.png"
    assert parts["eye_right"].mirror is True
    assert character.render().size == (1050, 650)


def test_seated_expression_row_presets_render() -> None:
    preset_names = (
        "neutral.json",
        "happy_open.json",
        "wow.json",
        "smile_closed_eyes.json",
        "sleeping_closed_eyes.json",
    )

    for preset_name in preset_names:
        character = Character.load(
            PROJECT_ROOT
            / "characters"
            / "companion_v1"
            / "presets"
            / preset_name
        )
        assert character.render().size == (640, 760)


def test_three_quarter_upright_pose_renders() -> None:
    character = Character.load(
        PROJECT_ROOT
        / "characters"
        / "companion_v1"
        / "poses"
        / "three_quarter_upright_v1.json"
    )
    parts = {part.name: part for part in character.parts}

    assert parts["body"].file == "body_three_quarter_left_v3.png"
    assert parts["ear_left"].file == "ear_upright_left.png"
    assert parts["ear_right"].mirror is True
    assert character.render().size == (800, 900)


def test_transition_endpoints_share_head_height_and_canvas() -> None:
    standard = Character.load(
        PROJECT_ROOT
        / "characters"
        / "companion_v1"
        / "transitions"
        / "standard_aligned.json"
    )
    side = Character.load(
        PROJECT_ROOT
        / "characters"
        / "companion_v1"
        / "poses"
        / "three_quarter_upright_v1.json"
    )
    standard_head = next(part for part in standard.parts if part.name == "head")
    side_head = next(part for part in side.parts if part.name == "head")

    assert standard.canvas == side.canvas == (800, 900)
    assert (standard_head.x, standard_head.y, standard_head.width) == (
        side_head.x,
        side_head.y,
        side_head.width,
    )


def test_three_quarter_expression_variants_render() -> None:
    pose_names = (
        "three_quarter_upright_v1.json",
        "three_quarter_upright_happy.json",
        "three_quarter_upright_wow.json",
        "three_quarter_upright_concerned.json",
        "three_quarter_upright_wink.json",
    )

    for pose_name in pose_names:
        character = Character.load(
            PROJECT_ROOT
            / "characters"
            / "companion_v1"
            / "poses"
            / pose_name
        )
        assert character.render().size == (800, 900)


def test_rear_pose_variants_share_standard_canvas() -> None:
    pose_names = (
        "rear_straight_v1.json",
        "rear_three_quarter_v1.json",
        "rear_three_quarter_mirrored_v1.json",
    )

    for pose_name in pose_names:
        character = Character.load(
            PROJECT_ROOT
            / "characters"
            / "companion_v1"
            / "poses"
            / pose_name
        )
        assert character.render().size == (800, 900)
