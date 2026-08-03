"""
Day 18: Performance Report Script
Measures parsing time, scoring throughput, and memory usage.
"""

import os
import sys
import time
import glob
import json
import tempfile
import tracemalloc

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from utils.logger import logger

RAW_DATA_DIR = os.path.join(os.path.dirname(__file__), "data", "raw_data")


def _read_jd_files(limit: int = 20) -> list:
    """Read up to `limit` JD txt files from raw_data directory."""
    files = glob.glob(os.path.join(RAW_DATA_DIR, "*.txt"))[:limit]
    texts = []
    for f in files:
        with open(f, 'r', encoding='utf-8', errors='ignore') as fh:
            texts.append((os.path.basename(f), fh.read()))
    return texts


def measure_jd_parsing(texts: list) -> dict:
    """Measures average time to parse a JD file."""
    from parsers.jd_parser import parse_jd

    times = []
    for name, text in texts:
        start = time.perf_counter()
        parse_jd(text)
        elapsed = time.perf_counter() - start
        times.append(elapsed)

    avg_time = sum(times) / len(times) if times else 0.0
    return {
        "files_parsed": len(times),
        "avg_parse_time_ms": round(avg_time * 1000, 2),
        "min_ms": round(min(times) * 1000, 2) if times else 0,
        "max_ms": round(max(times) * 1000, 2) if times else 0,
    }


def measure_ats_scoring(num_candidates: int = 10) -> dict:
    """Measures average time to compute ATS score for one candidate."""
    from parsers.ats_scorer import compute_ats_score

    sample_candidate = {
        "skills": ["PLC", "SCADA", "Preventive Maintenance", "Root Cause Analysis"],
        "experience_years": 5,
        "degree": "B.TECH",
    }
    sample_job = {
        "skills": ["PLC", "SCADA", "CMMS", "Root Cause Analysis", "Hydraulics"],
        "min_experience_years": 4,
        "required_degree": "B.TECH",
    }

    times = []
    for _ in range(num_candidates):
        start = time.perf_counter()
        compute_ats_score(sample_candidate, sample_job, semantic_score=65.0)
        elapsed = time.perf_counter() - start
        times.append(elapsed)

    avg_time = sum(times) / len(times) if times else 0.0
    return {
        "candidates_scored": num_candidates,
        "avg_score_time_ms": round(avg_time * 1000, 2),
    }


def measure_memory_usage(texts: list) -> dict:
    """Measures peak memory during JD parsing."""
    from parsers.jd_parser import parse_jd

    tracemalloc.start()
    for _, text in texts:
        parse_jd(text)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "peak_memory_mb": round(peak / 1024 / 1024, 3),
        "current_memory_mb": round(current / 1024 / 1024, 3),
    }


def measure_semantic_model_load() -> dict:
    """Measures model load time (first call) and subsequent call time (cached)."""
    # Cold start
    start = time.perf_counter()
    from parsers.semantic_matcher import SemanticMatcher
    matcher = SemanticMatcher()
    load_time = time.perf_counter() - start

    text1 = "Maintenance engineer with PLC and SCADA experience."
    text2 = "Senior engineer specializing in industrial automation."

    # Warm call
    start = time.perf_counter()
    matcher.compute_similarity(text1, text2)
    infer_time = time.perf_counter() - start

    # Cached call (same singleton)
    start = time.perf_counter()
    matcher.compute_similarity(text2, text1)
    cached_time = time.perf_counter() - start

    return {
        "model_cold_load_time_s": round(load_time, 3),
        "first_inference_time_ms": round(infer_time * 1000, 2),
        "second_inference_time_ms": round(cached_time * 1000, 2),
        "singleton_benefit_ms": round((infer_time - cached_time) * 1000, 2),
    }


def run_performance_report() -> str:
    """Runs all performance benchmarks and returns a formatted report string."""
    print("Loading JD files...")
    texts = _read_jd_files(limit=20)

    print("Measuring JD parsing performance...")
    parse_perf = measure_jd_parsing(texts)

    print("Measuring ATS scoring performance...")
    score_perf = measure_ats_scoring(num_candidates=20)

    print("Measuring memory usage...")
    memory_perf = measure_memory_usage(texts)

    print("Measuring semantic model load time...")
    semantic_perf = measure_semantic_model_load()

    report = f"""
================================================================================
ZECPATH ATS - PERFORMANCE REPORT
================================================================================

1. JD PARSING PERFORMANCE (n={parse_perf['files_parsed']} files)
   Average Parse Time : {parse_perf['avg_parse_time_ms']} ms
   Min Parse Time     : {parse_perf['min_ms']} ms
   Max Parse Time     : {parse_perf['max_ms']} ms

2. ATS SCORING PERFORMANCE (n={score_perf['candidates_scored']} candidates)
   Average Score Time : {score_perf['avg_score_time_ms']} ms per candidate

3. MEMORY USAGE (during JD parsing)
   Peak Memory        : {memory_perf['peak_memory_mb']} MB
   Current Memory     : {memory_perf['current_memory_mb']} MB

4. SEMANTIC MODEL PERFORMANCE (Singleton)
   Cold Model Load    : {semantic_perf['model_cold_load_time_s']} s
   First Inference    : {semantic_perf['first_inference_time_ms']} ms
   Cached Inference   : {semantic_perf['second_inference_time_ms']} ms
   Singleton Benefit  : {semantic_perf['singleton_benefit_ms']} ms saved

OPTIMIZATION NOTES:
  - SemanticMatcher uses Singleton pattern → model loaded only once per process.
  - batch_score_candidates() enables parallel scoring of multiple candidates.
  - Text chunking: JD files are small (<2KB), so streaming is not required.
  - Recommend caching embeddings with hash keys for repeated text comparisons.

================================================================================
"""
    return report


if __name__ == "__main__":
    report = run_performance_report()
    print(report)

    output_path = os.path.join(os.path.dirname(__file__), "data", "processed_data", "performance_report.txt")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as handle:
        handle.write(report)
    print(f"Performance report saved at: {output_path}")
