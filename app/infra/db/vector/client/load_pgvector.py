import psycopg

VECTOR_OID = 0

def dump_vector(v: list[float]) -> str:
    return "[" + ",".join(map(str, v)) + "]"

def load_vector(s: str) -> list[float]:
    s = s.strip("[]")
    if not s:
        return []
    return list(map(float, s.split(",")))


async def load_pgvector(conn: psycopg.AsyncConnection):
    """Регистрирует кастомные адаптеры pgvector для соединения"""
    info = await psycopg.types.TypeInfo.fetch(conn, "vector")
    conn.adapters.register_loader(info.oid, load_vector)
    conn.adapters.register_dumper(list, dump_vector, oid=info.oid)
