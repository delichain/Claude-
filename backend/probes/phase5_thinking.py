"""阶段5: Thinking 验证（流式）- 仅 Sonnet"""
from __future__ import annotations

import time

from models.api import CheckStatus, CheckItem, PhaseResult
from probes.base import ProbeContext
from services.anthropic_client import stream_message

# 期望的 thinking 事件序列（去重后的类型顺序）
EXPECTED_THINKING_SEQUENCE = [
    "message_start",
    "content_block_start",   # thinking
    "content_block_delta",   # thinking_delta + signature_delta
    "content_block_stop",
    "content_block_start",   # text
    "content_block_delta",   # text_delta
    "content_block_stop",
    "message_delta",
    "message_stop",
]


async def run(ctx: ProbeContext) -> PhaseResult:
    checks: list[CheckItem] = []
    start = time.monotonic()

    body = {
        "model": ctx.model,
        "max_tokens": 16000,
        "thinking": {"type": "enabled", "budget_tokens": 10000},
        "messages": [{"role": "user", "content": "What is 2+2? Think step by step."}],
    }

    event_types: list[str] = []
    delta_types: list[str] = []
    has_thinking_content = False
    has_signature_delta = False
    has_text_content = False
    error_msg = ""

    try:
        async for event_type, data in stream_message(ctx.base_url, ctx.api_key, body, timeout=120.0):
            if event_type == "_headers":
                continue
            if event_type == "_error":
                error_msg = f"status {data.get('status_code')}: {data.get('body', '')}"
                break

            event_types.append(event_type)

            # 跟踪 delta 类型
            if event_type == "content_block_delta":
                delta = data.get("delta", {})
                delta_type = delta.get("type", "")
                delta_types.append(delta_type)

                if delta_type == "thinking_delta":
                    has_thinking_content = True
                elif delta_type == "signature_delta":
                    has_signature_delta = True
                elif delta_type == "text_delta":
                    has_text_content = True

    except Exception as e:
        return PhaseResult(
            phase_id=5,
            phase_name="阶段5: Thinking 验证（流式）",
            status=CheckStatus.ERROR,
            checks=[CheckItem(key="thinking", label="Thinking 请求", status=CheckStatus.ERROR, detail=str(e))],
            error=str(e),
            timing_ms=round((time.monotonic() - start) * 1000, 1),
        )

    if error_msg:
        return PhaseResult(
            phase_id=5,
            phase_name="阶段5: Thinking 验证（流式）",
            status=CheckStatus.ERROR,
            checks=[CheckItem(key="thinking", label="Thinking 请求", status=CheckStatus.ERROR, detail=error_msg)],
            error=error_msg,
            timing_ms=round((time.monotonic() - start) * 1000, 1),
        )

    # 1. 已请求
    checks.append(CheckItem(
        key="requested",
        label="已请求",
        status=CheckStatus.PASS,
    ))

    # 2. 思考内容
    checks.append(CheckItem(
        key="thinking_content",
        label="思考内容",
        status=CheckStatus.PASS if has_thinking_content else CheckStatus.FAIL,
        detail=None if has_thinking_content else "未收到 thinking_delta 事件",
    ))

    # 3. 签名 (signature_delta)
    checks.append(CheckItem(
        key="signature_delta",
        label="签名 (signature_delta)",
        status=CheckStatus.PASS if has_signature_delta else CheckStatus.FAIL,
        detail=None if has_signature_delta else "未收到 signature_delta 事件",
    ))

    # 4. 事件顺序
    # 构建完整事件序列字符串（带类型标注）
    annotated_events: list[str] = []
    delta_idx = 0
    for et in event_types:
        if et == "content_block_delta" and delta_idx < len(delta_types):
            annotated_events.append(f"content_block_delta({delta_types[delta_idx]})")
            delta_idx += 1
        elif et == "content_block_start":
            annotated_events.append("content_block_start")
        else:
            annotated_events.append(et)

    # 简化序列检查：确保 thinking 在 text 之前
    thinking_idx = next((i for i, e in enumerate(annotated_events) if "thinking_delta" in e), -1)
    text_idx = next((i for i, e in enumerate(annotated_events) if "text_delta" in e), -1)
    order_ok = thinking_idx >= 0 and text_idx >= 0 and thinking_idx < text_idx

    event_sequence_str = " → ".join(annotated_events[:20])  # 截断避免过长
    if len(annotated_events) > 20:
        event_sequence_str += " → ..."

    checks.append(CheckItem(
        key="event_order",
        label="事件顺序",
        status=CheckStatus.PASS if order_ok else CheckStatus.FAIL,
        actual="合规" if order_ok else "不合规",
    ))

    # 5. 伪签名测试 - 发送带伪造 thinking block 的请求
    fake_sig_result = await _test_fake_signature(ctx)
    checks.append(CheckItem(
        key="fake_signature",
        label="伪签名测试",
        status=fake_sig_result["status"],
        actual=fake_sig_result["actual"],
        detail=fake_sig_result.get("detail"),
    ))

    elapsed = round((time.monotonic() - start) * 1000, 1)
    overall = CheckStatus.PASS
    if any(c.status == CheckStatus.FAIL for c in checks):
        overall = CheckStatus.WARNING  # 伪签名失败不算整体失败
    if not has_thinking_content or not has_signature_delta:
        overall = CheckStatus.FAIL

    return PhaseResult(
        phase_id=5,
        phase_name="阶段5: Thinking 验证（流式）",
        status=overall,
        checks=checks,
        event_sequence=event_sequence_str,
        timing_ms=elapsed,
    )


async def _test_fake_signature(ctx: ProbeContext) -> dict:
    """测试 API 是否接受伪造的 thinking 签名"""
    body = {
        "model": ctx.model,
        "max_tokens": 1000,
        "messages": [
            {"role": "user", "content": "What is 1+1?"},
            {
                "role": "assistant",
                "content": [
                    {
                        "type": "thinking",
                        "thinking": "Let me calculate: 1+1=2",
                        "signature": "FAKE_SIGNATURE_FOR_TESTING_12345",
                    },
                    {"type": "text", "text": "The answer is 2."},
                ],
            },
            {"role": "user", "content": "Are you sure?"},
        ],
    }

    try:
        from services.anthropic_client import send_message
        resp, _ = await send_message(ctx.base_url, ctx.api_key, body, timeout=30.0)

        if "error" in resp:
            # 官方 API 应该拒绝伪造签名
            return {
                "status": CheckStatus.PASS,
                "actual": "拒绝（正确）",
                "detail": "API 正确拒绝了伪造签名",
            }
        else:
            # 如果接受了伪造签名，说明可能是逆向代理
            return {
                "status": CheckStatus.FAIL,
                "actual": "接受（逆向）",
                "detail": "API 接受了伪造签名，可能为逆向代理",
            }
    except Exception as e:
        return {
            "status": CheckStatus.WARNING,
            "actual": f"测试异常: {e}",
        }
