"""Claude API 中转站检测工具 - FastAPI 后端入口"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import detect

app = FastAPI(
    title="Claude API 真伪检测工具",
    description="检测 Claude/Anthropic API 端点是否为官方直连",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(detect.router, prefix="/api")


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}
