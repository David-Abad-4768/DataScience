import logging
from app.crosscutting.logger import get_logger
from app.core import constants


def test_get_logger_with_custom_name():
    # Request a logger with a custom name
    logger = get_logger("custom_logger")

    # Ensure it's a Logger instance and name matches
    assert isinstance(logger, logging.Logger)
    assert logger.name == "custom_logger"


def test_get_logger_with_default_name():
    # Request a logger with name=None
    logger = get_logger(None)

    # Ensure it's a Logger instance and uses the default name
    assert isinstance(logger, logging.Logger)
    assert logger.name == constants.APP_NAME
