"""Play the front-facing fall and squash sequence on the desktop."""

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


PROJECT_ROOT = Path(__file__).resolve().parents[1]
FRAME_DIR = (
    PROJECT_ROOT
    / "assets"
    / "parts"
    / "companion_v1"
    / "animations"
    / "front_fall"
)


@dataclass(frozen=True)
class AnimationFrame:
    """One transparent sprite, its duration, and its fall progress."""

    filename: str
    duration_ms: int
    fall_progress: float


FRAMES = (
    AnimationFrame("frame_01_support_lost_v2_connected.png", 420, 0.00),
    AnimationFrame("frame_02_headfirst_fall_v2_connected.png", 145, 0.30),
    AnimationFrame("frame_03_preimpact_tuck_v2_connected.png", 125, 0.72),
    AnimationFrame("frame_04_first_contact_v2_connected.png", 105, 1.00),
    AnimationFrame("frame_05_max_squash_v2_connected.png", 230, 1.00),
    AnimationFrame("frame_06_recovery_crown_scale_v5_connected.png", 1050, 1.00),
)


class FrontFallPreview(QWidget):
    """Transparent always-on-top falling preview; right-click closes it."""

    def __init__(self, width: int = 430) -> None:
        super().__init__()
        if width <= 0:
            raise ValueError("width must be greater than zero")

        self._drag_offset: QPoint | None = None
        self._frame_index = 0
        reference_width = self._visible_width(FRAMES[3].filename)
        frame_scale = width / reference_width
        self._pixmaps = tuple(
            self._load_pixmap(frame.filename, frame_scale) for frame in FRAMES
        )
        self._window_width = max(pixmap.width() for pixmap in self._pixmaps) + 24

        screen = QApplication.primaryScreen()
        self._window_height = screen.availableGeometry().height() if screen else 900

        self.setWindowTitle("Mint Companion — Front Fall Preview")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setFixedSize(self._window_width, self._window_height)

        self._label = QLabel(self)
        self._label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._advance)
        self._show_frame()

    @staticmethod
    def _visible_width(filename: str) -> int:
        with Image.open(FRAME_DIR / filename) as source:
            image = source.convert("RGBA")
        alpha_bounds = image.getchannel("A").getbbox()
        if alpha_bounds is None:
            raise ValueError(f"Frame has no visible pixels: {filename}")
        return alpha_bounds[2] - alpha_bounds[0]

    @staticmethod
    def _load_pixmap(filename: str, scale: float) -> QPixmap:
        with Image.open(FRAME_DIR / filename) as source:
            image = source.convert("RGBA")
        alpha_bounds = image.getchannel("A").getbbox()
        if alpha_bounds is None:
            raise ValueError(f"Frame has no visible pixels: {filename}")
        image = image.crop(alpha_bounds)
        pixmap = QPixmap.fromImage(ImageQt(image))
        return pixmap.scaled(
            round(image.width * scale),
            round(image.height * scale),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    def _show_frame(self) -> None:
        frame = FRAMES[self._frame_index]
        pixmap = self._pixmaps[self._frame_index]
        self._label.setPixmap(pixmap)
        self._label.resize(pixmap.size())

        x = (self.width() - pixmap.width()) // 2
        ground_y = self.height() - 8
        start_y = 8
        final_y = ground_y - pixmap.height()
        y = round(start_y + (final_y - start_y) * frame.fall_progress)
        self._label.move(x, y)
        self._timer.start(frame.duration_ms)

    def _advance(self) -> None:
        self._frame_index = (self._frame_index + 1) % len(FRAMES)
        self._show_frame()

    def move_to_bottom_right(self) -> None:
        """Place the full-height fall lane at the right side of the screen."""
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        self.move(area.right() - self.width() - 12, area.top())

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
    parser.add_argument(
        "--width",
        type=int,
        default=430,
        help="Displayed width of the first-contact reference frame.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    application = QApplication(sys.argv)
    window = FrontFallPreview(width=args.width)
    window.move_to_bottom_right()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
