"""
URL shortening API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.url import (
    URLCreate, 
    URLCustomCreate, 
    URLResponse, 
    URLInfo,
    ErrorResponse
)
from app.services.url_service import URLService
from app.services.analytics_service import AnalyticsService
from app.config import get_settings

settings = get_settings()
router = APIRouter()


@router.post(
    "/api/shorten",
    response_model=URLResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a short URL",
    description="Generate a short URL with an auto-generated Base62 code.",
    responses={
        201: {"description": "Short URL created successfully"},
        400: {"model": ErrorResponse, "description": "Invalid URL format"},
    }
)
def create_short_url(
    data: URLCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new short URL.
    
    - **url**: The original URL to shorten (required)
    - **expires_in_hours**: Optional expiration time in hours
    """
    service = URLService(db)
    url = service.create_short_url(data)
    
    return URLResponse(
        short_code=url.short_code,
        short_url=f"{settings.base_url}/{url.short_code}",
        original_url=url.original_url,
        expires_at=url.expires_at,
        created_at=url.created_at,
    )


@router.post(
    "/api/custom",
    response_model=URLResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a custom short URL",
    description="Create a short URL with a user-defined alias.",
    responses={
        201: {"description": "Custom short URL created successfully"},
        400: {"model": ErrorResponse, "description": "Invalid URL or alias format"},
        409: {"model": ErrorResponse, "description": "Alias already in use"},
    }
)
def create_custom_url(
    data: URLCustomCreate,
    db: Session = Depends(get_db)
):
    """
    Create a short URL with a custom alias.
    
    - **url**: The original URL to shorten (required)
    - **custom_alias**: Your preferred short code (3-20 characters)
    - **expires_in_hours**: Optional expiration time in hours
    """
    service = URLService(db)
    url, error = service.create_custom_url(data)
    
    if error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=error
        )
    
    return URLResponse(
        short_code=url.short_code,
        short_url=f"{settings.base_url}/{url.short_code}",
        original_url=url.original_url,
        expires_at=url.expires_at,
        created_at=url.created_at,
    )


@router.get(
    "/api/info/{short_code}",
    response_model=URLInfo,
    summary="Get URL information",
    description="Get detailed information about a short URL.",
    responses={
        200: {"description": "URL information retrieved"},
        404: {"model": ErrorResponse, "description": "Short URL not found"},
    }
)
def get_url_info(
    short_code: str,
    db: Session = Depends(get_db)
):
    """
    Get information about a short URL.
    
    - **short_code**: The short URL code
    """
    service = URLService(db)
    url = service.get_url_info(short_code)
    
    if not url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL not found"
        )
    
    return URLInfo(
        short_code=url.short_code,
        original_url=url.original_url,
        custom_alias=url.custom_alias,
        expires_at=url.expires_at,
        created_at=url.created_at,
        click_count=url.click_count,
        is_expired=url.is_expired,
    )


@router.delete(
    "/api/{short_code}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a short URL",
    description="Delete a short URL and its analytics data.",
    responses={
        204: {"description": "URL deleted successfully"},
        404: {"model": ErrorResponse, "description": "Short URL not found"},
    }
)
def delete_url(
    short_code: str,
    db: Session = Depends(get_db)
):
    """
    Delete a short URL.
    
    - **short_code**: The short URL code to delete
    """
    service = URLService(db)
    deleted = service.delete_url(short_code)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL not found"
        )
    
    return None


@router.get(
    "/{short_code}",
    response_class=RedirectResponse,
    status_code=status.HTTP_301_MOVED_PERMANENTLY,
    summary="Redirect to original URL",
    description="Redirect to the original URL. This is the main URL shortener functionality.",
    responses={
        301: {"description": "Redirect to original URL"},
        404: {"model": ErrorResponse, "description": "Short URL not found"},
        410: {"model": ErrorResponse, "description": "Short URL has expired"},
    }
)
def redirect_to_url(
    short_code: str,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Redirect to the original URL.
    
    This endpoint handles the actual URL shortener redirect.
    It first checks Redis cache, then falls back to the database.
    Click analytics are recorded asynchronously.
    
    - **short_code**: The short URL code
    """
    url_service = URLService(db)
    analytics_service = AnalyticsService(db)
    
    # Get original URL (checks cache first)
    original_url = url_service.get_original_url(short_code)
    
    if not original_url:
        # Check if URL exists but is expired
        url = url_service.get_url_by_code(short_code)
        if url and url.is_expired:
            raise HTTPException(
                status_code=status.HTTP_410_GONE,
                detail="This short URL has expired"
            )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL not found"
        )
    
    # Get URL record for analytics
    url = url_service.get_url_by_code(short_code)
    if url:
        # Record click
        analytics_service.record_click(
            url_id=url.id,
            user_agent=request.headers.get("user-agent"),
            ip_address=request.client.host if request.client else None,
            referer=request.headers.get("referer"),
        )
        
        # Increment click count
        url_service.increment_click_count(short_code)
    
    return RedirectResponse(url=original_url, status_code=status.HTTP_301_MOVED_PERMANENTLY)
