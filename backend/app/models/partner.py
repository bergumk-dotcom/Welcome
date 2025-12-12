"""
Partner model
"""

import uuid
from datetime import datetime
from sqlalchemy import String, Float, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base


class Partner(Base):
    """Model for business partners and their alignment tracking"""
    
    __tablename__ = "partners"
    
    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
        index=True
    )
    alignment_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.0,
        index=True
    )
    last_audit: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )
    contact_email: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    contact_name: Mapped[str | None] = mapped_column(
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
    
    # Relationship to metrics
    metrics: Mapped[list["PartnerMetric"]] = relationship(
        "PartnerMetric",
        back_populates="partner",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Partner(id={self.id}, name={self.name}, alignment_score={self.alignment_score})>"