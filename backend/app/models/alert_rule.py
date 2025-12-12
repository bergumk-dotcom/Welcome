"""
Alert Rule model
"""

import uuid
from datetime import datetime
from sqlalchemy import String, Float, Boolean, DateTime, Enum as SQLEnum, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base
import enum


class MetricType(str, enum.Enum):
    """Types of metrics that can trigger alerts"""
    PARTNER_ALIGNMENT = "partner_alignment"
    RISK_SEVERITY = "risk_severity"
    INVESTMENT_OPPORTUNITY = "investment_opportunity"
    KEYWORD_SENTIMENT = "keyword_sentiment"
    ENGAGEMENT_LEVEL = "engagement_level"
    OTHER = "other"


class AlertRule(Base):
    """Model for configuring alert rules and thresholds"""
    
    __tablename__ = "alert_rules"
    
    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True
    )
    metric_type: Mapped[MetricType] = mapped_column(
        SQLEnum(MetricType, name="metric_type"),
        nullable=False,
        index=True
    )
    threshold: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        index=True
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )
    notification_channels: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )
    condition: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="greater_than"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    def __repr__(self) -> str:
        return f"<AlertRule(id={self.id}, name={self.name}, metric_type={self.metric_type})>"