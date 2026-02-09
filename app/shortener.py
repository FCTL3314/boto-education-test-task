import random
import re
import string
from typing import Optional
from urllib.parse import urlparse

from app.database import code_exists

BASE62_ALPHABET = string.digits + string.ascii_lowercase + string.ascii_uppercase

DEFAULT_CODE_LENGTH = 6

MAX_URL_LENGTH = 2048


def generate_short_code(length: int = DEFAULT_CODE_LENGTH) -> str:
    return "".join(random.choices(BASE62_ALPHABET, k=length))


def generate_unique_code(max_attempts: int = 10) -> str:
    for attempt in range(max_attempts):
        length = DEFAULT_CODE_LENGTH + (attempt // 3)
        code = generate_short_code(length)

        if not code_exists(code):
            return code

    raise RuntimeError(f"Failed to generate unique code after {max_attempts} attempts")


def validate_url(url: str) -> bool:
    if not url or len(url) > MAX_URL_LENGTH:
        return False

    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc]) and result.scheme in [
            "http",
            "https",
        ]
    except Exception:
        return False


def validate_custom_code(code: str) -> tuple[bool, Optional[str]]:
    if not code:
        return False, "Code cannot be empty"

    if len(code) < 3:
        return False, "Code must be at least 3 characters long"

    if len(code) > 20:
        return False, "Code cannot be longer than 20 characters"

    if not re.match(r"^[a-zA-Z0-9_-]+$", code):
        return False, "Code can only contain letters, numbers, hyphens, and underscores"

    reserved_codes = ["shorten", "api", "admin", "docs", "redoc", "openapi.json"]
    if code.lower() in reserved_codes:
        return False, f"Code '{code}' is reserved and cannot be used"

    return True, None


def sanitize_url(url: str) -> str:
    return url.strip()
