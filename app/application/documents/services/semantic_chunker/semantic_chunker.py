from typing import cast
import uuid

import numpy as np

from infra.utils import (
    SentenceSegmenter, 
    SimilarityCalculator,
    NewSentenceEmbedder
)


class SemanticChunker:
    """
    Сервис для разбиения текста на семантические чанки.

    Использует три вспомогательных компонента:
        - SentenceEmbedder: для получения векторных представлений 
        предложений.
        - SimilarityCalculator: для вычисления схожести между 
        предложениями.
        - SentenceSegmenter: для сегментации текста на семантические 
        чанки на основе метрик схожести.

    Атрибуты:
        _similarity_calculator (SimilarityCalculator): компонент для 
        вычисления схожести между предложениями.
        _embedder (SentenceEmbedder): компонент для получения 
        эмбеддингов предложений.
        _segmenter (SentenceSegmenter): компонент для разбиения текста 
        на чанки.
    """

    __slots__ = ("_segmenter", "_similarity_calculator", "_embedder")

    def __init__(
        self,
        segmenter: SentenceSegmenter,
        similarity_calculator: SimilarityCalculator,
        embedder: NewSentenceEmbedder,
    ) -> None:
        """
        Инициализация SemanticChunker с необходимыми сервисами.

        Args:
            embedder (SentenceEmbedder): компонент для получения 
            эмбеддингов предложений.
            segmenter (SentenceSegmenter): компонент для разбиения 
            текста на семантические чанки.
            similarity_calculator (SimilarityCalculator): компонент для 
            вычисления схожести между предложениями.
        """
        self._segmenter: SentenceSegmenter = segmenter
        self._embedder: NewSentenceEmbedder = embedder
        self._similarity_calculator: SimilarityCalculator = (
            similarity_calculator
        )

    def chunk(self, sentences: list[str]) -> list[tuple[str, str]]:
        """
        Разбивает список предложений на семантические чанки и возвращает
        список кортежей (uuid, текст чанка).

        Шаги алгоритма:
        1. Получает эмбеддинги всех предложений через _embedder.
        2. Вычисляет попарную схожесть соседних предложений.
        3. Передает предложения и схожести в _segmenter для разбиения на
        чанки.
        4. Генерирует уникальный UUID для каждого чанка.
        5. Возвращает список кортежей (uuid, текст чанка).

        Args:
            sentences (list[str]): список предложений для сегментации.

        Returns:
            list[tuple[str, str]]: список семантических чанков в формате
            (uuid, текст чанка).

        """
        # Получает векторные эмбеддинги предложений 
        embeddings: np.ndarray = self._embedder.embed(sentences)
        # Вычисляем схожесть между соседними предложениями
        similarities: np.ndarray = self._similarity_calculator.calculate(
            embeddings,
        )
        # Разбиваем текст на семантические чанки
        # и присваиваем каждому UUID
        semantic_chunks: list[tuple[str, str]] = [
            (str(uuid.uuid4()), chunk)
            for chunk in self._segmenter.segment(
                sentences,
                similarities,
            )
        ]

        # Возвращаем результат
        return semantic_chunks
