from datetime import datetime
from typing import List, Optional, Any, Dict
from pydantic import BaseModel

class TaskCreate(BaseModel):
    task_name: str
    object_name: str
    inspection_type: str
    description: Optional[str] = None

class TaskResponse(BaseModel):
    id: int
    task_name: str
    object_name: str
    inspection_type: str
    description: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }
class FileResponse(BaseModel):
    id: int
    task_id: int
    file_name: str
    file_type: str
    file_path: str
    file_size: int
    uploaded_at: datetime

    model_config = {
        "from_attributes": True
    }

class FileCreate(BaseModel):
    id: int
    task_id: int
    file_name: str
    file_type: str
    file_path: str
    file_size: int
    uploaded_at: datetime
    model_config = {
        "from_attributes": True
    }

class CSVPreviewResponse(BaseModel):
    file_id: int
    file_name: str
    columns: List[str]
    row_count: int
    column_count: int
    preview: List[Dict[str, Any]]  # List of rows, each row is a dict of column name to value