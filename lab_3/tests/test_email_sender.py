"""Модульные тесты имитации отправки на внешний сервер."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.email_sender import EmailResultSender


class EmailResultSenderTests(unittest.TestCase):
    """Проверка того, что отправка изолирована от сети."""

    @patch("builtins.print")
    def test_result_is_saved_and_printed_without_network(self, mocked_print) -> None:
        sender = EmailResultSender()

        sender.send_result("Тип треугольника: равносторонний")

        self.assertEqual(
            sender.sent_messages, ["Тип треугольника: равносторонний"]
        )
        mocked_print.assert_called_once_with(
            "[EMAIL] Отправлено: Тип треугольника: равносторонний"
        )


if __name__ == "__main__":
    unittest.main()
