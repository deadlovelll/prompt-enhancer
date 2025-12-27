import logging
import unittest
from unittest.mock import MagicMock, patch

from infra.logger import Logger


class TestLogger(unittest.TestCase):

    @patch("logging.getLogger")
    def test_logger_initialization_adds_handler(self, mock_get_logger):
        mock_logger: MagicMock = MagicMock(spec=logging.Logger)
        mock_logger.handlers = []
        mock_get_logger.return_value = mock_logger

        logger: Logger = Logger()

        mock_get_logger.assert_called_once_with("app")
        self.assertEqual(mock_logger.setLevel.call_args[0][0], logging.INFO)
        self.assertFalse(mock_logger.propagate)
        self.assertEqual(len(mock_logger.addHandler.call_args_list), 1)

    @patch("logging.getLogger")
    def test_info_calls_logger_info(self, mock_get_logger):
        mock_logger: MagicMock = MagicMock(spec=logging.Logger)
        mock_logger.handlers = []  # обязательно
        mock_get_logger.return_value = mock_logger

        logger: Logger = Logger()
        logger.info("test message", extra="data")

        mock_logger.info.assert_called_once_with("test message", extra="data")

    @patch("logging.getLogger")
    def test_debug_calls_logger_debug(self, mock_get_logger):
        mock_logger: MagicMock = MagicMock(spec=logging.Logger)
        mock_logger.handlers = []
        mock_get_logger.return_value = mock_logger

        logger: Logger = Logger()
        logger.debug("debug message")

        mock_logger.debug.assert_called_once_with("debug message")

    @patch("logging.getLogger")
    def test_warning_calls_logger_warning(self, mock_get_logger):
        mock_logger: MagicMock = MagicMock(spec=logging.Logger)
        mock_logger.handlers = []
        mock_get_logger.return_value = mock_logger

        logger: Logger = Logger()
        logger.warning("warning message")

        mock_logger.warning.assert_called_once_with("warning message")

    @patch("logging.getLogger")
    def test_error_calls_logger_error(self, mock_get_logger):
        mock_logger: MagicMock = MagicMock(spec=logging.Logger)
        mock_logger.handlers = []
        mock_get_logger.return_value = mock_logger

        logger: Logger = Logger()
        logger.error("error message")

        mock_logger.error.assert_called_once_with("error message")

    @patch("logging.getLogger")
    def test_exception_calls_logger_exception(self, mock_get_logger):
        mock_logger: MagicMock = MagicMock(spec=logging.Logger)
        mock_logger.handlers = []
        mock_get_logger.return_value = mock_logger

        logger: Logger = Logger()
        logger.exception("exception message")

        mock_logger.exception.assert_called_once_with("exception message")
