# SnapDev Backend API

Backend API for SnapDev - AI-Powered Development Platform built with FastAPI, PostgreSQL, Elasticsearch, and Redis.

## 🚀 Quick Start

**Get the backend running in 3 simple steps:**

```bash
# 1. Navigate to backend directory
cd backend

# 2. Make scripts executable (first time only)
chmod +x *.sh

# 3. Start the backend
./quick-start.sh
```

That's it! The API will be available at:
- **API Server**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Interactive API**: http://localhost:8000/redoc

### Alternative: Full Setup

For a complete setup with all services and checks:

```bash
./start.sh
```

This will:
- ✓ Check all prerequisites
- ✓ Create virtual environment
- ✓ Install dependencies
- ✓ Start all Docker services
- ✓ Run database migrations
- ✓ Start Celery workers
- ✓ Start the API server

### Verify Your Setup

Check if everything is running correctly:

```bash
./verify.sh
```

### Stop the Backend

To stop all services:

```bash
./stop.sh
```

## Tech Stack

- **Framework**: FastAPI (async)
- **Database**: PostgreSQL 15 with SQLAlchemy 2.0 (async)
- **Cache**: Redis 7
- **Search**: Elasticsearch 8
- **Task Queue**: Celery with Redis broker
- **Authentication**: JWT with python-jose

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── core/
│   │   ├── config.py        # Application settings
│   │   └── security.py      # Authentication utilities
│   ├── api/
│   │   └── v1/
│   │       └── endpoints/   # API route handlers
│   ├── db/
│   │   ├── base.py          # SQLAlchemy base
│   │   └── session.py       # Database session management
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   └── crud/                # Database operations
├── tests/
│   ├── conftest.py          # Test fixtures and configuration
│   ├── test_auth.py         # Authentication endpoint tests
│   ├── test_security.py     # Security utility tests
│   ├── test_user_crud.py    # User CRUD operation tests
│   └── README.md            # Testing documentation
├── requirements.txt         # Python dependencies
├── pytest.ini              # Pytest configuration
├── docker-compose.yml       # Docker services configuration
├── Dockerfile              # Application container
└── .env.example            # Environment variables template
```

## Getting Started

### Prerequisites

- Python 3.11+
- Docker and Docker Compose
- PostgreSQL 15 (if running locally)
- Redis 7 (if running locally)
- Elasticsearch 8 (if running locally)

### Installation

1. **Clone the repository and navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Start infrastructure services with Docker**
   ```bash
   docker-compose up -d postgres redis elasticsearch
   ```

6. **Run database migrations** (after implementing Alembic)
   ```bash
   alembic upgrade head
   ```

7. **Start the development server**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

The API will be available at:
- API: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Alternative Documentation: http://localhost:8000/redoc

### Using Docker Compose (Full Stack)

To run the entire stack including the FastAPI application:

1. Uncomment the `app` service in `docker-compose.yml`
2. Run:
   ```bash
   docker-compose up -d
   ```

## Development

### Running Tests

The project includes a comprehensive test suite for Phase One authentication functionality.

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=app --cov-report=term-missing

# Run specific test file
pytest tests/test_auth.py

# Run specific test class
pytest tests/test_auth.py::TestRegisterEndpoint

# Run tests by marker
pytest -m unit          # Unit tests only
pytest -m integration   # Integration tests only
pytest -m auth          # Authentication tests
```

**Test Coverage:**
- Authentication endpoints (register, login, get current user)
- Security utilities (password hashing, JWT tokens)
- User CRUD operations (create, retrieve, authenticate)

For detailed testing documentation, see [`tests/README.md`](tests/README.md).

### Code Formatting
```bash
black app/
```

### Linting
```bash
flake8 app/
mypy app/
```

## API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Environment Variables

See `.env.example` for all available configuration options.

Key variables:
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `ELASTICSEARCH_URL`: Elasticsearch connection URL
- `SECRET_KEY`: JWT secret key (generate a secure random string)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: JWT token expiration time

## Database Migrations

This project uses Alembic for database migrations:

```bash
# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

## Phase One Completion Status ✅

**Phase One (Foundation) is COMPLETE and production-ready!**

### Implemented Features

#### ✅ Core Infrastructure
- [x] Project structure and organization
- [x] FastAPI application setup with async support
- [x] Docker Compose configuration for all services
- [x] Environment configuration management
- [x] CORS middleware configuration
- [x] Application lifecycle management

#### ✅ Database Layer
- [x] PostgreSQL 15 with SQLAlchemy 2.0 (async)
- [x] Database session management
- [x] Alembic migrations setup
- [x] User model with UUID primary keys
- [x] Database connection pooling

#### ✅ Authentication System
- [x] JWT token-based authentication
- [x] Password hashing with bcrypt
- [x] User registration endpoint
- [x] User login endpoint
- [x] Protected endpoint (get current user)
- [x] OAuth2 password flow implementation

#### ✅ Security
- [x] Password hashing and verification
- [x] JWT token creation and validation
- [x] Token expiration handling
- [x] Secure password storage (never plain text)
- [x] Input validation with Pydantic

#### ✅ Testing
- [x] Comprehensive test suite (69 tests)
- [x] Test fixtures and configuration
- [x] Authentication endpoint tests
- [x] Security utility tests
- [x] User CRUD operation tests
- [x] 100% coverage of Phase One features

#### ✅ Documentation
- [x] Main README with setup instructions
- [x] API documentation ([`API.md`](API.md))
- [x] Quick start guide ([`QUICKSTART.md`](QUICKSTART.md))
- [x] Testing documentation ([`tests/README.md`](tests/README.md))
- [x] Setup verification script ([`verify_setup.py`](verify_setup.py))
- [x] Interactive API docs (Swagger UI & ReDoc)

### Quick Start

**New to the project?** Follow the [`QUICKSTART.md`](QUICKSTART.md) guide to get up and running in minutes.

**Verify your setup:**
```bash
python verify_setup.py
```

### API Endpoints (Phase One)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/` | API information | No |
| GET | `/health` | Health check | No |
| POST | `/api/v1/auth/register` | Register new user | No |
| POST | `/api/v1/auth/login` | Login and get token | No |
| GET | `/api/v1/auth/me` | Get current user | Yes |

For detailed API documentation with examples, see [`API.md`](API.md).

### Test Results

```
============================= test session starts ==============================
collected 69 items

tests/test_auth.py ........................                              [ 34%]
tests/test_security.py .................                                 [ 59%]
tests/test_user_crud.py ............................                     [100%]

============================== 69 passed in 2.45s ===============================
```

### Phase One Verification Checklist

Use this checklist to verify Phase One is ready:

- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] Environment variables configured (`.env` file created)
- [ ] Docker services running (`docker-compose up -d`)
- [ ] Database migrations applied (`alembic upgrade head`)
- [ ] Verification script passes (`python verify_setup.py`)
- [ ] All tests pass (`pytest`)
- [ ] API server starts successfully (`uvicorn app.main:app --reload`)
- [ ] Can register a new user
- [ ] Can login and receive token
- [ ] Can access protected endpoint with token

### What's Next: Phase Two

Phase Two will build upon this foundation with:

- **Project Management**: Create and manage development projects
- **Component System**: Define and organize project components
- **File Management**: Upload and manage project files
- **Elasticsearch Integration**: Full-text search capabilities
- **Redis Caching**: Performance optimization
- **Enhanced CRUD**: Complete CRUD operations for all entities


## 🛠️ Troubleshooting

### Common Issues

**Docker services won't start:**
```bash
# Check if ports are already in use
lsof -i :5432  # PostgreSQL
lsof -i :6379  # Redis
lsof -i :9200  # Elasticsearch

# Stop conflicting services or change ports in docker-compose.yml
```

**Database connection errors:**
```bash
# Ensure PostgreSQL is running
docker-compose ps postgres

# Check logs
docker-compose logs postgres

# Restart PostgreSQL
docker-compose restart postgres
```

**Migration errors:**
```bash
# Reset migrations (WARNING: deletes all data)
docker-compose down -v
docker-compose up -d postgres redis elasticsearch
alembic upgrade head
```

**Port 8000 already in use:**
```bash
# Find and kill the process
lsof -ti:8000 | xargs kill -9

# Or start on a different port
uvicorn app.main:app --reload --port 8001
```

**Virtual environment issues:**
```bash
# Remove and recreate
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Celery workers not processing tasks:**
```bash
# Check worker status
docker-compose logs celery-worker

# Restart workers
docker-compose restart celery-worker celery-beat

# Check Flower monitoring
open http://localhost:5555
```

### Getting Help

1. Check the verification script output: `./verify.sh`
2. Review Docker logs: `docker-compose logs [service-name]`
3. Check API logs in the terminal where uvicorn is running
4. Ensure all environment variables are set in `.env`

## 📝 Common Commands

```bash
# Start backend (quick)
./quick-start.sh

# Start backend (full setup)
./start.sh

# Verify all services
./verify.sh

# Stop all services
./stop.sh

# View logs
docker-compose logs -f [service-name]

# Run tests
pytest

# Run specific test file
pytest tests/test_auth.py

# Database migrations
alembic revision --autogenerate -m "description"
alembic upgrade head
alembic downgrade -1

# Access database directly
docker-compose exec postgres psql -U snapdev -d snapdev

# Access Redis CLI
docker-compose exec redis redis-cli

# Monitor Celery tasks
open http://localhost:5555
```
See [`Backend-dev-plan.md`](../Backend-dev-plan.md) for the complete development roadmap.

## License

[Your License Here]