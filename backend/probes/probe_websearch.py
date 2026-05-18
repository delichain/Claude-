"""内置 Web Search 检测"""
from __future__ import annotations

import time

from models.api import CheckStatus, CheckItem, PhaseResult
from probes.base import ProbeContext
from services.anthropic_client import stream_message


async def run(ctx: ProbeContext) -> PhaseResult:
    checks: list[CheckItem] = []
    start = time.monotonic()

    body = {
        "model": ctx.model,
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": "What is the current weather in San Francisco? Search the web."}],
        "tools": [{"type": "web_search_20250305", "name": "web_search", "max_uses": 1}],
    }

    has_server_tool_use = False
    has_web_search_result = False
    error_msg = ""

    try:
        async for event_type, data in stream_message(ctx.base_url, ctx.api_key, body, timeout=60.0):
            if event_type == "_headers":
                continue
            if event_type == "_error":
                error_msg = f"status {data.get('status_code')}: {data.get('body', '')}"
                break

            # 检查 content_block_start 中的类型
            if event_type == "content_block_start":
                block = data.get("content_block", {})
                block_type = block.get("type", "")
                if block_type == "server_tool_use":
                    has_server_tool_use = True
                elif block_type == "web_search_tool_result":
                    has_web_search_result = True

    except Exception as e:
        elapsed = round((time.monotonic() - start) * 1000, 1)
        return PhaseResult(
            phase_id=8,
            phase_name="内置 Web Search",
            status=CheckStatus.ERROR,
            checks=[CheckItem(key="websearch", label="测试结果", status=CheckStatus.ERROR, detail=str(e))],
            error=str(e),
            timing_ms=elapsed,
        )

    elapsed = round((time.monotonic() - start) * 1000, 1)

    if error_msg:
        checks.append(CheckItem(
            key="websearch_test",
            label="测试结果",
            status=CheckStatus.FAIL,
            detail=error_msg,
        ))
        checks.append(CheckItem(
            key="server_tool_use",
            label="server_tool_use",
            status=CheckStatus.FAIL,
        ))
        checks.append(CheckItem(
            key="web_search_tool_result",
            label="web_search_tool_result",
            status=CheckStatus.FAIL,
        ))
        if error_msg:
            checks.append(CheckItem(
                key="error_detail",
                label="错误",
                status=CheckStatus.FAIL,
                actual=error_msg[:150],
            ))
        return PhaseResult(
            phase_id=8,
            phase_name="内置 Web Search",
            status=CheckStatus.FAIL,
            checks=checks,
            timing_ms=elapsed,
        )

    overall_pass = has_server_tool_use and has_web_search_result

    checks.append(CheckItem(
        key="websearch_test",
        label="测试结果",
        status=CheckStatus.PASS if overall_pass else CheckStatus.FAIL,
        actual="通过" if overall_pass else "失败",
    ))
    checks.append(CheckItem(
        key="server_tool_use",
        label="server_tool_use",
        status=CheckStatus.PASS if has_server_tool_use else CheckStatus.FAIL,
    ))
    checks.append(CheckItem(
        key="web_search_tool_result",
        label="web_search_tool_result",
        status=CheckStatus.PASS if has_web_search_result else CheckStatus.FAIL,
    ))

    return PhaseResult(
        phase_id=8,
        phase_name="内置 Web Search",
        status=CheckStatus.PASS if overall_pass else CheckStatus.FAIL,
        checks=checks,
        timing_ms=elapsed,
    )
