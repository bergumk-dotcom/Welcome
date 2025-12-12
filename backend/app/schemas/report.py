"""
Report schemas for request/response validation
"""

from datetime import datetime
from typing import Optional, Dict, Any
from uuid import UUID
from pydantic import BaseModel, Field


class ReportBase(BaseModel):
    """Base report schema"""
    type: str = Field(..., description="Report type")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Report parameters")


class ReportCreate(ReportBase):
    """Schema for creating a report"""
    pass


class ReportUpdate(BaseModel):
    """Schema for updating a report"""
    status: Optional[str] = None
    file_url: Optional[str] = None
    file_path: Optional[str] = None
    error_message: Optional[str] = None
    completed_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None


class ReportInDB(ReportBase):
    """Schema for report in database"""
    id: UUID
    user_id: UUID
    status: str
    file_url: Optional[str] = None
    file_path: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class Report(ReportInDB):
    """Schema for report response"""
    pass


class ReportList(BaseModel):
    """Schema for list of reports"""
    reports: list[Report]
    total: int
    page: int
    page_size: int


class ReportGenerateRequest(BaseModel):
    """Schema for report generation request"""
    type: str = Field(..., description="Report type: executive_summary, risk_analysis, partner_performance, investment_opportunities")
    parameters: Dict[str, Any] = Field(
        default_factory=dict,
        description="Report parameters (e.g., start_date, end_date, filters)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "type": "executive_summary",
                "parameters": {
                    "start_date": "2024-01-01T00:00:00Z",
                    "end_date": "2024-12-31T23:59:59Z"
                }
            }
        }


class ReportGenerateResponse(BaseModel):
    """Schema for report generation response"""
    report_id: UUID
    status: str
    message: str
    estimated_completion: Optional[datetime] = None


class ReportDownloadResponse(BaseModel):
    """Schema for report download response"""
    report_id: UUID
    download_url: str
    expires_at: datetime
    file_size: Optional[int] = None
    content_type: str