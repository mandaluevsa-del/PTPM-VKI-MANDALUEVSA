"""Контроллер сквозного сценария проверки треугольника."""

from __future__ import annotations

from src.database import TriangleRepository
from src.interfaces import ResultDelivery, UserInteraction
from src.triangle import TriangleCalculator, TriangleResult


class TriangleController:
    """Объединяет ввод, вычисления, кэш в БД и отправку результата."""

    def __init__(
        self,
        calculator: TriangleCalculator,
        repository: TriangleRepository,
        user_interaction: UserInteraction,
        result_delivery: ResultDelivery,
    ) -> None:
        self._calculator = calculator
        self._repository = repository
        self._user_interaction = user_interaction
        self._result_delivery = result_delivery

    def process(self) -> str:
        """Выполняет полный сценарий и возвращает строку-результат.

        Если записи для введённых сторон нет, результат вычисляется и
        сохраняется в БД. Если запись уже есть, повторные вычисления не
        выполняются. Полученная строка отправляется внешней зависимости.
        """
        side_a, side_b, side_c = self._user_interaction.get_triangle_sides()

        record = self._repository.get(side_a, side_b, side_c)
        if record is None:
            calculation = self._calculator.calculate(side_a, side_b, side_c)
            self._repository.add(
                side_a,
                side_b,
                side_c,
                calculation.triangle_type,
                calculation.error_message,
            )
            result = calculation
        else:
            result = TriangleResult(
                triangle_type=record.triangle_type,
                coordinates=(),
                error_message=record.error_message,
            )

        message = result.as_message()
        self._result_delivery.send_result(message)
        return message

    def close(self) -> None:
        """Освобождает ресурсы контроллера (соединение с БД)."""
        self._repository.close()
