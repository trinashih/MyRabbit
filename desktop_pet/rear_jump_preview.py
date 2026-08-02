"""Play the rear-facing vertical jump in a transparent desktop window."""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image
from PIL.ImageQt import ImageQt
from PySide6.QtCore import QPoint, QTimer, Qt
from PySide6.QtGui import QMouseEvent, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QWidget


ROOT = Path(__file__).resolve().parents[1]
FRAME_DIR = ROOT / "assets" / "parts" / "companion_v1" / "animations" / "rear_jump"
RECOVERY = ROOT / "assets" / "parts" / "companion_v1" / "rear" / "rear_straight_v1.png"


@dataclass(frozen=True)
class AnimationFrame:
    """One rear-jump sprite with desktop placement metadata."""

    path: Path
    width: int
    lift: int
    duration_ms: int


FRAMES = (
    AnimationFrame(FRAME_DIR / "frame_01_anticipation_v1_connected.png", 390, 0, 320),
    AnimationFrame(FRAME_DIR / "frame_02_takeoff_v1_connected.png", 390, 75, 125),
    AnimationFrame(FRAME_DIR / "frame_03_vertical_airborne_v2_connected.png", 423, 165, 210),
    AnimationFrame(FRAME_DIR / "frame_04_descent_tuck_v1_connected.png", 390, 85, 150),
    AnimationFrame(FRAME_DIR / "frame_05_compressed_landing_v1_connected.png", 397, 0, 250),
    AnimationFrame(RECOVERY, 351, 0, 700),
)


class RearJumpPreview(QWidget):
    """Transparent, draggable, always-on-top rear-jump preview."""

    def __init__(self, scale: float = 1.0) -> None:
        super().__init__()
        if scale <= 0:
            raise ValueError("scale must be greater than zero")

        self._drag_offset: QPoint | None = None
        self._frame_index = 0
        self._pixmaps = tuple(
            self._load_pixmap(frame.path, round(frame.width * scale))
            for frame in FRAMES
        )
        max_lift = round(max(frame.lift for frame in FRAMES) * scale)
        max_height = max(pixmap.height() for pixmap in self._pixmaps)
        self._ground_padding = 8
        self._window_width = max(pixmap.width() for pixmap in self._pixmaps) + 20
        self._window_height = max_height + max_lift + self._ground_padding + 20

        self.setWindowTitle("Mint Companion — Rear Vertical Jump Preview")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setFixedSize(self._window_width, self._window_height)

        self._label = QLabel(self)
        self._label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._scale = scale

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._advance)
        self._show_frame()

    @staticmethod
    def _load_pixmap(path: Path, width: int) -> QPixmap:
        with Image.open(path) as source:
            image = source.convert("RGBA")
        bounds = image.getchannel("A").getbbox()
        if bounds is None:
            raise ValueError(f"No visible pixels in {path}")
        image = image.crop(bounds)
        pixmap = QPixmap.fromImage(ImageQt(image))
        return pixmap.scaledToWidth(width, Qt.TransformationMode.SmoothTransformation)

    def _show_frame(self) -> None:
        frame = FRAMES[self._frame_index]
        pixmap = self._pixmaps[self._frame_index]
        self._label.setPixmap(pixmap)
        self._label.resize(pixmap.size())
        x = (self.width() - pixmap.width()) // 2
        ground_y = self.height() - self._ground_padding
        y = ground_y - pixmap.height() - round(frame.lift * self._scale)
        self._label.move(x, y)
        self._timer.start(frame.duration_ms)

    def _advance(self) -> None:
        self._frame_index = (self._frame_index + 1) % len(FRAMES)
        self._show_frame()

    def move_to_bottom_right(self) -> None:
        """Place the preview above the taskbar at the screen's right side."""
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        self.move(area.right() - self.width() - 12, area.bottom() - self.height() + 1)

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
        event.accept()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scale", type=float, default=1.0)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    application = QApplication(sys.argv)
    window = RearJumpPreview(scale=args.scale)
    window.move_to_bottom_right()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
