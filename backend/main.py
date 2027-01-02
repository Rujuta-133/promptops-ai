from fastapi import FastAPI, Depends, HTTPException
from backend.schemas.prompt import (
    PromptCreate, 
    PromptResponse, 
    PromptVersionResponse,
    PromptListResponse,
    VersionDetails,
    PromptOverview,
    PromptVersionCreate
    )
from backend.database.session import get_db
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from uuid import UUID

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

@app.get("/prompts/{prompt_id}", response_model=PromptOverview)
def get_prompt_by_id(prompt_id: UUID, db: Session = Depends(get_db)):
    query = select(Prompt).where(Prompt.id == prompt_id)

    
    result = db.execute(query).scalar_one_or_none()

    if result is None:
        raise HTTPException(status_code=404, detail="Prompt not found")
    
    latest_version = select(PromptVersion).where(PromptVersion.prompt_id == prompt_id).order_by(PromptVersion.version_number.desc()).limit(1)

    version = db.execute(latest_version).scalar_one_or_none()

    if version is None:
        raise HTTPException(status_code=404, detail="No versions found for this prompt")

    return PromptOverview(
    id=result.id,
    name=result.name,
    description=result.description,
    status=result.status,
    created_at=result.created_at,
    updated_at=result.updated_at,
    latest_version=VersionDetails(
        id=version.id,
        version_number=version.version_number,
        content=version.content,
        variables=version.variables,
        created_at=version.created_at
    )
)


@app.post("/prompts/{prompt_id}/versions", response_model=VersionDetails)
def create_prompt_version(prompt_id: UUID, prompt_version: PromptVersionCreate, db: Session = Depends(get_db)):
    query = select(Prompt).where(Prompt.id == prompt_id)
    
        
    result = db.execute(query).scalar_one_or_none()
    
    if result is None:
        raise HTTPException(status_code=404, detail="Prompt not found")

    max_version_number = select(func.max(PromptVersion.version_number)).where(PromptVersion.prompt_id == prompt_id)

    version_number = db.execute(max_version_number).scalar_one_or_none()
    
    if version_number is None:
        raise HTTPException(status_code=404, detail="No versions found for this prompt")

    new_version_number = version_number + 1

    promptversion_object = PromptVersion(version_number = new_version_number, content = prompt_version.content, variables = prompt_version.variables, prompt_id = prompt_id)

    try:
        db.add(promptversion_object)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return VersionDetails(
        id = promptversion_object.id,
        version_number = promptversion_object.version_number,
        content = promptversion_object.content,
        variables = promptversion_object.variables,
        created_at = promptversion_object.created_at
        )


@app.get("/prompts/{prompt_id}/versions", response_model=list[VersionDetails])
def get_versions_by_prompt_id(prompt_id: UUID, db: Session = Depends(get_db)):

    prompt_query = select(Prompt).where(Prompt.id == prompt_id)

    prompt = db.execute(prompt_query).scalar_one_or_none()

    if prompt is None:
        raise HTTPException(status_code=404, detail="Prompt not found")

    version_query = select(PromptVersion).where(PromptVersion.prompt_id == prompt_id).order_by(PromptVersion.version_number)

    versions = db.execute(version_query).scalars().all()

    return versions


@app.get("/prompts/{prompt_id}/versions/{version_id}", response_model=VersionDetails)
def get_promptversion_by_version_id(prompt_id: UUID, version_id: UUID, db: Session = Depends(get_db)):

    version_query = select(PromptVersion).where(PromptVersion.prompt_id == prompt_id,PromptVersion.id==version_id)

    version_result = db.execute(version_query).scalar_one_or_none()

    if version_result is None:
        raise HTTPException(status_code=404, detail="Prompt version not found")

    return version_result
