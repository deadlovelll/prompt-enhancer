class SignalNormalizer:
    
    """
    Класс для нормализации скорингов документов.

    Нормализует значения полнотекстового (BM25) и векторного поиска
    с помощью min-max нормализации, чтобы привести их к диапазону 
    [0, 1].
    """

    def normalize(self, docs) -> tuple[list[float], list[float]]:
        
        """
        Нормализует значения text_score и vector_score документов.

        Args:
            docs (list[Document]): Список документов с заполненными
                                   полями text_score и vector_score.

        Returns:
            tuple[list[float], list[float]]: 
                - bm25_norm: нормализованные скоры по полнотекстовому 
                поиску.
                - vec_norm: нормализованные скоры по векторному поиску.
        """
        
        # Извлекаем текущие значения полнотекстового поиска
        bm25_scores: list[float] = [d.text_score for d in docs]
        # Извлекаем текущие значения векторного поиска
        vec_scores: list[float]  = [d.vector_score for d in docs]

        # Получаем нормализованные значения
        # полнотекстового поиска
        bm25_norm: list[float] = self._normalize_values(bm25_scores)
        # Получаем возвращаем нормализованные
        # значения векторного поиска
        vec_norm: list[float] = self._normalize_values(vec_scores)

        # Возвращаем нормализованные скоры
        return bm25_norm, vec_norm

    def _normalize_values(self, values: list[float]) -> list[float]:
        
        """
        Выполняет min-max нормализацию списка чисел.

        Если все значения одинаковы, возвращает список нулей.

        Args:
            values (list[float]): Список числовых значений.

        Returns:
            list[float]: Нормализованный список значений в диапазоне 
            [0, 1].
        """
        
        # Если нет значений - возвращаем пустой список
        if not values:
            return []
        # Получаем минимальные и максимальные значения
        mn, mx = min(values), max(values)
        # Если разница дает 0 - возвращаем
        # соответствующее количество нулей в массиве
        if mx - mn == 0:
            return [0.0 for _ in values]
        # min-max normalization: смещаем значения
        # относительно минимума и делим на разброс
        return [(v - mn) / (mx - mn) for v in values]
