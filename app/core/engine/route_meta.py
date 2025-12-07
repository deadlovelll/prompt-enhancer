from typing import Any

NO_REGISTER_ROUTES_ERROR: str = (
    '{} обьект класса не имеет метода `register_routes`.'
)


class NoRegisterRoutesError(ValueError):
    """
    Ошибка для вызова в ситуациях, когда нет метода для регистрации
    роутера в указателе на объект.
    """
    pass


class RouterMeta(type):
    
    """
    Метакласс, обеспечивающий фабрику для определения роутеров во 
    время инициализации их классов.
    """

    NO_REGISTER_ROUTES_ERROR: str = (
        '{} класс объекта не имеет `register_routes` метод.'
    )
    
    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        """
        Метод для создании класса.
        """
        self._validate_required_methods_existence()
        instance = super().__call__(*args, **kwargs)
        instance.register_routes()
        return instance
        
    def _validate_required_methods_existence(self) -> None:
        """
        Валидирует существование требуемых методов в производном
        классе.
        """
        if not hasattr(self, 'register_routes'):
            cls_name = self.__name__
            err_msg = self.NO_REGISTER_ROUTES_ERROR.format(cls_name)
            raise NoRegisterRoutesError(err_msg)
