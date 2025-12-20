"""License version and data use

Revision ID: b19f2e44f432
Revises: 097bfc7dab74
Create Date: 2025-11-03 15:22:19.984663

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = 'b19f2e44f432'
down_revision: Union[str, None] = '097bfc7dab74'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    sa.Enum('INDIVIDUAL',
            'GROUP',
            name='license_type',
            schema='download').create(op.get_bind())

    op.add_column('download_agreement', sa.Column('authorized_group', sa.VARCHAR(), nullable=True), schema='download')
    op.add_column('download_agreement', sa.Column('license_version', sa.VARCHAR(), nullable=True), schema='download')
    op.add_column('download_agreement',
                    sa.Column('license_type',
                        postgresql.ENUM('INDIVIDUAL',
                                        'GROUP',
                                        name='license_type',
                                        schema='download',
                                        create_type=False),
                            nullable=True), 
                    schema='download')
    
    # Set default license version and use for existing records
    op.execute("""
        UPDATE download.download_agreement
        SET license_version = 'AI-READI custom license v1.0',
            license_type = 'INDIVIDUAL'
        WHERE license_version IS NULL;
    """)

    op.alter_column('download_agreement', 'license_version', nullable=False, schema='download')
    op.alter_column('download_agreement', 'license_type', nullable=False, schema='download')

def downgrade() -> None:
    op.drop_column('download_agreement', 'license_version', schema='download')
    op.drop_column('download_agreement', 'license_type', schema='download')
    op.drop_column('download_agreement', 'authorized_group', schema='download')
    
    sa.Enum('license_type', name='license_type', schema='download').drop(op.get_bind())