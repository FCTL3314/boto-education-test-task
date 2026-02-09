<div align="center">
  <h1>🔗 URL Shortener</h1>
  <p>FastAPI based service for URL shortening with SQLite database.</p>

[![Python](https://img.shields.io/badge/Python-3.12+-3777A7?style=flat-square)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-009688?style=flat-square)](https://fastapi.tiangolo.com/)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=flat-square)](https://www.sqlite.org/)
[![Pytest](https://img.shields.io/badge/Pytest-Passed-2dad3f?style=flat-square)](https://docs.pytest.org/)
[![Uvicorn](https://img.shields.io/badge/Uvicorn-0.27+-5E4F22?style=flat-square)](https://www.uvicorn.org/)

</div>

# 📖 Table of contents

- [📃 Description](#-description)
- [🔥 Features](#-features)
- [💽 Local installation](#-local-installation)
- [🚀 Quick start](#-quick-start)
- [📡 API endpoints](#-api-endpoints)
- [🧪 Testing](#-testing)
- [📊 Project structure](#-project-structure)
- [⚙️ Configuration](#️-configuration)

<details open><summary><h1>📃 Description</h1></summary>

This FastAPI application provides a **simple and efficient URL shortening service** that allows users to **create short links** from long URLs, **redirect to original URLs**, and **manage shortened links** through a RESTful API.

The service uses **SQLite database without ORM** for data persistence, implements **base62 encoding** for generating unique short codes, and includes **comprehensive logging** and **error handling**. It's designed as a **test project** demonstrating clean code architecture, proper testing practices, and REST API design principles.

The API enables developers to integrate URL shortening functionality into their applications, allowing users to **shorten URLs**, **create custom short codes**, **update existing links**, and **delete shortened URLs** when needed.

</details>

> [!NOTE]
> #### This project was created as a test assignment for a Middle Backend Developer position.

<details><summary><h1>🔥 Features</h1></summary>

* **RESTful API** with FastAPI framework
* **URL shortening** with automatic code generation
* **Custom short codes** support
* **URL management** (create, read, update, delete)
* **SQLite database** without ORM
* **Base62 encoding** for short code generation
* **URL validation** (HTTP/HTTPS only)
* **Comprehensive logging** (file and console)
* **Automatic API documentation** (Swagger/ReDoc)
* **Full test coverage** (27 tests)
* **Error handling** with proper HTTP status codes

</details>

<details><summary><h1>💽 Local installation</h1></summary>

### Prerequisites

* Python 3.12 or higher
* pip package manager

### Installation steps

1. #### Clone or download the repository:
   ```bash
   git clone <repository-url>
   cd boto-education-test-task
   ```

2. #### Create virtual environment:
   ```bash
   python3.12 -m venv venv
   source venv/bin/activate
   ```
   On Windows: `venv\Scripts\activate`

3. #### Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   Or with pyproject.toml:
   ```bash
   pip install -e ".[dev]"
   ```

4. #### Run the application:
   ```bash
   uvicorn app.main:app --reload
   ```

5. #### Access the application:
   * API: `http://127.0.0.1:8000`
   * Swagger UI: `http://127.0.0.1:8000/docs`
   * ReDoc: `http://127.0.0.1:8000/redoc`

</details>

<details><summary><h1>🚀 Quick start</h1></summary>

### Basic usage

1. #### Start the application:
   ```bash
   uvicorn app.main:app --reload
   ```

2. #### Create a shortened URL:
   ```bash
   curl -X POST "http://127.0.0.1:8000/shorten" \
     -H "Content-Type: application/json" \
     -d '{"url": "https://www.example.com/very/long/url"}'
   ```

   Response:
   ```json
   {
     "short_url": "http://127.0.0.1:8000/abc123",
     "code": "abc123",
     "original_url": "https://www.example.com/very/long/url",
     "created_at": "2024-01-15T10:30:00",
     "updated_at": null
   }
   ```

3. #### Redirect to original URL:
   Open in browser: `http://127.0.0.1:8000/abc123`
   
   Or use curl:
   ```bash
   curl -L "http://127.0.0.1:8000/abc123"
   ```

### Advanced examples

#### Create URL with custom code:
```bash
curl -X POST "http://127.0.0.1:8000/shorten" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.example.com", "custom_code": "my-link"}'
```

#### Update URL:
```bash
curl -X PUT "http://127.0.0.1:8000/abc123" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.newexample.com"}'
```

#### Delete URL:
```bash
curl -X DELETE "http://127.0.0.1:8000/abc123"
```

</details>

<details><summary><h1>📡 API endpoints</h1></summary>

### POST /shorten

Creates a shortened URL.

**Request body:**
```json
{
  "url": "https://www.example.com",
  "custom_code": "optional-custom-code"
}
```

**Response codes:**
* `201` - Successfully created
* `400` - Invalid URL or code format
* `409` - Code already exists
* `422` - Validation error

### GET /{code}

Redirects to the original URL.

**Response codes:**
* `302` - Redirect to original URL
* `404` - Code not found

### PUT /{code}

Updates the original URL for an existing code.

**Request body:**
```json
{
  "url": "https://www.newexample.com"
}
```

**Response codes:**
* `200` - Successfully updated
* `400` - Invalid URL
* `404` - Code not found
* `422` - Validation error

### DELETE /{code}

Deletes a shortened URL.

**Response codes:**
* `200` - Successfully deleted
* `404` - Code not found

### GET /

Returns API information and available endpoints.

</details>

<details><summary><h1>🧪 Testing</h1></summary>

### Run all tests

```bash
pytest .
```

</details>
