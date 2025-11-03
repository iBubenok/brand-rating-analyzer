"""
Точка входа для запуска приложения как модуля Python.

Позволяет запускать приложение через:
    python -m src --files products1.csv --report average-rating
"""

import sys
from pathlib import Path

# Добавляем родительскую директорию в путь для импорта main
sys.path.insert(0, str(Path(__file__).parent.parent))

from main import main

if __name__ == '__main__':
    sys.exit(main())
