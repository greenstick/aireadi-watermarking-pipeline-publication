from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, CHAR, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .download_request import DownloadRequest


class DownloadFiles(Base):
    """Records information about watermarked files included in a download request."""

    __tablename__ = "download_files"
    __table_args__ = {"schema": "download"}

    id: Mapped[int] = mapped_column(BigInteger, nullable=False, primary_key=True)
    download_request_id: Mapped[str] = mapped_column(
        ForeignKey(
            column="download.download_request.id",
            name="download_files_download_request_id_fkey",
        )
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False), nullable=False
    )
    identifier: Mapped[str] = mapped_column(CHAR(36), nullable=False)
    seed: Mapped[str] = mapped_column(CHAR(36), nullable=False)
    salt: Mapped[str] = mapped_column(CHAR(32), nullable=False)
    input_file_hash: Mapped[str] = mapped_column(CHAR(32), nullable=False)
    output_file_hash: Mapped[str] = mapped_column(CHAR(32), nullable=False)
    input_file_path: Mapped[str] = mapped_column(String, nullable=False)
    output_file_path: Mapped[str] = mapped_column(String, nullable=False)
    download_request: Mapped["DownloadRequest"] = relationship("DownloadRequest")
