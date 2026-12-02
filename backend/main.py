from fastapi import FastAPI, Depends
from backend.schemas.prompt import PromptCreate, PromptResponse, PromptVersionResponse
from backend.database.session import get_db
from sqlalchemy.orm import Session

from backend.models.prompt import Prompt
from backend.models.prompt_version import PromptVersion

app = FastAPI()

@app.get("/")
def root():
    return {"message" : "PromptOps AI is running"}


@app.post("/prompts", response_model=PromptResponse)
def create_prompt(prompt: PromptCreate, db: Session = Depends(get_db)):
    prompt_object = Prompt(name = prompt.name, description = prompt.description)
    promptversion_object = PromptVersion(version_number = 1, content = prompt.content, variables = prompt.variables, prompt = prompt_object)  

    try:
        db.add(prompt_object)
        db.add(promptversion_object)
        db.commit()
    except Exception:
        db.rollback()
        raise

    post_response = PromptResponse(
        id = prompt_object.id,
        name = prompt_object.name,
        status = prompt_object.status,
        current_version=promptversion_object.version_number,
        initial_version=PromptVersionResponse(
            id = promptversion_object.id,
            version_number=promptversion_object.version_number
        )
    )


    return post_response