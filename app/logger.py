import logging
import sys
from pathlib import Path

LOG_DIR = Path(__file__).parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "url_shortener.log"


def setup_logger(
    name: str = "url_shortener", level: int = logging.INFO
) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(level)

    if logger.handlers:
        return logger

    detailed_formatter = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    simple_formatter = logging.Formatter(
        fmt="%(asctime)s - %(levelname)s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


logger = setup_logger()


def log_request(method: str, path: str, client: str = "unknown") -> None:
    logger.info(f"Request: {method} {path} from {client}")


def log_response(status_code: int, path: str, duration_ms: float = 0) -> None:
    logger.info(f"Response: {status_code} for {path} ({duration_ms:.2f}ms)")


def log_database_operation(operation: str, details: str = "") -> None:
    logger.debug(f"Database {operation}: {details}")


def log_error(error: Exception, context: str = "") -> None:
    logger.error(
        f"Error in {context}: {type(error).__name__}: {str(error)}", exc_info=True
    )
