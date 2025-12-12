"""
Common schemas for pagination and responses
"""

from typing import Generic, TypeVar, List, Optional
from pydantic import BaseModel, Field

T = TypeVar('T')


class PaginationParams(BaseModel):
    """Pagination query parameters"""
    skip: int = Field(default=0, ge=0, description="Number of records to skip")
    limit: int = Field(default=100, ge=1, le=1000, description="Maximum number of records to return")


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response"""
    items: List[T]
    total: int
    skip: int
    limit: int
    
    model_config = {
        "from_attributes": True
    }


class MessageResponse(BaseModel):
    """Simple message response"""
    message: str


class SearchResult(BaseModel):
    """Elasticsearch search result item"""
    id: str
    score: float
    source: dict
    
    model_config = {
        "from_attributes": True
    }


class SearchResponse(BaseModel):
    """Elasticsearch search response with pagination"""
    results: List[SearchResult]
    total: int
    took: int  # Time in milliseconds
    max_score: Optional[float] = None
    
    model_config = {
        "from_attributes": True
    }


class SentimentTrend(BaseModel):
    """Sentiment trend data point"""
    date: str
    positive: int = 0
    negative: int = 0
    neutral: int = 0
    total: int = 0
    avg_score: float = 0.0


class DashboardSummary(BaseModel):
    """Dashboard summary statistics"""
    total_mentions: int = 0
    total_articles: int = 0
    sentiment_breakdown: dict = Field(default_factory=dict)
    top_keywords: List[dict] = Field(default_factory=list)
    recent_risks: int = 0
    active_partners: int = 0
    total_investments: int = 0


class RiskStats(BaseModel):
    """Risk statistics"""
    total: int = 0
    by_severity: dict = Field(default_factory=dict)
    by_status: dict = Field(default_factory=dict)
    by_category: dict = Field(default_factory=dict)
    open_critical: int = 0
    open_high: int = 0


class CollectionStatus(BaseModel):
    """Data collection status"""
    is_running: bool
    last_run: Optional[str] = None
    next_run: Optional[str] = None
    status: str
    message: Optional[str] = None


class CollectionHistory(BaseModel):
    """Data collection history entry"""
    timestamp: str
    status: str
    items_collected: int
    duration_seconds: float
    errors: Optional[List[str]] = None