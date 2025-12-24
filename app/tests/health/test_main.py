import os
import unittest
import subprocess
import sys


class TestMain(unittest.TestCase):
    """
    Тест для проверки корректного запуска основного файла приложения
    (main.py).

    Использует subprocess для запуска main.py в отдельном процессе и
    проверяет, что процесс завершился успешно (код возврата 0).

    Если main.py крашнется или возникнет исключение, тест
    выведет stdout и stderr для отладки.
    """

    def test_main_runs(self) -> None:
        """
        Проверяет, что main.py запускается без ошибок.

        Запускает main.py через subprocess с использованием текущего
        интерпретатора Python.
        Если main.py завершился с ошибкой (код возврата != 0), тест
        падает и выводит:
        - stdout: стандартный вывод процесса
        - stderr: стандартный вывод ошибок процесса

        Используется для проверки целостности и корректного старта
        приложения.
        """
        os.environ['MODE'] = 'TEST'
        # Запускаем main.py через subprocess
        result = subprocess.run(
            [sys.executable, "main.py"],
            capture_output=True,
            text=True,
        )
        # Проверяем что main запустился без ошибок
        # returncode - 0 значит main запустился
        # Если 1 - ошибка
        self.assertEqual(
            result.returncode,
            0,
            (
                f"main.py крашнулся:\nstdout:\n{result.stdout}"
                f"\nstderr:\n{result.stderr}"
            ),
        )
