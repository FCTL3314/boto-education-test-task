import pytest


def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    data = response.json()
    assert "service" in data
    assert "version" in data
    assert "endpoints" in data


def test_shorten_url_success(client, sample_url):
    response = client.post("/shorten", json={"url": sample_url})

    assert response.status_code == 201
    data = response.json()
    assert "short_url" in data
    assert "code" in data
    assert "original_url" in data
    assert data["original_url"] == sample_url
    assert len(data["code"]) >= 6


def test_shorten_url_with_custom_code(client, sample_url):
    custom_code = "custom123"

    response = client.post(
        "/shorten", json={"url": sample_url, "custom_code": custom_code}
    )

    assert response.status_code == 201
    data = response.json()
    assert data["code"] == custom_code


def test_shorten_url_invalid_url(client):
    invalid_urls = [
        "not-a-url",
        "ftp://example.com",
        "javascript:alert('xss')",
        "",
    ]

    for invalid_url in invalid_urls:
        response = client.post("/shorten", json={"url": invalid_url})
        assert response.status_code == 422


def test_shorten_url_custom_code_too_short(client, sample_url):
    response = client.post("/shorten", json={"url": sample_url, "custom_code": "ab"})

    assert response.status_code == 422


def test_shorten_url_custom_code_invalid_chars(client, sample_url):
    response = client.post(
        "/shorten", json={"url": sample_url, "custom_code": "test@123"}
    )

    assert response.status_code == 400


def test_shorten_url_reserved_code(client, sample_url):
    response = client.post(
        "/shorten", json={"url": sample_url, "custom_code": "shorten"}
    )

    assert response.status_code == 400


def test_shorten_url_duplicate_custom_code(client, sample_url):
    custom_code = "duplicate"

    response1 = client.post(
        "/shorten", json={"url": sample_url, "custom_code": custom_code}
    )
    assert response1.status_code == 201

    response2 = client.post(
        "/shorten", json={"url": "https://different.com", "custom_code": custom_code}
    )
    assert response2.status_code == 409


def test_redirect_success(client, sample_url):
    create_response = client.post("/shorten", json={"url": sample_url})
    code = create_response.json()["code"]

    response = client.get(f"/{code}", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["location"] == sample_url


def test_redirect_not_found(client):
    response = client.get("/nonexistent123")

    assert response.status_code == 404


def test_update_url_success(client, sample_url):
    create_response = client.post("/shorten", json={"url": sample_url})
    code = create_response.json()["code"]

    new_url = "https://newexample.com"
    update_response = client.put(f"/{code}", json={"url": new_url})

    assert update_response.status_code == 200
    data = update_response.json()
    assert data["original_url"] in [new_url, new_url + "/"]
    assert data["updated_at"] is not None


def test_update_url_not_found(client):
    response = client.put("/nonexistent123", json={"url": "https://example.com"})

    assert response.status_code == 404


def test_update_url_invalid(client, sample_url):
    create_response = client.post("/shorten", json={"url": sample_url})
    code = create_response.json()["code"]

    response = client.put(f"/{code}", json={"url": "not-a-valid-url"})

    assert response.status_code == 422


def test_delete_url_success(client, sample_url):
    create_response = client.post("/shorten", json={"url": sample_url})
    code = create_response.json()["code"]

    delete_response = client.delete(f"/{code}")

    assert delete_response.status_code == 200
    data = delete_response.json()
    assert data["code"] == code

    get_response = client.get(f"/{code}")
    assert get_response.status_code == 404


def test_delete_url_not_found(client):
    response = client.delete("/nonexistent123")

    assert response.status_code == 404


def test_multiple_urls(client, sample_urls):
    codes = []

    for url in sample_urls:
        response = client.post("/shorten", json={"url": url})
        assert response.status_code == 201
        codes.append(response.json()["code"])

    assert len(codes) == len(set(codes))

    for code, url in zip(codes, sample_urls):
        response = client.get(f"/{code}", follow_redirects=False)
        assert response.status_code == 302
        assert response.headers["location"] == url


def test_full_lifecycle(client, sample_url):
    create_response = client.post("/shorten", json={"url": sample_url})
    assert create_response.status_code == 201
    code = create_response.json()["code"]

    redirect_response = client.get(f"/{code}", follow_redirects=False)
    assert redirect_response.status_code == 302
    assert redirect_response.headers["location"] == sample_url

    new_url = "https://updated.com"
    update_response = client.put(f"/{code}", json={"url": new_url})
    assert update_response.status_code == 200

    redirect_response = client.get(f"/{code}", follow_redirects=False)
    assert redirect_response.status_code == 302
    assert redirect_response.headers["location"] in [new_url, new_url + "/"]

    delete_response = client.delete(f"/{code}")
    assert delete_response.status_code == 200

    not_found_response = client.get(f"/{code}")
    assert not_found_response.status_code == 404
