from backend.database.base import Base
from datetime import datetime
import uuid
from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import Uuid, Integer, Text, JSON, DateTime, ForeignKey, UniqueConstraint

class PromptVersion(Base):
    __tablename__ = "prompt_versions"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, default=uuid.uuid4, nullable=False, primary_key=True)
    prompt_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("prompts.id"), nullable=False)
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=True)
    variables: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)

    __table_args__ = (UniqueConstraint("prompt_id", "version_number", name="uniq_composite_key_prompt_versions"),)
