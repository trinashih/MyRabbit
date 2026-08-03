"""Preview the five rear-view atoms on the desktop."""

from __future__ import annotations

import sys

from PIL.ImageQt import ImageQt
from PySide6.QtCore import QPoint, QTimer, Qt
from PySide6.QtGui import QColor, QFont, QMouseEvent, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QWidget

from desktop_pet.rear_atomic import REAR_ATOMS, RearAtom, RearAtomicRenderer


class RearAtomicPreview(QWidget):
    """Transparent desktop QA window for milestone 4/15."""

    def __init__(self, scale: float = 0.55) -> None:
        super().__init__()
        self._scale = scale
        self._renderer = RearAtomicRenderer()
        self._atom_index = 0
        self._frame_index = 0
        self._drag_offset: QPoint | None = None
        self._pixmap = QPixmap()
        self.setWindowTitle("Mint Companion - Rear Atoms 4/15")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setFixedSize(round(800 * scale), round(900 * scale))
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._advance)
        self._schedule()
        self._render()

    @property
    def atom(self) -> RearAtom:
        return REAR_ATOMS[self._atom_index]

    def _schedule(self) -> None:
        self._timer.start(self.atom.frame_ms)

    def _render(self) -> None:
        image = self._renderer.render(self.atom, self._frame_index)
        source = QPixmap.fromImage(ImageQt(image))
        self._pixmap = source.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.update()

    def _advance(self) -> None:
        self._frame_index += 1
        if self._frame_index >= len(self.atom.pose_paths):
            self._atom_index = (self._atom_index + 1) % len(REAR_ATOMS)
            self._frame_index = 0
            self._schedule()
        self._render()

    def paintEvent(self, _event: object) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.drawPixmap(0, 0, self._pixmap)
        label = f"4/15  {self.atom.atom_id}  {self.atom.label}"
        painter.setFont(QFont("Segoe UI", max(8, round(12 * self._scale))))
        metrics = painter.fontMetrics()
        width = metrics.horizontalAdvance(label) + 18
        height = metrics.height() + 10
        x = (self.width() - width) // 2
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(20, 26, 28, 185))
        painter.drawRoundedRect(x, 5, width, height, 8, 8)
        painter.setPen(QColor(245, 250, 246))
        painter.drawText(x, 5, width, height, Qt.AlignmentFlag.AlignCenter, label)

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


def main() -> None:
    application = QApplication(sys.argv)
    window = RearAtomicPreview()
    screen = application.primaryScreen()
    if screen is not None:
        area = screen.availableGeometry()
        window.move(
            area.right() - window.width() - 18,
            area.bottom() - window.height() + 1,
        )
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
