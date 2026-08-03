"""Preview all ground-locomotion atoms M01-M12 on the desktop."""

from __future__ import annotations

import sys

from PIL.ImageQt import ImageQt
from PySide6.QtCore import QPoint, QTimer, Qt
from PySide6.QtGui import QColor, QFont, QMouseEvent, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QWidget

from desktop_pet.ground_atomic import (
    GROUND_ATOMS,
    GROUND_EXPRESSIONS,
    GroundAtom,
    GroundAtomicRenderer,
)


class GroundAtomicPreview(QWidget):
    """Transparent desktop QA player for milestone 6/15."""

    def __init__(self, scale: float = 0.55) -> None:
        super().__init__()
        self._scale = scale
        self._renderer = GroundAtomicRenderer()
        self._atom_index = 0
        self._frame_index = 0
        self._cycles = 0
        self._expression_index = 0
        self._expressions = tuple(GROUND_EXPRESSIONS)
        self._drag_offset: QPoint | None = None
        self._pixmap = QPixmap()
        self.setWindowTitle("Mint Companion - Ground Atoms 6/15")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        side = round(900 * scale)
        self.setFixedSize(side, side)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._advance)
        self._render()

    @property
    def atom(self) -> GroundAtom:
        return GROUND_ATOMS[self._atom_index]

    @property
    def expression(self) -> str:
        return self._expressions[self._expression_index]

    def _preview_cycles(self) -> int:
        if self.atom.atom_type in {"loop", "travel"}:
            return 2
        return self.atom.cycles_in_preview

    def _render(self) -> None:
        image = self._renderer.render(
            self.atom,
            self._frame_index,
            expression=self.expression,
        )
        source = QPixmap.fromImage(ImageQt(image))
        self._pixmap = source.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.update()
        self._timer.start(self.atom.frame_ms[self._frame_index])

    def _apply_motion(self) -> None:
        delta = self.atom.delta_x[self._frame_index]
        if delta == 0:
            return
        screen = QApplication.screenAt(self.frameGeometry().center()) or self.screen()
        if screen is None:
            return
        area = screen.availableGeometry()
        left = area.left()
        right = area.right() - self.width() + 1
        self.move(min(right, max(left, self.x() + delta)), self.y())

    def _advance(self) -> None:
        self._apply_motion()
        self._frame_index += 1
        if self._frame_index >= len(self.atom.pose_paths):
            self._frame_index = 0
            self._cycles += 1
            if self._cycles >= self._preview_cycles():
                self._atom_index = (self._atom_index + 1) % len(GROUND_ATOMS)
                self._expression_index = (
                    self._expression_index + 1
                ) % len(self._expressions)
                self._cycles = 0
        self._render()

    def paintEvent(self, _event: object) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.drawPixmap(0, 0, self._pixmap)
        expression_label = str(
            GROUND_EXPRESSIONS[self.expression]["label"]["zh_TW"]
        )
        label = (
            f"6/15  {self.atom.atom_id}  {self.atom.label}"
            f"  ·  {expression_label}"
        )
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

    def move_to_ground_center(self) -> None:
        """Place the preview on the current screen's available ground."""
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        self.move(
            area.left() + (area.width() - self.width()) // 2,
            area.bottom() - self.height() + 1,
        )

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.RightButton:
            self.close()
        elif event.button() == Qt.MouseButton.LeftButton:
            self._timer.stop()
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
        self._timer.start(self.atom.frame_ms[self._frame_index])
        event.accept()


def main() -> None:
    application = QApplication(sys.argv)
    window = GroundAtomicPreview()
    window.move_to_ground_center()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
