"""Main application window for the Filter Counter app."""

from PyQt5.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ui.history_window import HistoryWindow
from ui.widgets.image_viewer import ImageViewer


class MainWindow(QMainWindow):
    """Main window of the Filter Counter application."""

    def __init__(self) -> None:
        """Initialize the main window and build its UI."""
        super().__init__()
        self.setWindowTitle("Filter Counter v1.0")
        self.setMinimumSize(1024, 768)

        self.history_window: HistoryWindow | None = None

        self.image_viewer = ImageViewer()

        self.result_label = QLabel("Jumlah Filter: -")

        self.open_button = QPushButton("Buka Foto")
        self.open_button.clicked.connect(self.open_photo)

        self.count_button = QPushButton("Hitung")
        self.count_button.setEnabled(False)

        self.history_button = QPushButton("Riwayat")
        self.history_button.clicked.connect(self.show_history)

        self.export_button = QPushButton("Export CSV")

        button_row = QHBoxLayout()
        button_row.addWidget(self.open_button)
        button_row.addWidget(self.count_button)
        button_row.addWidget(self.history_button)
        button_row.addWidget(self.export_button)

        layout = QVBoxLayout()
        layout.addLayout(button_row)
        layout.addWidget(self.image_viewer)
        layout.addWidget(self.result_label)

        central_widget = QWidget()
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)

        self.statusBar().showMessage("Siap")

    def open_photo(self) -> None:
        """Open a file dialog to select a photo and display it."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Buka Foto", "", "Gambar (*.jpg *.jpeg *.png)"
        )
        if not file_path:
            return

        self.image_viewer.set_image_from_path(file_path)
        self.count_button.setEnabled(True)
        self.statusBar().showMessage(f"Foto dimuat: {file_path}")

    def show_history(self) -> None:
        """Open the history window."""
        if self.history_window is None:
            self.history_window = HistoryWindow()
        self.history_window.load_records()
        self.history_window.show()
