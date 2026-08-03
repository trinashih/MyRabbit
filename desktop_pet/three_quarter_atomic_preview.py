"""Preview the 12 approved three-quarter atomic expressions on the desktop."""

from __future__ import annotations

import argparse
import sys

from PIL.ImageQt import ImageQt
from PySide6.QtCore import QPoint, QTimer, Qt
from PySide6.QtGui import QColor, QFont, QKeyEvent, QMouseEvent, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QWidget

from desktop_pet.three_quarter_atomic import (
    THREE_QUARTER_ATOMS,
    ThreeQuarterAtom,
    ThreeQuarterAtomicRenderer,
)


class ThreeQuarterAtomicPreview(QWidget):
    """Transparent desktop QA window for milestone 3/15."""

    def __init__(self, scale: float = 0.55, auto_cycle: bool = True) -> None:
        super().__init__()
        if scale <= 0:
            raise ValueError("scale must be greater than zero")
        self._scale = scale
        self._renderer = ThreeQuarterAtomicRenderer()
        self._index = 0
        self._drag_offset: QPoint | None = None
        self._pixmap = QPixmap()
        self.setWindowTitle("Mint Companion - Three-quarter Atoms 3/15")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setFixedSize(round(800 * scale), round(900 * scale))
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.next_atom)
        if auto_cycle:
            self._timer.start(1800)
        self._render_current()

    @property
    def atom(self) -> ThreeQuarterAtom:
        return THREE_QUARTER_ATOMS[self._index]

    def _render_current(self) -> None:
        source = QPixmap.fromImage(ImageQt(self._renderer.render(self.atom)))
        self._pixmap = source.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.update()

    def next_atom(self) -> None:
        self._index = (self._index + 1) % len(THREE_QUARTER_ATOMS)
        self._render_current()

    def previous_atom(self) -> None:
        self._index = (self._index - 1) % len(THREE_QUARTER_ATOMS)
        self._render_current()

    def paintEvent(self, _event: object) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.drawPixmap(0, 0, self._pixmap)
        label = f"3/15  {self.atom.atom_id}  {self.atom.label}"
        painter.setFont(QFont("Segoe UI", max(8, round(12 * self._scale))))
        metrics = painter.fontMetrics()
        width = metrics.horizontalAdvance(label) + 18
        height = metrics.height() + 10
        x = (self.width() - width) // 2
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(20, 26, 28, 185))
        painter.drawRoundedRect(x, 5, width, height, 8, 8)
        painter.setPen(QColor(245, 250, 246))
        painter.drawText(x + 9, 5, width - 18, height, Qt.AlignmentFlag.AlignCenter, label)

    def move_to_bottom_right(self) -> None:
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        self.move(area.right() - self.width() - 18, area.bottom() - self.height() + 1)

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802
        if event.key() in {Qt.Key.Key_Right, Qt.Key.Key_Down}:
            self.next_atom()
        elif event.key() in {Qt.Key.Key_Left, Qt.Key.Key_Up}:
            self.previous_atom()
        elif event.key() == Qt.Key.Key_Space:
            if self._timer.isActive():
                self._timer.stop()
            else:
                self._timer.start(1800)
        elif event.key() == Qt.Key.Key_Escape:
            self.close()
        event.accept()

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
    parser.add_argument("--no-auto-cycle", action="store_true")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    application = QApplication(sys.argv)
    window = ThreeQuarterAtomicPreview(args.scale, not args.no_auto_cycle)
    window.move_to_bottom_right()
    window.show()
    window.activateWindow()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
