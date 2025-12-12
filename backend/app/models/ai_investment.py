"""
AI Investment model
"""

import uuid
from datetime import datetime
from sqlalchemy import String, Float, DateTime, Date, Enum as SQLEnum, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base
import enum


class InvestmentType(str, enum.Enum):
    """Types of AI investment opportunities"""
    EQUITY = "equity"
    DEBT = "debt"
    GRANT = "grant"
    PARTNERSHIP = "partnership"
    ACQUISITION = "acquisition"
    OTHER = "other"


class AIInvestment(Base):
    """Model for tracking AI investment opportunities"""
    
    __tablename__ = "ai_investments"
    
    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    company_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True
    )
    investment_type: Mapped[InvestmentType] = mapped_column(
        SQLEnum(InvestmentType, name="investment_type"),
        nullable=False,
        index=True
    )
    amount: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )
    date: Mapped[datetime] = mapped_column(
        Date,
        nullable=False,
        index=True
    )
    opportunity_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
        index=True
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )
    sector: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        index=True
    )
    stage: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )
    source_url: Mapped[str | None] = mapped_column(
        String(500),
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
        return f"<AIInvestment(id={self.id}, company_name={self.company_name}, amount={self.amount})>"