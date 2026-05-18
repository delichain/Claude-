"""基准数据存储和对比服务"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

BENCHMARK_DIR = Path(__file__).parent.parent / "benchmarks"


def save_benchmark(model: str, result: dict[str, Any]) -> None:
    """保存模型的基准检测结果"""
    BENCHMARK_DIR.mkdir(exist_ok=True)
    filename = _model_to_filename(model)
    filepath = BENCHMARK_DIR / filename
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


def load_benchmark(model: str) -> dict[str, Any] | None:
    """加载模型的基准检测结果"""
    filename = _model_to_filename(model)
    filepath = BENCHMARK_DIR / filename
    if not filepath.exists():
        return None
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def list_benchmarks() -> list[dict[str, str]]:
    """列出所有已有的基准数据"""
    BENCHMARK_DIR.mkdir(exist_ok=True)
    results = []
    for f in BENCHMARK_DIR.glob("*.json"):
        try:
            with open(f, "r", encoding="utf-8") as fp:
                data = json.load(fp)
            results.append({
                "model": data.get("model", f.stem),
                "filename": f.name,
                "created_at": data.get("created_at", ""),
            })
        except (json.JSONDecodeError, KeyError):
            continue
    return results


def compare_with_benchmark(model: str, current_phases: list[dict]) -> dict[str, Any]:
    """将当前检测结果与基准对比"""
    benchmark = load_benchmark(model)
    if not benchmark:
        return {"has_benchmark": False, "message": f"无 {model} 的基准数据"}

    benchmark_phases = benchmark.get("phases", [])
    comparisons = []

    for current in current_phases:
        phase_name = current.get("phase_name", "")
        # 找到对应的基准阶段
        bench_phase = next(
            (bp for bp in benchmark_phases if bp.get("phase_name") == phase_name),
            None,
        )
        if not bench_phase:
            comparisons.append({
                "phase_name": phase_name,
                "match": "no_benchmark",
                "detail": "基准中无此阶段",
            })
            continue

        # 对比每个 check
        check_comparisons = []
        for check in current.get("checks", []):
            bench_check = next(
                (bc for bc in bench_phase.get("checks", []) if bc.get("key") == check.get("key")),
                None,
            )
            if bench_check:
                match = check.get("status") == bench_check.get("status")
                check_comparisons.append({
                    "key": check.get("key"),
                    "label": check.get("label"),
                    "current_status": check.get("status"),
                    "benchmark_status": bench_check.get("status"),
                    "current_actual": check.get("actual"),
                    "benchmark_actual": bench_check.get("actual"),
                    "match": match,
                })

        phase_match = all(c["match"] for c in check_comparisons) if check_comparisons else True
        comparisons.append({
            "phase_name": phase_name,
            "match": "pass" if phase_match else "fail",
            "checks": check_comparisons,
        })

    overall_match = all(c["match"] in ("pass", "no_benchmark") for c in comparisons)

    return {
        "has_benchmark": True,
        "benchmark_model": benchmark.get("model"),
        "benchmark_created_at": benchmark.get("created_at"),
        "overall_match": overall_match,
        "comparisons": comparisons,
    }


def _model_to_filename(model: str) -> str:
    """将模型名转为安全的文件名"""
    safe = model.replace("/", "_").replace(":", "_").replace(" ", "_")
    return f"{safe}.json"
