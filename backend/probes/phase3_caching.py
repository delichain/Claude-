"""阶段3: 缓存行为检测"""
from __future__ import annotations

import time
from typing import Any

from models.api import CheckStatus, CheckItem, CacheStep, PhaseResult
from probes.base import ProbeContext
from services.anthropic_client import send_message, build_headers, build_url
from services.cache_content import CACHE_TEST_CONTENT


async def run(ctx: ProbeContext) -> PhaseResult:
    checks: list[CheckItem] = []
    cache_steps: list[CacheStep] = []
    start = time.monotonic()

    step_configs = [
        ("create", True),       # 带 cache_control 创建缓存
        ("no_cache_1", False),  # 不带 cache
        ("no_cache_2", False),  # 不带 cache
        ("with_cache_1", True), # 带 cache，期望命中
        ("with_cache_2", True), # 带 cache，期望命中
    ]

    for step_name, use_cache in step_configs:
        step_start = time.monotonic()

        if use_cache:
            content = [{"type": "text", "text": CACHE_TEST_CONTENT, "cache_control": {"type": "ephemeral"}}]
        else:
            content = [{"type": "text", "text": CACHE_TEST_CONTENT}]

        body: dict[str, Any] = {
            "model": ctx.model,
            "max_tokens": 10,
            "messages": [{"role": "user", "content": content}],
        }

        try:
            resp, _ = await send_message(ctx.base_url, ctx.api_key, body, timeout=30.0)
        except Exception as e:
            cache_steps.append(CacheStep(
                name=step_name,
                status=CheckStatus.ERROR,
                time_ms=round((time.monotonic() - step_start) * 1000, 1),
            ))
            continue

        step_time = round((time.monotonic() - step_start) * 1000, 1)

        if "error" in resp:
            cache_steps.append(CacheStep(
                name=step_name,
                status=CheckStatus.FAIL,
                time_ms=step_time,
            ))
            continue

        usage = resp.get("usage", {})
        creation = usage.get("cache_creation_input_tokens", 0)
        read = usage.get("cache_read_input_tokens", 0)
        input_tokens = usage.get("input_tokens", 0)

        step_status = CheckStatus.PASS if (creation > 0 or read > 0) else CheckStatus.FAIL
        # create 步骤只要有 creation 就算成功
        if step_name == "create" and creation > 0:
            step_status = CheckStatus.PASS
        # with_cache 步骤需要 read > 0
        elif step_name.startswith("with_cache") and read > 0:
            step_status = CheckStatus.PASS

        cache_steps.append(CacheStep(
            name=step_name,
            cache_creation=creation,
            cache_read=read,
            input_tokens=input_tokens,
            time_ms=step_time,
            status=step_status,
        ))

    # 分析结果
    create_step = cache_steps[0] if cache_steps else None
    cache_hits = sum(1 for s in cache_steps if s.cache_read > 0)
    cache_creates = sum(1 for s in cache_steps if s.cache_creation > 0)

    # 计算均值
    no_cache_times = [s.time_ms for s in cache_steps if s.name.startswith("no_cache")]
    with_cache_times = [s.time_ms for s in cache_steps if s.name.startswith("with_cache")]
    no_cache_avg = round(sum(no_cache_times) / len(no_cache_times) / 1000, 2) if no_cache_times else 0
    with_cache_avg = round(sum(with_cache_times) / len(with_cache_times) / 1000, 2) if with_cache_times else 0

    # 严格校验
    strict_pass = cache_creates > 0 and cache_hits > 0
    total_pass = sum(1 for s in cache_steps if s.status == CheckStatus.PASS)

    if strict_pass:
        conclusion = f"缓存可用（{total_pass}/5，命中）"
        overall = CheckStatus.PASS
    elif cache_creates > 0:
        conclusion = f"仅创建（{total_pass}/5，未命中）"
        overall = CheckStatus.WARNING
    else:
        conclusion = "缓存不可用"
        overall = CheckStatus.FAIL

    checks.append(CheckItem(
        key="strict_check",
        label="严格校验",
        status=CheckStatus.PASS if strict_pass else CheckStatus.FAIL,
    ))
    checks.append(CheckItem(
        key="conclusion",
        label="结论",
        status=overall,
        actual=conclusion,
    ))
    checks.append(CheckItem(
        key="no_cache_avg",
        label="无缓存均值",
        status=CheckStatus.PASS,
        actual=f"{no_cache_avg}s",
    ))
    checks.append(CheckItem(
        key="with_cache_avg",
        label="有缓存均值",
        status=CheckStatus.PASS,
        actual=f"{with_cache_avg}s",
    ))

    elapsed = round((time.monotonic() - start) * 1000, 1)

    return PhaseResult(
        phase_id=3,
        phase_name="阶段3: 缓存行为",
        status=overall,
        checks=checks,
        cache_steps=cache_steps,
        timing_ms=elapsed,
    )
