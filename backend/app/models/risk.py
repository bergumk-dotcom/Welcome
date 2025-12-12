"""
Risk model
"""

import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Enum as SQLEnum, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base
import enum


class RiskSeverity(str, enum.Enum):
    """Severity levels for risks"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskStatus(str, enum.Enum):
    """Status of risk items"""
    OPEN = "open"
    INVESTIGATING = "investigating"
    MITIGATING = "mitigating"
    RESOLVED = "resolved"
    ACCEPTED = "accepted"


class Risk(Base):
    """Model for tracking risks and compliance issues"""
    
    __tablename__ = "risks"
    
    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    source_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True
    )
    severity: Mapped[RiskSeverity] = mapped_column(
        SQLEnum(RiskSeverity, name="risk_severity"),
        nullable=False,
        index=True
    )
    status: Mapped[RiskStatus] = mapped_column(
        SQLEnum(RiskStatus, name="risk_status"),
        nullable=False,
        default=RiskStatus.OPEN,
        index=True
    )
    description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    detected_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        index=True
    )
    category: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        index=True
    )
    mitigation_plan: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )
    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )
    assigned_to: Mapped[str | None] = mapped_column(
        String(255),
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
    
    def __repr__(self) -> str:
        return f"<Risk(id={self.id}, severity={self.severity}, status={self.status})>"