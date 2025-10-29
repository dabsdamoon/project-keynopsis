"""
Logging configuration for Keynopsis MVP
"""

import sys
from loguru import logger
from .config import Config


def setup_logger():
    """Configure logger"""
    # Remove default handler
    logger.remove()

    # Add console handler with formatting
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> | <level>{message}</level>",
        level=Config.LOG_LEVEL,
        colorize=True
    )

    # Add file handler for errors
    log_file = Config.get_data_dir() / 'keynopsis.log'
    logger.add(
        log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} | {message}",
        level="WARNING",
        rotation="10 MB",
        retention="30 days",
        compression="zip"
    )

    return logger


def get_logger():
    """Get configured logger"""
    return logger


# Initialize logger on import
setup_logger()


if __name__ == '__main__':
    # Test logger
    logger.info("Logger initialized successfully")
    logger.debug("This is a debug message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
