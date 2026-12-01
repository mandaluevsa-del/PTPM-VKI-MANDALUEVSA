"""Точка входа демонстрационной программы."""

from __future__ import annotations

from pathlib import Path

from src.console_ui import ConsoleUserInteraction
from src.controller import TriangleController
from src.database import TriangleRepository
from src.email_sender import EmailResultSender
from src.triangle import TriangleCalculator


def build_controller(db_path: str | Path = "triangles.db") -> TriangleController:
    """Собирает контроллер со всеми реальными зависимостями."""
    return TriangleController(
        calculator=TriangleCalculator(),
        repository=TriangleRepository(db_path),
        user_interaction=ConsoleUserInteraction(),
        result_delivery=EmailResultSender(),
    )


def main() -> int:
    """Запускает один цикл обработки треугольника."""
    controller = build_controller()
    try:
        print(controller.process())
    finally:
        controller.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
