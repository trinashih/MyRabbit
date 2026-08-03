"""Interactively swing the companion from its raised left ear."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

from PIL import Image
from PIL.ImageQt import ImageQt
from PySide6.QtCore import QPoint, QPointF, QTimer, Qt
from PySide6.QtGui import QCursor, QMouseEvent, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QWidget

from desktop_pet.character import Character


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_POSE = (
    PROJECT_ROOT
    / "characters"
    / "companion_v1"
    / "poses"
    / "ear_grab_left_angry_squeezed_preview.json"
)
FALL_DIR = (
    PROJECT_ROOT
    / "assets"
    / "parts"
    / "companion_v1"
    / "animations"
    / "front_fall"
)
FALL_FILES = (
    "frame_01_support_lost_v2_connected.png",
    "frame_02_headfirst_fall_v2_connected.png",
    "frame_03_preimpact_tuck_v2_connected.png",
    "frame_04_first_contact_v2_connected.png",
    "frame_05_max_squash_v2_connected.png",
    "frame_06_recovery_crown_scale_v5_connected.png",
)
IMPACT_DURATIONS_MS = (110, 230, 850)


class EarGrabPreview(QWidget):
    """Transparent spring pendulum anchored at the raised left-ear tip."""

    def __init__(self, scale: float = 0.55, pose: Path = DEFAULT_POSE) -> None:
        super().__init__()
        if scale <= 0:
            raise ValueError("scale must be greater than zero")

        image = Character.load(pose).render()
        source = QPixmap.fromImage(ImageQt(image))
        self._pixmap = source.scaled(
            source.size() * scale,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self._source_grab = self._load_grab_point(pose) * scale
        normal = Character.load(
            PROJECT_ROOT / "characters" / "companion_v1" / "character.json"
        ).render()
        normal_bounds = normal.getchannel("A").getbbox()
        if normal_bounds is None:
            raise ValueError("Normal front pose has no visible pixels")
        normal_cropped = normal.crop(normal_bounds)
        canonical_visible_width = round(normal_cropped.width * scale)
        fall_reference_width = self._visible_width(FALL_DIR / FALL_FILES[3])
        fall_scale = canonical_visible_width / fall_reference_width
        self._fall_pixmaps = tuple(
            self._load_cropped_pixmap(
                FALL_DIR / filename,
                fall_scale,
            )
            for filename in FALL_FILES
        )
        normal_pixmap = QPixmap.fromImage(ImageQt(normal_cropped))
        self._landed_pixmap = normal_pixmap.scaledToWidth(
            canonical_visible_width,
            Qt.TransformationMode.SmoothTransformation,
        )

        self._angle = 0.0
        self._angular_velocity = 0.0
        self._held = False
        self._grab_point = QPointF(450.0, 85.0)
        self._mode = "hanging"
        self._fall_velocity = 0.0
        self._fall_elapsed_ms = 0
        self._impact_index = 0
        self._impact_elapsed_ms = 0
        self._last_pivot_global: QPointF | None = None
        self._pivot_velocity = QPointF()

        # Screen-space physical-pendulum approximation. Angle and angular
        # velocity are radians and radians/second; the body hangs below the
        # grabbed ear tip. Pivot acceleration from mouse motion drives it.
        self._time_step = 0.016
        self._pendulum_length = 310.0
        self._gravity = 1550.0
        self._air_damping = 1.15

        self.setWindowTitle("Mint Companion — Left Ear Swing Preview")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setFixedSize(900, 900)

        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    @staticmethod
    def _load_grab_point(pose: Path) -> QPointF:
        data = json.loads(pose.read_text(encoding="utf-8"))
        anchors = data.get("anchors", {})
        point = anchors.get("left_ear_grab_point")
        if point is None:
            point = anchors.get("right_ear_grab_point")
        if not isinstance(point, list) or len(point) != 2:
            raise ValueError(f"Pose has no valid ear grab point: {pose}")
        return QPointF(float(point[0]), float(point[1]))

    @staticmethod
    def _visible_width(path: Path) -> int:
        with Image.open(path) as source:
            image = source.convert("RGBA")
        bounds = image.getchannel("A").getbbox()
        if bounds is None:
            raise ValueError(f"Fall frame has no visible pixels: {path}")
        return bounds[2] - bounds[0]

    @staticmethod
    def _load_cropped_pixmap(path: Path, scale: float) -> QPixmap:
        with Image.open(path) as source:
            image = source.convert("RGBA")
        bounds = image.getchannel("A").getbbox()
        if bounds is None:
            raise ValueError(f"Fall frame has no visible pixels: {path}")
        cropped = image.crop(bounds)
        pixmap = QPixmap.fromImage(ImageQt(cropped))
        return pixmap.scaled(
            round(cropped.width * scale),
            round(cropped.height * scale),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

    def paintEvent(self, _event: object) -> None:  # noqa: N802
        """Draw the entire character rotated around the fixed ear-tip point."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        if self._mode == "falling":
            pixmap = self._fall_pixmaps[self._current_fall_frame()]
            painter.drawPixmap((self.width() - pixmap.width()) // 2, 0, pixmap)
            return
        if self._mode == "impact":
            pixmap = self._fall_pixmaps[3 + self._impact_index]
            painter.drawPixmap((self.width() - pixmap.width()) // 2, 0, pixmap)
            return
        if self._mode == "landed":
            painter.drawPixmap(
                (self.width() - self._landed_pixmap.width()) // 2,
                0,
                self._landed_pixmap,
            )
            return
        painter.translate(self._grab_point)
        painter.rotate(math.degrees(self._angle))
        painter.translate(-self._source_grab)
        painter.drawPixmap(0, 0, self._pixmap)

    def _tick(self) -> None:
        if self._mode == "falling":
            self._tick_fall()
            self.update()
            return
        if self._mode == "impact":
            self._tick_impact()
            self.update()
            return
        if self._mode == "landed":
            return

        pivot_acceleration_x = 0.0
        if self._held:
            cursor = QPointF(QCursor.pos())
            self._move_grab_point_to(cursor.toPoint())
            if self._last_pivot_global is not None:
                velocity = (cursor - self._last_pivot_global) / self._time_step
                pivot_acceleration_x = (
                    velocity.x() - self._pivot_velocity.x()
                ) / self._time_step
                pivot_acceleration_x = max(
                    -18000.0,
                    min(18000.0, pivot_acceleration_x),
                )
                self._pivot_velocity = velocity
            self._last_pivot_global = cursor
        else:
            self._pivot_velocity *= 0.72

        gravity_term = -(self._gravity / self._pendulum_length) * math.sin(
            self._angle
        )
        pivot_drive = -(pivot_acceleration_x / self._pendulum_length) * math.cos(
            self._angle
        )
        damping = -self._air_damping * self._angular_velocity
        angular_acceleration = gravity_term + pivot_drive + damping
        self._angular_velocity += angular_acceleration * self._time_step
        self._angle += self._angular_velocity * self._time_step

        limit = math.radians(78.0)
        if self._angle > limit:
            self._angle = limit
            self._angular_velocity *= -0.22
        elif self._angle < -limit:
            self._angle = -limit
            self._angular_velocity *= -0.22

        if (
            not self._held
            and abs(self._angle) < math.radians(0.03)
            and abs(self._angular_velocity) < 0.003
        ):
            self._angle = 0.0
            self._angular_velocity = 0.0
        self.update()

    def _current_fall_frame(self) -> int:
        if self._fall_elapsed_ms < 130:
            return 0
        if self._fall_elapsed_ms < 300:
            return 1
        return 2

    def _tick_fall(self) -> None:
        self._fall_elapsed_ms += self._timer.interval()
        self._fall_velocity += 1900.0 * self._time_step
        next_y = self.y() + round(self._fall_velocity * self._time_step)

        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            self.move(self.x(), next_y)
            return
        area = screen.availableGeometry()
        contact = self._fall_pixmaps[3]
        landing_y = area.bottom() - contact.height() + 1
        if next_y < landing_y:
            self.move(self.x(), next_y)
            return

        self.move(self.x(), landing_y)
        self._mode = "impact"
        self._impact_index = 0
        self._impact_elapsed_ms = 0

    def _tick_impact(self) -> None:
        self._impact_elapsed_ms += self._timer.interval()
        if self._impact_elapsed_ms < IMPACT_DURATIONS_MS[self._impact_index]:
            return
        self._impact_elapsed_ms = 0
        if self._impact_index < 2:
            self._impact_index += 1
            pixmap = self._fall_pixmaps[3 + self._impact_index]
            screen = self.screen() or QApplication.primaryScreen()
            if screen is not None:
                ground = screen.availableGeometry().bottom() + 1
                self.move(self.x(), ground - pixmap.height())
            return

        self._mode = "landed"
        screen = self.screen() or QApplication.primaryScreen()
        if screen is not None:
            ground = screen.availableGeometry().bottom() + 1
            self.move(self.x(), ground - self._landed_pixmap.height())

    def _begin_release_fall(self) -> None:
        self._held = False
        self._last_pivot_global = None
        self._mode = "falling"
        self._fall_velocity = max(80.0, abs(self._angular_velocity) * 55.0)
        self._fall_elapsed_ms = 0

    def _begin_new_grab(self, global_point: QPoint) -> None:
        """Lift the landed companion back into the reusable ear-grab state."""
        self._mode = "hanging"
        self._held = True
        self._angle = 0.0
        self._angular_velocity = 0.0
        self._pivot_velocity = QPointF()
        self._last_pivot_global = QPointF(global_point)
        self._fall_velocity = 0.0
        self._fall_elapsed_ms = 0
        self._impact_index = 0
        self._impact_elapsed_ms = 0
        self._move_grab_point_to(global_point)
        self.update()

    def _move_grab_point_to(self, global_point: QPoint) -> None:
        top_left = global_point - self._grab_point.toPoint()
        self.move(top_left)

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        """Grab the raised ear, or close on right click."""
        if event.button() == Qt.MouseButton.RightButton:
            self.close()
        elif event.button() == Qt.MouseButton.LeftButton:
            global_point = event.globalPosition().toPoint()
            if self._mode == "landed":
                self._begin_new_grab(global_point)
                event.accept()
                return
            if self._mode != "hanging":
                event.accept()
                return
            self._held = True
            self._last_pivot_global = QPointF(global_point)
            self._pivot_velocity = QPointF()
            self._move_grab_point_to(global_point)
        event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        """Move the ear-tip anchor and add angular momentum."""
        if (
            self._mode == "hanging"
            and self._held
            and event.buttons() & Qt.MouseButton.LeftButton
        ):
            global_point = event.globalPosition().toPoint()
            self._move_grab_point_to(global_point)
        event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        """Release the ear and let the spring settle the character."""
        if event.button() == Qt.MouseButton.LeftButton and self._mode == "hanging":
            self._begin_release_fall()
        event.accept()

    def move_to_center(self) -> None:
        """Place the preview near the center of the active screen."""
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        self.move(
            area.center().x() - self.width() // 2,
            area.top() + 20,
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scale", type=float, default=0.55)
    parser.add_argument("--pose", type=Path, default=DEFAULT_POSE)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    application = QApplication(sys.argv)
    window = EarGrabPreview(scale=args.scale, pose=args.pose)
    window.move_to_center()
    window.show()
    raise SystemExit(application.exec())


if __name__ == "__main__":
    main()
