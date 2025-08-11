"""Add user_id to reports table

Revision ID: 003
Revises: 002
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '003'
down_revision = '002'
branch_labels = None
depends_on = None


def upgrade():
    """
    Add user_id to reports table and remove unique constraint on stock_symbol + date
    """
    # Add user_id column (nullable initially for existing data)
    op.add_column('reports', 
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=True)
    )
    
    # Add foreign key constraint to users table
    op.create_foreign_key(
        'fk_reports_user_id', 
        'reports', 
        'users', 
        ['user_id'], 
        ['id']
    )
    
    # Add provider_used column if it doesn't exist
    op.add_column('reports',
        sa.Column('provider_used', sa.String(50), nullable=True)
    )
    
    # Drop the old unique constraint on stock_symbol + date
    op.drop_constraint('uq_stock_date', 'reports', type_='unique')
    
    # Create new indexes for user-owned reports
    op.create_index('idx_user_reports', 'reports', ['user_id', 'date', 'stock_symbol'])
    
    # Note: In production, you'd need to:
    # 1. Migrate existing reports to assign them to users
    # 2. Then make user_id NOT NULL
    # For now, we'll leave it nullable for backward compatibility
    
    print("Migration complete. Note: Existing reports need user_id assignment before making it NOT NULL")


def downgrade():
    """
    Remove user_id from reports and restore unique constraint
    """
    # Drop the new indexes
    op.drop_index('idx_user_reports', 'reports')
    
    # Drop foreign key constraint
    op.drop_constraint('fk_reports_user_id', 'reports', type_='foreignkey')
    
    # Drop the columns
    op.drop_column('reports', 'user_id')
    op.drop_column('reports', 'provider_used')
    
    # Restore the unique constraint on stock_symbol + date
    op.create_unique_constraint('uq_stock_date', 'reports', ['stock_symbol', 'date'])