"""SQLite database operations for storing filter count records."""

import os
import sqlite3
from typing import Any


DB_PATH = os.path.join("data", "counts.db")


def init_db(db_path: str = DB_PATH) -> None:
    """Create the database file and the counts table if they do not exist.

    Args:
        db_path: Path to the SQLite database file.
    """
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    connection = sqlite3.connect(db_path)
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS counts (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
                photo_path  TEXT NOT NULL,
                result      INTEGER NOT NULL
            )
            """
        )
        connection.commit()
    finally:
        connection.close()


def save_count(photo_path: str, result: int, db_path: str = DB_PATH) -> int:
    """Insert a new count record into the database.

    Args:
        photo_path: Path to the saved copy of the counted photo.
        result: Number of filters detected.
        db_path: Path to the SQLite database file.

    Returns:
        The id of the newly inserted row.
    """
    connection = sqlite3.connect(db_path)
    try:
        cursor = connection.execute(
            "INSERT INTO counts (photo_path, result) VALUES (?, ?)",
            (photo_path, result),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_all_counts(db_path: str = DB_PATH) -> list[dict[str, Any]]:
    """Retrieve all count records ordered by creation date, newest first.

    Args:
        db_path: Path to the SQLite database file.

    Returns:
        A list of dictionaries, each containing id, created_at, photo_path
        and result for a single record.
    """
    connection = sqlite3.connect(db_path)
    try:
        connection.row_factory = sqlite3.Row
        cursor = connection.execute(
            "SELECT id, created_at, photo_path, result FROM counts ORDER BY created_at DESC, id DESC"
        )
        return [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()


def delete_count(record_id: int, db_path: str = DB_PATH) -> None:
    """Delete a single count record by id.

    Args:
        record_id: The id of the record to delete.
        db_path: Path to the SQLite database file.
    """
    connection = sqlite3.connect(db_path)
    try:
        connection.execute("DELETE FROM counts WHERE id = ?", (record_id,))
        connection.commit()
    finally:
        connection.close()
