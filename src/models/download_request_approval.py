from enum import Enum
from typing import TYPE_CHECKING, Optional

from sqlalchemy import BigInteger, CHAR, String, Text
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .download_request import DownloadRequest


class ApprovalStatus(Enum):
    """Download request approval statuses"""

    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    NOT_APPROVED = "NOT_APPROVED"
    APPROVED = "APPROVED"


class DownloadRequestApproval(Base):
    """Records whether a download request has been approved and associated metadata."""

    __tablename__ = "download_request_approval"
    __table_args__ = {"schema": "download"}

    id: Mapped[str] = mapped_column(CHAR(36), primary_key=True)
    approval_status: Mapped[ApprovalStatus] = mapped_column(
        postgresql.ENUM(ApprovalStatus, name="approval_status", schema="download"),
        default=ApprovalStatus.AWAITING_APPROVAL,
        nullable=False,
    )
    updated_by: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    created_at: Mapped[int] = mapped_column(BigInteger, nullable=False)
    updated_on: Mapped[int] = mapped_column(BigInteger, nullable=False)
    status_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    download_request: Mapped["DownloadRequest"] = relationship(
        "DownloadRequest", back_populates="approval"
    )
