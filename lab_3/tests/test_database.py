"""Модульные тесты хранилища SQLite."""

from __future__ import annotations

import sys
import unittest
import uuid
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.database import TriangleRecord, TriangleRepository
from src.triangle import NOT_TRIANGLE, SCALENE


class TriangleRepositoryTests(unittest.TestCase):
    """Проверка добавления, чтения и удаления записей."""

    def setUp(self) -> None:
        self.repository = TriangleRepository()

    def tearDown(self) -> None:
        self.repository.close()

    def test_add_then_get_returns_saved_record(self) -> None:
        self.repository.add("3", "4", "5", SCALENE)

        record = self.repository.get("3", "4", "5")

        self.assertEqual(
            record,
            TriangleRecord("3.0", "4.0", "5.0", SCALENE, ""),
        )

    def test_get_missing_record_returns_none(self) -> None:
        self.assertIsNone(self.repository.get("3", "4", "5"))

    def test_delete_existing_record_returns_true_and_removes_it(self) -> None:
        self.repository.add("3", "4", "5", SCALENE)

        deleted = self.repository.delete("3", "4", "5")

        self.assertTrue(deleted)
        self.assertIsNone(self.repository.get("3", "4", "5"))

    def test_delete_missing_record_returns_false(self) -> None:
        self.assertFalse(self.repository.delete("3", "4", "5"))

    def test_numeric_forms_of_the_same_sides_share_one_record(self) -> None:
        self.repository.add("3", "4", "5", SCALENE, "")

        record = self.repository.get(" 3.00 ", "4e0", "5.0")

        self.assertIsNotNone(record)
        self.assertEqual(record.triangle_type, SCALENE)

    def test_error_record_is_saved_and_read_back(self) -> None:
        self.repository.add("0", "4", "5", NOT_TRIANGLE, "Нулевая сторона")

        record = self.repository.get("0.0", "4", "5")

        self.assertIsNotNone(record)
        self.assertEqual(record.triangle_type, NOT_TRIANGLE)
        self.assertEqual(record.error_message, "Нулевая сторона")

    def test_non_numeric_sides_are_compared_after_stripping(self) -> None:
        self.repository.add(" abc ", "4", "5", "", "Не число")

        record = self.repository.get("abc", "4", "5")

        self.assertIsNotNone(record)
        self.assertEqual(record.error_message, "Не число")

    def test_records_survive_reopening_file_database(self) -> None:
        db_path = PROJECT_ROOT / f"test_triangles_{uuid.uuid4().hex}.db"
        self.addCleanup(db_path.unlink, missing_ok=True)

        first = TriangleRepository(db_path)
        try:
            first.add("6", "7", "8", SCALENE)
        finally:
            first.close()

        second = TriangleRepository(db_path)
        try:
            record = second.get("6", "7", "8")
        finally:
            second.close()

        self.assertIsNotNone(record)
        self.assertEqual(record.triangle_type, SCALENE)


if __name__ == "__main__":
    unittest.main()
