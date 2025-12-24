from psycopg.errors import (
    DataError,
    IntegrityError,
    InternalError,
    NotSupportedError,
    OperationalError,
    ProgrammingError,
)

VECTOR_DATABASE_EXCEPTIONS = (
    OperationalError,
    ProgrammingError,
    DataError,
    IntegrityError,
    InternalError,
    NotSupportedError,
)
