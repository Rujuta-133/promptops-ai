from fastapi import FastAPI, Depends
from backend.schemas.prompt import (
    PromptCreate, 
    PromptResponse, 
    PromptVersionResponse,
    PromptListResponse)
from backend.database.session import get_db
from sqlalchemy.orm import Session
from sqlalchemy import select, func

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


@app.get("/prompts", response_model=list[PromptListResponse])
def get_prompts(db: Session = Depends(get_db)):
    latest_subquery = select(
        PromptVersion.prompt_id, 
        func.max(PromptVersion.version_number).label("latest_version")
    ).group_by(PromptVersion.prompt_id).subquery()

    query = select(
        Prompt, latest_subquery.c.latest_version
    ).outerjoin(
        latest_subquery,
        Prompt.id == latest_subquery.c.prompt_id
    )

    results = db.execute(query).all()

    response = []

    for row in results:
        prompt_object = row[0]

        prompt_response = PromptListResponse(
        id=prompt_object.id,
        name=prompt_object.name,
        description=prompt_object.description,
        status=prompt_object.status,
        current_version=row[1] or 0,
        created_at=prompt_object.created_at,
        updated_at=prompt_object.updated_at
    )

    response.append(prompt_response)

    return response