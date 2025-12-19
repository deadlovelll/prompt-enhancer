import uuid

import numpy as np

from infra.utils import SentenceChunker, SentenceEmbedder, SentenceSegmenter


class SemanticChunker:
    
    """
    Сервис для разбиения текста на семантические чанки.

    Использует три вспомогательных компонента:
        - SentenceEmbedder: для получения векторных представлений 
        предложений.
        - SentenceChunker: для вычисления схожести между предложениями.
        - SentenceSegmenter: для сегментации текста на семантические 
        чанки на основе метрик схожести.

    Атрибуты:
        _chunker (SentenceChunker): компонент для вычисления схожести 
        между предложениями.
        _embedder (SentenceEmbedder): компонент для получения 
        эмбеддингов предложений.
        _segmenter (SentenceSegmenter): компонент для разбиения текста 
        на чанки.
    """
    
    __slots__ = ('_chunker', '_embedder', '_segmenter')
    
    def __init__(
        self,
        chunker: SentenceChunker,
        embedder: SentenceEmbedder,
        segmenter: SentenceSegmenter,
    ) -> None:
        """
        Инициализация SemanticChunker с необходимыми сервисами.

        Args:
            chunker (SentenceChunker): компонент для вычисления схожести
            предложений.
            embedder (SentenceEmbedder): компонент для получения 
            эмбеддингов предложений.
            segmenter (SentenceSegmenter): компонент для разбиения 
            текста на семантические чанки.
        """
        
        self._chunker: SentenceChunker = chunker
        self._embedder: SentenceEmbedder = embedder
        self._segmenter: SentenceSegmenter = segmenter
        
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
        # Получаем векторные представления предложений
        embeddings: np.ndarray = self._embedder.embed(sentences)
        # Вычисляем схожесть между соседними предложениями
        similarities = np.sum(
            embeddings[:-1] * embeddings[1:], axis=1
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