"""Preview front-facing atomic expressions and cursor tracking on the desktop."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL.ImageQt import ImageQt
from PySide6.QtCore import QPoint, QTimer, Qt
from PySide6.QtGui import QColor, QCursor, QFont, QKeyEvent, QMouseEvent, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QWidget

from desktop_pet.front_atomic import (
    CONTROL_DEMOS,
    FRONT_ATOMS,
    OUTPUT_CANVAS,
    FrontAtom,
    FrontAtomicRenderer,
    cursor_vector,
)


class FrontAtomicPreview(QWidget):
    """Transparent interactive preview for milestone 1/15."""

    def __init__(self, scale: float = 0.55, auto_cycle: bool = True) -> None:
        super().__init__()
        if scale <= 0:
            raise ValueError("scale must be greater than zero")
        self._scale = scale
        self._renderer = FrontAtomicRenderer()
        self._states = FRONT_ATOMS + CONTROL_DEMOS
        self._atom_index = 0
        self._auto_cycle = auto_cycle
        self._drag_offset: QPoint | None = None
        self._pixmap = QPixmap()

        self.setWindowTitle("Mint Companion - Front Atoms 1/15")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setFixedSize(
            round(OUTPUT_CANVAS[0] * scale),
            round(OUTPUT_CANVAS[1] * scale),
        )

        self._render_timer = QTimer(self)
        self._render_timer.timeout.connect(self._render_current)
        self._render_timer.start(40)

        self._cycle_timer = QTimer(self)
        self._cycle_timer.timeout.connect(self.next_atom)
        if self._auto_cycle:
            self._cycle_timer.start(1800)
        self._render_current()

    @property
    def atom(self) -> FrontAtom:
        return self._states[self._atom_index]

    def _gaze(self) -> tuple[float, float]:
        if not (self.atom.track_pupils or self.atom.track_head):
            return (0.0, 0.0)
        cursor = QCursor.pos()
        center = self.frameGeometry().center()
        return cursor_vector(cursor.x(), cursor.y(), center.x(), center.y())

    def _render_current(self) -> None:
        image = self._renderer.render(self.atom, gaze=self._gaze())
        source = QPixmap.fromImage(ImageQt(image))
        self._pixmap = source.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.update()

    def next_atom(self) -> None:
        self._atom_index = (self._atom_index + 1) % len(self._states)
        self._render_current()

    def previous_atom(self) -> None:
        self._atom_index = (self._atom_index - 1) % len(self._states)
        self._render_current()

    def paintEvent(self, _event: object) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.drawPixmap(0, 0, self._pixmap)

        label = f"1/15  {self.atom.atom_id}  {self.atom.label}"
        painter.setFont(QFont("Segoe UI", max(8, round(12 * self._scale))))
        metrics = painter.fontMetrics()
        width = metrics.horizontalAdvance(label) + 18
        height = metrics.height() + 10
        x = (self.width() - width) // 2
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(20, 26, 28, 185))
        painter.drawRoundedRect(x, 5, width, height, 8, 8)
        painter.setPen(QColor(245, 250, 246))
        painter.drawText(
            x + 9,
            5,
            width - 18,
            height,
            Qt.AlignmentFlag.AlignCenter,
            label,
        )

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
            self._auto_cycle = not self._auto_cycle
            if self._auto_cycle:
                self._cycle_timer.start(1800)
            else:
                self._cycle_timer.stop()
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
    window = FrontAtomicPreview(
        scale=args.scale,
        auto_cycle=not args.no_auto_cycle,
    )
    window.move_to_bottom_right()
    window.show()
    window.activateWindow()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
