"""Cycle through all seven approved holding atoms."""

from __future__ import annotations

import sys

from PIL.ImageQt import ImageQt
from PySide6.QtCore import QPoint, QTimer, Qt
from PySide6.QtGui import QMouseEvent, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QWidget

from desktop_pet.holding_atomic import HOLDING_ATOMS, HoldingAtomicRenderer


class HoldingAtomicPreview(QWidget):
    """Transparent desktop carousel for H01-H07."""

    def __init__(self, scale: float = 0.55) -> None:
        super().__init__()
        self._renderer = HoldingAtomicRenderer()
        self._index = 0
        self._scale = scale
        self._drag_offset: QPoint | None = None
        self.setWindowTitle("Mint Companion — 12/15 Holding Atoms")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setFixedSize(round(800 * scale), round(900 * scale))
        self._image = QLabel(self)
        self._image.resize(self.size())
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
        self._show_atom()

    def _show_atom(self) -> None:
        atom = HOLDING_ATOMS[self._index]
        image = self._renderer.render(atom)
        pixmap = QPixmap.fromImage(ImageQt(image)).scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self._image.setPixmap(pixmap)
        self._caption.setText(f"12/15  {atom.atom_id}  {atom.label}")
        self._caption.adjustSize()
        self._timer.start(1250)

    def _advance(self) -> None:
        self._index = (self._index + 1) % len(HOLDING_ATOMS)
        self._show_atom()

    def move_to_center(self) -> None:
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        self.move(
            area.center().x() - self.width() // 2,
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


def main() -> None:
    application = QApplication(sys.argv)
    window = HoldingAtomicPreview()
    window.move_to_center()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
