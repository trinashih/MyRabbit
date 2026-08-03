"""Cross-group desktop preview driven by the unified 15/15 state machine."""

from __future__ import annotations

import sys
from dataclasses import dataclass

from PIL import Image
from PIL.ImageQt import ImageQt
from PySide6.QtCore import QPoint, QTimer, Qt
from PySide6.QtGui import QMouseEvent, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QWidget

from desktop_pet.behavior_state_machine import BehaviorStateMachine
from desktop_pet.character import Character
from desktop_pet.front_atomic import FRONT_ATOMS, FrontAtomicRenderer
from desktop_pet.front_fall_atomic import FRONT_FALL_ATOMS, load_cropped_frame
from desktop_pet.ground_atomic import GROUND_ATOMS, GroundAtomicRenderer
from desktop_pet.holding_atomic import HOLDING_ATOMS, HoldingAtomicRenderer
from desktop_pet.platform_atomic import PLATFORM_ATOMS, render_without_preview_guide
from desktop_pet.prop_interaction_atomic import (
    PROP_INTERACTION_ATOMS,
    render_key_pose_for_prop,
)


CANVAS_SIZE = (620, 650)
TARGET_HEIGHT = 430


@dataclass(frozen=True)
class PreviewFrame:
    """One visible frame and the atom recorded by the state machine."""

    atom_id: str
    image: Image.Image
    duration_ms: int
    fall_progress: float | None = None


def _crop(image: Image.Image) -> Image.Image:
    bounds = image.getchannel("A").getbbox()
    if bounds is None:
        raise ValueError("Unified preview received a blank frame")
    return image.crop(bounds)


def _build_frames() -> tuple[PreviewFrame, ...]:
    frames: list[PreviewFrame] = []
    front = FrontAtomicRenderer().render(FRONT_ATOMS[0])
    frames.append(PreviewFrame("F01", front, 900))

    ground_renderer = GroundAtomicRenderer()
    for atom_id, repeat in (("M01", 1), ("M03", 2), ("M07", 1)):
        atom = next(item for item in GROUND_ATOMS if item.atom_id == atom_id)
        for _ in range(repeat):
            for index, duration in enumerate(atom.frame_ms):
                frames.append(
                    PreviewFrame(
                        atom_id,
                        ground_renderer.render(atom, index),
                        duration,
                    )
                )

    for atom_id, duration in (
        ("O01", 650),
        ("O06", 300),
        ("O07", 300),
    ):
        atom = next(
            item for item in PROP_INTERACTION_ATOMS if item.atom_id == atom_id
        )
        assert atom.pose_path is not None
        frames.append(
            PreviewFrame(
                atom_id,
                render_key_pose_for_prop(atom.pose_path, "carrot"),
                duration,
            )
        )
    carrot_hold = next(item for item in HOLDING_ATOMS if item.atom_id == "H07")
    frames.append(
        PreviewFrame("H07", HoldingAtomicRenderer().render(carrot_hold), 900)
    )
    for atom_id, duration in (("O10", 300), ("O11", 300)):
        atom = next(
            item for item in PROP_INTERACTION_ATOMS if item.atom_id == atom_id
        )
        assert atom.pose_path is not None
        frames.append(
            PreviewFrame(
                atom_id,
                render_key_pose_for_prop(atom.pose_path, "carrot"),
                duration,
            )
        )

    platform = next(item for item in PLATFORM_ATOMS if item.atom_id == "P11")
    platform_image = render_without_preview_guide(platform.pose_paths[0])
    frames.append(PreviewFrame("P11", platform_image, 900))
    frames.append(PreviewFrame("P17", platform_image, 350))

    complete_fall = next(item for item in FRONT_FALL_ATOMS if item.atom_id == "D05")
    for frame in complete_fall.frames:
        frames.append(
            PreviewFrame(
                "D05",
                load_cropped_frame(frame),
                frame.duration_ms,
                frame.fall_progress,
            )
        )
    frames.append(PreviewFrame("F01", front, 1000))
    return tuple(frames)


class UnifiedRuntimePreview(QWidget):
    """Draggable cross-group QA preview with one live behavior machine."""

    def __init__(self) -> None:
        super().__init__()
        self._frames = _build_frames()
        self._index = 0
        self._drag_offset: QPoint | None = None
        self._machine = BehaviorStateMachine()

        self.setWindowTitle("Mint Companion - 15/15 Unified Runtime")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setFixedSize(*CANVAS_SIZE)
        self._image = QLabel(self)
        self._image.resize(self.size())
        self._caption = QLabel(self)
        self._caption.setStyleSheet(
            "color: white; background: rgba(0,0,0,175); padding: 5px 9px;"
            "border-radius: 8px; font-size: 14px;"
        )
        self._caption.move(8, 8)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._advance)
        self._show_frame()

    def _pixmap(self, frame: PreviewFrame) -> QPixmap:
        image = _crop(frame.image)
        scale = min(
            TARGET_HEIGHT / image.height,
            (CANVAS_SIZE[0] - 30) / image.width,
        )
        size = (
            max(1, round(image.width * scale)),
            max(1, round(image.height * scale)),
        )
        pixmap = QPixmap.fromImage(ImageQt(image)).scaled(
            *size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        canvas = QPixmap(*CANVAS_SIZE)
        canvas.fill(Qt.GlobalColor.transparent)
        x = (CANVAS_SIZE[0] - pixmap.width()) // 2
        if frame.fall_progress is None:
            y = CANVAS_SIZE[1] - pixmap.height() - 8
        else:
            travel = max(0, CANVAS_SIZE[1] - pixmap.height() - 16)
            y = 8 + round(travel * frame.fall_progress)
        from PySide6.QtGui import QPainter

        painter = QPainter(canvas)
        painter.drawPixmap(x, y, pixmap)
        painter.end()
        return canvas

    def _show_frame(self) -> None:
        frame = self._frames[self._index]
        self._machine.request(frame.atom_id, 20, force=True)
        self._image.setPixmap(self._pixmap(frame))
        self._caption.setText(
            f"15/15  {frame.atom_id}  {self._machine.current_atom}"
        )
        self._caption.adjustSize()
        self._timer.start(frame.duration_ms)

    def _advance(self) -> None:
        self._index = (self._index + 1) % len(self._frames)
        self._show_frame()

    def move_to_ground_center(self) -> None:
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
            self._timer.stop()
            self._machine.user_drag()
            self._drag_offset = (
                event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            )
            self._caption.setText("15/15  C01  user drag interrupt")
            self._caption.adjustSize()
        event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if self._drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_offset)
        event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        self._drag_offset = None
        self._machine.request("F01", 100, force=True)
        self._show_frame()
        event.accept()


def main() -> None:
    application = QApplication(sys.argv)
    window = UnifiedRuntimePreview()
    window.move_to_ground_center()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
