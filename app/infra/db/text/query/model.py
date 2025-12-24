from typing import TypedDict


class ElasticQuery(TypedDict, total=False):
    """
    Тип для описания Elasticsearch-запроса.

    Атрибуты:
        size (int, optional): Количество возвращаемых результатов.
        timeout (str, optional): Максимальное время выполнения запроса, 
        например "200ms".
        track_total_hits (bool, optional): Флаг подсчёта общего числа 
        найденных документов.
        query (dict, optional): Основной блок запроса, обычно с 
        bool/match/multi_match.
        rescore (dict, optional): Блок рескоринга для уточнения 
        ранжирования top-k результатов.
    """

    size: int
    timeout: str
    track_total_hits: bool
    query: dict
    rescore: dict
