from sqlalchemy import CHAR
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class PublishedDataset(Base):
    """Represents a published version of a data set.

    NOTE: This class is only a stub to make foreign keys work. This table is
    not in the `download` schema and should not be managed by this repository.
    """

    __tablename__ = "published_dataset"

    id: Mapped[str] = mapped_column(CHAR(36), nullable=False, primary_key=True)
