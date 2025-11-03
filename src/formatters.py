"""
Модуль для форматирования вывода отчетов.

Использует tabulate для создания красивых ASCII таблиц.
"""

from typing import List, Dict, Any
from tabulate import tabulate


class TableFormatter:
    """Класс для форматирования данных в виде таблицы."""

    def __init__(self, columns: List[str]) -> None:
        """
        Инициализация форматтера.

        Args:
            columns: Список названий колонок
        """
        self.columns = columns

    def format(self, data: List[Dict[str, Any]], add_numbering: bool = True) -> str:
        """
        Форматирует данные в виде таблицы.

        Args:
            data: Список словарей с данными
            add_numbering: Добавлять ли нумерацию строк

        Returns:
            Отформатированная таблица в виде строки
        """
        if not data:
            return "Нет данных для отображения"

        # Подготовка данных для таблицы
        table_data = []

        for idx, row in enumerate(data, start=1):
            row_data = []

            # Добавляем нумерацию, если требуется
            if add_numbering:
                # Для первой колонки (обычно название/бренд) добавляем номер
                first_col = self.columns[0]
                first_value = row.get(first_col, '')

                # Форматируем первую ячейку с номером
                numbered_value = f"{idx} {first_value}"
                row_data.append(numbered_value)

                # Добавляем остальные колонки
                for col in self.columns[1:]:
                    row_data.append(row.get(col, ''))
            else:
                # Без нумерации - просто добавляем все значения
                for col in self.columns:
                    row_data.append(row.get(col, ''))

            table_data.append(row_data)

        # Форматирование таблицы с помощью tabulate
        # Используем grid формат для красивых рамок
        table_str = tabulate(
            table_data,
            headers=self.columns,
            tablefmt="grid",
            floatfmt=".2f"  # Форматирование float чисел с 2 знаками после запятой
        )

        return table_str


def format_report(data: List[Dict[str, Any]], columns: List[str], add_numbering: bool = True) -> str:
    """
    Вспомогательная функция для форматирования отчета.

    Args:
        data: Список словарей с данными
        columns: Список названий колонок
        add_numbering: Добавлять ли нумерацию строк

    Returns:
        Отформатированная таблица в виде строки
    """
    formatter = TableFormatter(columns)
    return formatter.format(data, add_numbering=add_numbering)
