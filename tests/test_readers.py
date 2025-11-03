"""Тесты для модуля readers."""

import pytest
from pathlib import Path

from src.readers import Product, CSVReader, read_products_from_files


# Путь к тестовым fixtures
FIXTURES_DIR = Path(__file__).parent / 'fixtures'


class TestProduct:
    """Тесты для класса Product."""

    def test_product_creation(self):
        """Тест создания объекта Product."""
        product = Product(name="iPhone", brand="apple", price=999.99, rating=4.5)

        assert product.name == "iPhone"
        assert product.brand == "apple"
        assert product.price == 999.99
        assert product.rating == 4.5

    def test_product_to_dict(self):
        """Тест конвертации Product в словарь."""
        product = Product(name="iPhone", brand="apple", price=999.99, rating=4.5)
        product_dict = product.to_dict()

        assert product_dict == {
            'name': 'iPhone',
            'brand': 'apple',
            'price': 999.99,
            'rating': 4.5
        }

    def test_product_repr(self):
        """Тест строкового представления Product."""
        product = Product(name="iPhone", brand="apple", price=999.99, rating=4.5)
        repr_str = repr(product)

        assert "iPhone" in repr_str
        assert "apple" in repr_str


class TestCSVReader:
    """Тесты для класса CSVReader."""

    def test_read_single_file(self):
        """Тест чтения одного CSV файла."""
        file_path = str(FIXTURES_DIR / 'test_products1.csv')
        reader = CSVReader([file_path])
        products = reader.read_all()

        assert len(products) == 4
        assert all(isinstance(p, Product) for p in products)

        # Проверка первого продукта
        assert products[0].name == "iPhone 15 Pro"
        assert products[0].brand == "apple"
        assert products[0].price == 999
        assert products[0].rating == 4.8

    def test_read_multiple_files(self):
        """Тест чтения нескольких CSV файлов."""
        file_paths = [
            str(FIXTURES_DIR / 'test_products1.csv'),
            str(FIXTURES_DIR / 'test_products2.csv')
        ]
        reader = CSVReader(file_paths)
        products = reader.read_all()

        assert len(products) == 8  # 4 + 4 продукта
        assert all(isinstance(p, Product) for p in products)

    def test_file_not_found(self):
        """Тест обработки несуществующего файла."""
        with pytest.raises(FileNotFoundError) as exc_info:
            CSVReader(['nonexistent.csv'])

        assert "не найден" in str(exc_info.value)

    def test_invalid_csv_structure(self):
        """Тест обработки CSV с неправильной структурой."""
        file_path = str(FIXTURES_DIR / 'test_invalid_columns.csv')
        reader = CSVReader([file_path])

        with pytest.raises(ValueError) as exc_info:
            reader.read_all()

        assert "отсутствуют обязательные колонки" in str(exc_info.value)

    def test_empty_csv_file(self):
        """Тест чтения пустого CSV файла (только заголовки)."""
        file_path = str(FIXTURES_DIR / 'test_empty.csv')
        reader = CSVReader([file_path])
        products = reader.read_all()

        assert len(products) == 0

    def test_brand_normalization(self):
        """Тест нормализации брендов (приведение к нижнему регистру)."""
        file_path = str(FIXTURES_DIR / 'test_products1.csv')
        reader = CSVReader([file_path])
        products = reader.read_all()

        # Все бренды должны быть в нижнем регистре
        for product in products:
            assert product.brand == product.brand.lower()

    def test_whitespace_stripping(self):
        """Тест удаления пробелов из названий и брендов."""
        file_path = str(FIXTURES_DIR / 'test_products1.csv')
        reader = CSVReader([file_path])
        products = reader.read_all()

        # Проверяем, что нет лишних пробелов
        for product in products:
            assert product.name == product.name.strip()
            assert product.brand == product.brand.strip()


class TestReadProductsFromFiles:
    """Тесты для вспомогательной функции read_products_from_files."""

    def test_read_products_from_files(self):
        """Тест чтения продуктов через вспомогательную функцию."""
        file_paths = [
            str(FIXTURES_DIR / 'test_products1.csv'),
            str(FIXTURES_DIR / 'test_products2.csv')
        ]
        products = read_products_from_files(file_paths)

        assert len(products) == 8
        assert all(isinstance(p, Product) for p in products)

    def test_read_products_file_not_found(self):
        """Тест обработки ошибки несуществующего файла."""
        with pytest.raises(FileNotFoundError):
            read_products_from_files(['nonexistent.csv'])
