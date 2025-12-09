from typing import TypedDict

class ElasticQuery(TypedDict, total=False):
    size: int
    timeout: str
    track_total_hits: bool
    query: dict
    rescore: dict