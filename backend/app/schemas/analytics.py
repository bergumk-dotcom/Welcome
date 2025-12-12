"""
Analytics schemas for request/response validation
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class PeriodInfo(BaseModel):
    """Schema for period information"""
    start: str
    end: str
    days: int


class MetricChange(BaseModel):
    """Schema for metric change"""
    absolute: int
    percentage: float


class PeriodMetrics(BaseModel):
    """Schema for period metrics"""
    total_risks: int
    new_partners: int
    investment_opportunities: int


class TrendComparison(BaseModel):
    """Schema for trend comparison"""
    data: PeriodMetrics
    change: Dict[str, MetricChange]


class TrendIndicators(BaseModel):
    """Schema for trend indicators"""
    direction: str
    strength: float
    volatility: float


class HistoricalTrendsResponse(BaseModel):
    """Schema for historical trends response"""
    period: PeriodInfo
    current: PeriodMetrics
    comparisons: Dict[str, TrendComparison]
    trends: TrendIndicators


class SentimentDistribution(BaseModel):
    """Schema for sentiment distribution"""
    label: str
    count: int
    percentage: float


class SentimentOverTime(BaseModel):
    """Schema for sentiment over time"""
    date: str
    sentiments: Dict[str, int]
    avg_score: float


class SentimentBreakdownResponse(BaseModel):
    """Schema for sentiment breakdown response"""
    period: PeriodInfo
    distribution: Dict[str, int]
    over_time: List[Dict[str, Any]]
    average_score: float
    total_analyzed: int


class RiskBySeverity(BaseModel):
    """Schema for risk by severity"""
    count: int
    avg_impact: float


class RiskCategory(BaseModel):
    """Schema for risk category"""
    total: int
    percentage: float
    by_severity: Dict[str, RiskBySeverity]


class RiskHeatmapResponse(BaseModel):
    """Schema for risk heatmap response"""
    period: PeriodInfo
    total_risks: int
    heatmap: Dict[str, RiskCategory]
    severity_summary: Dict[str, int]


class PartnerMetrics(BaseModel):
    """Schema for partner metrics"""
    engagement_score: float
    sentiment_score: float
    growth_rate: float
    risk_level: str


class PartnerInfo(BaseModel):
    """Schema for partner info"""
    id: str
    name: str
    industry: str
    status: str


class PartnerRanking(BaseModel):
    """Schema for partner ranking"""
    partner: PartnerInfo
    metrics: PartnerMetrics
    score: float


class PartnerRankingsResponse(BaseModel):
    """Schema for partner rankings response"""
    sort_by: str
    total_partners: int
    top_performers: List[PartnerRanking]
    bottom_performers: List[PartnerRanking]
    average_score: float


class InvestmentOpportunity(BaseModel):
    """Schema for investment opportunity"""
    type: str
    count: int
    avg_value: float
    confidence: float


class PipelineStage(BaseModel):
    """Schema for pipeline stage"""
    count: int
    total_value: float
    opportunities: List[InvestmentOpportunity]


class ConversionPotential(BaseModel):
    """Schema for conversion potential"""
    high: float
    medium: float
    low: float


class InvestmentPipelineResponse(BaseModel):
    """Schema for investment pipeline response"""
    period: PeriodInfo
    total_opportunities: int
    pipeline: Dict[str, PipelineStage]
    conversion_potential: ConversionPotential


class AnalyticsQueryParams(BaseModel):
    """Schema for analytics query parameters"""
    start_date: datetime = Field(..., description="Start date for analysis")
    end_date: datetime = Field(..., description="End date for analysis")
    metric_type: Optional[str] = Field(default="all", description="Type of metrics to analyze")
    group_by: Optional[str] = Field(default="day", description="Grouping interval (day, week, month)")

    class Config:
        json_schema_extra = {
            "example": {
                "start_date": "2024-01-01T00:00:00Z",
                "end_date": "2024-12-31T23:59:59Z",
                "metric_type": "all",
                "group_by": "day"
            }
        }


class PartnerRankingParams(BaseModel):
    """Schema for partner ranking parameters"""
    limit: int = Field(default=10, ge=1, le=100, description="Number of partners to return")
    sort_by: str = Field(default="engagement", description="Metric to sort by (engagement, sentiment, growth)")

    class Config:
        json_schema_extra = {
            "example": {
                "limit": 10,
                "sort_by": "engagement"
            }
        }