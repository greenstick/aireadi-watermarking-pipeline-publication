"""dac workflow changes

Revision ID: e416f3808fc7
Revises: ac90106ea329
Create Date: 2024-10-15 18:15:27.414594

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'e416f3808fc7'
down_revision: Union[str, None] = 'ac90106ea329'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('download_agreement',
                  sa.Column('is_diabetes_research',
                            sa.Boolean(),
                            nullable=True),
                  schema='download')
    op.add_column('download_agreement',
                  sa.Column('research_project_title',
                            sa.String(),
                            nullable=True),
                  schema='download')
    op.add_column('download_agreement',
                  sa.Column('study_overview', sa.String(), nullable=True),
                  schema='download')
    op.add_column('download_agreement',
                  sa.Column('signing_official_first_name',
                            sa.String(),
                            nullable=True),
                  schema='download')
    op.add_column('download_agreement',
                  sa.Column('signing_official_last_name',
                            sa.String(),
                            nullable=True),
                  schema='download')
    op.add_column('download_agreement',
                  sa.Column('signing_official_email',
                            sa.String(),
                            nullable=True),
                  schema='download')
    op.add_column('download_agreement',
                  sa.Column('signing_official_phone_number',
                            sa.String(),
                            nullable=True),
                  schema='download')
    op.add_column('download_agreement',
                  sa.Column('signing_official_address',
                            sa.String(),
                            nullable=True),
                  schema='download')
    op.add_column('download_agreement',
                  sa.Column('signing_official_title',
                            sa.String(),
                            nullable=True),
                  schema='download')
    op.add_column('download_agreement',
                  sa.Column('signing_official_institution',
                            sa.String(),
                            nullable=True),
                  schema='download')
    op.add_column('download_agreement',
                  sa.Column('collaborator_data_access',
                            sa.Boolean(),
                            nullable=True),
                  schema='download')
    op.execute(
        '''UPDATE download.download_agreement SET is_diabetes_research = TRUE;'''
    )
    op.alter_column('download_agreement',
                    'is_diabetes_research',
                    nullable=False,
                    schema='download')


def downgrade() -> None:
    op.drop_column('download_agreement',
                   'collaborator_data_access',
                   schema='download')
    op.drop_column('download_agreement',
                   'signing_official_institution',
                   schema='download')
    op.drop_column('download_agreement',
                   'signing_official_title',
                   schema='download')
    op.drop_column('download_agreement',
                   'signing_official_address',
                   schema='download')
    op.drop_column('download_agreement',
                   'signing_official_phone_number',
                   schema='download')
    op.drop_column('download_agreement',
                   'signing_official_email',
                   schema='download')
    op.drop_column('download_agreement',
                   'signing_official_last_name',
                   schema='download')
    op.drop_column('download_agreement',
                   'signing_official_first_name',
                   schema='download')
    op.drop_column('download_agreement', 'study_overview', schema='download')
    op.drop_column('download_agreement',
                   'research_project_title',
                   schema='download')
    op.drop_column('download_agreement',
                   'is_diabetes_research',
                   schema='download')
