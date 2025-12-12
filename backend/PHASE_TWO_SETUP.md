# Phase Two Database Setup Guide

This guide covers the setup and migration for Phase Two core business models.

## Overview

Phase Two Sprint 1 implements the database foundation with 6 core models:
- **MonitoredKeyword**: Keywords to track across various sources
- **Partner**: Business partners and alignment tracking
- **PartnerMetric**: Partner metrics over time
- **AIInvestment**: AI investment opportunities
- **Risk**: Risk tracking and compliance
- **AlertRule**: Alert configuration and thresholds

## Prerequisites

- Docker and Docker Compose installed
- Backend environment configured (`.env` file)
- Database container running

## Database Migration

### Step 1: Start the Database

```bash
cd backend
docker compose up -d db
```

Wait a few seconds for PostgreSQL to initialize.

### Step 2: Run Migrations

Run the Alembic migration to create all Phase Two tables:

```bash
# Using Docker Compose
docker compose run --rm backend alembic upgrade head

# Or if running locally with Python virtual environment
python -m alembic upgrade head
```

This will:
- Create 6 new enum types (keyword_category, engagement_level, investment_type, risk_severity, risk_status, metric_type)
- Create 6 new tables with proper indexes and foreign key constraints
- Set up all relationships between models

### Step 3: Verify Migration

Check that the migration was successful:

```bash
docker compose run --rm backend alembic current
```

You should see: `002 (head)`

## Seed Sample Data

To populate the database with sample data for testing:

```bash
# Using Docker Compose
docker compose run --rm backend python scripts/seed_data.py

# Or if running locally
python scripts/seed_data.py
```

This will create:
- 6 monitored keywords across different categories
- 4 business partners with varying alignment scores
- Partner metrics for the last 90 days
- 4 AI investment opportunities
- 4 risk items with different severity levels
- 4 alert rules for different metric types

The seed script is **idempotent** - you can run it multiple times safely without creating duplicates.

## Database Schema Details

### Tables Created

1. **monitored_keywords**
   - Tracks keywords across categories (technology, market, competitor, regulation, sentiment, other)
   - Indexed on: id, term, category, is_active

2. **partners**
   - Business partner information with alignment scores
   - Indexed on: id, name (unique), alignment_score

3. **partner_metrics**
   - Time-series metrics for partners
   - Foreign key to partners (CASCADE delete)
   - Indexed on: id, partner_id, date

4. **ai_investments**
   - Investment opportunities tracking
   - Indexed on: id, company_name, investment_type, date, opportunity_score, sector

5. **risks**
   - Risk and compliance tracking
   - Indexed on: id, source_id, severity, status, detected_at, category

6. **alert_rules**
   - Alert configuration and thresholds
   - Indexed on: id, name (unique), metric_type, is_active

### Relationships

- **Partner** ↔ **PartnerMetric**: One-to-many relationship with cascade delete

## Rollback

To rollback the Phase Two migration:

```bash
docker compose run --rm backend alembic downgrade 001
```

This will:
- Drop all 6 tables
- Drop all 6 enum types
- Preserve the Phase One user table

## Verification

### Check Tables

```bash
docker compose exec db psql -U postgres -d fluffy_rabbit_hug -c "\dt"
```

You should see:
- users
- monitored_keywords
- partners
- partner_metrics
- ai_investments
- risks
- alert_rules

### Check Enum Types

```bash
docker compose exec db psql -U postgres -d fluffy_rabbit_hug -c "\dT"
```

You should see all custom enum types.

### Query Sample Data

```bash
# Check partners
docker compose exec db psql -U postgres -d fluffy_rabbit_hug -c "SELECT name, alignment_score FROM partners;"

# Check risks
docker compose exec db psql -U postgres -d fluffy_rabbit_hug -c "SELECT source_id, severity, status FROM risks;"
```

## Next Steps

After completing Sprint 1:
- **Sprint 2**: Implement data ingestion pipelines
- **Sprint 3**: Create REST API endpoints for all models
- **Sprint 4**: Add real-time monitoring and alerts

## Troubleshooting

### Migration Fails

If the migration fails:
1. Check database connection in `.env`
2. Ensure database container is running: `docker compose ps`
3. Check logs: `docker compose logs db`
4. Verify no conflicting tables exist

### Seed Script Fails

If seeding fails:
1. Ensure migration completed successfully
2. Check database permissions
3. Review error messages for specific issues

### Connection Issues

If you can't connect to the database:
1. Verify `.env` configuration
2. Check database container status
3. Ensure ports are not conflicting (default: 5432)

## Development Notes

### Model Conventions

All models follow these conventions:
- UUID primary keys
- `created_at` and `updated_at` timestamps
- Proper type hints throughout
- Comprehensive docstrings
- SQLAlchemy 2.0 async patterns

### CRUD Operations

Each model has a corresponding CRUD module in `app/crud/` with:
- `get_by_id()`: Fetch single record
- `get_multi()`: Fetch multiple with pagination
- `create()`: Create new record
- `update()`: Update existing record
- `delete()`: Delete record
- Specialized queries (e.g., `get_active()`, `get_by_severity()`)

### Schemas

Each model has Pydantic schemas in `app/schemas/`:
- `*Create`: For creating new records
- `*Update`: For updating existing records (all fields optional)
- `*Response`: For API responses

## Support

For issues or questions:
1. Check the main `README.md` in the backend directory
2. Review the Phase Two development plan in `Backend-dev-plan.md`
3. Consult the API documentation in `API.md`