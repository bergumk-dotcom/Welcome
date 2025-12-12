"""
Database base configuration
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all database models"""
    pass


# Import all models here for Alembic to detect them
from app.models.user import User  # noqa: F401, E402
from app.models.role import Role  # noqa: F401, E402
from app.models.audit_log import AuditLog  # noqa: F401, E402
from app.models.monitored_keyword import MonitoredKeyword  # noqa: F401, E402
from app.models.partner import Partner  # noqa: F401, E402
from app.models.partner_metric import PartnerMetric  # noqa: F401, E402
from app.models.ai_investment import AIInvestment  # noqa: F401, E402
from app.models.risk import Risk  # noqa: F401, E402
from app.models.alert_rule import AlertRule  # noqa: F401, E402
from app.models.notification import Notification  # noqa: F401, E402
from app.models.user_preferences import UserPreferences  # noqa: F401, E402