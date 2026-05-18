"""检测引擎 - 顺序执行各阶段，通过 SSE 输出结果"""
from __future__ import annotations

import json
from typing import AsyncGenerator, Callable, Awaitable

from models.api import DetectRequest, PhaseResult
from probes.base import ProbeContext
from probes import (
    phase1_nonstreaming,
    phase2_streaming,
    phase3_caching,
    phase4_token,
    phase5_thinking,
    phase6_context,
    probe_vision,
    probe_websearch,
)
from services.benchmark import compare_with_benchmark

PhaseRunner = Callable[[ProbeContext], Awaitable[PhaseResult]]


def determine_phases(model: str) -> list[PhaseRunner]:
    """根据模型决定执行哪些阶段"""
    phases: list[PhaseRunner] = [
        phase1_nonstreaming.run,
        phase2_streaming.run,
        phase3_caching.run,
        phase4_token.run,
    ]

    if "sonnet" in model.lower():
        phases.append(phase5_thinking.run)
    elif "opus" in model.lower():
        phases.append(phase6_context.run)

    phases.append(probe_vision.run)
    phases.append(probe_websearch.run)

    return phases


def _sse_event(event: str, data: dict) -> str:
    """格式化 SSE 事件"""
    json_data = json.dumps(data, ensure_ascii=False)
    return f"event: {event}\ndata: {json_data}\n\n"


async def run_detection(request: DetectRequest) -> AsyncGenerator[str, None]:
    """执行检测流水线，yield SSE 事件"""
    ctx = ProbeContext(
        base_url=request.base_url,
        api_key=request.api_key,
        model=request.model,
    )

    phases = determine_phases(request.model)

    yield _sse_event("detection_start", {
        "model": request.model,
        "total_phases": len(phases),
    })

    all_phase_results = []

    for phase_fn in phases:
        # 通知前端阶段开始
        phase_name = _get_phase_name(phase_fn)
        yield _sse_event("phase_start", {"phase_name": phase_name})

        try:
            result = await phase_fn(ctx)
            all_phase_results.append(result.model_dump())
            yield _sse_event("phase_complete", result.model_dump())
        except Exception as e:
            from models.api import CheckStatus
            error_result = PhaseResult(
                phase_id=0,
                phase_name=phase_name,
                status=CheckStatus.ERROR,
                error=str(e),
            )
            all_phase_results.append(error_result.model_dump())
            yield _sse_event("phase_complete", error_result.model_dump())

    # 与基准对比
    comparison = compare_with_benchmark(request.model, all_phase_results)

    yield _sse_event("detection_complete", {
        "status": "done",
        "comparison": comparison,
    })


def _get_phase_name(fn: PhaseRunner) -> str:
    """从函数模块名推断阶段名称"""
    module = fn.__module__
    if "phase1" in module:
        return "阶段1: 非流式指纹"
    elif "phase2" in module:
        return "阶段2: 流式指纹"
    elif "phase3" in module:
        return "阶段3: 缓存行为"
    elif "phase4" in module:
        return "阶段4: Token 精度"
    elif "phase5" in module:
        return "阶段5: Thinking 验证（流式）"
    elif "phase6" in module:
        return "阶段6: 1M上下文支持测试"
    elif "vision" in module:
        return "视觉能力"
    elif "websearch" in module:
        return "内置 Web Search"
    return "未知阶段"
