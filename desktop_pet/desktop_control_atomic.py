"""Geometry and scheduling primitives for desktop-control atoms C01-C10."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Iterable, Sequence


ROOT = Path(__file__).resolve().parents[1]
ATOM_PATH = (
    ROOT / "characters" / "companion_v1" / "atoms" / "desktop_control" / "index.json"
)


@dataclass(frozen=True)
class DesktopControlAtom:
    """One non-visual desktop-control behavior."""

    atom_id: str
    stable_id: str
    label: str
    kind: str
    next_state: str | None = None


@dataclass(frozen=True)
class Rect:
    """Half-open desktop rectangle in global screen coordinates."""

    x: int
    y: int
    width: int
    height: int

    @property
    def right(self) -> int:
        return self.x + self.width

    @property
    def bottom(self) -> int:
        return self.y + self.height

    def contains(self, point: tuple[int, int]) -> bool:
        px, py = point
        return self.x <= px < self.right and self.y <= py < self.bottom


class SupportEvent(str, Enum):
    """Result of comparing the previous and current supporting surface."""

    STABLE = "stable"
    MOVED = "moved"
    LOST = "lost"


def load_desktop_control_atoms(
    path: Path = ATOM_PATH,
) -> tuple[DesktopControlAtom, ...]:
    """Load and validate the ordered C01-C10 registry."""
    data = json.loads(path.read_text(encoding="utf-8"))
    atoms = tuple(
        DesktopControlAtom(
            atom_id=item["catalog_id"],
            stable_id=item["id"],
            label=item["label"]["zh_TW"],
            kind=item["kind"],
            next_state=item.get("next"),
        )
        for item in data["atoms"]
    )
    expected = tuple(f"C{number:02d}" for number in range(1, 11))
    if tuple(atom.atom_id for atom in atoms) != expected:
        raise ValueError("Desktop-control registry must contain C01-C10 in order")
    return atoms


def load_compatible_side_expressions(path: Path = ATOM_PATH) -> tuple[str, ...]:
    """Return the existing strict-side heads usable during control states."""
    data = json.loads(path.read_text(encoding="utf-8"))
    return tuple(data["compatible_side_expressions"])


def clamp_top_left(
    position: tuple[int, int],
    sprite_size: tuple[int, int],
    bounds: Rect,
) -> tuple[int, int]:
    """Keep the complete sprite inside one monitor rectangle."""
    x, y = position
    width, height = sprite_size
    max_x = max(bounds.x, bounds.right - width)
    max_y = max(bounds.y, bounds.bottom - height)
    return (
        min(max(x, bounds.x), max_x),
        min(max(y, bounds.y), max_y),
    )


def align_to_ground(
    x: int,
    sprite_size: tuple[int, int],
    monitor: Rect,
) -> tuple[int, int]:
    """Place the sprite on the monitor's available bottom edge."""
    return clamp_top_left(
        (x, monitor.bottom - sprite_size[1]),
        sprite_size,
        monitor,
    )


def align_to_platform(
    x: int,
    sprite_size: tuple[int, int],
    platform: Rect,
) -> tuple[int, int]:
    """Place the sprite immediately above a window-platform top edge."""
    width, height = sprite_size
    min_x = platform.x
    max_x = max(min_x, platform.right - width)
    return min(max(x, min_x), max_x), platform.y - height


def monitor_for_point(
    point: tuple[int, int],
    monitors: Sequence[Rect],
) -> Rect:
    """Return the containing monitor, or the nearest monitor by center."""
    if not monitors:
        raise ValueError("At least one monitor is required")
    for monitor in monitors:
        if monitor.contains(point):
            return monitor
    px, py = point
    return min(
        monitors,
        key=lambda item: (
            px - (item.x + item.width / 2)
        ) ** 2
        + (py - (item.y + item.height / 2)) ** 2,
    )


def choose_destination(
    monitors: Sequence[Rect],
    sprite_size: tuple[int, int],
    rng: random.Random,
) -> tuple[int, int]:
    """Choose a reachable ground position on any available monitor."""
    if not monitors:
        raise ValueError("At least one monitor is required")
    monitor = rng.choice(tuple(monitors))
    max_x = max(monitor.x, monitor.right - sprite_size[0])
    x = rng.randint(monitor.x, max_x)
    return align_to_ground(x, sprite_size, monitor)


def support_event(previous: Rect | None, current: Rect | None) -> SupportEvent:
    """Classify a platform update for C07/C08."""
    if current is None:
        return SupportEvent.LOST
    if previous is None or previous != current:
        return SupportEvent.MOVED
    return SupportEvent.STABLE


def choose_idle_atom(
    candidates: Iterable[str],
    rng: random.Random,
    current: str | None = None,
) -> str:
    """Choose a next idle behavior without immediately repeating one."""
    choices = tuple(dict.fromkeys(candidates))
    if not choices:
        raise ValueError("At least one idle candidate is required")
    alternatives = tuple(item for item in choices if item != current)
    return rng.choice(alternatives or choices)


def can_interrupt(
    active_priority: int,
    requested_priority: int,
    active_interruptible: bool,
) -> bool:
    """Allow user input or emergencies to pre-empt safe behavior boundaries."""
    return active_interruptible and requested_priority >= active_priority


DESKTOP_CONTROL_ATOMS = load_desktop_control_atoms()
COMPATIBLE_SIDE_EXPRESSIONS = load_compatible_side_expressions()
