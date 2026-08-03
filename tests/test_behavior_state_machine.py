from __future__ import annotations

import pytest

from desktop_pet.behavior_catalog import BEHAVIOR_BY_ID, BEHAVIOR_CATALOG
from desktop_pet.behavior_state_machine import (
    RUNTIME_POLICY,
    BehaviorStateMachine,
)


def test_catalog_normalizes_all_fourteen_groups() -> None:
    assert len({behavior.group for behavior in BEHAVIOR_CATALOG}) == 14
    assert len(BEHAVIOR_CATALOG) == 128
    assert len(BEHAVIOR_BY_ID) == len(BEHAVIOR_CATALOG)


def test_composable_mirror_and_platform_atoms_are_present() -> None:
    assert BEHAVIOR_BY_ID["S05"].delegate == "S01"
    assert BEHAVIOR_BY_ID["S05"].mirrored
    assert BEHAVIOR_BY_ID["P14"].delegate == "L07"


def test_policy_references_only_known_atoms() -> None:
    assert RUNTIME_POLICY.initial_atom == "F01"
    for source, targets in RUNTIME_POLICY.routes.items():
        assert source in BEHAVIOR_BY_ID
        assert set(targets) <= BEHAVIOR_BY_ID.keys()


def test_prop_route_advances_deterministically() -> None:
    machine = BehaviorStateMachine("O01", 30)
    assert machine.advance() == "O02"
    assert machine.advance() == "O03"


def test_illegal_required_transition_is_rejected() -> None:
    machine = BehaviorStateMachine("D01", 90)
    with pytest.raises(ValueError, match="Illegal transition"):
        machine.advance("F01")


def test_support_loss_preempts_autonomous_behavior() -> None:
    machine = BehaviorStateMachine("M05", 20)
    assert machine.support_lost()
    assert machine.current_atom == "D01"


def test_user_drag_preempts_support_loss() -> None:
    machine = BehaviorStateMachine("D01", 90)
    assert machine.user_drag()
    assert machine.current_atom == "C01"


def test_non_interruptible_frame_rejects_even_high_priority_request() -> None:
    machine = BehaviorStateMachine("D03", 90, interruptible=False)
    assert not machine.user_drag()
    assert machine.current_atom == "D03"
