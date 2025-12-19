from psycopg.errors import (
    DataError,
    IntegrityError,
    InternalError,
    NotSupportedError,
    OperationalError,
    ProgrammingError,
)

DATABASE_EXCEPTIONS = (
    OperationalError,
    ProgrammingError,
    DataError,
    IntegrityError,
    InternalError,
    NotSupportedError,
)
