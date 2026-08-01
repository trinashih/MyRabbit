"""Play the current side-jump key frames in a transparent desktop window."""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL.ImageQt import ImageQt
from PySide6.QtCore import QPoint, QTimer, Qt
from PySide6.QtGui import QMouseEvent, QPixmap, QTransform
from PySide6.QtWidgets import QApplication, QLabel, QWidget

from desktop_pet.character import Character

PROJECT_ROOT = Path(__file__).resolve().parents[1]
POSES_DIR = PROJECT_ROOT / "characters" / "companion_v1" / "poses"


@dataclass(frozen=True)
class AnimationFrame:
    """One rendered key frame and its display duration."""

    pose: Path
    duration_ms: int


FRAMES = (
    AnimationFrame(POSES_DIR / "side_full_sit_neutral.json", 900),
    AnimationFrame(POSES_DIR / "side_jump_01_anticipation_preview.json", 180),
    AnimationFrame(POSES_DIR / "side_jump_02_takeoff_preview.json", 110),
    AnimationFrame(POSES_DIR / "side_jump_03_airborne_preview.json", 180),
    AnimationFrame(POSES_DIR / "side_jump_04_descent_preview.json", 130),
    AnimationFrame(POSES_DIR / "side_jump_05_landing_preview.json", 220),
)

LEFT_TRAVEL_OFFSETS = (0, 0, -32, -96, -158, -190)


class JumpPreviewWindow(QWidget):
    """Transparent, draggable, always-on-top jump-cycle preview."""

    def __init__(self, scale: float = 0.55, travel_mode: str = "none") -> None:
        super().__init__()
        if scale <= 0:
            raise ValueError("scale must be greater than zero")
        if travel_mode not in {"none", "left", "patrol"}:
            raise ValueError("travel_mode must be 'none', 'left', or 'patrol'")

        self._drag_offset: QPoint | None = None
        self._frame_index = 0
        self._travel_mode = travel_mode
        self._travel_direction = -1
        self._cycle_start_x = 0
        self._left_pixmaps = tuple(self._render_frame(frame.pose, scale) for frame in FRAMES)
        mirror = QTransform().scale(-1, 1)
        self._right_pixmaps = tuple(
            pixmap.transformed(mirror, Qt.TransformationMode.SmoothTransformation)
            for pixmap in self._left_pixmaps
        )
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._advance_frame)

        titles = {
            "none": "Mint Companion — Side Jump Preview",
            "left": "Mint Companion — Left Jump Preview",
            "patrol": "Mint Companion — Patrol Preview",
        }
        title = titles[travel_mode]
        self.setWindowTitle(title)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setFixedSize(self._left_pixmaps[0].size())
        self._label = QLabel(self)
        self._label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._label.resize(self.size())
        self._show_current_frame()

    @staticmethod
    def _render_frame(pose: Path, scale: float) -> QPixmap:
        image = Character.load(pose).render()
        pixmap = QPixmap.fromImage(ImageQt(image))
        return pixmap.scaled(
            pixmap.size() * scale,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    def _show_current_frame(self) -> None:
        pixmaps = self._left_pixmaps if self._travel_direction < 0 else self._right_pixmaps
        self._label.setPixmap(pixmaps[self._frame_index])
        self._timer.start(FRAMES[self._frame_index].duration_ms)

    def _advance_frame(self) -> None:
        next_index = (self._frame_index + 1) % len(FRAMES)
        if next_index == 0:
            self._cycle_start_x = self.x()
            self._update_patrol_direction()
        self._frame_index = next_index
        self._apply_travel_offset()
        self._show_current_frame()

    def _update_patrol_direction(self) -> None:
        if self._travel_mode != "patrol":
            return
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        left_edge = area.left()
        right_edge = area.right() - self.width() + 1
        if self.x() <= left_edge:
            self._travel_direction = 1
        elif self.x() >= right_edge:
            self._travel_direction = -1

    def _apply_travel_offset(self) -> None:
        if self._travel_mode == "none":
            return
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        left_edge = area.left()
        right_edge = area.right() - self.width() + 1
        distance = -LEFT_TRAVEL_OFFSETS[self._frame_index]
        target_x = self._cycle_start_x + (self._travel_direction * distance)
        self.move(min(right_edge, max(left_edge, target_x)), self.y())

    def move_to_bottom_right(self) -> None:
        """Place the preview at the current screen's bottom-right corner."""
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        self.move(area.right() - self.width() - 16, area.bottom() - self.height() - 16)
        self._cycle_start_x = self.x()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        """Begin dragging, or close the preview on right click."""
        if event.button() == Qt.MouseButton.RightButton:
            self.close()
        elif event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
        event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if self._drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_offset)
        event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        self._drag_offset = None
        distance = -LEFT_TRAVEL_OFFSETS[self._frame_index]
        self._cycle_start_x = self.x() - (self._travel_direction * distance)
        event.accept()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scale", type=float, default=0.55)
    parser.add_argument(
        "--travel-left",
        action="store_true",
        help="Move one jump-length to the left during each animation cycle.",
    )
    parser.add_argument(
        "--patrol",
        action="store_true",
        help="Jump back and forth between the current monitor's left and right edges.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.travel_left and args.patrol:
        raise SystemExit("--travel-left and --patrol cannot be used together")
    travel_mode = "patrol" if args.patrol else ("left" if args.travel_left else "none")
    application = QApplication(sys.argv)
    window = JumpPreviewWindow(args.scale, travel_mode=travel_mode)
    window.move_to_bottom_right()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
