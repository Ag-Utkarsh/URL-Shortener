"""
Redis caching layer for high-performance URL lookups.
"""

import redis
from typing import Optional
import json

from app.config import get_settings

settings = get_settings()


class RedisClient:
    """Redis client wrapper for URL caching."""
    
    def __init__(self):
        self._client: Optional[redis.Redis] = None
    
    def connect(self) -> None:
        """Establish connection to Redis."""
        self._client = redis.from_url(
            settings.redis_url,
            decode_responses=True
        )
    
    def disconnect(self) -> None:
        """Close Redis connection."""
        if self._client:
            self._client.close()
    
    @property
    def client(self) -> redis.Redis:
        """Get Redis client instance."""
        if not self._client:
            self.connect()
        return self._client
    
    def get_url(self, short_code: str) -> Optional[str]:
        """
        Get original URL from cache.
        
        Args:
            short_code: The short URL code
            
        Returns:
            Original URL if cached, None otherwise
        """
        try:
            return self.client.get(f"url:{short_code}")
        except redis.RedisError:
            return None
    
    def set_url(self, short_code: str, original_url: str, ttl: int = None) -> bool:
        """
        Cache a URL mapping.
        
        Args:
            short_code: The short URL code
            original_url: The target URL
            ttl: Time-to-live in seconds (default from settings)
            
        Returns:
            True if cached successfully
        """
        try:
            ttl = ttl or settings.cache_ttl
            self.client.setex(f"url:{short_code}", ttl, original_url)
            return True
        except redis.RedisError:
            return False
    
    def delete_url(self, short_code: str) -> bool:
        """
        Remove a URL from cache.
        
        Args:
            short_code: The short URL code
            
        Returns:
            True if deleted successfully
        """
        try:
            self.client.delete(f"url:{short_code}")
            return True
        except redis.RedisError:
            return False
    
    def increment_clicks(self, short_code: str) -> int:
        """
        Increment click counter in cache.
        
        Args:
            short_code: The short URL code
            
        Returns:
            New click count
        """
        try:
            return self.client.incr(f"clicks:{short_code}")
        except redis.RedisError:
            return 0


# Global Redis client instance
redis_client = RedisClient()
