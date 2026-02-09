import sqlite3

import pytest

from app import database


def test_init_db(test_db):
    assert test_db.exists()

    with database.get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='urls'"
        )
        result = cursor.fetchone()
        assert result is not None
        assert result[0] == "urls"


def test_create_url(test_db):
    code = "abc123"
    url = "https://example.com"

    result = database.create_url(code, url)

    assert result["code"] == code
    assert result["original_url"] == url
    assert result["created_at"] is not None


def test_create_url_duplicate_code(test_db):
    code = "duplicate"
    url1 = "https://example.com"
    url2 = "https://google.com"

    database.create_url(code, url1)

    with pytest.raises(sqlite3.IntegrityError):
        database.create_url(code, url2)


def test_get_url_by_code(test_db):
    code = "test123"
    url = "https://example.com"

    database.create_url(code, url)
    result = database.get_url_by_code(code)

    assert result is not None
    assert result["code"] == code
    assert result["original_url"] == url


def test_get_url_by_code_not_found(test_db):
    result = database.get_url_by_code("nonexistent")
    assert result is None


def test_update_url(test_db):
    code = "update123"
    old_url = "https://example.com"
    new_url = "https://newexample.com"

    database.create_url(code, old_url)
    result = database.update_url(code, new_url)

    assert result is not None
    assert result["code"] == code
    assert result["original_url"] == new_url
    assert result["updated_at"] is not None


def test_update_url_not_found(test_db):
    result = database.update_url("nonexistent", "https://example.com")
    assert result is None


def test_delete_url(test_db):
    code = "delete123"
    url = "https://example.com"

    database.create_url(code, url)
    deleted = database.delete_url(code)

    assert deleted is True

    result = database.get_url_by_code(code)
    assert result is None


def test_delete_url_not_found(test_db):
    deleted = database.delete_url("nonexistent")
    assert deleted is False


def test_code_exists(test_db):
    code = "exists123"
    url = "https://example.com"

    assert database.code_exists(code) is False

    database.create_url(code, url)

    assert database.code_exists(code) is True
