from domain.user.model import User
from infra.db.text.query.model import ElasticQuery


class SearchQueryBuilder:
    """
    Класс для построения Elasticsearch-запросов на основе списка 
    токенов. Используется для полнотекстового поиска с учетом точных 
    фраз, мульти-полей и рескоринга топ-N результатов.
    """

    def build(
        self,
        user: User,
        text: str,
    ) -> ElasticQuery:
        """
        Формирует Elasticsearch-запрос из списка токенов.

        Алгоритм работы:
        - Объединяет токены в единую строку запроса.
        - Вычисляет параметр `minimum_should_match` в зависимости от 
        числа токенов.
        - Создаёт булев запрос с:
            1. `match_phrase` для точного совпадения фразы с высоким 
            весом.
            2. `multi_match` на типе best_fields с оператором AND и 
            учётом опечаток.
            3. `multi_match` на типе cross_fields для повышения recall.
        - Добавляет рескоринг для топ-50 результатов для улучшения 
        ранжирования top-k.

        Аргументы:
            tokens (list[str]): Список токенов/слов для поиска.

        Возвращает:
            ElasticQuery: Словарь, представляющий Elasticsearch-запрос.
                Если список `tokens` пустой, возвращается запрос 
                `match_all` с size=5.
        """
        if not text:
            # Защитный вариант: empty match -> match_all
            return {"query": {"match_all": {}}}

        # Получаем количетсво токенов
        n: int = len(text.split(' '))
        # Рассчитываем процент совпадения условий
        # на основе количества токенов
        min_should = self._compute_min_should_match(n)

        # Формируем запрос в базу данных
        query: ElasticQuery = {
            "query": {
                "bool": {
                    # Фильтрация по уровню доступа.
                    # Используем filter, а не must, потому что:
                    # 1. Условие не влияет на score (релевантность)
                    # 2. Elasticsearch кэширует filter-запросы
                    # 3. Это логическое ограничение доступа, а не поиск
                    "filter": [
                        {
                            "range": {
                                "access_level": {
                                    "lte": user.access_level,
                                },
                            },
                        },
                    ],
                    # "should" — OR-клаузулы, хотя мы
                    # используем minimum_should_match,
                    # чтобы требовать часть из них
                    "should": [
                        {
                            # Фразовый поиск: ищем документы,
                            # где слова идут подряд
                            # (с небольшой гибкостью)
                            "match_phrase": {
                                "text": {
                                    # текст запроса
                                    "query": text,
                                    # разрешаем, чтобы между
                                    # словами было до 1 лишнего слова
                                    "slop": 1,
                                    # сильный вес для точного
                                    # совпадения фразы
                                    "boost": 5,
                                },
                            },
                        },
                        {
                            # Multi-match: учитываем совпадения
                            # всех слов в поле text
                            "multi_match": {
                                "query": text,
                                # выбираем лучшее совпадение
                                # среди указанных полей
                                "type": "best_fields",
                                # поле text с повышенным весом (2x)
                                "fields": ["text^2"],
                                # все термы должны присутствовать
                                "operator": "and",
                                # допускаем опечатки и различные формы слов
                                "fuzziness": "AUTO",
                                # чуть меньший вес, чем у фразы
                                "boost": 2,
                            },
                        },
                        {
                            # Multi-match: учитываем
                            # распределение слов по полю,
                            # повышаем recall
                            "multi_match": {
                                "query": text,
                                # слова могут быть
                                # распределены по полям
                                "type": "cross_fields",
                                # одно поле, можно
                                # добавить несколько
                                "fields": ["text"],
                                # хотя бы одно совпадение
                                "operator": "or",
                                # комбинируем score по разным полям
                                "tie_breaker": 0.3,
                                # базовый вес
                                "boost": 1,
                            },
                        },
                    ],
                    # Требуется, чтобы определённое
                    # количество should-клаузул совпало
                    "minimum_should_match": min_should,
                    # динамически рассчитывается
                    # по длине запроса
                },
            },

            # Дополнительное «дорогое» уточнение для
            # топ-50 результатов, повышает качество top-k
            "rescore": {
                # количество документов,
                # к которым применяем рескор
                "window_size": 50,
                "query": {
                    "rescore_query": {
                        "match_phrase": {
                            "text": {
                                "query": text,
                                 # чуть больше гибкости
                                 # для рескора
                                "slop": 3,
                            },
                        },
                    },
                    # вес исходного score
                    "query_weight": 0.7,
                    # вес рескоринга (более приоритетен)
                    "rescore_query_weight": 2.0,
                },
            },
        }
        return query

    def _compute_min_should_match(
        self,
        n_tokens: int,
    ) -> str:
        """
        Вычисляет значение `minimum_should_match` для bool-запроса 
        Elasticsearch.

        Параметры:
            n_tokens (int): Количество токенов в запросе.

        Возвращает:
            str: Процентное значение, определяющее, сколько условий 
            `should` должно быть выполнено.
        """
        if n_tokens <= 1:
            return "100%"
        if n_tokens == 2:
            return "100%"
        if n_tokens == 3:
            return "90%"
        if 4 <= n_tokens <= 5:
            return "75%"
        if 6 <= n_tokens <= 9:
            return "60%"
        return "50%"
