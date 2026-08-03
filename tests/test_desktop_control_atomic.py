from __future__ import annotations

import random

from desktop_pet.desktop_control_atomic import (
    COMPATIBLE_SIDE_EXPRESSIONS,
    DESKTOP_CONTROL_ATOMS,
    Rect,
    SupportEvent,
    align_to_ground,
    align_to_platform,
    can_interrupt,
    choose_destination,
    choose_idle_atom,
    clamp_top_left,
    monitor_for_point,
    support_event,
)


def test_registry_contains_c01_through_c10() -> None:
    assert [atom.atom_id for atom in DESKTOP_CONTROL_ATOMS] == [
        f"C{number:02d}" for number in range(1, 11)
    ]


def test_controls_accept_all_four_approved_side_heads() -> None:
    assert COMPATIBLE_SIDE_EXPRESSIONS == (
        "neutral",
        "happy_closed",
        "happy_open",
        "wow",
    )


def test_clamp_keeps_complete_sprite_in_monitor() -> None:
    monitor = Rect(-1920, 0, 1920, 1080)
    assert clamp_top_left((-2500, 1000), (400, 500), monitor) == (-1920, 580)


def test_ground_and_platform_alignment() -> None:
    monitor = Rect(0, 0, 1920, 1040)
    assert align_to_ground(1800, (400, 500), monitor) == (1520, 540)
    platform = Rect(300, 600, 700, 40)
    assert align_to_platform(900, (300, 400), platform) == (700, 200)


def test_monitor_selection_handles_negative_multi_monitor_coordinates() -> None:
    monitors = (Rect(-1920, 0, 1920, 1080), Rect(0, 0, 2560, 1440))
    assert monitor_for_point((-100, 200), monitors) == monitors[0]
    assert monitor_for_point((100, 200), monitors) == monitors[1]


def test_destination_is_reachable_and_grounded() -> None:
    monitors = (Rect(-1600, 100, 1600, 900), Rect(0, 0, 1920, 1080))
    destination = choose_destination(monitors, (300, 400), random.Random(7))
    monitor = monitor_for_point(
        (destination[0] + 150, destination[1] + 200),
        monitors,
    )
    assert destination[1] + 400 == monitor.bottom
    assert monitor.x <= destination[0] <= monitor.right - 300


def test_support_move_and_loss_events() -> None:
    old = Rect(100, 400, 800, 40)
    moved = Rect(120, 420, 800, 40)
    assert support_event(old, old) is SupportEvent.STABLE
    assert support_event(old, moved) is SupportEvent.MOVED
    assert support_event(old, None) is SupportEvent.LOST


def test_idle_scheduler_avoids_immediate_repeat() -> None:
    assert (
        choose_idle_atom(("F01", "F02"), random.Random(4), current="F01")
        == "F02"
    )


def test_interrupt_requires_priority_and_safe_boundary() -> None:
    assert can_interrupt(10, 100, True)
    assert not can_interrupt(100, 10, True)
    assert not can_interrupt(10, 100, False)
