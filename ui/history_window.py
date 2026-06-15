"""History window showing past count records."""

from PyQt5.QtWidgets import (
    QHBoxLayout,
    QHeaderView,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.database import get_all_counts


class HistoryWindow(QWidget):
    """Window displaying the history of filter count records."""

    def __init__(self, parent=None) -> None:
        """Initialize the history window.

        Args:
            parent: Optional parent widget.
        """
        super().__init__(parent)
        self.setWindowTitle("Riwayat Hitungan")
        self.setMinimumSize(640, 480)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Tanggal", "Foto", "Jumlah Filter"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)

        self.refresh_button = QPushButton("Muat Ulang")
        self.refresh_button.clicked.connect(self.load_records)

        button_row = QHBoxLayout()
        button_row.addStretch()
        button_row.addWidget(self.refresh_button)

        layout = QVBoxLayout()
        layout.addWidget(self.table)
        layout.addLayout(button_row)
        self.setLayout(layout)

        self.load_records()

    def load_records(self) -> None:
        """Load all count records from the database into the table."""
        records = get_all_counts()
        self.table.setRowCount(len(records))
        for row, record in enumerate(records):
            self.table.setItem(row, 0, QTableWidgetItem(str(record["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(str(record["created_at"])))
            self.table.setItem(row, 2, QTableWidgetItem(str(record["photo_path"])))
            self.table.setItem(row, 3, QTableWidgetItem(str(record["result"])))
