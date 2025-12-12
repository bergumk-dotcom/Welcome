# Fluffy Rabbit Hug - Quick Start Guide

This guide will help you set up and run the full stack application from scratch.

## Prerequisites

- **Docker & Docker Compose**: For running database, cache, and search services.
- **Python 3.10+**: For the backend API.
- **Node.js 18+ & pnpm**: For the frontend application.
- **Git**: For version control.

## 1. System Services Setup

Start the required infrastructure services using Docker Compose.

```bash
# From the project root
cd backend
docker-compose up -d
```

This starts:
- PostgreSQL (Database) on port `5432`
- Redis (Cache & Queue) on port `6379`
- Elasticsearch (Search Engine) on port `9200`

## 2. Backend Setup

### Configuration
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create the environment file:
   ```bash
   cp .env.example .env
   ```
3. Update `.env` with your settings (defaults usually work for local dev).

### Installation & Database
1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run database migrations:
   ```bash
   alembic upgrade head
   ```
4. Seed initial data (optional but recommended):
   ```bash
   python scripts/seed_data.py
   ```

### Running the Backend
Start the API server:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/api/v1/health

### Running Background Workers (Optional)
If you need to process background tasks (notifications, data collection):
```bash
# In a new terminal, activate venv first
celery -A app.core.celery_app worker --loglevel=info
```

## 3. Frontend Setup

### Configuration
1. Navigate to the frontend directory:
   ```bash
   cd ../frontend
   ```
2. Create environment file (if not exists):
   ```bash
   # Create .env.local
   echo "VITE_API_URL=http://localhost:8000" > .env.local
   ```

### Installation & Running
1. Install dependencies:
   ```bash
   pnpm install
   ```
2. Start the development server:
   ```bash
   pnpm dev
   ```
- Application: http://localhost:5173

## 4. Verification

1. **Open the App**: Go to http://localhost:5173
2. **Register**: Create a new account.
3. **Login**: Log in with your new credentials.
4. **Check Dashboard**: Ensure you see the dashboard and no network errors in the console.
5. **Test Connection**:
   - Backend should log requests.
   - Frontend network tab should show successful calls to `http://localhost:8000/api/v1/...`

## Troubleshooting

- **Database Connection Error**: Ensure Docker containers are running (`docker ps`). Check `.env` database credentials.
- **CORS Error**: Ensure backend CORS settings allow `http://localhost:5173`.
- **"Module not found"**: Run `pip install -r requirements.txt` or `pnpm install` again.
- **Elasticsearch Errors**: It may take a minute for ES to start. Check docker logs: `docker-compose logs elasticsearch`.