"""
Pydantic schemas for request/response validation.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, HttpUrl, Field, field_validator
import re


class URLCreate(BaseModel):
    """Schema for creating a new short URL."""
    
    url: str = Field(..., description="The original URL to shorten")
    expires_in_hours: Optional[int] = Field(
        None, 
        description="Hours until the link expires (optional)",
        ge=1,
        le=8760  # Max 1 year
    )
    
    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        """Validate that the URL is properly formatted."""
        # Basic URL pattern
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
            r'localhost|'  # localhost
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # or IP
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE
        )
        if not url_pattern.match(v):
            raise ValueError("Invalid URL format")
        return v


class URLCustomCreate(BaseModel):
    """Schema for creating a short URL with custom alias."""
    
    url: str = Field(..., description="The original URL to shorten")
    custom_alias: str = Field(
        ..., 
        description="Custom short code (3-20 characters, alphanumeric and hyphens)",
        min_length=3,
        max_length=20
    )
    expires_in_hours: Optional[int] = Field(
        None,
        description="Hours until the link expires (optional)",
        ge=1,
        le=8760
    )
    
    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        """Validate URL format."""
        url_pattern = re.compile(
            r'^https?://'
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'
            r'localhost|'
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'
            r'(?::\d+)?'
            r'(?:/?|[/?]\S+)$', re.IGNORECASE
        )
        if not url_pattern.match(v):
            raise ValueError("Invalid URL format")
        return v
    
    @field_validator("custom_alias")
    @classmethod
    def validate_alias(cls, v: str) -> str:
        """Validate custom alias format."""
        if not re.match(r'^[a-zA-Z0-9][a-zA-Z0-9-]*[a-zA-Z0-9]$|^[a-zA-Z0-9]$', v):
            raise ValueError(
                "Alias must be alphanumeric, can contain hyphens, "
                "and cannot start or end with a hyphen"
            )
        return v


class URLResponse(BaseModel):
    """Schema for URL creation response."""
    
    short_code: str = Field(..., description="The generated short code")
    short_url: str = Field(..., description="The complete short URL")
    original_url: str = Field(..., description="The original URL")
    expires_at: Optional[datetime] = Field(None, description="Expiration timestamp")
    created_at: datetime = Field(..., description="Creation timestamp")
    
    class Config:
        from_attributes = True


class URLInfo(BaseModel):
    """Schema for URL information."""
    
    short_code: str
    original_url: str
    custom_alias: bool
    expires_at: Optional[datetime]
    created_at: datetime
    click_count: int
    is_expired: bool
    
    class Config:
        from_attributes = True


class ClickInfo(BaseModel):
    """Schema for individual click information."""
    
    clicked_at: datetime
    user_agent: Optional[str]
    ip_address: Optional[str]
    referer: Optional[str]
    
    class Config:
        from_attributes = True


class AnalyticsResponse(BaseModel):
    """Schema for analytics endpoint response."""
    
    short_code: str
    original_url: str
    total_clicks: int
    created_at: datetime
    expires_at: Optional[datetime]
    recent_clicks: List[ClickInfo] = Field(default_factory=list)
    
    class Config:
        from_attributes = True


class ErrorResponse(BaseModel):
    """Schema for error responses."""
    
    detail: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Error code for client handling")
