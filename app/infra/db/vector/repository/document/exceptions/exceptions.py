from psycopg.errors import (
    OperationalError, 
    ProgrammingError, 
    DataError, 
    IntegrityError, 
    InternalError, 
    NotSupportedError,
)

DATABASE_EXCEPTIONS = (
    OperationalError,
    ProgrammingError,
    DataError,
    IntegrityError,
    InternalError,
    NotSupportedError,
)
