"""Cycle through all eight side-jump atoms in a desktop preview."""

from __future__ import annotations

import sys

from PIL.ImageQt import ImageQt
from PySide6.QtCore import QPoint, QTimer, Qt
from PySide6.QtGui import QMouseEvent, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QWidget

from desktop_pet.side_jump_atomic import (
    SIDE_JUMP_ATOMS,
    SIDE_JUMP_EXPRESSIONS,
    SideJumpAtomicRenderer,
)


class SideJumpAtomicPreview(QWidget):
    """Transparent always-on-top visual QA for J01-J08."""

    def __init__(self, scale: float = 0.48) -> None:
        super().__init__()
        self._scale = scale
        self._renderer = SideJumpAtomicRenderer()
        self._atom_index = 0
        self._frame_index = 0
        self._expression_index = 0
        self._expressions = tuple(SIDE_JUMP_EXPRESSIONS)
        self._origin = QPoint()
        self._drag_offset: QPoint | None = None

        self.setWindowTitle("Mint Companion — 7/15 Side Jump Atoms")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        side = round(900 * scale)
        self.setFixedSize(side, side)
        self._image = QLabel(self)
        self._image.resize(self.size())
        self._image.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._caption = QLabel(self)
        self._caption.setStyleSheet(
            "color: white; background: rgba(0, 0, 0, 155);"
            "padding: 5px 9px; border-radius: 8px; font-size: 14px;"
        )
        self._caption.move(8, 8)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._advance)
        self._show_frame()

    @property
    def atom(self):
        return SIDE_JUMP_ATOMS[self._atom_index]

    @property
    def expression(self) -> str:
        return self._expressions[self._expression_index]

    def _show_frame(self) -> None:
        image = self._renderer.render(
            self.atom,
            self._frame_index,
            expression=self.expression,
        )
        pixmap = QPixmap.fromImage(ImageQt(image)).scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self._image.setPixmap(pixmap)
        self._caption.setText(
            f"7/15  {self.atom.atom_id}  {self.atom.label}  ·  {self.expression}"
        )
        self._caption.adjustSize()
        self._timer.start(self.atom.frame_ms[self._frame_index])

    def _advance(self) -> None:
        old_atom = self.atom
        self._frame_index += 1
        if self._frame_index >= len(old_atom.pose_paths):
            self.move(self._origin)
            self._frame_index = 0
            self._atom_index = (self._atom_index + 1) % len(SIDE_JUMP_ATOMS)
            self._expression_index = (
                self._expression_index + 1
            ) % len(self._expressions)
        x = round(self.atom.offset_x[self._frame_index] * self._scale)
        y = round(self.atom.offset_y[self._frame_index] * self._scale)
        self.move(self._origin + QPoint(x, y))
        self._show_frame()

    def move_to_center(self) -> None:
        """Place the preview near the center while leaving trajectory room."""
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        x = area.center().x() - self.width() // 2
        y = area.bottom() - self.height() - 24
        self.move(x, y)
        self._origin = self.pos()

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
            x = round(self.atom.offset_x[self._frame_index] * self._scale)
            y = round(self.atom.offset_y[self._frame_index] * self._scale)
            self._origin = self.pos() - QPoint(x, y)
        event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        self._drag_offset = None
        event.accept()


def main() -> None:
    application = QApplication(sys.argv)
    window = SideJumpAtomicPreview()
    window.move_to_center()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
