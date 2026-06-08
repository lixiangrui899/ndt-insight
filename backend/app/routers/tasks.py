from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, schemas
from ..database import get_db

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", response_model=schemas.TaskResponse)
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db)):
    if not task.task_name.strip():
        raise HTTPException(status_code=400, detail="Task name cannot be empty")
    if not task.object_name.strip():
        raise HTTPException(status_code=400, detail="Object name cannot be empty")  
    if not task.inspection_type.strip():
        raise HTTPException(status_code=400, detail="Inspection type cannot be empty")
    return crud.create_task(db, task)

@router.get("", response_model=List[schemas.TaskResponse])
def list_tasks(db: Session = Depends(get_db)):
    return crud.get_tasks(db)

@router.get("/{task_id}", response_model=schemas.TaskResponse)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task