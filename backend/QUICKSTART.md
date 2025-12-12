# Quick Start Guide

Get the SnapDev backend up and running in minutes.

## Prerequisites

Before you begin, ensure you have:

- **Python 3.11+** installed
- **Docker** and **Docker Compose** installed
- **Git** (to clone the repository)
- A terminal/command prompt

## Step-by-Step Setup

### 1. Navigate to Backend Directory

```bash
cd backend
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all required Python packages including FastAPI, SQLAlchemy, pytest, and more.

### 4. Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env
```

**Edit `.env` file** with your preferred text editor:

```bash
# Minimal configuration for local development
DATABASE_URL=postgresql+asyncpg://snapdev:snapdev_dev_password@localhost:5432/snapdev
REDIS_URL=redis://localhost:6379/0
ELASTICSEARCH_URL=http://localhost:9200
SECRET_KEY=your-secret-key-change-this-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

**Important:** Generate a secure `SECRET_KEY` for production:

```bash
# Generate a secure random key
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 5. Start Infrastructure Services

Start PostgreSQL, Redis, and Elasticsearch using Docker:

```bash
docker-compose up -d postgres redis elasticsearch
```

**Verify services are running:**

```bash
docker-compose ps
```

You should see three services running:
- `snapdev-postgres` on port 5432
- `snapdev-redis` on port 6379
- `snapdev-elasticsearch` on ports 9200 and 9300

**Wait for services to be healthy** (about 30 seconds):

```bash
# Check service health
docker-compose ps

# Or watch logs
docker-compose logs -f
```

### 6. Run Database Migrations

Apply database migrations to create the user table:

```bash
alembic upgrade head
```

Expected output:
```
INFO  [alembic.runtime.migration] Running upgrade  -> 001, Initial user model
```

### 7. Verify Setup

Run the verification script to ensure everything is configured correctly:

```bash
python verify_setup.py
```

This checks:
- ✓ Python version
- ✓ Project structure
- ✓ Environment variables
- ✓ Dependencies
- ✓ Database connection
- ✓ Redis connection
- ✓ Elasticsearch connection
- ✓ Application health

### 8. Start the Development Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
✓ Database connection established
INFO:     Application startup complete.
```

### 9. Test the API

Open your browser and visit:

- **API Root**: http://localhost:8000
- **Interactive API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

Or use curl:

```bash
# Health check
curl http://localhost:8000/health

# API root
curl http://localhost:8000
```

### 10. Run Tests

In a new terminal (keep the server running):

```bash
# Activate virtual environment
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=app --cov-report=term-missing
```

Expected output:
```
============================= test session starts ==============================
collected 69 items

tests/test_auth.py ........................                              [ 34%]
tests/test_security.py .................                                 [ 59%]
tests/test_user_crud.py ............................                     [100%]

============================== 69 passed in 2.45s ===============================
```

## Quick Test: Register and Login

### Register a New User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "securepassword123",
    "full_name": "Test User"
  }'
```

Expected response:
```json
{
  "id": "uuid-here",
  "email": "test@example.com",
  "full_name": "Test User",
  "role": "user",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

### Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=securepassword123"
```

Expected response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Get Current User

```bash
# Save the token from login response
TOKEN="your-access-token-here"

curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer $TOKEN"
```

Expected response:
```json
{
  "id": "uuid-here",
  "email": "test@example.com",
  "full_name": "Test User",
  "role": "user",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

## Common Issues and Solutions

### Issue: Port Already in Use

**Error:** `Address already in use`

**Solution:**
```bash
# Find process using port 8000
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill the process or use a different port
uvicorn app.main:app --reload --port 8001
```

### Issue: Database Connection Failed

**Error:** `could not connect to server`

**Solution:**
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Restart PostgreSQL
docker-compose restart postgres

# Check logs
docker-compose logs postgres
```

### Issue: Module Not Found

**Error:** `ModuleNotFoundError: No module named 'fastapi'`

**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # or venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: Migration Failed

**Error:** `Target database is not up to date`

**Solution:**
```bash
# Check current migration status
alembic current

# Upgrade to latest
alembic upgrade head

# If issues persist, reset database (CAUTION: deletes all data)
docker-compose down -v
docker-compose up -d postgres
alembic upgrade head
```

### Issue: Permission Denied on verify_setup.py

**Error:** `Permission denied`

**Solution:**
```bash
# Make script executable (macOS/Linux)
chmod +x verify_setup.py

# Or run with python
python verify_setup.py
```

### Issue: Elasticsearch Won't Start

**Error:** `max virtual memory areas vm.max_map_count [65530] is too low`

**Solution (Linux/macOS):**
```bash
# Increase vm.max_map_count
sudo sysctl -w vm.max_map_count=262144

# Make permanent
echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
```

**Solution (Windows with WSL2):**
```powershell
# In PowerShell as Administrator
wsl -d docker-desktop sysctl -w vm.max_map_count=262144
```

## Development Workflow

### Daily Development

1. **Start services** (if not running):
   ```bash
   docker-compose up -d
   ```

2. **Activate virtual environment**:
   ```bash
   source venv/bin/activate
   ```

3. **Start development server**:
   ```bash
   uvicorn app.main:app --reload
   ```

4. **Make changes** to code (server auto-reloads)

5. **Run tests** after changes:
   ```bash
   pytest
   ```

### Creating New Migrations

When you modify database models:

```bash
# Generate migration
alembic revision --autogenerate -m "description of changes"

# Review the generated migration in alembic/versions/

# Apply migration
alembic upgrade head
```

### Stopping Services

```bash
# Stop development server
# Press Ctrl+C in the terminal

# Stop Docker services
docker-compose down

# Stop and remove volumes (deletes data)
docker-compose down -v
```

## Using Docker Compose for Full Stack

To run the entire application in Docker (optional):

1. **Uncomment the `app` service** in [`docker-compose.yml`](docker-compose.yml:52-73)

2. **Build and start all services**:
   ```bash
   docker-compose up -d --build
   ```

3. **View logs**:
   ```bash
   docker-compose logs -f app
   ```

4. **Access the API**:
   - API: http://localhost:8000
   - Docs: http://localhost:8000/docs

## Next Steps

Now that your backend is running:

1. **Explore the API** at http://localhost:8000/docs
2. **Read the API Documentation** in [`API.md`](API.md)
3. **Review the test suite** in [`tests/README.md`](tests/README.md)
4. **Check the main README** for architecture details: [`README.md`](README.md)

## Getting Help

- **API Documentation**: http://localhost:8000/docs
- **Test Documentation**: [`tests/README.md`](tests/README.md)
- **Main README**: [`README.md`](README.md)
- **Environment Variables**: [`.env.example`](.env.example)

## Production Deployment

For production deployment:

1. **Use a production-grade ASGI server**:
   ```bash
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

2. **Set secure environment variables**:
   - Generate strong `SECRET_KEY`
   - Use production database credentials
   - Enable HTTPS
   - Configure CORS properly

3. **Run behind a reverse proxy** (nginx, Caddy)

4. **Set up monitoring and logging**

5. **Use managed services** for PostgreSQL, Redis, and Elasticsearch

See deployment documentation for detailed production setup instructions.