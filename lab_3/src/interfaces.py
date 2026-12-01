"""Абстрактные интерфейсы взаимодействия с пользователем и внешним сервисом."""

from __future__ import annotations

from abc import ABC, abstractmethod


class UserInteraction(ABC):
    """Интерфейс получения исходных данных от пользователя."""

    @abstractmethod
    def get_triangle_sides(self) -> tuple[str, str, str]:
        """Возвращает длины сторон A, B и C."""


class ResultDelivery(ABC):
    """Интерфейс передачи результата во внешнюю зависимость."""

    @abstractmethod
    def send_result(self, message: str) -> None:
        """Имитирует отправку строки-результата во внешний сервис."""
