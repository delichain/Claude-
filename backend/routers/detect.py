"""检测 SSE 端点"""
from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from models.api import DetectRequest
from services.detection_engine import run_detection

router = APIRouter(tags=["detect"])


@router.post("/detect")
async def detect_endpoint(payload: DetectRequest):
    return StreamingResponse(
        run_detection(payload),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )
