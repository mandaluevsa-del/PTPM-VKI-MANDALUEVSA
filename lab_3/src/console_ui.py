"""Консольная реализация взаимодействия с пользователем."""

from __future__ import annotations

from src.interfaces import UserInteraction


class ConsoleUserInteraction(UserInteraction):
    """Запрашивает длины сторон через стандартный ввод."""

    def get_triangle_sides(self) -> tuple[str, str, str]:
        """Считывает три строки и удаляет окружающие пробелы."""
        side_a = input("Введите длину стороны A: ").strip()
        side_b = input("Введите длину стороны B: ").strip()
        side_c = input("Введите длину стороны C: ").strip()
        return side_a, side_b, side_c
