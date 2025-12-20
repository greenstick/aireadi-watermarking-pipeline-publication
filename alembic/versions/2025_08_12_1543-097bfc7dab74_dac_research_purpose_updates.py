"""DAC research purpose updates

Revision ID: 097bfc7dab74
Revises: 03b4e4fb9711
Create Date: 2025-08-12 15:43:23.938995

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '097bfc7dab74'
down_revision: Union[str, None] = '03b4e4fb9711'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('download_agreement',
                sa.Column('study_background',
                        sa.String(),
                        nullable=True),
                schema='download')
    op.add_column('download_agreement',
                  sa.Column('study_design',
                            sa.String(),
                            nullable=True),
                  schema='download')
    op.add_column('download_agreement',
                  sa.Column('data_handling_plan',
                            sa.String(),
                            nullable=True),
                  schema='download')
    op.add_column('download_agreement',
                  sa.Column('ai_use',
                            sa.String(),
                            nullable=True),
                  schema='download')


def downgrade() -> None:
    op.drop_column('download_agreement', 'study_background', schema='download')
    op.drop_column('download_agreement', 'study_design', schema='download')
    op.drop_column('download_agreement', 'data_handling_plan', schema='download')
    op.drop_column('download_agreement', 'ai_use', schema='download')
