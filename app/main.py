import sqlite3
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import RedirectResponse

from app.database import (
    code_exists,
    create_url,
    delete_url,
    get_url_by_code,
    init_db,
    update_url,
)
from app.logger import (
    log_database_operation,
    log_error,
    log_request,
    log_response,
    logger,
)
from app.schemas import URLCreate, URLDeleteResponse, URLResponse, URLUpdate
from app.shortener import (
    generate_unique_code,
    sanitize_url,
    validate_custom_code,
    validate_url,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Initializing database...")
    init_db()
    logger.info("Database initialized successfully")
    yield
    logger.info("Shutting down application")


app = FastAPI(
    title="URL Shortener API",
    description="Simple and fast URL shortening service",
    version="0.1.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()

    client = request.client.host if request.client else "unknown"

    log_request(request.method, request.url.path, client)

    response = await call_next(request)

    duration_ms = (time.time() - start_time) * 1000

    log_response(response.status_code, request.url.path, duration_ms)

    return response


@app.get("/", tags=["Root"])
async def root():
    return {
        "service": "URL Shortener",
        "version": "0.1.0",
        "endpoints": {
            "shorten": "POST /shorten - Create shortened URL",
            "redirect": "GET /{code} - Redirect to original URL",
            "update": "PUT /{code} - Update URL",
            "delete": "DELETE /{code} - Delete shortened URL",
        },
    }


@app.post(
    "/shorten",
    response_model=URLResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["URL Shortening"],
)
async def shorten_url(url_data: URLCreate, request: Request):
    try:
        original_url = sanitize_url(str(url_data.url))

        if not validate_url(original_url):
            logger.warning(f"Invalid URL provided: {original_url}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid URL format. Must be a valid HTTP or HTTPS URL",
            )

        if url_data.custom_code:
            code = url_data.custom_code.strip()

            is_valid, error_msg = validate_custom_code(code)
            if not is_valid:
                logger.warning(f"Invalid custom code: {code} - {error_msg}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail=error_msg
                )

            if code_exists(code):
                logger.warning(f"Custom code already exists: {code}")
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Code '{code}' is already in use. Please choose another code.",
                )
        else:
            try:
                code = generate_unique_code()
            except RuntimeError as e:
                logger.error(f"Failed to generate unique code: {e}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to generate unique code. Please try again.",
                )

        try:
            log_database_operation("INSERT", f"code={code}, url={original_url}")
            url_record = create_url(code, original_url)

            base_url = str(request.base_url).rstrip("/")
            short_url = f"{base_url}/{code}"

            logger.info(f"Created shortened URL: {code} -> {original_url}")

            return URLResponse(
                short_url=short_url,
                code=url_record["code"],
                original_url=url_record["original_url"],
                created_at=url_record["created_at"],
                updated_at=url_record.get("updated_at"),
            )

        except sqlite3.IntegrityError:
            logger.error(f"Database integrity error for code: {code}")
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Code already exists (integrity constraint)",
            )
        except Exception as e:
            log_error(e, "create_url")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal server error while creating shortened URL",
            )

    except HTTPException:
        raise
    except Exception as e:
        log_error(e, "shorten_url")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected error occurred",
        )


@app.get("/{code}", tags=["URL Shortening"])
async def redirect_to_url(code: str):
    try:
        log_database_operation("SELECT", f"code={code}")
        url_record = get_url_by_code(code)

        if not url_record:
            logger.warning(f"Code not found: {code}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Short code '{code}' not found",
            )

        original_url = url_record["original_url"]
        logger.info(f"Redirecting {code} -> {original_url}")

        return RedirectResponse(url=original_url, status_code=status.HTTP_302_FOUND)

    except HTTPException:
        raise
    except Exception as e:
        log_error(e, "redirect_to_url")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error while retrieving URL",
        )


@app.put("/{code}", response_model=URLResponse, tags=["URL Management"])
async def update_shortened_url(code: str, url_data: URLUpdate, request: Request):
    try:
        new_url = sanitize_url(str(url_data.url))

        if not validate_url(new_url):
            logger.warning(f"Invalid URL provided for update: {new_url}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid URL format. Must be a valid HTTP or HTTPS URL",
            )

        log_database_operation("UPDATE", f"code={code}, new_url={new_url}")
        url_record = update_url(code, new_url)

        if not url_record:
            logger.warning(f"Code not found for update: {code}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Short code '{code}' not found",
            )

        base_url = str(request.base_url).rstrip("/")
        short_url = f"{base_url}/{code}"

        logger.info(f"Updated URL for code {code}: {new_url}")

        return URLResponse(
            short_url=short_url,
            code=url_record["code"],
            original_url=url_record["original_url"],
            created_at=url_record["created_at"],
            updated_at=url_record.get("updated_at"),
        )

    except HTTPException:
        raise
    except Exception as e:
        log_error(e, "update_shortened_url")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error while updating URL",
        )


@app.delete("/{code}", response_model=URLDeleteResponse, tags=["URL Management"])
async def delete_shortened_url(code: str):
    try:
        log_database_operation("DELETE", f"code={code}")
        deleted = delete_url(code)

        if not deleted:
            logger.warning(f"Code not found for deletion: {code}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Short code '{code}' not found",
            )

        logger.info(f"Deleted shortened URL: {code}")

        return URLDeleteResponse(
            message="Shortened URL successfully deleted", code=code
        )

    except HTTPException:
        raise
    except Exception as e:
        log_error(e, "delete_shortened_url")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error while deleting URL",
        )
