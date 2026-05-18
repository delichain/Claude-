"""阶段4: Token 精度检测"""
from __future__ import annotations

import time
from typing import Any

from models.api import CheckStatus, CheckItem, PhaseResult
from probes.base import ProbeContext
from services.anthropic_client import send_message


async def run(ctx: ProbeContext) -> PhaseResult:
    checks: list[CheckItem] = []
    start = time.monotonic()

    body: dict[str, Any] = {
        "model": ctx.model,
        "max_tokens": 10,
        "messages": [{"role": "user", "content": "hi"}],
    }

    resp, _ = await send_message(ctx.base_url, ctx.api_key, body)

    if "error" in resp:
        return PhaseResult(
            phase_id=4,
            phase_name="阶段4: Token 精度",
            status=CheckStatus.ERROR,
            checks=[CheckItem(
                key="request",
                label="请求",
                status=CheckStatus.ERROR,
                detail=str(resp.get("error")),
            )],
            error=str(resp.get("error")),
            timing_ms=round((time.monotonic() - start) * 1000, 1),
        )

    usage = resp.get("usage", {})
    input_tokens = usage.get("input_tokens", 0)

    # 检查是否异常
    # 官方值参考：Sonnet ~2261, Opus ~3073（包含系统开销）
    # 允许一定范围的波动，但如果差异过大则标记异常
    is_anomaly = input_tokens < 5 or input_tokens > 10000

    checks.append(CheckItem(
        key="input_tokens",
        label="input_tokens (hi)",
        status=CheckStatus.PASS,
        actual=str(input_tokens),
    ))
    checks.append(CheckItem(
        key="anomaly",
        label="异常",
        status=CheckStatus.FAIL if is_anomaly else CheckStatus.PASS,
        actual="是" if is_anomaly else "否",
        detail="Token 计数异常偏离预期范围" if is_anomaly else None,
    ))

    elapsed = round((time.monotonic() - start) * 1000, 1)
    overall = CheckStatus.FAIL if is_anomaly else CheckStatus.PASS

    return PhaseResult(
        phase_id=4,
        phase_name="阶段4: Token 精度",
        status=overall,
        checks=checks,
        timing_ms=elapsed,
    )
