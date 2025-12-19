from unittest import TestCase

import requests


class Test_SyncHealth(TestCase):
    """
    Проверка работоспособности синхронных тестов.
    """

    def test_unit_add(self) -> None:
        """
        Элементарный модульный тест на проверку операции сложения.
        """
        a, b = 2, 4
        actual_sum = a + b
        expected_sum = 6
        self.assertEqual(actual_sum, expected_sum)

    def test_integration_add(self) -> None:
        """
        Элементарный интеграционный тест на отправку запроса на
        сторонний сервис.
        """
        url = "https://google.com/"
        response = requests.get(url)
        self.assertEqual(response.status_code, 200)
