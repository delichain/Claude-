"""阶段1: 非流式指纹检测"""
from __future__ import annotations

import time
from typing import Any

from models.api import CheckStatus, CheckItem, PhaseResult
from probes.base import ProbeContext
from services.anthropic_client import send_message


async def run(ctx: ProbeContext) -> PhaseResult:
    checks: list[CheckItem] = []
    start = time.monotonic()

    # --- 发送基础非流式请求 ---
    body: dict[str, Any] = {
        "model": ctx.model,
        "max_tokens": 100,
        "messages": [{"role": "user", "content": "hi"}],
        "service_tier": "auto",  # 请求返回 service_tier 信息
    }

    resp, headers = await send_message(ctx.base_url, ctx.api_key, body)

    if "error" in resp:
        return PhaseResult(
            phase_id=1,
            phase_name="阶段1: 非流式指纹",
            status=CheckStatus.ERROR,
            checks=[CheckItem(
                key="request",
                label="请求",
                status=CheckStatus.ERROR,
                detail=f"status {resp.get('status_code', '?')}: {resp.get('error', '')}",
            )],
            error=str(resp.get("error")),
            timing_ms=round((time.monotonic() - start) * 1000, 1),
        )

    # 1. Message ID 格式
    msg_id = resp.get("id", "")
    id_ok = msg_id.startswith("msg_")
    checks.append(CheckItem(
        key="message_id",
        label="Message ID",
        status=CheckStatus.PASS if id_ok else CheckStatus.FAIL,
        actual=msg_id,
        detail=None if id_ok else "ID 格式不符合官方 msg_ 前缀",
    ))

    # 2. service_tier (在 usage 内)
    usage = resp.get("usage", {})
    service_tier = usage.get("service_tier", resp.get("service_tier", ""))
    tier_ok = service_tier == "standard"
    checks.append(CheckItem(
        key="service_tier",
        label="service_tier",
        status=CheckStatus.PASS if tier_ok else CheckStatus.WARNING,
        expected="standard",
        actual=service_tier or "(缺失)",
    ))

    # 3. inference_geo (在 usage 内)
    inference_geo = usage.get("inference_geo", resp.get("inference_geo", ""))
    geo_ok = inference_geo in ("not_available", "global")
    checks.append(CheckItem(
        key="inference_geo",
        label="inference_geo",
        status=CheckStatus.PASS if geo_ok else CheckStatus.WARNING,
        actual=inference_geo or "(缺失)",
    ))

    # 4. Bedrock ID (不应存在)
    bedrock_id = headers.get("x-amzn-requestid", "") or headers.get("x-amz-request-id", "")
    checks.append(CheckItem(
        key="bedrock_id",
        label="Bedrock ID",
        status=CheckStatus.FAIL if bedrock_id else CheckStatus.PASS,
        actual=bedrock_id if bedrock_id else "无",
        detail="检测到 AWS Bedrock 请求 ID，非 Anthropic 官方直连" if bedrock_id else None,
    ))

    # 5. 工具调用支持
    tool_body: dict[str, Any] = {
        "model": ctx.model,
        "max_tokens": 100,
        "messages": [{"role": "user", "content": "What is 2+2?"}],
        "tools": [{
            "name": "calculator",
            "description": "A simple calculator",
            "input_schema": {
                "type": "object",
                "properties": {"expression": {"type": "string"}},
                "required": ["expression"],
            },
        }],
    }
    tool_resp, _ = await send_message(ctx.base_url, ctx.api_key, tool_body)
    tool_ok = "error" not in tool_resp
    checks.append(CheckItem(
        key="tool_use",
        label="工具调用",
        status=CheckStatus.PASS if tool_ok else CheckStatus.FAIL,
        detail=None if tool_ok else str(tool_resp.get("error", "")),
    ))

    elapsed = round((time.monotonic() - start) * 1000, 1)
    overall = CheckStatus.PASS
    if any(c.status == CheckStatus.FAIL for c in checks):
        overall = CheckStatus.FAIL
    elif any(c.status == CheckStatus.WARNING for c in checks):
        overall = CheckStatus.WARNING

    return PhaseResult(
        phase_id=1,
        phase_name="阶段1: 非流式指纹",
        status=overall,
        checks=checks,
        timing_ms=elapsed,
    )
