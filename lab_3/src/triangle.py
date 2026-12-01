"""Вычисление вида треугольника и координат его вершин.

Модуль содержит класс :class:`TriangleCalculator` с единственным публичным
методом ``calculate``. Логика вычислений перенесена из лабораторной работы
№1: стороны задаются строками, результат пригоден для отрисовки в поле
100x100 px.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

FIELD_SIZE = 100
MARGIN = 5
EPSILON = 1e-9

EQUILATERAL = "равносторонний"
ISOSCELES = "равнобедренный"
SCALENE = "разносторонний"
NOT_TRIANGLE = "не треугольник"

NON_NUMERIC_COORDS = ((-2, -2), (-2, -2), (-2, -2))
INVALID_NUMERIC_COORDS = ((-1, -1), (-1, -1), (-1, -1))

NON_NUMERIC_ERROR = "Стороны должны быть числами."
NON_POSITIVE_ERROR = "Стороны должны быть положительными конечными числами."
NOT_TRIANGLE_ERROR = "Стороны не образуют треугольник."
OVERFLOW_ERROR = "Стороны слишком велики для расчёта координат."


@dataclass(frozen=True)
class TriangleResult:
    """Результат вычисления: вид треугольника, вершины и текст ошибки."""

    triangle_type: str
    coordinates: tuple[tuple[int, int], ...]
    error_message: str = ""

    def as_message(self) -> str:
        """Возвращает строку-результат для отправки сторонней зависимости."""
        if self.error_message:
            return f"Ошибка: {self.error_message}"
        return f"Тип треугольника: {self.triangle_type}"


class TriangleCalculator:
    """Класс вычислений с одним методом, реализованным в ЛР №1."""

    def calculate(self, side_a: str, side_b: str, side_c: str) -> TriangleResult:
        """Вычисляет вид треугольника и координаты вершин.

        Для нечисловых данных возвращается пустой вид треугольника и
        координаты ``(-2, -2)``. Для числовых, но недопустимых данных
        (ноль, отрицательные, бесконечные значения, вырожденный треугольник)
        возвращается вид ``"не треугольник"`` и координаты ``(-1, -1)``.
        """
        try:
            a = float(str(side_a).strip())
            b = float(str(side_b).strip())
            c = float(str(side_c).strip())
        except (TypeError, ValueError):
            return TriangleResult("", NON_NUMERIC_COORDS, NON_NUMERIC_ERROR)

        if not all(math.isfinite(value) and value > 0 for value in (a, b, c)):
            return TriangleResult(
                NOT_TRIANGLE, INVALID_NUMERIC_COORDS, NON_POSITIVE_ERROR
            )

        if (a + b <= c + EPSILON) or (a + c <= b + EPSILON) or (b + c <= a + EPSILON):
            return TriangleResult(
                NOT_TRIANGLE, INVALID_NUMERIC_COORDS, NOT_TRIANGLE_ERROR
            )

        if abs(a - b) < EPSILON and abs(b - c) < EPSILON:
            triangle_type = EQUILATERAL
        elif abs(a - b) < EPSILON or abs(b - c) < EPSILON or abs(a - c) < EPSILON:
            triangle_type = ISOSCELES
        else:
            triangle_type = SCALENE

        ax, ay = 0.0, 0.0
        bx, by = c, 0.0
        cx = (a * a + c * c - b * b) / (2.0 * c)
        cy = math.sqrt(max(a * a - cx * cx, 0.0))

        if not (math.isfinite(cx) and math.isfinite(cy)):
            return TriangleResult(
                NOT_TRIANGLE, INVALID_NUMERIC_COORDS, OVERFLOW_ERROR
            )

        coords = [(ax, ay), (bx, by), (cx, cy)]

        min_x = min(point[0] for point in coords)
        min_y = min(point[1] for point in coords)
        max_x = max(point[0] for point in coords)
        max_y = max(point[1] for point in coords)

        extent = max(max_x - min_x, max_y - min_y)
        usable = FIELD_SIZE - 2 * MARGIN
        scale = usable / extent

        result = []
        for px, py in coords:
            nx = MARGIN + (px - min_x) * scale
            ny = FIELD_SIZE - MARGIN - (py - min_y) * scale
            result.append((int(round(nx)), int(round(ny))))

        return TriangleResult(triangle_type, tuple(result))
