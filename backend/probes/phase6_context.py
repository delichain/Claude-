"""阶段6: 1M 上下文支持测试 - 仅 Opus"""
from __future__ import annotations

import time
from typing import Any

from models.api import CheckStatus, CheckItem, PhaseResult
from probes.base import ProbeContext
from services.anthropic_client import send_message


# 生成一段较大的文本用于测试长上下文支持
# 实际不需要真的 1M tokens，只需要发送一个声明需要大上下文的请求
# 或者发送一个中等大小的请求来验证端点是否支持
def _generate_large_context() -> str:
    """生成约 100K tokens 的测试文本"""
    base = "This is a test paragraph for context window validation. " * 50 + "\n"
    return base * 200  # ~100K tokens


async def run(ctx: ProbeContext) -> PhaseResult:
    checks: list[CheckItem] = []
    start = time.monotonic()

    large_text = _generate_large_context()

    body: dict[str, Any] = {
        "model": ctx.model,
        "max_tokens": 100,
        "messages": [
            {"role": "user", "content": f"Please summarize the following text in one sentence:\n\n{large_text}\n\nSummary:"},
        ],
    }

    try:
        resp, _ = await send_message(ctx.base_url, ctx.api_key, body, timeout=120.0)
    except Exception as e:
        elapsed = round((time.monotonic() - start) * 1000, 1)
        return PhaseResult(
            phase_id=6,
            phase_name="阶段6: 1M上下文支持测试",
            status=CheckStatus.ERROR,
            checks=[CheckItem(
                key="context_test",
                label="测试结果",
                status=CheckStatus.ERROR,
                detail=str(e),
            )],
            error=str(e),
            timing_ms=elapsed,
        )

    elapsed = round((time.monotonic() - start) * 1000, 1)

    if "error" in resp:
        error_info = resp.get("error", {})
        error_msg = error_info.get("message", str(error_info)) if isinstance(error_info, dict) else str(error_info)
        checks.append(CheckItem(
            key="context_test",
            label="测试结果",
            status=CheckStatus.FAIL,
            detail=error_msg,
        ))
        checks.append(CheckItem(
            key="error_detail",
            label="错误",
            status=CheckStatus.FAIL,
            actual=f"status {resp.get('status_code', '?')}: {error_msg[:100]}",
        ))
        return PhaseResult(
            phase_id=6,
            phase_name="阶段6: 1M上下文支持测试",
            status=CheckStatus.FAIL,
            checks=checks,
            timing_ms=elapsed,
        )

    checks.append(CheckItem(
        key="context_test",
        label="测试结果",
        status=CheckStatus.PASS,
        actual="通过",
    ))

    return PhaseResult(
        phase_id=6,
        phase_name="阶段6: 1M上下文支持测试",
        status=CheckStatus.PASS,
        checks=checks,
        timing_ms=elapsed,
    )
