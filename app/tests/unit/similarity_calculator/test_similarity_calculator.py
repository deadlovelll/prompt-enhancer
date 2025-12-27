import unittest

import numpy as np

from infra.utils import SimilarityCalculator


class TestSimilarityCalculator(unittest.TestCase):

    def setUp(self):
        self.calc = SimilarityCalculator()

    def test_basic_case(self):
        """
        Базовая проверка корректности формулы.
        """
        embeddings = np.array([
            [1.0, 0.0],
            [0.0, 1.0],
            [1.0, 1.0],
        ])

        expected = np.array([
            np.dot([0.5, 0.5], [0.5, 1.0]),
        ])

        result = self.calc.calculate(embeddings)

        np.testing.assert_allclose(result, expected)

    def test_multiple_windows(self):
        embeddings = np.array([
            [1.0, 0.0],
            [0.0, 1.0],
            [1.0, 1.0],
            [2.0, 0.0],
        ])

        result = self.calc.calculate(embeddings)

        self.assertEqual(len(result), 2)

    def test_not_enough_embeddings(self):
        embeddings = np.array([
            [1.0, 0.0],
            [0.0, 1.0],
        ])

        result = self.calc.calculate(embeddings)

        self.assertIsInstance(result, np.ndarray)
        self.assertEqual(result.size, 0)

    def test_single_dimension_embeddings(self):
        embeddings = np.array([
            [1.0],
            [2.0],
            [3.0],
        ])

        expected = np.array([1.5 * 2.5])

        result = self.calc.calculate(embeddings)

        np.testing.assert_allclose(result, expected)

    def test_zero_vectors(self):
        embeddings = np.zeros((3, 5))

        result = self.calc.calculate(embeddings)

        self.assertEqual(result.shape, (1,))
        self.assertEqual(result[0], 0.0)

    def test_output_type_and_shape(self):
        embeddings = np.random.rand(10, 8)

        result = self.calc.calculate(embeddings)

        self.assertIsInstance(result, np.ndarray)
        self.assertEqual(result.ndim, 1)
        self.assertEqual(result.shape[0], len(embeddings) - 3 + 1)
