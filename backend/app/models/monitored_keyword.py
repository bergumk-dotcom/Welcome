"""
Monitored Keyword model
"""

import uuid
from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base
import enum


class KeywordCategory(str, enum.Enum):
    """Categories for monitored keywords"""
    TECHNOLOGY = "technology"
    MARKET = "market"
    COMPETITOR = "competitor"
    REGULATION = "regulation"
    SENTIMENT = "sentiment"
    OTHER = "other"


class MonitoredKeyword(Base):
    """Model for keywords to track across various sources"""
    
    __tablename__ = "monitored_keywords"
    
    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    term: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True
    )
    category: Mapped[KeywordCategory] = mapped_column(
        SQLEnum(KeywordCategory, name="keyword_category"),
        nullable=False,
        index=True
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        index=True
    )
    description: Mapped[str | None] = mapped_column(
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
        return f"<MonitoredKeyword(id={self.id}, term={self.term}, category={self.category})>"