"""add download approval

Revision ID: 2e0a00e09d85
Revises: 8b5d86d1f60a
Create Date: 2024-07-31 19:54:44.707328

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '2e0a00e09d85'
down_revision: Union[str, None] = '8b5d86d1f60a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    sa.Enum('AWAITING_APPROVAL',
            'NOT_APPROVED',
            'APPROVED',
            name='approval_status',
            schema='download').create(op.get_bind())
    op.create_table('download_request_approval',
                    sa.Column('id', sa.CHAR(length=36), nullable=False),
                    sa.Column('approval_status',
                              postgresql.ENUM('AWAITING_APPROVAL',
                                              'NOT_APPROVED',
                                              'APPROVED',
                                              name='approval_status',
                                              schema='download',
                                              create_type=False),
                              nullable=False),
                    sa.Column('updated_by', sa.String(), nullable=True),
                    sa.Column('created_at', sa.BigInteger(), nullable=False),
                    sa.Column('updated_on', sa.BigInteger(), nullable=False),
                    sa.Column('status_notes', sa.Text(), nullable=True),
                    sa.PrimaryKeyConstraint('id'),
                    schema='download')
    op.add_column('download_request',
                  sa.Column('approval_id', sa.CHAR(length=36), nullable=True),
                  schema='download')

    # backfill approvals for existing requests
    op.execute(
        'UPDATE download.download_request set approval_id = gen_random_uuid();'
    )

    op.execute('''INSERT INTO download.download_request_approval (
        id,
        approval_status,
        updated_by,
        created_at,
        updated_on,
        status_notes
    )
    SELECT
    approval_id as id,
    CASE WHEN status = 'READY'::download.download_status
        THEN 'APPROVED'::download.approval_status
        WHEN status = 'PROCESSING'::download.download_status
        THEN 'APPROVED'::download.approval_status
        WHEN status = 'EXPIRED'::download.download_status
        THEN 'NOT_APPROVED'::download.approval_status
        ELSE 'AWAITING_APPROVAL'::download.approval_status
    END as approval_status,
    CASE WHEN status = 'PENDING'::download.download_status THEN NULL
        ELSE 'benton'
    END as updated_by,
    extract(epoch from now()) as created_at,
    extract(epoch from now()) as updated_on,
    CASE WHEN status = 'PENDING'::download.download_status THEN NULL
        ELSE 'backfilling approvals for existing requests'
    END as status_notes
    FROM download.download_request;''')

    op.alter_column('download_request', 'approval_id', nullable=False, schema="download")
    op.create_foreign_key('download_request_download_request_approval_id_fkey',
                          'download_request',
                          'download_request_approval', ['approval_id'], ['id'],
                          source_schema='download',
                          referent_schema='download')


def downgrade() -> None:
    op.drop_constraint('download_request_download_request_approval_id_fkey',
                       'download_request',
                       schema='download',
                       type_='foreignkey')
    op.drop_column('download_request', 'approval_id', schema='download')
    op.drop_table('download_request_approval', schema='download')
    sa.Enum('AWAITING_APPROVAL',
            'NOT_APPROVED',
            'APPROVED',
            name='approval_status',
            schema='download').drop(op.get_bind())
