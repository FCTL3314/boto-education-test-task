from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, HttpUrl


class URLCreate(BaseModel):
    url: HttpUrl = Field(..., description="Original URL to shorten")
    custom_code: Optional[str] = Field(
        None, min_length=3, max_length=20, description="Optional custom short code"
    )


class URLUpdate(BaseModel):
    url: HttpUrl = Field(..., description="New URL")


class URLResponse(BaseModel):
    short_url: str = Field(..., description="Shortened URL")
    code: str = Field(..., description="Short code")
    original_url: str = Field(..., description="Original URL")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")


class URLDeleteResponse(BaseModel):
    message: str = Field(..., description="Deletion status message")
    code: str = Field(..., description="Deleted short code")
