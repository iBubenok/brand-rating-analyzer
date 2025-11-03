#!/usr/bin/env python3
"""
Brand Rating Analyzer - главный модуль приложения.

Анализирует рейтинги брендов из CSV файлов и генерирует отчеты.
"""

import sys
import argparse
from typing import List

from src.readers import read_products_from_files
from src.reports import generate_report, ReportRegistry
from src.formatters import format_report


def parse_arguments(args: List[str]) -> argparse.Namespace:
    """
    Парсинг аргументов командной строки.

    Args:
        args: Список аргументов командной строки

    Returns:
        Объект с распарсенными аргументами
    """
    parser = argparse.ArgumentParser(
        description='Анализ рейтингов брендов из CSV файлов',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python main.py --files products1.csv products2.csv --report average-rating
  python main.py --files data/*.csv --report average-rating

Доступные отчеты:
  average-rating - средний рейтинг по брендам (отсортировано по убыванию)
        """
    )

    parser.add_argument(
        '--files',
        nargs='+',
        required=True,
        help='Список путей к CSV файлам с продуктами'
    )

    parser.add_argument(
        '--report',
        required=True,
        help=f'Тип отчета (доступные: {", ".join(ReportRegistry.get_available_reports())})'
    )

    return parser.parse_args(args)


def main(args: List[str] = None) -> int:
    """
    Главная функция приложения.

    Args:
        args: Аргументы командной строки (если None, используются sys.argv[1:])

    Returns:
        Код возврата (0 - успех, 1 - ошибка)
    """
    if args is None:
        args = sys.argv[1:]

    try:
        # Парсинг аргументов
        parsed_args = parse_arguments(args)

        # Валидация типа отчета
        if not ReportRegistry.is_registered(parsed_args.report):
            available = ', '.join(ReportRegistry.get_available_reports())
            print(f"Ошибка: Отчет '{parsed_args.report}' не поддерживается.", file=sys.stderr)
            print(f"Доступные отчеты: {available}", file=sys.stderr)
            return 1

        # Чтение данных из файлов
        try:
            products = read_products_from_files(parsed_args.files)
        except FileNotFoundError as e:
            print(f"Ошибка: {str(e)}", file=sys.stderr)
            return 1
        except ValueError as e:
            print(f"Ошибка валидации данных: {str(e)}", file=sys.stderr)
            return 1

        # Проверка на пустые данные
        if not products:
            print("Предупреждение: Нет данных для обработки", file=sys.stderr)
            return 0

        # Генерация отчета
        try:
            report_data, columns = generate_report(parsed_args.report, products)
        except ValueError as e:
            print(f"Ошибка генерации отчета: {str(e)}", file=sys.stderr)
            return 1

        # Форматирование и вывод результата
        formatted_output = format_report(report_data, columns, add_numbering=True)
        print(formatted_output)

        return 0

    except KeyboardInterrupt:
        print("\nПрервано пользователем", file=sys.stderr)
        return 130
    except Exception as e:
        print(f"Неожиданная ошибка: {str(e)}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
