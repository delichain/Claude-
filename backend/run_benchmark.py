"""运行官方基准检测并保存结果"""
import asyncio
import sys
import os
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.api import DetectRequest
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
from services.benchmark import save_benchmark


async def run_benchmark(base_url: str, api_key: str, model: str) -> dict:
    """对单个模型运行完整检测并返回结果"""
    ctx = ProbeContext(base_url=base_url, api_key=api_key, model=model)

    print(f"\n{'='*60}")
    print(f"  模型: {model}")
    print(f"{'='*60}")

    phases = []

    # 阶段1
    print("  [1/8] 非流式指纹...", end=" ", flush=True)
    r = await phase1_nonstreaming.run(ctx)
    phases.append(r.model_dump())
    print(f"{'✓' if r.status.value == 'pass' else '✗'} {r.status.value}")

    # 阶段2
    print("  [2/8] 流式指纹...", end=" ", flush=True)
    r = await phase2_streaming.run(ctx)
    phases.append(r.model_dump())
    print(f"{'✓' if r.status.value == 'pass' else '✗'} {r.status.value}")

    # 阶段3
    print("  [3/8] 缓存行为...", end=" ", flush=True)
    r = await phase3_caching.run(ctx)
    phases.append(r.model_dump())
    print(f"{'✓' if r.status.value == 'pass' else '✗'} {r.status.value}")

    # 阶段4
    print("  [4/8] Token 精度...", end=" ", flush=True)
    r = await phase4_token.run(ctx)
    phases.append(r.model_dump())
    print(f"{'✓' if r.status.value == 'pass' else '✗'} {r.status.value}")

    # 阶段5 (Sonnet) 或 阶段6 (Opus)
    if "sonnet" in model.lower():
        print("  [5/8] Thinking 验证...", end=" ", flush=True)
        r = await phase5_thinking.run(ctx)
        phases.append(r.model_dump())
        print(f"{'✓' if r.status.value == 'pass' else '✗'} {r.status.value}")
    elif "opus" in model.lower():
        print("  [5/8] 1M 上下文测试...", end=" ", flush=True)
        r = await phase6_context.run(ctx)
        phases.append(r.model_dump())
        print(f"{'✓' if r.status.value == 'pass' else '✗'} {r.status.value}")
    else:
        print("  [5/8] 跳过 (Haiku 无特殊阶段)")

    # 视觉能力
    print("  [6/8] 视觉能力...", end=" ", flush=True)
    r = await probe_vision.run(ctx)
    phases.append(r.model_dump())
    print(f"{'✓' if r.status.value == 'pass' else '✗'} {r.status.value}")

    # Web Search
    print("  [7/8] Web Search...", end=" ", flush=True)
    r = await probe_websearch.run(ctx)
    phases.append(r.model_dump())
    print(f"{'✓' if r.status.value == 'pass' else '✗'} {r.status.value}")

    print("  [8/8] 保存基准数据...", end=" ", flush=True)

    result = {
        "model": model,
        "base_url": base_url,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "phases": phases,
    }

    save_benchmark(model, result)
    print("✓ 已保存")

    return result


async def main():
    base_url = os.environ.get("ANTHROPIC_BASE_URL", "")
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")

    if not base_url or not api_key:
        print("错误: 请设置 ANTHROPIC_BASE_URL 和 ANTHROPIC_API_KEY 环境变量")
        sys.exit(1)

    models = [
        "claude-sonnet-4-20250514",
        "claude-opus-4-20250514",
        "claude-haiku-4-5-20251001",
    ]

    print("\n" + "="*60)
    print("  Claude API 官方基准检测")
    print("  " + "="*56)
    print(f"  Base URL: {base_url}")
    print(f"  模型数量: {len(models)}")
    print("="*60)

    for model in models:
        try:
            await run_benchmark(base_url, api_key, model)
        except Exception as e:
            print(f"\n  ✗ {model} 检测失败: {e}")

    print("\n" + "="*60)
    print("  基准检测完成！")
    print("="*60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
