"""
Analytics service for tracking and reporting URL clicks.
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.url import URL, Click
from app.schemas.url import AnalyticsResponse, ClickInfo


class AnalyticsService:
    """Service for analytics operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def record_click(
        self, 
        url_id: int, 
        user_agent: Optional[str] = None,
        ip_address: Optional[str] = None,
        referer: Optional[str] = None
    ) -> Click:
        """
        Record a click event for a URL.
        
        Args:
            url_id: The URL's database ID
            user_agent: Client's user agent string
            ip_address: Client's IP address
            referer: Referring URL
            
        Returns:
            Created Click model instance
        """
        click = Click(
            url_id=url_id,
            user_agent=user_agent[:512] if user_agent else None,
            ip_address=ip_address[:45] if ip_address else None,
            referer=referer[:2048] if referer else None,
        )
        
        self.db.add(click)
        self.db.commit()
        self.db.refresh(click)
        
        return click
    
    def get_analytics(self, short_code: str, limit: int = 50) -> Optional[AnalyticsResponse]:
        """
        Get analytics for a short URL.
        
        Args:
            short_code: The short URL code
            limit: Maximum number of recent clicks to return
            
        Returns:
            AnalyticsResponse or None if URL not found
        """
        url = self.db.query(URL).filter(URL.short_code == short_code).first()
        if not url:
            return None
        
        # Get recent clicks
        recent_clicks = (
            self.db.query(Click)
            .filter(Click.url_id == url.id)
            .order_by(Click.clicked_at.desc())
            .limit(limit)
            .all()
        )
        
        # Convert to schema
        click_infos = [
            ClickInfo(
                clicked_at=click.clicked_at,
                user_agent=click.user_agent,
                ip_address=click.ip_address,
                referer=click.referer
            )
            for click in recent_clicks
        ]
        
        return AnalyticsResponse(
            short_code=url.short_code,
            original_url=url.original_url,
            total_clicks=url.click_count,
            created_at=url.created_at,
            expires_at=url.expires_at,
            recent_clicks=click_infos
        )
    
    def get_click_count(self, short_code: str) -> int:
        """
        Get total click count for a URL.
        
        Args:
            short_code: The short URL code
            
        Returns:
            Click count or 0 if not found
        """
        url = self.db.query(URL).filter(URL.short_code == short_code).first()
        return url.click_count if url else 0
    
    def get_clicks_by_hour(self, short_code: str, hours: int = 24) -> List[dict]:
        """
        Get click counts grouped by hour.
        
        Args:
            short_code: The short URL code
            hours: Number of hours to look back
            
        Returns:
            List of {hour, count} dictionaries
        """
        url = self.db.query(URL).filter(URL.short_code == short_code).first()
        if not url:
            return []
        
        # This is a simplified version - production would use date_trunc
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        
        clicks = (
            self.db.query(Click)
            .filter(Click.url_id == url.id, Click.clicked_at >= cutoff)
            .all()
        )
        
        # Group by hour
        hourly = {}
        for click in clicks:
            hour_key = click.clicked_at.strftime("%Y-%m-%d %H:00")
            hourly[hour_key] = hourly.get(hour_key, 0) + 1
        
        return [{"hour": k, "count": v} for k, v in sorted(hourly.items())]
