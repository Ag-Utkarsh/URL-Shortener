# 🔗 High-Performance URL Shortener

A blazing-fast URL shortening service built with **FastAPI**, **PostgreSQL**, and **Redis**. Transform long URLs into short, shareable links with comprehensive analytics.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue.svg)
![Redis](https://img.shields.io/badge/Redis-7-red.svg)
![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)

---

## ✨ Features

- **🚀 Short Link Generation** - Create unique 6-8 character aliases using Base62 encoding
- **🎯 Custom Aliases** - Define your own short codes (e.g., `tiny.ly/my-portfolio`)
- **⚡ Automatic Redirection** - High-speed 301 HTTP redirects
- **⏰ Expiration Dates** - Links that automatically expire after a set time
- **📊 Analytics Dashboard** - Track click counts, timestamps, and browser information
- **💾 Caching Layer** - Redis-powered instant lookups for frequently visited links

---

## 🏗️ System Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Client    │────▶│   FastAPI   │────▶│    Redis    │
│  (Browser)  │     │   Server    │     │   (Cache)   │
└─────────────┘     └──────┬──────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │ PostgreSQL  │
                    │ (Database)  │
                    └─────────────┘
```

### Write Path (URL Creation)
1. User sends long URL
2. Generate unique Snowflake ID
3. Convert ID to Base62 short code
4. Save to PostgreSQL
5. Prime Redis cache
6. Return short URL

### Read Path (Redirection)
1. User visits `/{short_code}`
2. Check Redis cache first
3. If miss, query PostgreSQL
4. Update Redis cache
5. Record analytics
6. Redirect to original URL

---

## 🛠️ Tech Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Framework** | FastAPI | Async Python web framework |
| **Database** | PostgreSQL 15 | Primary data storage |
| **Cache** | Redis 7 | High-speed caching |
| **Container** | Docker | Deployment & orchestration |
| **ID Generation** | Snowflake | Distributed unique IDs |
| **Encoding** | Base62 | URL-safe short codes |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose (for containerized setup)
- PostgreSQL 15 (for local development)
- Redis 7 (for local development)

### Option 1: Docker (Recommended)

```bash
# Clone and start all services
git clone <repo-url>
cd url-shortener

# Start with Docker Compose
docker-compose up -d

# Access the API
open http://localhost:8000/docs
```

### Option 2: Local Development

```bash
# Create virtual environment
python -m venv venv
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your PostgreSQL and Redis connection strings

# Run the application
uvicorn app.main:app --reload

# Access the API
open http://localhost:8000/docs
```

---

## 📚 API Endpoints

### URL Shortening

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/shorten` | Create short URL with auto-generated code |
| `POST` | `/api/custom` | Create short URL with custom alias |
| `GET` | `/{short_code}` | Redirect to original URL |
| `GET` | `/api/info/{short_code}` | Get URL information |
| `DELETE` | `/api/{short_code}` | Delete a short URL |

### Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/analytics/{short_code}` | Get click statistics |
| `GET` | `/api/analytics/{short_code}/hourly` | Get hourly click data |

### Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | API info |
| `GET` | `/health` | Health check |

---

## 📖 Usage Examples

### Create a Short URL

```bash
curl -X POST "http://localhost:8000/api/shorten" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.example.com/very/long/path"}'
```

Response:
```json
{
  "short_code": "abc123",
  "short_url": "http://localhost:8000/abc123",
  "original_url": "https://www.example.com/very/long/path",
  "created_at": "2024-01-15T10:30:00Z"
}
```

### Create a Custom Alias

```bash
curl -X POST "http://localhost:8000/api/custom" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://myportfolio.com", "custom_alias": "my-portfolio"}'
```

### Get Analytics

```bash
curl "http://localhost:8000/api/analytics/abc123"
```

---

## 🧪 Testing

```bash
# Activate virtual environment
.\venv\Scripts\activate  # Windows

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

---

## 📁 Project Structure

```
url-shortener/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration settings
│   ├── database.py          # PostgreSQL connection
│   ├── redis_client.py      # Redis caching
│   ├── models/
│   │   └── url.py           # SQLAlchemy models
│   ├── schemas/
│   │   └── url.py           # Pydantic schemas
│   ├── routers/
│   │   ├── shortener.py     # URL endpoints
│   │   └── analytics.py     # Analytics endpoints
│   ├── services/
│   │   ├── url_service.py   # URL business logic
│   │   └── analytics_service.py
│   └── utils/
│       ├── base62.py        # Base62 encoding
│       └── snowflake.py     # Snowflake ID generator
├── tests/
│   ├── conftest.py          # Test fixtures
│   ├── test_api.py          # API tests
│   └── test_utils.py        # Unit tests
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## ⚙️ Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql://...` | PostgreSQL connection string |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis connection string |
| `BASE_URL` | `http://localhost:8000` | Base URL for short links |
| `CACHE_TTL` | `3600` | Cache TTL in seconds |
| `MACHINE_ID` | `1` | Snowflake machine ID (0-1023) |

---

## 📄 License

MIT License - feel free to use this project for your own purposes.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing`)
5. Open a Pull Request

---

Built with ❤️ using FastAPI
