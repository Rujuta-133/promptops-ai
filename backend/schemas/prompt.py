from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime

class PromptCreate(BaseModel):
    name: str
    description: str | None = None
    content: str
    variables: list[str] = Field(default_factory=list)

class PromptVersionResponse(BaseModel):
    id: UUID
    version_number: int


class PromptResponse(BaseModel):
    id: UUID
    name: str
    status: str
    current_version: int 
    initial_version: PromptVersionResponse

class PromptListResponse(BaseModel):
    id: UUID
    name: str
    description: str | None = None
    status: str
    current_version: int
    created_at: datetime
    updated_at: datetime