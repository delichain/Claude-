"""Anthropic API 请求封装"""
from __future__ import annotations

import json
from typing import Any, AsyncGenerator

import httpx

ANTHROPIC_VERSION = "2023-06-01"
# 需要 beta header 才能获取 service_tier 和 inference_geo
ANTHROPIC_BETA = "interleaved-thinking-2025-05-14"
DEFAULT_TIMEOUT = 60.0


def build_url(base_url: str) -> str:
    url = base_url.rstrip("/")
    if url.endswith("/v1"):
        return f"{url}/messages"
    return f"{url}/v1/messages"


def build_headers(api_key: str, extra: dict[str, str] | None = None) -> dict[str, str]:
    headers = {
        "x-api-key": api_key,
        "anthropic-version": ANTHROPIC_VERSION,
        "content-type": "application/json",
    }
    if extra:
        headers.update(extra)
    return headers


async def send_message(
    base_url: str,
    api_key: str,
    body: dict[str, Any],
    timeout: float = DEFAULT_TIMEOUT,
) -> tuple[dict[str, Any], dict[str, str]]:
    """Send a non-streaming request. Returns (response_json, response_headers)."""
    url = build_url(base_url)
    headers = build_headers(api_key)
    body["stream"] = False

    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.post(url, json=body, headers=headers)
        resp_headers = dict(resp.headers)
        if resp.status_code != 200:
            return {
                "error": resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {"message": resp.text},
                "status_code": resp.status_code,
            }, resp_headers
        return resp.json(), resp_headers


async def stream_message(
    base_url: str,
    api_key: str,
    body: dict[str, Any],
    timeout: float = DEFAULT_TIMEOUT,
) -> AsyncGenerator[tuple[str, dict[str, Any]], None]:
    """
    Send a streaming request. Yields (event_type, event_data) tuples.
    First yield is ("_headers", headers_dict) for header inspection.
    """
    url = build_url(base_url)
    headers = build_headers(api_key)
    body["stream"] = True

    async with httpx.AsyncClient(timeout=timeout) as client:
        async with client.stream("POST", url, json=body, headers=headers) as resp:
            # Yield headers first
            yield ("_headers", dict(resp.headers))

            if resp.status_code != 200:
                error_body = ""
                async for chunk in resp.aiter_text():
                    error_body += chunk
                yield ("_error", {"status_code": resp.status_code, "body": error_body})
                return

            current_event = ""
            async for raw_line in resp.aiter_lines():
                line = raw_line.strip()
                if not line:
                    continue
                if line.startswith("event: "):
                    current_event = line[7:]
                elif line.startswith("data: "):
                    data_str = line[6:]
                    try:
                        data = json.loads(data_str)
                    except json.JSONDecodeError:
                        data = {"raw": data_str}
                    yield (current_event, data)
