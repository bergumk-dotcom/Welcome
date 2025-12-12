"""add performance indexes

Revision ID: 005
Revises: 004
Create Date: 2024-01-15 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '005'
down_revision = '004'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add performance indexes for production optimization."""
    
    # Users table indexes
    op.create_index(
        'idx_users_email_active',
        'users',
        ['email', 'is_active'],
        unique=False
    )
    op.create_index(
        'idx_users_created_at',
        'users',
        ['created_at'],
        unique=False
    )
    
    # Partners table indexes
    op.create_index(
        'idx_partners_user_id',
        'partners',
        ['user_id'],
        unique=False
    )
    op.create_index(
        'idx_partners_status',
        'partners',
        ['status'],
        unique=False
    )
    op.create_index(
        'idx_partners_created_at',
        'partners',
        ['created_at'],
        unique=False
    )
    
    # Partner metrics indexes
    op.create_index(
        'idx_partner_metrics_partner_id',
        'partner_metrics',
        ['partner_id'],
        unique=False
    )
    op.create_index(
        'idx_partner_metrics_date',
        'partner_metrics',
        ['date'],
        unique=False
    )
    op.create_index(
        'idx_partner_metrics_partner_date',
        'partner_metrics',
        ['partner_id', 'date'],
        unique=False
    )
    
    # AI investments indexes
    op.create_index(
        'idx_ai_investments_user_id',
        'ai_investments',
        ['user_id'],
        unique=False
    )
    op.create_index(
        'idx_ai_investments_status',
        'ai_investments',
        ['status'],
        unique=False
    )
    op.create_index(
        'idx_ai_investments_confidence',
        'ai_investments',
        ['confidence_score'],
        unique=False
    )
    op.create_index(
        'idx_ai_investments_created_at',
        'ai_investments',
        ['created_at'],
        unique=False
    )
    
    # Risks table indexes
    op.create_index(
        'idx_risks_user_id',
        'risks',
        ['user_id'],
        unique=False
    )
    op.create_index(
        'idx_risks_severity',
        'risks',
        ['severity'],
        unique=False
    )
    op.create_index(
        'idx_risks_status',
        'risks',
        ['status'],
        unique=False
    )
    op.create_index(
        'idx_risks_created_at',
        'risks',
        ['created_at'],
        unique=False
    )
    
    # Reports table indexes
    op.create_index(
        'idx_reports_user_id',
        'reports',
        ['user_id'],
        unique=False
    )
    op.create_index(
        'idx_reports_type',
        'reports',
        ['report_type'],
        unique=False
    )
    op.create_index(
        'idx_reports_created_at',
        'reports',
        ['created_at'],
        unique=False
    )
    
    # Notifications table indexes
    op.create_index(
        'idx_notifications_user_id',
        'notifications',
        ['user_id'],
        unique=False
    )
    op.create_index(
        'idx_notifications_read',
        'notifications',
        ['is_read'],
        unique=False
    )
    op.create_index(
        'idx_notifications_user_read',
        'notifications',
        ['user_id', 'is_read'],
        unique=False
    )
    op.create_index(
        'idx_notifications_created_at',
        'notifications',
        ['created_at'],
        unique=False
    )
    
    # Alert rules indexes
    op.create_index(
        'idx_alert_rules_user_id',
        'alert_rules',
        ['user_id'],
        unique=False
    )
    op.create_index(
        'idx_alert_rules_active',
        'alert_rules',
        ['is_active'],
        unique=False
    )
    op.create_index(
        'idx_alert_rules_type',
        'alert_rules',
        ['rule_type'],
        unique=False
    )
    
    # Monitored keywords indexes
    op.create_index(
        'idx_monitored_keywords_user_id',
        'monitored_keywords',
        ['user_id'],
        unique=False
    )
    op.create_index(
        'idx_monitored_keywords_active',
        'monitored_keywords',
        ['is_active'],
        unique=False
    )
    op.create_index(
        'idx_monitored_keywords_keyword',
        'monitored_keywords',
        ['keyword'],
        unique=False
    )
    
    # Audit logs indexes
    op.create_index(
        'idx_audit_logs_user_id',
        'audit_logs',
        ['user_id'],
        unique=False
    )
    op.create_index(
        'idx_audit_logs_action',
        'audit_logs',
        ['action'],
        unique=False
    )
    op.create_index(
        'idx_audit_logs_resource',
        'audit_logs',
        ['resource_type', 'resource_id'],
        unique=False
    )
    op.create_index(
        'idx_audit_logs_timestamp',
        'audit_logs',
        ['timestamp'],
        unique=False
    )
    op.create_index(
        'idx_audit_logs_ip',
        'audit_logs',
        ['ip_address'],
        unique=False
    )
    
    # Roles table indexes
    op.create_index(
        'idx_roles_name',
        'roles',
        ['name'],
        unique=True
    )
    
    # User preferences indexes
    op.create_index(
        'idx_user_preferences_user_id',
        'user_preferences',
        ['user_id'],
        unique=True
    )
    
    # Composite indexes for common queries
    op.create_index(
        'idx_partners_user_status',
        'partners',
        ['user_id', 'status'],
        unique=False
    )
    op.create_index(
        'idx_ai_investments_user_status',
        'ai_investments',
        ['user_id', 'status'],
        unique=False
    )
    op.create_index(
        'idx_risks_user_severity',
        'risks',
        ['user_id', 'severity'],
        unique=False
    )
    op.create_index(
        'idx_notifications_user_created',
        'notifications',
        ['user_id', 'created_at'],
        unique=False
    )


def downgrade() -> None:
    """Remove performance indexes."""
    
    # Drop composite indexes
    op.drop_index('idx_notifications_user_created', table_name='notifications')
    op.drop_index('idx_risks_user_severity', table_name='risks')
    op.drop_index('idx_ai_investments_user_status', table_name='ai_investments')
    op.drop_index('idx_partners_user_status', table_name='partners')
    
    # Drop user preferences indexes
    op.drop_index('idx_user_preferences_user_id', table_name='user_preferences')
    
    # Drop roles indexes
    op.drop_index('idx_roles_name', table_name='roles')
    
    # Drop audit logs indexes
    op.drop_index('idx_audit_logs_ip', table_name='audit_logs')
    op.drop_index('idx_audit_logs_timestamp', table_name='audit_logs')
    op.drop_index('idx_audit_logs_resource', table_name='audit_logs')
    op.drop_index('idx_audit_logs_action', table_name='audit_logs')
    op.drop_index('idx_audit_logs_user_id', table_name='audit_logs')
    
    # Drop monitored keywords indexes
    op.drop_index('idx_monitored_keywords_keyword', table_name='monitored_keywords')
    op.drop_index('idx_monitored_keywords_active', table_name='monitored_keywords')
    op.drop_index('idx_monitored_keywords_user_id', table_name='monitored_keywords')
    
    # Drop alert rules indexes
    op.drop_index('idx_alert_rules_type', table_name='alert_rules')
    op.drop_index('idx_alert_rules_active', table_name='alert_rules')
    op.drop_index('idx_alert_rules_user_id', table_name='alert_rules')
    
    # Drop notifications indexes
    op.drop_index('idx_notifications_created_at', table_name='notifications')
    op.drop_index('idx_notifications_user_read', table_name='notifications')
    op.drop_index('idx_notifications_read', table_name='notifications')
    op.drop_index('idx_notifications_user_id', table_name='notifications')
    
    # Drop reports indexes
    op.drop_index('idx_reports_created_at', table_name='reports')
    op.drop_index('idx_reports_type', table_name='reports')
    op.drop_index('idx_reports_user_id', table_name='reports')
    
    # Drop risks indexes
    op.drop_index('idx_risks_created_at', table_name='risks')
    op.drop_index('idx_risks_status', table_name='risks')
    op.drop_index('idx_risks_severity', table_name='risks')
    op.drop_index('idx_risks_user_id', table_name='risks')
    
    # Drop AI investments indexes
    op.drop_index('idx_ai_investments_created_at', table_name='ai_investments')
    op.drop_index('idx_ai_investments_confidence', table_name='ai_investments')
    op.drop_index('idx_ai_investments_status', table_name='ai_investments')
    op.drop_index('idx_ai_investments_user_id', table_name='ai_investments')
    
    # Drop partner metrics indexes
    op.drop_index('idx_partner_metrics_partner_date', table_name='partner_metrics')
    op.drop_index('idx_partner_metrics_date', table_name='partner_metrics')
    op.drop_index('idx_partner_metrics_partner_id', table_name='partner_metrics')
    
    # Drop partners indexes
    op.drop_index('idx_partners_created_at', table_name='partners')
    op.drop_index('idx_partners_status', table_name='partners')
    op.drop_index('idx_partners_user_id', table_name='partners')
    
    # Drop users indexes
    op.drop_index('idx_users_created_at', table_name='users')
    op.drop_index('idx_users_email_active', table_name='users')