"""Cycle through P01-P17 platform atoms in a desktop preview."""

from __future__ import annotations

import sys

from PIL.ImageQt import ImageQt
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QMouseEvent, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QWidget

from desktop_pet.character import Character
from desktop_pet.platform_atomic import PLATFORM_ATOMS


class PlatformAtomicPreview(QWidget):
    """Transparent QA carousel for climb, peek, and platform-life states."""

    def __init__(self) -> None:
        super().__init__()
        self._atom_index = 0
        self._pose_index = 0
        self.setWindowTitle("Mint Companion — 10/15 Platform Atoms")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setFixedSize(720, 650)
        self._image = QLabel(self)
        self._image.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._image.setGeometry(10, 44, 700, 596)
        self._caption = QLabel(self)
        self._caption.setStyleSheet(
            "color: white; background: rgba(0, 0, 0, 165);"
            "padding: 5px 9px; border-radius: 8px; font-size: 14px;"
        )
        self._caption.move(8, 8)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._advance)
        self._show_pose()

    @property
    def atom(self):
        return PLATFORM_ATOMS[self._atom_index]

    @staticmethod
    def _render_pose(path) -> QPixmap:
        image = Character.load(path).render().convert("RGBA")
        bounds = image.getchannel("A").getbbox()
        if bounds is None:
            raise ValueError(f"Platform preview pose has no visible pixels: {path}")
        image = image.crop(bounds)
        pixmap = QPixmap.fromImage(ImageQt(image))
        # All five climb drafts share one coordinate system even though their
        # safety canvases differ. Preserve that scale instead of fitting each
        # crop independently; only shrink further if a wide pose cannot fit.
        scale = min(0.42, 680 / image.width, 570 / image.height)
        return pixmap.scaled(
            round(image.width * scale),
            round(image.height * scale),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    def _show_pose(self) -> None:
        path = self.atom.pose_paths[self._pose_index]
        self._image.setPixmap(self._render_pose(path))
        self._caption.setText(f"10/15  {self.atom.atom_id}  {self.atom.label}")
        self._caption.adjustSize()
        duration = 420 if len(self.atom.pose_paths) > 1 else 1050
        self._timer.start(duration)
        self.update()

    def _advance(self) -> None:
        self._pose_index += 1
        if self._pose_index >= len(self.atom.pose_paths):
            self._pose_index = 0
            self._atom_index = (self._atom_index + 1) % len(PLATFORM_ATOMS)
        self._show_pose()

    def paintEvent(self, event) -> None:  # noqa: N802
        """Draw a neutral runtime ledge for poses without a preview guide."""
        super().paintEvent(event)
        if self.atom.atom_id != "P17":
            return
        painter = QPainter(self)
        painter.setPen(QPen(Qt.GlobalColor.white, 2))
        painter.drawLine(16, 615, self.width() - 16, 615)
        painter.end()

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
        event.accept()


def main() -> None:
    application = QApplication(sys.argv)
    window = PlatformAtomicPreview()
    window.move_to_center()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
