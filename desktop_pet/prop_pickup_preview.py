"""Play the reusable four-stage prop pickup sequence on the desktop."""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL.ImageQt import ImageQt
from PySide6.QtCore import QPoint, QTimer, Qt
from PySide6.QtGui import QMouseEvent, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QWidget

from desktop_pet.character import Character


ROOT = Path(__file__).resolve().parents[1]
POSE_DIR = ROOT / "characters" / "companion_v1" / "poses"


@dataclass(frozen=True)
class PreviewFrame:
    """One reusable pose and its display duration."""

    pose: str
    duration_ms: int


FRAMES = (
    PreviewFrame("prop_pickup_01_notice_carrot_preview.json", 700),
    PreviewFrame("prop_pickup_02_reach_carrot_preview.json", 260),
    PreviewFrame("prop_pickup_03_lift_carrot_preview.json", 260),
    PreviewFrame("three_quarter_hold_carrot.json", 900),
    PreviewFrame("prop_pickup_03_lift_carrot_preview.json", 230),
    PreviewFrame("prop_pickup_02_reach_carrot_preview.json", 230),
)


class PropPickupPreview(QWidget):
    """Transparent always-on-top pickup preview; right-click closes it."""

    def __init__(self, scale: float = 0.55) -> None:
        super().__init__()
        if scale <= 0:
            raise ValueError("scale must be greater than zero")

        self._drag_offset: QPoint | None = None
        self._frame_index = 0
        self._pixmaps = tuple(
            self._render_frame(frame.pose, scale) for frame in FRAMES
        )
        self._window_width = max(pixmap.width() for pixmap in self._pixmaps)
        self._window_height = max(pixmap.height() for pixmap in self._pixmaps)

        self.setWindowTitle("Mint Companion — Prop Pickup Preview")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setFixedSize(self._window_width, self._window_height)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._advance)
        self._timer.start(FRAMES[0].duration_ms)

    @staticmethod
    def _render_frame(pose: str, scale: float) -> QPixmap:
        image = Character.load(POSE_DIR / pose).render()
        source = QPixmap.fromImage(ImageQt(image))
        return source.scaled(
            round(source.width() * scale),
            round(source.height() * scale),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    def paintEvent(self, _event: object) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        pixmap = self._pixmaps[self._frame_index]
        x = (self.width() - pixmap.width()) // 2
        y = self.height() - pixmap.height()
        painter.drawPixmap(x, y, pixmap)

    def _advance(self) -> None:
        self._frame_index = (self._frame_index + 1) % len(FRAMES)
        self.update()
        self._timer.start(FRAMES[self._frame_index].duration_ms)

    def move_to_bottom_right(self) -> None:
        """Place the preview on the active desktop ground line."""
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        self.move(
            area.right() - self.width() - 20,
            area.bottom() - self.height() + 1,
        )

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.RightButton:
            self.close()
        elif event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = (
                event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            )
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
    parser.add_argument("--scale", type=float, default=0.55)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    application = QApplication(sys.argv)
    window = PropPickupPreview(scale=args.scale)
    window.move_to_bottom_right()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
