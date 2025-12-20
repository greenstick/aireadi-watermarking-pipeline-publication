"""add error to download status

Revision ID: 8b5d86d1f60a
Revises:
Create Date: 2024-07-31 19:30:21.935402

"""
from typing import Sequence, Union

from alembic import op
from alembic_postgresql_enum import TableReference

# revision identifiers, used by Alembic.
revision: str = '8b5d86d1f60a'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.sync_enum_values(
        'download',
        'download_status',
        ['PENDING', 'PROCESSING', 'READY', 'EXPIRED', 'ERROR'], [
            TableReference(
                table_schema='download',
                table_name='download_request',
                column_name='status',
                existing_server_default="'PENDING'::download.download_status")
        ],
        enum_values_to_rename=[])


def downgrade() -> None:
    op.sync_enum_values(
        'download',
        'download_status', ['PENDING', 'PROCESSING', 'READY', 'EXPIRED'], [
            TableReference(
                table_schema='download',
                table_name='download_request',
                column_name='status',
                existing_server_default="'PENDING'::download.download_status")
        ],
        enum_values_to_rename=[])
