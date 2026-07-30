"""Display the composed character as a static desktop pet."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL.ImageQt import ImageQt
from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QMouseEvent, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QWidget

from desktop_pet.character import Character

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CHARACTER = PROJECT_ROOT / "characters" / "companion_v1" / "character.json"


class PetWindow(QWidget):
    """Transparent, draggable, always-on-top character window."""

    def __init__(self, character: Character, scale: float = 0.55) -> None:
        super().__init__()
        if scale <= 0:
            raise ValueError("scale must be greater than zero")

        self._drag_offset: QPoint | None = None
        image = character.render()
        pixmap = QPixmap.fromImage(ImageQt(image))
        size = pixmap.size() * scale
        pixmap = pixmap.scaled(
            size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        self.setWindowTitle(character.name)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setFixedSize(pixmap.size())
        label = QLabel(self)
        label.setPixmap(pixmap)
        label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        label.resize(pixmap.size())

    def move_to_bottom_right(self) -> None:
        """Place the pet in the current screen's available bottom-right corner."""
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        self.move(area.right() - self.width() - 16, area.bottom() - self.height() - 16)

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        """Begin dragging or close on right click."""
        if event.button() == Qt.MouseButton.RightButton:
            self.close()
        elif event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
        event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        """Move the window while the left button is held."""
        if self._drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_offset)
        event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        """Finish dragging."""
        self._drag_offset = None
        event.accept()


def build_parser() -> argparse.ArgumentParser:
    """Build the desktop-pet command-line parser."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--character", type=Path, default=DEFAULT_CHARACTER)
    parser.add_argument("--scale", type=float, default=0.55)
    return parser


def main() -> None:
    """Launch the desktop pet."""
    args = build_parser().parse_args()
    application = QApplication(sys.argv)
    window = PetWindow(Character.load(args.character), args.scale)
    window.move_to_bottom_right()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
