"""Модульные тесты консольного ввода."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import call, patch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.console_ui import ConsoleUserInteraction


class ConsoleUserInteractionTests(unittest.TestCase):
    """Проверка изоляции класса от реального пользовательского ввода."""

    @patch("builtins.input", side_effect=[" 3 ", "4.0", " 5 "])
    def test_sides_are_read_and_stripped(self, mocked_input) -> None:
        sides = ConsoleUserInteraction().get_triangle_sides()

        self.assertEqual(sides, ("3", "4.0", "5"))
        self.assertEqual(
            mocked_input.call_args_list,
            [
                call("Введите длину стороны A: "),
                call("Введите длину стороны B: "),
                call("Введите длину стороны C: "),
            ],
        )


if __name__ == "__main__":
    unittest.main()
