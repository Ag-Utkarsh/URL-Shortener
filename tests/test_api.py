"""
API endpoint tests for URL Shortener.
"""

import pytest
from fastapi import status


class TestHealthEndpoints:
    """Test health check endpoints."""
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns service info."""
        response = client.get("/")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "URL Shortener API"
    
    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"


class TestURLShortening:
    """Test URL shortening endpoints."""
    
    def test_create_short_url(self, client):
        """Test creating a short URL."""
        response = client.post(
            "/api/shorten",
            json={"url": "https://www.example.com/very/long/path"}
        )
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert "short_code" in data
        assert "short_url" in data
        assert data["original_url"] == "https://www.example.com/very/long/path"
    
    def test_create_short_url_with_expiry(self, client):
        """Test creating a short URL with expiration."""
        response = client.post(
            "/api/shorten",
            json={
                "url": "https://www.example.com",
                "expires_in_hours": 24
            }
        )
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["expires_at"] is not None
    
    def test_create_short_url_invalid(self, client):
        """Test creating a short URL with invalid URL."""
        response = client.post(
            "/api/shorten",
            json={"url": "not-a-valid-url"}
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_create_custom_url(self, client):
        """Test creating a custom short URL."""
        response = client.post(
            "/api/custom",
            json={
                "url": "https://www.myportfolio.com",
                "custom_alias": "my-portfolio"
            }
        )
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["short_code"] == "my-portfolio"
    
    def test_create_duplicate_custom_url(self, client):
        """Test creating a duplicate custom alias."""
        # Create first
        client.post(
            "/api/custom",
            json={
                "url": "https://www.example.com",
                "custom_alias": "test-alias"
            }
        )
        
        # Try duplicate
        response = client.post(
            "/api/custom",
            json={
                "url": "https://www.other.com",
                "custom_alias": "test-alias"
            }
        )
        assert response.status_code == status.HTTP_409_CONFLICT


class TestRedirection:
    """Test URL redirection."""
    
    def test_redirect_to_original(self, client):
        """Test redirection to original URL."""
        # Create a short URL
        create_response = client.post(
            "/api/shorten",
            json={"url": "https://www.example.com"}
        )
        short_code = create_response.json()["short_code"]
        
        # Test redirect (don't follow redirects)
        response = client.get(f"/{short_code}", follow_redirects=False)
        assert response.status_code == status.HTTP_301_MOVED_PERMANENTLY
        assert response.headers["location"] == "https://www.example.com"
    
    def test_redirect_not_found(self, client):
        """Test redirect with non-existent code."""
        response = client.get("/nonexistent", follow_redirects=False)
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestURLInfo:
    """Test URL information endpoints."""
    
    def test_get_url_info(self, client):
        """Test getting URL information."""
        # Create a short URL
        create_response = client.post(
            "/api/shorten",
            json={"url": "https://www.example.com"}
        )
        short_code = create_response.json()["short_code"]
        
        # Get info
        response = client.get(f"/api/info/{short_code}")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["short_code"] == short_code
        assert data["original_url"] == "https://www.example.com"
        assert data["click_count"] == 0
    
    def test_get_url_info_not_found(self, client):
        """Test getting info for non-existent URL."""
        response = client.get("/api/info/nonexistent")
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestURLDeletion:
    """Test URL deletion."""
    
    def test_delete_url(self, client):
        """Test deleting a short URL."""
        # Create a short URL
        create_response = client.post(
            "/api/shorten",
            json={"url": "https://www.example.com"}
        )
        short_code = create_response.json()["short_code"]
        
        # Delete it
        response = client.delete(f"/api/{short_code}")
        assert response.status_code == status.HTTP_204_NO_CONTENT
        
        # Verify it's gone
        response = client.get(f"/api/info/{short_code}")
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_delete_nonexistent_url(self, client):
        """Test deleting a non-existent URL."""
        response = client.delete("/api/nonexistent")
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestAnalytics:
    """Test analytics endpoints."""
    
    def test_get_analytics(self, client):
        """Test getting analytics for a URL."""
        # Create a short URL
        create_response = client.post(
            "/api/shorten",
            json={"url": "https://www.example.com"}
        )
        short_code = create_response.json()["short_code"]
        
        # Visit it once
        client.get(f"/{short_code}", follow_redirects=False)
        
        # Get analytics
        response = client.get(f"/api/analytics/{short_code}")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["short_code"] == short_code
        assert data["total_clicks"] == 1
    
    def test_analytics_not_found(self, client):
        """Test analytics for non-existent URL."""
        response = client.get("/api/analytics/nonexistent")
        assert response.status_code == status.HTTP_404_NOT_FOUND
