"""
Модуль для чтения данных о продуктах из CSV файлов.

Основная функциональность:
- Чтение CSV файлов с продуктами
- Валидация структуры данных
- Объединение данных из нескольких файлов
"""

import csv
from pathlib import Path
from typing import List, Dict, Any


class Product:
    """Класс для представления продукта."""

    def __init__(self, name: str, brand: str, price: float, rating: float) -> None:
        """
        Инициализация продукта.

        Args:
            name: Название продукта
            brand: Бренд продукта
            price: Цена продукта
            rating: Рейтинг продукта
        """
        self.name = name
        self.brand = brand
        self.price = price
        self.rating = rating

    def to_dict(self) -> Dict[str, Any]:
        """Конвертирует объект в словарь."""
        return {
            'name': self.name,
            'brand': self.brand,
            'price': self.price,
            'rating': self.rating
        }

    def __repr__(self) -> str:
        return f"Product(name='{self.name}', brand='{self.brand}', price={self.price}, rating={self.rating})"


class CSVReader:
    """Читатель CSV файлов с продуктами."""

    REQUIRED_COLUMNS = {'name', 'brand', 'price', 'rating'}

    def __init__(self, file_paths: List[str]) -> None:
        """
        Инициализация читателя.

        Args:
            file_paths: Список путей к CSV файлам

        Raises:
            FileNotFoundError: Если файл не найден
        """
        self.file_paths = [Path(fp) for fp in file_paths]
        self._validate_files()

    def _validate_files(self) -> None:
        """
        Валидация существования файлов.

        Raises:
            FileNotFoundError: Если хотя бы один файл не существует
        """
        for file_path in self.file_paths:
            if not file_path.exists():
                raise FileNotFoundError(f"Файл не найден: {file_path}")
            if not file_path.is_file():
                raise ValueError(f"Путь не является файлом: {file_path}")

    def _validate_csv_structure(self, headers: List[str], file_path: Path) -> None:
        """
        Валидация структуры CSV файла.

        Args:
            headers: Заголовки CSV файла
            file_path: Путь к файлу (для сообщения об ошибке)

        Raises:
            ValueError: Если структура CSV не соответствует ожидаемой
        """
        headers_set = set(headers)
        missing_columns = self.REQUIRED_COLUMNS - headers_set

        if missing_columns:
            raise ValueError(
                f"В файле {file_path} отсутствуют обязательные колонки: {', '.join(missing_columns)}"
            )

    def _parse_row(self, row: Dict[str, str]) -> Product:
        """
        Парсинг строки CSV в объект Product.

        Args:
            row: Строка CSV в виде словаря

        Returns:
            Объект Product

        Note:
            Согласно спецификации, содержимое файлов считается всегда валидным,
            поэтому дополнительная валидация данных не требуется.
        """
        return Product(
            name=row['name'].strip(),
            brand=row['brand'].strip().lower(),  # Приводим бренд к нижнему регистру для унификации
            price=float(row['price']),
            rating=float(row['rating'])
        )

    def read_all(self) -> List[Product]:
        """
        Читает все продукты из всех CSV файлов.

        Returns:
            Список объектов Product

        Raises:
            ValueError: Если структура CSV некорректна или данные невалидны
        """
        all_products = []

        for file_path in self.file_paths:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)

                    # Валидация заголовков
                    if reader.fieldnames:
                        self._validate_csv_structure(reader.fieldnames, file_path)
                    else:
                        raise ValueError(f"Файл {file_path} пустой или не содержит заголовков")

                    # Чтение и парсинг строк
                    for row in reader:
                        product = self._parse_row(row)
                        all_products.append(product)

            except csv.Error as e:
                raise ValueError(f"Ошибка чтения CSV файла {file_path}: {str(e)}")

        return all_products


def read_products_from_files(file_paths: List[str]) -> List[Product]:
    """
    Вспомогательная функция для чтения продуктов из файлов.

    Args:
        file_paths: Список путей к CSV файлам

    Returns:
        Список объектов Product
    """
    reader = CSVReader(file_paths)
    return reader.read_all()
