"""
URL shortening service - core business logic.
"""

from datetime import datetime, timedelta
from typing import Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.url import URL
from app.schemas.url import URLCreate, URLCustomCreate
from app.utils.snowflake import snowflake
from app.utils.base62 import encode as base62_encode, is_valid as is_valid_base62
from app.redis_client import redis_client
from app.config import get_settings

settings = get_settings()


class URLService:
    """Service for URL shortening operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_short_url(self, data: URLCreate) -> URL:
        """
        Create a new short URL with auto-generated code.
        
        Args:
            data: URL creation request data
            
        Returns:
            Created URL model instance
        """
        # Generate unique ID and encode
        url_id = snowflake.generate()
        short_code = base62_encode(url_id)
        
        # Calculate expiration
        expires_at = None
        if data.expires_in_hours:
            expires_at = datetime.utcnow() + timedelta(hours=data.expires_in_hours)
        
        # Create URL record
        url = URL(
            id=url_id,
            short_code=short_code,
            original_url=data.url,
            custom_alias=False,
            expires_at=expires_at,
        )
        
        self.db.add(url)
        self.db.commit()
        self.db.refresh(url)
        
        # Prime the Redis cache
        redis_client.set_url(short_code, data.url)
        
        return url
    
    def create_custom_url(self, data: URLCustomCreate) -> Tuple[URL, Optional[str]]:
        """
        Create a short URL with custom alias.
        
        Args:
            data: Custom URL creation request data
            
        Returns:
            Tuple of (URL model instance, error message if any)
        """
        # Check if alias already exists
        existing = self.db.query(URL).filter(URL.short_code == data.custom_alias).first()
        if existing:
            return None, "Custom alias already in use"
        
        # Generate ID but use custom alias as short code
        url_id = snowflake.generate()
        
        # Calculate expiration
        expires_at = None
        if data.expires_in_hours:
            expires_at = datetime.utcnow() + timedelta(hours=data.expires_in_hours)
        
        # Create URL record
        url = URL(
            id=url_id,
            short_code=data.custom_alias,
            original_url=data.url,
            custom_alias=True,
            expires_at=expires_at,
        )
        
        try:
            self.db.add(url)
            self.db.commit()
            self.db.refresh(url)
        except IntegrityError:
            self.db.rollback()
            return None, "Custom alias already in use"
        
        # Prime the Redis cache
        redis_client.set_url(data.custom_alias, data.url)
        
        return url, None
    
    def get_url_by_code(self, short_code: str) -> Optional[URL]:
        """
        Get URL by short code.
        
        Args:
            short_code: The short URL code
            
        Returns:
            URL model instance or None
        """
        return self.db.query(URL).filter(URL.short_code == short_code).first()
    
    def get_original_url(self, short_code: str) -> Optional[str]:
        """
        Get original URL with caching.
        
        First checks Redis cache, then falls back to database.
        
        Args:
            short_code: The short URL code
            
        Returns:
            Original URL or None if not found/expired
        """
        # Try Redis first
        cached_url = redis_client.get_url(short_code)
        if cached_url:
            return cached_url
        
        # Fall back to database
        url = self.get_url_by_code(short_code)
        if not url:
            return None
        
        # Check expiration
        if url.is_expired:
            return None
        
        # Update cache for future requests
        redis_client.set_url(short_code, url.original_url)
        
        return url.original_url
    
    def increment_click_count(self, short_code: str) -> bool:
        """
        Increment the click count for a URL.
        
        Args:
            short_code: The short URL code
            
        Returns:
            True if successful
        """
        url = self.get_url_by_code(short_code)
        if url:
            url.click_count += 1
            self.db.commit()
            return True
        return False
    
    def delete_url(self, short_code: str) -> bool:
        """
        Delete a URL and its cache entry.
        
        Args:
            short_code: The short URL code
            
        Returns:
            True if deleted, False if not found
        """
        url = self.get_url_by_code(short_code)
        if not url:
            return False
        
        self.db.delete(url)
        self.db.commit()
        
        # Remove from cache
        redis_client.delete_url(short_code)
        
        return True
    
    def get_url_info(self, short_code: str) -> Optional[URL]:
        """
        Get full URL information including metadata.
        
        Args:
            short_code: The short URL code
            
        Returns:
            URL model instance or None
        """
        return self.get_url_by_code(short_code)
