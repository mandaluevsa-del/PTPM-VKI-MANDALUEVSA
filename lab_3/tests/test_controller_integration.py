"""Интеграционные тесты сквозного сценария контроллера.

В тестах используются настоящие калькулятор и SQLite-хранилище, а
пользовательский ввод и отправка на внешний сервер заменены заглушками
``unittest.mock``. Это позволяет проверить совместную работу модулей без
реального ввода и сетевых запросов.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.controller import TriangleController
from src.database import TriangleRepository
from src.interfaces import ResultDelivery, UserInteraction
from src.triangle import (
    EQUILATERAL,
    ISOSCELES,
    NON_NUMERIC_ERROR,
    NON_POSITIVE_ERROR,
    NOT_TRIANGLE,
    NOT_TRIANGLE_ERROR,
    OVERFLOW_ERROR,
    SCALENE,
    TriangleCalculator,
)


class TriangleControllerIntegrationTests(unittest.TestCase):
    """Сквозные сценарии «ввод → БД/вычисление → отправка»."""

    def setUp(self) -> None:
        self.repository = TriangleRepository()
        self.calculator = TriangleCalculator()
        self.user_interaction = Mock(spec=UserInteraction)
        self.result_delivery = Mock(spec=ResultDelivery)
        self.controller = TriangleController(
            calculator=self.calculator,
            repository=self.repository,
            user_interaction=self.user_interaction,
            result_delivery=self.result_delivery,
        )

    def tearDown(self) -> None:
        self.controller.close()

    def _process(self, sides: tuple[str, str, str]) -> str:
        self.user_interaction.get_triangle_sides.return_value = sides
        return self.controller.process()

    def test_new_triangle_is_calculated_saved_and_sent(self) -> None:
        message = self._process(("3", "4", "5"))

        self.assertEqual(message, "Тип треугольника: разносторонний")
        self.user_interaction.get_triangle_sides.assert_called_once_with()
        self.result_delivery.send_result.assert_called_once_with(message)
        record = self.repository.get("3", "4", "5")
        self.assertIsNotNone(record)
        self.assertEqual(record.triangle_type, SCALENE)
        self.assertEqual(record.error_message, "")

    def test_repeated_request_uses_cached_record_without_recalculation(self) -> None:
        first_message = self._process(("3", "4", "5"))

        with patch.object(
            self.calculator, "calculate", wraps=self.calculator.calculate
        ) as calculate:
            second_message = self._process(("3", "4", "5"))

        calculate.assert_not_called()
        self.assertEqual(second_message, first_message)
        self.assertEqual(self.result_delivery.send_result.call_count, 2)

    def test_invalid_triangle_is_cached_and_sent(self) -> None:
        message = self._process(("2", "3", "10"))

        self.assertEqual(f"Ошибка: {NOT_TRIANGLE_ERROR}", message)
        self.result_delivery.send_result.assert_called_once_with(message)
        record = self.repository.get("2", "3", "10")
        self.assertIsNotNone(record)
        self.assertEqual(record.triangle_type, NOT_TRIANGLE)
        self.assertEqual(record.error_message, NOT_TRIANGLE_ERROR)

        with patch.object(
            self.calculator, "calculate", wraps=self.calculator.calculate
        ) as calculate:
            self.assertEqual(self._process(("2", "3", "10")), message)
        calculate.assert_not_called()

    def test_non_numeric_input_is_cached_with_error(self) -> None:
        message = self._process(("abc", "4", "5"))

        self.assertEqual(f"Ошибка: {NON_NUMERIC_ERROR}", message)
        record = self.repository.get("abc", "4", "5")
        self.assertIsNotNone(record)
        self.assertEqual(record.triangle_type, "")
        self.assertEqual(record.error_message, NON_NUMERIC_ERROR)

        with patch.object(
            self.calculator, "calculate", wraps=self.calculator.calculate
        ) as calculate:
            self.assertEqual(self._process(("abc", "4", "5")), message)
        calculate.assert_not_called()

    def test_equilateral_triangle_is_stored_with_correct_type(self) -> None:
        message = self._process(("5", "5", "5"))

        self.assertEqual(f"Тип треугольника: {EQUILATERAL}", message)
        record = self.repository.get("5", "5", "5")
        self.assertIsNotNone(record)
        self.assertEqual(record.triangle_type, EQUILATERAL)

    def test_isosceles_triangle_is_stored_with_correct_type(self) -> None:
        message = self._process(("5", "5", "8"))

        self.assertEqual(f"Тип треугольника: {ISOSCELES}", message)
        record = self.repository.get("5", "5", "8")
        self.assertIsNotNone(record)
        self.assertEqual(record.triangle_type, ISOSCELES)

    def test_zero_side_is_rejected_and_cached(self) -> None:
        message = self._process(("0", "4", "5"))

        self.assertEqual(f"Ошибка: {NON_POSITIVE_ERROR}", message)
        record = self.repository.get("0.0", "4", "5")
        self.assertIsNotNone(record)
        self.assertEqual(record.triangle_type, NOT_TRIANGLE)
        self.assertEqual(record.error_message, NON_POSITIVE_ERROR)

    def test_too_large_sides_are_rejected_and_cached(self) -> None:
        message = self._process(("1e308", "1e308", "1e308"))

        self.assertEqual(f"Ошибка: {OVERFLOW_ERROR}", message)
        record = self.repository.get("1e308", "1e308", "1e308")
        self.assertIsNotNone(record)
        self.assertEqual(record.triangle_type, NOT_TRIANGLE)
        self.assertEqual(record.error_message, OVERFLOW_ERROR)

    def test_different_sides_are_stored_as_separate_records(self) -> None:
        scalene_message = self._process(("3", "4", "5"))
        equilateral_message = self._process(("7", "7", "7"))

        self.assertNotEqual(scalene_message, equilateral_message)
        self.assertEqual(
            self.repository.get("3", "4", "5").triangle_type, SCALENE
        )
        self.assertEqual(
            self.repository.get("7", "7", "7").triangle_type, EQUILATERAL
        )

    def test_delivery_failure_propagates_but_record_is_kept(self) -> None:
        self.result_delivery.send_result.side_effect = RuntimeError("SMTP недоступен")

        with self.assertRaisesRegex(RuntimeError, "SMTP недоступен"):
            self._process(("3", "4", "5"))

        self.assertIsNotNone(self.repository.get("3", "4", "5"))
        self.result_delivery.send_result.assert_called_once()


if __name__ == "__main__":
    unittest.main()
