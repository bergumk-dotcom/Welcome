"""
Pydantic schemas for request/response validation
"""

from app.schemas.user import UserCreate, UserLogin, UserResponse, UserInDB
from app.schemas.token import Token, TokenData
from app.schemas.monitored_keyword import (
    MonitoredKeywordCreate,
    MonitoredKeywordUpdate,
    MonitoredKeywordResponse,
)
from app.schemas.partner import PartnerCreate, PartnerUpdate, PartnerResponse
from app.schemas.partner_metric import (
    PartnerMetricCreate,
    PartnerMetricUpdate,
    PartnerMetricResponse,
)
from app.schemas.ai_investment import (
    AIInvestmentCreate,
    AIInvestmentUpdate,
    AIInvestmentResponse,
)
from app.schemas.risk import RiskCreate, RiskUpdate, RiskResponse
from app.schemas.alert_rule import AlertRuleCreate, AlertRuleUpdate, AlertRuleResponse
from app.schemas.common import (
    PaginationParams,
    PaginatedResponse,
    MessageResponse,
    SearchResult,
    SearchResponse,
    SentimentTrend,
    DashboardSummary,
    RiskStats,
    CollectionStatus,
    CollectionHistory,
)

__all__ = [
    # User schemas
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "UserInDB",
    # Token schemas
    "Token",
    "TokenData",
    # Monitored keyword schemas
    "MonitoredKeywordCreate",
    "MonitoredKeywordUpdate",
    "MonitoredKeywordResponse",
    # Partner schemas
    "PartnerCreate",
    "PartnerUpdate",
    "PartnerResponse",
    # Partner metric schemas
    "PartnerMetricCreate",
    "PartnerMetricUpdate",
    "PartnerMetricResponse",
    # AI investment schemas
    "AIInvestmentCreate",
    "AIInvestmentUpdate",
    "AIInvestmentResponse",
    # Risk schemas
    "RiskCreate",
    "RiskUpdate",
    "RiskResponse",
    # Alert rule schemas
    "AlertRuleCreate",
    "AlertRuleUpdate",
    "AlertRuleResponse",
    # Common schemas
    "PaginationParams",
    "PaginatedResponse",
    "MessageResponse",
    "SearchResult",
    "SearchResponse",
    "SentimentTrend",
    "DashboardSummary",
    "RiskStats",
    "CollectionStatus",
    "CollectionHistory",
]