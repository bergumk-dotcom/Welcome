"""
Export schemas for request/response validation
"""

from datetime import datetime
from typing import Optional, Dict, Any
from uuid import UUID
from pydantic import BaseModel, Field


class ExportRequest(BaseModel):
    """Base schema for export request"""
    start_date: datetime = Field(..., description="Start date for export")
    end_date: datetime = Field(..., description="End date for export")
    filters: Optional[Dict[str, Any]] = Field(default=None, description="Additional filters")

    class Config:
        json_schema_extra = {
            "example": {
                "start_date": "2024-01-01T00:00:00Z",
                "end_date": "2024-12-31T23:59:59Z",
                "filters": {
                    "platform": "twitter",
                    "sentiment": "negative"
                }
            }
        }


class MentionsExportRequest(ExportRequest):
    """Schema for mentions export request"""
    platform: Optional[str] = Field(default=None, description="Filter by platform")
    keyword: Optional[str] = Field(default=None, description="Filter by keyword")
    sentiment: Optional[str] = Field(default=None, description="Filter by sentiment")


class RisksExportRequest(ExportRequest):
    """Schema for risks export request"""
    category: Optional[str] = Field(default=None, description="Filter by category")
    severity: Optional[str] = Field(default=None, description="Filter by severity")
    status: Optional[str] = Field(default=None, description="Filter by status")


class PartnersExportRequest(BaseModel):
    """Schema for partners export request"""
    industry: Optional[str] = Field(default=None, description="Filter by industry")
    status: Optional[str] = Field(default=None, description="Filter by status")
    include_metrics: bool = Field(default=True, description="Include partner metrics")


class InvestmentsExportRequest(ExportRequest):
    """Schema for investments export request"""
    investment_type: Optional[str] = Field(default=None, description="Filter by investment type")
    min_confidence: Optional[float] = Field(default=None, ge=0, le=1, description="Minimum confidence score")
    min_value: Optional[float] = Field(default=None, ge=0, description="Minimum estimated value")


class ExportResponse(BaseModel):
    """Schema for export response"""
    export_id: UUID
    status: str
    message: str
    download_url: Optional[str] = None
    expires_at: Optional[datetime] = None
    record_count: Optional[int] = None
    file_size: Optional[int] = None
    format: str


class ExportStatusResponse(BaseModel):
    """Schema for export status response"""
    export_id: UUID
    status: str
    progress: Optional[float] = Field(default=None, ge=0, le=100, description="Progress percentage")
    record_count: Optional[int] = None
    error_message: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None


class ExportDownloadResponse(BaseModel):
    """Schema for export download response"""
    export_id: UUID
    download_url: str
    expires_at: datetime
    file_size: int
    content_type: str
    filename: str


class ExportMetadata(BaseModel):
    """Schema for export metadata"""
    export_type: str
    record_count: int
    exported_at: str
    format_version: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    filters: Optional[Dict[str, Any]] = None


class BulkExportRequest(BaseModel):
    """Schema for bulk export request"""
    export_types: list[str] = Field(..., description="List of export types to generate")
    start_date: datetime
    end_date: datetime
    format: str = Field(default="csv", description="Export format (csv, excel, json)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "export_types": ["mentions", "risks", "investments"],
                "start_date": "2024-01-01T00:00:00Z",
                "end_date": "2024-12-31T23:59:59Z",
                "format": "csv"
            }
        }


class BulkExportResponse(BaseModel):
    """Schema for bulk export response"""
    job_id: UUID
    status: str
    message: str
    exports: list[ExportResponse]
    estimated_completion: Optional[datetime] = None