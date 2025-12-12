"""Phase Two core models

Revision ID: 002
Revises: 001
Create Date: 2025-12-10 22:20:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '002'
down_revision: Union[str, None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create enum types
    op.execute("CREATE TYPE keyword_category AS ENUM ('technology', 'market', 'competitor', 'regulation', 'sentiment', 'other')")
    op.execute("CREATE TYPE engagement_level AS ENUM ('low', 'medium', 'high', 'critical')")
    op.execute("CREATE TYPE investment_type AS ENUM ('equity', 'debt', 'grant', 'partnership', 'acquisition', 'other')")
    op.execute("CREATE TYPE risk_severity AS ENUM ('low', 'medium', 'high', 'critical')")
    op.execute("CREATE TYPE risk_status AS ENUM ('open', 'investigating', 'mitigating', 'resolved', 'accepted')")
    op.execute("CREATE TYPE metric_type AS ENUM ('partner_alignment', 'risk_severity', 'investment_opportunity', 'keyword_sentiment', 'engagement_level', 'other')")
    
    # Create monitored_keywords table
    op.create_table(
        'monitored_keywords',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('term', sa.String(length=255), nullable=False),
        sa.Column('category', postgresql.ENUM('technology', 'market', 'competitor', 'regulation', 'sentiment', 'other', name='keyword_category'), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('description', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_monitored_keywords_id'), 'monitored_keywords', ['id'], unique=False)
    op.create_index(op.f('ix_monitored_keywords_term'), 'monitored_keywords', ['term'], unique=False)
    op.create_index(op.f('ix_monitored_keywords_category'), 'monitored_keywords', ['category'], unique=False)
    op.create_index(op.f('ix_monitored_keywords_is_active'), 'monitored_keywords', ['is_active'], unique=False)
    
    # Create partners table
    op.create_table(
        'partners',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('alignment_score', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('last_audit', sa.DateTime(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('contact_email', sa.String(length=255), nullable=True),
        sa.Column('contact_name', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_partners_id'), 'partners', ['id'], unique=False)
    op.create_index(op.f('ix_partners_name'), 'partners', ['name'], unique=True)
    op.create_index(op.f('ix_partners_alignment_score'), 'partners', ['alignment_score'], unique=False)
    
    # Create partner_metrics table
    op.create_table(
        'partner_metrics',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('partner_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('satisfaction_score', sa.Float(), nullable=False),
        sa.Column('engagement_level', postgresql.ENUM('low', 'medium', 'high', 'critical', name='engagement_level'), nullable=False),
        sa.Column('notes', sa.String(length=1000), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['partner_id'], ['partners.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_partner_metrics_id'), 'partner_metrics', ['id'], unique=False)
    op.create_index(op.f('ix_partner_metrics_partner_id'), 'partner_metrics', ['partner_id'], unique=False)
    op.create_index(op.f('ix_partner_metrics_date'), 'partner_metrics', ['date'], unique=False)
    
    # Create ai_investments table
    op.create_table(
        'ai_investments',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('company_name', sa.String(length=255), nullable=False),
        sa.Column('investment_type', postgresql.ENUM('equity', 'debt', 'grant', 'partnership', 'acquisition', 'other', name='investment_type'), nullable=False),
        sa.Column('amount', sa.Float(), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('opportunity_score', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('sector', sa.String(length=100), nullable=True),
        sa.Column('stage', sa.String(length=50), nullable=True),
        sa.Column('source_url', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_ai_investments_id'), 'ai_investments', ['id'], unique=False)
    op.create_index(op.f('ix_ai_investments_company_name'), 'ai_investments', ['company_name'], unique=False)
    op.create_index(op.f('ix_ai_investments_investment_type'), 'ai_investments', ['investment_type'], unique=False)
    op.create_index(op.f('ix_ai_investments_date'), 'ai_investments', ['date'], unique=False)
    op.create_index(op.f('ix_ai_investments_opportunity_score'), 'ai_investments', ['opportunity_score'], unique=False)
    op.create_index(op.f('ix_ai_investments_sector'), 'ai_investments', ['sector'], unique=False)
    
    # Create risks table
    op.create_table(
        'risks',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('source_id', sa.String(length=255), nullable=False),
        sa.Column('severity', postgresql.ENUM('low', 'medium', 'high', 'critical', name='risk_severity'), nullable=False),
        sa.Column('status', postgresql.ENUM('open', 'investigating', 'mitigating', 'resolved', 'accepted', name='risk_status'), nullable=False, server_default='open'),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('detected_at', sa.DateTime(), nullable=False),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('mitigation_plan', sa.Text(), nullable=True),
        sa.Column('resolved_at', sa.DateTime(), nullable=True),
        sa.Column('assigned_to', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_risks_id'), 'risks', ['id'], unique=False)
    op.create_index(op.f('ix_risks_source_id'), 'risks', ['source_id'], unique=False)
    op.create_index(op.f('ix_risks_severity'), 'risks', ['severity'], unique=False)
    op.create_index(op.f('ix_risks_status'), 'risks', ['status'], unique=False)
    op.create_index(op.f('ix_risks_detected_at'), 'risks', ['detected_at'], unique=False)
    op.create_index(op.f('ix_risks_category'), 'risks', ['category'], unique=False)
    
    # Create alert_rules table
    op.create_table(
        'alert_rules',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('metric_type', postgresql.ENUM('partner_alignment', 'risk_severity', 'investment_opportunity', 'keyword_sentiment', 'engagement_level', 'other', name='metric_type'), nullable=False),
        sa.Column('threshold', sa.Float(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('notification_channels', sa.String(length=500), nullable=True),
        sa.Column('condition', sa.String(length=50), nullable=False, server_default='greater_than'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_alert_rules_id'), 'alert_rules', ['id'], unique=False)
    op.create_index(op.f('ix_alert_rules_name'), 'alert_rules', ['name'], unique=True)
    op.create_index(op.f('ix_alert_rules_metric_type'), 'alert_rules', ['metric_type'], unique=False)
    op.create_index(op.f('ix_alert_rules_is_active'), 'alert_rules', ['is_active'], unique=False)


def downgrade() -> None:
    # Drop tables
    op.drop_index(op.f('ix_alert_rules_is_active'), table_name='alert_rules')
    op.drop_index(op.f('ix_alert_rules_metric_type'), table_name='alert_rules')
    op.drop_index(op.f('ix_alert_rules_name'), table_name='alert_rules')
    op.drop_index(op.f('ix_alert_rules_id'), table_name='alert_rules')
    op.drop_table('alert_rules')
    
    op.drop_index(op.f('ix_risks_category'), table_name='risks')
    op.drop_index(op.f('ix_risks_detected_at'), table_name='risks')
    op.drop_index(op.f('ix_risks_status'), table_name='risks')
    op.drop_index(op.f('ix_risks_severity'), table_name='risks')
    op.drop_index(op.f('ix_risks_source_id'), table_name='risks')
    op.drop_index(op.f('ix_risks_id'), table_name='risks')
    op.drop_table('risks')
    
    op.drop_index(op.f('ix_ai_investments_sector'), table_name='ai_investments')
    op.drop_index(op.f('ix_ai_investments_opportunity_score'), table_name='ai_investments')
    op.drop_index(op.f('ix_ai_investments_date'), table_name='ai_investments')
    op.drop_index(op.f('ix_ai_investments_investment_type'), table_name='ai_investments')
    op.drop_index(op.f('ix_ai_investments_company_name'), table_name='ai_investments')
    op.drop_index(op.f('ix_ai_investments_id'), table_name='ai_investments')
    op.drop_table('ai_investments')
    
    op.drop_index(op.f('ix_partner_metrics_date'), table_name='partner_metrics')
    op.drop_index(op.f('ix_partner_metrics_partner_id'), table_name='partner_metrics')
    op.drop_index(op.f('ix_partner_metrics_id'), table_name='partner_metrics')
    op.drop_table('partner_metrics')
    
    op.drop_index(op.f('ix_partners_alignment_score'), table_name='partners')
    op.drop_index(op.f('ix_partners_name'), table_name='partners')
    op.drop_index(op.f('ix_partners_id'), table_name='partners')
    op.drop_table('partners')
    
    op.drop_index(op.f('ix_monitored_keywords_is_active'), table_name='monitored_keywords')
    op.drop_index(op.f('ix_monitored_keywords_category'), table_name='monitored_keywords')
    op.drop_index(op.f('ix_monitored_keywords_term'), table_name='monitored_keywords')
    op.drop_index(op.f('ix_monitored_keywords_id'), table_name='monitored_keywords')
    op.drop_table('monitored_keywords')
    
    # Drop enum types
    op.execute("DROP TYPE metric_type")
    op.execute("DROP TYPE risk_status")
    op.execute("DROP TYPE risk_severity")
    op.execute("DROP TYPE investment_type")
    op.execute("DROP TYPE engagement_level")
    op.execute("DROP TYPE keyword_category")