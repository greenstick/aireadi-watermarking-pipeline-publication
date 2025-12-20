from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import BigInteger, CHAR, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .download_agreement import DownloadAgreement
    from .download_request import DownloadRequest


class DownloadUserDetails(Base):
    """Records details about the user accounts requesting datasets."""

    __tablename__ = "download_user_details"
    __table_args__ = (
        (UniqueConstraint("issuer", "subject", name="oidc_user_id")),
        {"schema": "download"},
    )

    id: Mapped[str] = mapped_column(CHAR(36), primary_key=True)
    issuer: Mapped[str] = mapped_column(String, nullable=False)
    subject: Mapped[str] = mapped_column(String, nullable=False)
    idp: Mapped[str] = mapped_column(String, nullable=True)
    email: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )
    given_name: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    family_name: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    affiliation: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    organization: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    created_at: Mapped[int] = mapped_column(BigInteger, nullable=False)
    updated_on: Mapped[int] = mapped_column(BigInteger, nullable=False)
    download_agreements: Mapped[List["DownloadAgreement"]] = relationship(
        "DownloadAgreement", back_populates="user_details"
    )
    download_requests: Mapped[List["DownloadRequest"]] = relationship(
        "DownloadRequest", back_populates="user_details"
    )
