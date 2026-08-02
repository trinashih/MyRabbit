"""Run the first autonomous desktop-pet behavior loop."""

from __future__ import annotations

import argparse
import random
import sys
from enum import Enum, auto
from pathlib import Path

from PIL import Image
from PIL.ImageQt import ImageQt
from PySide6.QtCore import QPoint, QTimer, Qt
from PySide6.QtGui import QMouseEvent, QPixmap, QTransform
from PySide6.QtWidgets import QApplication, QLabel, QWidget

from desktop_pet.character import Character

PROJECT_ROOT = Path(__file__).resolve().parents[1]
POSES_DIR = PROJECT_ROOT / "characters" / "companion_v1" / "poses"
IDLE_POSE = POSES_DIR / "side_full_sit_neutral.json"
START_TRANSITION_POSES = (
    POSES_DIR / "side_transition_01_rise_prepare.json",
    POSES_DIR / "side_transition_02_start_crouch.json",
)
STOP_TRANSITION_POSES = (
    POSES_DIR / "side_transition_03_stop_brace.json",
    POSES_DIR / "side_transition_01_rise_prepare.json",
)
TROT_POSES = tuple(
    POSES_DIR / name
    for name in (
        "side_trot_01_contact_preview.json",
        "side_trot_02_down.json",
        "side_trot_03_passing.json",
        "side_trot_04_up.json",
        "side_trot_05_opposite_contact.json",
        "side_trot_06_recovery.json",
    )
)

FRAME_INTERVAL_MS = 105
TRANSITION_INTERVAL_MS = 130
IDLE_RANGE_MS = (1_600, 3_200)
RUN_FRAME_RANGE = (24, 42)
STEP_PIXELS = 7
UNIFIED_CANVAS = (900, 900)


class PetState(Enum):
    """Runtime behavior states for the first autonomous loop."""

    IDLE = auto()
    STARTING = auto()
    TROTTING = auto()
    STOPPING = auto()


def _render_on_unified_canvas(pose: Path) -> Image.Image:
    """Render a pose centered on the common animation canvas."""
    source = Character.load(pose).render()
    if source.size == UNIFIED_CANVAS:
        return source
    canvas = Image.new("RGBA", UNIFIED_CANVAS)
    x = (canvas.width - source.width) // 2
    y = canvas.height - source.height
    canvas.alpha_composite(source, (x, y))
    return canvas


class AutonomousPetWindow(QWidget):
    """Transparent pet that alternates between sitting and trotting."""

    def __init__(self, scale: float = 0.55) -> None:
        super().__init__()
        if scale <= 0:
            raise ValueError("scale must be greater than zero")

        self._drag_offset: QPoint | None = None
        self._state = PetState.IDLE
        self._direction = -1
        self._frame_index = 0
        self._run_frames_remaining = 0

        idle = self._to_pixmap(_render_on_unified_canvas(IDLE_POSE), scale)
        trot = tuple(
            self._to_pixmap(_render_on_unified_canvas(pose), scale)
            for pose in TROT_POSES
        )
        start_transition = tuple(
            self._to_pixmap(_render_on_unified_canvas(pose), scale)
            for pose in START_TRANSITION_POSES
        )
        stop_transition = tuple(
            self._to_pixmap(_render_on_unified_canvas(pose), scale)
            for pose in STOP_TRANSITION_POSES
        )
        mirror = QTransform().scale(-1, 1)
        self._idle_pixmaps = {
            -1: idle,
            1: idle.transformed(mirror, Qt.TransformationMode.SmoothTransformation),
        }
        self._trot_pixmaps = {
            -1: trot,
            1: tuple(
                frame.transformed(mirror, Qt.TransformationMode.SmoothTransformation)
                for frame in trot
            ),
        }
        self._start_pixmaps = self._directional_pixmaps(start_transition, mirror)
        self._stop_pixmaps = self._directional_pixmaps(stop_transition, mirror)

        self.setWindowTitle("Mint Companion — Autonomous Preview")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setFixedSize(idle.size())
        self._label = QLabel(self)
        self._label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._label.resize(self.size())

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._tick)
        self._show_idle()

    @staticmethod
    def _to_pixmap(image: Image.Image, scale: float) -> QPixmap:
        pixmap = QPixmap.fromImage(ImageQt(image))
        return pixmap.scaled(
            pixmap.size() * scale,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    @staticmethod
    def _directional_pixmaps(
        frames: tuple[QPixmap, ...],
        mirror: QTransform,
    ) -> dict[int, tuple[QPixmap, ...]]:
        """Build left- and right-facing copies of a frame sequence."""
        return {
            -1: frames,
            1: tuple(
                frame.transformed(mirror, Qt.TransformationMode.SmoothTransformation)
                for frame in frames
            ),
        }

    def _show_idle(self) -> None:
        self._state = PetState.IDLE
        self._label.setPixmap(self._idle_pixmaps[self._direction])
        self._timer.start(random.randint(*IDLE_RANGE_MS))

    def _start_transition(self) -> None:
        """Choose a direction and play the two-frame rise/start sequence."""
        self._state = PetState.STARTING
        self._frame_index = 0
        if random.random() < 0.5:
            self._direction *= -1
        self._show_transition_frame(self._start_pixmaps)

    def _start_trotting(self) -> None:
        self._state = PetState.TROTTING
        self._frame_index = 0
        self._run_frames_remaining = random.randint(*RUN_FRAME_RANGE)
        self._show_trot_frame()

    def _start_stopping(self) -> None:
        self._state = PetState.STOPPING
        self._frame_index = 0
        self._show_transition_frame(self._stop_pixmaps)

    def _show_transition_frame(
        self,
        pixmaps: dict[int, tuple[QPixmap, ...]],
    ) -> None:
        self._label.setPixmap(pixmaps[self._direction][self._frame_index])
        self._timer.start(TRANSITION_INTERVAL_MS)

    def _show_trot_frame(self) -> None:
        self._label.setPixmap(self._trot_pixmaps[self._direction][self._frame_index])
        self._timer.start(FRAME_INTERVAL_MS)

    def _tick(self) -> None:
        if self._state is PetState.IDLE:
            self._start_transition()
            return
        if self._state is PetState.STARTING:
            self._frame_index += 1
            if self._frame_index >= len(START_TRANSITION_POSES):
                self._start_trotting()
            else:
                self._show_transition_frame(self._start_pixmaps)
            return
        if self._state is PetState.STOPPING:
            self._frame_index += 1
            if self._frame_index >= len(STOP_TRANSITION_POSES):
                self._show_idle()
            else:
                self._show_transition_frame(self._stop_pixmaps)
            return

        self._move_one_step()
        self._frame_index = (self._frame_index + 1) % len(TROT_POSES)
        self._run_frames_remaining -= 1
        if self._run_frames_remaining <= 0:
            self._start_stopping()
        else:
            self._show_trot_frame()

    def _move_one_step(self) -> None:
        screen = QApplication.screenAt(self.frameGeometry().center()) or self.screen()
        if screen is None:
            return
        area = screen.availableGeometry()
        target_x = self.x() + self._direction * STEP_PIXELS
        left_limit = area.left()
        right_limit = area.right() - self.width() + 1
        if target_x <= left_limit:
            target_x = left_limit
            self._direction = 1
        elif target_x >= right_limit:
            target_x = right_limit
            self._direction = -1
        self.move(target_x, self.y())

    def move_to_bottom_right(self) -> None:
        """Place the pet on the current screen's ground line."""
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        self.move(area.right() - self.width() - 16, area.bottom() - self.height())

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.RightButton:
            self.close()
        elif event.button() == Qt.MouseButton.LeftButton:
            self._timer.stop()
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
        event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if self._drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_offset)
        event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        self._drag_offset = None
        self._show_idle()
        event.accept()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scale", type=float, default=0.55)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    application = QApplication(sys.argv)
    window = AutonomousPetWindow(args.scale)
    window.move_to_bottom_right()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
