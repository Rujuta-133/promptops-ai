# Stores prompt identity and metadata.
# One prompt can have multiple versions.

from __future__ import annotations
from backend.database.base import Base
from sqlalchemy.orm import Mapped,mapped_column, relationship
import uuid
from sqlalchemy import Uuid, String, DateTime
from datetime import datetime
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from backend.models.prompt_version import PromptVersion

class Prompt(Base):
    __tablename__ = "prompts"
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    status: Mapped[str] = mapped_column(String, nullable=False, default="Draft")
    created_at: Mapped[datetime] = mapped_column(DateTime,default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime,default=datetime.now, onupdate=datetime.now)

    # Provides access to all versions belonging to this prompt.
    versions: Mapped[list["PromptVersion"]] = relationship("PromptVersion", back_populates="prompt")


