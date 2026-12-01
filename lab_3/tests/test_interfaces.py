"""Проверка того, что интерфейсы нельзя использовать без реализации."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.interfaces import ResultDelivery, UserInteraction


class AbstractInterfacesTests(unittest.TestCase):
    """Абстрактные базовые классы должны требовать реализации методов."""

    def test_user_interaction_cannot_be_instantiated(self) -> None:
        with self.assertRaises(TypeError):
            UserInteraction()

    def test_result_delivery_cannot_be_instantiated(self) -> None:
        with self.assertRaises(TypeError):
            ResultDelivery()


if __name__ == "__main__":
    unittest.main()
