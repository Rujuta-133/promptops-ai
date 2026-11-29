from sqlalchemy.orm import configure_mappers
from sqlalchemy import inspect

from backend.models.prompt import Prompt
from backend.models.prompt_version import PromptVersion


def test_prompt_model_relationships():
    # Configure all ORM relationships
    configure_mappers()

    # Verify Prompt has a versions relationship
    assert "versions" in inspect(Prompt).relationships

    # Verify PromptVersion has a prompt relationship
    assert "prompt" in inspect(PromptVersion).relationships