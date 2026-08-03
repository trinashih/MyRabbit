from desktop_pet.front_atomic import (
    ATOM_DIR,
    FRONT_ATOMS,
    OUTPUT_CANVAS,
    FrontAtomicRenderer,
    cursor_vector,
    load_front_atoms,
)


def test_front_catalog_has_thirteen_visual_atoms() -> None:
    assert [atom.atom_id for atom in FRONT_ATOMS] == [
        f"F{index:02d}" for index in range(1, 14)
    ]


def test_front_catalog_is_loaded_from_json_registry() -> None:
    loaded = load_front_atoms(ATOM_DIR)
    assert loaded == FRONT_ATOMS
    assert loaded[0].label == "一般表情"
    assert loaded[-1].expression == "neutral"
    assert loaded[-1].eye_state == "wide"


def test_left_and_right_winks_are_distinct_atoms() -> None:
    eye_states = {atom.eye_state for atom in FRONT_ATOMS}
    assert {"wink_left", "wink_right"} <= eye_states


def test_all_front_atoms_render_on_shared_canvas() -> None:
    renderer = FrontAtomicRenderer()
    for atom in FRONT_ATOMS:
        image = renderer.render(atom, gaze=(0.8, -0.6))
        assert image.mode == "RGBA"
        assert image.size == OUTPUT_CANVAS
        assert image.getchannel("A").getbbox() is not None


def test_cursor_vector_is_clamped() -> None:
    assert cursor_vector(1000, -1000, 0, 0, radius=100) == (1.0, -1.0)


def test_tracking_changes_pixels_but_not_canvas() -> None:
    renderer = FrontAtomicRenderer()
    from desktop_pet.front_atomic import CONTROL_DEMOS

    atom = CONTROL_DEMOS[4]
    centered = renderer.render(atom)
    tracked = renderer.render(atom, gaze=(1.0, 0.5))
    assert centered.size == tracked.size == OUTPUT_CANVAS
    assert centered.tobytes() != tracked.tobytes()
