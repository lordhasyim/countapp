"""Unit tests for core.database SQLite operations."""

import os
import tempfile
import unittest

from core.database import delete_count, get_all_counts, init_db, save_count


class TestDatabase(unittest.TestCase):
    """Tests for the SQLite CRUD operations in core.database."""

    def setUp(self) -> None:
        """Create a temporary database file for each test."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "counts.db")
        init_db(self.db_path)

    def tearDown(self) -> None:
        """Clean up the temporary database directory."""
        self.temp_dir.cleanup()

    def test_save_and_get_all_counts(self) -> None:
        """Saved records should be returned by get_all_counts."""
        save_count("data/photos/sample1.jpg", 10, self.db_path)
        save_count("data/photos/sample2.jpg", 25, self.db_path)

        records = get_all_counts(self.db_path)

        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]["result"], 25)
        self.assertEqual(records[1]["result"], 10)

    def test_delete_count(self) -> None:
        """Deleted records should no longer appear in get_all_counts."""
        record_id = save_count("data/photos/sample1.jpg", 10, self.db_path)

        delete_count(record_id, self.db_path)

        records = get_all_counts(self.db_path)
        self.assertEqual(len(records), 0)


if __name__ == "__main__":
    unittest.main()
