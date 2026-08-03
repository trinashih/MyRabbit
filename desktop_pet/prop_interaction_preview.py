"""Preview the generic pickup sequence with every approved prop."""

from __future__ import annotations

import sys

from PIL.ImageQt import ImageQt
from PySide6.QtCore import QPoint, QTimer, Qt
from PySide6.QtGui import QMouseEvent, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QWidget

from desktop_pet.character import Character
from desktop_pet.holding_atomic import HOLDING_ATOMS
from desktop_pet.prop_interaction_atomic import (
    PROP_FILE_BY_ID,
    PROP_HOLD_MAP,
    PROP_INTERACTION_ATOMS,
    render_key_pose_for_prop,
)


STAGES = (0, 5, 6, 7, 9, 10)
STAGE_MS = (650, 260, 260, 850, 230, 230)
HOLDING_BY_ID = {atom.atom_id: atom for atom in HOLDING_ATOMS}


class PropInteractionPreview(QWidget):
    """Draggable carousel through six props and their generic key poses."""

    def __init__(self, scale: float = 0.55) -> None:
        super().__init__()
        self._props = tuple(PROP_FILE_BY_ID)
        self._prop_index = 0
        self._stage_index = 0
        self._drag_offset: QPoint | None = None
        self._scale = scale
        self.setWindowTitle("Mint Companion — 13/15 Generic Prop Interaction")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setFixedSize(round(800 * scale), round(900 * scale))
        self._image = QLabel(self)
        self._image.resize(self.size())
        self._caption = QLabel(self)
        self._caption.setStyleSheet(
            "color: white; background: rgba(0,0,0,165); padding: 5px 9px;"
            "border-radius: 8px; font-size: 14px;"
        )
        self._caption.move(8, 8)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._advance)
        self._show()

    def _render(self):
        prop_id = self._props[self._prop_index]
        atom = PROP_INTERACTION_ATOMS[STAGES[self._stage_index]]
        if atom.atom_id == "O08":
            hold = HOLDING_BY_ID[PROP_HOLD_MAP[prop_id]]
            return Character.load(hold.pose_path).render().convert("RGBA")
        assert atom.pose_path is not None
        return render_key_pose_for_prop(atom.pose_path, prop_id)

    def _show(self) -> None:
        prop_id = self._props[self._prop_index]
        atom = PROP_INTERACTION_ATOMS[STAGES[self._stage_index]]
        pixmap = QPixmap.fromImage(ImageQt(self._render())).scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self._image.setPixmap(pixmap)
        self._caption.setText(f"13/15  {prop_id}  ·  {atom.atom_id}  {atom.label}")
        self._caption.adjustSize()
        self._timer.start(STAGE_MS[self._stage_index])

    def _advance(self) -> None:
        self._stage_index += 1
        if self._stage_index >= len(STAGES):
            self._stage_index = 0
            self._prop_index = (self._prop_index + 1) % len(self._props)
        self._show()

    def move_to_center(self) -> None:
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        self.move(area.center().x() - self.width() // 2, area.bottom() - self.height() + 1)

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.RightButton:
            self.close()
        elif event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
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
    window = PropInteractionPreview()
    window.move_to_center()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
