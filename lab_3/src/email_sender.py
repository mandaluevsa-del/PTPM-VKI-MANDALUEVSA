"""Имитация отправки результата на внешний email-сервер."""

from __future__ import annotations

from src.interfaces import ResultDelivery


class EmailResultSender(ResultDelivery):
    """Имитирует отправку письма, не выполняя сетевых запросов.

    Класс сохраняет отправленные сообщения в списке ``sent_messages`` и
    выводит их в консоль. Реальное сетевое взаимодействие намеренно
    отсутствует: это заглушка сторонней зависимости.
    """

    def __init__(self) -> None:
        self.sent_messages: list[str] = []

    def send_result(self, message: str) -> None:
        """Сохраняет и «отправляет» строку-результат."""
        self.sent_messages.append(message)
        print(f"[EMAIL] Отправлено: {message}")
