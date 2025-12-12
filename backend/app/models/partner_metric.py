"""
Partner Metric model
"""

import uuid
from datetime import datetime
from sqlalchemy import String, Float, DateTime, ForeignKey, Date, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
import enum


class EngagementLevel(str, enum.Enum):
    """Engagement levels for partner metrics"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class PartnerMetric(Base):
    """Model for tracking partner metrics over time"""
    
    __tablename__ = "partner_metrics"
    
    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    partner_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("partners.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    date: Mapped[datetime] = mapped_column(
        Date,
        nullable=False,
        index=True
    )
    satisfaction_score: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )
    engagement_level: Mapped[EngagementLevel] = mapped_column(
        SQLEnum(EngagementLevel, name="engagement_level"),
        nullable=False
    )
    notes: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True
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
    
    # Relationship to partner
    partner: Mapped["Partner"] = relationship(
        "Partner",
        back_populates="metrics"
    )
    
    def __repr__(self) -> str:
        return f"<PartnerMetric(id={self.id}, partner_id={self.partner_id}, date={self.date})>"