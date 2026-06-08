from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine
from .routers import tasks, files

Base.metadata.create_all(bind=engine)
app = FastAPI(
    title="NDT Insight API",
    description="工业检测数据智能分析与报告生成平台 - 第一周基础平台",          
    version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def health_check():
    return {
        "message": "NDT Insight API is running!",
        "version": "0.1.0",
        }

app.include_router(tasks.router)
app.include_router(files.router)