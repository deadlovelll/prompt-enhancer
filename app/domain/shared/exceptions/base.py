class DomainException(Exception):
    """
    Базовое исключение доменного уровня.
    """

    def __init__(self, message: str = ""):
        super().__init__(message or self.__doc__)
        self.message = message or self.__doc__
