from sqlalchemy.orm import Session
from . import models, schemas

def create_task(db: Session, task: schemas.TaskCreate) -> models.InspectionTask:
    db_task = models.InspectionTask(
        task_name=task.task_name,
        object_name=task.object_name,
        inspection_type=task.inspection_type,
        description=task.description,
        status="created"
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

def get_tasks(db: Session):
    return db.query(models.InspectionTask).order_by(models.InspectionTask.created_at.desc()).all()

def get_task(db: Session, task_id: int) -> models.InspectionTask:
    return db.query(models.InspectionTask).filter(models.InspectionTask.id == task_id).first()

def create_file_record(
    db: Session, 
    task_id: int,
    file_name: str,
    file_type: str,
    file_path: str,
    file_size: int
) -> models.UploadedFile:
    db_file = models.UploadedFile(
        task_id=task_id,
        file_name=file_name,
        file_type=file_type,
        file_path=file_path,
        file_size=file_size
    )
    db.add(db_file)
    db.commit()
    db.refresh(db_file)
    return db_file

def get_files_by_task(db: Session, task_id: int):
    return db.query(models.UploadedFile).filter(models.UploadedFile.task_id == task_id).order_by(models.UploadedFile.uploaded_at.desc()).all()

def get_file(db: Session, file_id: int):
    return db.query(models.UploadedFile).filter(models.UploadedFile.id == file_id).first()