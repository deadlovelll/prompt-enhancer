from infra.db.text.repository.document.query.model import ElasticQuery


class SearchQueryBuilder:
    
    def build(self, tokens: list[str]) -> ElasticQuery:
        # Обьдиняем все токены в запрос
        user_query: str = " ".join(tokens).strip()
        if not user_query:
            # Защитный вариант: empty match -> match_all
            return {"size": 5, "query": {"match_all": {}}}
        
        # Получаем количетсво токенов
        n: int = len(tokens)
        # Рассчитываем процент совпадения условий 
        # на основе количества токенов
        min_should = self._compute_min_should_match(n)
        
        # Формируем запрос в базу данных
        query: ElasticQuery = {
            # Количество требуемых реузльтатов - 5 
            "size": 5,
            # Ставим максимально допустимое время на запрос
            "timeout": "200ms",
            # Отключает подсчет найденных документов
            "track_total_hits": False,
            "query": {
                "bool": {
                    # "should" — OR-клаузулы, хотя мы 
                    # используем minimum_should_match, 
                    # чтобы требовать часть из них
                    "should": [
                        {
                            # Фразовый поиск: ищем документы, 
                            # где слова идут подряд 
                            # (с небольшой гибкостью)
                            "match_phrase": {
                                "content": {
                                     # текст запроса
                                    "query": user_query, 
                                    # разрешаем, чтобы между 
                                    # словами было до 1 лишнего слова
                                    "slop": 1,  
                                    # сильный вес для точного 
                                    # совпадения фразы          
                                    "boost": 5          
                                }
                            }
                        },
                        {
                            # Multi-match: учитываем совпадения 
                            # всех слов в поле content
                            "multi_match": {
                                "query": user_query,
                                 # выбираем лучшее совпадение 
                                 # среди указанных полей
                                "type": "best_fields",
                                # поле content с повышенным весом (2x)
                                "fields": ["content^2"],
                                # все термы должны присутствовать
                                "operator": "and",      
                                 # допускаем опечатки и различные формы слов
                                "fuzziness": "AUTO",
                                 # чуть меньший вес, чем у фразы   
                                "boost": 2              
                            }
                        },
                        {
                            # Multi-match: учитываем 
                            # распределение слов по полю, 
                            # повышаем recall
                            "multi_match": {
                                "query": user_query,
                                # слова могут быть 
                                # распределены по полям
                                "type": "cross_fields",
                                # одно поле, можно 
                                # добавить несколько
                                "fields": ["content"], 
                                # хотя бы одно совпадение
                                "operator": "or",
                                # комбинируем score по разным полям       
                                "tie_breaker": 0.3,
                                # базовый вес    
                                "boost": 1              
                            }
                        }
                    ],
                    # Требуется, чтобы определённое 
                    # количество should-клаузул совпало
                    "minimum_should_match": min_should
                    # динамически рассчитывается 
                    # по длине запроса
                }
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
                            "content": {
                                "query": user_query,
                                 # чуть больше гибкости 
                                 # для рескора
                                "slop": 3,
                            }
                        }
                    },
                    # вес исходного score
                    "query_weight": 0.7, 
                    # вес рескоринга (более приоритетен)    
                    "rescore_query_weight": 2.0,
                }
            }
        }
        return query
            
    def _compute_min_should_match(
        self, 
        n_tokens: int,
    ) -> str:
        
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