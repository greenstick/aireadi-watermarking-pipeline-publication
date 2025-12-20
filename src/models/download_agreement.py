from typing import TYPE_CHECKING, Optional

from sqlalchemy import BigInteger, Boolean, CHAR, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .download_request import DownloadRequest
    from .download_user_details import DownloadUserDetails


class DownloadAgreement(Base):
    """Records a user's acceptance of the dataset license and attestations."""

    __tablename__ = "download_agreement"
    __table_args__ = {"schema": "download"}

    id: Mapped[str] = mapped_column(CHAR(36), nullable=False, primary_key=True)
    dataset_id: Mapped[str] = mapped_column(
        ForeignKey(
            column="published_dataset.id", name="download_agreement_dataset_id_fkey"
        ),
        nullable=False,
    )
    user_details_id: Mapped[str] = mapped_column(
        ForeignKey(
            column="download.download_user_details.id",
            name="download_agreement_user_details_id_fkey",
        ),
        nullable=False,
    )
    is_diabetes_research: Mapped[bool] = mapped_column(Boolean, nullable=False)
    research_purpose: Mapped[str] = mapped_column(String, nullable=False)
    research_project_title: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    study_overview: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    authorized_group: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    license_version: Mapped[Optional[str]] = mapped_column(String, nullable=False)
    # TODO: Change to Enum as used in alembic migration
    license_type: Mapped[Optional[str]] = mapped_column(String, nullable=False)

    study_background: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    study_design: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    data_handling_plan: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    ai_use: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    signing_official_first_name: Mapped[Optional[str]] = mapped_column(
        String, nullable=True
    )
    signing_official_last_name: Mapped[Optional[str]] = mapped_column(
        String, nullable=True
    )
    signing_official_email: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    signing_official_phone_number: Mapped[Optional[str]] = mapped_column(
        String, nullable=True
    )
    signing_official_address: Mapped[Optional[str]] = mapped_column(
        String, nullable=True
    )
    signing_official_title: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    signing_official_institution: Mapped[Optional[str]] = mapped_column(
        String, nullable=True
    )
    collaborator_data_access: Mapped[Optional[bool]] = mapped_column(
        Boolean, nullable=True
    )
    license_accepted: Mapped[bool] = mapped_column(Boolean, nullable=False)
    attestation_accepted: Mapped[bool] = mapped_column(Boolean, nullable=False)

    created_at: Mapped[int] = mapped_column(BigInteger, nullable=False)
    updated_on: Mapped[int] = mapped_column(BigInteger, nullable=False)
    download_request: Mapped["DownloadRequest"] = relationship(
        "DownloadRequest", back_populates="download_agreement"
    )
    user_details: Mapped["DownloadUserDetails"] = relationship(
        "DownloadUserDetails", back_populates="download_agreements"
    )
