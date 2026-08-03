"""Preview the approved V01-V04 rear vertical atom chain."""

from __future__ import annotations

import sys

from PIL.ImageQt import ImageQt
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QMouseEvent, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QWidget

from desktop_pet.rear_vertical_atomic import (
    REAR_VERTICAL_ATOMS,
    load_cropped_frame,
)


PHASE_IDS = ("V01", "V01", "V02", "V03", "V03", "V03")
PHASE_ATOM_INDEXES = (0, 0, 1, 2, 2, 2)


class RearVerticalAtomicPreview(QWidget):
    """Transparent always-on-top complete rear-jump preview."""

    def __init__(self, scale: float = 1.0) -> None:
        super().__init__()
        self._scale = scale
        self._frames = REAR_VERTICAL_ATOMS[3].frames
        self._frame_index = 0
        self._pixmaps = tuple(self._pixmap(frame) for frame in self._frames)
        max_lift = round(max(frame.lift for frame in self._frames) * scale)
        max_height = max(pixmap.height() for pixmap in self._pixmaps)
        width = max(pixmap.width() for pixmap in self._pixmaps) + 20
        height = max_height + max_lift + 36

        self.setWindowTitle("Mint Companion — 9/15 Rear Vertical Atoms")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setFixedSize(width, height)
        self._image = QLabel(self)
        self._image.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._caption = QLabel(self)
        self._caption.setStyleSheet(
            "color: white; background: rgba(0, 0, 0, 165);"
            "padding: 5px 9px; border-radius: 8px; font-size: 14px;"
        )
        self._caption.move(8, 8)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._advance)
        self._show_frame()

    def _pixmap(self, frame) -> QPixmap:
        image = load_cropped_frame(frame)
        pixmap = QPixmap.fromImage(ImageQt(image))
        return pixmap.scaledToWidth(
            round(frame.width * self._scale),
            Qt.TransformationMode.SmoothTransformation,
        )

    def _show_frame(self) -> None:
        frame = self._frames[self._frame_index]
        pixmap = self._pixmaps[self._frame_index]
        self._image.setPixmap(pixmap)
        self._image.resize(pixmap.size())
        x = (self.width() - pixmap.width()) // 2
        ground_y = self.height() - 8
        y = ground_y - pixmap.height() - round(frame.lift * self._scale)
        self._image.move(x, y)
        phase = REAR_VERTICAL_ATOMS[PHASE_ATOM_INDEXES[self._frame_index]]
        self._caption.setText(f"9/15  {PHASE_IDS[self._frame_index]}  {phase.label}")
        self._caption.adjustSize()
        self._timer.start(frame.duration_ms)

    def _advance(self) -> None:
        self._frame_index = (self._frame_index + 1) % len(self._frames)
        self._show_frame()

    def move_to_bottom_right(self) -> None:
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        self.move(area.right() - self.width() - 12, area.bottom() - self.height() + 1)

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.RightButton:
            self.close()
        event.accept()


def main() -> None:
    application = QApplication(sys.argv)
    window = RearVerticalAtomicPreview()
    window.move_to_bottom_right()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
