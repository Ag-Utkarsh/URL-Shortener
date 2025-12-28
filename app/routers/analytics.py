"""
Analytics API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas.url import AnalyticsResponse, ErrorResponse
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get(
    "/{short_code}",
    response_model=AnalyticsResponse,
    summary="Get URL analytics",
    description="Get click analytics for a short URL including total clicks and recent click details.",
    responses={
        200: {"description": "Analytics data retrieved successfully"},
        404: {"model": ErrorResponse, "description": "Short URL not found"},
    }
)
def get_analytics(
    short_code: str,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get analytics for a short URL.
    
    - **short_code**: The short URL code
    - **limit**: Maximum number of recent clicks to return (default: 50)
    """
    service = AnalyticsService(db)
    analytics = service.get_analytics(short_code, limit=limit)
    
    if not analytics:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Short URL not found"
        )
    
    return analytics


@router.get(
    "/{short_code}/hourly",
    response_model=List[dict],
    summary="Get hourly click statistics",
    description="Get click counts grouped by hour for the last 24 hours.",
    responses={
        200: {"description": "Hourly statistics retrieved"},
        404: {"model": ErrorResponse, "description": "Short URL not found"},
    }
)
def get_hourly_stats(
    short_code: str,
    hours: int = 24,
    db: Session = Depends(get_db)
):
    """
    Get hourly click statistics.
    
    - **short_code**: The short URL code
    - **hours**: Number of hours to look back (default: 24)
    """
    service = AnalyticsService(db)
    stats = service.get_clicks_by_hour(short_code, hours=hours)
    
    if not stats:
        # Check if URL exists
        from app.services.url_service import URLService
        url_service = URLService(db)
        if not url_service.get_url_by_code(short_code):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Short URL not found"
            )
    
    return stats
