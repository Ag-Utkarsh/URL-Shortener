"""
URL Shortener - Main FastAPI Application

A high-performance URL shortening service with Redis caching,
PostgreSQL storage, and click analytics.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import create_tables
from app.redis_client import redis_client
from app.routers import shortener, analytics

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    """
    # Startup
    print("🚀 Starting URL Shortener...")
    
    # Create database tables
    create_tables()
    print("✅ Database tables created")
    
    # Connect to Redis
    try:
        redis_client.connect()
        print("✅ Connected to Redis")
    except Exception as e:
        print(f"⚠️ Redis connection failed: {e}")
        print("   Continuing without cache...")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down URL Shortener...")
    redis_client.disconnect()
    print("✅ Disconnected from Redis")


# Create FastAPI application
app = FastAPI(
    title="URL Shortener API",
    description="""
## High-Performance URL Shortener

A blazing-fast URL shortening service built with FastAPI, PostgreSQL, and Redis.

### Features

* **Short Link Generation** - Create unique 6-8 character aliases using Base62 encoding
* **Custom Aliases** - Define your own short codes (e.g., `my-portfolio`)
* **Automatic Redirection** - High-speed 301 HTTP redirects
* **Expiration Dates** - Links that automatically expire after a set time
* **Analytics Dashboard** - Track click counts, timestamps, and browser information
* **Caching Layer** - Redis-powered instant lookups for hot links

### Technical Stack

* **FastAPI** - Asynchronous Python web framework
* **PostgreSQL** - Primary data storage
* **Redis** - High-speed caching layer
* **Base62 Encoding** - URL-safe short codes
* **Snowflake IDs** - Distributed unique identifiers
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(shortener.router, tags=["URL Shortener"])
app.include_router(analytics.router)


@app.get("/", tags=["Health"])
def root():
    """
    Root endpoint - API health check.
    """
    return {
        "status": "healthy",
        "service": "URL Shortener API",
        "version": "1.0.0",
        "docs": f"{settings.base_url}/docs",
    }


@app.get("/health", tags=["Health"])
def health_check():
    """
    Health check endpoint for monitoring.
    """
    # Check Redis connection
    redis_status = "connected"
    try:
        redis_client.client.ping()
    except Exception:
        redis_status = "disconnected"
    
    return {
        "status": "healthy",
        "redis": redis_status,
        "base_url": settings.base_url,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=True,
    )
