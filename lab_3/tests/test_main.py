"""Тесты сборки приложения и точки входа."""

from __future__ import annotations

import sys
import unittest
import uuid
from pathlib import Path
from unittest.mock import Mock, patch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.console_ui import ConsoleUserInteraction
from src.controller import TriangleController
from src.database import TriangleRepository
from src.email_sender import EmailResultSender
from src.main import build_controller, main
from src.triangle import TriangleCalculator


class MainTests(unittest.TestCase):
    """Проверка связывания зависимостей и корректного закрытия ресурсов."""

    def test_build_controller_wires_real_dependencies(self) -> None:
        db_path = PROJECT_ROOT / f"test_main_{uuid.uuid4().hex}.db"
        self.addCleanup(db_path.unlink, missing_ok=True)
        controller = build_controller(db_path)
        try:
            self.assertIsInstance(controller, TriangleController)
            self.assertIsInstance(controller._calculator, TriangleCalculator)
            self.assertIsInstance(controller._repository, TriangleRepository)
            self.assertIsInstance(
                controller._user_interaction, ConsoleUserInteraction
            )
            self.assertIsInstance(controller._result_delivery, EmailResultSender)
        finally:
            controller.close()

    @patch("builtins.print")
    @patch("src.main.build_controller")
    def test_main_processes_result_and_closes_controller(
        self, mocked_build_controller, mocked_print
    ) -> None:
        controller = Mock(spec=TriangleController)
        controller.process.return_value = "Тип треугольника: разносторонний"
        mocked_build_controller.return_value = controller

        exit_code = main()

        self.assertEqual(exit_code, 0)
        controller.process.assert_called_once_with()
        controller.close.assert_called_once_with()
        mocked_print.assert_called_once_with("Тип треугольника: разносторонний")


if __name__ == "__main__":
    unittest.main()
