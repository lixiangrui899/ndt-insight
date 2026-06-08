from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from .. import crud, schemas
from ..database import get_db
from ..utils import save_uploaded_file, preview_csv, get_file_type

router = APIRouter(tags=["files"])

@router.post("/tasks/{task_id}/files", response_model=schemas.FileResponse)
def upload_file(task_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=400, detail="Task not found")

    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")
    
    file_type = get_file_type(file.filename)  # Validate file type
    file_path, file_size = save_uploaded_file(task_id=task_id, upload_file=file)
    db_file = crud.create_file_record(
        db=db,
        task_id=task_id,
        file_name=file.filename,
        file_type=file_type,
        file_path=file_path,
        file_size=file_size
    )
    return db_file

@router.get("/tasks/{task_id}/files", response_model=List[schemas.FileResponse])
def list_files(task_id: int, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if task is None:
        raise HTTPException(status_code=400, detail="Task not found")
    return crud.get_files_by_task(db, task_id)

@router.get("/files/{file_id}/preview", response_model=schemas.CSVPreviewResponse)
def get_csv_preview(file_id: int, db: Session = Depends(get_db)):
    db_file = crud.get_file(db, file_id)
    if db_file is None:
        raise HTTPException(status_code=404, detail="File not found")
    if db_file.file_type != "csv":
        raise HTTPException(status_code=400, detail="File is not a CSV")
    result = preview_csv(db_file.file_path, limit=20)
    return {
        "file_id": db_file.id,
        "file_name": db_file.file_name,
        "columns": result["columns"],
        "row_count": result["row_count"],
        "column_count": result["column_count"],
        "preview": result["preview"]
    }
