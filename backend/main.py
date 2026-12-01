from fastapi import FastAPI, Depends
from backend.schemas.prompt import PromptCreate
from backend.database.session import get_db
from sqlalchemy.orm import Session

from backend.models.prompt import Prompt
from backend.models.prompt_version import PromptVersion

app = FastAPI()

@app.get("/")
def root():
    return {"message" : "PromptOps AI is running"}


@app.post("/prompts")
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

    
    return prompt.model_dump()