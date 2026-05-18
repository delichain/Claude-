"""视觉能力检测"""
from __future__ import annotations

import base64
import time
from typing import Any

from models.api import CheckStatus, CheckItem, PhaseResult
from probes.base import ProbeContext
from services.anthropic_client import send_message


def _generate_test_image() -> str:
    """生成一个 10x10 红色 PNG 图片用于测试"""
    import struct
    import zlib

    width, height = 10, 10
    # IHDR
    ihdr_data = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    ihdr_crc = zlib.crc32(b"IHDR" + ihdr_data) & 0xFFFFFFFF
    ihdr = struct.pack(">I", 13) + b"IHDR" + ihdr_data + struct.pack(">I", ihdr_crc)

    # IDAT - red pixels
    raw_data = b""
    for _ in range(height):
        raw_data += b"\x00"  # filter byte
        for _ in range(width):
            raw_data += b"\xff\x00\x00"  # RGB red

    compressed = zlib.compress(raw_data)
    idat_crc = zlib.crc32(b"IDAT" + compressed) & 0xFFFFFFFF
    idat = struct.pack(">I", len(compressed)) + b"IDAT" + compressed + struct.pack(">I", idat_crc)

    # IEND
    iend_crc = zlib.crc32(b"IEND") & 0xFFFFFFFF
    iend = struct.pack(">I", 0) + b"IEND" + struct.pack(">I", iend_crc)

    png = b"\x89PNG\r\n\x1a\n" + ihdr + idat + iend
    return base64.b64encode(png).decode()


async def run(ctx: ProbeContext) -> PhaseResult:
    checks: list[CheckItem] = []
    start = time.monotonic()

    body: dict[str, Any] = {
        "model": ctx.model,
        "max_tokens": 100,
        "messages": [{
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/png",
                        "data": _generate_test_image(),
                    },
                },
                {"type": "text", "text": "What color is this image? Reply with just the color name."},
            ],
        }],
    }

    try:
        resp, _ = await send_message(ctx.base_url, ctx.api_key, body, timeout=30.0)
    except Exception as e:
        elapsed = round((time.monotonic() - start) * 1000, 1)
        return PhaseResult(
            phase_id=7,
            phase_name="视觉能力",
            status=CheckStatus.ERROR,
            checks=[CheckItem(key="vision", label="测试结果", status=CheckStatus.ERROR, detail=str(e))],
            error=str(e),
            timing_ms=elapsed,
        )

    elapsed = round((time.monotonic() - start) * 1000, 1)

    if "error" in resp:
        error_info = resp.get("error", {})
        error_msg = error_info.get("message", str(error_info)) if isinstance(error_info, dict) else str(error_info)
        checks.append(CheckItem(
            key="vision_test",
            label="测试结果",
            status=CheckStatus.FAIL,
            detail=error_msg,
        ))
        if error_msg:
            checks.append(CheckItem(
                key="error_detail",
                label="错误",
                status=CheckStatus.FAIL,
                actual=f"status {resp.get('status_code', '?')}: {error_msg[:100]}",
            ))
        return PhaseResult(
            phase_id=7,
            phase_name="视觉能力",
            status=CheckStatus.FAIL,
            checks=checks,
            timing_ms=elapsed,
        )

    checks.append(CheckItem(
        key="vision_test",
        label="测试结果",
        status=CheckStatus.PASS,
        actual="通过",
    ))

    return PhaseResult(
        phase_id=7,
        phase_name="视觉能力",
        status=CheckStatus.PASS,
        checks=checks,
        timing_ms=elapsed,
    )
