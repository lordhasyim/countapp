"""Custom widget for displaying images with automatic scaling."""

import numpy as np
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import QLabel


class ImageViewer(QLabel):
    """A QLabel subclass that displays images scaled to fit its size."""

    def __init__(self, parent=None) -> None:
        """Initialize the image viewer.

        Args:
            parent: Optional parent widget.
        """
        super().__init__(parent)
        self.setAlignment(Qt.AlignCenter)
        self.setMinimumSize(400, 300)
        self.setStyleSheet("background-color: #2b2b2b; border: 1px solid #555;")
        self.setText("Belum ada foto")
        self._pixmap: QPixmap | None = None

    def set_image_from_path(self, image_path: str) -> None:
        """Load and display an image from a file path.

        Args:
            image_path: Path to the image file.
        """
        pixmap = QPixmap(image_path)
        self._pixmap = pixmap
        self._update_display()

    def set_image_from_array(self, image: np.ndarray) -> None:
        """Display an image from a BGR numpy array (OpenCV format).

        Args:
            image: Image data as a numpy array in BGR channel order.
        """
        height, width, channels = image.shape
        bytes_per_line = channels * width
        rgb_image = np.ascontiguousarray(image[:, :, ::-1])
        qt_image = QImage(
            rgb_image.data, width, height, bytes_per_line, QImage.Format_RGB888
        )
        self._pixmap = QPixmap.fromImage(qt_image)
        self._update_display()

    def _update_display(self) -> None:
        """Scale and render the current pixmap to fit the widget."""
        if self._pixmap is None or self._pixmap.isNull():
            return
        scaled = self._pixmap.scaled(
            self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.setPixmap(scaled)

    def resizeEvent(self, event) -> None:
        """Rescale the displayed image when the widget is resized."""
        super().resizeEvent(event)
        self._update_display()
