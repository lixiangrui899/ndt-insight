import shutil
from pathlib import Path
from typing import Tuple

import pandas as pd
from fastapi import UploadFile

BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BASE_DIR / "uploads" / "data"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

def get_file_type(filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix in [".csv"]:
        return "csv"
    raise HTTPException(status_code=400, detail="Unsupported file type")

def save_uploaded_file(task_id: int, upload_file: UploadFile) -> Tuple[str, int]:
    if not upload_file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")
    get_file_type(upload_file.filename)  # Validate file type
    task_dir = UPLOAD_DIR / f"task_{task_id}"
    task_dir.mkdir(parents=True, exist_ok=True)
    safe_file_name = upload_file.filename.replace(" ", "_")
    file_path = task_dir / safe_file_name
    counter = 1
    stem = file_path.stem
    suffix = file_path.suffix
    while file_path.exists():
        file_path = task_dir / f"{stem}_{counter}{suffix}"
        counter += 1
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
    file_size = file_path.stat().st_size
    return str(file_path), file_size

def read_csv_with_encoding(file_path: str) -> pd.DataFrame:
    encodings = ['utf-8', 'utf-8-sig', 'gbk', 'gb2312']
    last_error = None
    for encoding in encodings:
        try:
            return pd.read_csv(file_path, encoding=encoding)
        except Exception as exc:
            last_error = exc
    raise HTTPException(status_code=400, detail="Unable to read CSV file with tried encodings")

def preview_csv(file_path: str, limit: int = 20):
    df = read_csv_with_encoding(file_path)
    df_preview = df.head(limit).where(pd.notnull(df), None)
    return {
        "columns": list(df.columns),
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "preview": df_preview.to_dict(orient="records")
    }
  