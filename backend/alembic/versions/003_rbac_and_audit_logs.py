"""Add RBAC and audit logs

Revision ID: 003_rbac_and_audit_logs
Revises: 002_phase_two_core_models
Create Date: 2025-12-11 15:36:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import uuid

# revision identifiers, used by Alembic.
revision = '003_rbac_and_audit_logs'
down_revision = '002_phase_two_core_models'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create roles table
    op.create_table(
        'roles',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column('name', sa.String(50), nullable=False, unique=True, index=True),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('scopes', postgresql.JSON, nullable=False, server_default='[]'),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime, nullable=False, server_default=sa.text('now()'), onupdate=sa.text('now()'))
    )
    
    # Create audit_logs table
    op.create_table(
        'audit_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=True, index=True),
        sa.Column('action', sa.String(100), nullable=False, index=True),
        sa.Column('resource_type', sa.String(50), nullable=False, index=True),
        sa.Column('resource_id', sa.String(255), nullable=True, index=True),
        sa.Column('ip_address', sa.String(45), nullable=True),
        sa.Column('user_agent', sa.Text, nullable=True),
        sa.Column('request_data', postgresql.JSON, nullable=True),
        sa.Column('response_data', postgresql.JSON, nullable=True),
        sa.Column('status_code', sa.Integer, nullable=True),
        sa.Column('error_message', sa.Text, nullable=True),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.text('now()'), index=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL')
    )
    
    # Add role_id column to users table
    op.add_column('users', sa.Column('role_id', postgresql.UUID(as_uuid=True), nullable=True, index=True))
    op.create_foreign_key('fk_users_role_id', 'users', 'roles', ['role_id'], ['id'], ondelete='SET NULL')
    
    # Seed default roles
    from app.core.permissions import RoleType, get_scopes_for_role
    
    # Get connection
    conn = op.get_bind()
    
    # Insert admin role
    admin_id = uuid.uuid4()
    conn.execute(
        sa.text("""
            INSERT INTO roles (id, name, description, scopes, created_at, updated_at)
            VALUES (:id, :name, :description, :scopes, now(), now())
        """),
        {
            'id': str(admin_id),
            'name': RoleType.ADMIN.value,
            'description': 'Full system access with all permissions',
            'scopes': sa.text(f"'{str(get_scopes_for_role(RoleType.ADMIN))}'::json")
        }
    )
    
    # Insert analyst role
    analyst_id = uuid.uuid4()
    conn.execute(
        sa.text("""
            INSERT INTO roles (id, name, description, scopes, created_at, updated_at)
            VALUES (:id, :name, :description, :scopes, now(), now())
        """),
        {
            'id': str(analyst_id),
            'name': RoleType.ANALYST.value,
            'description': 'Can read all data and write to most resources',
            'scopes': sa.text(f"'{str(get_scopes_for_role(RoleType.ANALYST))}'::json")
        }
    )
    
    # Insert viewer role
    viewer_id = uuid.uuid4()
    conn.execute(
        sa.text("""
            INSERT INTO roles (id, name, description, scopes, created_at, updated_at)
            VALUES (:id, :name, :description, :scopes, now(), now())
        """),
        {
            'id': str(viewer_id),
            'name': RoleType.VIEWER.value,
            'description': 'Read-only access to all resources',
            'scopes': sa.text(f"'{str(get_scopes_for_role(RoleType.VIEWER))}'::json")
        }
    )
    
    # Update existing users to have viewer role by default
    conn.execute(
        sa.text("""
            UPDATE users 
            SET role_id = :viewer_id, role = :role_name
            WHERE role_id IS NULL
        """),
        {'viewer_id': str(viewer_id), 'role_name': RoleType.VIEWER.value}
    )


def downgrade() -> None:
    # Remove foreign key and role_id column from users
    op.drop_constraint('fk_users_role_id', 'users', type_='foreignkey')
    op.drop_column('users', 'role_id')
    
    # Drop audit_logs table
    op.drop_table('audit_logs')
    
    # Drop roles table
    op.drop_table('roles')