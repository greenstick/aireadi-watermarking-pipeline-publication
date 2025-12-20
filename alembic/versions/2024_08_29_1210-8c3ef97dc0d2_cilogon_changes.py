"""cilogon changes

Revision ID: 8c3ef97dc0d2
Revises: 2e0a00e09d85
Create Date: 2024-08-29 12:10:50.622983

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '8c3ef97dc0d2'
down_revision: Union[str, None] = '2e0a00e09d85'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('download_user_details',
                  sa.Column('issuer', sa.String(), nullable=True),
                  schema='download')
    op.add_column('download_user_details',
                  sa.Column('subject', sa.String(), nullable=True),
                  schema='download')
    op.add_column('download_user_details',
                  sa.Column('idp', sa.String(), nullable=True),
                  schema='download')
    op.drop_constraint('download_user_details_email_key',
                       'download_user_details',
                       schema='download',
                       type_='unique')
    # backfill new fields for existing basic auth accounts
    op.execute(
        '''UPDATE download.download_user_details SET subject = id, issuer = 'https://aireadi.b2clogin.com/49241b9b-166c-46ee-afa7-45e02ef7ee61/v2.0/';'''
    )
    op.alter_column('download_user_details',
                    'issuer',
                    nullable=False,
                    schema="download")
    op.alter_column('download_user_details',
                    'subject',
                    nullable=False,
                    schema="download")
    op.create_unique_constraint('oidc_user_id',
                                'download_user_details', ['issuer', 'subject'],
                                schema='download')


def downgrade() -> None:
    op.drop_constraint('oidc_user_id',
                       'download_user_details',
                       schema='download',
                       type_='unique')
    op.create_unique_constraint('download_user_details_email_key',
                                'download_user_details', ['email'],
                                schema='download')
    op.drop_column('download_user_details', 'idp', schema='download')
    op.drop_column('download_user_details', 'subject', schema='download')
    op.drop_column('download_user_details', 'issuer', schema='download')
