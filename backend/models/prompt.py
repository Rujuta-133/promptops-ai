from backend.database.base import Base
from sqlalchemy.orm import Mapped,mapped_column
import uuid
from sqlalchemy import Uuid, String, DateTime
from datetime import datetime

class Prompt(Base):
    __tablename__ = "prompts"
    name: Mapped[str] = mapped_column(nullable=False)
    description: Mapped[str | None] = mapped_column(nullable=True)
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    status: Mapped[str] = mapped_column(String, nullable=False, default="Draft")
    created_at: Mapped[datetime] = mapped_column(DateTime,default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime,default=datetime.now, onupdate=datetime.now)