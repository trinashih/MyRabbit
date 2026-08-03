"""Unified normalized catalog for all approved atomic behavior groups."""

from __future__ import annotations

from dataclasses import dataclass

from desktop_pet.desktop_control_atomic import DESKTOP_CONTROL_ATOMS
from desktop_pet.ear_grab_atomic import EAR_GRAB_ATOMS
from desktop_pet.front_atomic import FRONT_ATOMS
from desktop_pet.front_fall_atomic import FRONT_FALL_ATOMS
from desktop_pet.ground_atomic import GROUND_ATOMS
from desktop_pet.holding_atomic import HOLDING_ATOMS
from desktop_pet.platform_atomic import PLATFORM_ATOMS
from desktop_pet.prop_interaction_atomic import PROP_INTERACTION_ATOMS
from desktop_pet.rear_atomic import REAR_ATOMS
from desktop_pet.rear_vertical_atomic import REAR_VERTICAL_ATOMS
from desktop_pet.resting_atomic import RESTING_ATOMS
from desktop_pet.side_jump_atomic import SIDE_JUMP_ATOMS
from desktop_pet.side_sit_atomic import SIDE_SIT_ATOMS
from desktop_pet.three_quarter_atomic import THREE_QUARTER_ATOMS


@dataclass(frozen=True)
class BehaviorDescriptor:
    """One callable atom, normalized across all source registries."""

    atom_id: str
    label: str
    group: str
    delegate: str | None = None
    mirrored: bool = False


GROUPS = {
    "front": FRONT_ATOMS,
    "side_sit": SIDE_SIT_ATOMS,
    "three_quarter": THREE_QUARTER_ATOMS,
    "rear": REAR_ATOMS,
    "resting": RESTING_ATOMS,
    "ground": GROUND_ATOMS,
    "side_jump": SIDE_JUMP_ATOMS,
    "front_fall": FRONT_FALL_ATOMS,
    "rear_vertical": REAR_VERTICAL_ATOMS,
    "platform": PLATFORM_ATOMS,
    "ear_grab": EAR_GRAB_ATOMS,
    "holding": HOLDING_ATOMS,
    "prop_interaction": PROP_INTERACTION_ATOMS,
    "desktop_control": DESKTOP_CONTROL_ATOMS,
}


def _normalize() -> tuple[BehaviorDescriptor, ...]:
    behaviors = [
        BehaviorDescriptor(atom.atom_id, atom.label, group)
        for group, atoms in GROUPS.items()
        for atom in atoms
    ]
    behaviors.extend(
        (
            BehaviorDescriptor("S05", "側面坐姿向右・中性", "side_sit", "S01", True),
            BehaviorDescriptor("S06", "側面坐姿向右・閉眼開心", "side_sit", "S02", True),
            BehaviorDescriptor("S07", "側面坐姿向右・張嘴開心", "side_sit", "S03", True),
            BehaviorDescriptor("S08", "側面坐姿向右・驚訝", "side_sit", "S04", True),
            BehaviorDescriptor("L10", "從睡眠醒來", "resting", "F01"),
            BehaviorDescriptor("L11", "從清醒趴姿入睡", "resting", "L07"),
            BehaviorDescriptor("P12", "平台側趴清醒", "platform", "L01"),
            BehaviorDescriptor("P13", "平台側趴睡覺", "platform", "L03"),
            BehaviorDescriptor("P14", "平台正面趴睡", "platform", "L07"),
            BehaviorDescriptor("P15", "平台四分之三放鬆睡", "platform", "L08"),
            BehaviorDescriptor("P16", "平台四分之三深睡", "platform", "L09"),
        )
    )
    ids = [behavior.atom_id for behavior in behaviors]
    if len(ids) != len(set(ids)):
        raise ValueError("Every unified behavior atom must have a unique ID")
    return tuple(sorted(behaviors, key=lambda item: (item.atom_id[0], int(item.atom_id[1:]))))


BEHAVIOR_CATALOG = _normalize()
BEHAVIOR_BY_ID = {behavior.atom_id: behavior for behavior in BEHAVIOR_CATALOG}
