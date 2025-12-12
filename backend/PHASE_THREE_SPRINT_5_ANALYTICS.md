# Phase Three Sprint 5: Advanced Analytics and Reporting

## Overview
Sprint 5 implements advanced analytics, reporting with PDF generation, and data export capabilities.

## ✅ Completed Components

### 1. Dependencies Updated
- **File**: `backend/requirements.txt`
- Added: reportlab, weasyprint, matplotlib, openpyxl, Pillow

### 2. Models
- **File**: `backend/app/models/report.py`
- Report model with fields: user_id, type, status, file_url, parameters, created_at, etc.
- Relationship added to User model

### 3. Services

#### Analytics Service
- **File**: `backend/app/services/analytics.py`
- Functions:
  - `get_historical_trends()` - MoM/YoY comparisons
  - `get_sentiment_breakdown()` - Sentiment distribution over time
  - `get_risk_heatmap()` - Risk distribution by category/severity
  - `get_partner_rankings()` - Top/bottom performing partners
  - `get_investment_pipeline()` - Investment funnel analysis

#### Report Generator Service
- **File**: `backend/app/services/report_generator.py`
- Functions:
  - `generate_executive_summary()` - Executive report with charts
  - `generate_risk_analysis()` - Detailed risk breakdown
  - `generate_partner_performance()` - Partner rankings
  - `generate_investment_opportunities()` - Investment pipeline
- Uses ReportLab for PDF generation
- Includes matplotlib charts

#### Export Service
- **File**: `backend/app/services/export.py`
- Functions:
  - `export_mentions_csv()` - Export social mentions
  - `export_risks_csv()` - Export risks
  - `export_partners_excel()` - Export partners with multiple sheets
  - `export_investments_csv()` - Export investments
  - `export_to_json()` - Generic JSON export
  - `stream_csv_export()` - Streaming for large datasets

### 4. Report Templates
- **Directory**: `backend/app/templates/reports/`
- Files:
  - `executive_summary.html` - Executive report template
  - `risk_analysis.html` - Risk analysis template
  - `partner_performance.html` - Partner performance template
  - `investment_opportunities.html` - Investment opportunities template

### 5. Schemas
- **Files**:
  - `backend/app/schemas/report.py` - Report request/response schemas
  - `backend/app/schemas/analytics.py` - Analytics response schemas
  - `backend/app/schemas/export.py` - Export request/response schemas

### 6. CRUD Operations
- **File**: `backend/app/crud/report.py`
- Functions for report management: create, read, update, delete, status updates

## 🚧 Remaining Implementation

### 1. Analytics Endpoints
**File**: `backend/app/api/v1/endpoints/analytics.py`

```python
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from app.api.deps import get_current_user, get_db
from app.services.analytics import analytics_service
from app.schemas.analytics import *

router = APIRouter()

@router.get("/trends", response_model=HistoricalTrendsResponse)
async def get_trends(
    start_date: datetime = Query(...),
    end_date: datetime = Query(...),
    metric_type: str = Query(default="all"),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get historical trends with MoM/YoY comparisons"""
    return await analytics_service.get_historical_trends(
        db, start_date, end_date, metric_type
    )

@router.get("/sentiment-breakdown", response_model=SentimentBreakdownResponse)
async def get_sentiment_breakdown(
    start_date: datetime = Query(...),
    end_date: datetime = Query(...),
    group_by: str = Query(default="day"),
    current_user = Depends(get_current_user)
):
    """Get sentiment distribution and trends"""
    return await analytics_service.get_sentiment_breakdown(
        start_date, end_date, group_by
    )

@router.get("/risk-heatmap", response_model=RiskHeatmapResponse)
async def get_risk_heatmap(
    start_date: datetime = Query(...),
    end_date: datetime = Query(...),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get risk distribution heatmap"""
    return await analytics_service.get_risk_heatmap(db, start_date, end_date)

@router.get("/partner-rankings", response_model=PartnerRankingsResponse)
async def get_partner_rankings(
    limit: int = Query(default=10, ge=1, le=100),
    sort_by: str = Query(default="engagement"),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get partner performance rankings"""
    return await analytics_service.get_partner_rankings(db, limit, sort_by)

@router.get("/investment-pipeline", response_model=InvestmentPipelineResponse)
async def get_investment_pipeline(
    start_date: datetime = Query(...),
    end_date: datetime = Query(...),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get investment opportunity pipeline"""
    return await analytics_service.get_investment_pipeline(
        db, start_date, end_date
    )
```

### 2. Report Endpoints
**File**: `backend/app/api/v1/endpoints/reports.py`

```python
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.api.deps import get_current_user, get_db
from app.crud import report as report_crud
from app.schemas.report import *
from app.tasks.reports import generate_report_task

router = APIRouter()

@router.post("/generate", response_model=ReportGenerateResponse)
async def generate_report(
    request: ReportGenerateRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Generate a new report (async)"""
    # Create report record
    report = await report_crud.create(
        db, current_user.id, ReportCreate(**request.model_dump())
    )
    
    # Queue report generation
    background_tasks.add_task(
        generate_report_task.delay,
        str(report.id)
    )
    
    return ReportGenerateResponse(
        report_id=report.id,
        status="pending",
        message="Report generation started"
    )

@router.get("", response_model=ReportList)
async def list_reports(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """List user's reports"""
    reports = await report_crud.get_by_user(db, current_user.id, skip, limit)
    total = await report_crud.count_by_user(db, current_user.id)
    
    return ReportList(
        reports=reports,
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )

@router.get("/{report_id}", response_model=Report)
async def get_report(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get report details"""
    report = await report_crud.get_by_id(db, report_id)
    if not report or report.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Report not found")
    return report

@router.get("/{report_id}/download")
async def download_report(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Download report file"""
    report = await report_crud.get_by_id(db, report_id)
    if not report or report.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Report not found")
    
    if report.status != "completed":
        raise HTTPException(status_code=400, detail="Report not ready")
    
    # Return file response
    from fastapi.responses import FileResponse
    return FileResponse(
        report.file_path,
        media_type="application/pdf",
        filename=f"report_{report.id}.pdf"
    )

@router.delete("/{report_id}")
async def delete_report(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Delete a report"""
    report = await report_crud.get_by_id(db, report_id)
    if not report or report.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Report not found")
    
    await report_crud.delete(db, report_id)
    return {"message": "Report deleted"}
```

### 3. Export Endpoints
**File**: `backend/app/api/v1/endpoints/exports.py`

```python
from fastapi import APIRouter, Depends, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from uuid import uuid4
from app.api.deps import get_current_user, get_db
from app.services.export import export_service
from app.schemas.export import *

router = APIRouter()

@router.post("/mentions/csv", response_model=ExportResponse)
async def export_mentions_csv(
    request: MentionsExportRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Export social mentions to CSV"""
    export_id = uuid4()
    output_path = f"/tmp/exports/mentions_{export_id}.csv"
    
    background_tasks.add_task(
        export_service.export_mentions_csv,
        request.start_date,
        request.end_date,
        output_path
    )
    
    return ExportResponse(
        export_id=export_id,
        status="processing",
        message="Export started",
        format="csv"
    )

@router.post("/risks/csv", response_model=ExportResponse)
async def export_risks_csv(
    request: RisksExportRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Export risks to CSV"""
    export_id = uuid4()
    output_path = f"/tmp/exports/risks_{export_id}.csv"
    
    background_tasks.add_task(
        export_service.export_risks_csv,
        db,
        request.start_date,
        request.end_date,
        output_path
    )
    
    return ExportResponse(
        export_id=export_id,
        status="processing",
        message="Export started",
        format="csv"
    )

@router.post("/partners/excel", response_model=ExportResponse)
async def export_partners_excel(
    request: PartnersExportRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Export partners to Excel"""
    export_id = uuid4()
    output_path = f"/tmp/exports/partners_{export_id}.xlsx"
    
    background_tasks.add_task(
        export_service.export_partners_excel,
        db,
        output_path
    )
    
    return ExportResponse(
        export_id=export_id,
        status="processing",
        message="Export started",
        format="excel"
    )

@router.post("/investments/csv", response_model=ExportResponse)
async def export_investments_csv(
    request: InvestmentsExportRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Export investments to CSV"""
    export_id = uuid4()
    output_path = f"/tmp/exports/investments_{export_id}.csv"
    
    background_tasks.add_task(
        export_service.export_investments_csv,
        db,
        request.start_date,
        request.end_date,
        output_path
    )
    
    return ExportResponse(
        export_id=export_id,
        status="processing",
        message="Export started",
        format="csv"
    )

@router.get("/{export_id}/download")
async def download_export(
    export_id: str,
    current_user = Depends(get_current_user)
):
    """Download export file"""
    # Find export file
    import glob
    files = glob.glob(f"/tmp/exports/*_{export_id}.*")
    
    if not files:
        raise HTTPException(status_code=404, detail="Export not found")
    
    file_path = files[0]
    filename = os.path.basename(file_path)
    
    return FileResponse(
        file_path,
        filename=filename
    )
```

### 4. Celery Task for Report Generation
**File**: `backend/app/tasks/reports.py`

```python
from celery import shared_task
from app.core.celery_app import celery_app
from app.db.session import AsyncSessionLocal
from app.crud import report as report_crud
from app.services.report_generator import report_generator
import logging

logger = logging.getLogger(__name__)

@celery_app.task(name="generate_report")
def generate_report_task(report_id: str):
    """
    Background task to generate report
    
    Args:
        report_id: Report UUID as string
    """
    import asyncio
    asyncio.run(_generate_report(report_id))

async def _generate_report(report_id: str):
    """Async function to generate report"""
    async with AsyncSessionLocal() as db:
        try:
            # Get report
            from uuid import UUID
            report = await report_crud.get_by_id(db, UUID(report_id))
            
            if not report:
                logger.error(f"Report {report_id} not found")
                return
            
            # Update status to processing
            await report_crud.update_status(db, report.id, "processing")
            
            # Generate report based on type
            output_path = f"/tmp/reports/report_{report_id}.pdf"
            
            if report.type == "executive_summary":
                await report_generator.generate_executive_summary(
                    db, report.parameters, output_path
                )
            elif report.type == "risk_analysis":
                await report_generator.generate_risk_analysis(
                    db, report.parameters, output_path
                )
            elif report.type == "partner_performance":
                await report_generator.generate_partner_performance(
                    db, report.parameters, output_path
                )
            elif report.type == "investment_opportunities":
                await report_generator.generate_investment_opportunities(
                    db, report.parameters, output_path
                )
            else:
                raise ValueError(f"Unknown report type: {report.type}")
            
            # Update report with file path
            from datetime import datetime, timedelta
            await report_crud.update(
                db,
                report.id,
                ReportUpdate(
                    status="completed",
                    file_path=output_path,
                    file_url=f"/api/v1/reports/{report_id}/download",
                    completed_at=datetime.utcnow(),
                    expires_at=datetime.utcnow() + timedelta(days=7)
                )
            )
            
            logger.info(f"Report {report_id} generated successfully")
            
        except Exception as e:
            logger.error(f"Error generating report {report_id}: {str(e)}")
            await report_crud.update_status(
                db, UUID(report_id), "failed", str(e)
            )
```

### 5. Database Migration
**File**: `backend/alembic/versions/005_reports_table.py`

```python
"""add reports table

Revision ID: 005
Revises: 004
Create Date: 2024-01-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = '005'
down_revision = '004'
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        'reports',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('type', sa.String(100), nullable=False),
        sa.Column('status', sa.String(50), nullable=False, server_default='pending'),
        sa.Column('file_url', sa.Text(), nullable=True),
        sa.Column('file_path', sa.Text(), nullable=True),
        sa.Column('parameters', postgresql.JSON(), nullable=False, server_default='{}'),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('expires_at', sa.DateTime(), nullable=True),
    )
    
    op.create_index('ix_reports_user_id', 'reports', ['user_id'])
    op.create_index('ix_reports_type', 'reports', ['type'])
    op.create_index('ix_reports_status', 'reports', ['status'])
    op.create_index('ix_reports_created_at', 'reports', ['created_at'])
    op.create_index('ix_reports_expires_at', 'reports', ['expires_at'])

def downgrade() -> None:
    op.drop_index('ix_reports_expires_at')
    op.drop_index('ix_reports_created_at')
    op.drop_index('ix_reports_status')
    op.drop_index('ix_reports_type')
    op.drop_index('ix_reports_user_id')
    op.drop_table('reports')
```

### 6. Update API Router
**File**: `backend/app/api/v1/api.py`

Add to existing router:
```python
from app.api.v1.endpoints import analytics, reports, exports

api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(exports.router, prefix="/exports", tags=["exports"])
```

## Frontend Implementation Guide

### 1. Analytics Service
**File**: `frontend/src/services/analytics.ts`

```typescript
import api from './api';

export interface TrendsParams {
  start_date: string;
  end_date: string;
  metric_type?: string;
}

export const analyticsService = {
  getTrends: async (params: TrendsParams) => {
    const response = await api.get('/analytics/trends', { params });
    return response.data;
  },

  getSentimentBreakdown: async (params: { start_date: string; end_date: string; group_by?: string }) => {
    const response = await api.get('/analytics/sentiment-breakdown', { params });
    return response.data;
  },

  getRiskHeatmap: async (params: { start_date: string; end_date: string }) => {
    const response = await api.get('/analytics/risk-heatmap', { params });
    return response.data;
  },

  getPartnerRankings: async (params: { limit?: number; sort_by?: string }) => {
    const response = await api.get('/analytics/partner-rankings', { params });
    return response.data;
  },

  getInvestmentPipeline: async (params: { start_date: string; end_date: string }) => {
    const response = await api.get('/analytics/investment-pipeline', { params });
    return response.data;
  }
};
```

### 2. Reports Service
**File**: `frontend/src/services/reports.ts`

```typescript
import api from './api';

export const reportsService = {
  generateReport: async (type: string, parameters: any) => {
    const response = await api.post('/reports/generate', { type, parameters });
    return response.data;
  },

  listReports: async (page = 1, pageSize = 10) => {
    const response = await api.get('/reports', {
      params: { skip: (page - 1) * pageSize, limit: pageSize }
    });
    return response.data;
  },

  getReport: async (reportId: string) => {
    const response = await api.get(`/reports/${reportId}`);
    return response.data;
  },

  downloadReport: async (reportId: string) => {
    const response = await api.get(`/reports/${reportId}/download`, {
      responseType: 'blob'
    });
    return response.data;
  },

  deleteReport: async (reportId: string) => {
    const response = await api.delete(`/reports/${reportId}`);
    return response.data;
  }
};
```

### 3. Analytics Dashboard Page
**File**: `frontend/src/pages/analytics.tsx`

Create a comprehensive analytics dashboard with:
- Date range selector
- Trend charts (MoM/YoY comparisons)
- Sentiment distribution pie chart
- Risk heatmap
- Partner rankings table
- Investment pipeline funnel
- Export buttons for each section

### 4. Add Export Buttons
Update existing pages to include export functionality:
- Social Monitoring page: Add "Export to CSV" button
- Risk & Compliance page: Add "Export Risks" button
- Partner Alignment page: Add "Export to Excel" button
- AI Investments page: Add "Export Opportunities" button

## Testing

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Run Migration
```bash
alembic upgrade head
```

### 3. Test Report Generation
```python
# Test script
import asyncio
from app.services.report_generator import report_generator
from app.db.session import AsyncSessionLocal
from datetime import datetime, timedelta

async def test_report():
    async with AsyncSessionLocal() as db:
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=30)
        
        parameters = {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        }
        
        output_path = "/tmp/test_report.pdf"
        await report_generator.generate_executive_summary(
            db, parameters, output_path
        )
        print(f"Report generated: {output_path}")

asyncio.run(test_report())
```

### 4. Test Export
```python
# Test export
import asyncio
from app.services.export import export_service
from app.db.session import AsyncSessionLocal
from datetime import datetime, timedelta

async def test_export():
    async with AsyncSessionLocal() as db:
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=7)
        
        output_path = "/tmp/test_export.csv"
        await export_service.export_risks_csv(
            db, start_date, end_date, output_path
        )
        print(f"Export generated: {output_path}")

asyncio.run(test_export())
```

## API Endpoints Summary

### Analytics
- `GET /api/v1/analytics/trends` - Historical trends
- `GET /api/v1/analytics/sentiment-breakdown` - Sentiment analysis
- `GET /api/v1/analytics/risk-heatmap` - Risk distribution
- `GET /api/v1/analytics/partner-rankings` - Partner performance
- `GET /api/v1/analytics/investment-pipeline` - Investment funnel

### Reports
- `POST /api/v1/reports/generate` - Generate report
- `GET /api/v1/reports` - List reports
- `GET /api/v1/reports/{id}` - Get report details
- `GET /api/v1/reports/{id}/download` - Download report
- `DELETE /api/v1/reports/{id}` - Delete report

### Exports
- `POST /api/v1/exports/mentions/csv` - Export mentions
- `POST /api/v1/exports/risks/csv` - Export risks
- `POST /api/v1/exports/partners/excel` - Export partners
- `POST /api/v1/exports/investments/csv` - Export investments
- `GET /api/v1/exports/{id}/download` - Download export

## Report Types

1. **Executive Summary**: High-level overview with key metrics, trends, and comparisons
2. **Risk Analysis**: Detailed risk breakdown by category and severity
3. **Partner Performance**: Rankings and detailed partner metrics
4. **Investment Opportunities**: Pipeline analysis and high-confidence opportunities

## Export Formats

1. **CSV**: Simple tabular data export
2. **Excel**: Multi-sheet workbooks with summaries
3. **JSON**: API-friendly format
4. **PDF**: Professional reports with charts

## Notes

- Reports expire after 7 days by default
- Large exports use streaming to handle memory efficiently
- All operations are async and non-blocking
- Rate limiting should be applied to export endpoints
- File storage can be configured for local or S3
- Charts are generated using matplotlib
- PDFs use ReportLab for professional formatting

## Next Steps

1. Implement remaining endpoints (analytics, reports, exports)
2. Create Celery task for report generation
3. Run database migration
4. Update API router
5. Implement frontend services and pages
6. Add export buttons to existing pages
7. Test all functionality
8. Deploy and monitor

## Security Considerations

- Validate all user inputs
- Implement rate limiting on export endpoints
- Ensure users can only access their own reports
- Clean up expired reports regularly
- Sanitize file paths to prevent directory traversal
- Implement proper authentication on all endpoints