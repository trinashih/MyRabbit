"""Preview the approved D01-D06 front-fall atom chain on the desktop."""

from __future__ import annotations

import sys

from PIL.ImageQt import ImageQt
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QMouseEvent, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QWidget

from desktop_pet.front_fall_atomic import FRONT_FALL_ATOMS, load_cropped_frame


PHASE_IDS = ("D01", "D02", "D02", "D03", "D03", "D04 / D06")
PHASE_ATOM_INDEXES = (0, 1, 1, 2, 2, 3)


class FrontFallAtomicPreview(QWidget):
    """Full-height transparent lane showing the complete approved fall."""

    def __init__(self, reference_width: int = 430) -> None:
        super().__init__()
        complete = FRONT_FALL_ATOMS[4]
        self._frames = complete.frames
        self._frame_index = 0
        contact = load_cropped_frame(self._frames[3])
        scale = reference_width / contact.width
        self._pixmaps = tuple(
            self._pixmap(frame, scale) for frame in self._frames
        )
        screen = QApplication.primaryScreen()
        height = screen.availableGeometry().height() if screen else 900
        width = max(pixmap.width() for pixmap in self._pixmaps) + 24

        self.setWindowTitle("Mint Companion — 8/15 Front Fall Atoms")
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

    @staticmethod
    def _pixmap(frame, scale: float) -> QPixmap:
        image = load_cropped_frame(frame)
        pixmap = QPixmap.fromImage(ImageQt(image))
        return pixmap.scaled(
            round(image.width * scale),
            round(image.height * scale),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    def _show_frame(self) -> None:
        frame = self._frames[self._frame_index]
        pixmap = self._pixmaps[self._frame_index]
        self._image.setPixmap(pixmap)
        self._image.resize(pixmap.size())
        x = (self.width() - pixmap.width()) // 2
        start_y = 8
        ground_y = self.height() - 8
        final_y = ground_y - pixmap.height()
        y = round(start_y + (final_y - start_y) * frame.fall_progress)
        self._image.move(x, y)
        self._caption.setText(
            f"8/15  {PHASE_IDS[self._frame_index]}  "
            f"{FRONT_FALL_ATOMS[PHASE_ATOM_INDEXES[self._frame_index]].label}"
        )
        self._caption.adjustSize()
        self._timer.start(frame.duration_ms)

    def _advance(self) -> None:
        self._frame_index = (self._frame_index + 1) % len(self._frames)
        self._show_frame()

    def move_to_right(self) -> None:
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        self.move(area.right() - self.width() - 12, area.top())

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.RightButton:
            self.close()
        event.accept()


def main() -> None:
    application = QApplication(sys.argv)
    window = FrontFallAtomicPreview()
    window.move_to_right()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
