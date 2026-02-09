import sqlite3
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app


@pytest.fixture(scope="function")
def test_db():
    temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
    temp_db_path = Path(temp_db.name)
    temp_db.close()

    original_db_path = database.DB_PATH
    database.DB_PATH = temp_db_path

    database.init_db()

    yield temp_db_path

    database.DB_PATH = original_db_path
    temp_db_path.unlink(missing_ok=True)


@pytest.fixture(scope="function")
def client(test_db):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_url():
    return "https://www.example.com/very/long/url/that/needs/shortening"


@pytest.fixture
def sample_urls():
    return [
        "https://www.example.com/page1",
        "https://www.example.com/page2",
        "https://www.google.com/search?q=test",
    ]
