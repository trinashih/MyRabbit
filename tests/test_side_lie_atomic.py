from __future__ import annotations

import json

from desktop_pet.side_lie_atomic import SIDE_LIE_ATOMS, SideLieAtomicRenderer


APPROVED_BODY = "side_full/body_side_lie_compact_chubby_v8_warm_deep.png"
FORBIDDEN_BODY = "lie_side/body_lie_side.png"
REQUIRED_OVERLAY = "side_heads/neck_fur_overlay_warm_v1.png"


def test_side_lie_registry_has_four_matched_expressions() -> None:
    assert [atom.expression for atom in SIDE_LIE_ATOMS] == [
        "neutral",
        "happy_closed",
        "happy_open",
        "wow",
    ]


def test_side_lie_poses_share_body_registration_and_neck_overlay() -> None:
    for atom in SIDE_LIE_ATOMS:
        pose = json.loads(atom.pose_path.read_text(encoding="utf-8"))
        parts = {part["name"]: part for part in pose["parts"]}
        assert parts["body"]["file"] == APPROVED_BODY
        assert parts["body"]["file"] != FORBIDDEN_BODY
        assert parts["body"]["x"] == 175
        assert parts["body"]["y"] == 539
        assert parts["body"]["width"] == 650
        assert parts["neck_fur_overlay"]["file"] == REQUIRED_OVERLAY
        assert pose["anchors"]["ground_y"] == 830


def test_side_lie_atoms_render_and_mirror() -> None:
    renderer = SideLieAtomicRenderer()
    for atom in SIDE_LIE_ATOMS:
        left = renderer.render(atom, facing="left")
        right = renderer.render(atom, facing="right")
        assert left.mode == "RGBA"
        assert left.size == right.size == (900, 900)
        assert left.getbbox() is not None
