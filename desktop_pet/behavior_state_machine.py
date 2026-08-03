"""Interruptible state-machine foundation for milestone 15/15."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from desktop_pet.behavior_catalog import BEHAVIOR_BY_ID
from desktop_pet.desktop_control_atomic import can_interrupt


ROOT = Path(__file__).resolve().parents[1]
RUNTIME_PATH = (
    ROOT / "characters" / "companion_v1" / "atoms" / "runtime" / "index.json"
)


@dataclass(frozen=True)
class RuntimePolicy:
    """Global initial state, priorities, and mandatory transition routes."""

    initial_atom: str
    fallback_atom: str
    priorities: dict[str, int]
    routes: dict[str, tuple[str, ...]]


def load_runtime_policy(path: Path = RUNTIME_PATH) -> RuntimePolicy:
    """Load the unified runtime policy and validate every referenced atom."""
    data = json.loads(path.read_text(encoding="utf-8"))
    routes = {
        source: tuple(destinations)
        for source, destinations in data["required_routes"].items()
    }
    referenced = {
        data["initial_atom"],
        data["fallback_atom"],
        *routes,
        *(target for targets in routes.values() for target in targets),
    }
    missing = sorted(referenced - BEHAVIOR_BY_ID.keys())
    if missing:
        raise ValueError(f"Runtime policy references unknown atoms: {missing}")
    return RuntimePolicy(
        initial_atom=data["initial_atom"],
        fallback_atom=data["fallback_atom"],
        priorities=dict(data["interrupt_priorities"]),
        routes=routes,
    )


RUNTIME_POLICY = load_runtime_policy()


@dataclass
class BehaviorStateMachine:
    """Small deterministic core used by the eventual desktop runtime."""

    current_atom: str = RUNTIME_POLICY.initial_atom
    current_priority: int = RUNTIME_POLICY.priorities["idle_scheduler"]
    interruptible: bool = True
    history: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self._require_atom(self.current_atom)

    @staticmethod
    def _require_atom(atom_id: str) -> None:
        if atom_id not in BEHAVIOR_BY_ID:
            raise ValueError(f"Unknown behavior atom: {atom_id}")

    def request(
        self,
        atom_id: str,
        priority: int,
        *,
        force: bool = False,
    ) -> bool:
        """Request a behavior and preserve the interrupted state in history."""
        self._require_atom(atom_id)
        if not force and not can_interrupt(
            self.current_priority,
            priority,
            self.interruptible,
        ):
            return False
        self.history.append(self.current_atom)
        self.current_atom = atom_id
        self.current_priority = priority
        self.interruptible = True
        return True

    def advance(self, target: str | None = None) -> str:
        """Finish the current atom through a required route or explicit target."""
        routes = RUNTIME_POLICY.routes.get(self.current_atom, ())
        if target is None:
            target = routes[0] if routes else RUNTIME_POLICY.fallback_atom
        self._require_atom(target)
        if routes and target not in routes:
            raise ValueError(f"Illegal transition: {self.current_atom} -> {target}")
        self.history.append(self.current_atom)
        self.current_atom = target
        self.current_priority = RUNTIME_POLICY.priorities["idle_scheduler"]
        self.interruptible = True
        return target

    def support_lost(self) -> bool:
        """Emergency hand-off from any interruptible state into front fall."""
        return self.request(
            "D01",
            RUNTIME_POLICY.priorities["support_lost"],
        )

    def user_drag(self) -> bool:
        """User input takes precedence and enters the drag control state."""
        return self.request(
            "C01",
            RUNTIME_POLICY.priorities["user_input"],
        )
