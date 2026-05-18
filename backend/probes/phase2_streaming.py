"""阶段2: 流式指纹检测"""
from __future__ import annotations

import time

from models.api import CheckStatus, CheckItem, PhaseResult
from probes.base import ProbeContext
from services.anthropic_client import stream_message

# 官方标准事件序列
EXPECTED_SEQUENCE = [
    "message_start",
    "content_block_start",
    "content_block_delta",
    "content_block_stop",
    "message_delta",
    "message_stop",
]


async def run(ctx: ProbeContext) -> PhaseResult:
    checks: list[CheckItem] = []
    start = time.monotonic()

    body = {
        "model": ctx.model,
        "max_tokens": 100,
        "messages": [{"role": "user", "content": "Say hello in one word."}],
        "service_tier": "auto",
    }

    event_types: list[str] = []
    resp_headers: dict[str, str] = {}
    service_tier = ""
    error_msg = ""

    try:
        async for event_type, data in stream_message(ctx.base_url, ctx.api_key, body):
            if event_type == "_headers":
                resp_headers = data
                continue
            if event_type == "_error":
                error_msg = f"status {data.get('status_code')}: {data.get('body', '')}"
                break

            event_types.append(event_type)

            # 从 message_start 提取 service_tier (可能在 message.usage 中)
            if event_type == "message_start":
                msg = data.get("message", {})
                usage = msg.get("usage", {})
                service_tier = usage.get("service_tier", msg.get("service_tier", ""))
            # 也从 message_delta 中获取
            elif event_type == "message_delta":
                usage = data.get("usage", {})
                if not service_tier:
                    service_tier = usage.get("service_tier", "")

    except Exception as e:
        return PhaseResult(
            phase_id=2,
            phase_name="阶段2: 流式指纹",
            status=CheckStatus.ERROR,
            checks=[CheckItem(key="stream", label="流式请求", status=CheckStatus.ERROR, detail=str(e))],
            error=str(e),
            timing_ms=round((time.monotonic() - start) * 1000, 1),
        )

    if error_msg:
        return PhaseResult(
            phase_id=2,
            phase_name="阶段2: 流式指纹",
            status=CheckStatus.ERROR,
            checks=[CheckItem(key="stream", label="流式请求", status=CheckStatus.ERROR, detail=error_msg)],
            error=error_msg,
            timing_ms=round((time.monotonic() - start) * 1000, 1),
        )

    # 1. Bedrock Metrics
    bedrock_metrics = any(
        k.lower().startswith("x-amzn") or "bedrock" in k.lower()
        for k in resp_headers
    )
    checks.append(CheckItem(
        key="bedrock_metrics",
        label="Bedrock Metrics",
        status=CheckStatus.FAIL if bedrock_metrics else CheckStatus.PASS,
        actual="检测到" if bedrock_metrics else "无",
        detail="存在 Bedrock 特征头" if bedrock_metrics else None,
    ))

    # 2. service_tier
    tier_ok = service_tier == "standard"
    checks.append(CheckItem(
        key="service_tier",
        label="service_tier",
        status=CheckStatus.PASS if tier_ok else CheckStatus.WARNING,
        expected="standard",
        actual=service_tier or "(缺失)",
    ))

    # 3. 事件顺序合规性
    # 去重保留顺序，忽略 ping 事件
    seen = []
    for et in event_types:
        if et == "ping":
            continue
        if et not in seen:
            seen.append(et)

    sequence_ok = seen == EXPECTED_SEQUENCE
    # 事件序列字符串过滤 ping
    filtered_events = [e for e in event_types if e != "ping"]
    event_sequence_str = " → ".join(filtered_events)

    checks.append(CheckItem(
        key="event_order",
        label="事件顺序",
        status=CheckStatus.PASS if sequence_ok else CheckStatus.FAIL,
        expected=" → ".join(EXPECTED_SEQUENCE),
        actual=" → ".join(seen),
        detail=None if sequence_ok else "事件顺序不符合官方规范",
    ))

    elapsed = round((time.monotonic() - start) * 1000, 1)
    overall = CheckStatus.PASS
    if any(c.status == CheckStatus.FAIL for c in checks):
        overall = CheckStatus.FAIL
    elif any(c.status == CheckStatus.WARNING for c in checks):
        overall = CheckStatus.WARNING

    return PhaseResult(
        phase_id=2,
        phase_name="阶段2: 流式指纹",
        status=overall,
        checks=checks,
        event_sequence=event_sequence_str,
        timing_ms=elapsed,
    )
