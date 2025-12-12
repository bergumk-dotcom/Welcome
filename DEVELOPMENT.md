# Development Guide

This guide covers everything you need to know to contribute to the **Fluffy Rabbit Hug** platform, from setting up your local environment to submitting a pull request.

## 🛠️ Environment Setup

### Prerequisites
- **Python:** 3.11 or higher
- **Node.js:** 18 or higher
- **Docker & Docker Compose:** For running infrastructure (DB, Redis, Elasticsearch)

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Update .env if necessary

# Start Infrastructure (PostgreSQL, Redis, Elasticsearch)
docker-compose up -d postgres redis elasticsearch

# Run Migrations
alembic upgrade head

# Start Dev Server
uvicorn app.main:app --reload
```

The Backend API will be available at `http://localhost:8000`.
Docs: `http://localhost:8000/docs`.

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env.local
# Ensure VITE_API_URL=http://localhost:8000

# Start Dev Server
npm run dev
```

The Frontend will be available at `http://localhost:5173`.

---

## 📂 Project Structure

### Backend (`backend/`)
- `app/api/`: API route handlers (endpoints).
- `app/core/`: Core config, security, and celery app.
- `app/crud/`: Database Create/Read/Update/Delete operations.
- `app/db/`: Database models (SQLAlchemy) and session management.
- `app/schemas/`: Pydantic models for request/response validation.
- `app/services/`: Business logic (AI, scraping, analysis).
- `app/tasks/`: Celery background tasks.
- `tests/`: Pytest suite.

### Frontend (`frontend/`)
- `src/components/`: Reusable UI components (shadcn/ui).
- `src/hooks/`: Custom React hooks (data fetching).
- `src/pages/`: Main application pages/routes.
- `src/services/`: API client services (axios).
- `src/types/`: TypeScript type definitions.

---

## 💻 Development Workflow

### Adding a New Feature

1.  **Backend:**
    *   Create a Pydantic schema in `app/schemas/`.
    *   Create a SQLAlchemy model in `app/models/` (if DB change needed).
    *   Generate migration: `alembic revision --autogenerate -m "add feature"`.
    *   Implement CRUD logic in `app/crud/`.
    *   Create API endpoint in `app/api/v1/endpoints/`.
    *   Register router in `app/api/v1/api.py`.
    *   **Write Tests!** Add tests in `tests/`.

2.  **Frontend:**
    *   Add types in `src/types/`.
    *   Create API service function in `src/services/`.
    *   Create custom hook in `src/hooks/`.
    *   Build UI component/page using the hook.

### Running Tests

**Backend:**
```bash
cd backend
pytest
```

**Frontend:**
```bash
cd frontend
npm run test
```

---

## 🐛 Common Tasks & Troubleshooting

### Database Migrations
Always run migrations after modifying SQLAlchemy models:
```bash
# Generate
alembic revision --autogenerate -m "description"

# Apply
alembic upgrade head
```

### Resetting the Database
If you need a fresh start (caution: deletes all data):
```bash
docker-compose down -v
docker-compose up -d postgres
alembic upgrade head
```

### Background Workers
If tasks aren't processing:
1.  Ensure Redis is running.
2.  Start the worker manually to see logs:
    ```bash
    celery -A app.core.celery_app worker --loglevel=info
    ```

### Code Style
- **Python:** Black & Flake8
- **TypeScript:** ESLint & Prettier

Run formatting before committing:
```bash
# Backend
black app/ tests/

# Frontend
npm run lint