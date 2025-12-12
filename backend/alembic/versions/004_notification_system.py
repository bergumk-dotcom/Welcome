"""notification system

Revision ID: 004
Revises: 003
Create Date: 2024-01-11 18:52:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import uuid

# revision identifiers, used by Alembic.
revision = '004'
down_revision = '003'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create notification_type enum
    notification_type_enum = postgresql.ENUM(
        'risk_alert',
        'partner_update',
        'investment_opportunity',
        'system_alert',
        name='notification_type',
        create_type=True
    )
    notification_type_enum.create(op.get_bind())
    
    # Create notification_severity enum
    notification_severity_enum = postgresql.ENUM(
        'info',
        'warning',
        'critical',
        name='notification_severity',
        create_type=True
    )
    notification_severity_enum.create(op.get_bind())
    
    # Create notifications table
    op.create_table(
        'notifications',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('type', notification_type_enum, nullable=False, index=True),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('body', sa.Text, nullable=False),
        sa.Column('severity', notification_severity_enum, nullable=False, server_default='info', index=True),
        sa.Column('read_at', sa.DateTime, nullable=True),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.text('now()'), index=True),
    )
    
    # Create user_preferences table
    op.create_table(
        'user_preferences',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True, index=True),
        sa.Column('email_notifications', sa.Boolean, nullable=False, server_default='true'),
        sa.Column('in_app_notifications', sa.Boolean, nullable=False, server_default='true'),
        sa.Column('notification_types', postgresql.JSONB, nullable=False, server_default='{"risk_alert": true, "partner_update": true, "investment_opportunity": true, "system_alert": true}'),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime, nullable=False, server_default=sa.text('now()')),
    )
    
    # Create indexes for better query performance
    op.create_index('ix_notifications_user_read', 'notifications', ['user_id', 'read_at'])
    op.create_index('ix_notifications_user_created', 'notifications', ['user_id', 'created_at'])
    
    # Create default preferences for existing users
    op.execute("""
        INSERT INTO user_preferences (id, user_id, email_notifications, in_app_notifications, notification_types)
        SELECT 
            gen_random_uuid(),
            id,
            true,
            true,
            '{"risk_alert": true, "partner_update": true, "investment_opportunity": true, "system_alert": true}'::jsonb
        FROM users
        WHERE NOT EXISTS (
            SELECT 1 FROM user_preferences WHERE user_preferences.user_id = users.id
        )
    """)


def downgrade() -> None:
    # Drop indexes
    op.drop_index('ix_notifications_user_created', 'notifications')
    op.drop_index('ix_notifications_user_read', 'notifications')
    
    # Drop tables
    op.drop_table('user_preferences')
    op.drop_table('notifications')
    
    # Drop enums
    op.execute('DROP TYPE notification_severity')
    op.execute('DROP TYPE notification_type')