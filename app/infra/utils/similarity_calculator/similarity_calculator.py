import numpy as np


class SimilarityCalculator:
    """
    Вычисляет локальную схожесть между соседними группами эмбеддингов
    с использованием скользящего окна и скалярного произведения.

    Для каждого положения окна длины `window = 3`:
    - берётся средний вектор по embeddings[i : i + window - 1]
    - берётся средний вектор по embeddings[i + 1 : i + window]
    - считается их скалярное произведение (dot product)

    Формула для одного шага:
        sim_i = dot(
            mean(embeddings[i : i + 2]),
            mean(embeddings[i + 1 : i + 3])
        )

    В результате получается одномерный массив длины:
        max(0, len(embeddings) - window + 1)

    Класс не нормализует векторы и не проверяет входные данные —
    предполагается, что эмбеддинги уже приведены к нужному виду.
    """
    
    def calculate(self, embeddings: np.ndarray) -> np.ndarray:
        """
        Рассчитывает локальные значения схожести для последовательности
        эмбеддингов.

        Args:
            embeddings (np.ndarray):
                Двумерный массив формы (N, D), где:
                - N — количество эмбеддингов
                - D — размерность эмбеддинга

        Returns:
            np.ndarray:
                Одномерный массив значений схожести формы
                (N - window + 1,).

                Если количество эмбеддингов меньше размера окна,
                возвращается пустой массив.
        """
        # Размер скользящего окна.
        # Используются два перекрывающихся подокна длины window - 1.
        window = 3

        # Для каждого допустимого положения окна:
        # 1. усредняем embeddings[i : i + window - 1]
        # 2. усредняем embeddings[i + 1 : i + window]
        # 3. считаем скалярное произведение средних векторов
        similarities: np.ndarray = np.array([
            np.dot(embeddings[i:i+window-1].mean(axis=0), 
            embeddings[i+1:i+window].mean(axis=0))
            for i in range(len(embeddings) - window + 1)
        ])
        # Возвращаем массив значений схожести
        return similarities