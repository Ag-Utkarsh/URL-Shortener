"""
SQLAlchemy models for URL storage and click tracking.
"""

from datetime import datetime
from sqlalchemy import (
    Column, BigInteger, Integer, String, Text, Boolean, 
    DateTime, ForeignKey, Index
)
from sqlalchemy.orm import relationship

from app.database import Base


class URL(Base):
    """
    Model for storing shortened URLs.
    
    Attributes:
        id: Snowflake ID (unique, distributed)
        short_code: Base62 encoded alias (indexed for fast lookups)
        original_url: Target URL to redirect to
        custom_alias: Whether this is a user-defined alias
        expires_at: Optional expiration timestamp
        created_at: Creation timestamp
        click_count: Total number of redirects
    """
    __tablename__ = "urls"
    
    id = Column(BigInteger, primary_key=True, index=True)
    short_code = Column(String(10), unique=True, index=True, nullable=False)
    original_url = Column(Text, nullable=False)
    custom_alias = Column(Boolean, default=False)
    expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    click_count = Column(Integer, default=0)
    
    # Relationship to clicks
    clicks = relationship("Click", back_populates="url", cascade="all, delete-orphan")
    
    # Composite index for common queries
    __table_args__ = (
        Index("ix_urls_short_code_expires", "short_code", "expires_at"),
    )
    
    def __repr__(self):
        return f"<URL(short_code='{self.short_code}', original_url='{self.original_url[:50]}...')>"
    
    @property
    def is_expired(self) -> bool:
        """Check if the URL has expired."""
        if self.expires_at is None:
            return False
        return datetime.utcnow() > self.expires_at


class Click(Base):
    """
    Model for tracking individual clicks/visits.
    
    Attributes:
        id: Auto-incrementing primary key
        url_id: Foreign key to URL
        clicked_at: Timestamp of the click
        user_agent: Browser/client information
        ip_address: Client IP address
        referer: Referring URL
    """
    __tablename__ = "clicks"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    url_id = Column(BigInteger, ForeignKey("urls.id", ondelete="CASCADE"), nullable=False)
    clicked_at = Column(DateTime, default=datetime.utcnow, index=True)
    user_agent = Column(String(512), nullable=True)
    ip_address = Column(String(45), nullable=True)  # IPv6 max length
    referer = Column(String(2048), nullable=True)
    
    # Relationship to URL
    url = relationship("URL", back_populates="clicks")
    
    # Index for analytics queries
    __table_args__ = (
        Index("ix_clicks_url_id_clicked_at", "url_id", "clicked_at"),
    )
    
    def __repr__(self):
        return f"<Click(url_id={self.url_id}, clicked_at='{self.clicked_at}')>"
