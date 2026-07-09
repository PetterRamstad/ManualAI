import logging

from app.core.config import get_settings
from app.core.logging import configure_logging


def test_configure_logging_sets_configured_log_level():
    configure_logging()

    settings = get_settings()
    root_logger = logging.getLogger()

    expected_level = getattr(logging, settings.log_level.upper())

    assert root_logger.level == expected_level
