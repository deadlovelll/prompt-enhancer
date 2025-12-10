class SignalNormalizer:
    
    def normalize(self, docs) -> tuple[list[float], list[float]]:        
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