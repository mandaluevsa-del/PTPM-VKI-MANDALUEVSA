"""Работа с базой данных SQLite.

Одна запись таблицы ``triangles`` описывает результат проверки треугольника
и идентифицируется тройкой длин сторон. Числовые длины приводятся к
каноническому виду, поэтому ``"3"``, ``"3.0"`` и ``" 3.00 "`` считаются
одной и той же записью.
"""

from __future__ import annotations

import math
import sqlite3
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class TriangleRecord:
    """Запись БД с результатом проверки треугольника."""

    side_a: str
    side_b: str
    side_c: str
    triangle_type: str
    error_message: str


def normalise_side(value: str) -> str:
    """Приводит длину стороны к каноническому строковому виду."""
    text = str(value).strip()
    try:
        number = float(text)
    except (TypeError, ValueError):
        return text
    if math.isfinite(number) and number == 0:
        number = 0.0
    return repr(number)


class TriangleRepository:
    """Хранилище результатов в SQLite."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self._connection = sqlite3.connect(str(db_path))
        self._connection.row_factory = sqlite3.Row
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS triangles (
                side_a TEXT NOT NULL,
                side_b TEXT NOT NULL,
                side_c TEXT NOT NULL,
                triangle_type TEXT NOT NULL,
                error_message TEXT NOT NULL,
                PRIMARY KEY (side_a, side_b, side_c)
            )
            """
        )
        self._connection.commit()

    def add(
        self,
        side_a: str,
        side_b: str,
        side_c: str,
        triangle_type: str,
        error_message: str = "",
    ) -> None:
        """Добавляет запись о результате проверки треугольника."""
        self._connection.execute(
            """
            INSERT INTO triangles
                (side_a, side_b, side_c, triangle_type, error_message)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                normalise_side(side_a),
                normalise_side(side_b),
                normalise_side(side_c),
                triangle_type,
                error_message,
            ),
        )
        self._connection.commit()

    def get(self, side_a: str, side_b: str, side_c: str) -> TriangleRecord | None:
        """Возвращает запись по трём длинам или ``None``, если её нет."""
        row = self._connection.execute(
            """
            SELECT side_a, side_b, side_c, triangle_type, error_message
            FROM triangles
            WHERE side_a = ? AND side_b = ? AND side_c = ?
            """,
            (
                normalise_side(side_a),
                normalise_side(side_b),
                normalise_side(side_c),
            ),
        ).fetchone()
        if row is None:
            return None
        return TriangleRecord(
            side_a=row["side_a"],
            side_b=row["side_b"],
            side_c=row["side_c"],
            triangle_type=row["triangle_type"],
            error_message=row["error_message"],
        )

    def delete(self, side_a: str, side_b: str, side_c: str) -> bool:
        """Удаляет запись. Возвращает ``True``, если запись существовала."""
        cursor = self._connection.execute(
            """
            DELETE FROM triangles
            WHERE side_a = ? AND side_b = ? AND side_c = ?
            """,
            (
                normalise_side(side_a),
                normalise_side(side_b),
                normalise_side(side_c),
            ),
        )
        self._connection.commit()
        return cursor.rowcount > 0

    def close(self) -> None:
        """Закрывает соединение с БД."""
        self._connection.close()
