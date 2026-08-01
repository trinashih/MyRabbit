"""Play the six-frame side-trot cycle in a transparent desktop window."""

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
    """One rendered trot frame and its display duration."""

    pose: Path
    duration_ms: int = 105


FRAMES = (
    AnimationFrame(POSES_DIR / "side_trot_01_contact_preview.json"),
    AnimationFrame(POSES_DIR / "side_trot_02_down.json"),
    AnimationFrame(POSES_DIR / "side_trot_03_passing.json"),
    AnimationFrame(POSES_DIR / "side_trot_04_up.json"),
    AnimationFrame(POSES_DIR / "side_trot_05_opposite_contact.json"),
    AnimationFrame(POSES_DIR / "side_trot_06_recovery.json"),
)

LEFT_TRAVEL_OFFSETS = (0, -10, -20, -30, -40, -50)


class TrotPreviewWindow(QWidget):
    """Transparent, draggable, always-on-top small-trot preview."""

    def __init__(self, scale: float = 0.55, patrol: bool = False) -> None:
        super().__init__()
        if scale <= 0:
            raise ValueError("scale must be greater than zero")

        self._drag_offset: QPoint | None = None
        self._frame_index = 0
        self._patrol = patrol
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

        self.setWindowTitle("Mint Companion — Small Trot Preview")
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
        if not self._patrol:
            return
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        if self.x() <= area.left():
            self._travel_direction = 1
        elif self.x() >= area.right() - self.width() + 1:
            self._travel_direction = -1

    def _apply_travel_offset(self) -> None:
        if not self._patrol:
            return
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        distance = -LEFT_TRAVEL_OFFSETS[self._frame_index]
        target_x = self._cycle_start_x + self._travel_direction * distance
        right_edge = area.right() - self.width() + 1
        self.move(min(right_edge, max(area.left(), target_x)), self.y())

    def move_to_bottom_right(self) -> None:
        """Place the preview near the current screen's bottom-right corner."""
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        self.move(area.right() - self.width() - 16, area.bottom() - self.height() - 16)
        self._cycle_start_x = self.x()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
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
        self._cycle_start_x = self.x() - self._travel_direction * distance
        event.accept()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scale", type=float, default=0.55)
    parser.add_argument("--patrol", action="store_true", help="Trot between screen edges.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    application = QApplication(sys.argv)
    window = TrotPreviewWindow(args.scale, patrol=args.patrol)
    window.move_to_bottom_right()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
