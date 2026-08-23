import json
import os
import sys
import tempfile
from typing import Any, Dict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from utils.logger import logger


def benchmark_performance(peak_users: int, avg_response_time_s: float, concurrent_users: int, target_response_time_s: float) -> Dict[str, Any]:
    """Simulate a lightweight performance benchmark and return recommended actions."""
    target_met = avg_response_time_s <= target_response_time_s and peak_users <= concurrent_users
    return {
        "peak_users": peak_users,
        "avg_response_time_s": round(avg_response_time_s, 3),
        "concurrent_users": concurrent_users,
        "target_response_time_s": round(target_response_time_s, 3),
        "target_met": target_met,
        "recommendations": ["Use async processing for long interviews", "Cache repeated JD queries"],
    }


if __name__ == "__main__":
    sample = benchmark_performance(100, 0.9, 500, 1.0)
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    preferred_path = os.path.abspath(os.path.join(base_dir, "data", "processed_data", "day60_performance_report.txt"))
    try:
        os.makedirs(os.path.dirname(preferred_path), exist_ok=True)
        with open(preferred_path, "w", encoding="utf-8") as handle:
            handle.write("Performance Benchmark\n")
            handle.write("====================\n")
            handle.write(f"Target met: {sample['target_met']}\n")
            handle.write(f"Average response time: {sample['avg_response_time_s']}s\n")
        out_path = preferred_path
    except OSError:
        fallback_dir = os.path.join(tempfile.gettempdir(), "zecpath_demo_outputs")
        os.makedirs(fallback_dir, exist_ok=True)
        out_path = os.path.join(fallback_dir, "day60_performance_report.txt")
        with open(out_path, "w", encoding="utf-8") as handle:
            handle.write("Performance Benchmark\n")
            handle.write("====================\n")
            handle.write(f"Target met: {sample['target_met']}\n")
            handle.write(f"Average response time: {sample['avg_response_time_s']}s\n")
    logger.info("Day 60 performance benchmark generated at %s", out_path)
    print(f"Day 60 performance benchmark generated at: {out_path}")
