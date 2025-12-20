from enum import Enum
from typing import TYPE_CHECKING, Any, Optional

from sqlalchemy import BigInteger, CHAR, ForeignKey, JSON, String, Text
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .download_agreement import DownloadAgreement
    from .download_request_approval import DownloadRequestApproval
    from .download_user_details import DownloadUserDetails


class DownloadStatus(Enum):
    """Download request processing statuses"""

    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    READY = "READY"
    EXPIRED = "EXPIRED"
    ERROR = "ERROR"


class DownloadRequest(Base):
    """Represents the state of a user request for a published dataset."""

    __tablename__ = "download_request"
    __table_args__ = {"schema": "download"}

    id: Mapped[str] = mapped_column(CHAR(36), primary_key=True)
    folders_selected: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    download_uri: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    download_key: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    secure_hash: Mapped[Optional[str]] = mapped_column(CHAR(64), nullable=True)
    status: Mapped[DownloadStatus] = mapped_column(
        postgresql.ENUM(DownloadStatus, name="download_status", schema="download"),
        nullable=False,
    )
    dataset_id: Mapped[str] = mapped_column(
        ForeignKey(
            column="published_dataset.id", name="download_request_dataset_id_fkey"
        ),
        nullable=False,
    )
    user_details_id: Mapped[str] = mapped_column(
        ForeignKey(
            column="download.download_user_details.id",
            name="download_request_user_details_id_fkey",
        ),
        nullable=False,
    )
    user_details: Mapped["DownloadUserDetails"] = relationship(
        "DownloadUserDetails", back_populates="download_requests"
    )
    download_agreement_id: Mapped[str] = mapped_column(
        ForeignKey(
            column="download.download_agreement.id",
            name="download_request_download_agreement_id_fkey",
        ),
        nullable=False,
    )
    download_agreement: Mapped["DownloadAgreement"] = relationship(
        "DownloadAgreement", back_populates="download_request"
    )
    approval_id: Mapped[str] = mapped_column(
        ForeignKey(
            column="download.download_request_approval.id",
            name="download_request_download_request_approval_id_fkey",
        ),
        nullable=False,
    )
    approval: Mapped["DownloadRequestApproval"] = relationship(
        "DownloadRequestApproval", back_populates="download_request"
    )
    created_at: Mapped[int] = mapped_column(BigInteger, nullable=False)
    updated_on: Mapped[int] = mapped_column(BigInteger, nullable=False)
    expires_at: Mapped[int] = mapped_column(BigInteger, nullable=True)
