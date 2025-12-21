# import importlib.util
# import os
# import re
# import sys
# import unittest
# from pathlib import Path


# class TestProjectImports(unittest.TestCase):
#     """
#     Тест для проверки корректности импортов в проекте.

#     Он собирает все Python-файлы проекта, извлекает из них импорты
#     и проверяет, что каждый импортируемый модуль существует и доступен
#     для интерпретатора Python.

#     Исключает системные модули и сторонние библиотеки, а также
#     специально указанные модули для игнорирования.
#     """

#     # Отмечаем директории проекта чтобы тест не лез в built-ins
#     # и в third-party
#     PROJECT_PREFIXES = (
#         "app.",
#         "domain.",
#         "application.",
#         "services.",
#         "api.",
#         "config.",
#         "core.",
#         "infra.",
#         "schemes.",
#         "tests.",
#     )

#     # Инорируем системные модули которые мы не видим
#     MODULES_TO_IGNORE = (
#         "tests.unit.helper",
#         "tests.test_platypus_tables",
#         "tests.integration.helper",
#         "tests.helper",
#     )

#     def setUp(self) -> None:
#         return super().setUp()

#     def test_check_imports(self) -> None:
#         """
#         Основной тест, проверяющий корректность импортов.

#         1. Сканирует все .py файлы проекта начиная с корневой
#         директории.
#         2. Извлекает все импорты с помощью регулярных выражений.
#         3. Проверяет каждый импорт с помощью _check_import.
#         4. Если найдены отсутствующие модули, выводит их и завершает
#         тест с ошибкой.
#         """
#         # Импорты
#         imports = set()
#         # Поетрянные импорты
#         missing_imports = []

#         # Так как мы находимся в app/tests/health -
#         # поднимаемся на две директории вверх,
#         # чтобы пройти все директории проекта
#         base_dir = Path(__file__).resolve().parents[2]
#         for root, _, files in os.walk(base_dir):
#             for file in files:
#                 # Обрабатываем только .py файлы
#                 if os.path.splitext(file)[1] == ".py":
#                     # Собираем путь импорта
#                     path = os.path.join(root, file)
#                     # Добавляем найденные импорты
#                     found_imports = self._find_imports_in_file(path)
#                     imports.update(found_imports)

#         # Проходимся по импортам
#         for import_name in imports:
#             # Игнорируем импорты не касающиеся нашего приложения
#             if not import_name.startswith(self.PROJECT_PREFIXES):
#                 continue
#             # Проверяем импорт
#             found = self._check_import(import_name)
#             # Если импорта нет - добавляем в список сломанных
#             # импортов для последующего вывода
#             if not found:
#                 missing_imports.append(import_name)

#         # Выводим нерабочие импорты чтобы можно было оперативно
#         # их исправить
#         if missing_imports:
#             print("Нерабочие импорты:")
#             for m in missing_imports:
#                 print("  -", m)
#             sys.exit(1)

#     def _find_imports_in_file(self, path: str) -> list[str]:
#         """
#         Извлекает все импорты из указанного файла.

#         Args:
#             path (str): Путь к файлу .py

#         Returns:
#             List[str]: Список импортированных модулей (строки).

#         Используются регулярные выражения для поиска:
#         - import <module>
#         - from <module> import ...

#         """
#         # Читаем файл
#         with open(path, encoding="utf-8") as f:
#             content = f.read()
#         # Сет для локальных импортов файла
#         imports = set()
#         # Собираем импорты типа import x
#         imports.update(
#             re.findall(
#                 r"^\s*import ([\w\.]+)",
#                 content,
#                 flags=re.M,
#             ),
#         )
#         # Собираем импорты типа from x import ...
#         imports.update(
#             re.findall(
#                 r"^\s*from ([\w\.]+) import",
#                 content,
#                 flags=re.M,
#             ),
#         )
#         # Кастим в список
#         return list(imports)

#     def _check_import(self, import_name: str) -> bool:
#         """
#         Проверяет, существует ли модуль с указанным именем.

#         Args:
#             import_name (str): Имя модуля для проверки.

#         Returns:
#             bool: True если модуль существует, иначе False.

#         Исключения:
#             - Пропускаются специальные модули: "__main__", "__future__",
#             "__init__".
#             - Игнорируются модули из MODULES_TO_IGNORE.
#             - Модули с префиксом "app." пропускаются, так как корневой
#               каталог проекта не является пакетом app.

#         """
#         # Игнорируем исполняемые модули - из-за них получаем ошибку
#         if import_name in ("__main__", "__future__", "__init__"):
#             return True
#         # Питон зарезолвит импорт начинающийся с app.
#         # Но для нашего приложения app не существует, так как app
#         # является корневой директорией проекта
#         if import_name.startswith("app."):
#             return False
#         # Игнорируем системные модули
#         if import_name in self.MODULES_TO_IGNORE:
#             return True
#         # Ищем ModuleSpec импорта
#         spec = importlib.util.find_spec(import_name)
#         return spec is not None
