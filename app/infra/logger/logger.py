import logging
import sys
from logging import Formatter, Logger, StreamHandler
from typing import Any


class Logger:
    """
    Класс-обёртка над стандартным логгером Python.

    Предоставляет удобный интерфейс для логирования сообщений с разными 
    уровнями (INFO, DEBUG, WARNING, ERROR, EXCEPTION) и гарантирует 
    единое форматирование и вывод в stdout. Использует singleton-подход 
    через имя логгера "app".

    Методы:
        get() -> logging.Logger: Возвращает внутренний объект логгера.
        info(msg, *args, **kwargs) -> None: Логирование информационного 
        сообщения.
        debug(msg, *args, **kwargs) -> None: Логирование отладочного 
        сообщения.
        warning(msg, *args, **kwargs) -> None: Логирование 
        предупреждения.
        error(msg, *args, **kwargs) -> None: Логирование ошибки.
        exception(msg, *args, **kwargs) -> None: Логирование ошибки с 
        трассировкой исключения.
    """

    def __init__(self) -> None:
        """
        Инициализация логгера.

        Создаёт логгер с именем "app", уровнем INFO и форматированием 
        сообщений.
        Если обработчики уже добавлены, новые не создаются.
        """
        self.logger: Logger = logging.getLogger("app")
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False

        if not self.logger.handlers:
            handler: StreamHandler = StreamHandler(sys.stdout)
            formatter: Formatter = Formatter(
                "[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

    def get(self) -> logging.Logger:
        """
        Получение внутреннего объекта логгера.

        Returns:
            logging.Logger: Встроенный объект логгера.

        """
        return self.logger

    def info(self, msg: str, *args: Any, **kwargs: Any) -> None:
        """
        Логирование информационного сообщения.

        Args:
            msg (str): Текст сообщения.
            *args, **kwargs: Дополнительные аргументы для метода 
            logging.info.

        """
        self.get().info(msg, *args, **kwargs)

    def debug(self, msg: str, *args: Any, **kwargs: Any) -> None:
        """
        Логирование отладочного сообщения.

        Args:
            msg (str): Текст сообщения.
            *args, **kwargs: Дополнительные аргументы для метода 
            logging.debug.

        """
        self.get().debug(msg, *args, **kwargs)

    def warning(self, msg: str, *args: Any, **kwargs: Any) -> None:
        """
        Логирование предупреждения.

        Args:
            msg (str): Текст сообщения.
            *args, **kwargs: Дополнительные аргументы для метода 
            logging.warning.

        """
        self.get().warning(msg, *args, **kwargs)

    def error(self, msg: str, *args: Any, **kwargs: Any) -> None:
        """
        Логирование ошибки.

        Args:
            msg (str): Текст сообщения.
            *args, **kwargs: Дополнительные аргументы для метода 
            logging.error.

        """
        self.get().error(msg, *args, **kwargs)

    def exception(self, msg: str, *args: Any, **kwargs: Any) -> None:
        """
        Логирование ошибки с трассировкой исключения.

        Args:
            msg (str): Текст сообщения.
            *args, **kwargs: Дополнительные аргументы для метода 
            logging.exception.

        """
        self.get().exception(msg, *args, **kwargs)
